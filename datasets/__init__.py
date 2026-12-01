"""Datasets in one prepared format, and loaders for them.

Every recording or scenario is one file ``data/<dataset>/<sequence>.npz`` (the
``data`` folder is not in git; set SLWE_DATA to put it elsewhere). Build it once
with ``python -m datasets.prepare.from_legacy <old pearl folder>``.

    from datasets import catalog, load
    seq = load("HASC", "HASC1013", "noisy")
    seq.observations, seq.reference, seq.mask, seq.changes

Synthetic streams are generated on the fly (``datasets.synthetic``), so they need
no files.
"""

from dataclasses import dataclass, field
import json
import os
from functools import lru_cache
from pathlib import Path

import numpy as np
import pandas as pd

REPO = Path(__file__).resolve().parents[1]
DATA = Path(os.environ.get("SLWE_DATA", REPO / "data"))
DATASETS = ("HASC", "HAPT", "CWRU", "EEG", "Synthetic")
FOLDERS = {"HASC": "hasc", "HAPT": "hapt", "CWRU": "cwru", "EEG": "eeg"}

# Segment kinds that count as a change of the underlying distribution.
# HASC "same_activity_boundary" (two consecutive segments of one activity) does not.
CHANGE_KINDS = {"activity_change", "artificial_concatenation", "eye_label_transition", "generating_regime_change"}


@dataclass(frozen=True)
class Segment:
    start: int
    stop: int
    label: str
    kind: str

    @property
    def length(self):
        return self.stop - self.start


@dataclass(frozen=True)
class Sequence:
    dataset: str
    sequence: str
    condition: str
    k: int
    observations: np.ndarray        # category per observation, 0..K-1
    reference: np.ndarray           # (n, K) target used for scoring (NaN where not scored)
    mask: np.ndarray                # (n,) observations that are scored
    segments: tuple                 # annotated segments, in order
    subject: str = ""
    noise_flags: np.ndarray | None = None        # rows/observations selected by the noise
    clean_observations: np.ndarray | None = None
    raw: np.ndarray | None = None                # numeric signal (rows = raw_per_input * n)
    channels: tuple = ()
    raw_per_input: int = 1
    timestamps: np.ndarray | None = None
    extra: dict = field(default_factory=dict)    # dataset-specific arrays (centroids, ...)
    meta: dict = field(default_factory=dict)     # descriptions: preprocessing, noise, sources

    @property
    def n(self):
        return len(self.observations)

    @property
    def changes(self):
        """(start, stop) of every regime that begins with a distribution change.

        The regime runs until the next change; consecutive segments with the same label
        (HASC "same_activity_boundary") belong to one regime.
        """
        out = []
        for s in self.segments:
            if s.kind in CHANGE_KINDS:
                out.append([s.start, s.stop])
            elif out and s.kind != "initial":
                out[-1][1] = s.stop
        return [tuple(x) for x in out]

    @property
    def change_times(self):
        return [a for a, _ in self.changes]

    def with_observations(self, observations, flags=None, condition=None, **meta):
        """Same targets and annotations, different input stream (e.g. new noise)."""
        from dataclasses import replace
        return replace(self, observations=np.asarray(observations, dtype=np.int64),
                       noise_flags=None if flags is None else np.asarray(flags, bool),
                       condition=condition or self.condition, meta={**self.meta, **meta})

    def validate(self):
        obs = self.observations
        if obs.ndim != 1 or obs.min() < 0 or obs.max() >= self.k:
            raise ValueError(f"{self.sequence}: observations must be categories 0..K-1")
        if self.reference.shape != (self.n, self.k) or self.mask.shape != (self.n,):
            raise ValueError(f"{self.sequence}: reference and mask must align with the observations")
        target = self.reference[self.mask]
        if not np.isfinite(target).all() or not np.allclose(target.sum(1), 1, atol=1e-10):
            raise ValueError(f"{self.sequence}: scored reference rows must be probability vectors")
        stop = 0
        for s in self.segments:
            if not stop <= s.start < s.stop <= self.n:
                raise ValueError(f"{self.sequence}: segments must be ordered and inside the sequence")
            stop = s.stop
        return self


# ---------------------------------------------------------------------------
# File format
# ---------------------------------------------------------------------------

