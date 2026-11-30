"""Experiments section: Runner, Comparison and Saved runs."""

import os
from math import prod

import pandas as pd
import plotly.express as px
import streamlit as st

from ..inputs import DATASETS, generate_synthetic, generation_profile, json_hash, saved
from .detectors import ALPHA, RETENTION, C_EXPLANATION, ESTIMATORS, Configuration, REGISTRY, grid
from .engine import execute_batch, rerun
from .results import PRIAE_HELP, full_scope, record_label, run_summary, show_comparison, show_result
from .store import DEFAULT_OUTPUT, Store


def store():
    return Store(os.environ.get("SLWE_WORKBENCH_OUTPUT", DEFAULT_OUTPUT))


SWEEP_DEFAULTS = {"alpha": "0.10, 0.25", "w": "40, 100, 200", "theta": "0.05, 0.10, 0.20, 0.30"}


def selection_plan(repo):
    st.subheader("Input data")
    dataset = st.selectbox("Dataset", DATASETS, key="runner_dataset")
    if dataset == "Synthetic":
        origin = st.radio("Synthetic data source", ["Saved realization", "Generate seeded realization"], horizontal=True)
        if origin == "Generate seeded realization":
            profile = generation_profile(repo)
            st.caption("Generate a new sample from the existing three-regime benchmark configuration. "
                       "Clean and noisy conditions use the same seed and latent probabilities.")
            seed = st.number_input("Random seed", min_value=0, max_value=2**32-1, value=2026, step=1)
            st.caption("Seed is an integer used to reproduce random draws. Changing it produces a different realization.")
            conditions = st.multiselect("Generated conditions", ["clean", "noisy"], default=["clean"])
            with st.expander("Generation configuration"):
                st.json(profile)
            lengths = [sum(profile["durations"])] * len(conditions)
            return lengths, lambda: generate_synthetic(seed, profile, conditions)

    catalog = repo.catalog[repo.catalog.dataset == dataset].copy()
    conditions = catalog.condition.unique().tolist()
    if len(conditions) > 1:
        condition = st.selectbox("Condition", ["Both", *conditions])
        if condition != "Both":
            catalog = catalog[catalog.condition == condition]
    else:
        st.caption(f"Condition · {conditions[0]}")

    lengths = dict(zip(catalog.sequence, catalog.n))
    if dataset == "HASC":
        subject = st.selectbox("Subject", ["All subjects", *sorted(catalog.subject.unique())])
        if subject != "All subjects":
            catalog = catalog[catalog.subject == subject]
    elif dataset == "CWRU":
        scenarios = {rid: repo.cwru_conditions(rid) for rid in catalog.run_id}
        keys = sorted({item for c in scenarios.values() for item in c})
        bearing = st.selectbox("Bearing recording / experimental condition", ["Any recording", *keys])
        if bearing != "Any recording":
            catalog = catalog[catalog.run_id.map(lambda rid: bearing in scenarios[rid])]
        st.caption("CWRU scenarios are artificial joins of recorded drive-end excerpts.")
    elif dataset == "EEG Eye State":
        st.caption("Recorded eye-state labels are annotations. They do not guarantee a change in categorical distribution.")

    def label(r):
        return f"{r.run_id} · {r.subject} · {r.condition}" if r.subject else f"{r.run_id} · {r.condition}"

    labels = {r.run_id: label(r) for r in catalog.itertuples()}
    mode = st.radio("Sequence selection", ["One sequence", "Selected group", "All matching sequences"],
                    horizontal=True, key=f"scope_{dataset}")
    choices = list(labels)
    if mode == "One sequence":
        one = st.selectbox("Recording / scenario", choices, format_func=labels.get, key=f"single_{dataset}")
        ids = [one] if one is not None else []
    elif mode == "Selected group":
        ids = st.multiselect("Recordings / scenarios", choices, format_func=labels.get, key=f"group_{dataset}")
    else:
        ids = choices
    if dataset == "CWRU" and mode == "One sequence" and ids:
        st.caption(" → ".join(scenarios[ids[0]]))
    if len(ids) > 1:
        with st.expander(f"Selected input streams ({len(ids)})"):
            st.dataframe(catalog[catalog.run_id.isin(ids)], hide_index=True)
    chosen = catalog.set_index("run_id")
    return [int(lengths[chosen.loc[rid, "sequence"]]) for rid in ids], lambda: [saved(repo, rid) for rid in ids]


