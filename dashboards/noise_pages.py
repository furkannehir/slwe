"""Data Explorer pages: Dataset Guide and Noise Lab (input data only, no estimators)."""


import numpy as np
import pandas as pd
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import streamlit as st

from .inputs import DATASETS, InputRepository
from .figures import BOUNDARIES, COLORS, config as plot_config
from .inputs import generate_synthetic, generation_profile
from . import guide as explain
from .ui import how_to_read, show
from .noise import (HASC_EXPERIMENT_RATE, HASC_EXPERIMENT_SEED, METHOD_EXPLANATIONS, METHODS,
                    categorical_theory, noise_profile, run_lengths, segment_table, summary_curve)
from experiments.common import noisy_input


@st.cache_resource
def _repo():
    return InputRepository()


def _layout(fig, title, height=360):
    fig.update_layout(title={"text": title, "font": {"size": 15}}, height=height, template="plotly_white",
                      margin={"l": 65, "r": 25, "t": 70, "b": 55}, legend={"orientation": "h", "y": 1.02,
                      "yanchor": "bottom", "font": {"size": 10}}, font={"family": "Arial, sans-serif", "size": 11})
    return fig


# ---------------------------------------------------------------------------
# Dataset Guide
# ---------------------------------------------------------------------------

@st.cache_data(show_spinner="Summarising the saved inputs")
def dataset_statistics():
    repo = _repo()
    rows = []
    for dataset in DATASETS:
        catalog = repo.catalog[(repo.catalog.dataset == dataset) & repo.catalog.condition.isin(["clean", "recorded"])]
        n = k = segments = transitions = 0
        seg_lengths, repeats, runs = [], [], []
        ks = set()
        for rid in catalog.run_id:
            r = repo.load(rid)
            n += r.n
            ks.add(r.k)
            segments += len(r.segments)
            transitions += sum(s.kind not in ("initial", "same_activity_boundary") for s in r.segments)
            seg_lengths += [s.length for s in r.segments]
            repeats.append(float((np.diff(r.observations) == 0).mean()))
            runs.append(float(run_lengths(r.observations).mean()))
        rows.append({"Dataset": dataset, "Sequences": len(catalog), "Observations": n,
                     "K": f"{min(ks)}–{max(ks)}" if len(ks) > 1 else str(next(iter(ks))),
                     "Segments": segments, "Boundaries scored as changes": transitions,
                     "Median segment length": int(np.median(seg_lengths)),
                     "Same category as previous step": f"{100 * np.mean(repeats):.0f}%",
                     "Mean run length": round(float(np.mean(runs)), 1)})
    return pd.DataFrame(rows)


def state_label_figure(r):
    labels = np.array(r.labels)
    keep = labels != "unannotated"
    frame = pd.crosstab(pd.Series(labels[keep], name="label"), pd.Series(r.observations[keep], name="category"),
                        normalize="index") * 100
    frame = frame.reindex(columns=range(r.k), fill_value=0)
    fig = go.Figure(go.Heatmap(z=frame.values, x=[f"C{c}" for c in frame.columns], y=list(frame.index),
                               colorscale="Blues", zmin=0, zmax=100, text=np.round(frame.values).astype(int),
                               texttemplate="%{text}%", hovertemplate="Label %{y}<br>Category %{x}<br>%{z:.1f}% of this "
                                                                      "label's observations<extra></extra>",
                               colorbar={"title": "% of label"}))
    _layout(fig, f"{r.run_id} · where each label's observations fall among the categories",
            max(260, 46 * len(frame) + 120))
    fig.update_xaxes(title="Category (what SLWE receives)")
    fig.update_yaxes(title="Label (never given to SLWE)")
    return fig


