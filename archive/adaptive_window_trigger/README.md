# Adaptive categorical windows for SLWE skipping

Read [METHOD.md](METHOD.md), [OPTIMIZATION_RESULTS.md](OPTIMIZATION_RESULTS.md), and [EVALUATION_RESULTS.md](EVALUATION_RESULTS.md). The new experiment changes reference/skip timing only. All preceding outputs and manuscript files are preserved.

Run from the `pearl` project directory using the existing EMC Python environment:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -m unittest discover -s experiments/adaptive_window_trigger/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.run freeze
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.run development
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.audit development
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.run select
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.run evaluation
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.audit evaluation
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.report
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.run verify
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.adaptive_window_trigger.validate_outputs
```

Core code, tests, grid, objective and earlier sources are frozen before development. Selection requires its independent audit and freezes hashed development artifacts while evaluation is absent. Estimation stages refuse to overwrite completed/partial outputs. Use a separate checkout/copy with this new directory's generated stage folders/manifests absent to reproduce afresh; retain prepared CWRU data and prior frozen experiments.

Development evaluates all32 settings at d20/50. Evaluation retains both selected and anchor settings, both delays, the predeclared fixed-window baseline, original baselines, previous Hellinger results and five count/age-matched random controls per selected/fixed setting. No best delay is silently selected. CSVs include per-sequence/transition/regime errors, detections, historical resets, skips, detector checks, window lengths, reference timing and probability diagnostics. JSONs retain full event/reference vectors. Development NPZs retain error trajectories; evaluation additionally retains full trajectories for the core methods. Independent audits reconstruct all probability trajectories from the observations and recorded jumps, including random controls.

Reference age is not the configured additional delay. `reference_start=r` is before x[r], `reference_index=r-1` names the stored snapshot, `detection_index=t` is after x[t], and actual skip m is `skip_t-r+1`. `post_detection_observations` records the actual waiting time, including any minimum-evidence extension. Online APIs receive observations/check packets only. Offline scores never enter online decisions.

No new dependencies are required. The reference literature is linked in METHOD.md; this is an ADWIN-inspired categorical block test, not a claim to reproduce ADWIN2 or to obtain its guarantees under autocorrelation. Numerical roundoff is logged without probability clipping/renormalization. Artifacts and source hashes support preservation and reproducibility.

`comparison_summary.csv`, `by_load.csv`, and `by_condition.csv` retain all core methods. `reference_skip_timing.csv` and `reference_timing_summary.csv` distinguish inferred reference, detection, actual wait, m and extrapolation gain. `matched_control_comparison.csv` includes all five-control ranges. `error_partition.csv` and `skip_effects_by_phase.csv` distinguish transition and later effects. Autocorrelation and stationary-dependence diagnostics are offline only. Error graphs include an enlarged difference-from-SLWE view because adaptive effects are small.

The final validator checks the selection objective/tie rule, chronology, all frozen inputs/sources, prior artifact chain, manuscript hashes, pooled tables, plotted-curve integrals, local links and graph files. It writes `final_verification.json` without rerunning or changing estimation. The independent audit sources and report source have their own hashes; those reporting helpers cannot change the frozen decisions.
