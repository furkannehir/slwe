"""Fair comparison of SLWE, FA-SLWE, SLWE-ALM and Hammer-Yazidi.

Every method gets the same development data and a comparable tuning budget (about 60
settings; SLWE has one parameter, so its grid is the λ grid), and is then evaluated with
the selected setting on the same test data:

    development   synthetic seeds 1100-1109 (clean and noisy) -> synthetic test (seeds 2000-2029)
                  HASC subjects 101-104 (clean and noisy)     -> HASC 105-107, HAPT, EEG
                  CWRU loads 0/1 hp                           -> CWRU loads 2/3 hp
    selection     lowest mean over conditions of (pooled dev IAE / pooled dev IAE of SLWE λ=0.99)

Grids (published configurations included):
    SLWE           λ in LAMBDAS
    FA-SLWE        λ in {0.95, 0.97, 0.99, 0.995, 0.998} x w in {m*/2, m*} (m* = ln2/ln(1/λ))
                   x θ in {0.025, 0.05, 0.1, 0.15, 0.2, 0.3}
    SLWE-ALM       explore rate {0.02, 0.05, 0.1, 0.2} x exploit rate {0.002, 0.005, 0.01, 0.02}
                   x stationarity threshold {0.001, 0.005} x deviation threshold {2.576, 3.291}
                   (window 10, count threshold 1, as in the published multinomial configuration)
    Hammer-Yazidi  λ in {0.95, 0.97, 0.99, 0.995, 0.998} x α in {1e-2, 1e-3, 1e-4, 1e-5}
                   x testing interval {1, 10, 50}

To show how much each comparison depends on the chosen setting, every setting of every
method is also scored on the synthetic, HASC and CWRU test data (not on HAPT and EEG,
where only the selected settings are run).

    python -m experiments.baselines.run
"""

import itertools
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.lambda_sensitivity.run import inputs, masks, scores, stream
from experiments.methods import estimate
from slwe import run_skipping, slwe

OUT = Path(__file__).resolve().parent / "results"
LAMBDAS = [0.7, 0.8, 0.9, 0.95, 0.97, 0.99, 0.995, 0.998, 0.999]
TUNED_ON = {"Synthetic": "Synthetic", "HASC": "HASC", "HAPT": "HASC", "EEG": "HASC", "CWRU": "CWRU"}
FULL_GRID_ON_TEST = {"Synthetic", "HASC", "CWRU"}


def half_life(lam):
    return np.log(2) / np.log(1 / lam)


def grids():
    g = {"SLWE": [{"lam": l} for l in LAMBDAS]}
    g["FA-SLWE"] = [{"lam": l, "w": max(2, int(round(f * half_life(l)))), "theta": th}
                    for l in [0.95, 0.97, 0.99, 0.995, 0.998] for f in (0.5, 1.0)
                    for th in [0.025, 0.05, 0.1, 0.15, 0.2, 0.3]]
    g["SLWE-ALM"] = [{"learning_rate_explore": a, "learning_rate_exploit": b, "reg_mean_mstd_ws": 10,
                      "reg_mean_mstd_sth": s, "deviation_severity_th": d, "deviation_count_th": 1}
                     for a, b, s, d in itertools.product([0.02, 0.05, 0.1, 0.2], [0.002, 0.005, 0.01, 0.02],
                                                         [0.001, 0.005], [2.576, 3.291])]
    g["Hammer-Yazidi"] = [{"learning_coefficient": l, "alpha": a, "testing_interval": t, "min_samples": 2,
                           "initialization": "first_observation", "variance_mode": "effective_sample_mean"}
                          for l, a, t in itertools.product([0.95, 0.97, 0.99, 0.995, 0.998],
                                                           [1e-2, 1e-3, 1e-4, 1e-5], [1, 10, 50])]
    g["FA-SLWE-S"] = [{"lam": l, "w": max(2, int(round(f * half_life(l)))), "theta": th, "lam_slow": ls,
                       "catch_up": cu}
                      for l in [0.97, 0.99, 0.995] for f in (0.5, 1.0) for th in [0.1, 0.15, 0.2]
                      for ls, cu in [(0.995, None), (0.999, 0.1), (0.9999, 0.1)]]
    return g


GRIDS = grids()


def run_method(method, cfg, seq):
    if method == "SLWE":
        return slwe(seq.observations, seq.k, cfg["lam"])
    if method == "FA-SLWE":
        return run_skipping(seq.observations, seq.k, cfg["lam"], cfg["w"], cfg["theta"]).estimates
    if method == "FA-SLWE-S":
        return run_skipping(seq.observations, seq.k, cfg["lam"], cfg["w"], cfg["theta"], lam_slow=cfg["lam_slow"],
                            catch_up=cfg["catch_up"]).estimates
    if method == "SLWE-ALM":
        return estimate("alm", seq.observations, seq.k, cfg)
    if method == "Hammer-Yazidi":
        return estimate("hammer_yazidi", seq.observations, seq.k, cfg)
    raise KeyError(method)


