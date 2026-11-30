"""Change detectors that decide when SLWE skips.

WindowChange - the original skipping detector
    Keeps the last w estimates and computes

        C_t = max_j | p_{t,j} - p_{t-w+1,j} |

    (the largest change of any category probability across the window, which
    spans w - 1 updates). A skip is proposed when the window is full and C_t >= θ.
    After a skip the window is emptied, so the jump itself is never taken as
    evidence for another skip.

HellingerGate - optional second check on the raw observations
    Counts the categories in two adjacent blocks of h observations (older and
    recent) and computes the Hellinger distance between the two frequency
    vectors. A proposed skip is allowed only when both blocks are full and
    H >= τ. A rejected proposal leaves the estimator untouched.
"""

from collections import deque
from math import expm1, log

import numpy as np


def reachable_change(lam, w):
    """Largest C_t the window can produce: 1 - λ^(w-1) (a run of one category)."""
    return -expm1((w - 1) * log(lam)) if lam > 0 else 1.0


class WindowChange:
    """C_t over the last w post-update estimates."""

    def __init__(self, w):
        if not isinstance(w, (int, np.integer)) or w < 2:
            raise ValueError("window w must be an integer >= 2")
        self.w = int(w)
        self.history = deque(maxlen=self.w)

    def update(self, p):
        """Add the newest estimate; return C_t, or None while the window fills."""
        self.history.append(p.copy())
        if len(self.history) < self.w:
            return None
        return float(np.max(np.abs(p - self.history[0])))

    def reset(self):
        self.history.clear()


def hellinger(p, q):
    """H(p, q) = sqrt(½ Σ (√p_j − √q_j)²), in [0, 1]."""
    p = np.asarray(p, float)
    q = np.asarray(q, float)
    if p.shape != q.shape or p.ndim != 1 or not len(p):
        raise ValueError("equal nonempty probability vectors required")
    if (not np.isfinite(p).all() or not np.isfinite(q).all() or np.any(p < 0) or np.any(q < 0)
            or abs(p.sum() - 1) > 1e-12 or abs(q.sum() - 1) > 1e-12):
        raise ValueError("inputs must be normalized probability distributions")
    raw = float(np.sqrt(.5 * np.sum((np.sqrt(p) - np.sqrt(q)) ** 2)))
    return min(1., max(0., raw))


class HellingerGate:
    """Hellinger distance between the last two blocks of h observations."""

    def __init__(self, k, h, tau):
        if not isinstance(h, (int, np.integer)) or h < 1:
            raise ValueError("block size h must be a positive integer")
        if not 0 <= tau <= 1:
            raise ValueError("τ must be in [0, 1]")
        self.k, self.h, self.tau = int(k), int(h), float(tau)
        self.symbols = deque()
        self.older = np.zeros(self.k, int)
        self.recent = np.zeros(self.k, int)
        self.seen = 0

    def observe(self, x):
        h = self.h
        if len(self.symbols) == 2 * h:
            self.older[self.symbols.popleft()] -= 1
        if len(self.symbols) >= h:
            moving = self.symbols[-h]
            self.recent[moving] -= 1
            self.older[moving] += 1
        self.symbols.append(int(x))
        self.recent[x] += 1
        self.seen += 1

    @property
    def available(self):
        return self.seen >= 2 * self.h

    def distance(self):
        if not self.available:
            return None
        return hellinger(self.older / self.h, self.recent / self.h)

    def decide(self):
        """Return (authorized, H, reason)."""
        d = self.distance()
        if d is None:
            return False, None, "insufficient_observations"
        if d >= self.tau:
            return True, d, "H_at_or_above_tau"
        return False, d, "H_below_tau"
