"""Interactive views and exports for completed workbench records."""

from html import escape
import json

import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from ..figures import BOUNDARIES, COLORS, config as plot_config
from .detectors import C_EXPLANATION, ESTIMATORS, M_EXPLANATION, REGISTRY
from .engine import SCOPE_NAMES, control_match

PRIAE_HELP = ("PRIAE · Percentage reduction in accumulated estimation error compared with conventional SLWE. "
              "Positive means lower error; negative means higher error.")
IAE_HELP = ("IAE · Sum of the total variation error at every scored observation. Total variation is half the "
            "sum of absolute category-probability differences from the offline reference.")


def format_value(value, digits=3):
    return "Unavailable" if value is None else f"{value:,.{digits}f}"


def record_label(record):
    source = record["input"]
    seq = source["sequence_id"]
    name = record["name"]
    title = name if name == seq else f"{name} · {seq}"
    return f"{title} · {record['run_id'][:8]}"


def headline(record):
    c = record["configuration"]
    return {"Estimator": ESTIMATORS[c["estimator"]], "Detector": REGISTRY[c["detector"]].name if c["detector"] else "None",
            "λ": c["retention"], "α": 1 if c["estimator"] == "full" else c["alpha"],
            **{key: c["parameters"].get(p) for key, p in (("w", "w"), ("θ", "theta"), ("h", "H_window"), ("τ", "tau"))}}


def full_scope(record):
    return record["metrics"]["scopes"][0]


def run_summary(record):
    score = full_scope(record)
    return {"Run": record_label(record), "Sequence": record["input"]["sequence_id"], **headline(record),
            "Scored observations": score["observations_scored"], "IAE": score["IAE"], "PRIAE (%)": score["PRIAE"],
            "Executed skips": record["metrics"]["executed_skips"], "Threshold exceeds bound": record["cannot_trigger"]}


def scope_frame(record):
    rows = [{**row, "scope": SCOPE_NAMES[row["scope"]]} for row in record["metrics"]["scopes"]]
    return pd.DataFrame(rows).rename(columns={"scope": "Scope", "observations_scored": "Scored observations",
                                               "baseline_IAE": "SLWE IAE", "PRIAE": "PRIAE (%)"})


def timeline(bundles, selected=None):
    record, a, _ = bundles[0]
    fig = make_subplots(rows=5, cols=1, shared_xaxes=True, vertical_spacing=.045,
                        row_heights=[.15, .25, .13, .24, .23])
    t = np.arange(len(a["observations"]))
    labels = np.full(len(t), "Unannotated", dtype=object)
    for s in record["segments"]:
        labels[s["start"]:s["stop"]] = s["label"]
    fig.add_trace(go.Scattergl(x=t, y=a["observations"], name="Observed category", mode="markers",
                               marker={"size": 4, "color": "#60748b"},
                               customdata=labels,
                               hovertemplate="Observation %{x}<br>Category C%{y}<br>%{customdata}<extra></extra>"),
                  row=1, col=1)
    seen = set()

    def line(x, y, title, row, color, dash="solid"):
        fig.add_trace(go.Scattergl(x=x, y=y, mode="lines", name=title,
                                   line={"color": color, "width": 1.6, "dash": dash}), row=row, col=1)

    for j, (r, arrays, _) in enumerate(bundles):
        color = COLORS[j % len(COLORS)]
        name = escape(r["name"] + " · " + r["run_id"][:6]) if len(bundles) > 1 else "Selected estimator"
        c = r["configuration"]
        retention = c["retention"]
        if retention not in seen:
            line(t, arrays["baseline_error"], f"Conventional SLWE (λ={retention:g})", 2, "#667085", "dash")
            seen.add(retention)
        line(t, arrays["error"], name, 2, color)
        events = arrays["executed_indices"]
        fig.add_trace(go.Scattergl(x=events, y=np.full(len(events), j + 1), mode="markers",
                                   name=f"{name} · executed skips", marker={"symbol": "line-ns-open", "color": color, "size": 13},
                                   hovertemplate="Executed skip at observation %{x}<extra>%{fullData.name}</extra>"), row=3, col=1)
        if c["detector"]:
            for statistic in REGISTRY[c["detector"]].statistics:
                series = arrays[statistic.key]
                threshold = c["parameters"][statistic.threshold_key]
                line([0, len(t)-1], [threshold] * 2,
                     f"{name} · {statistic.threshold_symbol}={threshold:g}", 4, color, "dot")
                if not statistic.candidates_only:
                    line(t, series, f"{name} · {statistic.label}", 4, color)
                checked = np.flatnonzero(np.isfinite(series)) if statistic.candidates_only else events
                fig.add_trace(go.Scattergl(
                    x=checked, y=series[checked], mode="markers", name=f"{name} · {statistic.label}",
                    showlegend=statistic.candidates_only,
                    marker={"color": color, "size": 6, "symbol": "diamond-open" if statistic.candidates_only else "circle"},
                    hovertemplate="Observation %{x}<br>" + statistic.label + " %{y:.6g}<extra></extra>",
                ), row=4, col=1)
        delta = arrays["error"] - arrays["baseline_error"]
        excess = np.cumsum(np.where(arrays["mask"], delta, 0.))
        excess[~arrays["mask"]] = np.nan
        line(t, excess, f"{name} · cumulative excess error", 5, color)

    for s in record["segments"]:
        if s["kind"] == "initial":
            continue
        color, dash = BOUNDARIES[s["kind"]]
        fig.add_shape(type="line", xref="x", yref="paper", x0=s["start"], x1=s["start"], y0=0, y1=1,
                      line={"color": color, "dash": dash, "width": 1}, opacity=.45, layer="below")
    if selected is not None:
        fig.add_shape(type="line", xref="x", yref="paper", x0=selected, x1=selected, y0=0, y1=1,
                      line={"color": "#172b4d", "dash": "dot", "width": 1.5})
    fig.update_yaxes(title_text="Category", row=1, col=1)
    fig.update_yaxes(title_text="TV error", row=2, col=1)
    fig.update_yaxes(title_text="Skip", tickvals=list(range(1, len(bundles) + 1)), row=3, col=1)
    fig.update_yaxes(title_text="Detector", row=4, col=1)
    fig.update_yaxes(title_text="Excess IAE", row=5, col=1, zeroline=True)
    fig.update_xaxes(title_text="Observation index (zero-based)", row=5, col=1)
    fig.update_layout(height=790, margin={"l": 70, "r": 20, "t": 15, "b": 65},
                      dragmode="zoom", hovermode="closest", legend={"orientation": "h", "y": -.09},
                      template="plotly_white", uirevision=record["run_id"])
    return fig


