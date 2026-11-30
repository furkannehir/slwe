# Joint parameter optimization for SLWE partial skipping

Read [PARAMETER_SWEEP_RESULTS.md](PARAMETER_SWEEP_RESULTS.md) for all 36
development configurations and the frozen-candidate exploratory evaluation.
[FINDINGS.md](FINDINGS.md) interprets parameter interactions and limitations.
[DEVELOPMENT_RESULTS.md](DEVELOPMENT_RESULTS.md) was produced before selection.

## What changes

The existing `pearl/partial_skipping.py::PartialSLWESkipping` is used unchanged.
The exact grid is α ∈ {0.05, 0.10, 0.25}, θ ∈ {0.025, 0.05, 0.075, 0.10},
w ∈ {10, 20, 40}; λ remains 0.99. No detector statistic, SLWE recurrence,
extrapolation, history/reference reset, numerical safeguard or online gate is
modified. There are no cooldowns or adaptive thresholds.

The inherited statistic compares the oldest and newest of w post-update
snapshots, so it spans w−1 updates. A trigger applies the original full
destination, attenuated by α; the applied estimate becomes the next reference,
the counter resets to zero and history clears. Every configuration evolves
independently. Changing its estimate can change subsequent triggers.

The maximum possible statistic between such snapshots is 1−λ^(w−1), about
0.08648 for w=10. Thus θ=0.10 with w=10 cannot trigger; these requested grid
cells remain in every table and heatmap. Equality with SLWE through zero jumps
does not demonstrate useful acceleration.

## Data and two-stage protocol

All observations, preprocessing, masks, references, annotations and noise
realizations come from the earlier saved experiments. Nothing is resampled.

- Development: the same 14 CWRU scenarios at 0/1 HP, K=27, with 6,000 symbols
  per recording regime and the original artificial concatenations.
- Exploratory evaluation: 14 CWRU scenarios at 2/3 HP, 18 HASC clean and 18
  HASC noisy recordings, one EEG Eye State sequence, and 30 paired synthetic
  clean/noisy seeds 2000–2029.
- Raw input sources: `experiments/emc_realworld/results/runs/*.npz`,
  `experiments/hasc_realworld/runs/*_clean.npz` / `*_noisy.npz`, their saved
  activity annotations, and
  `test/systematic_tests/multinomial/batch_output/four_method/evaluation/runs/`.
  See `frozen_manifest.json` for exact paths/hashes and each phase's
  `inputs.json` for per-sequence provenance.
- Initialization is the original uniform 1/K with fixed category coordinates.
  The original λ=0.99, θ=0.025, w=10 partial/full configurations and α=0
  controls are checked against prior saved trajectories and reported metrics.

The 36-grid development run includes conventional SLWE, original full
skipping and an α=0 control. The original partial α=0.10, θ=0.025, w=10 control
is already a grid cell, so it is not run twice: 39 distinct methods, including
SLWE. Canonical IDs encode α×100, θ×1000 and w, e.g. `a025_t050_w20`.

`config.json`, the grid, source hashes, input hashes and selection rule were
frozen before the grid. Six validation tests and endpoint preflight passed
before the full sweep. `freeze_history/initial_manifest.json` preserves the
initial pre-sweep source manifest; the final pre-sweep freeze includes a tested
integer conversion for window values loaded from CSV. No parameter or
selection criterion changed in that amendment, and no development grid had
run yet.

## Candidate selection

Selection uses **only pooled primary CWRU development results**. It requires:

1. First-100 PRIAE >=5%, a predeclared operational definition of meaningful
   adaptation, and at least one executed jump.
2. Lower full IAE, lower outside500 IAE excluding initialization, and fewer
   immediately harmful skips than the original partial control.
3. Among eligible configurations, a two-objective Pareto frontier minimizing
   full and first-100 IAE, with no weighted score.

Unique representatives minimize full IAE, first-100 IAE and harmful-event
count; duplicate representatives are kept once, giving at most three candidates.
Tie breaking is deterministic. Diagnostic fallbacks, if the main pool is
empty, are specified in `config.json` and recorded rather than hidden.

The 5% criterion is not a universal scientific boundary. Configurations with
smaller transition gains can have better full IAE and are reported in full,
even if not selected. Selection is not changed after observing them.
`selection.json` freezes selected parameters, reasons, eligible/Pareto IDs,
timestamp and hashes of all development evidence. Evaluation records its
checksum and uses exactly those settings. No candidate is retuned afterward.

CWRU recordings/scenarios have already been examined; all evaluation is
**exploratory**, not independent held-out confirmation. Reused CWRU recordings,
paired HASC conditions and paired synthetic seeds are not independent units.
EEG is a single sequence. No independence-based significance claims are made.

## Metrics and diagnostics

TV = half-L1 distance after the observation update and any jump. IAE sums TV;
PRIAE = 100×(SLWE IAE−method IAE)/SLWE IAE. Positive PRIAE is better. Real-data
references are offline empirical segment distributions, not true instantaneous
probabilities. Synthetic references are saved latent clean generating
probabilities, including for the noisy sequences. Estimators accept only the
observation stream and fixed parameters, never references or boundaries.

