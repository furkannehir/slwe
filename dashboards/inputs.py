"""The dashboard's view of the data: thin adapters over ``datasets``.

InputRepository / InputSequence give the Data pages one object per input stream
(categories, raw signal, annotations, descriptions). Study gives the
Experiments pages an input with its scoring target. Both are built from the
prepared files in data/ and the synthetic generator, nothing else.
"""

from dataclasses import asdict, dataclass
from functools import lru_cache
from hashlib import sha256
import json
from numbers import Integral

import numpy as np
import pandas as pd

import datasets
from datasets.synthetic import BENCHMARK, make

DATASETS = ("HASC", "HAPT", "CWRU", "EEG Eye State", "Synthetic")
SOURCE_NAME = {"HASC": "HASC", "HAPT": "HAPT", "CWRU": "CWRU", "EEG Eye State": "EEG", "Synthetic": "Synthetic"}
DISPLAY_NAME = {v: k for k, v in SOURCE_NAME.items()}
TRANSITION_KINDS = {
    "HASC": "activity_change", "HAPT": "activity_change", "CWRU": "artificial_concatenation",
    "EEG Eye State": "eye_label_transition", "Synthetic": "generating_regime_change",
}
REFERENCE_LABELS = {
    "HASC": "Empirical category frequencies of each annotated clean segment, shared by clean and noisy conditions",
    "HAPT": "Empirical category frequencies of each labelled activity/transition interval of the clean stream",
    "CWRU": "Empirical category frequencies of each source-recording segment",
    "EEG Eye State": "Empirical category frequencies of each eye-label segment. Eye labels do not establish distribution changes.",
    "Synthetic": "Known generating probabilities. Noisy streams keep the clean generating target.",
}
DESCRIPTIONS = {
    "HASC": {"sample_rate": "100 Hz declared in the source metadata; actual timestamp spacing varies",
             "time_basis": "Original device timestamps in seconds; origin differs across recordings",
             "raw_units": "Acceleration units not declared; values are unchanged",
             "alignment": "One raw sample per categorical input. Unannotated samples remain visible."},
    "HAPT": {"sample_rate": "50 Hz (dataset description)", "time_basis": "Sample index / 50",
             "raw_units": "Acceleration in g", "alignment": "One raw sample per categorical input. Unlabelled "
                                                             "samples are processed but not scored."},
    "CWRU": {"sample_rate": "Not verified in the selected MAT variables; no physical sampling rate is assumed",
             "time_basis": "Raw and categorical sample indices only",
             "raw_units": "Unconverted MAT drive-end values",
             "alignment": "Two raw samples per categorical input; source indices reset at each recording. "
                          "Boundaries are artificial concatenations."},
    "EEG Eye State": {"sample_rate": "128 Hz (from the preprocessing), not measured timestamps",
                      "time_basis": "time = original index / 128",
                      "raw_units": "Original unscaled ARFF values",
                      "alignment": "One raw ARFF row per categorical input. Raw microstate −1 maps to C7 "
                                   "(25 edge samples). Eye labels are annotations, not known distribution changes."},
    "Synthetic": {"sample_rate": "Not defined for these categorical streams", "time_basis": "Observation indices only",
                  "raw_units": "", "alignment": "Categorical observations are the original data. There is no "
                                                "numeric sensor waveform."},
}


class InputError(ValueError):
    pass


def frozen(a):
    a = np.asarray(a)
    a.setflags(write=False)
    return a


@dataclass(frozen=True)
class InputSegment:
    id: int
    start: int
    stop: int
    label: str
    kind: str

    @property
    def length(self):
        return self.stop - self.start

    @property
    def name(self):
        return f"{self.id} · {self.label} · [{self.start:,}, {self.stop:,}) · {self.length:,} inputs"


@dataclass(frozen=True)
class InputSequence:
    dataset: str
    run_id: str
    sequence: str
    subject: str
    condition: str
    observations: np.ndarray
    k: int
    segments: tuple
    labels: np.ndarray
    raw: np.ndarray | None
    channels: tuple
    raw_per_input: int
    source_recordings: np.ndarray
    source_sample_start: np.ndarray
    timestamps: np.ndarray | None
    generating: np.ndarray | None
    noise_flags: np.ndarray | None
    original_categories: np.ndarray | None
    category_space: str
    metadata: dict
    sources: tuple
    warnings: tuple

    @property
    def n(self):
        return len(self.observations)

    def segment(self, sid):
        return next((s for s in self.segments if s.id == sid), None)

