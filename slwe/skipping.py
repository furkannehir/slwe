"""SLWE with skipping.

Ordinary SLWE needs many observations to reach a new distribution after a change.
Skipping jumps ahead. Since the last reference estimate p_ref (taken m updates ago),
SLWE has covered the fraction 1 - λ^m of the way to its current target. If the
target is assumed fixed, the destination is

    p_skip = p_ref + (p_t - p_ref) / (1 - λ^m)

Full skipping (α = 1) replaces p_t by p_skip. Partial skipping moves only part of
the way: p_t + α (p_skip - p_t). After a jump the reference becomes the new
estimate, m = 0 and the detector window is cleared.

A jump is proposed by the window detector (C_t >= θ, see ``detectors``). It can be
further checked by a Hellinger gate, or replaced by fixed times (``skip_at``) for
the random-timing control.

The arithmetic follows ``pearl/skipping.py`` and ``pearl/partial_skipping.py``
from the earlier experiments exactly, so results are bit-identical.
"""

from dataclasses import dataclass, field

import numpy as np

from .detectors import HellingerGate, WindowChange
from .estimators import check_retention, slwe_step, uniform


def jump_destination(p, p_ref, lam, m):
    """p_ref + (p - p_ref) / (1 - λ^m); λ = 0 gives p."""
    denominator = 1.0 if lam == 0 else float(-np.expm1(m * np.log(lam)))
    return p_ref + (p - p_ref) / denominator


def partial_jump(p, full, alpha):
    if alpha == 1:
        return full.copy()
    if alpha == 0:
        return p.copy()
    return p + alpha * (full - p)


@dataclass
class SkipEvent:
    """One proposed skip (a detector trigger or a forced time)."""
    t: int                      # observation index (0-based)
    m: int                      # updates since the reference
    C_t: float | None           # detector value (None for forced times)
    p_before: np.ndarray        # ordinary estimate at t
    p_full: np.ndarray          # full-skip destination
    p_after: np.ndarray         # estimate kept after t (equals p_before when not authorized)
    p_ref: np.ndarray           # reference used for the jump
    authorized: bool = True     # False when the Hellinger gate rejected it
    H: float | None = None
    gate_reason: str | None = None

    @property
    def executed(self):
        """True when the estimate actually moved.

        After a very long time without a skip λ^m underflows and the jump is
        exactly zero; such a trigger still resets the reference but is not
        counted as a skip.
        """
        return self.authorized and bool(np.any(self.p_after != self.p_before))

    @property
    def jump_tv(self):
        return float(.5 * np.abs(self.p_after - self.p_before).sum())


@dataclass
class SkipRun:
    estimates: np.ndarray       # (n, K) estimate after each observation (with jumps)
    ordinary: np.ndarray        # (n, K) estimate before any jump at that step
    statistic: np.ndarray       # (n,) C_t, NaN while the window fills or for forced times
    events: list = field(default_factory=list)

    @property
    def skip_times(self):
        return np.array([e.t for e in self.events if e.executed], dtype=int)

    @property
    def triggers(self):
        return [e for e in self.events if e.authorized]

    @property
    def candidates(self):
        return self.events


def run_skipping(observations, k, lam, w=None, theta=None, *, alpha=1.0, gate=None, skip_at=None,
                 initial=None):
    """Run SLWE with skipping over category indices 0..K-1.

    w, theta     window detector (required unless skip_at is given)
    alpha        1 = full skipping, 0 < α < 1 = partial skipping
    gate         optional (h, τ) for the Hellinger gate
    skip_at      fixed skip times replacing the detector (random-timing control)
    """
    lam = check_retention(lam)
    if not 0 <= alpha <= 1:
        raise ValueError("α must be in [0, 1]")
    if skip_at is None and (w is None or theta is None):
        raise ValueError("give w and theta, or skip_at")
    p = uniform(k) if initial is None else np.array(initial, dtype=float)
    obs = np.asarray(observations, dtype=np.int64)
    n = len(obs)
    detector = WindowChange(w) if skip_at is None else None
    forced = None if skip_at is None else {int(t) for t in skip_at}
    hgate = HellingerGate(k, *gate) if gate is not None else None

    p_ref, m = p.copy(), 0
    estimates, ordinary = np.empty((n, len(p))), np.empty((n, len(p)))
    statistic = np.full(n, np.nan)
    events = []
    for t, x in enumerate(obs):
        if hgate is not None:
            hgate.observe(x)
        p = slwe_step(p, x, lam)
        ordinary[t] = p
        m += 1
        if forced is not None:
            change, propose = None, t in forced
        else:
            change = detector.update(p)
            if change is not None:
                statistic[t] = change
            propose = change is not None and change >= theta
        if propose:
            full = jump_destination(p, p_ref, lam, m)
            authorized, h, reason = True, None, None
            if hgate is not None:
                authorized, h, reason = hgate.decide()
            applied = partial_jump(p, full, alpha) if authorized else p.copy()
            events.append(SkipEvent(t, m, change, p.copy(), full, applied.copy(), p_ref.copy(),
                                    authorized, h, reason))
            if authorized:
                p, p_ref, m = applied, applied.copy(), 0
                if detector is not None:
                    detector.reset()
        estimates[t] = p
    return SkipRun(estimates, ordinary, statistic, events)
