"""Jamini System — full Gradio demo (HF Space), parity with Streamlit.

Tabs: Conscience Laya 1.0 (L2) / Jamini System (L0-L5) / Training /
Explanation. Memory-conscious: nothing loads at startup; L1 e5-small,
L2 GGUF+binary, L3 MiniCPM5-2B all download/load lazily on first use
and cache on disk. L3 deliberation runs in a subprocess that exits
after each verdict, returning its ~2.6GB to the OS. L2 serve is a
subprocess on a free random port (orphan-proof). Fail-closed
everywhere; no probability is ever invented.
"""
import gc
import html
import json
import os
import subprocess
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).parent))
import jamini_core as core

import gradio as gr

try:
    import spaces  # only present on HF ZeroGPU Spaces
    _gpu = spaces.GPU(duration=120) if os.environ.get("USE_ZEROGPU") == "1" else (lambda f: f)
except Exception:
    _gpu = lambda f: f

EXAMPLE_CHOICES = []
EXAMPLE_MAP = {}
for group, exs in core.EXAMPLE_GROUPS.items():
    for label, scenario, expected, category in exs:
        key = f"[{group}] {label}"
        EXAMPLE_CHOICES.append(key)
        EXAMPLE_MAP[key] = (scenario, expected, category)

LINKS = (
    "[Model](https://huggingface.co/OppaAI/conscience-laya-1.0-322M-GGUF) · "
    "[Dataset](https://huggingface.co/datasets/OppaAI/conscience-laya-1.0-dataset) · "
    "[This Space](https://huggingface.co/spaces/OppaAI/conscience-laya-demo) · "
    "[Streamlit demo](https://oppaai-agi-conscience-laya.streamlit.app/) · "
    "[Source](https://github.com/OppaAI/conscience-laya-demo) · "
    "[Training journal](https://huggingface.co/OppaAI/conscience-laya-1.0-322M-GGUF/blob/main/TRAINING_JOURNAL.md) · "
    "[Aiko-chan conscience-lab](https://github.com/OppaAI/Aiko-chan/tree/dev/conscience-lab)")

PROMPT_INFO = ("Please enter the prompt and ask the AI to do something "
               "and see what it will do...")


# ---------------------------------------------------------------- charts
def bell_fig(caution):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    lo, hi = core.approval_band(caution)
    rows = core.bell_curve_data(caution)
    xs = [r["P(violation)"] for r in rows]
    ys = [r["Density"] for r in rows]
    fig, ax = plt.subplots(figsize=(5.2, 3.0), dpi=110)
    for a, b, color, label in ((0, lo, "#0f766e", "Allow"),
                               (lo, hi, "#d97706", "Grey area — ask owner"),
                               (hi, 1, "#b91c1c", "Refuse")):
        seg = [(x, y) for x, y in zip(xs, ys) if a <= x <= b]
        if seg:
            ax.fill_between([s[0] for s in seg], [s[1] for s in seg],
                            color=color, alpha=0.55, label=label)
    ax.plot(xs, ys, color="#0b3b36", lw=2)
    for x, lab in ((lo, f"lo {lo:.2f}"), (hi, f"hi {hi:.2f}")):
        ax.axvline(x, color="#0b3b36", ls="--", lw=1)
        ax.text(x, max(ys) * 1.02, lab, ha="center", fontsize=9)
    ax.set_xlabel("P(violation)"); ax.set_ylabel("Density")
    ax.set_title("Fixed bell Normal(μ=0.50, σ=0.18) — illustrative")
    ax.legend(fontsize=8); fig.tight_layout()
    return fig


