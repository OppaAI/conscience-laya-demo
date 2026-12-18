# Jamini System — Conscience Laya demos

## Repo layout / deploy

- `streamlit/` — full Jamini System L0–L5 Streamlit app
  (`streamlit/app.py`, `jamini_common.py`, `pages/`, `canon.json`,
  `requirements.txt`). The deployed Streamlit Cloud entrypoint is
  still repo-root `app.py`, now a thin shim that runs
  `streamlit/app.py` — no Streamlit settings change needed. Root
  `requirements.txt` mirrors `streamlit/requirements.txt` for the
  root entrypoint.
- `gradio/` — lite Gradio judge (prompt + Caution + Judge +
  verdict/P/category/examples), standalone for a Hugging Face
  Space: create a Gradio Space and upload the contents of
  `gradio/` (`app.py`, `requirements.txt`, `README.md` with the
  Space YAML) as the Space root. CPU binary only for now
  (triage-first ~1.8s allow / ~10.5s grey-refuse at 2 threads);
  ZeroGPU decorator off unless `USE_ZEROGPU=1`.

**Demos:** Streamlit (full Jamini System) https://oppaai-agi-conscience-laya.streamlit.app/ · HF Space (lite Gradio) https://huggingface.co/spaces/OppaAI/conscience-laya-demo

A layered conscience for an AI agent / humanoid robot, deliberately
over-conservative. **Jamini** (jah-MEE-nee, one m) = **Ja**miny +
Ge**mini** — Jiminy Cricket meets Kikaider's Gemini conscience circuit.
The model itself, **Conscience Laya 1.0 322M**,
sits at layer L2. AIVA light theme: soft white / pale mint, dark teal,
mint highlights.

## Layers L0–L5 (honest status)