def dataset_guide(repo):
    st.title("Dataset Guide")
    st.caption("WHAT EACH DATASET MEASURES · WHAT A STATE IS · WHY A STATE IS NOT A LABEL")
    st.info("Every dataset reaches SLWE as one thing only: a stream of category numbers C0…C(K−1). The datasets differ "
            "in how those numbers are produced and in what the annotations mean.")
    st.subheader("The four datasets at a glance")
    st.dataframe(dataset_statistics(), hide_index=True, width="stretch")
    st.caption("Clean/recorded inputs only. 'Same category as previous step' measures time dependence. The synthetic "
               "draws are independent, and repeat 64% of the time only because each regime is dominated by one "
               "category. HASC and EEG repeat far more often (long runs of one state); CWRU switches category often.")
    tabs = st.tabs(list(explain.DATASETS))
    names = {"measured": "What is measured", "observation": "What one observation (state) is",
             "k": "K – number of categories", "labels": "Labels / annotations", "segments": "Segments and changes",
             "reference": "Scoring reference", "noise": "Noise in the thesis experiments", "caveats": "Caveats"}
    for tab, (dataset, text) in zip(tabs, explain.DATASETS.items()):
        with tab:
            st.dataframe(pd.DataFrame([(names[k], v) for k, v in text.items()], columns=["Question", "Answer"]),
                         hide_index=True, width="stretch")
    st.subheader("A state is not a label – checked on the real data")
    catalog = repo.catalog[repo.catalog.condition.isin(["clean", "recorded"]) & (repo.catalog.dataset != "Synthetic")]
    rid = st.selectbox("Recording", catalog.run_id.tolist(), key="guide_rid",
                       format_func=lambda x: f"{catalog.set_index('run_id').loc[x, 'dataset']} · {x}")
    r = repo.load(rid)
    show(state_label_figure(r), rid + "_state_label")
    how_to_read("state_label")
    if r.dataset in ("HASC", "HAPT"):
        centres = repo.source(rid).extra["centroids"]
        counts = np.bincount(r.observations, minlength=r.k)
        frame = pd.DataFrame(centres, columns=["x", "y", "z"]).round(3)
        frame.insert(0, "Category", [f"C{c}" for c in range(r.k)])
        frame["Distance from origin"] = np.linalg.norm(centres, axis=1).round(3)
        frame["Share of observations"] = [f"{100 * c / counts.sum():.1f}%" for c in counts]
        st.markdown(f"**What each {r.dataset} category is:** the cluster centre in accelerometer space. Every reading is "
                    "assigned to the closest centre.")
        st.dataframe(frame, hide_index=True, width="stretch")
        st.caption("Units are those of the source files (not declared). A centre describes a typical orientation/"
                   "acceleration pattern; it does not name an activity.")
    st.subheader("Glossary")
    st.dataframe(pd.DataFrame(explain.GLOSSARY, columns=["Symbol / term", "Meaning"]), hide_index=True,
                 width="stretch")


# ---------------------------------------------------------------------------
# Noise Lab
# ---------------------------------------------------------------------------

def _sources(repo, dataset):
    if dataset == "Synthetic":
        return {str(s): f"Seed {s}" for s in repo.synth_config["evaluation_seeds"]}
    catalog = repo.catalog[(repo.catalog.dataset == dataset) & repo.catalog.condition.isin(["clean", "recorded"])]
    return {row.sequence: (f"{row.sequence} · {row.subject}" if row.subject else row.sequence)
            for row in catalog.itertuples()}


@st.cache_data(show_spinner=False, max_entries=64)
def _noisy(dataset, sequence, method, rate, seed):
    """Clean observations, noisy observations, flags and (HASC) raw signals."""
    dataset_name = "EEG" if dataset == "EEG Eye State" else dataset
    seq = noisy_input(dataset_name, sequence, float(rate), 0, method, base_seed=None if dataset == "Synthetic" else int(seed))
    clean = seq.clean_observations if seq.clean_observations is not None else seq.observations
    flags = seq.noise_flags if seq.noise_flags is not None else np.zeros(seq.n, bool)
    if dataset == "Synthetic":
        return clean, seq.observations, flags, None, None, seq.reference
    if method == "signal":
        raw_clean = _repo().source(f"{sequence}_clean" if dataset == "HASC" else sequence).raw
        return clean, seq.observations, flags, raw_clean, seq.raw, None
    return clean, seq.observations, flags, None, None, None


def _segments(repo, dataset, sequence):
    if dataset == "Synthetic":
        return generate_synthetic(int(sequence), generation_profile(repo), ["clean"])[0].segments, 3
    r = repo.load(f"{sequence}_clean" if dataset == "HASC" else sequence)
    return r.segments, r.k


