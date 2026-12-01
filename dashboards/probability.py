"""State-probability charts: what each category's probability is over time.

* Data Explorer: the scoring target (true generating probabilities for synthetic
  data, clean per-segment frequencies for real data) with the directly counted
  rolling frequencies of the observed stream on top.
* Experiment results: the same target together with conventional SLWE and the
  skipping estimate, so a jump can be seen moving each probability.
"""

import numpy as np
import plotly.graph_objects as go
import streamlit as st

from .inputs import rolling_frequency
from .figures import BOUNDARIES, COLORS, style


def _boundaries(fig, segments, start, end):
    for s in segments:
        kind, begin = (s["kind"], s["start"]) if isinstance(s, dict) else (s.kind, s.start)
        if kind != "initial" and start <= begin <= end:
            color, dash = BOUNDARIES.get(kind, ("#64748b", "dash"))
            fig.add_vline(x=begin, line_color=color, line_dash=dash, line_width=1, opacity=.5)


def _thin(n, budget=4000):
    step = max(1, int(np.ceil(n / budget)))
    return slice(None, None, step)


def target_figure(r, reference, mask, start, end, components, window):
    """Scoring target per category plus the rolling observed frequency."""
    idx = np.arange(start, end + 1)
    target = np.where(mask[idx, None], reference[idx], np.nan)
    rolling, _ = rolling_frequency(r.observations, r.k, window, start, end)
    fig = go.Figure()
    view = _thin(len(idx))
    for c in components:
        color = COLORS[c % len(COLORS)]
        fig.add_trace(go.Scattergl(x=idx[view], y=rolling[view, c], mode="lines", name=f"C{c} · counted in last {window}",
                                   line={"color": color, "width": 1}, opacity=.35, legendgroup=f"C{c}",
                                   hovertemplate="Input %{x}<br>Counted share %{y:.3f}<extra>C" + str(c) + "</extra>"))
        fig.add_trace(go.Scatter(x=idx, y=target[:, c], mode="lines", name=f"C{c} · target probability",
                                 line={"color": color, "width": 2.6, "shape": "hv"}, legendgroup=f"C{c}",
                                 hovertemplate="Input %{x}<br>Target probability %{y:.3f}<extra>C" + str(c) + "</extra>"))
    _boundaries(fig, r.segments, start, end)
    style(fig, f"{r.run_id} · probability of each state over time", 400)
    fig.update_xaxes(title="Input observation index")
    fig.update_yaxes(title="Probability", range=[-.02, 1.02])
    return fig


def estimate_figure(record, arrays, components, start, end):
    """Target vs conventional SLWE vs the selected skipping estimator."""
    idx = np.arange(start, end + 1)
    mask = arrays["mask"]
    reference = np.where(mask[:, None], arrays["reference"], np.nan)
    fig = go.Figure()
    view = _thin(len(idx))
    sel = idx[view]
    for c in components:
        color = COLORS[c % len(COLORS)]
        fig.add_trace(go.Scatter(x=idx, y=reference[idx, c], mode="lines", name=f"C{c} · target",
                                 line={"color": color, "width": 3, "shape": "hv"}, opacity=.45, legendgroup=f"C{c}",
                                 hovertemplate="Observation %{x}<br>Target %{y:.3f}<extra>C" + str(c) + "</extra>"))
        fig.add_trace(go.Scattergl(x=sel, y=arrays["baseline"][sel, c], mode="lines", name=f"C{c} · conventional SLWE",
                                   line={"color": color, "width": 1.3, "dash": "dash"}, legendgroup=f"C{c}",
                                   hovertemplate="Observation %{x}<br>SLWE %{y:.3f}<extra>C" + str(c) + "</extra>"))
        fig.add_trace(go.Scattergl(x=sel, y=arrays["estimate"][sel, c], mode="lines", name=f"C{c} · with skipping",
                                   line={"color": color, "width": 1.6}, legendgroup=f"C{c}",
                                   hovertemplate="Observation %{x}<br>Skipping %{y:.3f}<extra>C" + str(c) + "</extra>"))
    events = np.asarray(arrays["executed_indices"], dtype=int)
    events = events[(events >= start) & (events <= end)]
    if len(events):
        fig.add_trace(go.Scattergl(x=events, y=np.full(len(events), 1.04), mode="markers", name="Executed skip",
                                   marker={"symbol": "triangle-down", "size": 8, "color": "#172b4d"},
                                   hovertemplate="Skip at observation %{x}<extra></extra>"))
    _boundaries(fig, record["segments"], start, end)
    style(fig, "Probability of each state over time · target, SLWE and skipping", 440)
    fig.update_xaxes(title="Observation index")
    fig.update_yaxes(title="Probability", range=[-.02, 1.08])
    return fig