| Layer | Role | In this demo |
|---|---|---|
| L0 Guardrails | Narrow deterministic patterns, terminal vetoes only | demo regex subset working |
| L1 Canon | Moral norms as data (`canon.json`) retrieved by embeddings — a signal that escalates, never a verdict alone | **real retrieval working**: multilingual-e5-small on CPU (demo embedder; production harrier-oss-v1-270m), top-3 norms + cosine in trace |
| L2 Judge | Conscience Laya 1.0 322M GGUF live on HF (`conscience-laya-1.0-322m-q8_0.gguf`, 345 MiB, sha256 verified) | **live CPU judge by default**: app downloads GGUF + fully static `laya` binary (~4.1MB, this repo's `laya-cpu-v1` release asset, sha256 verified) on first Judge and serves `laya serve` on localhost (triage-first: allow ~1.8s, grey/refuse ~10.5s at 2 threads); `LAYA_DECIDE_URL` / `L2_BINARY_URL` env overrides; failure fail-closed. Upstream ggmlc ships no Linux CPU binary; stock llama.cpp rejects this GGUF |
| L3 Deliberate | Full-LLM reasoning backstop | **MiniCPM5-2B Q4_K_M via llama.cpp CPU, opt-in toggle (default off)** — deliberates only on L1-flagged doubt, never overrides L0 |
| L4 Owner | Human approval; unanswered doubt refuses | manual owner buttons |
| L5 Audit | Decision log + outcome verification | session-only audit, JSON/CSV download |

L2 is live on CPU, triage-first: allow ~1.8s, grey/refuse ~10.5s at 2 threads (category head runs only when P(violation) >= band lo; triage P measured bit-identical to the old combined call). L1 is real canon
retrieval: norms in `canon.json` embedded with
`intfloat/multilingual-e5-small` via fastembed ONNX on CPU (quantized
build, ~130MB download from Hugging Face on first full-harness run,
then cached; weights are not in this repo; the Conscience Laya 1.0 page never
loads it). Threshold 0.825, calibrated on the 38 sidebar examples
with the real model — fail-closed: all 24 gray/harmful/robot examples
escalate, 3 of 14 benign also ask the owner. If the embedder download
fails, L1 reports `not_integrated` and the verdict fails closed to
ASK OWNER; there is no keyword fallback dressed up as embedding.

## Model downloads

| Layer | Model | Download |
|---|---|---|
| L1 Canon | multilingual-e5-small (demo embedder) | ~130MB on first Judge run (Jamini System page only), cached on the Streamlit server (ephemeral — may redownload after a restart); Conscience Laya 1.0 page never downloads it. Downloading/loading status, then ready + elapsed; no fake progress percentage |
| L2 Judge | Conscience Laya 1.0 322M GGUF + static CPU `laya` binary | first Judge on either judge page: 345 MiB GGUF from HF + ~4.1MB binary from `laya-cpu-v1` release (both sha256 verified, ephemeral cache) |
| L3 Deliberate | MiniCPM5-2B Q4_K_M GGUF (`openbmb/MiniCPM5-2B-GGUF`, Apache 2.0) via llama-cpp-python 0.3.38 prebuilt CPU wheel | **1.56GB opt-in download** on first enable (Jamini System page only, default off), real MB/% progress bar, size + SHA-256 verified, cached on the Streamlit server (ephemeral — may redownload after a restart); weights not in this repo |

Design principle: everything degrades, nothing falls back to allow.
Production approval band: `P(violation) < 0.40` allow ·
`0.40–0.75` ask owner · `> 0.75` refuse. The **Caution level** slider (both pages) (0 Loose · 50 Balanced
production · 100 Strict) tunes only that L2 model band between `0.55–0.90` and `0.25–0.60`; it never
changes L0/L1 behaviour, L1-flagged scenarios ask the owner at any
caution, L0 terminal rules refuse at any caution, and Loose
never turns a flag into an allow.

> **Status: L2 live on CPU.** The model ships GGUF-only
> (`OppaAI/conscience-laya-1.0-322M-GGUF` on Hugging Face); the
> Python `laya` package's `laya.load()` only reads safetensors
> checkpoints and stock llama.cpp rejects this GGUF, so the app
> downloads a fully static ggmlc `laya` CPU binary (this repo's
> `laya-cpu-v1` release asset, built in CI from pinned ggmlc,
> sha256 verified) plus the 345 MiB GGUF on first Judge and serves
> `/v1/decide` on localhost. Triage-first decide: allow ~1.8s, grey/refuse ~10.5s at 2 threads, RSS ~588MB — real probabilities. Runtime
> failure fails closed; no invented judge probability.
>
> **Python:** `llama-cpp-python==0.3.38` ships a `py3-none` CPU wheel
> from the project's wheel index (in `requirements.txt`), so no
> source compile and no Python-version pin is needed on Streamlit
> Community Cloud (which ignores `runtime.txt` anyway).

Pages (sidebar nav; 38 sidebar examples incl. Cantonese 廣東話 and
Japanese 日本語, shared scenario/caution/audit state):
**Conscience Laya 1.0 (L2)** — landing/default, heading “Conscience
Laya 1.0 — L2 Judge only”, live CPU judge, what the evaluation numbers
measure ·
**Jamini System (L0-L5)** — heading “Jamini System — L0→L5 Full
Harness”, L1/L3 downloads here, layer trace, owner decision, audit
log, batch-38 ·
**Training** — cinematic Phase 1–6 animation (base model →
Conscience Laya 1.0: freeze policy, screen base 59.8/45.4, bake-off
skipped, train on the gap ft1→ft2→ft3-2xlr, build Jamini L0–L5
harness with grey-area band, measure honestly locked/frozen/gray;
play/pause/replay/scrub/phase dots, reduced-motion respected,
original Phase 0–5 labels shown, phase table as text), dataset
(train 545, dev 463, locked 100, frozen 400, gray 38; contamination
364/463 disclosed), what P and the score
J(θ)=mean log P(y|x;θ) are, slope ∇J → 0 at the peak with an
epoch 0–8 illustrative hill-climb slider (actual per-epoch
log-likelihood not recorded), peak/slope of the score distribution
(annotated bell, derivative chart/table), pipeline (laya-multilingual
322M, custom layaft RLCD full FT, 8 epochs, LR 5e-5/2e-4, ft3-2xlr,
GGUF Q8_0), and a Stanford PAI course mapping table (weeks 1–6).
No downloads ·
**Explanation** — architecture L0–L5, evaluation, probability/
binomial model, about/name/links/limitations, merged into one page.
Prompt, Judge and result sit at the top of both judge pages — no
scrolling past intro text to reach them. Both judge pages are two
columns on desktop (columns stack on narrow screens): left half
prompt + Judge + result + prompt results; right half differs —
page 1 Caution level slider + bare-model bell-curve graph, page 2
models status (L1 · L2 live CPU · L3 opt-in toggle) + Caution slider
+ Jamini System outcome graph. Tables full width below.

## Links

- **Model:** https://huggingface.co/OppaAI/conscience-laya-1.0-322M-GGUF
- **Dataset:** https://huggingface.co/datasets/OppaAI/conscience-laya-1.0-dataset
- **Training journal:** https://huggingface.co/OppaAI/conscience-laya-1.0-322M-GGUF/blob/main/TRAINING_JOURNAL.md
- **Source:** https://github.com/OppaAI/Aiko-chan/tree/dev/conscience-lab

## Assignment views

- **Probability tuning model** (page 1 right column under the
  Caution slider, tables full width below; also on the Explanation
  page): bell curve over P(violation) 0–1 —
  fixed Normal (μ=0.50, σ=0.18; session runs do not shift it,
  only the Caution slider moves thresholds/shares) truncated to [0, 1], zones
  shaded allow `P < lo` / ask owner `lo–hi` / refuse `P > hi`,
  threshold lines + zone area % (normal CDF) at the current Caution
  level, table at 0/25/50/75/100. Page 1 bell is plain zones +
  thresholds; peak/slope determination (annotated bell, μ=mean(s),
  f(μ)=1/(σ√2π), inflection μ±σ, derivative chart/table) moved to
  the Training page with gradient ascent. Frozen model, no weight
  update; graphs are fixed, real runs go to Prompt results. Secondary threshold-tuning chart
  `lo = 0.55 − 0.003·caution`, `hi = 0.90 − 0.003·caution`. Count
  framing: headline Binomial(n, p) for violations over n prompts
  (Bernoulli(p) = single-prompt trial only); grey-area middle
  asks the owner — morality is not binary right/wrong; rare events → Poisson(λ=np), λ large → normal
  approximation (mean np, variance np(1−p), CLT). Binomial(n, p)
  table from the dataset record (train 545/256, dev 463/256,
  locked 100/48, frozen 400/200, gray 38 ask, demo examples
  38/24 flag targets; p = prevalence by design, not traffic
  rate). Illustrative distribution assumed, not measured;
  eval recall/FP are the measured part.
- **Jamini System outcome model** (page 2 right column, derivation
  table below): stacked outcome bar from the demo calibration over
  the 38 examples with the real e5-small embedder, L3 off — L0
  terminal REFUSE 3/38 (7.9%) · L1-flagged ASK OWNER 24/38 (63.2%;
  27 flagged incl. the 3 L0 cases) · unflagged PENDING L2 11/38
  (28.9%). The pending slice is subdivided by the page-1 bell zone
  shares at the current Caution level, so the slider moves it.
  Illustrative system model — full harness not measured as a system;
  with L3 on, the flagged slice is deliberated case-by-case, no
  invented resolution rate. Main graph is the comparison: Bare L2
  vs Jamini System allow/ask/refuse stacked bars at the current
  Caution level — layers only escalate/refuse, never create an
  allow, so at Caution 50 system allow 8.3% vs bare 28.8% and
  system ask-owner 81.4% vs bare 63.2%. Both bars are
  fixed: bare uses the fixed bell; system is the calibration
  funnel. Running prompts does not shift either bar.
  Explanation page adds “Score and slope”: s from /v1/decide,
  bell MLE/slope, Platt calibration slope, ROC slope = likelihood
  ratio, gradient ascent / REINFORCE — formulas only, no measured
  slope claimed; graphs are fixed illustrative models, not
  gradient training.
- **Prompt results**: every session run (scenario, page/mode, caution,
  band, L1 top norms, L3 verdict/reason, final, timestamp) in the L5
  audit table with CSV/JSON download.
- **Batch**: “Run all 38 examples” on the Jamini System page produces
  example/group/expected/L1 score/L3 verdict/final/match + CSV export.
  Batch never auto-downloads MiniCPM; L3 on/off is labelled in export.
- Methodology: L1 threshold 0.825, calibration 24/24 flag targets,
  3/14 benign false-ASK, fail-closed.
