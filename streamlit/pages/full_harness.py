"""Page 2: Jamini System — L0→L5 Full Harness. Downloads only here.

Sidebar label comes from this filename via st.navigation in app.py is
not used; Streamlit's pages/ mechanism labels it from the filename, so
the heading inside carries the full title. When run standalone (tests)
it sets its own page config; under the multipage app the entrypoint
already did, so that call is guarded.
"""
import importlib
import sys
from pathlib import Path

import streamlit as st

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

import jamini_common as jc  # noqa: E402

# Streamlit Cloud hot-reloads this entrypoint on push but can keep the
# previously imported jamini_common in sys.modules, so a new entrypoint
# may run against a stale shared module (2026-12-17: Training crashed
# on a missing training_sections while the landing still showed the
# old peak/slope panel and Explanation still said "Three pages").
# Reload the shared module whenever its version marker does not match;
# bump _JC_VERSION together with MODULE_VERSION in jamini_common.py.
_JC_VERSION = "training-pai-concepts-l2-7"
if getattr(jc, "MODULE_VERSION", None) != _JC_VERSION:
    jc = importlib.reload(jc)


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
