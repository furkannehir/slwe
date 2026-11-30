# SLWE trigger research

This isolated study changes **when** skipping fires, never its extrapolation, ordinary update, reference, counter or post-skip resets. All previous experiment outputs and baseline implementations remain unchanged and are checked against `protected_manifest.json`.

Read `TRIGGER_DIAGNOSIS.md`, `THEORETICAL_DERIVATION.md`, `STATIONARY_CALIBRATION.md`, `DEVELOPMENT_RESULTS.md`, `FROZEN_CONFIGURATION.md`, then `HELDOUT_REPORT.md`. `ADAPTIVE_THRESHOLD_PROPOSAL.md` is a future design based only on development evidence, not an implemented adaptive variant.

From the PeARL root, the completed workflow is:

```powershell
.venv/Scripts/python.exe -m experiments.trigger_research.diagnose
.venv/Scripts/python.exe -m unittest discover -s experiments/trigger_research/tests -v
.venv/Scripts/python.exe -m experiments.trigger_research.calibrate
.venv/Scripts/python.exe -m experiments.trigger_research.study develop
.venv/Scripts/python.exe -m experiments.trigger_research.study freeze
.venv/Scripts/python.exe -m experiments.trigger_research.study heldout
.venv/Scripts/python.exe -m experiments.trigger_research.verify
```

Development, calibration, freeze and held-out commands intentionally refuse to overwrite their recorded experiment. The verification command is read-only except for new research validation/checksum artifacts and can be rerun. Do not delete the single-execution markers to tune against held-out outcomes. A new study needs a separate directory and a new evaluation cohort, or must be explicitly labeled exploratory.

## Implementation

`triggers.py` supports `fixed_absolute` and `normalized_statistical`. The latter has the requested `stationary_delta` ablation and a `conditional_innovation` correction for post-skip transient state. The original update method is read from `pearl/skipping.py`; exactly the dispatch to the ordinary update and the trigger predicate are substituted. The entire original extrapolation/reset suffix is byte-identical and its hash is recorded. Tests require exact fixed-strategy trajectory/event equivalence and identical predictions when decisions are forced equal.

Normalized probabilities use only past category counts snapshotted at the oldest lookback estimate. All strategies retain the same h=w-1 convention. See the derivation for finite-age variance, initialization/post-skip bias, numerical floors, normal-approximation limitations and the selection rule.

## Data, units and provenance

- Development subjects: person101-person103 (7 sequences). Evaluation: person104-person107 (11 sequences). Selection is by sorted IDs, not performance.
- This is a held-out **calibration** split. Prior baseline analysis and Stage 1 diagnosis covered all seven people. It is not an untouched confirmatory sample.
- Saved HASC streams, fitted representations, labels, references and continuous-noise realizations are reused exactly. Full-clean-sequence BKMeans is transductive; it uses future unlabeled evaluation observations. Trigger execution itself is causal.
- IAE is the sum of 0.5*L1 error over labeled observations, using empirical reference distributions. Transition IAE sums the prior bounded 100-sample windows. All full-stream inputs are processed, including the same 40 unannotated observations excluded from scoring.
- Per-subject summaries and paired uncertainty avoid treating sequences or transitions as independent subjects. One noise draw per sequence remains a limitation.
- Synthetic regression uses new seeds 8000-8029, r=3,4,8,16, matched three-regime streams, and separate clean/noisy scenarios. Synthetic categorical corruption is not used for HASC.

`diagnosis/` contains baseline event/segment/block statistics. `calibration/` contains stationary IID rates and Monte Carlo variance verification. `development/`, `heldout/` and `synthetic/` contain trial results and raw NPZ trajectories. NPZ files use numeric arrays only and can be opened with `allow_pickle=False`. Event JSON includes the original extrapolation state and trigger statistics. Missing delays are censored, not zero. PNG/PDF figures are under `figures/`.

`validation.json`, source/environment freezes, data/output hashes and single-execution markers support reproduction and review. No manuscript text is changed and no superiority claim is inferred automatically.

`refresh_presentation.ps1` redraws the development comparison from saved selection metrics and refreshes artifact checksums. It runs no estimators and changes no frozen source or configuration.