def frequency(obs,k):
    counts=np.bincount(np.asarray(obs,dtype=int),minlength=k)
    return pd.DataFrame({'category':np.arange(k),'count':counts,'relative_frequency':counts/len(obs) if len(obs) else np.zeros(k)})


def rolling_frequency(obs,k,window,start=0,end=None):
    """Trailing, causal counts, including history before the selected range.

    Early windows have min(window,t+1) observations. No restart at a viewport
    or annotation edge. Counts are exact; only rendering may be sampled.
    """
    if not isinstance(window,(int,np.integer)) or window<1:raise InputError('Rolling window must be a positive integer.')
    end=len(obs)-1 if end is None else end;t=np.arange(start,end+1);left=np.maximum(0,t-window+1);denom=t-left+1
    values=np.empty((len(t),k))
    for c in range(k):
        prefix=np.r_[0,np.cumsum(np.asarray(obs)==c)];values[:,c]=(prefix[t+1]-prefix[left])/denom
    return frozen(values),frozen(denom)


def runs(obs,start=0,end=None):
    """Actual global runs intersecting a range; preserve uncensored endpoints."""
    end=len(obs)-1 if end is None else end
    a=np.r_[0,np.flatnonzero(np.diff(obs)!=0)+1];b=np.r_[a[1:],len(obs)];use=(a<=end)&(b>start);a=a[use];b=b[use]
    visible_start=np.maximum(a,start);visible_stop=np.minimum(b,end+1)
    return pd.DataFrame({'run_start':a,'run_stop_exclusive':b,'category':np.asarray(obs)[a],
                         'full_run_length':b-a,'visible_start':visible_start,'visible_stop_exclusive':visible_stop,
                         'visible_run_length':visible_stop-visible_start,'clipped_by_range':(a<start)|(b>end+1)})


def observation_frame(r,start,end,channels=None):
    idx=np.arange(start,end+1);q={'dataset':r.dataset,'run_id':r.run_id,'condition':r.condition,'input_index':idx,'category':r.observations[idx],'label':r.labels[idx],
        'source_recording':r.source_recordings[idx],'source_sample_start':r.source_sample_start[idx],
        'source_sample_stop_exclusive':r.source_sample_start[idx]+r.raw_per_input}
    if r.timestamps is not None:q['timestamp_seconds']=r.timestamps[idx]
    if r.noise_flags is not None:q['noise_selected']=r.noise_flags[idx]
    if r.original_categories is not None:q['raw_microstate_label']=r.original_categories[idx]
    if r.raw is not None:
        chosen=list(r.channels) if channels is None else list(channels)
        for channel in chosen:
            j=r.channels.index(channel)
            for offset in range(r.raw_per_input):
                name=channel if r.raw_per_input==1 else channel+f'_sample_{offset}'
                q[name]=r.raw[idx*r.raw_per_input+offset,j]
    if r.generating is not None:
        for c in range(r.k):q[f'generating_C{c}']=r.generating[idx,c]
    return pd.DataFrame(q)


def raw_frame(r,start,end,channels=None):
    if r.raw is None:raise InputError('Numeric raw signals are unavailable for this saved input.')
    indices=np.arange(start*r.raw_per_input,(end+1)*r.raw_per_input);inputs=indices//r.raw_per_input;offset=indices%r.raw_per_input
    q={'dataset':r.dataset,'run_id':r.run_id,'condition':r.condition,'raw_global_index':indices,'input_index':inputs,'sample_offset_in_input':offset,'category':r.observations[inputs],
       'label':r.labels[inputs],'source_recording':r.source_recordings[inputs],'source_sample_index':r.source_sample_start[inputs]+offset}
    if r.timestamps is not None:q['timestamp_seconds']=r.timestamps[inputs]
    for channel in (r.channels if channels is None else channels):q[channel]=r.raw[indices,r.channels.index(channel)]
    return pd.DataFrame(q)




# ---------------------------------------------------------------------------
# Repository of input streams for the Data pages
# ---------------------------------------------------------------------------

def run_id_of(dataset, sequence, condition):
    if dataset == "HASC":
        return f"{sequence}_{condition}"
    if dataset == "Synthetic":
        return f"{condition}_{str(sequence).removeprefix('seed_')}"
    return sequence


