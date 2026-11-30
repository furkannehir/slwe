"""HASC: raw-signal noise at any rate, with the experiment protocol.

The experiments drew the noise for all 18 recordings from one generator (seed
261271) in subject/sequence order. ``noisy(sequence, rate)`` keeps that order, so
rate 0.20 with the default seed gives back the saved noisy recordings: the same
categories and noise flags, and raw signals equal up to floating-point rounding
(about 1e-15; Apple-silicon numpy rounds the added noise slightly differently).
"""

from functools import lru_cache

import numpy as np

from slwe.noise import nearest_centroid, signal_noise

from . import catalog, load

EXPERIMENT_SEED = 261271
EXPERIMENT_RATE = 0.20


def recordings():
    """(subject, sequence) in the order the noise was drawn."""
    c = catalog()
    c = c[(c.dataset == "HASC") & (c.condition == "clean")]
    return sorted(zip(c.subject, c.sequence))


@lru_cache(maxsize=64)
def _cohort(rate, seed):
    rng = np.random.default_rng(seed)
    return {seq: signal_noise(load("HASC", seq, "clean").raw, rate, rng) for _, seq in recordings()}


def noisy(sequence, rate, seed=EXPERIMENT_SEED):
    """The clean recording with raw-signal noise at `rate`; target and annotations unchanged."""
    clean = load("HASC", sequence, "clean")
    rate = round(float(rate), 6)
    if rate == 0:
        return clean.with_observations(clean.observations, np.zeros(clean.n, bool), "noise 0")
    raw, flags = _cohort(rate, int(seed))[sequence]
    obs = nearest_centroid(raw, clean.extra["centroids"])
    seq = clean.with_observations(obs, flags, f"noise {rate:g}", noise=f"raw-signal noise ω={rate:g}, seed {seed}")
    from dataclasses import replace
    return replace(seq, raw=raw, clean_observations=clean.observations)


def reproduces_saved(raw_tolerance=1e-12):
    """Categories and flags must match exactly; raw signals up to rounding."""
    for _, seq in recordings():
        saved = load("HASC", seq, "noisy")
        regenerated = noisy(seq, EXPERIMENT_RATE)
        if not (np.array_equal(saved.observations, regenerated.observations)
                and np.array_equal(saved.noise_flags, regenerated.noise_flags)
                and np.allclose(saved.raw, regenerated.raw, rtol=0, atol=raw_tolerance)):
            return False
    return True
