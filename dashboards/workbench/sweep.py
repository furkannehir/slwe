"""Run the same SLWE/skipping configuration across noise levels.

For every (noise rate, replicate, sequence) the clean stream is corrupted with
the selected mechanism, conventional SLWE and the chosen skipping estimator
are run on the identical noisy stream, and both are scored against the
*clean* offline reference (the same target the thesis experiments use).
Nothing is written to the workbench run store; results are returned as rows.
"""

from dataclasses import dataclass
import time

import numpy as np
import pandas as pd

from experiments.common import clean_input, noisy_input as make_noisy
from ..inputs import SOURCE_NAME, to_study
from ..noise import frequencies, noise_profile, segment_table, with_noise
from .engine import evaluate, verified_baseline

SCOPES = ("full", "first100", "first500", "outside500")


@dataclass(frozen=True)
class SweepPlan:
    dataset: str
    sequences: tuple
    method: str
    rates: tuple
    replicates: int
    seed: int

    @property
    def executions(self):
        return len(self.sequences) * len(self.rates) * self.replicates

    def updates(self, lengths):
        """Estimator updates: conventional SLWE + skipping per execution."""
        return 2 * self.replicates * len(self.rates) * sum(lengths)


def noisy_input(repo, plan, sequence, rate, replicate):
    """(clean study, clean observations, noisy observations, flags, seed used).

    Same generators and seeds as experiments.common (and the held-out experiment):
    synthetic replicate 0 is the benchmark's own draw; HASC raw-signal noise uses seed
    plan.seed + replicate; category replacement uses rng [plan.seed + replicate, crc32(sequence), ω].
    """
    name = SOURCE_NAME[plan.dataset]
    study = to_study(clean_input(name, sequence))
    noisy = make_noisy(name, sequence, rate, replicate, plan.method,
                       base_seed=None if plan.dataset == "Synthetic" else plan.seed)
    flags = noisy.noise_flags if noisy.noise_flags is not None else np.zeros(noisy.n, bool)
    seed = int(sequence) if plan.dataset == "Synthetic" else plan.seed + replicate
    return study, study.observations, noisy.observations, flags, seed


def run_sweep(repo, plan, config, progress=None):
    rows, total, done = [], plan.executions, 0
    started = time.time()
    for rate in plan.rates:
        for replicate in range(plan.replicates):
            for sequence in plan.sequences:
                study, clean, noisy, flags, seed = noisy_input(repo, plan, sequence, rate, replicate)
                noisy_study = with_noise(study, noisy, flags, rate=rate, method=plan.method, seed=seed,
                                         replicate=replicate)
                baseline, _ = verified_baseline(noisy_study, config.retention, lambda f: None)
                _, _, metrics, _ = evaluate(noisy_study, config, baseline, lambda f: None)
                profile = noise_profile(clean, noisy, flags, study.k)
                segments = segment_table(study.segments, np.asarray(clean), np.asarray(noisy), study.k)
                floor = _noise_floor(study, noisy)
                row = {"dataset": plan.dataset, "sequence": sequence, "rate": rate, "replicate": replicate,
                       "seed": seed, "K": study.k, "observations": study.n,
                       "selected_share": profile["selected_share"], "changed_share": profile["changed_share"],
                       "repeat_share": profile["repeat_noisy"], "noise_floor_IAE": floor,
                       "mean_change_TV": _mean_change(segments),
                       "executed_skips": metrics["executed_skips"], "skips_per_1000": metrics["skips_per_1000"],
                       "beneficial": metrics["beneficial"], "harmful": metrics["harmful"],
                       "neutral": metrics["neutral"], "mean_jump_TV": metrics["mean_jump_TV"],
                       "mean_m": metrics["mean_m"], "boundaries": metrics["annotated_boundaries"],
                       "boundaries_with_skip": metrics["boundaries_with_skip"],
                       "median_first_skip_delay": metrics["median_first_skip_delay"]}
                for score in metrics["scopes"]:
                    if score["scope"] in SCOPES:
                        row[f"{score['scope']}_n"] = score["observations_scored"]
                        row[f"{score['scope']}_IAE_SLWE"] = score["baseline_IAE"]
                        row[f"{score['scope']}_IAE_skip"] = score["IAE"]
                rows.append(row)
                done += 1
                if progress is not None:
                    progress(done / total, f"ω={rate:g} · replicate {replicate + 1} · {sequence} "
                                           f"({done}/{total}, {time.time() - started:.0f}s)")
    return pd.DataFrame(rows)


