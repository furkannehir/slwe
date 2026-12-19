"""Mode recognition from the estimates: does skipping recognize the new mode sooner?

Follows Oommen & Rueda (2006, Sec. 6): every observation is assigned to the mode
(annotated label) whose fingerprint is nearest to the current estimate. The
fingerprints are known to the classifier, so only the estimate differs between methods.

Fingerprint of a label: the mean reference over all scored observations with that
label, i.e. the category frequencies of the clean stream pooled over the label's
segments (Eq. 19 of the paper per label; the generating probabilities for synthetic
data). Categories are not shared between recordings, so the fingerprints of a
recording come from the same recording.

Distances  euclidean (main, as Oommen & Rueda), tv (total variation),
           kl = KL(fingerprint || estimate) (Tavasoli, Oommen & Yazidi 2019)
Methods    slwe (development-selected λ), skipping = FA-SLWE with the learning-rate schedule
           (experiments/settings.py), random (the same number of jumps at random times,
           RANDOM_REPEATS draws). Results of the earlier version (FA-SLWE without schedule,
           λ = 0.99) are kept in results_v1/.
Scores     accuracy, macro-F1 (also over the activities only, i.e. without the HAPT
           postural transitions "x_to_y") and adjusted Rand index over the scored observations;
           accuracy over the first k observations after each change (cumulative, as
           Oommen & Rueda, Table 3); majority-label accuracy for reference

    python -m experiments.mode_recognition.run

Results: experiments/mode_recognition/results/{runs,summary,curve}.csv
"""

import zlib
from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from datasets import catalog
from datasets.synthetic import BENCHMARK
from experiments.common import LAMBDA, clean_input, noisy_input
from experiments.heldout_full_skipping.run import sources
from experiments.settings import fa_slwe, slwe_lambda
from slwe import random_times, run_skipping, slwe

OUT = Path(__file__).resolve().parent / "results"
DISTANCES = ("euclidean", "tv", "kl")
KS = (5, 10, 25, 50, 75, 100, 150, 200, 300, 400, 500)
RANDOM_REPEATS = 10
NOISY = {"HASC", "HAPT", "Synthetic"}      # also run at 20% noise
EPS = 1e-6                                 # floor for the estimate inside KL


def inputs():
    """(dataset, sequence) for the held-out inputs, all of HAPT and the synthetic benchmark."""
    out = [(d, q) for d, split, q in sources() if split == "val"]
    c = catalog()
    out += [("HAPT", q) for q in c[(c.dataset == "HAPT") & (c.condition == "clean")].sequence]
    out += [("Synthetic", str(s)) for s in BENCHMARK["evaluation_seeds"]]
    return out


def setting(dataset):
    return fa_slwe(dataset)


def labels_of(seq):
    """Label index per observation (-1 where not scored) and the label names."""
    names = sorted({s.label for s in seq.segments if seq.mask[s.start:s.stop].any()})
    index = {name: i for i, name in enumerate(names)}
    labels = np.full(seq.n, -1)
    for s in seq.segments:
        if s.label in index:
            labels[s.start:s.stop] = index[s.label]
    labels[~seq.mask] = -1
    return labels, names


def fingerprints(seq, labels, count):
    return np.array([seq.reference[labels == i].mean(axis=0) for i in range(count)])


def distances(estimates, prints, kind):
    diff = estimates[:, None, :] - prints[None]
    if kind == "euclidean":
        return np.sqrt((diff ** 2).sum(-1))
    if kind == "tv":
        return 0.5 * np.abs(diff).sum(-1)
    q = np.clip(estimates, EPS, None)
    q = q / q.sum(axis=1, keepdims=True)
    f = prints[None]
    with np.errstate(divide="ignore", invalid="ignore"):
        terms = np.where(f > 0, f * np.log(f / q[:, None, :]), 0.0)
    return terms.sum(-1)


def macro_f1(true, pred, labels):
    scores = []
    for i in labels:
        tp = np.sum((pred == i) & (true == i))
        wrong = np.sum((pred == i) != (true == i))
        if tp + wrong:
            scores.append(2 * tp / (2 * tp + wrong))
    return float(np.mean(scores))


def ari(true, pred):
    """Adjusted Rand index (Hubert & Arabie), as sklearn.metrics.adjusted_rand_score."""
    _, a = np.unique(true, return_inverse=True)
    _, b = np.unique(pred, return_inverse=True)
    table = np.zeros((a.max() + 1, b.max() + 1))
    np.add.at(table, (a, b), 1)
    pairs = lambda x: float((x * (x - 1) / 2).sum())
    both, rows, cols = pairs(table), pairs(table.sum(1)), pairs(table.sum(0))
    total = len(true) * (len(true) - 1) / 2
    expected, maximum = rows * cols / total, (rows + cols) / 2
    return 1.0 if maximum == expected else (both - expected) / (maximum - expected)


