"""Frozen long-window full skipping on a dataset that was never used for tuning: HAPT.

The settings were chosen on HASC and CWRU development data (heldout_full_skipping/results/selection.json)
before HAPT was downloaded; nothing here is tuned. HAPT is prepared with the HASC
protocol (datasets/prepare/common.py) and run clean and with 20% raw-signal noise.

For every input: PRIAE vs SLWE, the same number of skips at random times (10 repeats), detection F1,
skips per 1,000 observations and the harmful share of skips; the paper setting (w=10, θ=0.025) is
included for reference, without the random-timing control.

    python -m experiments.new_datasets.run
"""

import json
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from datasets import catalog
from experiments.common import clean_input, noisy_input
from experiments.heldout_full_skipping.run import OUT as HELDOUT, control_table, score
from slwe import run_skipping, slwe, tv_errors

OUT = Path(__file__).resolve().parent / "results"
DATASETS = ("HAPT",)
REPEATS = 10


def settings():
    sel = json.loads((HELDOUT / "selection.json").read_text())
    return {"HASC-selected": (sel["HASC"]["w"], sel["HASC"]["theta"], REPEATS),
            "CWRU-selected": (sel["CWRU"]["w"], sel["CWRU"]["theta"], REPEATS),
            "w120-theta0.25": (120, 0.25, REPEATS),
            "paper setting": (10, 0.025, 0)}


def _job(args):
    dataset, sequence, condition, name, w, theta, repeats = args
    seq = clean_input(dataset, sequence) if condition == "clean" else noisy_input(dataset, sequence, 0.2)
    return {"dataset": dataset, "sequence": sequence, "subject": seq.subject, "condition": condition,
            "setting": name, "w": w, "theta": theta, **score(seq, w, theta, repeats, 11)}


def _activities(args):
    dataset, sequence, w, theta = args
    seq = clean_input(dataset, sequence)
    reference = np.nan_to_num(seq.reference)
    run = run_skipping(seq.observations, seq.k, 0.99, w, theta)
    e_skip, e_slwe = tv_errors(reference, run.estimates), tv_errors(reference, slwe(seq.observations, seq.k, 0.99))
    t = run.skip_times
    return [{"dataset": dataset, "sequence": sequence, "activity": s.label, "observations": s.length,
             "IAE_SLWE": float(e_slwe[s.start:s.stop].sum()), "IAE_skipping": float(e_skip[s.start:s.stop].sum()),
             "skips": int(((t >= s.start) & (t < s.stop)).sum())} for s in seq.segments]


def activity_breakdown():
    """Where the error changes: clean inputs, HASC-selected setting, pooled per activity."""
    w, theta, _ = settings()["HASC-selected"]
    c = catalog()
    jobs = [(r.dataset, r.sequence, w, theta) for r in c[c.dataset.isin(DATASETS)].itertuples()]
    with Pool() as pool:
        frame = pd.DataFrame([row for chunk in pool.map(_activities, jobs) for row in chunk])
    table = frame.groupby(["dataset", "activity"])[["observations", "IAE_SLWE", "IAE_skipping", "skips"]].sum()
    table["PRIAE_%"] = 100 * (table.IAE_SLWE - table.IAE_skipping) / table.IAE_SLWE
    table["skips_per_1000"] = 1000 * table.skips / table.observations
    table.reset_index().to_csv(OUT / "activity_breakdown.csv", index=False)
    print(table.round(2).to_string())


NOISE_RATES = [0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
NOISE_REPLICATES = 3


def _noise_job(args):
    dataset, sequence, w, theta, rate, replicate = args
    seq = noisy_input(dataset, sequence, rate, replicate)
    clean = clean_input(dataset, sequence)
    return {"dataset": dataset, "sequence": sequence, "setting": "HASC-selected", "w": w, "theta": theta,
            "noise_rate": rate, "replicate": replicate,
            "changed_share": float(np.mean(seq.observations != clean.observations)),
            **score(seq, w, theta, 0, 23 + replicate)}


def noise():
    """PRIAE against the raw-signal noise ratio (HASC setting, three noise draws, no random-timing control)."""
    w, theta, _ = settings()["HASC-selected"]
    c = catalog()
    jobs = [(r.dataset, r.sequence, w, theta, rate, rep) for r in c[c.dataset.isin(DATASETS)].itertuples()
            for rate in NOISE_RATES for rep in range(1 if rate == 0 else NOISE_REPLICATES)]
    with Pool() as pool:
        frame = pd.DataFrame(pool.map(_noise_job, jobs, chunksize=4))
    frame.to_csv(OUT / "noise_runs.csv", index=False)
    per_rep = control_table(frame, ["dataset", "setting", "w", "theta", "noise_rate", "replicate"], 0)
    changed = frame.groupby(["dataset", "noise_rate"]).apply(
        lambda g: np.average(g.changed_share, weights=g.observations), include_groups=False).rename("changed_share")
    table = per_rep.groupby(["dataset", "setting", "w", "theta", "noise_rate"]).agg(
        PRIAE_mean=("PRIAE_%", "mean"), PRIAE_sd=("PRIAE_%", "std"), F1=("F1", "mean"),
        skips_per_1000=("skips_per_1000", "mean"), improved=("improved", "mean"), inputs=("inputs", "first"),
        replicates=("replicate", "nunique")).reset_index().merge(changed.reset_index(), on=["dataset", "noise_rate"])
    table.to_csv(OUT / "noise_summary.csv", index=False)
    print(table.round(2).to_string(index=False))


def main():
    OUT.mkdir(exist_ok=True)
    c = catalog()
    jobs = [(r.dataset, r.sequence, condition, name, w, theta, repeats)
            for r in c[c.dataset.isin(DATASETS)].itertuples()
            for condition in ("clean", "noisy 0.2")
            for name, (w, theta, repeats) in settings().items()]
    with Pool() as pool:
        frame = pd.DataFrame(pool.map(_job, jobs, chunksize=2))
    frame.to_csv(OUT / "runs.csv", index=False)
    tables = []
    for name, (_, _, repeats) in settings().items():
        part = frame[frame.setting == name]
        tables.append(control_table(part, ["dataset", "condition", "setting", "w", "theta"], repeats))
    table = pd.concat(tables, ignore_index=True)
    table.to_csv(OUT / "summary.csv", index=False)
    print(table.round(3).to_string(index=False))
    activity_breakdown()


if __name__ == "__main__":
    import sys
    stage = sys.argv[1] if len(sys.argv) > 1 else None
    {"activities": activity_breakdown, "noise": noise}.get(stage, main)()
