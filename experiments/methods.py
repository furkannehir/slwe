"""The estimators compared in the experiments.

SLWE and SLWE skipping come from this repository. SLWE-ALM and Hammer–Yazidi
are other people's methods and stay outside git, in ``external/``:

    external/pearl/          PeARL repository (provides pearl/hammer_yazidi.py and pearl/tools/stats.py)
    external/slwe_alm/slwe_alm.py

If they are missing, ``available()`` leaves them out and the experiments run
SLWE and skipping only. Set SLWE_EXTERNAL to use another folder.
"""

import ast
import os
import sys
from functools import lru_cache
from pathlib import Path

import numpy as np

from slwe import run_skipping, slwe

EXTERNAL = Path(os.environ.get("SLWE_EXTERNAL", Path(__file__).resolve().parents[1] / "external"))
LABELS = {"slwe": "SLWE", "skipping": "SLWE + skipping", "alm": "SLWE-ALM", "hammer_yazidi": "Hammer–Yazidi"}

PAPER = {
    "slwe": {"lam": 0.99},
    "skipping": {"lam": 0.99, "w": 10, "theta": 0.025},
    "alm": {"learning_rate_explore": 0.05, "learning_rate_exploit": 0.02, "reg_mean_mstd_ws": 10,
            "reg_mean_mstd_sth": 0.005, "deviation_severity_th": 3.291, "deviation_count_th": 1},
    "hammer_yazidi": {"learning_coefficient": 0.99, "alpha": 0.001, "testing_interval": 10, "min_samples": 2,
                      "initialization": "first_observation", "variance_mode": "effective_sample_mean"},
}


def _pearl():
    path = EXTERNAL / "pearl"
    if not (path / "pearl" / "hammer_yazidi.py").exists():
        return False
    if str(path) not in sys.path:
        sys.path.insert(0, str(path))
    return True


@lru_cache(maxsize=1)
def _alm_class():
    """Load SLWE-ALM unchanged, except that its MovingStatistics import points at PeARL's copy."""
    source = EXTERNAL / "slwe_alm" / "slwe_alm.py"
    tree = ast.parse(source.read_text(encoding="utf-8"), filename=str(source))
    for node in tree.body:
        if isinstance(node, ast.ImportFrom) and node.module == "emc.tools.stats":
            node.module = "pearl.tools.stats"
    namespace = {"__name__": "slwe_alm_external", "__file__": str(source)}
    exec(compile(tree, str(source), "exec"), namespace)
    return namespace["SLWE_ALM"]


def available():
    methods = ["slwe", "skipping"]
    if _pearl():
        methods.append("hammer_yazidi")
        if (EXTERNAL / "slwe_alm" / "slwe_alm.py").exists():
            methods.insert(2, "alm")
    return methods


def estimate(method, observations, k, params=None):
    """(n, K) estimates of one method on one stream."""
    p = {**PAPER[method], **(params or {})}
    obs = np.asarray(observations, dtype=np.int64)
    if method == "slwe":
        return slwe(obs, k, p["lam"])
    if method == "skipping":
        return run_skipping(obs, k, p["lam"], p["w"], p["theta"], alpha=p.get("alpha", 1.0)).estimates
    if method == "alm":
        if not _pearl():
            raise RuntimeError("SLWE-ALM needs external/pearl and external/slwe_alm")
        model = _alm_class()(k, **p)
        for x in obs:
            model.process_symbol(int(x))
        return np.asarray(model.estimates[1:])
    if method == "hammer_yazidi":
        if not _pearl():
            raise RuntimeError("Hammer–Yazidi needs external/pearl")
        from pearl.hammer_yazidi import HammerYazidi
        model = HammerYazidi(k, **p)
        for x in obs:
            model.update(int(x))
        return np.asarray(model.estimates)
    raise KeyError(method)
