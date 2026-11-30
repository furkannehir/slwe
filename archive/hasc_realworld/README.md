# HASC real-world four-method evaluation

Run from the PeARL repository root using its virtual environment:

```powershell
.venv/Scripts/python.exe -m experiments.hasc_realworld.audit
.venv/Scripts/python.exe -m unittest discover -s experiments/hasc_realworld/tests -v
.venv/Scripts/python.exe -m experiments.hasc_realworld.run freeze
.venv/Scripts/python.exe -m experiments.hasc_realworld.run evaluate
./experiments/hasc_realworld/verify_outputs.ps1
```

Read DATASET_AUDIT.md and SOURCE_AUDIT.md before interpreting REPORT.md. The experiment executes four existing estimators: SLWE, SLWE + Skipping, SLWE-ALM and Hammer-Yazidi. It does not evaluate PeARL.

`config.json` is fixed before evaluation. `frozen_manifest.json` records source/data hashes, dependencies and timestamp; evaluate verifies the freeze before and after. Completed per-sequence runs can be resumed after interruption under the same manifest. Use a different `--output` directory for an independent rerun. Never overwrite the frozen configuration to tune on HASC outcomes.

Outputs include primary tables, raw per-sequence/per-transition/per-subject CSVs, probability and recurrence validation, annotated segment references and transitions, model events, all estimator trajectories, and PNG/PDF figures. NPZ files can be read with `numpy.load(..., allow_pickle=False)`; JSON files describe their fields. Unannotated reference/error entries are NaN in NPZ and are explicitly excluded by `score_mask`; no invalid reference is scored. Events use zero-based full-stream sample indices and include original timestamps. See REPORT.md for interpretation and limitations.

The primary transition columns describe the pooled individual windows. `tables/*_sequence_level_transition.*` additionally reports mean and SD across the 18 sequence totals and across the 18 sequence means. These supplemental tables and the independent artifact check are produced by `verify_outputs.ps1`, which must be rerun after `run report`. The verifier does not rerun or modify estimators. It was added after evaluation and has its own hash in `artifact_verification.json`; the original frozen Python sources remain unchanged.

`requirements.txt` pins the principal dependencies used by the completed run. `frozen_manifest.json` also records the Python version. Raw diagnostics and trajectories occupy approximately 260 MB. No installation or evaluation step needs to modify original data or estimator source files.
