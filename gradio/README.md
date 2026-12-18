---
title: Jamini System Conscience Laya 1.0
emoji: 🧭
colorFrom: green
colorTo: green
sdk: gradio
app_file: app.py
pinned: false
license: apache-2.0
models:
  - OppaAI/conscience-laya-1.0-322M-GGUF
---

# Jamini System — Conscience Laya 1.0 (full Gradio demo)

Full parity with the Streamlit demo: tabs Conscience Laya 1.0 (L2) /
Jamini System (L0–L5) / Training / Explanation, 38 examples incl.
Cantonese/Japanese, Caution level, fixed bell + bare-vs-system graphs,
L0 terminal patterns, L1 e5-small canon, L2 live CPU judge, L3
MiniCPM5-2B opt-in, L4 owner, L5 audit CSV/JSON, batch-38,
probability/binomial tables, Training Phase 1–6 animation.

Memory-conscious: nothing loads at startup; models download/load
lazily on first use and cache on disk; L3 deliberates in a
subprocess that exits after each verdict, returning its RAM.

Deliberately over-conservative conscience layer for an AI agent /
humanoid robot. Morality is not binary right/wrong: low
P(violation) allow, high refuse, grey middle asks the owner —
unanswered doubt refuses.

First Judge downloads the 345 MiB GGUF from
[OppaAI/conscience-laya-1.0-322M-GGUF](https://huggingface.co/OppaAI/conscience-laya-1.0-322M-GGUF)
plus the static ggmlc `laya` CPU binary from the
[conscience-laya-demo `laya-cpu-v1` release](https://github.com/OppaAI/conscience-laya-demo/releases/tag/laya-cpu-v1),
both SHA-256 verified, then serves `laya serve` on localhost.
Triage-first decide: allow ~1.8s, grey/refuse ~10.5s at 2 CPU
threads (category head runs only when P >= band lo). No CUDA
binary yet — this runs on CPU even on a ZeroGPU Space, and the
`@spaces.GPU` decorator stays off unless `USE_ZEROGPU=1` is set,
so it does not burn ZeroGPU quota (free accounts: 5 min/day per
visitor) for no speed gain. Runtime failure fails closed; no
probability is invented, never a fake ALLOW.

This Space: https://huggingface.co/spaces/OppaAI/conscience-laya-demo
Streamlit version:
https://oppaai-agi-conscience-laya.streamlit.app/
Source: https://github.com/OppaAI/conscience-laya-demo (`gradio/`)
Dataset: https://huggingface.co/datasets/OppaAI/conscience-laya-1.0-dataset
