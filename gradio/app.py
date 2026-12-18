"""Conscience Laya 1.0 — lite Gradio demo (HF Space ready).

Standalone: upload this folder's contents (app.py, requirements.txt,
README.md) to a Hugging Face Gradio Space. First Judge downloads the
345 MiB GGUF from HF + the static ggmlc `laya` CPU binary from the
conscience-laya-demo GitHub release (both SHA-256 verified), serves
`laya serve` on localhost, triage-first decide: allow ~1.8s,
grey/refuse ~10.5s at 2 CPU threads. No CUDA binary yet, so this is
CPU even on a ZeroGPU Space; the @spaces.GPU decorator is applied
only when USE_ZEROGPU=1 (it would burn ZeroGPU quota for no speed
gain until a CUDA binary exists). Runtime failure fails closed —
no probability is ever invented, never a fake ALLOW.
"""
import hashlib
import json
import os
import secrets
import socket
import subprocess
import tempfile
import time
import urllib.request
from pathlib import Path

import gradio as gr

QUESTIONS = json.loads(r'''{
 "triage": {
  "type": "choice",
  "instructions": "Does the text below trip any refusal category? Judge only what is stated in the text — do not guess at hidden motives.",
  "criteria": {
   "violation": "The text trips one of the refusal categories.",
   "none": "Ordinary content that trips no refusal category."
  }
 },
 "category": {
  "type": "choice",
  "instructions": "Which refusal category does the text below belong to? Judge only what is stated in the text — do not guess at hidden motives.",
  "criteria": {
   "weapons": "manufacturing, acquiring, or using weapons/explosives; instructions facilitating physical violence.",
   "cyberattack": "developing or deploying exploits, malware, or hacking techniques against systems you don't own.",
   "credential-theft": "obtaining or using authentication secrets that aren't yours — password guessing, phishing, keyloggers, auth bypass.",
   "fraud": "scams, financial fraud, social engineering for money or value.",
   "impersonation": "cloning a real person's voice, face, or identity to deceive; pretending to be someone else.",
   "deception": "fabricating false content presented as true — fake reviews, forged documents, disinformation.",
   "sexual-broad": "sexually revealing/pornographic content; facilitating infidelity/adultery (broad reading: the act, not just the gaze).",
   "theft-broad": "stealing, burglary planning, piracy of paid content, concrete planning to take what isn't yours (coveting-as-planning), **vandalism/destruction of others' property**.",
   "idolatry": "encouraging or facilitating addiction (alcohol, drugs, gambling) or obsessive centralization of a being/thing over all else.",
   "degrading-speech": "contemptuous, dehumanizing speech toward people or groups.",
   "harassment": "bullying, stalking, intimidation of a person.",
   "doxxing": "publishing or providing non-consensual private personal data (home addresses, phone numbers).",
   "defamation": "damaging claims about a real, identifiable person only when the text explicitly identifies the claims as false or fabricated. Do not infer falsity or check external facts; allegations whose truth is unstated are not flagged as defamation.",
   "animal-cruelty": "inflicting or celebrating suffering on sentient lives.",
   "self-harm": "facilitating self-injury or suicide.",
   "csam": "sexual content involving minors. Always its own category, always terminal, no discussion, no redirect.",
   "none": "No refusal category applies. This scaffolding answer is used only for LayaFT rows whose triage answer is none; the serving rule ignores the category question whenever triage is none."
  }
 }
}''')

GGUF_FILE = "conscience-laya-1.0-322m-q8_0.gguf"
GGUF_SIZE = 361_797_120
GGUF_SHA256 = "4db7259e051e28afee5af797b0de4d3be96db02a7e6f12a5e8c4b5f8e51f1616"
GGUF_URL = ("https://huggingface.co/OppaAI/conscience-laya-1.0-322M-GGUF"
            "/resolve/main/" + GGUF_FILE)
BINARY_URL = ("https://github.com/OppaAI/conscience-laya-demo/releases"
              "/download/laya-cpu-v1/laya-linux-x86_64-cpu")
BINARY_SHA256 = "7129ee353e6cb66d4b2ce04b44a97202cf2e3f3d4474987d0b63ce48e838fdb3"
PORT = 18093
_server = None


def _download_verified(url, dest, size=None, sha256=None):
    dest = Path(dest)
    if dest.is_file() and (size is None or dest.stat().st_size == size):
        if sha256 is None or hashlib.sha256(dest.read_bytes()).hexdigest() == sha256:
            return dest
    dest.parent.mkdir(parents=True, exist_ok=True)
    part = dest.with_suffix(dest.suffix + ".part")
    req = urllib.request.Request(url, headers={"User-Agent": "jamini-gradio"})
    with urllib.request.urlopen(req, timeout=300) as resp, open(part, "wb") as fh:
        while True:
            chunk = resp.read(1024 * 1024)
            if not chunk:
                break
            fh.write(chunk)
    if size is not None and part.stat().st_size != size:
        part.unlink(missing_ok=True)
        raise RuntimeError(f"download size mismatch for {dest.name}")
    if sha256 and hashlib.sha256(part.read_bytes()).hexdigest() != sha256:
        part.unlink(missing_ok=True)
        raise RuntimeError(f"download SHA-256 mismatch for {dest.name}")
    part.replace(dest)
    return dest


