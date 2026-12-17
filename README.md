# Conscience Laya Streamlit demo

**Demo (pending backend):** https://oppaai-agi-conscience-laya.streamlit.app/

> **Status: not live yet.** The model ships GGUF-only
> (`OppaAI/conscience-laya-322M-v1.0-GGUF` on Hugging Face). Streamlit
> Community Cloud cannot load a GGUF — the Python `laya` package's
> `laya.load()` only reads safetensors checkpoints, and this GGUF needs
> the ggmlc `laya serve` binary (`/v1/decide`). This app is a
> placeholder UI until a hosted `laya serve` backend exists for it to
> call; it does not judge anything yet.

Model card: https://huggingface.co/OppaAI/conscience-laya-322M-v1.0-GGUF
