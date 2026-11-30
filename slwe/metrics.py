"""Scores for estimators against a reference distribution.

TV error     e_t = ½ Σ_j |p_{t,j} − r_{t,j}|  (total variation, in [0, 1])
IAE          Σ_t e_t over the scored observations (discrete integral, no averaging)
PRIAE        100 (IAE_SLWE − IAE) / IAE_SLWE: percentage of SLWE's error removed
             (positive = better than SLWE, negative = worse)
Scopes       the same sums restricted to the first 100/200/500 observations after
             each annotated boundary, and to everything outside the first 500
Skip outcome a skip is beneficial if it lowers the TV error at its own step,
             harmful if it raises it
Random timing control
             the same number of skips at random times (at least w apart). If
             random skips score as well, the detector's timing is not what helps.
Detection F1 skips treated as change detections (see ``detection_f1``)
"""

import numpy as np

SCOPE_WIDTHS = (100, 200, 500)
SCOPE_NAMES = {"full": "Full scored sequence", **{f"first{w}": f"First {w} after a boundary" for w in SCOPE_WIDTHS},
               "outside500": "Outside the first 500 after a boundary"}


def tv_errors(reference, estimates):
    reference = np.asarray(reference, dtype=float)
    estimates = np.asarray(estimates, dtype=float)
    if reference.ndim != 2 or reference.shape != estimates.shape or len(reference) == 0:
        raise ValueError("reference and estimates must be matching nonempty (n, K) arrays")
    return 0.5 * np.sum(np.abs(reference - estimates), axis=1)


def iae(reference, estimates, mask=None):
    e = tv_errors(reference, estimates)
    return float(e.sum() if mask is None else e[np.asarray(mask, bool)].sum())


def priae(baseline_iae, candidate_iae):
    """Percentage reduction in IAE; None when the baseline has no error."""
    return None if baseline_iae == 0 else 100.0 * (baseline_iae - candidate_iae) / baseline_iae


def pooled_priae(baseline_iaes, candidate_iaes):
    """PRIAE of the summed IAEs (sequences weighted by their error, not equally)."""
    base, cand = float(np.sum(baseline_iaes)), float(np.sum(candidate_iaes))
    return 100 * (base - cand) / base if base > 0 else np.nan


def scope_masks(mask, segments):
    """Scoring masks per scope.

    mask      (n,) bool, observations that are scored
    segments  list of (start, stop) for the regimes that begin at a boundary
              (the first regime of a sequence is not a boundary)
    """
    mask = np.asarray(mask, bool)
    result = {"full": mask}
    if segments:
        for w in SCOPE_WIDTHS:
            selected = np.zeros(len(mask), dtype=bool)
            for start, stop in segments:
                selected[start:min(start + w, stop)] = True
            result[f"first{w}"] = mask & selected
        result["outside500"] = mask & ~result["first500"]
    return result


def scope_scores(reference, estimate, baseline, mask, segments):
    """IAE and PRIAE of an estimate against SLWE in each scope."""
    base = tv_errors(reference, baseline)
    cand = tv_errors(reference, estimate)
    rows = []
    for scope, select in scope_masks(mask, segments).items():
        n = int(select.sum())
        before, after = float(base[select].sum()), float(cand[select].sum())
        rows.append({"scope": scope, "observations_scored": n, "baseline_IAE": before if n else None,
                     "IAE": after if n else None, "PRIAE": priae(before, after) if n else None})
    return rows


def skip_outcomes(reference, run, mask, tolerance=1e-10):
    """Count beneficial / harmful / neutral / unscored executed skips.

    The change in TV error at the skip step: after the jump vs the ordinary
    estimate at the same step. The held-out experiment used tolerance 0.
    """
    mask = np.asarray(mask, bool)
    counts = {"beneficial": 0, "harmful": 0, "neutral": 0, "unscored": 0}
    for e in run.events:
        if not e.executed:
            continue
        if not mask[e.t]:
            counts["unscored"] += 1
            continue
        r = reference[e.t]
        delta = .5 * np.abs(e.p_after - r).sum() - .5 * np.abs(e.p_before - r).sum()
        counts["harmful" if delta > tolerance else "beneficial" if delta < -tolerance else "neutral"] += 1
    return counts


def random_times(n, count, gap, rng):
    """`count` sorted times in [gap-1, n) that are at least `gap` apart.

    Uniform over all such placements (stars and bars). With gap = w this matches
    what the window detector can do: it cannot fire before step w-1 or sooner
    than w steps after a skip.
    """
    if count == 0:
        return np.array([], dtype=int)
    free = n - (gap - 1) - (count - 1) * (gap - 1)
    if free < count:
        raise ValueError("too many skips for this sequence length and gap")
    y = np.sort(rng.choice(free, count, replace=False))
    return y + (gap - 1) + np.arange(count) * (gap - 1)


def detection_f1(skip_times, change_times, tolerance=200, ignore_before=500):
    """Skips scored as detections of the annotated changes.

    A skip detects a change if it comes 0..tolerance observations after it.
    Matching is one-to-one: each change, in order, takes the earliest unused
    skip inside its tolerance window. Changes and skips before `ignore_before`
    are left out (SLWE is still warming up from the uniform start there).

    precision = matched / skips, recall = matched / changes, F1 = harmonic mean.
    """
    skips = sorted(int(t) for t in skip_times if t >= ignore_before)
    changes = sorted(int(c) for c in change_times if c >= ignore_before)
    used = set()
    matched = 0
    delays = []
    for c in changes:
        for s in skips:
            if s in used or s < c:
                continue
            if s - c > tolerance:
                break
            used.add(s)
            matched += 1
            delays.append(s - c)
            break
    precision = matched / len(skips) if skips else None
    recall = matched / len(changes) if changes else None
    f1 = (2 * matched / (len(skips) + len(changes))) if (skips or changes) else None
    return {"skips": len(skips), "changes": len(changes), "matched": matched, "precision": precision,
            "recall": recall, "F1": f1, "median_delay": float(np.median(delays)) if delays else None}
