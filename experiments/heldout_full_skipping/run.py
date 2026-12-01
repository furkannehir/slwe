"""Full skipping with a long detector window: tuning on development data, held-out check,
random-timing control, detection F1 and noise sweep.

Stages (results go to experiments/heldout_full_skipping/results/):

1. grid      full skipping for every (w, θ) on every input (clean HASC, 20%-noisy HASC, CWRU, EEG)
2. select    one (w, θ) per dataset, chosen on development data only
             HASC: subjects 101-104 (mean of clean and 20%-noise pooled PRIAE); CWRU: loads 0/1 HP
3. heldout   the chosen settings on held-out data (HASC subjects 105-107, CWRU 2/3 HP, EEG), compared
             with the same number of skips at random times; detection F1 of the skips
4. noise     stage 3 for noise rates 0-0.7 (HASC raw-signal noise; CWRU/EEG/synthetic category
             replacement), with random-timing controls

    python -m experiments.heldout_full_skipping.run            # all stages
    python -m experiments.heldout_full_skipping.run heldout    # one stage

Estimator: λ = 0.99, full skipping (α = 1) with the window detector C_t >= θ (slwe.run_skipping).
Every input is scored against its clean reference (generating probabilities for synthetic data).
Harmful/beneficial: TV error at the skip step after vs before the jump (strict comparison).
"""

import json
import sys
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from datasets import catalog
from datasets.synthetic import BENCHMARK
from experiments.common import LAMBDA, clean_input, noisy_input
from slwe import detection_f1, iae, pooled_priae, random_times, run_skipping, skip_outcomes, slwe