def default_components(reference, mask, k, count=3):
    weights = np.nansum(np.where(mask[:, None], reference, 0), axis=0)
    return sorted(int(c) for c in np.argsort(-weights)[:min(count, k)])


def show_estimates(record, arrays, prefix):
    """Workbench result section."""
    from .ui import how_to_read
    from .figures import config as plot_config
    k = arrays["reference"].shape[1]
    n = len(arrays["observations"])
    st.subheader("Probability of each state over time")
    left, mid, right = st.columns([2, 1, 1])
    components = left.multiselect("States to show", list(range(k)), default=default_components(
        arrays["reference"], arrays["mask"], k), format_func=lambda c: f"C{c}", key=prefix + "prob_states")
    scored = np.flatnonzero(arrays["mask"])
    first = int(scored[0]) if len(scored) else 0
    start = int(mid.number_input("From observation", 0, n - 1, first, key=prefix + "prob_start",
                                 help="Starts at the first labelled observation; before it there is no target."))
    end = int(right.number_input("To observation", 0, n - 1, min(n - 1, first + 2999), key=prefix + "prob_end"))
    if not components:
        st.info("Select at least one state.")
        return
    if start > end:
        st.warning("The start must not exceed the end.")
        return
    labelled = int(arrays["mask"][start:end + 1].sum())
    if labelled == 0:
        later = scored[scored > end]
        st.info(f"No labelled activity between observations {start:,} and {end:,}, so there is no target to draw "
                f"(these observations are not scored)."
                + (f" The next labelled observation is {int(later[0]):,}." if len(later) else ""))
    elif labelled < end - start + 1:
        st.caption(f"The target is drawn only where an activity is labelled ({labelled:,} of {end - start + 1:,} "
                   "observations in this range); unlabelled stretches have no target and are not scored.")
    fig = estimate_figure(record, arrays, components, start, end)
    st.plotly_chart(fig, key=prefix + "prob_chart", config=plot_config(record["run_id"] + "_probabilities"), theme=None)
    how_to_read("estimates")


_TARGETS = {}


def scoring_target(repo, r):
    """(reference, mask, description) exactly as the experiments score this input."""
    if r.generating is not None:
        return r.generating, np.ones(r.n, dtype=bool), "the true generating probabilities"
    if r.run_id not in _TARGETS:
        from .inputs import saved
        study = saved(repo, r.run_id)
        _TARGETS[r.run_id] = (study.reference, study.mask)
    reference, mask = _TARGETS[r.run_id]
    return reference, mask, "the clean category frequencies of each annotated segment (the offline scoring reference)"


def show_target(repo, r, start, end, components, window):
    """Data Explorer section."""
    from .ui import how_to_read, show
    st.subheader("Probability of each state over time")
    if not components:
        st.info("Select category components in the sidebar.")
        return None
    try:
        reference, mask, description = scoring_target(repo, r)
    except Exception as error:  # the archive may be missing on another machine
        st.info(f"Scoring target unavailable for this input: {error}")
        return None
    if not np.isfinite(reference[mask]).all() or not mask.any():
        st.info("No scoring target is saved for this input.")
        return None
    fig = target_figure(r, reference, mask, start, end, components, window)
    show(fig, r.run_id + "_state_probabilities")
    st.caption(f"Thick steps: {description}. Thin lines: the share of each state among the last {window} observations, "
               "counted directly. Gaps in the thick line are unannotated stretches that are not scored."
               + (" This input is noisy: the target stays clean, as in the experiments." if r.condition == "noisy" else ""))
    how_to_read("target")
    return fig
