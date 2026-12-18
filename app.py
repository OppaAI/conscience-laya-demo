"""Jamini System — entrypoint / router.

Page 1 (default): Conscience Laya 1.0 (L2) — L2 Judge only, no downloads.
Page 2: Jamini System (L0-L5) — models download only there.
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
              "Downloads happen only on the Jamini System (L0-L5) page.")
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
    pages = [
        st.Page(bare, title="Conscience Laya 1.0 (L2)", default=True),
        st.Page("pages/full_harness.py", title="Jamini System (L0-L5)"),
        st.Page(architecture_page, title="Architecture"),
        st.Page(evaluation_page, title="Evaluation"),
        st.Page(about_page, title="About"),
    ]
    nav = st.navigation(pages)
    browser_titles = {
        "Conscience Laya 1.0 (L2)": "Conscience Laya 1.0 \u2014 L2 Judge only",
        "Jamini System (L0-L5)": "Jamini System \u2014 L0\u2192L5 Full Harness",
    }
    st.set_page_config(
        page_title=browser_titles.get(nav.title, "Jamini System"),
        page_icon="\U0001f9ed", layout="wide")
    nav.run()


if __name__ == "__main__":
    main()
