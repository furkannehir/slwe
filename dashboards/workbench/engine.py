"""Execute and save independent experiments without importing Streamlit."""

from importlib.metadata import PackageNotFoundError, version
from pathlib import Path
import platform
import subprocess
from uuid import uuid4

import numpy as np

from slwe import priae as relative_reduction, slwe, tv_errors as total_variation_errors
from .detectors import Configuration, REGISTRY, TOLERANCE

REPO = Path(__file__).resolve().parents[2]


WIDTHS = (100, 200, 500)
SCOPE_NAMES = {"full": "Full scored sequence", **{f"first{w}": f"First {w} after a boundary" for w in WIDTHS},
               "outside500": "Outside the first 500 after a boundary"}


def software():
    """Python/package versions and the git commit, saved with every run."""
    def package(name):
        try:
            return version(name)
        except PackageNotFoundError:
            return None
    try:
        commit = subprocess.run(["git", "-C", str(REPO), "rev-parse", "HEAD"], capture_output=True, text=True,
                                timeout=5).stdout.strip() or None
        dirty = bool(subprocess.run(["git", "-C", str(REPO), "status", "--porcelain", "slwe"], capture_output=True,
                                    text=True, timeout=5).stdout.strip())
    except (OSError, subprocess.SubprocessError):
        commit, dirty = None, None
    return {"python": platform.python_version(), "platform": platform.platform(), "numpy": np.__version__,
            "packages": {p: package(p) for p in ("pandas", "scipy", "streamlit")},
            "git_commit": commit, "slwe_package_modified": dirty}


def valid_probabilities(array, shape, label):
    if (array.shape != shape or not np.isfinite(array).all() or (array < -TOLERANCE).any()
            or (array > 1 + TOLERANCE).any()
            or not np.allclose(array.sum(axis=1), 1, atol=TOLERANCE, rtol=0)):
        raise ValueError(f"{label} contains invalid probability vectors. Review the numeric configuration.")


def verified_baseline(study, retention, tick):
    p = slwe(study.observations, study.k, retention)
    valid_probabilities(p, (study.n, study.k), "Conventional SLWE")
    tick(1)
    return p, "Executed conventional SLWE with the same λ"


def windows(study):
    result = {"full": study.mask}
    if study.transitions:
        for w in WIDTHS:
            selected = np.zeros(study.n, dtype=bool)
            for s in study.transitions:
                selected[s.start:min(s.start + w, s.stop)] = True
            result[f"first{w}"] = study.mask & selected
        result["outside500"] = study.mask & ~result["first500"]
    return result


def error_scores(study, estimate, baseline):
    base = total_variation_errors(study.reference, baseline)
    candidate = total_variation_errors(study.reference, estimate)
    base[~study.mask] = candidate[~study.mask] = np.nan
    rows = []
    for scope, select in windows(study).items():
        n = int(select.sum())
        before, after = float(base[select].sum()), float(candidate[select].sum())
        rows.append({"scope": scope, "observations_scored": n, "baseline_IAE": before if n else None,
                     "IAE": after if n else None, "PRIAE": relative_reduction(before, after) if n else None})
    return base, candidate, rows


def event_rows(run, study, config, estimate, ordinary, error, base_error):
    events, candidates = [], []
    values = config.parameters
    before = total_variation_errors(study.reference, ordinary)
    for e in (run.events if run is not None else []):
        t = e.t
        if e.gate_reason is not None or e.H is not None:
            candidates.append({"t": t, "m": e.m, "C_t": e.C_t, "H": e.H, "authorized": e.authorized,
                               "reason": e.gate_reason, "executed_jump": e.executed,
                               "jump_TV": e.jump_tv if e.authorized else 0.})
        if not e.authorized:
            continue
        executed = e.executed
        scored = bool(study.mask[t])
        delta = float(error[t] - before[t]) if scored else None
        if not executed:
            outcome = "no_jump"
        elif not scored:
            outcome = "unscored"
        else:
            outcome = "harmful" if delta > TOLERANCE else "beneficial" if delta < -TOLERANCE else "neutral"
        events.append({
            "t": t, "category": int(study.observations[t]), "executed": executed, "scored": scored,
            "outcome": outcome, "m": e.m, "C_t": e.C_t, "theta": values.get("theta"),
            "H": e.H, "tau": values.get("tau"),
            "p_before": e.p_before.tolist(), "p_after": estimate[t].tolist(),
            "p_full": e.p_full.tolist(), "p_reference": e.p_ref.tolist(),
            "offline_reference": study.reference[t].tolist() if scored else None,
            "jump_TV": float(.5 * np.abs(estimate[t] - ordinary[t]).sum()),
            "TV_before": float(before[t]) if scored else None, "TV_after": float(error[t]) if scored else None,
            "TV_SLWE": float(base_error[t]) if scored else None, "immediate_delta_TV": delta,
        })
    return {"events": events, "gate_candidates": candidates}


def delay_rows(study, event_indices):
    result = []
    for s in study.transitions:
        i = np.searchsorted(event_indices, s.start)
        first = int(event_indices[i]) if i < len(event_indices) and event_indices[i] < s.stop else None
        result.append({"start": s.start, "end_exclusive": s.stop, "annotation": s.label, "kind": s.kind,
                       "first_skip": first, "delay": first - s.start if first is not None else None,
                       "censored": first is None})
    return result


def mean_or_none(values):
    return float(np.mean(values)) if len(values) else None


