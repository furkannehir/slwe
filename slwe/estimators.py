"""The Stochastic Learning Weak Estimator (SLWE).

For a stream of categories x_1, x_2, ... from an alphabet of size K, SLWE keeps a
probability vector p and updates it after every observation:

    p_t = λ p_{t-1} + (1 - λ) e_{x_t}

where e_x is the unit vector of category x and 0 < λ < 1 is the learning
coefficient (retention). This is an exponentially weighted moving average of the
one-hot observations; its memory is about 1 / (1 - λ) observations.

The arithmetic (multiply by λ, then add 1 - λ to one entry) is exactly the one in
PeARL's ``SLWE.update_estimate``, so results are bit-identical to the earlier
experiments.
"""

import numpy as np


def check_retention(lam):
    if not np.isfinite(lam) or not 0 <= lam < 1:
        raise ValueError(f"learning coefficient λ must satisfy 0 <= λ < 1, got {lam!r}")
    return float(lam)


def uniform(k):
    if not isinstance(k, (int, np.integer)) or k < 2:
        raise ValueError(f"alphabet size K must be an integer >= 2, got {k!r}")
    return np.ones(int(k)) / int(k)


def slwe_step(p, x, lam):
    """One SLWE update; returns a new vector."""
    q = p * lam
    q[x] += 1 - lam
    return q


def slwe(observations, k, lam, initial=None):
    """Run SLWE over a sequence of category indices 0..K-1.

    Returns an (n, K) array whose row t is the estimate after observation t.
    """
    lam = check_retention(lam)
    p = uniform(k) if initial is None else np.array(initial, dtype=float)
    obs = np.asarray(observations, dtype=np.int64)
    if len(obs) and (obs.min() < 0 or obs.max() >= k):
        raise ValueError("observations must be category indices in 0..K-1")
    out = np.empty((len(obs), len(p)))
    for t, x in enumerate(obs):
        p = slwe_step(p, x, lam)
        out[t] = p
    return out