def _noise_floor(study, noisy):
    """IAE an estimator would still have if it knew each segment's noisy frequencies exactly."""
    if not study.mask.any():
        return None
    total = 0.0
    for s in study.segments:
        q = frequencies(noisy[s.start:s.stop], study.k)
        target = study.reference[s.start:s.stop]
        mask = study.mask[s.start:s.stop]
        total += float((0.5 * np.abs(target[mask] - q).sum(axis=1)).sum())
    return total


def _mean_change(segments):
    kinds = {"activity_change", "generating_regime_change", "artificial_concatenation", "eye_label_transition"}
    s = segments[segments.kind.isin(kinds)]
    return float(s.change_TV_noisy.mean()) if len(s) else None


def pooled(frame):
    """Pool sums over sequences within each rate/replicate, then average replicates."""
    if frame.empty:
        return frame
    sums = frame.groupby(["rate", "replicate"]).agg(
        **{f"{s}_IAE_SLWE": (f"{s}_IAE_SLWE", "sum") for s in SCOPES},
        **{f"{s}_IAE_skip": (f"{s}_IAE_skip", "sum") for s in SCOPES},
        **{f"{s}_n": (f"{s}_n", "sum") for s in SCOPES},
        observations=("observations", "sum"), noise_floor_IAE=("noise_floor_IAE", "sum"),
        executed_skips=("executed_skips", "sum"), beneficial=("beneficial", "sum"), harmful=("harmful", "sum"),
        boundaries=("boundaries", "sum"), boundaries_with_skip=("boundaries_with_skip", "sum"),
        changed=("changed_share", lambda x: np.average(x, weights=frame.loc[x.index, "observations"])),
        selected=("selected_share", lambda x: np.average(x, weights=frame.loc[x.index, "observations"])),
        repeat_share=("repeat_share", "mean"), mean_change_TV=("mean_change_TV", "mean"),
        median_delay=("median_first_skip_delay", "median"),
    ).reset_index()
    for s in SCOPES:
        base, skip = sums[f"{s}_IAE_SLWE"], sums[f"{s}_IAE_skip"]
        sums[f"PRIAE_{s}"] = np.where(base > 0, 100 * (base - skip) / base, np.nan)
    sums["SLWE_error_per_obs"] = sums["full_IAE_SLWE"] / sums["full_n"]
    sums["skip_error_per_obs"] = sums["full_IAE_skip"] / sums["full_n"]
    sums["floor_per_obs"] = sums["noise_floor_IAE"] / sums["full_n"]
    sums["skips_per_1000"] = 1000 * sums["executed_skips"] / sums["observations"]
    scored = sums["beneficial"] + sums["harmful"]
    sums["harmful_share_%"] = np.where(scored > 0, 100 * sums["harmful"] / scored, np.nan)
    sums["coverage_%"] = np.where(sums["boundaries"] > 0, 100 * sums["boundaries_with_skip"] / sums["boundaries"], np.nan)
    metrics = [c for c in sums.columns if c not in ("rate", "replicate")]
    mean = sums.groupby("rate")[metrics].mean().add_suffix("")
    spread = sums.groupby("rate")[metrics].std(ddof=1).add_suffix("_sd") if sums.replicate.nunique() > 1 else None
    out = mean if spread is None else mean.join(spread)
    return out.reset_index()
