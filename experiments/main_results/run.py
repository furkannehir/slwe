"""The paper's out-of-sample results with FA-SLWE (learning-rate schedule included).

Settings: experiments/settings.py (selected on development data). Test inputs as in
experiments/lambda_sensitivity (synthetic seeds 2000-2029, HASC 105-107, all of HAPT,
CWRU 2/3 hp, EEG). Every input is compared with SLWE at the development-selected λ.

Stages (each fits in a few minutes):
    table DATASET           PRIAE, random-timing control (RANDOM jumps at random times,
                            same number of jumps), detection F1, harmful share, jumps
    noise DATASET           noise sweep, rates NOISE_RATES x NOISE_REPLICATES
                            (HASC/HAPT raw-signal noise, others category replacement)
    summary                 combine

    python -m experiments.main_results.run table HASC
"""

import sys
import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from experiments.common import noisy_input
from experiments.lambda_sensitivity.run import inputs, stream
from experiments.settings import fa_slwe, slwe_lambda
from slwe import detection_f1, iae, pooled_priae, random_times, run_skipping, skip_outcomes, slwe

OUT = Path(__file__).resolve().parent / "results"
RANDOM = {"HAPT": 10}
RANDOM_DEFAULT = 30
NOISE_RATES = [0.0, 0.05, 0.1, 0.2, 0.3, 0.4, 0.5, 0.6, 0.7]
NOISE_REPLICATES = 3
F1_TOLERANCE, F1_IGNORE = 200, 500


def test_inputs(dataset):
    return [i for i in inputs() if i[1] == "test" and i[2] == dataset]


def _table_job(inp):
    group, split, dataset, sequence, condition = inp
    seq = stream(dataset, sequence, condition)
    cfg, lam0 = fa_slwe(dataset), slwe_lambda(dataset)
    run = run_skipping(seq.observations, seq.k, **cfg)
    base = iae(seq.reference, slwe(seq.observations, seq.k, lam0), seq.mask)
    times = run.skip_times
    f1 = detection_f1(times, seq.change_times, F1_TOLERANCE, F1_IGNORE)
    out = skip_outcomes(seq.reference, run, seq.mask, tolerance=0)
    row = dict(dataset=dataset, sequence=str(sequence), condition=condition, observations=seq.n, IAE_SLWE=base,
               IAE_FA=iae(seq.reference, run.estimates, seq.mask), jumps=len(times), harmful=out["harmful"],
               beneficial=out["beneficial"], changes_scored=f1["changes"], jumps_scored=f1["skips"],
               matched=f1["matched"])
    rng = np.random.default_rng([7, zlib.crc32(str(sequence).encode()), zlib.crc32(condition.encode())])
    for i in range(RANDOM.get(dataset, RANDOM_DEFAULT)):
        t = random_times(seq.n, len(times), cfg["w"], rng)
        est = run_skipping(seq.observations, seq.k, cfg["lam"], w=cfg["w"], skip_at=t, lam_slow=cfg["lam_slow"],
                           catch_up=cfg["catch_up"]).estimates
        row[f"IAE_random_{i}"] = iae(seq.reference, est, seq.mask)
        row[f"matched_random_{i}"] = detection_f1(t, seq.change_times, F1_TOLERANCE, F1_IGNORE)["matched"]
    return row


def _noise_job(args):
    (group, split, dataset, sequence, condition), rate, rep = args
    if dataset == "Synthetic":
        if condition != "clean":
            return None
        seq = noisy_input("Synthetic", f"seed_{sequence}", rate, rep)
    else:
        seq = noisy_input(dataset, sequence, rate, rep)
    cfg, lam0 = fa_slwe(dataset), slwe_lambda(dataset)
    run = run_skipping(seq.observations, seq.k, **cfg)
    return dict(dataset=dataset, sequence=str(sequence), rate=rate, replicate=rep, observations=seq.n,
                IAE_SLWE=iae(seq.reference, slwe(seq.observations, seq.k, lam0), seq.mask),
                IAE_FA=iae(seq.reference, run.estimates, seq.mask), jumps=len(run.skip_times))


def summarize():
    t = pd.concat([pd.read_csv(p) for p in sorted((OUT / "table").glob("*.csv"))], ignore_index=True)
    rows = []
    for (d, c), g in t.groupby(["dataset", "condition"]):
        reps = [col for col in g if col.startswith("IAE_random_") and g[col].notna().all()]
        rnd = np.array([pooled_priae(g.IAE_SLWE, g[col]) for col in reps])
        f1 = lambda m: 2 * m.sum() / (g.jumps_scored.sum() + g.changes_scored.sum())
        rnd_f1 = np.array([f1(g[col.replace("IAE_random_", "matched_random_")]) for col in reps])
        scored = g.harmful.sum() + g.beneficial.sum()
        rows.append(dict(dataset=d, condition=c, inputs=len(g), PRIAE=pooled_priae(g.IAE_SLWE, g.IAE_FA),
                         random_mean=rnd.mean(), random_best=rnd.max(), F1=f1(g.matched), random_F1=rnd_f1.mean(),
                         jumps_per_1000=1000 * g.jumps.sum() / g.observations.sum(),
                         harmful_pct=100 * g.harmful.sum() / scored if scored else np.nan,
                         improved=int((g.IAE_FA < g.IAE_SLWE).sum())))
    table = pd.DataFrame(rows)
    table.to_csv(OUT / "table_summary.csv", index=False)
    print(table.round(3).to_string(index=False))
    files = sorted((OUT / "noise").glob("*.csv"))
    if files:
        n = pd.concat([pd.read_csv(p) for p in files], ignore_index=True)
        s = (n.groupby(["dataset", "rate"]).apply(lambda g: pd.Series({
            "PRIAE": pooled_priae(g.IAE_SLWE, g.IAE_FA),
            "PRIAE_sd_replicates": g.groupby("replicate").apply(
                lambda r: pooled_priae(r.IAE_SLWE, r.IAE_FA), include_groups=False).std(),
            "jumps_per_1000": 1000 * g.jumps.sum() / g.observations.sum()}), include_groups=False).reset_index())
        s.to_csv(OUT / "noise_summary.csv", index=False)
        print(s.pivot(index="rate", columns="dataset", values="PRIAE").round(2).to_string())


def main(argv):
    OUT.mkdir(parents=True, exist_ok=True)
    stage = argv[0]
    if stage == "summary":
        return summarize()
    dataset = argv[1]
    with Pool() as pool:
        if stage == "table":
            rows = pool.map(_table_job, test_inputs(dataset), chunksize=1)
            (OUT / "table").mkdir(exist_ok=True)
            pd.DataFrame(rows).to_csv(OUT / "table" / f"{dataset}.csv", index=False)
        elif stage == "noise":
            rates = [float(r) for r in argv[2].split(",")] if len(argv) > 2 else NOISE_RATES
            jobs = [(i, r, k) for i in test_inputs(dataset) for r in rates for k in range(NOISE_REPLICATES)]
            rows = [r for r in pool.map(_noise_job, jobs, chunksize=2) if r is not None]
            (OUT / "noise").mkdir(exist_ok=True)
            tag = "" if len(argv) <= 2 else "_" + argv[2].replace(",", "-")
            pd.DataFrame(rows).to_csv(OUT / "noise" / f"{dataset}{tag}.csv", index=False)


if __name__ == "__main__":
    main(sys.argv[1:])
