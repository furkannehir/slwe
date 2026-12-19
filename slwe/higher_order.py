"""Order-k (conditional) SLWE and FA-SLWE, as in the paper's higher-order appendix.

Each context c (the preceding k observations) has its own conditional probability vector,
updated only when c is active. FA-SLWE keeps one reference model and one update counter
m_c per context; the trigger is shared and uses the whole conditional model,

    C_t = max over contexts and categories |P_t - P_{t-w+1}|  >= θ,

and at a trigger every context with m_c > 0 jumps by its own factor 1/(1 - λ^{m_c}).
With ``lam_slow`` the reported conditional model follows the learning-rate schedule per
context (see ``skipping``), with the starting trust capped at what the context's updates
inside the current window are worth. For k = 0 this reproduces ``run_skipping``.
"""

import numpy as np

from .skipping import effective_count


def context_index(obs, t, k, r):
    """Index of the context formed by obs[t-k..t-1] (None for t < k)."""
    if t < k:
        return None
    idx = 0
    for j in range(t - k, t):
        idx = idx * r + int(obs[j])
    return idx


def run_conditional(observations, r, k, lam, w=None, theta=None, lam_slow=None, catch_up=None):
    """Returns (estimates, jump_times); estimates has shape (n, r**k, r) — the reported model
    after each observation. w/theta None = plain conditional SLWE."""
    obs = np.asarray(observations, dtype=np.int64)
    n_obs, n_ctx = len(obs), r ** k
    P = np.full((n_ctx, r), 1.0 / r)
    Q = P.copy()
    ref = P.copy()
    m = np.zeros(n_ctx, dtype=np.int64)
    cnt = np.zeros(n_ctx)
    floor = None if lam_slow is None else 1.0 - lam_slow
    skipping = w is not None
    if skipping:
        window = np.empty((w, n_ctx, r))
        wctx = np.full(w, -1, dtype=np.int64)
        filled = head = 0
    out = np.empty((n_obs, n_ctx, r))
    jumps = []
    for t in range(n_obs):
        x = int(obs[t])
        c = context_index(obs, t, k, r)
        if c is not None:
            P[c] *= lam
            P[c, x] += 1.0 - lam
            m[c] += 1
            if floor is not None:
                cnt[c] += 1.0
                eta = max(1.0 / cnt[c], floor)
                Q[c] *= 1.0 - eta
                Q[c, x] += eta
                if catch_up is not None and np.max(np.abs(Q[c] - P[c])) >= catch_up:
                    Q[c] = P[c]
                    cnt[c] = effective_count(lam, None)
        if skipping:
            window[head] = P
            wctx[head] = -1 if c is None else c
            head = (head + 1) % w
            filled = min(filled + 1, w)
            if filled == w:
                oldest = window[head]
                if np.max(np.abs(P - oldest)) >= theta:
                    moved = m > 0
                    a = np.exp(m[moved] * np.log(lam))
                    target = ref[moved] + (P[moved] - ref[moved]) / (1.0 - a)[:, None]
                    P[moved] = target
                    if floor is not None:
                        in_window = np.bincount(wctx[wctx >= 0], minlength=n_ctx)
                        for i, cc in enumerate(np.flatnonzero(moved)):
                            Q[cc] = target[i]
                            cnt[cc] = min(effective_count(lam, int(m[cc])),
                                          effective_count(lam, max(1, int(in_window[cc]))))
                    jumps.append(t)
                    ref = P.copy()
                    m[:] = 0
                    filled = head = 0
                    wctx[:] = -1
        out[t] = Q if floor is not None else P
    return out, jumps