def save(path, *, k, segments, reference, mask, observations, meta, **arrays):
    """Write one prepared file. observations: dict condition -> array."""
    path = Path(path)
    path.parent.mkdir(parents=True, exist_ok=True)
    payload = {f"observations_{c}": np.asarray(v, dtype=np.int32) for c, v in observations.items()}
    payload.update(
        k=np.int64(k), reference=np.asarray(reference, float), mask=np.asarray(mask, bool),
        seg_start=np.array([s.start for s in segments], np.int64),
        seg_stop=np.array([s.stop for s in segments], np.int64),
        seg_label=np.array([s.label for s in segments]), seg_kind=np.array([s.kind for s in segments]),
        meta=np.array(json.dumps(meta, ensure_ascii=False)),
        **{key: np.asarray(v) for key, v in arrays.items() if v is not None},
    )
    np.savez_compressed(path, **payload)


SPECIAL = {"k", "reference", "mask", "seg_start", "seg_stop", "seg_label", "seg_kind", "meta", "raw", "raw_clean",
           "raw_noisy", "timestamps", "noise_flags", "channels", "raw_per_input"}


@lru_cache(maxsize=64)
def _read(path):
    with np.load(path, allow_pickle=False) as z:
        return {key: z[key] for key in z.files}


def path_of(dataset, sequence):
    return DATA / FOLDERS[dataset] / f"{sequence}.npz"


def conditions(dataset, sequence):
    return sorted(k.removeprefix("observations_") for k in _read(path_of(dataset, sequence))
                  if k.startswith("observations_"))


def load(dataset, sequence, condition=None):
    """Load a prepared sequence. HASC has 'clean' and 'noisy'; CWRU/EEG 'recorded'."""
    if dataset == "Synthetic":
        from .synthetic import benchmark
        seed = int(str(sequence).removeprefix("seed_"))
        return benchmark(seed)[condition or "clean"]
    z = _read(path_of(dataset, sequence))
    meta = json.loads(str(z["meta"]))
    available = [key.removeprefix("observations_") for key in z if key.startswith("observations_")]
    condition = condition or available[0]
    if f"observations_{condition}" not in z:
        raise KeyError(f"{dataset} {sequence} has no condition {condition!r}; available: {available}")
    segments = tuple(Segment(int(a), int(b), str(c), str(d))
                     for a, b, c, d in zip(z["seg_start"], z["seg_stop"], z["seg_label"], z["seg_kind"]))
    raw = z.get(f"raw_{condition}", z.get("raw"))
    clean = z.get("observations_clean") if condition != "clean" else None
    extra = {key: v for key, v in z.items() if key not in SPECIAL and not key.startswith("observations_")}
    seq = Sequence(
        dataset=dataset, sequence=sequence, condition=condition, k=int(z["k"]),
        observations=z[f"observations_{condition}"].astype(np.int64), reference=z["reference"], mask=z["mask"],
        segments=segments, subject=meta.get("subject", ""),
        noise_flags=z["noise_flags"].astype(bool) if condition == "noisy" and "noise_flags" in z else None,
        clean_observations=None if clean is None else clean.astype(np.int64), raw=raw,
        channels=tuple(str(c) for c in z.get("channels", [])), raw_per_input=int(z.get("raw_per_input", 1)),
        timestamps=z.get("timestamps"), extra=extra, meta={**meta, "condition": condition},
    )
    return seq.validate()


def catalog():
    """One row per available (dataset, sequence, condition)."""
    path = DATA / "catalog.csv"
    if path.exists():
        frame = pd.read_csv(path, dtype=str).fillna("")
    else:
        frame = pd.DataFrame(columns=["dataset", "sequence", "subject", "condition", "k", "n"])
    from .synthetic import BENCHMARK
    synth = [{"dataset": "Synthetic", "sequence": f"seed_{s}", "subject": "", "condition": c,
              "k": str(len(BENCHMARK["probabilities"][0])), "n": str(sum(BENCHMARK["durations"]))}
             for s in BENCHMARK["evaluation_seeds"] for c in ("clean", "noisy")]
    return pd.concat([frame, pd.DataFrame(synth)], ignore_index=True)
