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

Learning-rate schedule (``lam_slow``). By default the reported estimate is the SLWE
itself. With a schedule, the SLWE above only drives the detector and the jumps, and
the reported estimate q is updated with a falling rate:

    q <- (1 - η) q + η x_t,   η = max(1/n, 1 - λ_slow),   n <- n + 1 every observation

Before the first jump q is the running mean (n starts at 0). At a jump q is set to
the jump destination and n to the number of independent observations the destination
is worth (Proposition 2), capped at what w observations are worth:

    n = min(n_eff(m), n_eff(w)),   n_eff(m) = (1 + λ)(1 - λ^m) / ((1 - λ)(1 + λ^m))

``catch_up`` = c adds a safeguard for changes the detector misses: when
max_i |q_i - p_i| >= c, q is set to the detection SLWE p and n to (1 + λ)/(1 - λ).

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


def effective_count(lam, m):
    """Proposition 2: the jump destination after m updates is worth this many observations."""
    if m is None:
        return (1 + lam) / (1 - lam)
    a = float(np.exp(m * np.log(lam))) if lam > 0 else 0.0
    return (1 + lam) * (1 - a) / ((1 - lam) * (1 + a))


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
    detection: np.ndarray | None = None   # (n, K) detection SLWE when a schedule is used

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
                 initial=None, lam_slow=None, catch_up=None):
    """Run SLWE with skipping over category indices 0..K-1.

    w, theta     window detector (required unless skip_at is given)
    alpha        1 = full skipping, 0 < α < 1 = partial skipping
    gate         optional (h, τ) for the Hellinger gate
    skip_at      fixed skip times replacing the detector (random-timing control)
    lam_slow     learning-rate schedule floor (None = no schedule, the reported estimate is the SLWE)
    catch_up     schedule safeguard threshold (None = off); needs lam_slow
    """
    if lam_slow is not None:
        return _run_scheduled(observations, k, lam, w, theta, alpha=alpha, gate=gate, skip_at=skip_at,
                              initial=initial, lam_slow=lam_slow, catch_up=catch_up)
    if catch_up is not None:
        raise ValueError("catch_up needs lam_slow")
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


def _run_scheduled(observations, k, lam, w, theta, *, alpha, gate, skip_at, initial, lam_slow, catch_up):
    """run_skipping with the learning-rate schedule (see the module docstring)."""
    lam = check_retention(lam)
    if not 0 <= alpha <= 1:
        raise ValueError("α must be in [0, 1]")
    if not lam <= lam_slow < 1:
        raise ValueError("lam_slow must satisfy λ <= λ_slow < 1")
    if skip_at is None and (w is None or theta is None):
        raise ValueError("give w and theta, or skip_at")
    p = uniform(k) if initial is None else np.array(initial, dtype=float)
    q = p.copy()
    obs = np.asarray(observations, dtype=np.int64)
    n_obs = len(obs)
    detector = WindowChange(w) if skip_at is None else None
    forced = None if skip_at is None else {int(t) for t in skip_at}
    hgate = HellingerGate(k, *gate) if gate is not None else None
    floor = 1.0 - lam_slow
    cap = effective_count(lam, w) if w is not None else np.inf

    p_ref, m, count = p.copy(), 0, 0.0
    estimates, ordinary, detection = (np.empty((n_obs, len(p))) for _ in range(3))
    statistic = np.full(n_obs, np.nan)
    events = []
    for t, x in enumerate(obs):
        if hgate is not None:
            hgate.observe(x)
        p = slwe_step(p, x, lam)
        m += 1
        count += 1.0
        eta = max(1.0 / count, floor)
        q = (1.0 - eta) * q
        q[x] += eta
        if catch_up is not None and np.max(np.abs(q - p)) >= catch_up:
            q, count = p.copy(), effective_count(lam, None)
        ordinary[t] = q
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
            target = applied if authorized else q.copy()
            events.append(SkipEvent(t, m, change, q.copy(), full, target.copy(), p_ref.copy(),
                                    authorized, h, reason))
            if authorized:
                count = min(effective_count(lam, m), cap)
                p, q, p_ref, m = applied, applied.copy(), applied.copy(), 0
                if detector is not None:
                    detector.reset()
        estimates[t] = q
        detection[t] = p
    return SkipRun(estimates, ordinary, statistic, events, detection)