def boundary_caption(record):
    kinds = {s["kind"] for s in record["segments"]}
    labels = {
        "activity_change": "gray dashed for activity changes",
        "artificial_concatenation": "brown dash-dot for artificial CWRU recording joins",
        "eye_label_transition": "purple dotted for EEG eye labels",
        "generating_regime_change": "blue dashed for synthetic regime changes",
        "same_activity_boundary": "light purple dotted for same-activity boundaries",
    }
    marks = [label for kind, label in labels.items() if kind in kinds]
    if marks:
        st.caption("Boundary lines are " + ", ".join(marks) + ". Each post-boundary window ends inside its own segment.")


def export_tools(record, details, fig=None, key=""):
    rid = record["run_id"]
    col1, col2, col3 = st.columns(3)
    config = {k: record[k] for k in ("run_id", "name", "configuration", "input", "fingerprints", "software", "batch",
                                      "started_at", "completed_at", "status", "rerun_of")}
    col1.download_button("Configuration JSON", json.dumps(config, indent=2, ensure_ascii=False),
                         file_name=f"{rid}.json", mime="application/json", key=key+"config", on_click="ignore")
    fixed = {k: v for k, v in record["metrics"].items() if k != "scopes"}
    rows = [{"run_id": rid, "sequence_id": record["input"]["sequence_id"], **row, **fixed}
            for row in record["metrics"]["scopes"]]
    col2.download_button("Metrics CSV", pd.DataFrame(rows).to_csv(index=False), file_name=f"{rid}_metrics.csv",
                         mime="text/csv", key=key+"csv", on_click="ignore")
    compact = [{k: v for k, v in e.items() if not isinstance(v, list)} for e in details["events"]]
    col3.download_button("Skip events CSV", pd.DataFrame(compact).to_csv(index=False),
                         file_name=f"{rid}_skips.csv", mime="text/csv", key=key+"events", on_click="ignore",
                         disabled=not compact)
    if fig is not None:
        st.download_button("Interactive plot HTML", lambda: fig.to_html(full_html=True, include_plotlyjs=True),
                           file_name=f"{rid}_timeline.html", mime="text/html", key=key+"html", on_click="ignore")
        st.caption("The Plotly camera exports a PNG of the current view.")


