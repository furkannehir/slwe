"""Core package: equivalence with the original implementation and basic properties."""
import sys
from pathlib import Path

import numpy as np
import pytest

sys.path.insert(0, str(Path(__file__).parent / "fixtures"))
from cases import CASES, stream  # noqa: E402

from slwe import (detection_f1, hellinger, iae, priae, random_times, run_skipping, scope_masks,  # noqa: E402
                  skip_outcomes, slwe)
from slwe.noise import categorical_noise, categorical_theory  # noqa: E402

LEGACY = np.load(Path(__file__).parent / "fixtures" / "legacy_skipping.npz")


@pytest.mark.parametrize("name", list(CASES))
def test_matches_original_implementation(name):
    seed, k, lam, kind, p = CASES[name]
    obs = stream(seed, k)
    if kind == "slwe":
        est, events = slwe(obs, k, lam), np.array([], int)
    else:
        gate = (p["h"], p["tau"]) if kind == "gated" else None
        run = run_skipping(obs, k, lam, p["w"], p["theta"], alpha=p.get("alpha", 1.0), gate=gate)
        est, events = run.estimates, np.array([e.t for e in run.events], int)
        if kind == "gated":
            assert np.array_equal([e.authorized for e in run.events], LEGACY[f"{name}_authorized"])
    np.testing.assert_allclose(est[::7], LEGACY[f"{name}_estimates"], rtol=0, atol=1e-12)
    if kind != "slwe":
        assert np.array_equal(events, LEGACY[f"{name}_events"])


def test_estimates_stay_probabilities():
    obs = stream(7, 5)
    for alpha in (1.0, .3):
        e = run_skipping(obs, 5, .99, 40, .1, alpha=alpha).estimates
        assert np.allclose(e.sum(1), 1, atol=1e-10) and e.min() > -1e-10


def test_alpha_zero_is_slwe():
    obs = stream(8, 4)
    assert np.array_equal(run_skipping(obs, 4, .99, 40, .1, alpha=0).estimates, slwe(obs, 4, .99))


def test_full_skip_moves_toward_new_category():
    # After a change from category 0 to category 1, a skip puts more weight on 1 than SLWE has.
    obs = np.r_[np.zeros(300, int), np.ones(200, int)]
    run = run_skipping(obs, 3, .99, 20, .05)
    after = [e for e in run.events if e.t >= 300 and e.executed]
    assert after
    assert all(e.p_after[1] > e.p_before[1] for e in after)


def test_forced_times():
    obs = stream(9, 4)
    run = run_skipping(obs, 4, .99, skip_at=[500, 1500])
    assert run.skip_times.tolist() == [500, 1500]


def test_random_times_spacing():
    t = random_times(5000, 20, 120, np.random.default_rng(0))
    assert len(t) == 20 and t[0] >= 119 and np.all(np.diff(t) >= 120) and t[-1] < 5000


def test_metrics():
    ref = np.array([[1., 0.], [0., 1.]])
    est = np.array([[.5, .5], [0., 1.]])
    assert iae(ref, est) == .5
    assert priae(2., 1.) == 50. and priae(0., 1.) is None
    masks = scope_masks(np.ones(1000, bool), [(400, 1000)])
    assert masks["first100"].sum() == 100 and masks["outside500"].sum() == 500


def test_skip_outcomes_counts_every_executed_skip():
    obs = stream(10, 4)
    ref = np.tile(np.full(4, .25), (len(obs), 1))
    run = run_skipping(obs, 4, .99, 40, .1)
    counts = skip_outcomes(ref, run, np.ones(len(obs), bool))
    assert sum(counts.values()) == len(run.skip_times)


def test_detection_f1():
    r = detection_f1([510, 700, 1250, 3000], [600, 1200, 2000], tolerance=200, ignore_before=500)
    # 700 detects 600, 1250 detects 1200; 510 and 3000 are false alarms; 2000 is missed.
    assert (r["matched"], r["skips"], r["changes"]) == (2, 4, 3)
    assert r["F1"] == pytest.approx(2 * 2 / 7)


def test_hellinger():
    assert hellinger([1, 0], [1, 0]) == 0 and hellinger([1, 0], [0, 1]) == 1


def test_categorical_noise_matches_theory():
    rng = np.random.default_rng(0)
    obs = np.zeros(200_000, int)
    noisy, flags = categorical_noise(obs, 4, .3, rng)
    observed = np.bincount(noisy, minlength=4) / len(noisy)
    assert np.allclose(observed, categorical_theory([1, 0, 0, 0], .3, 4)["observed"], atol=.005)
    assert np.all(noisy[flags] != 0)