def to_input(seq, run_id=None):
    """datasets.Sequence -> InputSequence."""
    display = DISPLAY_NAME[seq.dataset]
    n = seq.n
    labels = np.full(n, "unannotated", dtype="<U80")
    segments = []
    for i, s in enumerate(seq.segments):
        labels[s.start:s.stop] = s.label
        segments.append(InputSegment(i, s.start, s.stop, s.label, s.kind))
    per = seq.raw_per_input
    if "source_recording" in seq.extra:
        recordings = seq.extra["source_recording"].astype(str)
        starts = np.concatenate([np.arange(0, s.length * per, per) for s in seq.segments])
    else:
        recordings = np.full(n, seq.sequence)
        starts = np.arange(n) * per
    metadata = dict(DESCRIPTIONS[display])
    metadata.update(preprocessing=seq.meta.get("preprocessing", "Exact saved categorical sequence."),
                    noise=seq.meta.get("noise", "No added noise") if seq.condition != "clean" else "No added noise",
                    raw_dimensions=0 if seq.raw is None else seq.raw.shape[1], device=seq.meta.get("device"))
    if seq.dataset == "Synthetic":
        metadata["generating_probabilities"] = ("Known clean generating probabilities, also for noisy data; "
                                                "not the noisy-observation marginal.")
    warnings = []
    if seq.raw is None and seq.dataset in ("HASC", "CWRU", "EEG"):
        warnings.append("Raw numeric signal not available in data/ for this input.")
    return InputSequence(
        display, run_id or run_id_of(seq.dataset, seq.sequence, seq.condition), seq.sequence, seq.subject,
        seq.condition, frozen(seq.observations), seq.k, tuple(segments), frozen(labels),
        None if seq.raw is None else frozen(seq.raw), tuple(seq.channels), per, frozen(recordings), frozen(starts),
        None if seq.timestamps is None else frozen(seq.timestamps),
        frozen(seq.reference) if seq.dataset == "Synthetic" else None,
        None if seq.noise_flags is None else frozen(seq.noise_flags),
        frozen(seq.extra["microstate_raw"]) if "microstate_raw" in seq.extra else None,
        f"{seq.dataset}:{seq.sequence}", metadata, (str(datasets.DATA),), tuple(warnings))


class InputRepository:
    def __init__(self):
        c = datasets.catalog()
        c = c.assign(dataset=c.dataset.map(DISPLAY_NAME))
        c["run_id"] = [run_id_of(SOURCE_NAME[d], s, k) for d, s, k in zip(c.dataset, c.sequence, c.condition)]
        c["n"] = c.n.astype(int)
        c["k"] = c.k.astype(int)
        self.catalog = c[["dataset", "run_id", "sequence", "subject", "condition", "k", "n"]].reset_index(drop=True)
        self.synth_config = {"durations": BENCHMARK["durations"], "probabilities": BENCHMARK["probabilities"],
                             "evaluation_seeds": BENCHMARK["evaluation_seeds"],
                             "noise": {"rate": BENCHMARK["noise_rate"]}}

    def row(self, rid):
        rows = self.catalog[self.catalog.run_id == rid]
        if len(rows) != 1:
            raise InputError("Unknown input sequence: " + rid)
        return rows.iloc[0]

    def source(self, rid):
        """The datasets.Sequence behind a run id."""
        r = self.row(rid)
        return datasets.load(SOURCE_NAME[r.dataset], r.sequence, r.condition)

    @lru_cache(maxsize=16)
    def load(self, rid):
        return to_input(self.source(rid), rid)

    def cwru_conditions(self, rid):
        return self.source(rid).meta.get("conditions", [])

# ---------------------------------------------------------------------------
# Inputs with scoring targets for the Experiments pages
# ---------------------------------------------------------------------------

def json_hash(obj):
    return sha256(json.dumps(obj, sort_keys=True, ensure_ascii=False, allow_nan=False).encode()).hexdigest()


def array_hash(a, dtype):
    a = np.ascontiguousarray(a, dtype=dtype)
    h = sha256(f"{a.dtype.str}:{a.shape}:".encode())
    h.update(a.tobytes())
    return h.hexdigest()


