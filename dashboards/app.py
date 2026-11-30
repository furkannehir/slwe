"""SLWE research dashboard: one app, two sections.

Data         Explorer · Comparison · Dataset Guide · Noise Lab    (input data only, no estimators)
Experiments  Runner · Noise Sweep · Comparison · Saved runs       (SLWE vs skipping, scored and saved)

    streamlit run dashboards/app.py
"""

from pathlib import Path
import sys

REPO = Path(__file__).resolve().parents[1]
if str(REPO) not in sys.path:
    sys.path.insert(0, str(REPO))

import streamlit as st  # noqa: E402

from dashboards.inputs import InputError, InputRepository  # noqa: E402


@st.cache_resource
def repository():
    return InputRepository()


def guarded(render, *needs):
    """Wrap a page so missing data or a bad setting shows a message instead of a traceback."""
    def page():
        try:
            from dashboards.workbench.runner import store
            args = [repository() if n == "repo" else store() for n in needs]
            render(*args)
        except FileNotFoundError as exc:
            st.error(f"Data not found: {exc}. Prepare it once with "
                     "`python -m datasets.prepare.from_legacy <old pearl folder>`.")
        except (InputError, ValueError, OSError, KeyError, RuntimeError) as exc:
            st.error(f"Operation failed: {exc}")
    page.__name__ = render.__name__
    return page


def main():
    st.set_page_config(page_title="SLWE research dashboard", page_icon="📊", layout="wide",
                       initial_sidebar_state="expanded")
    st.markdown("<style>.block-container{padding-top:2.2rem;max-width:1650px}"
                "section[data-testid='stSidebar']{border-right:1px solid #e2e8f0}</style>", unsafe_allow_html=True)
    from dashboards.explorer import comparison as data_comparison, explorer
    from dashboards.noise_pages import dataset_guide, noise_lab
    from dashboards.workbench.runner import comparison as run_comparison, history, runner
    from dashboards.workbench.sweep_page import noise_sweep
    pages = {
        "Data": [
            st.Page(guarded(explorer, "repo"), title="Explorer", url_path="explorer", default=True),
            st.Page(guarded(data_comparison, "repo"), title="Data Comparison", url_path="data-comparison"),
            st.Page(guarded(dataset_guide, "repo"), title="Dataset Guide", url_path="dataset-guide"),
            st.Page(guarded(noise_lab, "repo"), title="Noise Lab", url_path="noise-lab"),
        ],
        "Experiments": [
            st.Page(guarded(runner, "repo", "store"), title="Runner", url_path="runner"),
            st.Page(guarded(noise_sweep, "repo"), title="Noise Sweep", url_path="noise-sweep"),
            st.Page(guarded(run_comparison, "store"), title="Run Comparison", url_path="run-comparison"),
            st.Page(guarded(history, "store"), title="Saved Runs", url_path="saved-runs"),
        ],
    }
    st.navigation(pages, position="top").run()


if __name__ == "__main__":
    main()
