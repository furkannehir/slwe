"""Inputs shared by the experiments: clean sequences and their noisy versions.

Noise conventions (the same in every experiment and in the dashboard):

HASC        raw-signal noise (the thesis method). Replicate r uses seed 261271 + r;
            replicate 0 at ω = 0.2 is the saved noisy data.
HAPT        the same raw-signal noise, drawn per recording from rng
            [261271 + r, crc32(sequence), ω·10⁶], then nearest clean centre.
Synthetic   replicate 0 is the benchmark generator's own draw at rate ω (seed 2000
            at ω = 0.2 is the saved noisy run). Replicates >= 1 keep the same clean
            draw and add category replacement noise from rng [seed, r, ω·10⁶].
CWRU, EEG   category replacement noise from rng [base + r, crc32(sequence), ω·10⁶]
            (base 0 unless given).
"""

from dataclasses import replace
import zlib

import numpy as np

from datasets import load
from datasets import hasc as hasc_noise
from datasets.synthetic import BENCHMARK, benchmark, make
from slwe.noise import categorical_noise, nearest_centroid, signal_noise

SIGNAL = {"HASC", "HAPT"}

LAMBDA = 0.99
HASC_SEED = hasc_noise.EXPERIMENT_SEED


def clean_input(dataset, sequence):
    if dataset == "Synthetic":
        return benchmark(int(str(sequence).removeprefix("seed_")))["clean"]
    return load(dataset, sequence, "clean" if dataset == "HASC" else None)


def noisy_input(dataset, sequence, rate, replicate=0, method=None, base_seed=None):
    """The clean sequence with noise at `rate`; reference and annotations stay clean.

    method: "signal" (HASC only) or "categorical"; default signal for HASC, categorical otherwise.
    """
    clean = clean_input(dataset, sequence)
    if rate == 0:
        return clean.with_observations(clean.observations, np.zeros(clean.n, bool), "noise 0")
    method = method or ("signal" if dataset in SIGNAL else "categorical")
    if dataset == "Synthetic":
        seed = int(str(sequence).removeprefix("seed_"))
        if replicate == 0 and method == "categorical":
            noisy = make(seed, BENCHMARK["probabilities"], BENCHMARK["durations"], float(rate))["noisy"]
            return replace(noisy, condition=f"noise {rate:g}")
        rng = np.random.default_rng([seed, replicate, int(round(rate * 1e6))])
    elif method == "signal" and dataset == "HASC":
        return hasc_noise.noisy(sequence, rate, (HASC_SEED if base_seed is None else base_seed) + replicate)
    elif method == "signal":
        if dataset not in SIGNAL:
            raise ValueError(f"raw-signal noise is defined for {sorted(SIGNAL)}")
        seed = (HASC_SEED if base_seed is None else base_seed) + replicate
        rng = np.random.default_rng([seed, zlib.crc32(str(sequence).encode()), int(round(rate * 1e6))])
        raw, flags = signal_noise(clean.raw, rate, rng)
        obs = nearest_centroid(raw, clean.extra["centroids"])
        seq = clean.with_observations(obs, flags, f"noise {rate:g}", noise=f"raw-signal noise ω={rate:g}, seed {seed}")
        return replace(seq, raw=raw, clean_observations=clean.observations)
    else:
        base = 0 if base_seed is None else base_seed
        rng = np.random.default_rng([base + replicate, zlib.crc32(str(sequence).encode()), int(round(rate * 1e6))])
    obs, flags = categorical_noise(clean.observations, clean.k, rate, rng)
    seq = clean.with_observations(obs, flags, f"noise {rate:g}", noise=f"category replacement ω={rate:g}")
    return replace(seq, clean_observations=clean.observations)


def compare_methods(seq, methods, params=None):
    """IAE / PRIAE (full and first 100 after each change) of several methods on one input."""
    from slwe import scope_masks, tv_errors, priae
    from experiments.methods import estimate
    masks = scope_masks(seq.mask, seq.changes)
    rows, base = [], None
    for method in methods:
        e = tv_errors(seq.reference, estimate(method, seq.observations, seq.k, (params or {}).get(method)))
        full = float(e[masks["full"]].sum())
        transition = float(e[masks["first100"]].sum()) if "first100" in masks else float("nan")
        if method == "slwe":
            base = (full, transition)
        rows.append({"dataset": seq.dataset, "sequence": seq.sequence, "condition": seq.condition,
                     "subject": seq.subject, "k": seq.k, "observations": seq.n, "scored": int(seq.mask.sum()),
                     "changes": len(seq.changes), "method": method, "IAE": full, "transition_IAE": transition})
    for r in rows:
        r["PRIAE_%"] = priae(base[0], r["IAE"])
        r["transition_PRIAE_%"] = priae(base[1], r["transition_IAE"])
    return rows


def summarize_methods(frame, keys=("dataset", "condition", "method")):
    """Per group: pooled PRIAE (summed IAE), mean per-input PRIAE and how many inputs beat SLWE."""
    import pandas as pd
    out = []
    for key, g in frame.groupby(list(keys)):
        base = frame[(frame.method == "slwe")].merge(g[["dataset", "sequence", "condition"]],
                                                    on=["dataset", "sequence", "condition"])
        out.append({**dict(zip(keys, key)), "inputs": len(g),
                    "pooled_PRIAE_%": 100 * (base.IAE.sum() - g.IAE.sum()) / base.IAE.sum(),
                    "mean_PRIAE_%": g["PRIAE_%"].mean(),
                    "pooled_transition_PRIAE_%": 100 * (base.transition_IAE.sum() - g.transition_IAE.sum())
                    / base.transition_IAE.sum(),
                    "mean_transition_PRIAE_%": g["transition_PRIAE_%"].mean(),
                    "better_than_SLWE": int((g["PRIAE_%"] > 0).sum())})
    return pd.DataFrame(out)
