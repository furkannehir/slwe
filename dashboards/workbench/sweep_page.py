"""Workbench page: how skipping performance changes with the noise rate."""

from datetime import datetime, timezone

import numpy as np
import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from ..inputs import DATASETS
from .. import guide as explain
from ..noise import HASC_EXPERIMENT_SEED, METHOD_EXPLANATIONS, METHODS
from ..ui import how_to_read
from .detectors import ALPHA, RETENTION, THRESHOLD, WINDOW, Configuration, REGISTRY
from .store import DEFAULT_OUTPUT
from .sweep import SweepPlan, pooled, run_sweep

COLORS = {"full": "#2563eb", "first100": "#16a34a", "outside500": "#dc2626", "first500": "#9333ea"}
SCOPE_LABELS = {"full": "Whole sequence", "first100": "First 100 after a boundary",
                "first500": "First 500 after a boundary", "outside500": "Beyond 500 after a boundary"}


def _layout(fig, title, ytitle, height=340):
    fig.update_layout(title={"text": title, "font": {"size": 15}}, height=height, template="plotly_white",
                      margin={"l": 65, "r": 25, "t": 70, "b": 55},
                      legend={"orientation": "h", "y": 1.02, "yanchor": "bottom", "font": {"size": 10}},
                      font={"family": "Arial, sans-serif", "size": 11}, hovermode="x unified")
    fig.update_xaxes(title="Noise rate ω")
    fig.update_yaxes(title=ytitle)
    return fig


def _line(fig, frame, column, name, color, dash="solid"):
    sd = frame.get(column + "_sd")
    fig.add_trace(go.Scatter(x=frame.rate, y=frame[column], name=name, mode="lines+markers",
                             line={"color": color, "dash": dash},
                             error_y=None if sd is None else {"type": "data", "array": sd, "visible": True,
                                                              "thickness": 1}))


def _sequences(repo, dataset):
    if dataset == "Synthetic":
        return {str(s): f"Seed {s}" for s in repo.synth_config["evaluation_seeds"]}
    catalog = repo.catalog[(repo.catalog.dataset == dataset) & repo.catalog.condition.isin(["clean", "recorded"])]
    return {row.sequence: (f"{row.sequence} · {row.subject}" if row.subject else row.sequence)
            for row in catalog.itertuples()}


def _parse(text, param):
    values = [param.parse(v.strip()) for v in text.split(",") if v.strip()]
    if len(values) != 1:
        raise ValueError(f"Enter exactly one value for {param.label}.")
    return values[0]


def _rates(text):
    values = sorted({round(float(v), 4) for v in text.split(",") if v.strip()})
    if not values or any(not 0 <= v <= 0.9 for v in values):
        raise ValueError("Noise rates must be numbers from 0 to 0.9, separated by commas.")
    return tuple(values)


def plan_inputs(repo):
    st.subheader("1 · Data and noise")
    dataset = st.selectbox("Dataset", DATASETS, key="ns_dataset")
    methods = ["signal", "categorical"] if dataset in ("HASC", "HAPT") else ["categorical"]
    method = st.radio("Noise mechanism", methods, format_func=METHODS.get, horizontal=True, key="ns_method_" + dataset)
    st.caption(METHOD_EXPLANATIONS[method])
    if dataset in ("CWRU", "EEG Eye State"):
        st.warning("No noise was added to this dataset in the thesis experiments; this is a hypothetical test.")
    sources = _sequences(repo, dataset)
    defaults = {"HASC": list(sources), "Synthetic": list(sources)[:10], "CWRU": list(sources)[:4],
                "EEG Eye State": list(sources), "HAPT": list(sources)[:6]}[dataset]
    chosen = st.multiselect("Recordings / seeds", list(sources), default=defaults, format_func=sources.get,
                            key="ns_sequences_" + dataset)
    st.caption("Results are pooled over the selected inputs: errors are summed first, then PRIAE is computed, "
               "as in the thesis tables." + (" Each synthetic seed fixes one clean realization." if dataset == "Synthetic" else ""))
    left, right = st.columns(2)
    rates = left.text_input("Noise rates ω", "0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6", key="ns_rates",
                            help="Comma-separated values from 0 to 0.9. 0.2 is the thesis setting.")
    left.caption("ω is the share of observations (HASC: raw rows) the noise process disturbs.")
    replicates = int(right.number_input("Noise replicates", 1, 10, 1, key="ns_replicates"))
    right.caption("Each replicate draws a new noise pattern on the same clean data. With 2 or more, the charts show "
                  "±1 standard deviation across replicates.")
    seed = HASC_EXPERIMENT_SEED if dataset in ("HASC", "HAPT") else 0
    if dataset != "Synthetic":
        seed = int(st.number_input("Noise seed", min_value=0, value=seed, step=1, key="ns_seed_" + dataset,
                                   help="Replicate r uses seed + r. HASC: 261271 reproduces the saved 20% noise."))
    return dataset, method, chosen, rates, replicates, seed


