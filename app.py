"""Jamini System — entrypoint / router.

Page 1 (default): Bare Model (L2) — L2 Judge only, no downloads.
Page 2: Full Harness (L0-L5) — models download only there.
Plus Architecture / Evaluation / About pages. Shared code lives in
jamini_common.py; scenario, caution level, example filter and audit
log are shared session state across pages.
"""
import streamlit as st

import jamini_common as jc


def architecture_page():
    jc.init_state()
    jc.sidebar_examples()
    jc.header("Architecture — L0\u2192L5",
              "The layered system around Conscience Laya. "
              "Downloads happen only on the Full Harness page.")
    jc.architecture_tab()


def evaluation_page():
    jc.init_state()
    jc.sidebar_examples()
    jc.header("Evaluation — bare L2 judge",
              "Bare-model numbers, before layering. No downloads.")
    jc.evaluation_tab()


def about_page():
    jc.init_state()
    jc.sidebar_examples()
    jc.header("About Jamini",
              "Name, purpose, limitations, links. No downloads.")
    jc.about_tab()


def bare():
    jc.init_state()
    jc.sidebar_examples()
    jc.bare_page()


def main():
    st.set_page_config(page_title="Jamini System",
                       page_icon="\U0001f9ed", layout="wide")
    pages = [
        st.Page(bare, title="Bare Model (L2)", default=True),
        st.Page("pages/full_harness.py", title="Full Harness (L0-L5)"),
        st.Page(architecture_page, title="Architecture"),
        st.Page(evaluation_page, title="Evaluation"),
        st.Page(about_page, title="About"),
    ]
    st.navigation(pages).run()


if __name__ == "__main__":
    main()