def first_k(seq):
    """Masks of the first k scored positions after each change, per k."""
    out = {}
    for k in KS:
        m = np.zeros(seq.n, bool)
        for start, stop in seq.changes:
            m[start:min(start + k, stop)] = True
        out[k] = m & seq.mask
    return out


def scores(estimates, prints, labels, names, windows, kind):
    scored = labels >= 0
    pred = np.argmin(distances(estimates, prints, kind), axis=1)
    true, guess = labels[scored], pred[scored]
    activities = [i for i, name in enumerate(names) if "_to_" not in name]
    row = {"correct": int(np.sum(true == guess)), "macro_F1": macro_f1(true, guess, range(len(names))),
           "macro_F1_activities": macro_f1(true, guess, activities), "ARI": ari(true, guess)}
    for k, m in windows.items():
        row[f"correct_first{k}"] = int(np.sum(pred[m] == labels[m]))
    return row


def _job(args):
    dataset, sequence, condition = args
    seq = clean_input(dataset, sequence) if condition == "clean" else noisy_input(dataset, sequence, 0.2)
    labels, names = labels_of(seq)
    prints = fingerprints(seq, labels, len(names))
    windows = first_k(seq)
    cfg = setting(dataset)
    w, theta = cfg["w"], cfg["theta"]
    run = run_skipping(seq.observations, seq.k, **cfg)
    estimates = {"slwe": slwe(seq.observations, seq.k, slwe_lambda(dataset)), "skipping": run.estimates}
    rng = np.random.default_rng([11, zlib.crc32(str(sequence).encode()), w, int(theta * 1e4)])
    random = [run_skipping(seq.observations, seq.k, cfg["lam"], w=w, lam_slow=cfg["lam_slow"],
                           catch_up=cfg["catch_up"],
                           skip_at=random_times(seq.n, len(run.skip_times), w, rng)).estimates
              for _ in range(RANDOM_REPEATS)]
    scored = labels >= 0
    base = {"dataset": dataset, "sequence": sequence, "condition": condition, "w": w, "theta": theta,
            "labels": len(names), "scored": int(scored.sum()), "changes": len(seq.changes),
            "skips": len(run.skip_times), "majority_correct": int(np.bincount(labels[scored]).max()),
            **{f"total_first{k}": int(m.sum()) for k, m in windows.items()}}
    rows = []
    for kind in DISTANCES:
        for method, est in estimates.items():
            rows.append({**base, "distance": kind, "method": method,
                         **scores(est, prints, labels, names, windows, kind)})
        draws = pd.DataFrame([scores(est, prints, labels, names, windows, kind) for est in random])
        rows.append({**base, "distance": kind, "method": "random", **draws.mean().to_dict()})
    return rows


def summarize(runs):
    keys = ["dataset", "condition", "distance", "method"]
    rows, curve = [], []
    for key, g in runs.groupby(keys):
        row = dict(zip(keys, key))
        row.update(inputs=len(g), accuracy_pct=100 * g.correct.sum() / g.scored.sum(),
                   macro_F1=g.macro_F1.mean(), macro_F1_activities=g.macro_F1_activities.mean(), ARI=g.ARI.mean(),
                   majority_pct=100 * g.majority_correct.sum() / g.scored.sum())
        for k in KS:
            acc = 100 * g[f"correct_first{k}"].sum() / g[f"total_first{k}"].sum()
            row[f"first{k}_pct"] = acc
            curve.append({**dict(zip(keys, key)), "k": k, "accuracy_pct": acc})
        rows.append(row)
    return pd.DataFrame(rows), pd.DataFrame(curve)


def main():
    OUT.mkdir(exist_ok=True)
    jobs = [(d, q, "clean") for d, q in inputs()]
    jobs += [(d, q, "noisy 0.2") for d, q in inputs() if d in NOISY]
    with Pool() as pool:
        runs = pd.DataFrame([r for chunk in pool.map(_job, jobs, chunksize=2) for r in chunk])
    runs.to_csv(OUT / "runs.csv", index=False)
    summary, curve = summarize(runs)
    summary.to_csv(OUT / "summary.csv", index=False)
    curve.to_csv(OUT / "curve.csv", index=False)
    cols = ["dataset", "condition", "method", "accuracy_pct", "macro_F1", "macro_F1_activities", "ARI",
            "first25_pct", "first100_pct", "majority_pct"]
    print(summary[summary.distance == "euclidean"][cols].round(3).to_string(index=False))


if __name__ == "__main__":
    main()