def stream_figure(clean, noisy, k, start, end, segments):
    idx = np.arange(start, end + 1)
    changed = idx[clean[idx] != noisy[idx]]
    fig = make_subplots(rows=2, cols=1, shared_xaxes=True, vertical_spacing=.08,
                        subplot_titles=("Clean categories", "After noise · red = category changed"))
    for row, obs in ((1, clean), (2, noisy)):
        fig.add_trace(go.Scattergl(x=idx, y=obs[idx], mode="markers", marker={"size": 4, "color": "#475569"},
                                   name="clean" if row == 1 else "noisy", showlegend=False,
                                   hovertemplate="Index %{x}<br>C%{y}<extra></extra>"), row=row, col=1)
    fig.add_trace(go.Scattergl(x=changed, y=noisy[changed], mode="markers", name="Changed by noise",
                               marker={"size": 6, "color": "#dc2626"},
                               hovertemplate="Index %{x}<br>noisy C%{y}<extra>changed</extra>"), row=2, col=1)
    for s in segments:
        if s.kind != "initial" and start <= s.start <= end:
            color, dash = BOUNDARIES.get(s.kind, ("#64748b", "dash"))
            fig.add_vline(x=s.start, line_color=color, line_dash=dash, line_width=1)
    for row in (1, 2):
        fig.update_yaxes(tickvals=list(range(k)), ticktext=[f"C{c}" for c in range(k)], range=[-.6, k - .4],
                         row=row, col=1)
    fig.update_xaxes(title="Observation index", row=2, col=1)
    return _layout(fig, "The same stretch before and after noise", 460)


def signal_figure(raw_clean, raw_noisy, start, end, axis):
    idx = np.arange(start, end + 1)
    names = ["x", "y", "z"]
    fig = go.Figure()
    fig.add_trace(go.Scattergl(x=idx, y=raw_noisy[idx, axis], mode="lines", name="After noise",
                               line={"color": "#2563eb", "width": 1}))
    fig.add_trace(go.Scattergl(x=idx, y=raw_clean[idx, axis], mode="lines", name="Clean",
                               line={"color": "#334155", "width": 1.3}))
    fig.update_xaxes(title="Observation index (one accelerometer row each)")
    fig.update_yaxes(title=f"Acceleration {names[axis]}")
    return _layout(fig, f"Raw acceleration {names[axis]} · clean vs noisy", 330)


def confusion_figure(confusion):
    k = len(confusion)
    rows = confusion.sum(axis=1, keepdims=True)
    share = np.divide(100 * confusion, rows, out=np.zeros_like(confusion, dtype=float), where=rows > 0)
    fig = go.Figure(go.Heatmap(z=share, x=[f"C{c}" for c in range(k)], y=[f"C{c}" for c in range(k)],
                               colorscale="Blues", zmin=0, zmax=100, text=np.round(share, 1),
                               texttemplate="%{text}", customdata=confusion,
                               hovertemplate="Clean %{y} → noisy %{x}<br>%{z:.1f}% (%{customdata} obs.)<extra></extra>",
                               colorbar={"title": "% of row"}))
    fig.update_xaxes(title="Category after noise")
    fig.update_yaxes(title="Clean category", autorange="reversed")
    return _layout(fig, "Where each clean category goes after noise", max(300, 40 * k + 140))


def segment_figure(clean_freq, noisy_freq, label):
    k = len(clean_freq)
    fig = go.Figure([go.Bar(x=[f"C{c}" for c in range(k)], y=100 * clean_freq, name="Clean (scoring reference)",
                            marker_color="#94a3b8"),
                     go.Bar(x=[f"C{c}" for c in range(k)], y=100 * noisy_freq, name="After noise (what SLWE sees)",
                            marker_color="#2563eb")])
    fig.update_yaxes(title="Share of the segment (%)")
    return _layout(fig, f"Segment {label}", 320)