def reset_parameters():
    for key in list(st.session_state):
        if key.startswith("parameter_"):
            del st.session_state[key]


def read_parameters(estimator, detector, sweep):
    definitions = [RETENTION]
    if estimator == "partial":
        definitions.append(ALPHA)
    if detector:
        definitions.extend(REGISTRY[detector].parameters)
    fields = {}
    columns = st.columns(2, gap="large")
    for idx, param in enumerate(definitions):
        with columns[idx % 2]:
            default = SWEEP_DEFAULTS.get(param.key, str(param.default)) if sweep else str(param.default)
            raw = st.text_input(param.label, value=default, key=f"parameter_{'sweep' if sweep else 'single'}_{param.key}")
            st.caption(f"{param.explanation} Valid range is {param.valid}. Default {param.default:g}.")
        fields[param.key] = raw
    values = {}
    for param in definitions:
        parts = fields[param.key].split(",") if sweep else [fields[param.key]]
        values[param.key] = list(dict.fromkeys(param.parse(v.strip()) for v in parts))
    return values


def parameter_plan(lengths):
    title, reset = st.columns([4, 1])
    title.subheader("Estimator and detector")
    reset.button("Reset to Defaults", on_click=reset_parameters)
    estimator = st.selectbox("Estimator / skipping policy", list(ESTIMATORS), index=2, format_func=ESTIMATORS.get,
                             key="parameter_estimator")
    st.caption("The estimator policy determines how the estimate changes. The detector determines when a skip is proposed.")
    if estimator == "full":
        st.caption("Full skipping applies the whole proposed extrapolation (strength α = 1).")
    detector = None
    if estimator != "slwe":
        detector = st.selectbox("Detection method", list(REGISTRY), format_func=lambda k: REGISTRY[k].name,
                                key="parameter_detector")
        spec = REGISTRY[detector]
        st.caption(spec.description)
        st.caption(C_EXPLANATION)
        if spec.gate:
            st.caption("Hellinger distance (H) measures how different the two blocks’ category frequencies are. "
                       "It ranges from 0 for identical frequencies to 1 for disjoint categories.")
        with st.expander("Detector equations and reset behavior"):
            st.latex(spec.equation)
            st.write(spec.reset)
            st.caption("t is the observation index, j is the category, and p⁻ is the ordinary post-observation estimate "
                       "before applying a jump. For the Hellinger gate, a and b are the older and newer block frequencies."
                       if spec.gate else "t is the observation index, j is the category, and p⁻ is the ordinary estimate before the jump.")
            st.latex(r"C_t\leq 1-\lambda^{w-1}")
            st.caption("For example, w=40 compares ordinary states 39 observation steps apart. After a reset, 39 "
                       "updates are unavailable for detector checks and the next update completes the window.")
    mode = st.radio("Experiment mode", ["Single configuration", "Parameter sweep"], horizontal=True, key="parameter_mode")
    sweep = mode == "Parameter sweep"
    if sweep:
        st.caption("Enter comma-separated values. Every combination runs on the same selected inputs. "
                   "Repeated values are treated as one value.")
    limit = st.number_input("Maximum sequence × configuration executions", min_value=1, value=120, step=1,
                            key="parameter_limit")
    st.caption("The limit counts each run of a configuration on one sequence.")
    configs = []
    acknowledgement = False
    try:
        values = read_parameters(estimator, detector, sweep)
        config_count = prod(map(len, values.values()))
        model_updates = config_count * sum(lengths) if estimator != "slwe" else 0
        baseline_updates = len(values["retention"]) * sum(lengths)
        st.info(f"{config_count:,} configuration(s) × {len(lengths):,} sequence(s) · "
                f"{config_count * len(lengths):,} executions · "
                f"up to {model_updates + baseline_updates:,} observation updates, including SLWE baselines.")
        if not lengths:
            raise ValueError("Select at least one input.")
        if detector:
            st.caption(f"Shortest selected input · {min(lengths):,} observations. Detector history must fit.")
        configs = grid(estimator, detector, values, len(lengths), limit)
        for config in configs:
            config.validate(min(lengths))
        if detector:
            spec = REGISTRY[detector]
            bounds = sorted({b for c in configs if (b := spec.reachable(c.retention, c.parameters)) is not None})
            if bounds:
                bound_label = f"{bounds[0]:.10g}" if len(bounds) == 1 else f"{bounds[0]:.10g} to {bounds[-1]:.10g}"
                st.caption(f"Theoretical maximum reachable {spec.statistics[0].label} · {bound_label}. "
                           "Computed before execution for each λ and w.")
            impossible = [c for c in configs if c.unreachable]
            if impossible:
                st.warning(f"{len(impossible):,} configuration(s) have θ above the maximum reachable Cₜ. "
                           "They cannot trigger a skip.")
                acknowledgement = st.checkbox("Allow these configurations to run without possible skips.",
                                              key="parameter_ack_" + json_hash([(c.retention, c.parameters) for c in impossible]))
                if not acknowledgement:
                    configs = []
    except ValueError as error:
        st.error(str(error))
        configs = []
    return configs, acknowledgement, limit


