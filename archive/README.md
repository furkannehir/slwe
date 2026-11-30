# Archive: earlier exploratory experiments

These folders keep the **write-ups and small summary tables** of experiments run in the old
`Thesis261118/pearl/experiments` project. Their code, raw outputs and per-run files stay in that
old project (about 14 GB), which is kept unchanged as a backup. Nothing here is run any more.

The experiments that the paper relies on were ported and re-run in `experiments/` with identical
results (see the top-level README).

| Folder | Question | Outcome |
|---|---|---|
| `four_method/` | SLWE vs skipping vs SLWE-ALM vs Hammer–Yazidi on the synthetic benchmark (30 seeds) | Skipping +58.5% (clean) / +36.2% (noisy) pooled PRIAE. **Ported** → `experiments/synthetic_benchmark` |
| `slwe_skipping/` | First isolated harness: SLWE vs skipping on PeARL-generated streams | Superseded by `four_method` |
| `hammer_yazidi/` | Implementation of Hammer & Yazidi (2018), Algorithm 2 | Implementation notes; the code stays in `external/pearl` |
| `hasc_realworld/` | Paper setting (w=10, θ=0.025) on HASC, clean and 20% noise | Skipping worse than SLWE on all 18 recordings (mean PRIAE −253%). **Ported** → `experiments/real_data` |
| `emc_realworld/` | Same on CWRU (28 scenarios) and EEG; data preparation following EMC | CWRU −211%, EEG −68% pooled PRIAE. **Ported** → `experiments/real_data`; prepared data → `data/` |
| `oracle_skipping/` | Skips at known change times (CWRU), with and without a reference reset | With a reset at the change, 3 of 4 delays helped (best +0.53% full, +10.3% first-100): timing and reference age matter |
| `partial_skipping/` | Jump only a fraction α of the way | Smaller jumps limit damage and keep early gains, but no α beat SLWE over full real sequences |
| `partial_skipping_parameter_sweep/` | Joint tuning of α, w, θ | Much less damage; still not below SLWE on CWRU overall |
| `hasc_threshold_sensitivity/` | Raise θ for partial skipping on HASC | Higher θ helps with an early-adaptation trade-off; θ=0.10 chosen on development subjects |
| `hasc_post_transition_diagnostics/` | Why skipping loses later in a regime | Continued extrapolation toward short, dependent histories after the early benefit has passed |
| `hasc_long_window_experiment/` | Long window (w=200, θ=0.30) for partial skipping | Removes most late harmful jumps but also the early gain; led to the long-window full skipping in `experiments/heldout_full_skipping` |
| `hellinger_partial_skipping/` | Gate each skip with a Hellinger test on raw observation counts | Negative: worse than ungated partial skipping in all validation pairs. The gate is kept as an option in the core package |
| `trigger_research/` | Statistically normalised trigger (conditional innovation) on HASC | No candidate passed the predeclared guardrails |
| `emc_trigger/` | EMC-style Hellinger drift detector to time skips (CWRU) | Far fewer skips, but did not recover the oracle gains on held-out loads |
| `early_drift_trigger/` | Short-window / accumulator detectors for 10–30-observation detection | Better first-100 error, worse first-500 and full error |
| `adaptive_window_trigger/` | Infer where the change happened and use that as the reference | Locations accurate, but detection too late for a real gain |
| `cwru_probability_trajectory/` | Figures of SLWE and skipping trajectories on one CWRU scenario | Illustration only |

Earlier versions of the estimator scripts (before the PeARL-based work) are in `early_scripts/`.