def curve_figures(curve, dataset, method, k):
    first = go.Figure()
    first.add_trace(go.Scatter(x=curve.rate, y=curve.rate, mode="lines", name="Changed = ω",
                               line={"color": "#cbd5e1", "dash": "dash"}))
    first.add_trace(go.Scatter(x=curve.rate, y=curve.changed_share, mode="lines+markers",
                               name="Categories actually changed", line={"color": "#2563eb"}))
    first.update_xaxes(title="Noise rate ω")
    first.update_yaxes(title="Share of observations", rangemode="tozero")
    _layout(first, "Nominal noise rate vs categories that really change", 320)
    second = go.Figure()
    second.add_trace(go.Scatter(x=curve.rate, y=curve.mean_change_TV, mode="lines+markers",
                                name="Size of the change at boundaries", line={"color": "#2563eb"}))
    second.add_trace(go.Scatter(x=curve.rate, y=curve.mean_noise_floor_TV, mode="lines+markers",
                                name="Noise floor (clean vs noisy, same segment)", line={"color": "#ea580c"}))
    if method == "categorical" and dataset == "Synthetic":
        shrink = np.clip(1 - curve.rate * k / (k - 1), None, None)
        second.add_trace(go.Scatter(x=curve.rate, y=curve.mean_change_TV_clean * np.abs(shrink), mode="lines",
                                    name="Theory: change × |1 − ωK/(K−1)|", line={"color": "#93c5fd", "dash": "dot"}))
    second.update_xaxes(title="Noise rate ω")
    second.update_yaxes(title="TV distance", rangemode="tozero")
    _layout(second, "How noise shrinks the change and raises the floor", 340)
    return first, second


