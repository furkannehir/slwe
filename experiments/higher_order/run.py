"""Higher-order FA-SLWE on synthetic Markov sources (limited check, as requested).

Sources over r = 3 symbols whose transition probabilities change between two regimes,
alternating A, B, A, B (REGIME[k] observations each):

    order 1   P(x | b)    = A[b]            or  B[b]
    order 2   P(x | a, b) = A[(a + 2b) % 3]  or  B[(a + 2b) % 3]

A = [[.7,.2,.1],[.1,.7,.2],[.2,.1,.7]], B_full = rows of A shifted cyclically (each row
changes by 0.6 in total variation); B = (1 - s) A + s B_full with change size s * 0.6.

Estimators of the same order as the source (slwe.higher_order.run_conditional), λ = 0.99:
conditional SLWE, FA-SLWE without the schedule and FA-SLWE (with the schedule). The window
grid scales with the number of contexts (w = r^k m* / 2 or r^k m*, m* = ln2/ln(1/λ)), θ and
the schedule settings are selected on development seeds per (order, change size), then
evaluated on test seeds. Error: TV between true and estimated conditional rows, averaged
over contexts, summed over the sequence (IAE).

    python -m experiments.higher_order.run [ORDER]
"""

import sys
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import wilcoxon

from slwe.higher_order import run_conditional

OUT = Path(__file__).resolve().parent / "results"
R, LAMBDA = 3, 0.99
REGIME = {1: 3000, 2: 6000}
SIZES = [0.25, 0.5, 1.0]
DEV, TEST = range(100, 105), range(20)
A = np.array([[.7, .2, .1], [.1, .7, .2], [.2, .1, .7]])
B_FULL = np.roll(A, 1, axis=1)
M_STAR = np.log(2) / np.log(1 / LAMBDA)


def configs(k):
    out = [dict(method="SLWE")]
    for f in (0.5, 1.0):
        w = int(round(f * R ** k * M_STAR))
        for th in (0.05, 0.1, 0.15, 0.2, 0.3):
            out.append(dict(method="FA-SLWE (no schedule)", w=w, theta=th))
            for ls, cu in ((0.995, None), (0.999, 0.1)):
                out.append(dict(method="FA-SLWE", w=w, theta=th, lam_slow=ls, catch_up=cu))
    return out


def source(k, size, seed):
    rng = np.random.default_rng([seed, k, int(size * 100)])
    B = (1 - size) * A + size * B_FULL
    mats = [A, B, A, B]
    n = REGIME[k] * len(mats)
    x = np.empty(n, np.int64)
    truth = np.empty((n, R ** k, R))
    x[:k] = rng.integers(0, R, k)
    for j, M in enumerate(mats):
        rows = np.array([M[(c // R + 2 * (c % R)) % R] if k == 2 else M[c] for c in range(R ** k)])
        truth[j * REGIME[k]:(j + 1) * REGIME[k]] = rows
    for t in range(k, n):
        c = x[t - 1] if k == 1 else x[t - 2] * R + x[t - 1]
        x[t] = rng.choice(R, p=truth[t, c])
    return x, truth


def iae(truth, est):
    return float(0.5 * np.abs(truth - est).sum(axis=2).mean(axis=1).sum())


def _job(args):
    k, size, seed, cfgs = args
    x, truth = source(k, size, seed)
    rows = []
    for i, cfg in cfgs:
        kw = {key: v for key, v in cfg.items() if key != "method"}
        est, jumps = run_conditional(x, R, k, LAMBDA, **kw)
        rows.append(dict(order=k, size=size, seed=seed, config=i, method=cfg["method"], IAE=iae(truth, est),
                         jumps=len(jumps)))
    return rows


def main(orders):
    OUT.mkdir(parents=True, exist_ok=True)
    results = []
    with Pool() as pool:
        for k in orders:
            cfgs = list(enumerate(configs(k)))
            dev = pd.DataFrame([r for chunk in pool.map(_job, [(k, s, d, cfgs) for s in SIZES for d in DEV])
                                for r in chunk])
            best = dev.groupby(["size", "method", "config"]).IAE.sum().reset_index()
            best = best.loc[best.groupby(["size", "method"]).IAE.idxmin()]
            jobs = []
            for size in SIZES:
                chosen = [(int(b.config), cfgs[int(b.config)][1]) for b in best[best["size"] == size].itertuples()]
                jobs += [(k, size, s, chosen) for s in TEST]
            test = pd.DataFrame([r for chunk in pool.map(_job, jobs) for r in chunk])
            test["setting"] = [str(cfgs[c][1]) for c in test.config]
            results.append(test)
    test = pd.concat(results, ignore_index=True)
    tag = "_".join(map(str, orders))
    test.to_csv(OUT / f"test_runs_order{tag}.csv", index=False)
    rows = []
    for (k, size), g in test.groupby(["order", "size"]):
        p = g.pivot_table(index="seed", columns="method", values="IAE")
        base = p["SLWE"]
        for m in ["FA-SLWE (no schedule)", "FA-SLWE"]:
            rows.append(dict(order=k, change_TV=round(0.6 * size, 2), method=m,
                             setting=g[g.method == m].setting.iloc[0],
                             PRIAE=100 * (base.sum() - p[m].sum()) / base.sum(), better=int((p[m] < base).sum()),
                             seeds=len(p), p_wilcoxon=wilcoxon(p[m], base).pvalue,
                             jumps_per_seq=g[g.method == m].jumps.mean()))
    summary = pd.DataFrame(rows)
    summary.to_csv(OUT / f"summary_order{tag}.csv", index=False)
    pd.set_option("display.width", 250)
    print(summary.round(4).to_string(index=False))


if __name__ == "__main__":
    main([int(a) for a in sys.argv[1:]] or [1, 2])