def with_progress():
    bar = st.progress(0, text="Preparing categorical inputs")

    def update(fraction, text):
        bar.progress(float(fraction), text=text)
    return bar, update


def sweep_results(records, prefix):
    st.subheader("Batch results")
    st.caption(PRIAE_HELP)
    table = pd.DataFrame([run_summary(r) for r in records])
    st.dataframe(table, hide_index=True)
    st.download_button("Batch results CSV", table.to_csv(index=False), file_name="slwe_batch_metrics.csv",
                       mime="text/csv", key=prefix+"batch_csv", on_click="ignore")
    if not records or records[0]["batch"]["config_count"] < 2:
        return
    rows = []
    for index in sorted({r["batch"]["config_index"] for r in records}):
        group = [r for r in records if r["batch"]["config_index"] == index]
        expected = group[0]["batch"]["input_count"]
        if len(group) != expected:
            continue
        row = run_summary(group[0])
        full = [full_scope(r) for r in group]
        complete_scores = all(r["IAE"] is not None for r in full)
        base = sum(r["baseline_IAE"] for r in full) if complete_scores else 0
        value = 100 * (base - sum(r["IAE"] for r in full)) / base if base else None
        rows.append({**{k: row[k] for k in ("α", "λ", "w", "θ", "h", "τ", "Threshold exceeds bound")},
                     "PRIAE (%)": value, "Scored observations": sum(r["observations_scored"] for r in full)})
    if not rows:
        st.info("The heatmap requires a complete set of input runs for each displayed configuration.")
        return
    frame = pd.DataFrame(rows)
    st.subheader("Sweep heatmap")
    st.caption("Each cell pools full-sequence sums over the same inputs. Blank cells indicate unavailable PRIAE. "
               "A dot marks a threshold above the theoretical bound.")
    varying = [p for p in ("w", "θ", "α", "λ", "h", "τ") if frame[p].nunique() > 1]
    if not varying:
        return
    x = st.selectbox("Horizontal parameter", varying, key=prefix+"x")
    remaining = [p for p in varying if p != x]
    y = st.selectbox("Vertical parameter", ["Configuration", *remaining], index=1 if remaining else 0,
                     key=prefix+"y")
    for p in [p for p in remaining if p != y]:
        possible = sorted(frame[p].unique())
        value = st.selectbox(f"Hold {p} fixed", possible, key=prefix+"fixed_"+p)
        frame = frame[frame[p] == value]
    if y == "Configuration":
        frame = frame.assign(Configuration="Pooled PRIAE")
    map_values = frame.pivot(index=y, columns=x, values="PRIAE (%)")
    fig = px.imshow(map_values, aspect="auto", color_continuous_scale="RdBu",
                    color_continuous_midpoint=0, labels={"color": "PRIAE (%)"})
    marked = frame[frame["Threshold exceeds bound"]]
    fig.add_scatter(x=marked[x], y=marked[y], mode="markers", marker_color="#182838", marker_size=6,
                    name="Threshold exceeds bound")
    st.plotly_chart(fig, key=prefix+"heatmap")