def _job(args):
    (group, split, dataset, sequence, condition), method, which = args
    seq = stream(dataset, sequence, condition)
    tmask, smask = masks(seq)
    configs = (range(len(GRIDS[method])) if which is None else
               range(*which) if isinstance(which, tuple) else [which])
    rows = []
    for i in configs:
        full, tr, st = scores(seq, run_method(method, GRIDS[method][i], seq), tmask, smask)
        rows.append(dict(group=group, split=split, dataset=dataset, sequence=str(sequence), condition=condition,
                         method=method, config=i, IAE=full, IAE_transition=tr, IAE_stationary=st))
    return rows


def _parts(kind):
    d = OUT / kind
    files = sorted(d.glob("*.csv")) if d.exists() else []
    return pd.concat([pd.read_csv(p) for p in files], ignore_index=True) if files else pd.DataFrame()


def stage_dev(group, method, pool, part=None):
    """part = (start, stop) to tune only configs start..stop-1 (split long stages)."""
    jobs = [(inp, method, part) for inp in inputs() if inp[1] == "dev" and inp[0] == group]
    rows = [r for chunk in pool.map(_job, jobs, chunksize=1) for r in chunk]
    (OUT / "dev").mkdir(parents=True, exist_ok=True)
    suffix = "" if part is None else f"__{part[0]}-{part[1]}"
    pd.DataFrame(rows).to_csv(OUT / "dev" / f"{group}__{method}{suffix}.csv", index=False)


def select():
    dev = _parts("dev")
    pooled = dev.groupby(["group", "condition", "method", "config"]).IAE.sum().reset_index()
    ref = pooled[(pooled.method == "SLWE") & (pooled.config == LAMBDAS.index(0.99))].set_index(
        ["group", "condition"]).IAE
    pooled["ratio"] = pooled.IAE / pooled.set_index(["group", "condition"]).index.map(ref)
    score = pooled.groupby(["group", "method", "config"]).ratio.mean().reset_index()
    score.to_csv(OUT / "dev_scores.csv", index=False)
    selected = score.loc[score.groupby(["group", "method"]).ratio.idxmin()]
    selected.to_csv(OUT / "selected.csv", index=False)
    return {(s.group, s.method): int(s.config) for s in selected.itertuples()}


def stage_test(dataset, method, pool, full_grid=None, part=None):
    choice = {(s.group, s.method): int(s.config) for s in pd.read_csv(OUT / "selected.csv").itertuples()}
    full = dataset in FULL_GRID_ON_TEST if full_grid is None else full_grid
    which = (part if part is not None else None) if full else choice[(TUNED_ON[dataset], method)]
    jobs = [(inp, method, which) for inp in inputs() if inp[1] == "test" and inp[2] == dataset]
    rows = [r for chunk in pool.map(_job, jobs, chunksize=1) for r in chunk]
    (OUT / "test").mkdir(parents=True, exist_ok=True)
    suffix = "" if (part is None or not full) else f"__{part[0]}-{part[1]}"
    pd.DataFrame(rows).to_csv(OUT / "test" / f"{dataset}__{method}{suffix}.csv", index=False)


def summarize():
    choice = {(s.group, s.method): int(s.config) for s in pd.read_csv(OUT / "selected.csv").itertuples()}
    test = _parts("test")
    test["selected"] = [choice[(TUNED_ON[d], m)] == c for d, m, c in zip(test.dataset, test.method, test.config)]
    test.to_csv(OUT / "test_runs.csv", index=False)
    summary = test[test.selected].groupby(["dataset", "condition", "method"])[
        ["IAE", "IAE_transition", "IAE_stationary"]].sum()
    summary.to_csv(OUT / "summary.csv")
    print(summary.round(1).to_string())


def main(argv):
    """Stages (each fits in a few minutes):
        dev GROUP METHOD [START STOP]   tune on one development group (optionally configs START..STOP-1)
        select                choose each method's setting per group
        test DATASET METHOD [START STOP]   evaluate on one test dataset
        summary               combine
        all                   everything in order
    """
    OUT.mkdir(parents=True, exist_ok=True)
    pd.DataFrame([dict(method=m, config=i, **c) for m, g in GRIDS.items() for i, c in enumerate(g)]).to_csv(
        OUT / "grids.csv", index=False)
    stage = argv[0] if argv else "all"
    with Pool() as pool:
        part = (int(argv[3]), int(argv[4])) if len(argv) == 5 else None
        if stage == "dev":
            stage_dev(argv[1], argv[2], pool, part)
        elif stage == "test":
            stage_test(argv[1], argv[2], pool, part=part)
        elif stage == "all":
            for g in ("Synthetic", "HASC", "CWRU"):
                for m in GRIDS:
                    stage_dev(g, m, pool)
            select()
            for d in ("Synthetic", "HASC", "HAPT", "CWRU", "EEG"):
                for m in GRIDS:
                    stage_test(d, m, pool)
    if stage == "select":
        print(select())
    if stage in ("summary", "all"):
        summarize()


if __name__ == "__main__":
    import sys
    main(sys.argv[1:])
