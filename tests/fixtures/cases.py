"""Streams and settings shared by the legacy fixture and the tests."""
import numpy as np


def stream(seed, k, n=3000):
    """Piecewise-stationary categories: random regimes of 150-900 observations."""
    rng = np.random.default_rng(seed)
    out = []
    while len(out) < n:
        p = rng.dirichlet(np.ones(k) * .4)
        out += list(rng.choice(k, rng.integers(150, 900), p=p))
    return np.array(out[:n])


CASES = {
    "slwe": (1, 4, .99, "slwe", {}),
    "full_paper": (2, 3, .99, "full", {"w": 10, "theta": .025}),
    "full_long": (3, 6, .99, "full", {"w": 120, "theta": .25}),
    "full_fast": (4, 5, .95, "full", {"w": 40, "theta": .1}),
    "partial": (5, 5, .99, "partial", {"w": 40, "theta": .1, "alpha": .25}),
    "gated": (6, 4, .99, "gated", {"w": 40, "theta": .1, "alpha": .25, "h": 20, "tau": .1}),
}