def show_batch(store, ids, prefix):
    existing = {r["run_id"]: r for r in store.list()}
    records = [existing[x] for x in ids if x in existing and existing[x]["status"] == "completed"]
    if not records:
        return
    if len(records) > 1 or records[0]["batch"]["total"] > 1:
        expected = records[0]["batch"]["total"]
        if len(records) != expected:
            st.warning(f"{len(records)} of {expected} planned runs are available for this batch.")
        sweep_results(records, prefix)
        labels = {r["run_id"]: record_label(r) for r in records}
        selected = st.selectbox("Run to inspect", list(labels), format_func=labels.get, key=prefix+"inspect")
    else:
        selected = records[0]["run_id"]
    show_result(store.open(selected), prefix+selected)


def runner(repo, store):
    st.title("SLWE Experiment Workbench")
    st.write("Choose categorical inputs and run independent estimators against a conventional SLWE baseline.")
    lengths, load = selection_plan(repo)
    st.divider()
    configs, allow, limit = parameter_plan(lengths)
    name = st.text_input("Experiment name (optional)", max_chars=120)
    if st.button("Run Experiment", type="primary", disabled=not configs):
        bar, update = with_progress()
        records = execute_batch(store, load(), configs, name=name, acknowledge=allow, limit=limit, progress=update)
        st.session_state["last_batch"] = [r["run_id"] for r in records]
        bar.empty()
        st.success(f"Completed {len(records):,} execution{'s' if len(records) != 1 else ''}.")
    if st.session_state.get("last_batch"):
        st.divider()
        show_batch(store, st.session_state["last_batch"], "recent_")


def comparison(store):
    st.title("Experiment Comparison")
    records = [r for r in store.list() if r["status"] == "completed"]
    if len(records) < 2:
        st.info("Complete at least two runs to compare configurations.")
        return
    labels = {r["run_id"]: record_label(r) for r in records}
    selected = st.multiselect("Completed runs", list(labels), format_func=labels.get)
    if len(selected) >= 2:
        show_comparison([store.open(rid) for rid in selected])
    else:
        st.caption("Select two or more completed runs. Use the same input realization for a controlled comparison.")


def history(store):
    st.title("Saved Experiments")
    records = store.list()
    if not records:
        st.info("Completed and interrupted workbench executions appear here.")
        return
    rows = []
    for r in records:
        row = {"Run": r["name"], "ID": r["run_id"], "Dataset": r["input"]["dataset"],
               "Sequence": r["input"]["sequence_id"], "Status": r["status"], "Started (UTC)": r["started_at"],
               "Finished (UTC)": r["completed_at"]}
        if r["status"] == "completed":
            row.update({k: v for k, v in run_summary(r).items() if k not in ("Run", "Sequence")})
        rows.append(row)
    st.dataframe(pd.DataFrame(rows), hide_index=True)
    labels = {r["run_id"]: record_label(r) for r in records}
    selected = st.selectbox("Saved run", list(labels), format_func=labels.get)
    record = next(r for r in records if r["run_id"] == selected)
    col1, col2 = st.columns(2)
    with col1:
        title = st.text_input("Run name", value=record["name"], key="rename_"+selected, max_chars=120)
        if st.button("Rename", disabled=record["status"] == "running"):
            store.rename(selected, title)
            st.rerun()
        if record["status"] == "completed" and st.button("Rerun", type="primary"):
            _bar, update = with_progress()
            new = rerun(store, selected, progress=update)[0]
            st.session_state["history_rerun"] = new["run_id"]
            st.rerun()
    with col2:
        confirm = st.checkbox("Confirm deletion of this workbench run", key="delete_"+selected)
        if st.button("Delete run", disabled=not confirm or record["status"] == "running"):
            store.delete(selected)
            st.rerun()
    if st.session_state.get("history_rerun") in labels:
        st.success(f"Rerun completed · {labels[st.session_state.pop('history_rerun')]}")
    if record["status"] == "completed":
        show_result(store.open(selected), "saved_"+selected)
        with st.expander("Browse other completed runs in this batch"):
            related = [r["run_id"] for r in records if r["batch"]["id"] == record["batch"]["id"] and r["status"] == "completed"]
            if len(related) > 1:
                sweep_results([store.get(r) for r in related], "history_"+record["batch"]["id"])
            elif record["batch"]["total"] > 1:
                st.caption("This is the only currently available completed run in the batch.")
    else:
        st.info("This record has no completed trajectory.")
        if record.get("error"):
            st.error(record["error"])
        st.json(record["configuration"])
