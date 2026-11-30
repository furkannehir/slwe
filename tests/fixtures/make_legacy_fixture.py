"""Regenerate legacy_skipping.npz from the original implementation.

The fixture holds outputs of the code used for the earlier experiments
(pearl/skipping.py, pearl/partial_skipping.py and the Hellinger gate in
experiments/hellinger_partial_skipping/online.py of the old Thesis261118
project). tests/test_core.py checks that the new package reproduces them.

    LEGACY=~/workspace/Thesis261118/pearl python tests/fixtures/make_legacy_fixture.py
"""
import os
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, os.path.expanduser(os.environ["LEGACY"]))
from pearl.estimator import SLWE  # noqa: E402
from pearl.partial_skipping import PartialSLWESkipping  # noqa: E402
from pearl.skipping import SLWESkipping  # noqa: E402
from experiments.hellinger_partial_skipping.online import HellingerGatedPartialSkipping  # noqa: E402

from cases import CASES, stream  # noqa: E402


def run(model, obs):
    for x in obs:
        model.update_estimate(int(x))
    return np.asarray(model.estimates[1:])


out = {}
for name, (seed, k, lam, kind, params) in CASES.items():
    obs = stream(seed, k)
    if kind == "slwe":
        model = SLWE(k, lam)
    elif kind == "full":
        model = SLWESkipping(k, lam, params["w"], params["theta"])
    elif kind == "partial":
        model = PartialSLWESkipping(k, lam, params["w"], params["theta"], alpha=params["alpha"])
    else:
        model = HellingerGatedPartialSkipping(k, lam, params["w"], params["theta"], alpha=params["alpha"],
                                              H_window=params["h"], tau=params["tau"])
    out[f"{name}_estimates"] = run(model, obs)[::7]  # every 7th row keeps the file small
    events = getattr(model, "candidate_events", None) or getattr(model, "skip_events", [])
    out[f"{name}_events"] = np.array([e["t"] for e in events], dtype=int)
    if kind == "gated":
        out[f"{name}_authorized"] = np.array([e["authorized"] for e in events], dtype=bool)
np.savez_compressed(Path(__file__).with_name("legacy_skipping.npz"), **out)
print("wrote", len(out), "arrays")
