"""Shared preparation steps for accelerometer datasets (the HASC protocol).

1. The raw 3-axis accelerometer signal of one recording is clustered as it is
   (no scaling, no downsampling) with BKMeans (m = 4, random_state = 0).
2. K is the value in 4..10 with the lowest Davies–Bouldin index. With the same
   settings this reproduces 15 of the 18 K values PeARL used for HASC; the
   HASC clusters themselves are reproduced exactly for a given K.
3. Each annotated activity interval is a segment; its scoring reference is the
   category frequency inside it. Unannotated samples are processed but not scored.

Needs the optional packages in requirements-prepare.txt (bkmeans, scikit-learn).
"""

import numpy as np
import pandas as pd

from datasets import DATA, Segment

K_RANGE = range(4, 11)
BKMEANS = {"m": 4, "random_state": 0}


def choose_k(raw, k_range=K_RANGE):
    """(K, centroids, categories, table of Davies–Bouldin values)."""
    from bkmeans import BKMeans
    from sklearn.metrics import davies_bouldin_score
    rows, fitted = [], {}
    for k in k_range:
        model = BKMeans(n_clusters=k, **BKMEANS).fit(raw)
        labels = model.predict(raw)
        fitted[k] = (model.cluster_centers_, labels)
        rows.append({"K": k, "davies_bouldin": float(davies_bouldin_score(raw, labels))})
    table = pd.DataFrame(rows)
    k = int(table.loc[table.davies_bouldin.idxmin(), "K"])
    return k, fitted[k][0], fitted[k][1].astype(np.int64), table


def segments_from_runs(labels, names, null=0):
    """Segments from a per-sample label array: maximal runs of one non-null label."""
    labels = np.asarray(labels)
    starts = np.r_[0, np.flatnonzero(np.diff(labels) != 0) + 1]
    stops = np.r_[starts[1:], len(labels)]
    return segments_from_intervals([(a, b, labels[a]) for a, b in zip(starts, stops) if labels[a] != null], names)


def segments_from_intervals(intervals, names):
    """[(start, stop, label id)] in time order -> Segments with HASC-style kinds."""
    out, previous = [], None
    for a, b, lab in intervals:
        kind = "initial" if previous is None else (
            "same_activity_boundary" if lab == previous else "activity_change")
        out.append(Segment(int(a), int(b), names[int(lab)], kind))
        previous = lab
    return out


def references(observations, k, segments):
    n = len(observations)
    reference = np.full((n, k), np.nan)
    mask = np.zeros(n, bool)
    for s in segments:
        counts = np.bincount(observations[s.start:s.stop], minlength=k)
        reference[s.start:s.stop] = counts / counts.sum()
        mask[s.start:s.stop] = True
    return reference, mask


def update_catalog(dataset, rows):
    """Replace this dataset's rows in data/catalog.csv."""
    path = DATA / "catalog.csv"
    old = pd.read_csv(path, dtype=str) if path.exists() else pd.DataFrame()
    if len(old):
        old = old[old.dataset != dataset]
    pd.concat([old, pd.DataFrame(rows).astype(str)], ignore_index=True).to_csv(path, index=False)
