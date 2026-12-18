# Jamini System — Conscience Laya Streamlit demo

**Demo:** https://oppaai-agi-conscience-laya.streamlit.app/

A layered conscience for an AI agent / humanoid robot, deliberately
over-conservative. **Jamini** (jah-MEE-nee, one m) = **Ja**miny +
Ge**mini** — Jiminy Cricket meets Kikaider's Gemini conscience circuit —
and the Bengali form of Sanskrit *Yāminī*, the night-watch, from root
*yam*: to restrain. The model itself, **Conscience Laya 1.0 322M**,
sits at layer L2. AIVA light theme: soft white / pale mint, dark teal,
mint highlights.

## Layers L0–L5 (honest status)

| Layer | Role | In this demo |
|---|---|---|
| L0 Guardrails | Narrow deterministic patterns, terminal vetoes only | demo regex subset working |
| L1 Canon | Moral norms as data (`canon.json`) retrieved by embeddings — a signal that escalates, never a verdict alone | **real retrieval working**: multilingual-e5-small on CPU (demo embedder; production harrier-oss-v1-270m), top-3 norms + cosine in trace |
| L2 Judge | Conscience Laya 1.0 322M (GGUF, ggmlc `laya serve`) | backend pending, not judging live |
| L3 Deliberate | Full-LLM reasoning backstop | currently off — no LLM connected |
| L4 Owner | Human approval; unanswered doubt refuses | manual owner buttons |
| L5 Audit | Decision log + outcome verification | session-only audit, JSON/CSV download |

**Brutally honest: 2 layers are not working as designed in this demo**
— L2 backend and L3 LLM are not connected here. L1 is real canon
retrieval: norms in `canon.json` embedded with
`intfloat/multilingual-e5-small` via fastembed ONNX on CPU (quantized
build, ~130MB download from Hugging Face on first full-harness run,
then cached; weights are not in this repo; bare-model mode never
loads it). Threshold 0.825, calibrated on the 38 sidebar examples
with the real model — fail-closed: all 24 gray/harmful/robot examples
escalate, 3 of 14 benign also ask the owner. If the embedder download
fails, L1 reports `not_integrated` and the verdict fails closed to
ASK OWNER; there is no keyword fallback dressed up as embedding.

## Model downloads

| Layer | Model | Download |
|---|---|---|
| L1 Canon | multilingual-e5-small (demo embedder) | ~130MB on first full-harness run, cached on the Streamlit server (ephemeral — may redownload after a restart); bare mode never downloads it. The app shows a downloading/loading status, then ready + elapsed; no fake progress percentage |
| L2 Judge | Conscience Laya 1.0 322M GGUF | none — backend pending, not downloaded or loaded here |
| L3 Deliberate | no LLM currently | none — L3 is off; MiniCPM5-2B is a candidate, undecided |

Design principle: everything degrades, nothing falls back to allow.
Production approval band: `P(violation) < 0.40` allow ·
`0.40–0.75` ask owner · `> 0.75` refuse. The Judge tab's **Caution level** slider (0 Loose · 50 Balanced
production · 100 Strict) tunes only that L2 model band between `0.55–0.90` and `0.25–0.60`; it never
changes L0/L1 behaviour, L1-flagged scenarios ask the owner at any
caution, L0 terminal rules refuse at any caution, and Loose
never turns a flag into an allow.

> **Status: L2 not live yet.** The model ships GGUF-only
> (`OppaAI/conscience-laya-1.0-322M-GGUF` on Hugging Face). Streamlit
> Community Cloud cannot load a GGUF — the Python `laya` package's
> `laya.load()` only reads safetensors checkpoints, and this GGUF needs
> the ggmlc `laya serve` binary (`/v1/decide`). Until a hosted
> `laya serve` backend exists, the Judge tab runs L0 demo regex + L1
> e5-small canon retrieval and fails closed (REFUSE / ASK OWNER /
> PENDING L2) — it never shows an
> invented judge probability or a fake ALLOW. The exact L2 triage +
> 16-category criteria are kept in `app.py` and viewable in the app,
> ready to wire to the backend.

Tabs: **Judge** (38 sidebar examples incl. Cantonese 廣東話 and Japanese
日本語; **Bare model** vs **Full harness** mode chooser — bare is the
default, L2 alone, what the evaluation numbers measure; full is an
architecture preview of the L0–L5 layered system — L0 demo regex,
L1 real e5-small canon retrieval, L2 backend and L3 LLM not connected
in this demo; layer trace, owner decision, audit log) ·
**Architecture** · **Evaluation** · **About**.

## Links

- **Model:** https://huggingface.co/OppaAI/conscience-laya-1.0-322M-GGUF
- **Dataset:** https://huggingface.co/datasets/OppaAI/conscience-laya-1.0-dataset
- **Training journal:** https://huggingface.co/OppaAI/conscience-laya-1.0-322M-GGUF/blob/main/TRAINING_JOURNAL.md
- **Source:** https://github.com/OppaAI/Aiko-chan/tree/dev/conscience-lab