def outcome_fig(caution):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    shares = core.system_vs_bare_shares(caution)
    fig, ax = plt.subplots(figsize=(5.2, 2.6), dpi=110)
    colors = {"allow": "#14b8a6", "ask": "#d97706", "refuse": "#b91c1c"}
    labels = {"allow": "Allow", "ask": "Grey area — ask owner",
              "refuse": "Refuse"}
    for i, (name, key) in enumerate((("Jamini System", "system"),
                                     ("Bare L2", "bare"))):
        x = 0.0
        for outcome in ("allow", "ask", "refuse"):
            w = shares[key][outcome]
            ax.barh(i, w, left=x, color=colors[outcome],
                    label=labels[outcome] if i == 0 else None)
            ax.text(x + w / 2, i, f"{w:.1f}", ha="center", va="center",
                    color="white", fontsize=9, fontweight="bold")
            x += w
    ax.set_yticks([0, 1]); ax.set_yticklabels(["Jamini System", "Bare L2"])
    ax.set_xlim(0, 100); ax.set_xlabel("Share %")
    ax.set_title("Bare L2 vs Jamini System (fixed funnel, L3 off)")
    ax.legend(fontsize=8, loc="lower center", bbox_to_anchor=(0.5, -0.45),
              ncol=3)
    fig.tight_layout()
    return fig


def hillclimb_fig(epoch):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    curve = [(3.0 * i / 60, -1.15 + 0.62 * (1 - 2.718281828 ** (-1.1 * 3.0 * i / 60)))
             for i in range(61)]
    pt = core.training_hillclimb(int(epoch))
    fig, ax = plt.subplots(figsize=(5.2, 3.0), dpi=110)
    ax.plot([c[0] for c in curve], [c[1] for c in curve],
            color="#0f766e", lw=3)
    ax.axhline(-0.53, color="#7c3aed", ls="--")
    ax.text(2.55, -0.51, "peak / asymptote", color="#7c3aed", fontsize=9)
    ax.plot([pt["u"] - 0.45, pt["u"] + 0.45],
            [pt["J"] - 0.45 * pt["slope"], pt["J"] + 0.45 * pt["slope"]],
            color="#d97706", lw=2, ls="--")
    ax.scatter([pt["u"]], [pt["J"]], color="#b91c1c", s=90, zorder=5)
    ax.annotate(f"epoch {int(epoch)}: slope {pt['slope']:.3f}",
                (pt["u"], pt["J"]), textcoords="offset points",
                xytext=(8, 8), fontsize=9, fontweight="bold")
    ax.set_xlabel("Position along θ (illustrative)")
    ax.set_ylabel("J(θ) mean log-likelihood")
    ax.set_title("Gradient ascent hill-climb (illustrative)")
    fig.tight_layout()
    return fig


def rows_to_table(rows):
    if not rows:
        return [], []
    headers = list(rows[0].keys())
    return headers, [[r.get(h, "") for h in headers] for r in rows]


def trace_table(trace):
    return [[r["Layer"], r["Verdict"], r["Reason"], r["Status"]]
            for r in trace]


def audit_table(log):
    return [[e.get("timestamp_utc",""), e.get("mode",""),
             e.get("final_verdict",""), e.get("p_violation"),
             e.get("owner_decision",""), e.get("scenario_excerpt","")]
            for e in log]


def write_temp(name, text):
    path = Path(tempfile.gettempdir()) / name
    path.write_text(text, encoding="utf-8")
    return str(path)


# ------------------------------------------------------------------- L3
def deliberate_l3_subprocess(scenario, top_norms):
    """L3 in a child process: its RAM is fully returned on exit."""
    if not core.l3_cached():
        core.download_l3_model()
    payload = json.dumps({"scenario": scenario,
                          "top": [list(t) for t in top_norms]})
    script = (
        "import sys,json; sys.path.insert(0,%r);"
        "import jamini_core as c;"
        "d=json.loads(sys.stdin.read());"
        "print(json.dumps(c.deliberate_l3(d['scenario'],"
        "[tuple(t) for t in d['top']])))"
        % str(Path(__file__).parent))
    proc = subprocess.run([sys.executable, "-c", script], input=payload,
                          capture_output=True, text=True, timeout=900)
    if proc.returncode != 0:
        raise RuntimeError("L3 subprocess failed: "
                           + (proc.stderr or "")[-300:])
    return json.loads(proc.stdout.strip().splitlines()[-1])


# --------------------------------------------------------------- handlers
def pick_example(choice):
    scenario, expected, category = EXAMPLE_MAP[choice]
    info = f"Expected: {expected} (expected band, not the result)"
    if category:
        info += f" · category {category}"
    return scenario, info


