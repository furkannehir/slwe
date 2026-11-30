# EMC main preprocessing and frozen original skipping evaluation

Run from `C:/workspace/Thesis/pearl` in PowerShell. Outputs are kept in this experiment directory. Prior experiments, estimator sources and the research paper are read-only inputs.

```powershell
python -m venv experiments/emc_realworld/.venv
experiments/emc_realworld/.venv/Scripts/python.exe -m pip install -r experiments/emc_realworld/requirements-lock.txt
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.acquire all
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.prepare all
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.check_preprocessing
experiments/emc_realworld/.venv/Scripts/python.exe -m unittest discover -s experiments/emc_realworld/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -m unittest discover -s experiments/slwe_skipping/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.run freeze
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.run evaluate
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.audit
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.report
```

The acquisition script downloads only the specified official data. A missing file stops acquisition and is recorded with its exact URL; no replacement data are used. Source acquisition uses `git clone --no-checkout` to avoid invalid Windows filenames, then exports unchanged pinned Git objects under safe local names.

Preparation and freeze refuse to overwrite completed outputs. For fresh full reproduction, copy the experiment's source files/config/investigation/requirements to a fresh sibling checkout of PeARL with the same prior experiments and original estimator sources; run the commands there. The local completed freeze includes Python/platform/dependency hashes. Another platform must create its own freeze. Do not claim it verifies the original manifest if dependencies or source paths have changed.

For a repeat estimator evaluation in the present environment, preserve the frozen sources/data and use:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.run evaluate --output experiments/emc_realworld/rerun_01
experiments/emc_realworld/.venv/Scripts/python.exe -m experiments.emc_realworld.audit --output experiments/emc_realworld/rerun_01
```

`report --output` reads another result directory but writes the four top-level reports; use only when intending to regenerate those reports. The raw result scripts and core configurations are hash-frozen. Reporting does not modify estimator outputs.

The final reports include interpretation reviewed after independent numerical verification. The report command regenerates their quantitative base; preserve any reviewed prose when regenerating them.

Files:

- `raw/`: 20 original MATLAB recordings and the UCI ZIP/ARFF; `download_manifest.json` records sources and hashes.
- `upstream/snapshot/`: unchanged main sources and saved CWRU model; `upstream_manifest.json` maps Windows-safe filenames to Git paths.
- `prepared/`: chronological categories, annotations, raw -1 EEG labels, maps/model, CWRU pairs and original sample indices; manifests describe preprocessing.
- `config.json`, `frozen_manifest.json`: parameter and full provenance freeze; `requirements-lock.txt`: exact installed environment.
- `results/per_sequence.csv`: IAE, normalized TV, PRIAE, transition IAE, skip count/rate and EEG scoring sensitivities.
- `results/per_regime.csv`, `results/per_transition.csv`: per-regime errors, events outside initial 100-sample adaptation, bounded pre/post windows, first-event delays and censoring.
- `results/skip_events.csv`: every event with m, statistic, gap and vector diagnostics. JSONs retain full before/reference/predicted vectors.
- `results/dependence.csv`, `dependence_summary.csv`, `trigger_summary.csv`, `cross_dataset_summary.csv`: comparison tables; HASC inputs are read from the previous experiment.
- `results/runs/*.npz`: observations, annotation boundaries, complete estimates, ordinary updates, trigger statistics, errors, masks and empirical targets. Load with `numpy.load(path, allow_pickle=False)`.
- `results/validation.json`, `independent_verification.json`, `artifact_hashes.json`: numerical checks, independent saved-artifact verification and output integrity.

Read `DATASET_PREPARATION.md` before interpreting `CWRU_RESULTS.md`, `EEG_RESULTS.md` and `CROSS_DATASET_COMPARISON.md`. The target is an offline empirical marginal distribution, not a known generating distribution or classification label. No target is passed to either estimator.
