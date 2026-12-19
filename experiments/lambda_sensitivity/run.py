"""Does FA-SLWE at λ = 0.99 beat SLWE at every λ?

A smaller λ makes SLWE adapt faster after a change but fluctuate more in stationary
periods, so the best fixed λ trades the two error sources. This experiment compares
FA-SLWE at λ = 0.99 with SLWE at every λ in LAMBDAS, including the best λ of each test
set chosen in hindsight (which favours SLWE), and tests the window rule of Section 3.3:

1. slwe      SLWE at every λ on the test inputs
2. frozen    FA-SLWE at λ = 0.99 with the paper's frozen settings
3. rule      FA-SLWE at every λ with w = round(ln 2 / ln(1/λ)) (the half-life of the
             estimator) and θ selected on development data from THETAS
             synthetic: dev seeds 1100-1109; HASC subjects 101-104 (mean of clean and noisy
             pooled PRIAE), also used for HAPT and EEG; CWRU loads 0/1 hp

Errors are split into the transition (first TRANSITION observations after each change) and
the rest of the scored observations (stationary). Real data use the paper's alphabets and
references; noisy inputs are scored against the clean reference, as in the paper.

    python -m experiments.lambda_sensitivity.run
"""

from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from datasets import catalog
from experiments.common import clean_input, noisy_input
from experiments.heldout_full_skipping.run import HASC_DEV
from slwe import run_skipping, slwe, tv_errors

OUT = Path(__file__).resolve().parent / "results"
LAMBDAS = [0.7, 0.8, 0.9, 0.95, 0.97, 0.99, 0.995, 0.998, 0.999]
THETAS = [0.01, 0.025, 0.05, 0.075, 0.1, 0.125, 0.15, 0.175, 0.2, 0.25, 0.3, 0.35, 0.4]
FROZEN = {"Synthetic": (10, 0.025), "HASC": (80, 0.175), "HAPT": (80, 0.175), "CWRU": (40, 0.15), "EEG": (80, 0.175)}
TUNED_ON = {"Synthetic": "Synthetic", "HASC": "HASC", "HAPT": "HASC", "EEG": "HASC", "CWRU": "CWRU"}
TRANSITION = 300
SYN_TEST, SYN_DEV = range(2000, 2030), range(1100, 1110)


def half_life(lam):
    return max(2, int(round(np.log(2) / np.log(1 / lam))))


def inputs():
    """(group, split, dataset, sequence, condition); group = dataset for tuning."""
    out = []
    for s in SYN_TEST:
        out += [("Synthetic", "test", "Synthetic", s, c) for c in ("clean", "noisy")]
    for s in SYN_DEV:
        out += [("Synthetic", "dev", "Synthetic", s, c) for c in ("clean", "noisy")]
    c = catalog()
    for r in c[(c.dataset == "HASC") & (c.condition == "clean")].itertuples():
        split = "dev" if r.subject in HASC_DEV else "test"
        out += [("HASC", split, "HASC", r.sequence, cond) for cond in ("clean", "noisy")]
    for seq in c[c.dataset == "HAPT"].sequence:
        out.append(("HAPT", "test", "HAPT", seq, "clean"))
    for seq in c[c.dataset == "CWRU"].sequence:
        out.append(("CWRU", "dev" if ("_L0-" in seq or "_L1-" in seq) else "test", "CWRU", seq, "clean"))
    out.append(("EEG", "test", "EEG", "eeg", "clean"))
    return out


def stream(dataset, sequence, condition):
    if dataset == "Synthetic":
        from datasets.synthetic import benchmark
        return benchmark(int(sequence))[condition]
    return clean_input(dataset, sequence) if condition == "clean" else noisy_input(dataset, sequence, 0.2)


def masks(seq):
    trans = np.zeros(seq.n, bool)
    for start, stop in seq.changes:
        trans[start:min(start + TRANSITION, stop)] = True
    return seq.mask & trans, seq.mask & ~trans


