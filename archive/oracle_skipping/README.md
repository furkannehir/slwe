# Oracle-triggered skipping on CWRU

This experiment reuses EMC-preprocessed categories and empirical references from `../emc_realworld/`. It compares conventional SLWE, unchanged Original Skipping, and two oracle schedules at each of **10, 20, 50 and 100 observations** after a known change. Oracle schedules are offline diagnostic experiments, not online detectors.

At boundary `s`, the first new observation is `x[s]`. The skip fires after `d` new observations, at `s+d-1`. The reset variant sets its reference to its own current estimate and `m=0` immediately before `x[s]`, leaving that estimate untouched. It does not insert the empirical reference as an estimate. The no-reset variant retains its normal reference/counter. Each oracle configuration performs exactly one skip per change and no automatic skips.

The original estimator files are never edited or monkeypatched. `oracle.py` compiles an isolated class from the original source, changing only the return gate and class name; the ordinary update, entire extrapolation body and post-skip behavior are identical. Syntax-tree checks and bit-identical replay tests protect this distinction. `adapter_audit.json` retains the exact generated source.

Run from `C:/workspace/Thesis/pearl` using the existing EMC environment, without installing or changing its dependencies:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -m unittest discover -s experiments/oracle_skipping/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.oracle_skipping.run freeze
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.oracle_skipping.run evaluate
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.oracle_skipping.audit
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.oracle_skipping.report
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.oracle_skipping.run verify
```

`requirements-lock.txt` copies the existing EMC lock for a fresh isolated environment. The completed freeze records Python, platform and all installed packages. Another platform/environment must create its own freeze in a fresh checkout; it cannot claim to match the completed freeze. A fresh checkout also needs the prepared EMC artifacts and unchanged earlier estimator sources.

Freeze and evaluation refuse to overwrite existing outputs. For an independent repeat under the same freeze, run `evaluate --output experiments/oracle_skipping/rerun_01` followed by `audit --output experiments/oracle_skipping/rerun_01`. Reporting accepts the same option and writes this directory's top-level report, so use it deliberately. No step reruns preprocessing or writes into previous experiment directories.

Read [ORACLE_RESULTS.md](ORACLE_RESULTS.md) for all delays, answers to the research questions and the proposed next experiment. Files include:

- The final report contains reviewed interpretation alongside generated tables. `report` regenerates its quantitative base; preserve reviewed prose when regenerating it.
- `config.json`, `frozen_manifest.json`, `adapter_audit.json`: pre-evaluation decisions, provenance and proof of the adapter's restricted changes.
- `results/per_sequence.csv`: all 280 runs; full/100/500/tail IAE and PRIAE, counts and validity.
- `results/per_transition.csv`: 400 method-transition rows, including full-regime errors and post-500 tails.
- `results/skip_events.csv`: immediate before/after errors at the same sample, jump size, m, decay and denominator; original and oracle events are labeled separately.
- `results/summary.csv`, `reference_reset_comparison.csv`, `immediate_skip_summary.csv`: pooled and per-delay comparisons without selecting a delay.
- `results/runs/*.npz`: every trajectory, input sequence, annotation boundary, unchanged empirical reference and TV error array. Load with `numpy.load(path, allow_pickle=False)`.
- `results/runs/*.json`: full event/reference/reset state and input audits. Reset records verify no direct estimate change.
- `results/figures/`: mean and representative transition graphs, all-delay comparisons, PNG and PDF formats. `aligned_transition_errors.csv` retains the plotted mean curves.
- `results/independent_verification.json`, `probability_validation.csv`, `artifact_hashes.json`: saved-artifact checks, strict/tolerant simplex diagnostics and output integrity.

Empirical references are offline scoring targets, not known generating distributions. A 100-observation window includes the skip at delay 100 on its final sample. The 500-observation window includes the first 100; offsets 100–499 are also separately reported. Stable-tail scoring means offsets >=500 within an annotated regime, without assuming physical stationarity. Absolute IAE differences <=1e-9 are numerical ties. The 28 scenarios reuse recordings, so wins, means and graphs are descriptive and are not independent-repetition significance tests.
