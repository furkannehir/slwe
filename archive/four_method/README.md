# Frozen four-method comparison

Paired comparison of conventional SLWE, SLWE + Skipping, SLWE-ALM and the
previously validated Hammer–Yazidi manuscript implementation. PeARL is excluded.
See [FROZEN_CONFIGURATION.md](FROZEN_CONFIGURATION.md) for parameter provenance,
the predefined 30 seeds, noise semantics, and implementation limitations.

## Reproduce

From `C:\workspace\Thesis\pearl`, using the existing virtual environment:

```powershell
.\.venv\Scripts\python.exe -m pip install -r experiments/hammer_yazidi/requirements.txt
.\.venv\Scripts\python.exe -m unittest discover -s experiments/slwe_skipping/tests -v
.\.venv\Scripts\python.exe -m unittest discover -s experiments/hammer_yazidi/tests -v
.\.venv\Scripts\python.exe -m unittest discover -s experiments/four_method/tests -v
.\.venv\Scripts\python.exe -m experiments.four_method.run freeze
.\.venv\Scripts\python.exe -m experiments.four_method.run evaluate
```

The freeze stage **does not generate or process evaluation data**. It snapshots
configuration, code hashes and package versions before the evaluation stage. The
evaluation stage refuses changed configuration/code/environment and refuses an
existing output directory. The original `frozen_manifest.json` is retained. On
this completed workspace, rerun the same evaluation with a fresh `--output` path;
do not repeat the default freeze command over the existing manifest.

On a different checkout/path/environment, create a separate manifest explicitly:

```powershell
.\.venv\Scripts\python.exe -m experiments.four_method.run freeze --manifest experiments/four_method/reproduction_freeze.json
.\.venv\Scripts\python.exe -m experiments.four_method.run evaluate --manifest experiments/four_method/reproduction_freeze.json --output test/systematic_tests/multinomial/batch_output/four_method/reproduction
```

`slwe_alm.py` must remain at the parent Thesis root. The adapter substitutes only
its unavailable `emc.tools.stats` import, using the repository's tested population
moving-statistics helper. No original estimator or generator file is edited.

## Outputs

Default directory:
`test/systematic_tests/multinomial/batch_output/four_method/evaluation/`
(within the existing ignored output tree).

- `REPORT.md`: both primary tables, measured variation, paired differences,
  mechanism-specific diagnostics, cautious interpretation and validation.
- `table_clean.md/.csv`, `table_noisy.md/.csv`: the two requested primary tables.
- `paired_per_seed.csv`, `per_seed.json`: 240 method/scenario/seed rows, including
  IAE, transition IAE, both relative reductions, both paired differences,
  per-change IAE, relevant event diagnostics, validity and consumed-input hashes.
- `summary.json`: mean, sample SD, median, quartiles/IQR, min/max for both IAE
  metrics, both PRIAE metrics and paired differences; paired improvement counts.
- `paired_noise_effects.csv`: 120 within-seed noisy-minus-clean comparisons.
- `runs/{scenario}_{seed}.json`: 60 complete truth/observation/trajectory files,
  actual consumed-observation audits, per-time TV errors, event records, ALM
  coefficients/moments/modes, and HY internal trajectory/tests/effective counts.
- `validation.json`: all 60 per-run validation records, including skipping
  weighted-observation oracles, HY direct-weight statistic checks, ALM update
  checks, input alignment, and probability diagnostics without clipping.
- `frozen_manifest.json`, `execution.json`: configuration/source/environment
  snapshot, freeze/start/finish timestamps and completion status.
- `figures/`: five figures in both PNG and PDF: clean/noisy trajectories,
  clean/noisy IAE distributions, and a two-panel transition-IAE distribution.

All stored estimates are aligned post-observation `(900,3)` arrays. Native T+1
histories are sliced once for SLWE/skipping/ALM; HY already stores T rows.
Statistics use the unchanged skipping metrics module for every method. The noisy
target is always the latent clean distribution; noise replacement labels are
uniform over the other two categories. A 20% nominal flip rate is a declared
design choice, not a fitted parameter. Clean/noisy pairs reuse the clean realization.

ALM decision timestamps are translated from its one-based token counter to
zero-based observation indices. Its `learning_rates` are observation weights used
for the current update; effective coefficient-switch events use that timeline.
Its original stationarity log precedes change detection, so actual post-update
stationarity is also saved. None of this instrumentation changes update order.

JSON preserves exceptional numeric diagnostics using the existing strict serializer.
Raw out-of-bounds flags include floating-point roundoff; tolerance validity is
reported separately. Existing output files are never overwritten by the runner.

See [PREFLIGHT_VALIDATION.md](PREFLIGHT_VALIDATION.md) for checks completed before
the evaluation seeds were processed.
