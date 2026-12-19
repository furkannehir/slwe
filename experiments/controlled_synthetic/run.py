"""Controlled synthetic experiment: change size, serial dependence and noise against S.

Streams over r = 3 categories alternate between a = (1/3 + δ/2, 1/3 - δ/2, 1/3) and
b = (1/3 - δ/2, 1/3 + δ/2, 1/3), REGIME observations each (4 regimes, 3 changes), so that
every change moves the first two probabilities by δ.
Serial dependence comes from a "sticky" source: with probability ρ an observation repeats
the previous one, otherwise it is drawn from the current distribution, so the marginal
distribution is unchanged and the indicator autocorrelation is ρ^h. Observation noise then
replaces each observation with probability ω by one of the other categories.

For this source S = Δ/σ is known in closed form (see snr()), so every condition can be
placed on the S axis of Proposition 3. Methods, all with λ = 0.99:

    oracle      one jump exactly m* = ln2/ln(1/λ) updates after each change, with the
                reference set at the change (the setting of Proposition 3)
    FA-SLWE     FA-SLWE with the learning-rate schedule and the HASC setting
                (experiments/settings.py)
    FA-SLWE (tuned)  (w, θ, λ_slow, catch-up) chosen per condition on separate development
                seeds (TUNE_SEEDS) from the TUNE grid by pooled PRIAE, then applied to the
                evaluation seeds
Results of the earlier version (FA-SLWE without schedule) are kept in results_v1/.

Stages: base (oracle and fixed setting), tune, tuned, summary; without a stage all run.

For the FA-SLWE variants, jump_gain_% compares with the same estimator with the jumps
switched off (same learning-rate schedule), which isolates the contribution of the jumps.

Scores are computed against the distribution that generates the observed (noisy) stream,
(1 - ωr/(r-1)) p + ω/(r-1), which is what Proposition 3 is about; the clean-reference scores
are kept as *_clean. Pooled PRIAE against SLWE (IAE of the TV error, as in the paper), the
same for the squared error, false jumps per 1,000 observations (more than 200 after the last change)
and the share of changes followed by a jump within 200 observations.

    python -m experiments.controlled_synthetic.run
"""

from multiprocessing import Pool
from pathlib import Path

import numpy as np
import pandas as pd

from slwe import run_skipping, slwe

OUT = Path(__file__).resolve().parent / "results"
LAMBDA = 0.99
R = 3
REGIME = 1000
N_REGIMES = 4
SEEDS = range(20)
DELTAS = [0.01, 0.02, 0.03, 0.05, 0.075, 0.1, 0.15, 0.2, 0.3, 0.45, 0.6]
RHOS = [0.0, 0.5, 0.8, 0.9, 0.95]
OMEGAS = [0.0, 0.2, 0.4]
SETTINGS = {"FA-SLWE (HASC setting)": dict(lam=0.99, w=69, theta=0.2, lam_slow=0.995, catch_up=None)}
TUNE_SEEDS = range(100, 105)
TUNE = [dict(lam=LAMBDA, w=w, theta=th, lam_slow=ls, catch_up=cu)
        for w in (35, 69) for th in (0.05, 0.075, 0.1, 0.15, 0.2, 0.3)
        for ls, cu in ((0.995, None), (0.999, 0.1))]
M_STAR = int(round(np.log(0.5) / np.log(LAMBDA)))
TOL = 200


def distributions(delta):
    a = np.full(R, 1 / R); a[0] += delta / 2; a[1] -= delta / 2
    b = np.full(R, 1 / R); b[0] -= delta / 2; b[1] += delta / 2
    return [a if j % 2 == 0 else b for j in range(N_REGIMES)]


def generate(delta, rho, omega, seed):
    rng = np.random.default_rng([seed, int(delta * 1e4), int(rho * 1e4), int(omega * 1e4)])
    dists = distributions(delta)
    n = REGIME * N_REGIMES
    x = np.empty(n, np.int64)
    reference = np.repeat(np.array(dists), REGIME, axis=0)
    prev = rng.choice(R, p=dists[0])
    for t in range(n):
        if t > 0 and rng.random() < rho:
            x[t] = prev
        else:
            x[t] = rng.choice(R, p=reference[t])
        prev = x[t]
    if omega > 0:
        hit = rng.random(n) < omega
        shift = rng.integers(1, R, n)
        x = np.where(hit, (x + shift) % R, x)
    return x, reference