def inspect_event(events, record, prefix, at=None):
    st.subheader("Individual skip inspector")
    st.caption(M_EXPLANATION)
    st.caption("Impact is classified retrospectively against the offline scoring reference after the same observation. "
               "The online estimator never receives this information.")
    if not events:
        st.info("This run recorded no authorized skip events.")
        return
    lookup = {e["t"]: e for e in events}
    choices = list(lookup)
    chosen = st.selectbox("Skip observation index", choices, index=choices.index(at) if at in lookup else 0,
                          format_func=lambda t: f"{t:,} · {lookup[t]['outcome'].replace('_', ' ')}",
                          key=prefix+"event")
    e = lookup[chosen]
    cols = st.columns(4)
    cols[0].metric("Observed category", f"C{e['category']}")
    cols[1].metric("Reference age m", f"{e['m']:,} observations")
    cols[2].metric("Jump magnitude (TV)", f"{e['jump_TV']:.6g}")
    cols[3].metric("Immediate change in error", format_value(e["immediate_delta_TV"], 7))
    st.caption(f"At observation {chosen:,}, Cₜ = {e['C_t']:.6g} and the applied threshold θ = {e['theta']:g}. "
               f"Retrospective outcome is {e['outcome'].replace('_', ' ')}.")
    if e["H"] is not None:
        st.caption(f"Hellinger distance H = {e['H']:.6g} and authorization threshold τ = {e['tau']:g}.")
    st.dataframe(pd.DataFrame({
        "Category": [f"C{i}" for i in range(record["input"]["cardinality"])],
        "Before jump": e["p_before"], "After jump": e["p_after"], "Full extrapolation": e["p_full"],
        "Extrapolation reference": e["p_reference"], "Offline scoring reference": e["offline_reference"],
    }), hide_index=True)


def show_result(bundle, prefix):
    record, a, details = bundle
    source, m = record["input"], record["metrics"]
    st.subheader(record["name"])
    st.caption(f"{source['dataset']} · {source['sequence_id']} · {source['condition']} · {source['subject'] or 'No subject ID'}")
    st.caption(source["reference_policy"])
    if record["cannot_trigger"]:
        st.warning("The configured threshold is above the theoretical bound. This run cannot trigger skipping.")
    full = full_scope(record)
    cols = st.columns(4)
    cols[0].metric("Full IAE", format_value(full["IAE"]))
    cols[1].metric("Full PRIAE", format_value(full["PRIAE"]) + ("%" if full["PRIAE"] is not None else ""))
    cols[2].metric("Executed skips", f"{m['executed_skips']:,}")
    cols[3].metric("Scored observations", f"{full['observations_scored']:,}")
    st.caption(PRIAE_HELP)
    st.caption(IAE_HELP)
    st.dataframe(scope_frame(record), hide_index=True)
    st.markdown(f"**Immediate effects** · {m['beneficial']:,} beneficial · {m['harmful']:,} harmful · "
                f"{m['neutral']:,} neutral · {m['unscored']:,} unscored executed skips")
    st.caption(f"{m['skips_per_1000']:.3f} skips per 1,000 observations · Mean TV jump "
               f"{format_value(m['mean_jump_TV'], 6)} · Mean reference age {format_value(m['mean_m'], 2)} observations")
    with st.expander("Configuration and run provenance"):
        st.dataframe(pd.DataFrame([headline(record)]), hide_index=True)
        st.caption(record["baseline_source"])
        st.json({k: record[k] for k in ("run_id", "started_at", "completed_at", "batch", "input", "fingerprints", "software")})

    st.subheader("Interactive timeline")
    st.caption("Drag to zoom or use the selection tool to select points. Enter an exact observation index below. "
               "Positive cumulative excess error means the selected method has accumulated more error than its baseline.")
    boundary_caption(record)
    st.caption(C_EXPLANATION)
    idx_key = prefix + "index"
    figure = timeline([bundle], selected=st.session_state.get(idx_key, 0))
    selection = st.plotly_chart(figure, key=prefix+"timeline", config=plot_config(record["run_id"]),
                               on_select="rerun", selection_mode="points", theme=None)
    points = selection.selection.points
    if points:
        selected = points[0].get("x")
        if isinstance(selected, (int, float)) and 0 <= selected < len(a["observations"]):
            marker = (points[0].get("curve_number"), selected)
            if st.session_state.get(prefix+"marker") != marker:
                st.session_state[prefix+"marker"] = marker
                moved = st.session_state.get(idx_key, 0) != int(selected)
                st.session_state[idx_key] = int(selected)
                if moved:
                    st.rerun()
    else:
        st.session_state.pop(prefix+"marker", None)
    index = st.number_input("Inspect observation index", 0, len(a["observations"])-1, step=1, key=idx_key)
    annotation = next((s["label"] for s in record["segments"] if s["start"] <= index < s["stop"]), "Unannotated")
    st.caption(f"Observation {index:,} · Category C{a['observations'][index]} · {annotation} · "
               f"{'Scored' if a['mask'][index] else 'Outside the scoring mask'}")
    st.dataframe(pd.DataFrame({"SLWE": a["baseline"][index], "Before jump": a["ordinary"][index],
                               "Selected estimate": a["estimate"][index],
                               "Offline reference": a["reference"][index] if a["mask"][index] else None},
                              index=[f"C{x}" for x in range(source["cardinality"])]))
    inspect_event(details["events"], record, prefix, at=index)
    from ..probability import show_estimates
    show_estimates(record, a, prefix)
    if details["gate_candidates"]:
        with st.expander("Hellinger authorization decisions"):
            rows = [{k: c[k] for k in ("t", "H", "authorized", "reason", "executed_jump")}
                    for c in details["gate_candidates"]]
            st.dataframe(pd.DataFrame(rows), hide_index=True)
    if record["timing"]:
        with st.expander("First skip delays by annotated segment"):
            st.caption("A segment without an executed skip by its end has a blank delay. EEG eye labels describe annotations.")
            st.dataframe(pd.DataFrame(record["timing"]), hide_index=True)

    st.subheader("Export this run")
    export_tools(record, details, figure, prefix)