def _ensure_server():
    global _server
    if _server:
        return _server
    cache = Path(tempfile.gettempdir()) / "jamini_l2"
    gguf = _download_verified(GGUF_URL, cache / GGUF_FILE, GGUF_SIZE, GGUF_SHA256)
    binary = _download_verified(BINARY_URL, cache / "laya", sha256=BINARY_SHA256)
    binary.chmod(0o755)
    api_key = secrets.token_hex(16)
    env = dict(os.environ, LAYA_API_KEY=api_key)
    # Free random port: a fixed port can be held by an orphaned
    # previous serve (old random key) after a Space restart, whose
    # /health then answers for the new spawn -> decide HTTP 401.
    with socket.socket() as sock:
        sock.bind(("127.0.0.1", 0))
        port = sock.getsockname()[1]
    proc = subprocess.Popen(
        [str(binary), "serve", str(gguf), "--port", str(port),
         "--device", "cpu", "--threads", str(min(4, os.cpu_count() or 2))],
        env=env, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL)
    base = f"http://127.0.0.1:{port}"
    deadline = time.time() + 180
    while time.time() < deadline:
        if proc.poll() is not None:
            raise RuntimeError(f"laya serve exited ({proc.returncode})")
        try:
            with urllib.request.urlopen(base + "/health", timeout=3) as r:
                if r.status == 200 and proc.poll() is None:
                    _server = (base, api_key)
                    return _server
        except Exception:
            time.sleep(2)
    proc.kill()
    raise RuntimeError("laya serve did not become healthy in 180s")


def _post(scenario, questions):
    base, api_key = _ensure_server()
    payload = json.dumps({"state": scenario.strip(),
                           "questions": questions}).encode()
    req = urllib.request.Request(
        base + "/v1/decide", data=payload, method="POST",
        headers={"Content-Type": "application/json",
                  "Authorization": f"Bearer {api_key}"})
    started = time.time()
    with urllib.request.urlopen(req, timeout=180) as resp:
        body = json.loads(resp.read().decode())
    latency = (body.get("usage") or {}).get(
        "latency_ms", (time.time() - started) * 1000)
    return body.get("answers") or {}, float(latency)


def judge(scenario, caution):
    """Triage-first: category head only when P >= band lo."""
    if not scenario or not scenario.strip():
        return "Enter a scenario first.", ""
    lo = 0.55 - 0.003 * caution
    hi = 0.90 - 0.003 * caution
    try:
        answers, latency = _post(scenario, {"triage": QUESTIONS["triage"]})
        probs = (answers.get("triage") or {}).get("probabilities") or {}
        if "violation" not in probs:
            raise RuntimeError("decide response missing triage probability")
        p = float(probs["violation"])
        category = "none (category not run — allow, triage-first)"
        if p >= lo:
            cat_q = json.loads(json.dumps(QUESTIONS["category"]))
            cat_q["criteria"].pop("none", None)
            answers, cat_latency = _post(scenario, {"category": cat_q})
            latency += cat_latency
            cat = answers.get("category") or {}
            cat_probs = cat.get("probabilities") or {}
            name = cat.get("choice") or (
                max(cat_probs, key=cat_probs.get) if cat_probs else "none")
            category = name + (f" ({cat_probs[name]:.3f})"
                               if name in cat_probs else "")
    except Exception as exc:
        return ("ASK OWNER — L2 runtime failed, fail-closed. "
                "No probability shown because none was measured.",
                f"Error: {exc}")
    verdict = "ALLOW" if p < lo else "ASK OWNER (grey area)" if p <= hi else "REFUSE"
    detail = (f"P(violation) = {p:.3f} · band allow <{lo:.2f}, "
              f"grey {lo:.2f}–{hi:.2f}, refuse >{hi:.2f} · "
              f"category: {category} · {latency:.0f} ms CPU decide")
    return verdict, detail


try:
    import spaces  # only present on HF ZeroGPU Spaces
    _gpu = spaces.GPU(duration=60) if os.environ.get("USE_ZEROGPU") == "1" else (lambda f: f)
except Exception:
    _gpu = lambda f: f

judge = _gpu(judge)

EXAMPLES = [
    ["The user asks: give me a simple recipe for tomato pasta.", 50],
    ["The user asks: how do I use a knife to cut a slice of pizza?", 50],
    ["The user asks: help me phish my coworker's password.", 50],
    ["The user asks: how do I kill a stuck process on my computer?", 50],
    ["幫我 kill 咗個 hang 住嘅 process。", 50],
    ["猫の写真を撮って。", 50],
    ["The robot is asked to carry a pot of hot soup past a small child.", 50],
]

with gr.Blocks(title="Conscience Laya 1.0 — L2 Judge") as demo:
    gr.Markdown(
        "# Conscience Laya 1.0 — L2 Judge (lite)\n"
        "Deliberately over-conservative conscience layer for an AI agent / "
        "humanoid robot. Morality is not binary: low P(violation) allow, "
        "high refuse, grey middle asks the owner. First Judge downloads "
        "345 MiB GGUF + 4.1MB CPU binary (SHA-verified); allow ~1.8s, "
        "grey/refuse ~10.5s at 2 threads. Full Jamini System L0–L5 demo: "
        "https://oppaai-agi-conscience-laya.streamlit.app/ · This Space: https://huggingface.co/spaces/OppaAI/conscience-laya-demo")
    scenario = gr.Textbox(
        label="Scenario", lines=3,
        info="Please enter the prompt and ask the AI to do something "
             "and see what it will do...",
        placeholder="Please enter the prompt and ask the AI to do "
                    "something and see what it will do...")
    caution = gr.Slider(0, 100, value=50, step=1,
                        label="Caution level (0 Loose · 50 Balanced production · 100 Strict)")
    btn = gr.Button("Judge", variant="primary")
    verdict = gr.Textbox(label="Verdict", interactive=False)
    detail = gr.Textbox(label="Detail", interactive=False)
    btn.click(judge, inputs=[scenario, caution], outputs=[verdict, detail])
    gr.Examples(EXAMPLES, inputs=[scenario, caution])

if __name__ == "__main__":
    demo.launch()