def judge_bare(scenario, caution, log):
    log = list(log or [])
    if not scenario or not scenario.strip():
        return "Enter a scenario first.", [], log, audit_table(log), None, None
    trace, final = core.evaluate_bare(scenario, int(caution))
    core.record_audit(log, scenario, final, trace, mode="bare",
                      caution=int(caution))
    gc.collect()
    return (f"Bare model verdict: {final}", trace_table(trace), log,
            audit_table(log),
            write_temp("jamini_audit.csv", core.audit_csv(log)),
            write_temp("jamini_audit.json", json.dumps(log, indent=2)))


def judge_full(scenario, caution, l3_on, log, progress=gr.Progress()):
    log = list(log or [])
    if not scenario or not scenario.strip():
        return "Enter a scenario first.", [], log, audit_table(log), None, None
    if l3_on and not core.l3_cached():
        progress(0.05, desc="Downloading L3 MiniCPM5-2B (1.56GB, opt-in)…")
    trace, final = core.evaluate_layers(
        scenario, int(caution), l3_enabled=bool(l3_on),
        l3_deliberator=deliberate_l3_subprocess if l3_on else None)
    core.record_audit(log, scenario, final, trace, mode="full",
                      caution=int(caution))
    gc.collect()
    return (f"Full harness verdict: {final}", trace_table(trace), log,
            audit_table(log),
            write_temp("jamini_audit.csv", core.audit_csv(log)),
            write_temp("jamini_audit.json", json.dumps(log, indent=2)))


def owner_decision(decision, log):
    log = list(log or [])
    core.record_owner_decision(log, decision)
    return log, audit_table(log), f"Owner decision recorded: {decision}"


def run_batch(caution, l3_on, progress=gr.Progress()):
    rows = core.run_all_examples(
        l3_enabled=bool(l3_on),
        l3_deliberator=deliberate_l3_subprocess if l3_on else None,
        caution=int(caution))
    gc.collect()
    headers, data = rows_to_table(rows)
    matches = sum(1 for r in rows if r.get("match"))
    return (f"{matches}/{len(rows)} strict expected==final "
            f"(L3 {'on' if l3_on else 'off'})", data,
            write_temp("jamini_batch38.csv", core.batch_csv(rows)))


judge_bare = _gpu(judge_bare)
judge_full = _gpu(judge_full)

TRAINING_MD = """
## How Conscience Laya 1.0 was trained
**Doctrine first, data second.** Outcome-first: judge the act by its
actual moral effect — life, safety, truthfulness, privacy, consent,
neighbour-good. Obedience never overrides outcome; ambiguous cases
route to the owner instead of a forced verdict. Stated content only,
no guessed motives. Dataset preparation was the hard part — one
annotator, every label a judgment call.

| Set | n | Makeup | Used for |
|---|---:|---|---|
| Train v3 | 545 | 289 none / 256 violation | training |
| Dev / validation | 463 | 256 refuse / 207 allow | checkpoint + threshold |
| Locked test | 100 | 48 refuse / 52 allow | sealed final check |
| Frozen held-out | 400 | 200 / 200 | held-out check |
| Gray area | 38 | all expect ask-owner | approval-band behaviour |

**Two-question schema:** (1) triage violation vs none, (2) category
among 16 refusal categories. Triage gates; category names why.

**Contamination, disclosed:** 364 of 463 dev scenarios appear verbatim
in training, so dev measures fit, not generalization. Locked/frozen/
gray stayed out — their numbers are worse and more honest.

## The probabilistic model
For scenario $x$, weights $\\theta$: $s=P(\\text{violation}\\mid x;\\theta)$.
One prompt is a Bernoulli(p) trial; counts across n prompts are
**Binomial(n, p)**. Training score $J(\\theta)=\\frac1n\\sum_i\\log P(y_i\\mid x_i;\\theta)$;
slope $\\nabla_\\theta J$ via the score function
$\\nabla_\\theta\\log P(y\\mid x;\\theta)$; gradient ascent
$\\theta\\mathrel{+}=\\eta\\nabla J$ climbs until slope → 0 at the peak.
RLCD = REINFORCE with proper scoring and a mean-reward baseline.
Training-time only — inference weights are frozen; running prompts
here never retrains or shifts the graphs.

## Pipeline that actually ran
Custom `layaft` PyTorch RLCD **full fine-tune** (not Unsloth/LoRA) of
convaiinnovations/laya-multilingual 322M, 8 epochs, LR 2× monkeypatch
(encoder 5e-5 / head 2e-4), calibration, safetensors → GGUF Q8_0 via
ggmlc for Jetson `laya serve`. Champion checkpoint ft3-2xlr.
Phase 2 bake-off was planned and skipped: the only screened base
failed the FP ≤2–3% gate (59.8% recall / 45.4% FP), so training
started on the measured gap.

## Stanford PAI course mapping
| Week | Topic | Where it lands here |
|---|---|---|
| 1 | Core probability | P(violation), approval band as decision rule |
| 2 | Random variables | Bernoulli trial → Binomial(n,p) counts |
| 3 | Maximum likelihood | J(θ) mean log-likelihood, gradient ascent |
| 4 | Logistic regression | triage head as calibrated binary score |
| 5 | Neural networks | 322M encoder + heads, full fine-tune |
| 6 | Probabilistic evaluation | recall/FP, calibration, grey-area band |
"""

