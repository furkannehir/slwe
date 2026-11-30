"""Synthetic piecewise-stationary streams (the paper's benchmark).

Three regimes of 300 observations each over K = 3 categories, with known
generating probabilities. The noisy version replaces each observation with
probability 0.2 by a different category chosen uniformly.

The random draws are made in exactly the order of PeARL's ``Multinomial``
generator (``sudden_drift_pd`` then ``inject_white_noise``), so a seed gives the
same streams as the earlier experiments.
"""

from functools import lru_cache

import numpy as np

from . import Segment, Sequence

BENCHMARK = {
    "evaluation_seeds": list(range(2000, 2030)),
    "development_seed": 1123,
    "probabilities": [[0.8, 0.15, 0.05], [0.1, 0.8, 0.1], [0.15, 0.1, 0.75]],
    "durations": [300, 300, 300],
    "noise_rate": 0.2,
}


def generate(seed, probabilities, durations, noise_rate):
    """Return (clean, noisy, flags, generating) arrays."""
    p = np.asarray(probabilities, dtype=float)
    k = p.shape[1]
    rng = np.random.default_rng(seed)
    clean = np.concatenate([rng.choice(k, size=d, p=row) for row, d in zip(p, durations)])
    generating = np.repeat(p, durations, axis=0)
    noisy = clean.copy()
    flags = np.zeros(len(clean), dtype=bool)
    for t, x in enumerate(clean):
        if rng.random() <= noise_rate:
            noisy[t] = rng.choice([c for c in range(k) if c != x])
            flags[t] = True
    return clean, noisy, flags, generating


def make(seed, probabilities, durations, noise_rate, name=None):
    clean, noisy, flags, generating = generate(seed, probabilities, durations, noise_rate)
    bounds = np.r_[0, np.cumsum(durations)]
    segments = tuple(Segment(int(a), int(b), f"Regime {i + 1}", "initial" if i == 0 else "generating_regime_change")
                     for i, (a, b) in enumerate(zip(bounds[:-1], bounds[1:])))
    k = len(probabilities[0])
    common = dict(dataset="Synthetic", sequence=name or f"seed_{seed}", k=k, reference=generating,
                  mask=np.ones(len(clean), bool), segments=segments,
                  meta={"seed": int(seed), "probabilities": probabilities, "durations": list(durations),
                        "noise": f"category replacement, rate {noise_rate:g}",
                        "reference": "known generating probabilities (also for the noisy stream)"})
    return {
        "clean": Sequence(condition="clean", observations=clean.astype(np.int64), **common).validate(),
        "noisy": Sequence(condition="noisy", observations=noisy.astype(np.int64), noise_flags=flags,
                          clean_observations=clean.astype(np.int64), **common).validate(),
    }


@lru_cache(maxsize=64)
def benchmark(seed):
    b = BENCHMARK
    return make(seed, b["probabilities"], b["durations"], b["noise_rate"])
