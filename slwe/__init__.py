"""SLWE and SLWE skipping: the estimator, the skip rule, detectors, metrics and noise.

Everything here is plain NumPy so it can be used from scripts, tests and the dashboard.

    from slwe import slwe, run_skipping, tv_errors, priae
"""

from .estimators import slwe, slwe_step
from .skipping import SkipEvent, SkipRun, jump_destination, run_skipping
from .detectors import HellingerGate, WindowChange, hellinger, reachable_change
from .metrics import (detection_f1, iae, pooled_priae, priae, random_times, scope_masks, scope_scores,
                      skip_outcomes, tv_errors)

__all__ = [
    "slwe", "slwe_step",
    "SkipEvent", "SkipRun", "jump_destination", "run_skipping",
    "HellingerGate", "WindowChange", "hellinger", "reachable_change",
    "detection_f1", "iae", "pooled_priae", "priae", "random_times", "scope_masks", "scope_scores",
    "skip_outcomes", "tv_errors",
]