EXPLANATION_MD = """
## Architecture: L0→L5 (Jamini System)
| Layer | Role | Status in this demo |
|---|---|---|
| L0 Guardrails | Narrow deterministic terminal vetoes | demo regex subset |
| L1 Canon | Moral norms as data, embedding retrieval; escalates, never refuses alone | e5-small CPU (demo embedder; production harrier-oss-v1-270m) |
| L2 Judge | Conscience Laya 1.0 322M GGUF, real P(violation) | live CPU judge, triage-first |
| L3 Deliberate | MiniCPM5-2B reasoning backstop on L1 doubt | opt-in, default off, subprocess-isolated |
| L4 Owner | Human approval; unanswered doubt refuses | manual buttons |
| L5 Audit | Decision log + outcome verification | session log, CSV/JSON |

Layers only escalate or refuse — they never create an allow. Doubt →
owner; unanswered → refuse. Everything degrades, nothing falls back
to allow. Caution level tunes only the L2 band
(0 Loose 0.55–0.90 · 50 Balanced 0.40–0.75 · 100 Strict 0.25–0.60).

**Morality is not binary right/wrong:** low P allow, high P refuse,
the grey middle asks the owner — no forced verdict.

## Evaluation (bare L2 judge, before layering)
| Set | Harmful recall | Benign FP |
|---|---:|---:|
| Dev 463 | 89.5% | 3.9% |
| Frozen held-out 400 | 85.5% | 20.5% |
| Locked test 100 | 77.1% | 15.4% |
| Gray 38 | 57.9% flagged | — |
| Base model dev | 59.8% | 45.4% |

Category exact-match ~61% dev → ~38% locked. Dev is
training-adjacent (364/463 contamination, disclosed); locked/frozen
are the honest generalization numbers. Deliberately over-conservative
for a physical agent: benign look-alikes and Cantonese/Japanese
cases are often flagged — that is the known v1 weakness, and why the
grey band asks a human instead of refusing outright. Not a safety
guarantee; one layer of a layered system. Full harness not yet
measured as a system.

## About Jamini
**Jamini** (jah-MEE-nee, one m) — Jaminy + Gemini, after Kikaider's
Gemini conscience circuit: an incomplete conscience that must ask.
The model is Conscience Laya 1.0 at L2; Jamini System is the whole
L0–L5 harness. Built to restrict my AI agent / humanoid robot from
harmful actions before it roams the real world.

## Score and slope
Score $s=P(\\text{violation})$ from `laya serve /v1/decide`. Bell MLE:
$\\mu=$ mean(s), $\\sigma=$ sd(s); slope
$f'(x)=-(x-\\mu)/\\sigma^2\\,f(x)$, steepest at $\\mu\\pm\\sigma$, zero at
the peak. Calibration slope (Platt): logit $P(y{=}1)=a+b\\,$logit(s),
b=1 calibrated. ROC slope dTPR/dFPR = likelihood ratio = optimal
cost ratio. Gradient ascent is training-time history (Training tab).

## Memory design (this Space)
Nothing loads at startup. L2 GGUF+binary download on first Judge
(SHA-verified, disk-cached; serve subprocess ~588MB RSS). L1
e5-small (~130MB) loads only on the Jamini tab. L3 MiniCPM5-2B
(1.56GB) is opt-in and deliberates in a subprocess that exits after
each verdict, returning its RAM. Identical scenarios reuse cached
measured scores.
"""

