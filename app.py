"""Root shim — existing Streamlit Cloud deployment entrypoint.

The real app lives in streamlit/app.py (repo split 2026-12-17:
streamlit/ + gradio/). This shim keeps the deployed entrypoint
(app.py at repo root) working with no Streamlit settings change:
it puts streamlit/ on sys.path (appended, so the installed
streamlit package still wins over the streamlit/ directory) and
runs streamlit/app.py as __main__.
"""
import runpy
import sys
from pathlib import Path

_HERE = Path(__file__).resolve().parent
_APP_DIR = _HERE / "streamlit"
if str(_APP_DIR) not in sys.path:
    sys.path.append(str(_APP_DIR))

runpy.run_path(str(_APP_DIR / "app.py"), run_name="__main__")