OUT = Path(__file__).resolve().parent / "results"
WINDOWS = [40, 60, 80, 100, 120, 140, 160, 200]
THRESHOLDS = [0.15, 0.175, 0.2, 0.225, 0.25, 0.275, 0.3, 0.35]
HASC_DEV = {"person101", "person102", "person103", "person104"}
NOISE_RATES = [0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
NOISE_REPLICATES = 3
RANDOM_REPEATS = 30           # random-timing repeats for the held-out table
RANDOM_REPEATS_NOISE = 10     # random-timing repeats per noise rate / replicate
SYNTHETIC_PAPER = (10, 0.025)  # synthetic benchmark setting
F1_TOLERANCE, F1_IGNORE = 200, 500


def sources():
    """(dataset, split, sequence) for every real-data input."""
    c = catalog()
    out = []
    for row in c[(c.dataset == "HASC") & (c.condition == "clean")].itertuples():
        out.append(("HASC", "dev" if row.subject in HASC_DEV else "val", row.sequence))
    for seq in c[c.dataset == "CWRU"].sequence:
        out.append(("CWRU", "dev" if ("_L0-" in seq or "_L1-" in seq) else "val", seq))
    out.append(("EEG", "val", "eeg"))
    return out


def stream(dataset, sequence, condition):
    return clean_input(dataset, sequence) if condition == "clean" else noisy_input(dataset, sequence, 0.2)


def score(seq, w, theta, repeats, seed):
    """Skipping vs SLWE vs random-timing control on one input."""
    run = run_skipping(seq.observations, seq.k, LAMBDA, w, theta)
    base = iae(seq.reference, slwe(seq.observations, seq.k, LAMBDA), seq.mask)
    times = run.skip_times
    outcome = skip_outcomes(seq.reference, run, seq.mask, tolerance=0)
    f1 = detection_f1(times, seq.change_times, F1_TOLERANCE, F1_IGNORE)
    name = str(seq.sequence).removeprefix("seed_")  # synthetic inputs are keyed by the plain seed
    rng = np.random.default_rng([seed, zlib.crc32(name.encode()), w, int(theta * 1e4)])
    row = {"observations": seq.n, "IAE_SLWE": base, "IAE_skipping": iae(seq.reference, run.estimates, seq.mask),
           "skips": len(times), "harmful": outcome["harmful"], "beneficial": outcome["beneficial"],
           "changes_scored": f1["changes"], "skips_scored": f1["skips"], "matched": f1["matched"]}
    for i in range(repeats):
        t = random_times(seq.n, len(times), w, rng)
        row[f"IAE_random_{i}"] = iae(seq.reference, run_skipping(seq.observations, seq.k, LAMBDA, skip_at=t).estimates,
                                     seq.mask)
        row[f"matched_random_{i}"] = detection_f1(t, seq.change_times, F1_TOLERANCE, F1_IGNORE)["matched"]
    return row


def pooled_f1(matched, skips, changes):
    total = np.sum(skips) + np.sum(changes)
    return 2 * np.sum(matched) / total if total else np.nan


def control_table(frame, keys, repeats):
    rows = []
    for key, g in frame.groupby(keys):
        key = key if isinstance(key, tuple) else (key,)
        random = np.array([pooled_priae(g.IAE_SLWE, g[f"IAE_random_{i}"]) for i in range(repeats)])
        random_f1 = np.array([pooled_f1(g[f"matched_random_{i}"], g.skips_scored, g.changes_scored)
                              for i in range(repeats)])
        scored = g.harmful.sum() + g.beneficial.sum()
        rows.append({**dict(zip(keys, key)), "PRIAE_%": pooled_priae(g.IAE_SLWE, g.IAE_skipping),
                     "random_timing_mean_%": random.mean() if repeats else np.nan,
                     "random_timing_best_%": random.max() if repeats else np.nan,
                     "F1": pooled_f1(g.matched, g.skips_scored, g.changes_scored),
                     "random_timing_F1": random_f1.mean() if repeats else np.nan,
                     "skips_per_1000": 1000 * g.skips.sum() / g.observations.sum(),
                     "harmful_share_%": 100 * g.harmful.sum() / scored if scored else np.nan,
                     "improved": int((g.IAE_skipping < g.IAE_SLWE).sum()), "inputs": len(g)})
    return pd.DataFrame(rows)

# ---------------------------------------------------------------------------
# Stage 1: grid
# ---------------------------------------------------------------------------

def _grid_job(args):
    dataset, split, sequence, condition = args
    seq = stream(dataset, sequence, condition)
    base = iae(seq.reference, slwe(seq.observations, seq.k, LAMBDA), seq.mask)
    rows = []
    for w in WINDOWS:
        for theta in THRESHOLDS:
            run = run_skipping(seq.observations, seq.k, LAMBDA, w, theta)
            o = skip_outcomes(seq.reference, run, seq.mask, tolerance=0)
            rows.append({"dataset": dataset, "split": split, "sequence": sequence, "condition": condition,
                         "w": w, "theta": theta, "observations": seq.n, "IAE_SLWE": base,
                         "IAE_skipping": iae(seq.reference, run.estimates, seq.mask), "skips": len(run.skip_times),
                         "harmful": o["harmful"], "beneficial": o["beneficial"]})
    return rows


def stage_grid(pool):
    jobs = [(d, s, q, "clean") for d, s, q in sources()]
    jobs += [("HASC", s, q, "noisy 0.2") for d, s, q in sources() if d == "HASC"]
    rows = [r for chunk in pool.map(_grid_job, jobs) for r in chunk]
    pd.DataFrame(rows).to_csv(OUT / "grid.csv", index=False)
    print(f"grid: {len(rows)} rows")

# ---------------------------------------------------------------------------
# Stage 2: selection on development data only
# ---------------------------------------------------------------------------

def _summary(frame, keys):
    rows = []
    for key, g in frame.groupby(keys):
        key = key if isinstance(key, tuple) else (key,)
        scored = g.harmful.sum() + g.beneficial.sum()
        rows.append({**dict(zip(keys, key)), "PRIAE_%": pooled_priae(g.IAE_SLWE, g.IAE_skipping),
                     "skips_per_1000": 1000 * g.skips.sum() / g.observations.sum(),
                     "harmful_share_%": 100 * g.harmful.sum() / scored if scored else np.nan,
                     "improved": int((g.IAE_skipping < g.IAE_SLWE).sum()), "inputs": len(g)})
    return pd.DataFrame(rows)


def stage_select(pool=None):
    grid = pd.read_csv(OUT / "grid.csv")
    summary = _summary(grid, ["dataset", "split", "condition", "w", "theta"])
    summary.to_csv(OUT / "grid_summary.csv", index=False)
    hasc = summary[(summary.dataset == "HASC") & (summary.split == "dev")]
    score_ = hasc.pivot_table(index=["w", "theta"], columns="condition", values="PRIAE_%").mean(axis=1)
    cwru = summary[(summary.dataset == "CWRU") & (summary.split == "dev")].set_index(["w", "theta"])["PRIAE_%"]
    selection = {
        "HASC": {"w": int(score_.idxmax()[0]), "theta": float(score_.idxmax()[1]),
                 "rule": "max mean(clean, 20%-noise) pooled PRIAE on subjects 101-104",
                 "development_score_%": float(score_.max())},
        "CWRU": {"w": int(cwru.idxmax()[0]), "theta": float(cwru.idxmax()[1]),
                 "rule": "max pooled PRIAE on 0/1 HP scenarios", "development_score_%": float(cwru.max())},
    }
    (OUT / "selection.json").write_text(json.dumps(selection, indent=2))
    print("selection:", {k: (v["w"], v["theta"]) for k, v in selection.items()})


def settings():
    sel = json.loads((OUT / "selection.json").read_text())
    return {"HASC-selected": (sel["HASC"]["w"], sel["HASC"]["theta"]),
            "CWRU-selected": (sel["CWRU"]["w"], sel["CWRU"]["theta"]),
            "w120-theta0.25 (chosen with all HASC data)": (120, 0.25)}

# ---------------------------------------------------------------------------
# Stage 3: held-out evaluation with random-timing control and F1
# ---------------------------------------------------------------------------

def _heldout_job(args):
    dataset, sequence, name, w, theta, condition = args
    seq = stream(dataset, sequence, condition)
    return {"dataset": dataset, "sequence": sequence, "setting": name, "w": w, "theta": theta,
            "condition": condition, **score(seq, w, theta, RANDOM_REPEATS, 11)}


def stage_heldout(pool):
    jobs = []
    for dataset, split, sequence in sources():
        if split != "val":
            continue
        for name, (w, theta) in settings().items():
            jobs.append((dataset, sequence, name, w, theta, "clean"))
            if dataset == "HASC":
                jobs.append((dataset, sequence, name, w, theta, "noisy 0.2"))
    frame = pd.DataFrame(pool.map(_heldout_job, jobs))
    frame.to_csv(OUT / "heldout_runs.csv", index=False)
    table = control_table(frame, ["dataset", "condition", "setting", "w", "theta"], RANDOM_REPEATS)
    table.to_csv(OUT / "heldout_summary.csv", index=False)
    print(table.round(3).to_string(index=False))

# ---------------------------------------------------------------------------
# Stage 4: noise sweep
# ---------------------------------------------------------------------------

def _noise_job(args):
    dataset, sequence, name, w, theta, rate, replicate = args
    seq = noisy_input(dataset, sequence, rate, replicate)
    clean = clean_input(dataset, sequence)
    return {"dataset": dataset, "sequence": sequence, "setting": name, "w": w, "theta": theta,
            "noise_rate": rate, "replicate": replicate,
            "changed_share": float(np.mean(seq.observations != clean.observations)),
            "noise": "raw-signal (thesis method)" if dataset == "HASC" else "category replacement",
            **score(seq, w, theta, RANDOM_REPEATS_NOISE, 23 + replicate)}


def stage_noise(pool):
    sel = settings()
    plan = {"HASC": [("HASC-selected", sel["HASC-selected"])],
            "CWRU": [("CWRU-selected", sel["CWRU-selected"])],
            "EEG": [("HASC-selected", sel["HASC-selected"])],
            "Synthetic": [("synthetic paper setting", SYNTHETIC_PAPER), ("HASC-selected", sel["HASC-selected"])]}
    inputs = [(d, q) for d, s, q in sources() if s == "val"]
    inputs += [("Synthetic", str(s)) for s in BENCHMARK["evaluation_seeds"]]
    jobs = [(dataset, sequence, name, w, theta, rate, r)
            for dataset, sequence in inputs for name, (w, theta) in plan[dataset]
            for rate in NOISE_RATES for r in range(1 if rate == 0 else NOISE_REPLICATES)]
    frame = pd.DataFrame(pool.map(_noise_job, jobs, chunksize=4))
    frame.to_csv(OUT / "noise_runs.csv", index=False)
    per_replicate = control_table(frame, ["dataset", "setting", "w", "theta", "noise_rate", "replicate"],
                                  RANDOM_REPEATS_NOISE)
    changed = frame.groupby(["dataset", "setting", "noise_rate"]).apply(
        lambda g: np.average(g.changed_share, weights=g.observations), include_groups=False).rename("changed_share")
    table = per_replicate.groupby(["dataset", "setting", "w", "theta", "noise_rate"]).agg(
        PRIAE_mean=("PRIAE_%", "mean"), PRIAE_sd=("PRIAE_%", "std"),
        random_timing_mean=("random_timing_mean_%", "mean"), F1=("F1", "mean"),
        random_timing_F1=("random_timing_F1", "mean"), skips_per_1000=("skips_per_1000", "mean"),
        harmful_share=("harmful_share_%", "mean"), improved=("improved", "mean"), inputs=("inputs", "first"),
        replicates=("replicate", "nunique")).reset_index()
    table = table.merge(changed.reset_index(), on=["dataset", "setting", "noise_rate"])
    table.to_csv(OUT / "noise_summary.csv", index=False)
    print(table.round(2).to_string(index=False))
    _noise_figure(table)


def _noise_figure(table):
    try:
        import plotly.graph_objects as go
    except ImportError:
        return
    fig = go.Figure()
    colors = {"HASC": "#2563eb", "CWRU": "#16a34a", "EEG": "#dc2626", "Synthetic": "#9333ea"}
    for (dataset, setting), g in table.groupby(["dataset", "setting"]):
        dash = "dot" if setting == "synthetic paper setting" else "solid"
        fig.add_trace(go.Scatter(x=g.noise_rate, y=g.PRIAE_mean, mode="lines+markers",
                                 name=f"{dataset} · {setting} (w={g.w.iloc[0]}, θ={g.theta.iloc[0]})",
                                 line={"color": colors[dataset], "dash": dash},
                                 error_y={"type": "data", "array": g.PRIAE_sd.fillna(0), "visible": True}))
        fig.add_trace(go.Scatter(x=g.noise_rate, y=g.random_timing_mean, mode="lines", showlegend=False,
                                 line={"color": colors[dataset], "dash": "dash", "width": 1}, opacity=.5,
                                 name=f"{dataset} random timing"))
    fig.add_hline(y=0, line_color="#94a3b8")
    fig.update_layout(title="Full skipping on held-out inputs: PRIAE vs noise rate "
                            "(thin dashed = same number of skips at random times)",
                      xaxis_title="Noise rate ω", yaxis_title="PRIAE (%) · positive = better than SLWE",
                      template="plotly_white", height=560)
    fig.write_html(OUT / "noise_priae.html", include_plotlyjs="cdn")


STAGES = {"grid": stage_grid, "select": stage_select, "heldout": stage_heldout, "noise": stage_noise}

if __name__ == "__main__":
    OUT.mkdir(exist_ok=True)
    chosen = sys.argv[1:] or list(STAGES)
    with Pool() as pool:
        for name in chosen:
            STAGES[name](pool)