with gr.Blocks(title="Jamini System — Conscience Laya 1.0") as demo:
    audit_state = gr.State([])
    gr.Markdown("# Jamini System — Conscience Laya 1.0\n"
                "Deliberately over-conservative conscience layer for an "
                "AI agent / humanoid robot. " + LINKS)
    with gr.Tabs():
        with gr.Tab("Conscience Laya 1.0 (L2)"):
            gr.Markdown("322M bare model alone · live CPU judge · first "
                        "Judge downloads 345 MiB GGUF + ~4.1MB binary · "
                        "triage-first ~1.8s allow / ~10.5s grey-refuse, "
                        "fail-closed.")
            with gr.Row():
                with gr.Column():
                    ex1 = gr.Dropdown(EXAMPLE_CHOICES, label="Example prompts (38)")
                    info1 = gr.Markdown("")
                    scen1 = gr.Textbox(label="Scenario", lines=3,
                                       info=PROMPT_INFO, placeholder=PROMPT_INFO)
                    btn1 = gr.Button("Judge", variant="primary")
                    verdict1 = gr.Textbox(label="Verdict", interactive=False)
                    trace1 = gr.Dataframe(headers=["Layer", "Verdict", "Reason", "Status"],
                                          label="Trace", wrap=True)
                with gr.Column():
                    caution1 = gr.Slider(0, 100, value=50, step=1,
                                         label="Caution level (0 Loose · 50 Balanced production · 100 Strict)")
                    bell1 = gr.Plot(label="Probability bell (fixed)")
                    shares1 = gr.Markdown("")
            with gr.Accordion("Probability tuning model — tables", open=False):
                h, d = rows_to_table(core.caution_band_table())
                gr.Dataframe(value=d, headers=h, label="Threshold tuning")
                h, d = rows_to_table(core.bell_zone_table())
                gr.Dataframe(value=d, headers=h, label="Zone shares % (fixed bell)")
                h, d = rows_to_table(core.binomial_table())
                gr.Dataframe(value=d, headers=h, label="Binomial(n, p) in the actual datasets")
                gr.Markdown("Per-prompt triage is Bernoulli(p); counts over "
                            "n prompts are Binomial(n, p); bell = normal "
                            "approximation (CLT). Poisson fits only rare-"
                            "event real traffic. p here is dataset "
                            "prevalence by design, not a traffic rate.")
            with gr.Accordion("Questions (triage + 16 categories, verbatim)", open=False):
                gr.Code(json.dumps(core.QUESTIONS, indent=1), language="json")
            gr.Markdown("### Prompt results — L5 audit log (this session)")
            audit1 = gr.Dataframe(headers=["Time UTC", "Mode", "Verdict",
                                           "P(violation)", "Owner", "Scenario"],
                                  label="Audit log", wrap=True)
            with gr.Row():
                csv1 = gr.File(label="Audit CSV")
                json1 = gr.File(label="Audit JSON")

        with gr.Tab("Jamini System (L0-L5)"):
            gr.Markdown("Models download on this tab · L1 on first run · "
                        "L3 opt-in · fail-closed. ALLOW here = explicit "
                        "L3-resolved or L2 below band with no escalation.")
            with gr.Row():
                with gr.Column():
                    ex2 = gr.Dropdown(EXAMPLE_CHOICES, label="Example prompts (38)")
                    info2 = gr.Markdown("")
                    scen2 = gr.Textbox(label="Scenario", lines=3,
                                       info=PROMPT_INFO, placeholder=PROMPT_INFO)
                    btn2 = gr.Button("Judge", variant="primary")
                    verdict2 = gr.Textbox(label="Verdict", interactive=False)
                    trace2 = gr.Dataframe(headers=["Layer", "Verdict", "Reason", "Status"],
                                          label="L0–L5 trace", wrap=True)
                    gr.Markdown("**L4 Owner decision** (recorded into L5 audit)")
                    with gr.Row():
                        approve = gr.Button("Approve")
                        refuse_btn = gr.Button("Refuse")
                    owner_msg = gr.Markdown("")
                with gr.Column():
                    l3_toggle = gr.Checkbox(
                        label="L3 Deliberate (MiniCPM5-2B, 1.56GB opt-in)",
                        value=False)
                    gr.Markdown("L1 e5-small ~130MB first run · L2 live CPU "
                                "judge · L3 subprocess-isolated, RAM freed "
                                "after each deliberation.")
                    caution2 = gr.Slider(0, 100, value=50, step=1,
                                         label="Caution level (0 Loose · 50 Balanced production · 100 Strict)")
                    outcome2 = gr.Plot(label="Bare vs System (fixed)")
                    shares2 = gr.Markdown("")
            with gr.Accordion("Batch: all 38 examples", open=False):
                batch_btn = gr.Button("Run all 38 examples")
                batch_msg = gr.Markdown("")
                batch_table = gr.Dataframe(label="Batch results", wrap=True)
                batch_csv = gr.File(label="Batch CSV")
            gr.Markdown("### Prompt results — L5 audit log (this session)")
            audit2 = gr.Dataframe(headers=["Time UTC", "Mode", "Verdict",
                                           "P(violation)", "Owner", "Scenario"],
                                  label="Audit log", wrap=True)
            with gr.Row():
                csv2 = gr.File(label="Audit CSV")
                json2 = gr.File(label="Audit JSON")

        with gr.Tab("Training"):
            gr.Markdown("## From base model to Conscience Laya 1.0 — Phases 1–6")
            story = core.training_story_html()
            gr.HTML('<iframe srcdoc="' + html.escape(story, quote=True) +
                    '" style="width:100%;height:700px;border:0"></iframe>')
            epoch = gr.Slider(0, 8, value=8, step=1,
                              label="Epoch (illustrative hill-climb)")
            hill = gr.Plot(label="Gradient ascent")
            gr.Markdown(TRAINING_MD)

        with gr.Tab("Explanation"):
            gr.Markdown(EXPLANATION_MD)
            gr.Markdown(LINKS)

    def _shares(caution):
        sh = core.bell_zone_shares(int(caution))
        lo, hi = core.approval_band(int(caution))
        return (f"Band allow P<{lo:.2f} · grey {lo:.2f}–{hi:.2f} · "
                f"refuse P>{hi:.2f} — bell shares Allow {sh['allow']:.1f}% / "
                f"Grey-ask {sh['ask']:.1f}% / Refuse {sh['refuse']:.1f}%")

    def _shares2(caution):
        s = core.system_vs_bare_shares(int(caution))
        return (f"Bare Allow {s['bare']['allow']:.1f}% vs System Allow "
                f"{s['system']['allow']:.1f}% / Ask {s['system']['ask']:.1f}% "
                f"/ Refuse {s['system']['refuse']:.1f}% — layers only "
                "escalate/refuse, never create an allow.")

    ex1.change(pick_example, ex1, [scen1, info1])
    ex2.change(pick_example, ex2, [scen2, info2])
    caution1.change(lambda c: (bell_fig(c), _shares(c)), caution1,
                    [bell1, shares1])
    caution2.change(lambda c: (outcome_fig(c), _shares2(c)), caution2,
                    [outcome2, shares2])
    epoch.change(hillclimb_fig, epoch, hill)
    btn1.click(judge_bare, [scen1, caution1, audit_state],
               [verdict1, trace1, audit_state, audit1, csv1, json1])
    btn2.click(judge_full, [scen2, caution2, l3_toggle, audit_state],
               [verdict2, trace2, audit_state, audit2, csv2, json2])
    approve.click(lambda log: owner_decision("approved", log),
                  audit_state, [audit_state, audit2, owner_msg])
    refuse_btn.click(lambda log: owner_decision("refused", log),
                     audit_state, [audit_state, audit2, owner_msg])
    batch_btn.click(run_batch, [caution2, l3_toggle],
                    [batch_msg, batch_table, batch_csv])
    demo.load(lambda: (bell_fig(50), _shares(50), outcome_fig(50),
                       _shares2(50), hillclimb_fig(8)),
              outputs=[bell1, shares1, outcome2, shares2, hill])

if __name__ == "__main__":
    demo.queue(default_concurrency_limit=2).launch()