def noise_lab(repo):
    with st.sidebar:
        st.markdown("#### Noise Lab inputs")
        dataset = st.selectbox("Dataset", list(DATASETS), key="noise_dataset")
        sources = _sources(repo, dataset)
        sequence = st.selectbox("Recording / seed", list(sources), format_func=sources.get, key="noise_seq_" + dataset)
        methods = ["signal", "categorical"] if dataset in ("HASC", "HAPT") else ["categorical"]
        method = st.radio("Noise mechanism", methods, format_func=METHODS.get, key="noise_method_" + dataset)
        rate = st.slider("Noise rate ω", 0.0, 0.8, HASC_EXPERIMENT_RATE, 0.05, key="noise_rate",
                         help="Share of observations (or HASC raw rows) the noise process disturbs.")
        seed = int(st.number_input("Noise seed", min_value=0, value=HASC_EXPERIMENT_SEED if dataset in ("HASC", "HAPT") else 0,
                                   step=1, key="noise_seed_" + dataset, disabled=dataset == "Synthetic",
                                   help="HASC: 261271 with ω=0.20 reproduces the saved noisy recordings exactly. "
                                        "Synthetic noise is tied to the generator seed, as in the benchmark."))
    st.title("Noise Lab")
    st.caption("WHAT 'NOISE RATE' MEANS IN OUR EXPERIMENTS · WHAT IT DOES TO THE CATEGORIES SLWE RECEIVES")
    used = {"HASC": method == "signal", "Synthetic": True}.get(dataset, False)
    if used:
        st.success(f"This is the noise mechanism used in the thesis experiments for {dataset} (with ω = 0.20).")
    else:
        st.warning(f"No noise was added to {dataset} in the thesis experiments. This view shows what the "
                   f"synthetic-style category replacement would do to it.")
    st.markdown(f"**{METHODS[method]}.** {METHOD_EXPLANATIONS[method]}")

    clean, noisy, flags, raw_clean, raw_noisy, truth = _noisy(dataset, sequence, method, float(rate), seed)
    clean, noisy = np.asarray(clean), np.asarray(noisy)
    segments, k = _segments(repo, dataset, sequence)
    prof = noise_profile(clean, noisy, flags, k)
    cols = st.columns(5)
    cols[0].metric("Nominal noise rate ω", f"{rate:.0%}")
    cols[1].metric("Disturbed observations", f"{prof['selected_share']:.1%}")
    cols[2].metric("Categories actually changed", f"{prof['changed_share']:.1%}",
                   help="Share of observations whose category differs from the clean stream.")
    cols[3].metric("Same category as previous step", f"{prof['repeat_noisy']:.0%}",
                   delta=f"{100 * (prof['repeat_noisy'] - prof['repeat_clean']):+.0f} pts vs clean", delta_color="off")
    cols[4].metric("Mean run length", f"{prof['mean_run_noisy']:.1f}",
                   delta=f"clean {prof['mean_run_clean']:.1f}", delta_color="off")
    if prof["changed_given_selected"] is not None and method == "signal":
        st.caption(f"Only {prof['changed_given_selected']:.0%} of the disturbed rows moved to a different cluster; the "
                   f"rest stayed in their clean category.")

    st.subheader("1 · The stream before and after noise")
    n = len(clean)
    default_end = min(n - 1, 1499)
    c1, c2 = st.columns(2)
    start = int(c1.number_input("Start index", 0, n - 1, 0, key="noise_start_" + dataset))
    end = int(c2.number_input("End index (inclusive)", 0, n - 1, default_end, key="noise_end_" + dataset))
    if start > end:
        st.warning("Start must not exceed end.")
        return
    show(stream_figure(clean, noisy, k, start, end, segments), f"{sequence}_noise_stream")
    how_to_read("noise_stream")
    if raw_clean is not None:
        axis = st.radio("Accelerometer axis", [0, 1, 2], format_func=lambda a: "xyz"[a], horizontal=True,
                        key="noise_axis")
        show(signal_figure(raw_clean, raw_noisy, start, end, axis), f"{sequence}_noise_signal")
        how_to_read("noise_signal")

    st.subheader("2 · Where the changed observations go")
    show(confusion_figure(prof["confusion"]), f"{sequence}_noise_confusion")
    how_to_read("confusion")

    st.subheader("3 · What noise does to each segment")
    table = segment_table(segments, clean, noisy, k)
    options = table.segment.tolist()
    chosen = st.selectbox("Segment", options, key="noise_segment_" + dataset,
                          format_func=lambda s: f"{s} · {table.set_index('segment').loc[s, 'label']}")
    s = next(seg for seg in segments if seg.id == chosen)
    from .noise import frequencies
    show(segment_figure(frequencies(clean[s.start:s.stop], k), frequencies(noisy[s.start:s.stop], k),
                        f"{s.id} · {s.label} · [{s.start}, {s.stop})"), f"{sequence}_noise_segment")
    how_to_read("segment_freq")
    view = table.rename(columns={"noise_floor_TV": "Noise floor (TV)", "changed_share": "Changed share",
                                 "change_TV_clean": "Change from previous · clean",
                                 "change_TV_noisy": "Change from previous · noisy",
                                 "change_kept_%": "Change kept (%)"})
    st.dataframe(view.round(3), hide_index=True, width="stretch")
    st.caption("'Change from previous' is the TV distance between this segment's category shares and the previous "
               "segment's. 'Change kept' shows how much of that change survives the noise.")
    if method == "categorical":
        theory = categorical_theory(np.full(k, 1 / k), rate, k)
        st.caption(f"Theory for category replacement with K={k}: any change between two segments keeps a factor "
                   f"1 − ωK/(K−1) = {theory['shrink']:.2f} of its size. At ω = {(k - 1) / k:.2f} the observed stream "
                   f"no longer depends on the segment.")

    st.subheader("4 · The whole picture across noise rates")
    rates = np.round(np.arange(0, 0.81, 0.05), 2)
    curve = summary_curve(clean, k, segments, rates,
                          lambda w: _noisy(dataset, sequence, method, float(w), seed)[1:3])
    a, b = curve_figures(curve, dataset, method, k)
    left, right = st.columns(2)
    with left:
        show(a, f"{sequence}_rate_curve")
        how_to_read("rate_curve")
    with right:
        show(b, f"{sequence}_change_curve")
        how_to_read("change_curve")
    if dataset == "HASC" and method == "signal":
        with st.expander("All 18 HASC recordings at the experiment setting (ω = 0.20, seed 261271)"):
            rows = []
            for seq in _sources(repo, "HASC"):
                c, z, f, *_ = _noisy("HASC", seq, "signal", HASC_EXPERIMENT_RATE, HASC_EXPERIMENT_SEED)
                k_seq = repo.load(f"{seq}_clean").k
                p = noise_profile(np.asarray(c), np.asarray(z), f, k_seq)
                rows.append({"Recording": seq, "K": k_seq,
                             "Disturbed rows": f"{p['selected_share']:.1%}",
                             "Categories changed": f"{p['changed_share']:.1%}",
                             "Changed among disturbed": f"{p['changed_given_selected']:.0%}",
                             "Repeat share clean → noisy": f"{p['repeat_clean']:.0%} → {p['repeat_noisy']:.0%}"})
            st.dataframe(pd.DataFrame(rows), hide_index=True, width="stretch")
            st.caption("Recordings with more clusters (larger K) change more often: their clusters are closer together, "
                       "so a disturbed row is more likely to cross into another one.")
