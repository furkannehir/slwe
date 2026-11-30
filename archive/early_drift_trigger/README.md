# Early drift detection for unchanged SLWE skipping

Read [METHOD.md](METHOD.md), [DEVELOPMENT_RESULTS.md](DEVELOPMENT_RESULTS.md) and [EVALUATION_RESULTS.md](EVALUATION_RESULTS.md). This extension preserves all previous experiments and manuscript files.

Run from the `pearl` project directory in the existing EMC environment:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -m unittest discover -s experiments/early_drift_trigger/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.early_drift_trigger.run freeze
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.early_drift_trigger.run development
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.early_drift_trigger.audit development
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.early_drift_trigger.run select
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.early_drift_trigger.run evaluation
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.early_drift_trigger.audit evaluation
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.early_drift_trigger.report
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.early_drift_trigger.validate_outputs
```

Sources, tests,36-point grid, objective and scheduling semantics are frozen before development. Eighteen settings per detector family are evaluated at both target ages, with one selected configuration per family. Selection requires the development audit and occurs while evaluation does not exist. Runs refuse overwriting existing stage outputs. To reproduce afresh, use a separate copy without this extension's generated stage folders and manifests, retaining prepared data and prior experiments.

The age targets20/50 specify the minimum interval **since the inferred reference**, not an extra post-detection delay. `reference_start=r` means the stored snapshot is after x[r-1]. The pre-current-update counter is t-r, and actual skip m is skip_t-r+1. Online decisions use observations only. Offline empirical references/annotations enter scoring/development selection only.

CSVs retain per-sequence/transition/regime results, raw/accepted detections, snapshots/reset metadata, events and validity. NPZs include causal score streams and full per-observation detector states/accumulators, all error trajectories, and core evaluation probability trajectories. JSONs retain event/reference vectors and episode transitions. Load NPZs with `allow_pickle=False`.

Independent audits reconstruct distributions from raw prefix counts, monitor episodes/accumulation, age-based scheduling, pre-update historical restoration, original arithmetic, weighted-histogram identities, probabilities and every reported score. Final validation checks frozen-selection chronology, hashes, tables, plotted integrals and documentation links. No new dependency is needed; reports link the primary references and distinguish these heuristic thresholds from calibrated IID guarantees.

`comparison_summary.csv`, `by_load.csv` and `by_condition.csv` retain each evaluated method. `reference_skip_timing.csv` and `reference_timing_summary.csv` distinguish estimated onset, detection, skip, actual m, waiting and extrapolation gain. `transition_diagnostics.csv` and `timeline_mapping.csv` explain individual misses and map plotted rows to scenarios. `matched_control_comparison.csv` includes all five-control ranges. Phase/error-partition tables separate early gains from later losses. Stationary-stream diagnostics and the copied, hash-identified prior autocorrelation summary are evaluation diagnostics only.
