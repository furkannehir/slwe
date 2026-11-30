"""Dataset diagnostics that explain where skipping can help.

1. cluster_label  How the clusters (SLWE's categories) relate to the annotated labels,
                  per recording/scenario, on scored observations:
                  Cramér's V of the category × label table; NMI (arithmetic-mean normalisation);
                  U = I(category; label) / H(label); purity = share explained by each category's
                  most common label; majority = largest label share; pairTV / minpairTV = mean / smallest
                  TV distance between the category distributions of two labels; win_acc = share of
                  non-overlapping 100-observation windows inside one segment whose category histogram is
                  closest (TV) to the profile of its own label (profiles from the same recording);
                  win_chance = 1 / number of labels.
2. dependence     How strongly consecutive categories depend on each other inside a regime, and what that
                  does to SLWE (λ = 0.99):
                  ρ(h)  = autocorrelation of the category indicators within segments (pooled over categories
                          and over the segments longer than h; lags up to 400);
                  τ     = 1 + 2 Σ_h λ^h ρ(h)          variance inflation of the SLWE estimate;
                  N_eff = (1 + λ) / ((1 − λ) τ)        effective number of independent observations;
                  S     = median over changes of ‖Δp‖∞ / σ_j, with σ_j = sqrt(τ p_j(1−p_j)(1−λ)/(1+λ))
                          for the category j that changes most: the change size in units of SLWE's own
                          wobble. Small S means a real change hardly stands out from noise.

    python -m experiments.diagnostics.run
"""

from pathlib import Path

import numpy as np
import pandas as pd

from datasets import catalog, load

OUT = Path(__file__).resolve().parent / "results"
LAMBDA = 0.99
H_MAX = 400


def labels_of(seq):
    lab = np.full(seq.n, "", dtype=object)
    for s in seq.segments:
        lab[s.start:s.stop] = s.label
    return lab


def cluster_label(seq, window=100):
    m = seq.mask
    obs, lab = seq.observations[m], labels_of(seq)[m]
    names = sorted(set(lab))
    li = np.array([names.index(x) for x in lab])
    C = np.zeros((seq.k, len(names)))
    np.add.at(C, (obs, li), 1)
    N = C.sum()
    E = C.sum(1, keepdims=True) * C.sum(0, keepdims=True) / N
    nz = E > 0
    V = np.sqrt(((C - E)[nz] ** 2 / E[nz]).sum() / N / (min(C.shape) - 1))
    P, pc, pl = C / N, C.sum(1) / N, C.sum(0) / N
    pos = P > 0
    mi = (P[pos] * np.log(P[pos] / np.outer(pc, pl)[pos])).sum()
    hc, hl = -(pc[pc > 0] * np.log(pc[pc > 0])).sum(), -(pl * np.log(pl)).sum()
    profiles = (C / C.sum(0)).T
    pair = [.5 * np.abs(profiles[a] - profiles[b]).sum() for a in range(len(names)) for b in range(a + 1, len(names))]
    correct = total = 0
    for s in seq.segments:
        for a in range(s.start, s.stop - window + 1, window):
            idx = np.arange(a, a + window)
            if not m[idx].all():
                continue
            f = np.bincount(seq.observations[idx], minlength=seq.k) / window
            correct += names[int(np.argmin([.5 * np.abs(f - p).sum() for p in profiles]))] == s.label
            total += 1
    return {"K": seq.k, "labels": len(names), "V": V, "NMI": 2 * mi / (hc + hl), "U": mi / hl,
            "purity": C.max(1).sum() / N, "majority": pl.max(), "pairTV": np.mean(pair) if pair else np.nan,
            "minpairTV": min(pair) if pair else np.nan, "win_acc": correct / total if total else np.nan,
            "win_chance": 1 / len(names)}


def dependence(seq, lam=LAMBDA):
    num = np.zeros(H_MAX + 1)          # Σ z_t z_{t+h} over segments long enough for lag h
    den = np.zeros(H_MAX + 1)          # Σ z_t² over the same segments
    changes = []
    previous = None
    for s in seq.segments:
        x = seq.observations[s.start:s.stop]
        p = np.bincount(x, minlength=seq.k) / len(x)
        if previous is not None and s.kind in {"activity_change", "artificial_concatenation",
                                               "eye_label_transition", "generating_regime_change"}:
            changes.append((previous, p))
        previous = p
        hmax = min(H_MAX, len(x) - 1)
        for c in np.flatnonzero(p > 0):
            z = (x == c) - p[c]
            num[:hmax + 1] += [np.dot(z[:len(z) - h], z[h:]) for h in range(hmax + 1)]
            den[:hmax + 1] += np.dot(z, z)
    rho = np.divide(num, den, out=np.zeros_like(num), where=den > 0)
    tau = 1 + 2 * np.sum(lam ** np.arange(1, H_MAX + 1) * rho[1:])
    n_eff = (1 + lam) / ((1 - lam) * tau)
    s = []
    for p, q in changes:
        j = int(np.argmax(np.abs(q - p)))
        pj = (p[j] + q[j]) / 2
        sigma = np.sqrt(tau * pj * (1 - pj) * (1 - lam) / (1 + lam))
        if sigma > 0:
            s.append(abs(q[j] - p[j]) / sigma)
    return {"rho1": rho[1], "rho10": rho[10], "rho100": rho[100], "tau": tau, "N_eff": n_eff,
            "S_median": float(np.median(s)) if s else np.nan, "changes": len(changes)}


def main():
    OUT.mkdir(exist_ok=True)
    c = catalog()
    rows = []
    for r in c[(c.dataset != "Synthetic") & c.condition.isin(["clean", "recorded"])].itertuples():
        seq = load(r.dataset, r.sequence, r.condition)
        rows.append({"dataset": r.dataset, "sequence": r.sequence, **cluster_label(seq), **dependence(seq)})
    for seed in (2000, 2001, 2002):
        seq = load("Synthetic", f"seed_{seed}", "clean")
        rows.append({"dataset": "Synthetic", "sequence": seq.sequence, **dependence(seq)})
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "per_sequence.csv", index=False)
    summary = frame.groupby("dataset").mean(numeric_only=True)
    summary.to_csv(OUT / "summary.csv")
    print(summary[["V", "NMI", "win_acc", "win_chance", "majority", "tau", "N_eff", "S_median"]].round(3).to_string())


if __name__ == "__main__":
    main()
