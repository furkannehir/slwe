"""Noise mechanisms used in the experiments, and what they do to the category stream.

signal (HASC)
    PeARL's ``fixed_omega`` block: choose ceil(ω N) rows of the raw signal without
    replacement and add, per axis, a Uniform(min_axis, max_axis) value. The rows
    are then assigned to the nearest clean-fitted centroid. ω is the share of
    disturbed rows, not the share of changed categories: a disturbed row can stay
    in its cluster, and the new category depends on where the point lands.

categorical (synthetic; optional for every dataset)
    Each observation is selected with probability ω and replaced by a different
    category chosen uniformly. Every selected observation changes.

Under categorical noise a regime p is observed as

    q = (1 − ωK/(K−1)) p + ω/(K−1)

so every difference between regimes shrinks by the factor 1 − ωK/(K−1).
"""

import numpy as np


def signal_noise(raw, rate, rng):
    """Additive raw-signal noise for one recording (PeARL draw order).

    Returns (noisy_raw, flags)."""
    raw = np.asarray(raw, dtype=float)
    n = len(raw)
    count = int(np.ceil(n * rate))
    noisy = np.array(raw, copy=True)
    flags = np.zeros(n, dtype=bool)
    idx = rng.choice(n, count, replace=False)
    added = np.zeros((count, raw.shape[1]))
    for d in range(raw.shape[1]):
        added[:, d] += rng.uniform(raw[:, d].min(), raw[:, d].max(), count)
    noisy[idx] += added
    flags[idx] = True
    return noisy, flags


def nearest_centroid(raw, centroids):
    """Index of the nearest centre (squared Euclidean), like BKMeans.predict."""
    raw = np.asarray(raw, dtype=float)
    d = ((raw[:, None, :] - np.asarray(centroids)[None, :, :]) ** 2).sum(axis=2)
    return d.argmin(axis=1)


def categorical_noise(observations, k, rate, rng):
    """Replace each selected category by a different, uniformly chosen one.

    Returns (noisy, flags)."""
    obs = np.asarray(observations, dtype=int)
    flags = rng.random(len(obs)) <= rate if rate > 0 else np.zeros(len(obs), dtype=bool)
    offsets = rng.integers(1, k, size=len(obs))
    return np.where(flags, (obs + offsets) % k, obs), flags


def categorical_theory(p, rate, k):
    """Expected observed distribution of regime p under categorical noise."""
    p = np.asarray(p, dtype=float)
    shrink = 1 - rate * k / (k - 1)
    q = shrink * p + rate / (k - 1)
    return {"observed": q, "shrink": shrink, "floor_TV": float(.5 * np.abs(p - q).sum())}


def frequencies(obs, k):
    obs = np.asarray(obs, dtype=int)
    return np.bincount(obs, minlength=k) / max(1, len(obs))


def run_lengths(obs):
    obs = np.asarray(obs)
    if len(obs) == 0:
        return np.array([], dtype=int)
    starts = np.r_[0, np.flatnonzero(np.diff(obs) != 0) + 1]
    return np.diff(np.r_[starts, len(obs)])


def noise_profile(clean, noisy, flags, k):
    """Selected vs changed share, confusion, marginal shift and run lengths."""
    clean, noisy, flags = np.asarray(clean), np.asarray(noisy), np.asarray(flags, bool)
    n = len(clean)
    changed = clean != noisy
    confusion = np.zeros((k, k), dtype=int)
    np.add.at(confusion, (clean, noisy), 1)
    moved = confusion.copy()
    np.fill_diagonal(moved, 0)
    destinations = moved.sum(axis=0)
    fc, fn = frequencies(clean, k), frequencies(noisy, k)
    rl_clean, rl_noisy = run_lengths(clean), run_lengths(noisy)
    return {
        "observations": n,
        "selected_share": float(flags.mean()) if n else 0.0,
        "changed_share": float(changed.mean()) if n else 0.0,
        "changed_given_selected": float(changed[flags].mean()) if flags.any() else None,
        "changed_without_selection": int((changed & ~flags).sum()),
        "confusion": confusion,
        "destination_share": destinations / destinations.sum() if destinations.sum() else np.zeros(k),
        "clean_frequency": fc,
        "noisy_frequency": fn,
        "marginal_tv": float(.5 * np.abs(fc - fn).sum()),
        "repeat_clean": float((np.diff(clean) == 0).mean()) if n > 1 else None,
        "repeat_noisy": float((np.diff(noisy) == 0).mean()) if n > 1 else None,
        "mean_run_clean": float(rl_clean.mean()) if len(rl_clean) else None,
        "mean_run_noisy": float(rl_noisy.mean()) if len(rl_noisy) else None,
    }
