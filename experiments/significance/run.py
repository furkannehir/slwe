"""Paired significance tests for the method comparisons.

For each test set and each pair of methods (A against B), on the per-sequence IAE:

    wilcoxon     two-sided Wilcoxon signed-rank test of IAE_B - IAE_A (exact for small n)
    sign         two-sided sign test on the number of sequences where A has the lower IAE
    reduction    pooled relative reduction 100 (sum IAE_B - sum IAE_A) / sum IAE_B, with a 95%
                 percentile bootstrap interval (BOOT resamples of the sequences, paired)
    holm         Holm-adjusted Wilcoxon p-value within each family of comparisons

Families:
    fair         the selected settings of experiments/baselines (FA-SLWE-S and FA-SLWE against
                 the others, and FA-SLWE against SLWE)
    paper        the frozen settings of the paper (heldout_full_skipping, HAPT from new_datasets
                 or lambda_sensitivity) against SLWE at λ = 0.99

Noisy conditions reuse the recordings of the clean ones and are not independent evidence.
EEG (one recording) cannot be tested.

    python -m experiments.significance.run
"""

from pathlib import Path

import numpy as np
import pandas as pd
from scipy.stats import binomtest, wilcoxon

ROOT = Path(__file__).resolve().parents[1]
OUT = Path(__file__).resolve().parent / "results"
BOOT = 10000
FAIR_PAIRS = [("FA-SLWE-S", "SLWE"), ("FA-SLWE-S", "Hammer-Yazidi"), ("FA-SLWE-S", "SLWE-ALM"),
              ("FA-SLWE-S", "FA-SLWE"), ("FA-SLWE", "SLWE"), ("FA-SLWE", "Hammer-Yazidi"), ("FA-SLWE", "SLWE-ALM")]


def compare(a, b, rng):
    """a, b: per-sequence IAE of method A and B (aligned)."""
    a, b = np.asarray(a, float), np.asarray(b, float)
    n = len(a)
    d = b - a
    wins = int((d > 0).sum())
    ties = int((d == 0).sum())
    p_w = wilcoxon(a, b, alternative="two-sided").pvalue if n >= 2 and np.any(d != 0) else np.nan
    p_s = binomtest(wins, n - ties, 0.5).pvalue if n - ties > 0 else np.nan
    idx = rng.integers(0, n, size=(BOOT, n))
    sa, sb = a[idx].sum(1), b[idx].sum(1)
    boot = 100 * (sb - sa) / sb
    return dict(n=n, A_better=wins, reduction_pct=100 * (b.sum() - a.sum()) / b.sum(),
                ci_low=np.percentile(boot, 2.5), ci_high=np.percentile(boot, 97.5),
                median_seq_reduction_pct=float(np.median(100 * d / b)), p_wilcoxon=p_w, p_sign=p_s)


def holm(p):
    p = np.asarray(p, float)
    out = np.full(len(p), np.nan)
    ok = ~np.isnan(p)
    order = np.argsort(p[ok])
    m = ok.sum()
    adj = np.maximum.accumulate((m - np.arange(m)) * p[ok][order])
    vals = np.empty(m); vals[order] = np.minimum(adj, 1)
    out[ok] = vals
    return out


def fair(rng):
    t = pd.read_csv(ROOT / "baselines" / "results" / "test_runs.csv")
    t = t[t.selected & (t.dataset != "EEG")]
    rows = []
    for (d, c), g in t.groupby(["dataset", "condition"]):
        p = g.pivot_table(index="sequence", columns="method", values="IAE", aggfunc="sum").dropna()
        for a, b in FAIR_PAIRS:
            rows.append(dict(family="fair", dataset=d, condition=c, A=a, B=b, **compare(p[a], p[b], rng)))
    return rows


def paper(rng):
    rows = []
    h = pd.read_csv(ROOT / "heldout_full_skipping" / "results" / "heldout_runs.csv")
    h = h[h.setting == "HASC-selected"].copy() if "setting" in h else h
    sel = {"HASC": "HASC-selected", "CWRU": "CWRU-selected"}
    hr = pd.read_csv(ROOT / "heldout_full_skipping" / "results" / "heldout_runs.csv")
    for d, s in sel.items():
        for c, g in hr[(hr.dataset == d) & (hr.setting == s)].groupby("condition"):
            rows.append(dict(family="paper", dataset=d, condition=c, A="FA-SLWE (frozen)", B="SLWE 0.99",
                             **compare(g.IAE_skipping, g.IAE_SLWE, rng)))
    lam = pd.read_csv(ROOT / "lambda_sensitivity" / "results" / "test_runs.csv")
    for d in ["HAPT", "Synthetic"]:
        for c, g in lam[lam.dataset == d].groupby("condition"):
            f = g[g.method == "FA-SLWE frozen"].set_index("sequence").IAE
            s = g[(g.method == "SLWE") & (g.lam == 0.99)].set_index("sequence").IAE
            f, s = f.align(s, join="inner")
            rows.append(dict(family="paper", dataset=d, condition=c, A="FA-SLWE (frozen)", B="SLWE 0.99",
                             **compare(f, s, rng)))
    return rows


def main():
    OUT.mkdir(parents=True, exist_ok=True)
    rng = np.random.default_rng(20261218)
    frame = pd.DataFrame(fair(rng) + paper(rng))
    frame["p_holm"] = np.nan
    for fam, g in frame.groupby("family"):
        frame.loc[g.index, "p_holm"] = holm(g.p_wilcoxon.values)
    frame.to_csv(OUT / "tests.csv", index=False)
    pd.set_option("display.width", 250)
    print(frame.round(4).to_string(index=False))


if __name__ == "__main__":
    main()