@dataclass(frozen=True)
class Study:
    info: dict
    observations: np.ndarray
    reference: np.ndarray
    mask: np.ndarray
    segments: tuple
    noise_flags: np.ndarray
    archived_baseline: np.ndarray | None = None

    @property
    def n(self):
        return len(self.observations)

    @property
    def k(self):
        return self.info["cardinality"]

    @property
    def transitions(self):
        kind = TRANSITION_KINDS[self.info["dataset"]]
        return tuple(s for s in self.segments if s.kind == kind)

    @property
    def fingerprints(self):
        obs = array_hash(self.observations, "<i8")
        return {
            "observations": obs,
            "scoring": json_hash([array_hash(self.reference[self.mask], "<f8"), array_hash(self.mask, "?"),
                                  self.info["reference_policy"], [asdict(s) for s in self.segments]]),
            "preprocessing": json_hash([self.info["category_space"], self.info["preprocessing"],
                                        self.info.get("generation", {}).get("probabilities")]),
            "noise": json_hash([obs, self.info["condition"], self.info["noise"],
                                array_hash(self.noise_flags, "?"), self.info["seed"]]),
        }

    def validate(self):
        obs = self.observations
        if (self.n < 1 or self.k < 2 or obs.ndim != 1 or obs.dtype.kind not in "iu"
                or obs.min() < 0 or obs.max() >= self.k):
            raise ValueError("Invalid categorical observations or alphabet cardinality.")
        if self.mask.dtype != bool or self.mask.shape != (self.n,) or self.reference.shape != (self.n, self.k):
            raise ValueError("Scoring target and mask must be aligned to the observations.")
        target = self.reference[self.mask]
        if (not np.isfinite(target).all() or (target < 0).any()
                or not np.allclose(target.sum(axis=1), 1, atol=1e-10, rtol=0)):
            raise ValueError("Invalid scoring probabilities.")
        if self.noise_flags.dtype != bool or self.noise_flags.shape not in ((0,), (self.n,)):
            raise ValueError("Noise flags and categorical observations disagree.")
        stop = 0
        for s in self.segments:
            if not stop <= s.start < s.stop <= self.n:
                raise ValueError("Invalid or overlapping annotation segments.")
            stop = s.stop


def to_study(seq, sequence_id=None, origin="saved", generation=None):
    """datasets.Sequence -> Study."""
    display = DISPLAY_NAME[seq.dataset]
    segments = tuple(InputSegment(i, s.start, s.stop, s.label, s.kind) for i, s in enumerate(seq.segments))
    seed = seq.meta.get("seed")
    info = {"dataset": display, "sequence_id": sequence_id or run_id_of(seq.dataset, seq.sequence, seq.condition),
            "sequence": seq.sequence, "subject": seq.subject, "condition": seq.condition, "cardinality": seq.k,
            "origin": origin, "seed": seed, "reference_policy": REFERENCE_LABELS[display],
            "preprocessing": seq.meta.get("preprocessing", "Exact categorical sequence."),
            "noise": seq.meta.get("noise", "No added noise") if seq.condition != "clean" else "No added noise",
            "category_space": f"{seq.dataset}:{seq.sequence}", "sources": [str(datasets.DATA)],
            "bearing_recordings": seq.meta.get("conditions", [])}
    if generation is not None:
        info["generation"] = generation
    flags = np.empty(0, bool) if seq.noise_flags is None else np.asarray(seq.noise_flags, bool)
    study = Study(info, np.asarray(seq.observations, np.int64), np.asarray(seq.reference, float),
                  np.asarray(seq.mask, bool), segments, flags)
    study.validate()
    return study


def saved(repo, run_id):
    return to_study(repo.source(run_id), run_id)


def generation_profile(repo=None):
    return {"probabilities": BENCHMARK["probabilities"], "durations": BENCHMARK["durations"],
            "noise_rate": BENCHMARK["noise_rate"], "generator": "datasets.synthetic (PeARL draw order)"}


def generate_synthetic(seed, profile, conditions):
    """Generate clean and/or noisy streams in memory with the benchmark generator."""
    if isinstance(seed, bool) or not isinstance(seed, Integral) or not 0 <= seed < 2**32:
        raise ValueError("Seed must be an integer from 0 to 4,294,967,295.")
    if not conditions or set(conditions) - {"clean", "noisy"}:
        raise ValueError("Choose at least one generated synthetic condition.")
    probs = np.asarray(profile["probabilities"], dtype=float)
    durations = [int(v) for v in profile["durations"]]
    rate = float(profile["noise_rate"])
    if (probs.ndim != 2 or probs.shape[1] < 2 or len(probs) != len(durations) or min(durations) < 1
            or not np.allclose(probs.sum(axis=1), 1, atol=1e-10, rtol=0) or not 0 <= rate <= 1):
        raise ValueError("Use one positive integer duration per valid probability vector and a noise rate in [0,1].")
    made = make(int(seed), probs.tolist(), durations, rate)
    recipe = json_hash(profile)[:12]
    return [to_study(made[c], f"generated-{seed}-{recipe}-{c}", "generated", profile) for c in conditions]