def show_comparison(bundles):
    records = [row[0] for row in bundles]
    st.dataframe(pd.DataFrame([run_summary(r) for r in records]), hide_index=True)
    st.caption(PRIAE_HELP)
    report = []
    for record in records:
        m = record["metrics"]
        for row in m["scopes"]:
            report.append({"Run": record_label(record), "Scope": SCOPE_NAMES[row["scope"]], **{
                k: row[k] for k in ("observations_scored", "baseline_IAE", "IAE", "PRIAE")}})
    st.dataframe(pd.DataFrame(report), hide_index=True)
    checks = [control_match(records[0], target) for target in records[1:]]
    checks_table = pd.DataFrame([{"Run compared with " + records[0]["run_id"][:8]: record_label(r),
                                  **{k: "Match" if v else "Different" for k, v in c.items()}}
                                 for r, c in zip(records[1:], checks)])
    st.subheader("Controlled comparison checks")
    st.dataframe(checks_table, hide_index=True)
    controlled = all(all(c.values()) for c in checks)
    comparable = all(all(v for k, v in c.items() if k not in ("Learning coefficient λ", "Implementation and dependencies"))
                     for c in checks)
    if controlled:
        st.success("Inputs, scoring exposure, noise realization, preprocessing, implementation and λ match.")
    else:
        st.warning("The selected runs differ on one or more controls. Treat PRIAE and window results in their own scoring context.")
    st.caption("Each configuration has its own independently executed trajectory and skip schedule.")
    columns = ["executed_skips", "skips_per_1000", "mean_jump_TV", "mean_m", "mean_C", "eligible_C_checks",
               "median_first_skip_delay", "boundaries_with_skip", "annotated_boundaries"]
    st.dataframe(pd.DataFrame([{"Run": record_label(r), **{k: r["metrics"][k] for k in columns}}
                               for r in records]), hide_index=True)
    if comparable:
        fig = timeline(bundles)
        boundary_caption(records[0])
        st.plotly_chart(fig, theme=None, config=plot_config("slwe_comparison"))
        st.download_button("Comparison plot HTML", lambda: fig.to_html(full_html=True, include_plotlyjs=True),
                           file_name="slwe_comparison.html", mime="text/html", on_click="ignore")
    else:
        st.info("Each input keeps its own observation axis and scoring context.")
        columns = st.columns(2)
        for j, bundle in enumerate(bundles):
            record = bundle[0]
            with columns[j % 2]:
                st.subheader(record_label(record))
                boundary_caption(record)
                st.plotly_chart(timeline([bundle]), theme=None, config=plot_config(record["run_id"]))
    with st.expander("First-skip delays by run and boundary"):
        delays = [{"Run": record_label(r), **row} for r in records for row in r["timing"]]
        st.dataframe(pd.DataFrame(delays), hide_index=True)
