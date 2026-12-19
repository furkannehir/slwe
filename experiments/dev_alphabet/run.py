"""HASC with an alphabet learned on development data only (robustness check).

The main experiments cluster every HASC recording on its own complete signal. Here the
alphabet is learned once on the development subjects (101-104) and applied unchanged to
the test subjects (105-107), as an online system would have to do:

1. alphabet   BKMeans (m=4, random_state=0) on the pooled clean signals of the development
              recordings; K in 4..10 by the Davies-Bouldin index (as in datasets/prepare/common.py)
2. streams    every recording (clean and 20%-noise signal) is assigned to the nearest centre;
              the scoring reference is recomputed from the new clean stream per segment
3. select     (w, θ) on the development recordings with the rule of heldout_full_skipping
              (highest mean of the clean and noisy pooled PRIAE)
4. test       the selected setting and the main-paper setting (80, 0.175) on the test recordings,
              with the random-timing control

    python -m experiments.dev_alphabet.run

Needs requirements-prepare.txt (bkmeans, scikit-learn).
"""

import json
from dataclasses import replace
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from datasets import catalog, load
from datasets.prepare.common import choose_k, references
from experiments.common import LAMBDA
from experiments.heldout_full_skipping.run import (HASC_DEV, RANDOM_REPEATS, THRESHOLDS, WINDOWS, control_table,
                                                   score)
from slwe import iae, pooled_priae, run_skipping, slwe
from slwe.noise import nearest_centroid

OUT = Path(__file__).resolve().parent / "results"
PAPER_SETTING = (80, 0.175)


def recordings():
    c = catalog()
    rows = c[(c.dataset == "HASC") & (c.condition == "clean")]
    return [(r.sequence, "dev" if r.subject in HASC_DEV else "test") for r in rows.itertuples()]


def alphabet():
    dev = [load("HASC", s, "clean").raw for s, split in recordings() if split == "dev"]
    k, centroids, _, table = choose_k(np.vstack(dev))
    return k, centroids, table


def streams(k, centroids):
    """{(sequence, condition): Sequence} with the development alphabet."""
    out = {}
    for sequence, split in recordings():
        clean, noisy = load("HASC", sequence, "clean"), load("HASC", sequence, "noisy")
        obs_clean = nearest_centroid(clean.raw, centroids).astype(np.int64)
        obs_noisy = nearest_centroid(noisy.raw, centroids).astype(np.int64)
        reference, mask = references(obs_clean, k, clean.segments)
        common = dict(k=k, reference=reference, mask=mask, extra={**clean.extra, "centroids": centroids})
        out[(sequence, "clean")] = replace(clean, observations=obs_clean, **common).validate()
        out[(sequence, "noisy")] = replace(noisy, observations=obs_noisy, clean_observations=obs_clean,
                                           **common).validate()
    return out


def _grid_job(args):
    seq, split, condition = args
    base = iae(seq.reference, slwe(seq.observations, seq.k, LAMBDA), seq.mask)
    rows = []
    for w in WINDOWS:
        for theta in THRESHOLDS:
            run = run_skipping(seq.observations, seq.k, LAMBDA, w, theta)
            rows.append({"sequence": seq.sequence, "split": split, "condition": condition, "w": w, "theta": theta,
                         "IAE_SLWE": base, "IAE_skipping": iae(seq.reference, run.estimates, seq.mask),
                         "skips": len(run.skip_times)})
    return rows


def _test_job(args):
    seq, condition, w, theta = args
    return {"sequence": seq.sequence, "condition": condition, "w": w, "theta": theta,
            **score(seq, w, theta, RANDOM_REPEATS, seed=1)}


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    k, centroids, table = alphabet()
    table.to_csv(OUT / "davies_bouldin.csv", index=False)
    print(f"development alphabet: K={k}", flush=True)
    data = streams(k, centroids)
    split = dict(recordings())
    with Pool() as pool:
        dev = [(data[(s, c)], "dev", c) for s, sp in split.items() if sp == "dev" for c in ("clean", "noisy")]
        grid = pd.DataFrame([r for chunk in pool.map(_grid_job, dev) for r in chunk])
        grid.to_csv(OUT / "grid_dev.csv", index=False)
        summary = (grid.groupby(["w", "theta", "condition"])
                   .apply(lambda g: pooled_priae(g.IAE_SLWE, g.IAE_skipping), include_groups=False)
                   .unstack("condition"))
        summary["mean"] = summary.mean(axis=1)
        best = summary["mean"].idxmax()
        selected = (int(best[0]), float(best[1]))
        print(f"selected on development data: w={selected[0]}, theta={selected[1]}", flush=True)
        settings = [selected] + ([PAPER_SETTING] if selected != PAPER_SETTING else [])
        jobs = [(data[(s, c)], c, w, th) for s, sp in split.items() if sp == "test"
                for c in ("clean", "noisy") for w, th in settings]
        test = pd.DataFrame(pool.map(_test_job, jobs))
    test.to_csv(OUT / "test_runs.csv", index=False)
    table = control_table(test, ["condition", "w", "theta"], RANDOM_REPEATS)
    table.to_csv(OUT / "test_summary.csv", index=False)
    (OUT / "alphabet.json").write_text(json.dumps({"K": k, "centroids": centroids.tolist(),
                                                   "selected": selected}, indent=2), encoding="utf-8")
    print(table.to_string(index=False), flush=True)


if __name__ == "__main__":
    main()