def snr(delta, rho, omega):
    """S = Δ/σ for the observed (noisy, dependent) stream, component 0 at its mean probability 1/r."""
    a = 1 - omega * R / (R - 1)
    p = 1 / R
    p_obs = a * p + omega / (R - 1)
    c = a * a * p * (1 - p) / (p_obs * (1 - p_obs))
    tau = 1 + 2 * c * LAMBDA * rho / (1 - LAMBDA * rho)
    sigma = np.sqrt(tau * p_obs * (1 - p_obs) * (1 - LAMBDA) / (1 + LAMBDA))
    return a * delta / sigma, tau


def oracle(x, changes):
    """SLWE with one jump m* updates after each change, reference at the change."""
    est = np.empty((len(x), R)); p = np.full(R, 1 / R); ref = p.copy(); m = 0
    jump_at = {c + M_STAR - 1: c for c in changes}
    starts = set(changes)
    for t, xt in enumerate(x):
        if t in starts:
            ref, m = p.copy(), 0
        p = LAMBDA * p; p[xt] += 1 - LAMBDA; m += 1
        if t in jump_at:
            p = (p - LAMBDA ** m * ref) / (1 - LAMBDA ** m)
        est[t] = p
    return est


def errors(reference, est):
    d = reference - est
    return 0.5 * np.abs(d).sum(1).sum(), (d ** 2).sum(1).sum()


def _job(args):
    delta, rho, omega, seed = args
    x, clean_ref = generate(delta, rho, omega, seed)
    reference = (1 - omega * R / (R - 1)) * clean_ref + omega / (R - 1)
    changes = [REGIME * j for j in range(1, N_REGIMES)]
    est_slwe = slwe(x, R, LAMBDA)
    base_abs, base_sq = errors(reference, est_slwe)
    base_clean = errors(clean_ref, est_slwe)[0]
    rows = []
    est = oracle(x, changes)
    o_abs, o_sq = errors(reference, est)
    rows.append(dict(method="oracle jump", IAE=o_abs, ISE=o_sq, IAE_clean=errors(clean_ref, est)[0],
                     jumps=len(changes), false=0, detected=len(changes)))
    for name, cfg in SETTINGS.items():
        run = run_skipping(x, R, **cfg)
        a, s = errors(reference, run.estimates)
        nojump = errors(reference, run_skipping(x, R, **{**cfg, "theta": 2.0}).estimates)[0]
        times = np.asarray(run.skip_times)
        after = [any((times >= c) & (times < c + TOL)) for c in changes]
        near = np.zeros(len(times), bool)
        for c in changes:
            near |= (times >= c) & (times < c + TOL)
        rows.append(dict(method=name, IAE=a, ISE=s, IAE_nojump=nojump, IAE_clean=errors(clean_ref, run.estimates)[0],
                         jumps=len(times), false=int((~near).sum()),
                         detected=int(sum(after))))
    S, tau = snr(delta, rho, omega)
    for r in rows:
        r.update(delta=delta, rho=rho, omega=omega, seed=seed, S=S, tau=tau, IAE_SLWE=base_abs, ISE_SLWE=base_sq, IAE_SLWE_clean=base_clean,
                 n=len(x), changes=len(changes))
    return rows


def _tune_job(args):
    delta, rho, omega, seed = args
    x, clean_ref = generate(delta, rho, omega, seed)
    reference = (1 - omega * R / (R - 1)) * clean_ref + omega / (R - 1)
    base = errors(reference, slwe(x, R, LAMBDA))[0]
    return [dict(delta=delta, rho=rho, omega=omega, seed=seed, config=i, IAE_SLWE=base,
                 IAE=errors(reference, run_skipping(x, R, **cfg).estimates)[0])
            for i, cfg in enumerate(TUNE)]


