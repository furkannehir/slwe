"""Small shared Streamlit helpers (kept free of heavy imports)."""

import streamlit as st

from .figures import config as plot_config
from . import guide as explain


def how_to_read(key, table=explain.CHART):
    what, look = table[key]
    st.markdown(
        f"<div style='background:#f1f5f9;border-left:3px solid #2563eb;padding:.55rem .8rem;margin:.1rem 0 1.2rem 0;"
        f"font-size:.86rem;color:#334155'><b>How to read this</b><br>{what}<br><b>{look.split(':', 1)[0]}:</b>"
        f"{look.split(':', 1)[1] if ':' in look else look}</div>", unsafe_allow_html=True)


def show(fig, name):
    st.plotly_chart(fig, width="stretch", theme=None, config=plot_config(name))