First-100/500 windows begin at the annotated boundary and stop at the next
annotated regime end or sequence end. Every configuration uses identical
scoring masks. Outside100 and outside500 exclude the respective transition
window unions and the first 500 initialization observations. Both variants
are saved; outside500 is the predeclared selection objective. Excluding the
first 500 in a separate scoring policy never restarts an estimator.

HASC unannotated samples are processed but not scored; its noisy observations
retain the original clean empirical references. EEG keeps the original -1
microstate to coordinate 7 mapping, processes every sample, and retains all
three prior scoring policies. Synthetic regimes last 300 samples, so nominal
500 windows contain only 300 observations per change. EEG windows can also
be shorter. Eye-state changes are not guaranteed categorical-distribution
changes.

Executed skips are exact nonzero displacements, distinct from detector
triggers. Alpha-zero triggers still reset the reference/history/counter while
applying no jump. Beneficial/harmful counts use immediate TV changes outside
±1e−12; remaining scored events are neutral. Percentages divide by scored
nonzero jumps; they are undefined when that denominator is zero. Jump TV means
are event-weighted over all triggers; maxima are also saved. Per-event tables
retain both jump TV and Linf.

Pooled IAE adds sequence sums; pooled PRIAE compares those sums. Pooled mean TV
weights scored observations. Equal-sequence mean TV/PRIAE are also saved.
Conditional mean m and full-extrapolation gain describe triggering intervals,
not configured skip distances. `detected100/500` means at least one **executed
skip** inside that transition window; `missed` is its complement. These are
coverage diagnostics, not calibrated detector-accuracy measures. First-skip
delay 0 means the first post-boundary observation. Skips outside windows are
diagnostic events, not necessarily false alarms: recordings may vary naturally
within an annotated regime. Temporal dependence precludes IID false-alarm
interpretations.

## Outputs

Each phase (`development/`, `evaluation/`) contains:

- `per_sequence.csv`, `summary.csv`: all metrics, per-sequence and pooled.
- `per_transition.csv`: both window scores, coverage, first-skip timing,
  regime end, and actual counts for every method and scoring scope.
- `skip_events.csv`: exact times, m, C_t, denominator, jump magnitude,
  immediate before/after TV, baseline error and transition-window membership.
- `inputs/<run_id>.npz`: saved observations, SLWE baseline, masks, offline
  targets, annotations and fixed windows, shared across configurations.
- `runs/<run_id>--<method>.npz`: post-jump `estimate`, pre-jump `ordinary`,
  `statistic`, trigger `times`, `m`, historical skipping `reference`,
  `full_destination`, and `executed` flags. Reference/full arrays have one row
  per trigger; estimate/ordinary arrays have one row per observation. Empty
  event arrays are intentional for unreachable thresholds. SLWE itself is
  stored once in `inputs` instead of duplicated per configuration.
- `configurations.json`, `inputs.json`, `execution.json`, `validation.json`.

`interaction_effects.csv` gives paired differences between adjacent parameter
values, holding the other two fixed. `plots/` contains PNG and vector PDF
heatmaps, Pareto plot, representative probability/cumulative-IAE trajectories,
and exploratory average transition curves. Components and sequence choices
are documented in `plot_selection.json`; `evaluation_transition_curves.csv`
includes per-offset contributing counts. Illustrations are not aggregate
evidence. No curves are smoothed or simulated.

`preflight.json` records reproduction of all 28 prior CWRU controls and one
sequence of each other condition, before the grid. Per-run audits independently
check ordinary recurrence, original trigger timing, interval histograms,
interpolation, reference/counter resets and simplex validity at 1e−10. Tests
also cover every grid setting, causal prefixes, zero-alpha equivalence,
unreachable thresholds and development-only selection. `final_validation.json`
adds an independent audit of exported metrics, transitions, event counts and
pooling. `artifact_hashes.json` records final data/report/analysis-source hashes.
The posthoc analysis scripts cannot alter frozen estimator decisions.

## Reproduction

From the PeARL project root, use the existing environment with bytecode disabled:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m unittest discover -s experiments/partial_skipping_parameter_sweep/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping_parameter_sweep.run verify
```

The original run order was `run freeze`, `run preflight`, `run development`,
`analyze development`, `run select`, `run evaluation`, `analyze all`, `audit`.
Freeze, preflight and selection refuse to replace existing files. Run stages
refuse nonempty output directories. Reproduce numerical results into new
directories while retaining the same frozen selection:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping_parameter_sweep.run development --output experiments/partial_skipping_parameter_sweep/replay_development
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping_parameter_sweep.run evaluation --output experiments/partial_skipping_parameter_sweep/replay_evaluation
```

Regenerate this study's derived plots/reports from the original saved results:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping_parameter_sweep.analyze all
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping_parameter_sweep.audit
```

Re-running analysis regenerates only files inside this new study. `FINDINGS.md`
is a written interpretation of the exported numerical results. The independent
audit does not edit previous experiments. `preservation_inventory.json` checks
all pre-existing project file sizes/timestamps except caches and environments;
every consumed dataset, prior partial trajectory and frozen estimator source
also has cryptographic hash checks. Estimator code, earlier experiments and
manuscript files remain unchanged. Matplotlib caches stay inside this study.