def evaluate(study, config, baseline, tick):
    if config.estimator == "slwe":
        estimate, ordinary = baseline, baseline
        run = None
    else:
        run = config.run(study.observations, study.k)
        estimate, ordinary = run.estimates, run.ordinary
        valid_probabilities(estimate, (study.n, study.k), "Selected estimator")
        valid_probabilities(ordinary, (study.n, study.k), "Ordinary states")
    tick(1)
    base_error, error, scores = error_scores(study, estimate, baseline)
    details = event_rows(run, study, config, estimate, ordinary, error, base_error)
    statistics = REGISTRY[config.detector].capture(run, study.n) if run is not None else {}
    statistic = statistics.get("C_t", np.full(study.n, np.nan))
    events = details["events"]
    executed = [e for e in events if e["executed"]]
    indices = np.array([e["t"] for e in executed], dtype=int)
    timing = delay_rows(study, indices)
    delays = [r["delay"] for r in timing if not r["censored"]]
    checks = statistic[np.isfinite(statistic)]
    metrics = {
        "scopes": scores, "observations": study.n, "triggers": len(events), "executed_skips": len(executed),
        **{value: sum(e["outcome"] == value for e in executed)
           for value in ("beneficial", "harmful", "neutral", "unscored")},
        "skips_per_1000": 1000 * len(executed) / study.n,
        "mean_jump_TV": mean_or_none([e["jump_TV"] for e in executed]),
        "mean_m": mean_or_none([e["m"] for e in executed]),
        "median_skip_gap": float(np.median(np.diff(indices))) if len(indices) > 1 else None,
        "annotated_boundaries": len(timing), "boundaries_with_skip": len(delays),
        "median_first_skip_delay": float(np.median(delays)) if delays else None,
        "eligible_C_checks": len(checks), "mean_C": mean_or_none(checks),
        "gate_candidates": len(details["gate_candidates"]),
    }
    arrays = {"estimate": estimate, "ordinary": ordinary, "baseline": baseline, "C_t": statistic,
              "error": error, "baseline_error": base_error, "executed_indices": indices, **statistics}
    return arrays, details, metrics, timing


def execute_batch(store, studies, configs, *, name="", acknowledge=False, limit=120, progress=None,
                  cancelled=None, rerun_of=None):
    """Run each configuration/stream pair with an independent estimator."""
    studies, configs = tuple(studies), tuple(configs)
    total = len(studies) * len(configs)
    if not 1 <= total <= limit:
        raise ValueError(f"Execution count {total} must be between 1 and {limit}.")
    if len({s.info["sequence_id"] for s in studies}) != len(studies):
        raise ValueError("Input identities in a batch must be unique.")
    name = name.strip()
    if len(name) > 120:
        raise ValueError("Run name must be at most 120 characters.")
    for study in studies:
        study.validate()
    for config in configs:
        config.validate(min(study.n for study in studies))
        if config.unreachable and not acknowledge:
            raise ValueError("Acknowledge configurations whose detector thresholds exceed the theoretical bound.")

    batch_id = uuid4().hex
    source = software()
    results = []
    for s_index, study in enumerate(studies):
        baselines = {}
        for c_index, config in enumerate(configs):
            position = s_index * len(configs) + c_index

            def tick(fraction):
                if cancelled is not None and cancelled():
                    raise InterruptedError("Experiment cancelled.")
                if progress is not None:
                    progress((position + fraction) / total, f"{study.info['sequence_id']} · execution {position + 1}/{total}")

            tick(0)
            batch = {"id": batch_id, "position": position + 1, "input_count": len(studies),
                     "config_count": len(configs), "config_index": c_index + 1, "total": total,
                     "unreachable_acknowledged": bool(acknowledge)}
            label = f"{name} · {study.info['sequence_id']}" if name and total > 1 else name
            record = store.begin(study, config, batch, label, source, rerun_of)
            try:
                if config.retention not in baselines:
                    baselines[config.retention] = verified_baseline(study, config.retention,
                                                                   lambda f: tick(.45 * f))
                baseline, origin = baselines[config.retention]
                values = evaluate(study, config, baseline, lambda f: tick(.45 + .50 * f))
                tick(.95)
                results.append(store.finish(record, study, *values, baseline_source=origin))
            except BaseException as error:
                store.fail(record, error, interrupted=isinstance(error, InterruptedError) or not isinstance(error, Exception))
                raise
    if progress is not None:
        progress(1, f"Completed {total} execution{'s' if total != 1 else ''}")
    return results


def rerun(store, run_id, **callbacks):
    record, arrays, _ = store.open(run_id)
    study = store.snapshot(record, arrays)
    source = record["configuration"]
    return execute_batch(store, [study], [Configuration(**source)], name=f"Rerun of {record['name']}"[:120],
                         acknowledge=record["batch"]["unreachable_acknowledged"], rerun_of=run_id, **callbacks)


def control_match(left, right):
    definitions = [("Input observations", "observations"), ("Scoring targets, masks and boundaries", "scoring"),
                   ("Noise realization and condition", "noise"), ("Preprocessing and category map", "preprocessing")]
    checks = {label: left["fingerprints"][key] == right["fingerprints"][key] for label, key in definitions}
    checks["Same dataset and recording"] = all(left["input"][k] == right["input"][k] for k in ("dataset", "sequence_id"))
    checks["Learning coefficient λ"] = left["configuration"]["retention"] == right["configuration"]["retention"]
    checks["Implementation and dependencies"] = left["software"] == right["software"]
    return checks
