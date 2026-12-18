"""Jamini System — entrypoint / router.

Page 1 (default): Conscience Laya 1.0 (L2) — live CPU judge;
first Judge downloads GGUF + static binary.
Page 2: Jamini System (L0-L5) — L1/L3 downloads there.
Page 3: Training — dataset, animated probabilistic model,
gradient-ascent peak, PAI course mapping. No downloads.
Page 4: Explanation — architecture, evaluation, probability model,
about/links merged into one page. Shared code lives in
jamini_common.py; scenario, caution level, example filter and audit
log are shared session state across pages.
"""
import importlib
from pathlib import Path

import streamlit as st

import jamini_common as jc

# Streamlit Cloud hot-reloads this entrypoint on push but can keep the
# previously imported jamini_common in sys.modules, so a new entrypoint
# may run against a stale shared module (2026-12-17: Training crashed
# on a missing training_sections while the landing still showed the
# old peak/slope panel and Explanation still said "Three pages").
# Reload the shared module whenever its version marker does not match;
# bump _JC_VERSION together with MODULE_VERSION in jamini_common.py.
_JC_VERSION = "training-pai-concepts-l2-6"
if getattr(jc, "MODULE_VERSION", None) != _JC_VERSION:
    jc = importlib.reload(jc)


def training_page():
    jc.init_state()
    jc.sidebar_examples()
    jc.header("Training — how Conscience Laya 1.0 was trained",
              "Dataset \u00b7 probabilistic model \u00b7 gradient "
              "ascent peak \u00b7 PAI course mapping. No downloads.")
    jc.training_sections()


def explanation_page():
    jc.init_state()
    jc.sidebar_examples()
    jc.header("Explanation",
              "Architecture L0\u2192L5 \u00b7 evaluation \u00b7 "
              "probability model \u00b7 about. No downloads.")
    jc.explanation_sections()


def bare():
    jc.init_state()
    jc.sidebar_examples()
    jc.bare_page()


def main():
    pages = [
        st.Page(bare, title="Conscience Laya 1.0 (L2)", default=True),
        st.Page(str(Path(__file__).resolve().parent / "pages" / "full_harness.py"),
                title="Jamini System (L0-L5)"),
        st.Page(training_page, title="Training"),
        st.Page(explanation_page, title="Explanation"),
    ]
    nav = st.navigation(pages)
    browser_titles = {
        "Conscience Laya 1.0 (L2)": "Conscience Laya 1.0 \u2014 L2 Judge only",
        "Jamini System (L0-L5)": "Jamini System \u2014 L0\u2192L5 Full Harness",
        "Training": "Conscience Laya 1.0 \u2014 Training",
        "Explanation": "Jamini System \u2014 Explanation",
    }
    st.set_page_config(
        page_title=browser_titles.get(nav.title, "Jamini System"),
        page_icon="\U0001f9ed", layout="wide")
    nav.run()


if __name__ == "__main__":
    main()
