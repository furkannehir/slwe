"""Prototype (superseded by slwe.run_skipping(..., lam_slow=..., catch_up=...)): FA-SLWE with a falling learning rate after each jump.

Detection is exactly that of FA-SLWE: a plain SLWE p (learning coefficient λ) with the
window statistic C_t = ||p_t - p_{t-w+1}||_inf >= θ and the jump of Eq. (5), after which
the reference and the window are reset.

The reported estimate q is updated with a falling rate instead of the fixed 1 - λ:

    q <- (1 - η) q + η x_t,   η = max(1 / n, 1 - λ_slow),   n <- n + 1 every step

At a jump, q is set to the jump target (the bias-corrected average of Proposition 1) and n
to the number of independent observations that target is worth (Proposition 2), capped at
what the last w observations are worth, because a trigger means the distribution has changed
within roughly the last window, so older observations need not describe the new regime:

    n = min(n_eff(m), n_eff(w)),   n_eff(m) = (1 + λ)(1 - λ^m) / ((1 - λ)(1 + λ^m))

Before the first jump q is the running mean of all observations (n starts at 0).

Optional catch-up (catch_up = c): if the reported estimate drifts away from the detection
SLWE by max_i |q_i - p_i| >= c (a change the window statistic missed), q is set to p and n to
the number of observations p is worth, (1 + λ)/(1 - λ).
"""

import numpy as np


def n_eff(lam, m):
    a = lam ** m
    return (1 + lam) * (1 - a) / ((1 - lam) * (1 + a))


def run_fa_schedule(observations, k, lam, w, theta, lam_slow, catch_up=None):
    obs = np.asarray(observations, dtype=np.int64)
    n_obs = len(obs)
    p = np.full(k, 1.0 / k)
    q = p.copy()
    ref = p.copy()
    m, n = 0, 0.0
    floor = 1.0 - lam_slow
    window = np.empty((w, k))
    filled, head = 0, 0
    out = np.empty((n_obs, k))
    jumps = []
    for t in range(n_obs):
        x = obs[t]
        p *= lam
        p[x] += 1.0 - lam
        m += 1
        n += 1.0
        eta = max(1.0 / n, floor)
        q *= 1.0 - eta
        q[x] += eta
        if catch_up is not None and np.max(np.abs(q - p)) >= catch_up:
            q = p.copy()
            n = (1 + lam) / (1 - lam)
        window[head] = p
        head = (head + 1) % w
        filled = min(filled + 1, w)
        if filled == w:
            oldest = window[head]          # the slot about to be overwritten is the oldest
            if np.max(np.abs(p - oldest)) >= theta:
                a = lam ** m
                if a < 1.0:
                    target = (p - a * ref) / (1.0 - a)
                    p = target.copy()
                    q = target.copy()
                    n = min(n_eff(lam, m), n_eff(lam, w))
                    jumps.append(t)
                ref = p.copy()
                m = 0
                filled, head = 0, 0
        out[t] = q
    return out, jumps