def _tuned_job(args):
    delta, rho, omega, seed, i = args
    cfg = TUNE[i]
    x, clean_ref = generate(delta, rho, omega, seed)
    reference = (1 - omega * R / (R - 1)) * clean_ref + omega / (R - 1)
    changes = [REGIME * j for j in range(1, N_REGIMES)]
    est_slwe = slwe(x, R, LAMBDA)
    base_abs, base_sq = errors(reference, est_slwe)
    run = run_skipping(x, R, **cfg)
    a, sq = errors(reference, run.estimates)
    nojump = errors(reference, run_skipping(x, R, **{**cfg, "theta": 2.0}).estimates)[0]
    times = np.asarray(run.skip_times)
    near = np.zeros(len(times), bool)
    for c in changes:
        near |= (times >= c) & (times < c + TOL)
    S, tau = snr(delta, rho, omega)
    return dict(method="FA-SLWE (tuned)", IAE=a, ISE=sq, IAE_nojump=nojump, IAE_clean=errors(clean_ref, run.estimates)[0],
                jumps=len(times), false=int((~near).sum()),
                detected=int(sum(any((times >= c) & (times < c + TOL)) for c in changes)),
                delta=delta, rho=rho, omega=omega, seed=seed, S=S, tau=tau, IAE_SLWE=base_abs, ISE_SLWE=base_sq,
                IAE_SLWE_clean=errors(clean_ref, est_slwe)[0], n=len(x), changes=len(changes), config=i)


def summarize(runs):
    g = runs.groupby(["method", "delta", "rho", "omega"])
    summary = g.apply(lambda d: pd.Series({
        "S": d.S.iloc[0], "tau": d.tau.iloc[0],
        "PRIAE_%": 100 * (d.IAE_SLWE.sum() - d.IAE.sum()) / d.IAE_SLWE.sum(),
        "PRISE_%": 100 * (d.ISE_SLWE.sum() - d.ISE.sum()) / d.ISE_SLWE.sum(),
        "PRIAE_clean_%": 100 * (d.IAE_SLWE_clean.sum() - d.IAE_clean.sum()) / d.IAE_SLWE_clean.sum(),
        "jump_gain_%": (100 * (d.IAE_nojump.sum() - d.IAE.sum()) / d.IAE_nojump.sum()
                        if d.IAE_nojump.notna().all() else np.nan),
        "false_per_1000": 1000 * d.false.sum() / d.n.sum(),
        "detected_%": 100 * d.detected.sum() / d.changes.sum(),
        "improved": int((d.IAE < d.IAE_SLWE).sum()), "sequences": len(d)}), include_groups=False).reset_index()
    summary.to_csv(OUT / "summary.csv", index=False)
    return summary


def main(stage="all"):
    OUT.mkdir(parents=True, exist_ok=True)
    with Pool() as pool:
        if stage in ("base", "all"):
            jobs = [(d, r, o, s) for d in DELTAS for r in RHOS for o in OMEGAS for s in SEEDS]
            pd.DataFrame([row for chunk in pool.map(_job, jobs, chunksize=8) for row in chunk]).to_csv(
                OUT / "runs_base.csv", index=False)
        if stage in ("tune", "all"):
            tune_jobs = [(d, r, o, s) for d in DELTAS for r in RHOS for o in OMEGAS for s in TUNE_SEEDS]
            pd.DataFrame([row for chunk in pool.map(_tune_job, tune_jobs, chunksize=4) for row in chunk]).to_csv(
                OUT / "tuning.csv", index=False)
        if stage in ("tuned", "all"):
            tune = pd.read_csv(OUT / "tuning.csv")
            pooled = (tune.groupby(["delta", "rho", "omega", "config"])
                      .apply(lambda d: (d.IAE_SLWE.sum() - d.IAE.sum()) / d.IAE_SLWE.sum(), include_groups=False)
                      .rename("priae").reset_index())
            best = pooled.loc[pooled.groupby(["delta", "rho", "omega"]).priae.idxmax()]
            jobs = [(b.delta, b.rho, b.omega, s, int(b.config)) for b in best.itertuples() for s in SEEDS]
            pd.DataFrame(pool.map(_tuned_job, jobs, chunksize=8)).to_csv(OUT / "runs_tuned.csv", index=False)
    if stage in ("summary", "all"):
        runs = pd.concat([pd.read_csv(OUT / "runs_base.csv"), pd.read_csv(OUT / "runs_tuned.csv")], ignore_index=True)
        runs.to_csv(OUT / "runs.csv", index=False)
        print(summarize(runs).to_string(index=False))


if __name__ == "__main__":
    import sys
    main(sys.argv[1] if len(sys.argv) > 1 else "all")