def scores(seq, est, tmask, smask):
    e = tv_errors(seq.reference, est)
    e = np.where(seq.mask, e, 0.0)
    return float(e[seq.mask].sum()), float(e[tmask].sum()), float(e[smask].sum())


def _job(args):
    group, split, dataset, sequence, condition = args
    seq = stream(dataset, sequence, condition)
    tmask, smask = masks(seq)
    rows = []
    base = dict(group=group, split=split, dataset=dataset, sequence=str(sequence), condition=condition)
    if split == "test":
        for lam in LAMBDAS:
            full, tr, st = scores(seq, slwe(seq.observations, seq.k, lam), tmask, smask)
            rows.append({**base, "method": "SLWE", "lam": lam, "w": np.nan, "theta": np.nan,
                         "IAE": full, "IAE_transition": tr, "IAE_stationary": st, "jumps": 0})
        w, th = FROZEN[dataset]
        run = run_skipping(seq.observations, seq.k, 0.99, w, th)
        full, tr, st = scores(seq, run.estimates, tmask, smask)
        rows.append({**base, "method": "FA-SLWE frozen", "lam": 0.99, "w": w, "theta": th,
                     "IAE": full, "IAE_transition": tr, "IAE_stationary": st, "jumps": len(run.skip_times)})
    else:
        for lam in LAMBDAS:
            w = half_life(lam)
            ref = scores(seq, slwe(seq.observations, seq.k, lam), tmask, smask)[0]
            for th in THETAS:
                if th > 1 - lam ** (w - 1):
                    continue
                run = run_skipping(seq.observations, seq.k, lam, w, th)
                rows.append({**base, "method": "rule dev", "lam": lam, "w": w, "theta": th,
                             "IAE": scores(seq, run.estimates, tmask, smask)[0], "IAE_SLWE_same_lam": ref})
    return rows


def _rule_test_job(args):
    group, split, dataset, sequence, condition, lam, w, th = args
    seq = stream(dataset, sequence, condition)
    tmask, smask = masks(seq)
    run = run_skipping(seq.observations, seq.k, lam, w, th)
    full, tr, st = scores(seq, run.estimates, tmask, smask)
    return dict(group=group, split=split, dataset=dataset, sequence=str(sequence), condition=condition,
                method="FA-SLWE rule", lam=lam, w=w, theta=th, IAE=full, IAE_transition=tr, IAE_stationary=st,
                jumps=len(run.skip_times))


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    jobs = inputs()
    with Pool() as pool:
        rows = [r for chunk in pool.map(_job, jobs, chunksize=1) for r in chunk]
        frame = pd.DataFrame(rows)
        dev = frame[frame.method == "rule dev"]
        dev.to_csv(OUT / "rule_dev.csv", index=False)
        pooled = (dev.groupby(["group", "lam", "w", "theta", "condition"])
                  .apply(lambda d: (d.IAE_SLWE_same_lam.sum() - d.IAE.sum()) / d.IAE_SLWE_same_lam.sum(),
                         include_groups=False).unstack("condition").mean(axis=1).rename("dev_priae").reset_index())
        best = pooled.loc[pooled.groupby(["group", "lam"]).dev_priae.idxmax()]
        best.to_csv(OUT / "rule_selected.csv", index=False)
        choice = {(b.group, b.lam): (int(b.w), float(b.theta)) for b in best.itertuples()}
        tests = [j for j in jobs if j[1] == "test"]
        rule_jobs = [(*j, lam, *choice[(TUNED_ON[j[2]], lam)]) for j in tests for lam in LAMBDAS]
        rule = pd.DataFrame(pool.map(_rule_test_job, rule_jobs, chunksize=2))
    test = pd.concat([frame[frame.method != "rule dev"], rule], ignore_index=True)
    test.to_csv(OUT / "test_runs.csv", index=False)
    summary = (test.groupby(["dataset", "condition", "method", "lam"])
               [["IAE", "IAE_transition", "IAE_stationary", "jumps"]].sum().reset_index())
    summary.to_csv(OUT / "summary.csv", index=False)
    print(summary.to_string(index=False))


if __name__ == "__main__":
    main()
