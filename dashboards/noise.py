"""Noise generation and noise diagnostics for the SLWE research datasets.

This module has no Streamlit dependency so that it can be tested and reused
from scripts. It reproduces the two noise mechanisms used in the thesis
experiments exactly, and it measures what the noise actually does to the
categorical stream that SLWE receives.

Two mechanisms
--------------
``signal`` (HASC only) - the experiment method. PeARL's ``fixed_omega`` block:
    choose ceil(rate * N) accelerometer rows without replacement and add, per
    axis, a Uniform(min_axis, max_axis) draw to the measured value. Rows are
    then re-assigned to the nearest *clean-fitted* centroid. "rate" is the
    share of rows that are disturbed, not the share of categories that change.

``categorical`` (synthetic data; optional for all datasets) - PeARL's
    ``Multinomial.inject_white_noise``: each observation is selected with
    probability ``rate`` and replaced by a uniformly chosen *different*
    category. Every selection changes the category.

The generators themselves live in ``slwe.noise`` and ``datasets.hasc``; this
module holds the descriptions and the per-segment diagnostics the pages show.
"""

from dataclasses import dataclass, replace

import numpy as np
import pandas as pd

HASC_EXPERIMENT_SEED = 261271
HASC_EXPERIMENT_RATE = 0.20
SYNTHETIC_EXPERIMENT_RATE = 0.20

METHODS = {
    "signal": "Raw-signal noise (HASC experiment method)",
    "categorical": "Category replacement noise (synthetic experiment method)",
}

METHOD_EXPLANATIONS = {
    "signal": (
        "A share of the raw accelerometer rows (the noise rate ω) receives an added random value on each axis, "
        "drawn uniformly between that axis's minimum and maximum in the clean recording. The disturbed rows are "
        "then assigned to the nearest of the recording's clean-fitted cluster centres. A disturbed row can stay in "
        "the same cluster, so fewer than ω of the categories actually change, and the new category is not chosen "
        "uniformly: it depends on where the shifted point lands."
    ),
    "categorical": (
        "Each observation is selected with probability ω and replaced by a different category chosen uniformly "
        "at random. Every selected observation changes, so the changed share equals ω on average. This is the "
        "noise used in the synthetic benchmark."
    ),
}


from slwe.noise import (categorical_noise, categorical_theory, frequencies, nearest_centroid,  # noqa: F401
                        noise_profile, run_lengths)


def tv(p, q):
    return 0.5 * float(np.abs(np.asarray(p, float) - np.asarray(q, float)).sum())


# ---------------------------------------------------------------------------
# Diagnostics
# ---------------------------------------------------------------------------

def segment_table(segments, clean, noisy, k, scored_kinds=None):
    """Per-segment clean vs noisy frequencies, the noise floor and change sizes.

    noise_floor_TV: distance between the clean and noisy frequencies of the
    same segment. Even an estimator that learns the noisy stream perfectly
    keeps this error against a clean reference.
    change_TV_clean / change_TV_noisy: distance from the previous segment's
    frequencies. This is the size of the change a detector can see.
    """
    rows = []
    previous = None
    for s in segments:
        c = frequencies(clean[s.start:s.stop], k)
        z = frequencies(noisy[s.start:s.stop], k)
        row = {"segment": s.id, "label": s.label, "kind": s.kind, "start": s.start, "stop": s.stop,
               "length": s.stop - s.start, "noise_floor_TV": tv(c, z),
               "changed_share": float((clean[s.start:s.stop] != noisy[s.start:s.stop]).mean())}
        if previous is not None:
            row["change_TV_clean"] = tv(previous[0], c)
            row["change_TV_noisy"] = tv(previous[1], z)
        else:
            row["change_TV_clean"] = row["change_TV_noisy"] = np.nan
        rows.append(row)
        previous = (c, z)
    frame = pd.DataFrame(rows)
    if len(frame):
        frame["change_kept_%"] = 100 * frame.change_TV_noisy / frame.change_TV_clean
    return frame


def summary_curve(clean, k, segments, rates, make_noisy):
    """Changed share, mean noise floor and kept change size across rates."""
    rows = []
    for rate in rates:
        noisy, flags = make_noisy(rate)
        prof = noise_profile(clean, noisy, flags, k)
        seg = segment_table(segments, clean, noisy, k)
        transitions = seg[seg.kind.isin(["activity_change", "generating_regime_change",
                                         "artificial_concatenation", "eye_label_transition"])]
        weights = seg.length / seg.length.sum()
        rows.append({
            "rate": rate, "changed_share": prof["changed_share"], "selected_share": prof["selected_share"],
            "mean_noise_floor_TV": float((seg.noise_floor_TV * weights).sum()),
            "mean_change_TV": float(transitions.change_TV_noisy.mean()) if len(transitions) else np.nan,
            "mean_change_TV_clean": float(transitions.change_TV_clean.mean()) if len(transitions) else np.nan,
            "repeat_share": prof["repeat_noisy"],
        })
    return pd.DataFrame(rows)


def with_noise(study, observations, flags, *, rate, method, seed, replicate=0):
    """A workbench Study whose input is the noisy stream; the target stays clean."""
    info = dict(study.info)
    label = f"ω={rate:g} · {method} · seed {seed}"
    info.update(condition=f"noise {rate:g}", noise=f"{METHODS[method]} · rate {rate:g} · seed {seed}",
                sequence_id=f"{study.info['sequence_id']}|{method}|w{rate:g}|s{seed}|r{replicate}",
                origin="noise_lab", noise_label=label)
    result = replace(study, info=info, observations=np.asarray(observations, dtype=np.int64),
                     noise_flags=np.asarray(flags, dtype=bool), archived_baseline=None)
    result.validate()
    return result
