"""Page 2: Jamini System — L0→L5 Full Harness. Downloads only here.

Sidebar label comes from this filename via st.navigation in app.py is
not used; Streamlit's pages/ mechanism labels it from the filename, so
the heading inside carries the full title. When run standalone (tests)
it sets its own page config; under the multipage app the entrypoint
already did, so that call is guarded.
"""
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import jamini_common as jc  # noqa: E402


def main():
    try:
        st.set_page_config(page_title="Jamini System \u2014 L0\u2192L5 Full Harness",
                           page_icon="\U0001f9ed", layout="wide")
    except st.errors.StreamlitAPIException:
        pass  # entrypoint already set it
    jc.init_state()
    jc.sidebar_examples()
    jc.full_page()


if __name__ == "__main__":
    main()