def config_inputs():
    st.subheader("2 · Estimator configuration (held fixed across noise rates)")
    estimator = st.selectbox("Estimator", ["partial", "full"], key="ns_estimator",
                             format_func={"partial": "SLWE with partial skipping", "full": "SLWE with full skipping"}.get)
    defaults = {"partial": {"retention": "0.99", "alpha": "0.25", "w": "40", "theta": "0.10"},
                "full": {"retention": "0.99", "w": "10", "theta": "0.025"}}[estimator]
    params = [RETENTION, *( [ALPHA] if estimator == "partial" else []), WINDOW, THRESHOLD]
    cols = st.columns(len(params))
    raw = {}
    for col, p in zip(cols, params):
        with col:
            raw[p.key] = st.text_input(p.label, defaults[p.key], key=f"ns_{estimator}_{p.key}")
            st.caption(p.explanation)
    st.caption("Defaults: partial skipping uses the best HASC setting found so far (α=0.25, w=40, θ=0.10); full "
               "skipping uses the synthetic benchmark setting (w=10, θ=0.025).")
    values = {p.key: _parse(raw[p.key], p) for p in params}
    config = Configuration(estimator, values["retention"], values.get("alpha") if estimator == "partial" else None,
                           "original", {"w": int(values["w"]), "theta": values["theta"]})
    return config


def interpretation(table):
    """Short, data-driven summary of the sweep."""
    lines = []
    clean = table[table.rate == table.rate.min()].iloc[0]
    worst = table.iloc[-1]
    lines.append(f"At ω={clean.rate:g}, skipping changes the total error by {clean.PRIAE_full:+.1f}% "
                 f"(first 100 after a boundary: {clean.PRIAE_first100:+.1f}%). At ω={worst.rate:g} the figures are "
                 f"{worst.PRIAE_full:+.1f}% and {worst.PRIAE_first100:+.1f}%.")
    crossing = table[table.PRIAE_full <= 0]
    if len(crossing) and clean.PRIAE_full > 0:
        lines.append(f"The whole-sequence benefit is gone from about ω={crossing.rate.iloc[0]:g} onward.")
    share = table.floor_per_obs / table.SLWE_error_per_obs
    lines.append(f"The noise floor accounts for {100 * share.iloc[0]:.0f}% of conventional SLWE's error at "
                 f"ω={clean.rate:g} and {100 * share.iloc[-1]:.0f}% at ω={worst.rate:g}.")
    lines.append(f"Skips per 1,000 observations go from {clean.skips_per_1000:.1f} to {worst.skips_per_1000:.1f}; "
                 f"the harmful share of scored skips goes from {clean['harmful_share_%']:.0f}% to "
                 f"{worst['harmful_share_%']:.0f}%.")
    lines.append(f"Categories actually changed by the noise: {100 * clean.changed:.1f}% → {100 * worst.changed:.1f}%.")
    return lines


