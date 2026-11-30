# EMC-inspired online skipping experiment

This directory preserves all prior experiments and uses the existing 27-category CWRU sequences unchanged. The Hellinger detector monitors a separate ordinary SLWE. A drift entry refreshes the tracking reference after the current observation and schedules one unchanged skip after the next 20 or 50 observations.

Read [DETECTOR_IMPLEMENTATION.md](DETECTOR_IMPLEMENTATION.md) for exact mathematics, timing, pending-event/re-arming behavior, the 15-setting grid and source differences. Development is restricted to 0/1 HP; one shared detector configuration is frozen before evaluation on 2/3 HP. All outcomes remain exploratory because recordings are reused and the reserved loads appeared in earlier oracle analyses.

Run from `C:/workspace/Thesis/pearl` using the existing EMC environment:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -m unittest discover -s experiments/emc_trigger/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_trigger.run freeze
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_trigger.run development
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_trigger.audit development
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_trigger.run select
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_trigger.run evaluation
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_trigger.audit evaluation
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_trigger.report
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_trigger.run verify
```

Each estimation stage refuses to overwrite completed outputs. To repeat the entire campaign, use a fresh copy of the experiment source in a fresh checkout containing the same frozen earlier artifacts. A different environment must create its own freeze; the dependencies are in the previous EMC requirements-lock.txt. No dependency installation, preprocessing or manuscript modification is performed by this experiment.

`frozen_manifest.json` covers the decision-making/scoring source, grid, selection rule, tests, environment and previous manifests. `selected_config.json` records the development-only choice and hashes every development artifact before reserved-load evaluation. Audit and report scripts record their own hashes separately; they do not change online decisions or selection. Reporting writes only the new reports and new summary/graph artifacts.

Outputs are under `development/` and `evaluation/`:

- `per_sequence.csv`, `per_transition.csv`, `per_regime.csv`: IAE, PRIAE, load/condition identity, bounded transition windows, detection timing/misses and skip counts.
- `detections.csv`, `skip_events.csv`: raw versus accepted detections, busy suppressions, actual skip indices, signed distances to true changes and immediate jump errors.
- `state_checks.csv`, `state_transitions.csv`: every periodic Hellinger comparison and state transition.
- `runs/*.npz`: tracking trajectories, shared ordinary monitor, inputs, empirical targets and errors. Load with `numpy.load(path, allow_pickle=False)`.
- `runs/*.json`: full skip/reference vectors, non-jumping refreshes, re-arm records, censored pending events, monitoring checks and online-input audits.
- `independent_verification.json`, `probability_validation.csv`: separate saved-artifact reconstruction of state, timing, recurrence, skip arithmetic and offline metrics.
- Development `selection_grid.csv`: all detector settings and the four equally weighted load/delay objective cells.
- Evaluation random controls are labeled `random_control`; their completed skip counts match each online delay/sequence. They are offline diagnostics, not deployable methods.

The final [DEVELOPMENT_RESULTS.md](DEVELOPMENT_RESULTS.md) and [EVALUATION_RESULTS.md](EVALUATION_RESULTS.md) report all settings, reserved outcomes, oracle context, load/condition summaries, error curves and limitations. Previous oracle scores are contextual and do not count as online competitors.
