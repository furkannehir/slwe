# EMC-inspired Hellinger controller

The unchanged pinned EMC `main` source is at `../emc_realworld/upstream/snapshot/`, commit `c9f3f95597fe27898a68c245884816f79d1495c4`. The Phase 1 analysis remains in [EMC_INVESTIGATION.md](../emc_realworld/EMC_INVESTIGATION.md). Source links: [compare.py](https://github.com/coskunkut/emc/blob/c9f3f95597fe27898a68c245884816f79d1495c4/src/emc/utils/compare.py) and [EMC.py](https://github.com/coskunkut/emc/blob/c9f3f95597fe27898a68c245884816f79d1495c4/src/emc/estimator/EMC.py). The local sources are hash-verified; direct web retrieval was unavailable during implementation.

`online.py` imports the pinned `hellinger_distance` function directly. EMC computes

`H(p,q) = sqrt(0.5 * sum_i (sqrt(p_i) - sqrt(q_i))**2)`.

Its sum is along the final axis; order-zero probability vectors yield a scalar in [0,1]. There is no alternative normalization, squared-distance threshold, clipping, or conversion to Euclidean displacement. Tests also compare the independent identity `H² = 1 - sum(sqrt(p*q))` for valid normalized vectors.

EMC checks when its observation count is a multiple of tau and compares `P_hist[-1]` with `P_hist[-tau]`. Those are **tau-1 updates apart**. Our bounded post-observation history preserves that indexing: checks occur at zero-based indices tau-1, 2*tau-1, etc.; lag defaults to tau-1. An explicit positive `lag_updates` is supported by the detector but is not separately tuned in this experiment.

The monitoring estimate is a separate ordinary SLWE with fixed retention .99 and uniform initialization. It receives each current symbol and is never skipped, reset, accelerated or entropy-regularized. The detector receives only the current monitoring vector and keeps a bounded past buffer. The tracking estimate and its jumps cannot influence the detector. Every monitoring trajectory must be bit-identical to the prior conventional SLWE trajectory on the same symbols.

The two states use the same comparison directions as EMC:

| State | Condition | New state |
| --- | --- | --- |
| steady | H > enter_threshold | drift |
| drift | H <= exit_threshold | steady |
| either | otherwise | unchanged |

The detector starts **steady**, allowing an initial detection after sufficient history. EMC starts non-steady; this is an explicit simplification for the requested steady-to-drift-triggered experiment. There is no startup label or boundary-aware warmup. Initialization detections/skips in the first 500 samples and errors excluding those first 500 samples are reported separately.

EMC CWRU reference values are tau=25, entry delta_s=0.08547947418056387, exit delta_f=0.14920454253171994, with different fast/slow learning coefficients and an order-two tensor. They are documented reference points, not assumed to transfer to marginal .99 SLWE. In particular, EMC's exit threshold is higher than its entry threshold. Our small grid uses intervals 10/25/50, entry thresholds .05/.10/.15 and exit thresholds .025/.05 with exit < entry: 15 settings. That lower exit threshold deliberately requires a quieter check before re-arming. The API supports separate thresholds without imposing their ordering; only this predeclared grid uses conventional hysteresis. No learning-rate switching, mode memory or entropy regularization was copied.

At observation t the order is fixed:

1. Update ordinary monitoring SLWE with x[t].
2. Update the tracking SLWE with x[t], applying a previously scheduled skip if due now.
3. Check Hellinger state if this is a periodic check index.
4. On an armed steady-to-drift entry with no pending skip, set p_ref to the tracking estimate **after x[t]** and m=0. Do not change that estimate.
5. Schedule exactly one skip at t+d. It uses observations x[t+1] through x[t+d], so the event's m must equal d.

The existing `ScheduledSkipping` adapter is reused without alteration. It changes the original threshold gate to a supplied boolean while preserving every arithmetic statement and all post-skip behavior. The ordinary recurrence, extrapolation formula, post-skip reference replacement, m reset and probability-history clearing are unchanged. There is no projection, selective forgetting or alternate skip distance.

A cycle remains disarmed while a skip is pending. If another steady-to-drift entry occurs meanwhile, it is logged as suppressed and does not replace the reference or cancel the pending skip. After a skip, re-arming requires the detector to have returned to steady; if it is currently steady the cycle can re-arm immediately. If it remains drift, it waits for a later return. Raw entries, accepted entries, suppressions, state changes, refreshes, re-arms and actual skip times are all retained. A detection in the final d observations leaves a right-censored pending event; no synthetic observations are appended.

Neither the detector nor online controller accepts true boundaries, condition labels or empirical references. Their public processing input is a symbol stream. True boundaries enter only offline scoring and the explicit development objective. Detection matching uses nonoverlapping true post-100/post-500 windows and reports first-event delays, misses and outside-window counts. Signed distances to the nearest boundary and pre-100 flags are also retained; outside-window events are not automatically verified false positives.

Selection uses only 0/1 HP. One detector setting is selected for both delays by maximizing the mean of four first-500 PRIAE cells: two development loads × two delays, equally weighted. Ties within 1e-9 percentage points prefer fewer accepted detections, then larger entry threshold, larger interval, smaller exit threshold and candidate id. The selected file and development artifacts are frozen before opening the reserved evaluation run on 2/3 HP. Those loads were seen in earlier oracle studies; this is a detector-specific reserved split, not pristine confirmatory data.

Evaluation also includes five predeclared random-timing controls per delay. Each matches the online method's completed skip count per sequence, uses reset-after-detection timing and the same formula, and places events with a reproducible uniform minimum-spacing schedule using only N, count, delay and a fixed seed. These are offline timing ablations, never detector candidates. They assess whether any improvement is specific to detection timing rather than merely fewer jumps. Conventional SLWE remains the zero-skip comparator.