def show_results(frame, plan, config):
    table = pooled(frame)
    if table.empty:
        return
    st.subheader("Results")
    st.markdown("**What the sweep shows**")
    for line in interpretation(table):
        st.markdown("- " + line)
    st.caption("This summary is generated from the numbers below; read it together with the charts.")

    fig = go.Figure()
    for scope in ("full", "first100", "outside500"):
        _line(fig, table, f"PRIAE_{scope}", SCOPE_LABELS[scope], COLORS[scope])
    fig.add_hline(y=0, line_color="#94a3b8")
    if plan.dataset in ("HASC", "Synthetic"):
        fig.add_vline(x=0.2, line_dash="dot", line_color="#64748b", annotation_text="thesis setting",
                      annotation_position="top")
    st.plotly_chart(_layout(fig, "Skipping benefit (PRIAE) vs noise rate", "PRIAE (%) · positive = skipping better"),
                    width="stretch", key="ns_priae")
    how_to_read("priae", explain.SWEEP)

    left, right = st.columns(2)
    with left:
        fig = go.Figure()
        _line(fig, table, "SLWE_error_per_obs", "Conventional SLWE", "#475569")
        _line(fig, table, "skip_error_per_obs", "Skipping", "#2563eb")
        _line(fig, table, "floor_per_obs", "Noise floor", "#ea580c", "dash")
        st.plotly_chart(_layout(fig, "Average error per observation", "TV error"), width="stretch", key="ns_error")
        how_to_read("error", explain.SWEEP)
    with right:
        fig = go.Figure()
        _line(fig, table, "skips_per_1000", "Skips per 1,000 observations", "#2563eb")
        fig.add_trace(go.Scatter(x=table.rate, y=table["harmful_share_%"], name="Harmful share of scored skips (%)",
                                 mode="lines+markers", line={"color": "#dc2626"}, yaxis="y2"))
        _layout(fig, "How often skipping fires, and how often it hurts", "Skips per 1,000")
        fig.update_layout(yaxis2={"title": "Harmful (%)", "overlaying": "y", "side": "right", "range": [0, 100]})
        st.plotly_chart(fig, width="stretch", key="ns_skips")
        how_to_read("skips", explain.SWEEP)
    left, right = st.columns(2)
    with left:
        fig = go.Figure()
        _line(fig, table, "median_delay", "Median delay to first skip", "#2563eb")
        fig.add_trace(go.Scatter(x=table.rate, y=table["coverage_%"], name="Boundaries with a skip (%)",
                                 mode="lines+markers", line={"color": "#16a34a"}, yaxis="y2"))
        _layout(fig, "Reaction to boundaries", "Observations")
        fig.update_layout(yaxis2={"title": "Coverage (%)", "overlaying": "y", "side": "right", "range": [0, 105]})
        st.plotly_chart(fig, width="stretch", key="ns_timing")
        how_to_read("timing", explain.SWEEP)
    with right:
        fig = go.Figure()
        fig.add_trace(go.Scatter(x=table.rate, y=table.rate, name="Changed = ω", mode="lines",
                                 line={"color": "#cbd5e1", "dash": "dash"}))
        _line(fig, table, "changed", "Categories actually changed", "#2563eb")
        st.plotly_chart(_layout(fig, "Nominal vs actual noise", "Share of observations"), width="stretch",
                        key="ns_changed")
        how_to_read("changed", explain.SWEEP)

    view = table[["rate", "changed", "PRIAE_full", "PRIAE_first100", "PRIAE_outside500", "SLWE_error_per_obs",
                  "skip_error_per_obs", "floor_per_obs", "skips_per_1000", "harmful_share_%", "median_delay",
                  "coverage_%"]].rename(columns={
        "rate": "ω", "changed": "Changed share", "PRIAE_full": "PRIAE whole (%)",
        "PRIAE_first100": "PRIAE first 100 (%)", "PRIAE_outside500": "PRIAE beyond 500 (%)",
        "SLWE_error_per_obs": "SLWE error / obs", "skip_error_per_obs": "Skipping error / obs",
        "floor_per_obs": "Noise floor / obs", "skips_per_1000": "Skips / 1,000", "harmful_share_%": "Harmful (%)",
        "median_delay": "Median first-skip delay", "coverage_%": "Boundaries with skip (%)"})
    st.dataframe(view.round(3), hide_index=True, width="stretch")
    with st.expander("Per-sequence results"):
        st.dataframe(frame.round(4), hide_index=True, width="stretch")
    stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
    st.download_button("Pooled results · CSV", table.to_csv(index=False), file_name=f"noise_sweep_{stamp}_pooled.csv",
                       mime="text/csv", on_click="ignore")
    st.download_button("Per-sequence results · CSV", frame.to_csv(index=False),
                       file_name=f"noise_sweep_{stamp}_runs.csv", mime="text/csv", on_click="ignore")


def noise_sweep(repo):
    st.title("Noise Sweep")
    st.caption("HOW THE NOISE RATE CHANGES WHAT SKIPPING CAN DO")
    st.write(explain.SWEEP["intro"])
    with st.expander("What theory predicts (read this first)", expanded=False):
        for title, text in explain.SWEEP["theory"]:
            st.markdown(f"**{title}.** {text}")
    try:
        dataset, method, chosen, rates_text, replicates, seed = plan_inputs(repo)
        st.divider()
        config = config_inputs()
        rates = _rates(rates_text)
        if not chosen:
            raise ValueError("Select at least one recording or seed.")
        plan = SweepPlan(dataset, tuple(chosen), method, rates, replicates, seed)
        lengths = {"Synthetic": 900}.get(dataset)
        if lengths is None:
            lengths_list = [repo.load(f"{s}_clean" if dataset == "HASC" else s).n for s in chosen]
        else:
            lengths_list = [lengths] * len(chosen)
        config.validate(min(lengths_list))
        bound = REGISTRY["original"].reachable(config.retention, config.parameters)
        if config.parameters["theta"] > bound:
            st.warning(f"θ is above the largest reachable Cₜ ({bound:.4f}); no skip can fire.")
        st.info(f"{plan.executions:,} executions ({len(chosen)} input(s) × {len(rates)} rate(s) × {replicates} "
                f"replicate(s)) · about {plan.updates(lengths_list):,} estimator updates.")
    except ValueError as error:
        st.error(str(error))
        return
    if st.button("Run noise sweep", type="primary"):
        bar = st.progress(0.0, text="Preparing noisy inputs")
        frame = run_sweep(repo, plan, config, progress=lambda f, t: bar.progress(min(1.0, f), text=t))
        bar.empty()
        out = DEFAULT_OUTPUT.parent / "saved_sweeps"
        out.mkdir(parents=True, exist_ok=True)
        stamp = datetime.now(timezone.utc).strftime("%Y%m%dT%H%M%SZ")
        frame.assign(estimator=config.estimator, retention=config.retention, alpha=config.alpha,
                     w=config.parameters["w"], theta=config.parameters["theta"], method=method).to_csv(
            out / f"{stamp}_{dataset.replace(' ', '_')}_{method}.csv", index=False)
        st.session_state["ns_result"] = (frame, plan, config)
        st.success(f"Completed. Per-sequence results saved to {out.name}/{stamp}_….csv")
    saved = st.session_state.get("ns_result")
    if saved:
        show_results(*saved)
