# Partial skipping for SLWE

This experiment changes only the magnitude of a triggered extrapolation. It
reuses the saved CWRU, HASC, EEG Eye State and synthetic experiments. It adds
no detector, threshold tuning, regenerated noise, or preprocessing.

Read [PARTIAL_SKIPPING_RESULTS.md](PARTIAL_SKIPPING_RESULTS.md) for the complete
comparison and [EVENT_ANALYSIS.md](EVENT_ANALYSIS.md) for the reproduced CWRU
events and their 27-coordinate vectors. The sweep is exploratory; no alpha is
selected for deployment or presented as an unbiased tuned result.

[FINDINGS.md](FINDINGS.md) gives the concise interpretation: smaller jumps
reduce losses relative to full skipping, but every positive alpha still
worsens pooled full-sequence real-data IAE. Some short-transition gains survive
on CWRU and HASC; substantial synthetic adaptation gains are retained.

## Implementation

`pearl/partial_skipping.py` provides `PartialSLWESkipping`, inheriting the
unchanged `pearl/skipping.py::SLWESkipping`. Its constructor accepts the same
arguments and keyword-only `alpha=1.0`, restricted to finite real values in
`[0, 1]`. The original class and conventional SLWE source remain unchanged.

```python
from pearl.partial_skipping import PartialSLWESkipping

model = PartialSLWESkipping(
    27, 0.99, lookback_window=10, threshold=0.025, alpha=0.25
)
# This experiment pins the existing categorical coordinate order by calling
# update_estimate(index) with each saved integer observation.
```

At the original threshold crossing, the inherited implementation computes
the full destination using its stable `expm1` denominator. The subclass applies
`p_new = p_t + alpha * (p_skip - p_t)` and stores **p_new** as the next
reference, with the original `m=0` and history clearing. The temporary full
destination is replaced before another observation can be processed. All
ordinary post-update snapshots used by the detector remain those produced
by the inherited code. There is no projection, clipping, normalization or
change to the SLWE recurrence. Full-destination safeguards and diagnostics
are inherited; the final applied vector is diagnosed separately.

At alpha=1, explicit endpoint handling preserves the original numerical
trajectory and legacy event fields exactly. At alpha=0, explicit endpoint
handling applies the ordinary estimate exactly. Detector resets still occur,
but do not affect SLWE's recurrence. **Trigger counts are not executed-jump
counts:** alpha=0 has triggers but zero nonzero jumps.

Changing the estimate can change later detector statistics, so each alpha
runs freely with its own references, counters and event times. Events are
not held fixed across the sweep. The two fixed-state event interpolations
are explicitly offline diagnostics, separate from actual online trajectories.

## Inputs and inherited policies

- CWRU: all 28 EMC-preprocessed scenarios, K=27, saved under
  `experiments/emc_realworld/results/runs/cwru_*.npz`. Each recording supplies
  6,000 symbols per regime, preserving the original artificial concatenations.
  Loads 0/1 HP retain the development label, loads 2/3 HP the exploratory
  evaluation label. No fitting or alpha selection occurs on either split.
- HASC: all 18 saved sequences in clean and noisy conditions from
  `experiments/hasc_realworld/runs/`. Saved categorical observations, original
  noise realizations, K per recording, clean empirical references and annotated
  activity transitions are reused. Unannotated samples are processed but
  excluded from scoring. Noisy observations retain the clean references,
  exactly as in the original evaluation.
- EEG: the saved 14,980 observations and K=8 microstate coordinates in
  `experiments/emc_realworld/results/runs/eeg.npz`. Raw -1 microstates stay
  mapped to coordinate 7, matching the existing EMC experiment; none are
  removed from the input stream. All three inherited scoring policies are
  reported: all samples, exclusion of unlabeled samples from reference counts
  and scores, and scoring indices >=3,000 without restarting the estimator.
- Synthetic: the 60 existing `four_method` evaluation JSON runs in
  `test/systematic_tests/multinomial/batch_output/four_method/evaluation/runs/`,
  seeds 2000–2029, paired clean and 20% noisy observations. Their saved latent
  clean probability sequence is the reference, including for the noisy runs.
  Nothing is resampled and no new random seeds are introduced.

All use lambda=0.99, w=10, theta=0.025, tolerance=1e-10 and uniform 1/K
initialization with the saved coordinate order. These values are verified
against the three original configuration files before freezing the sweep.
Full source/input hashes are in `frozen_manifest.json`; per-run paths are in
`results/inputs.json`. Results from reused recordings are not independent
confirmation. Synthetic and real-world targets also have different meanings:
real-data empirical segment distributions are not known instantaneous truths.

## Evaluation and output schema

The predeclared alpha list is `[0, .10, .25, .50, .75, 1]`. No parameter is
tuned. Mean TV, cumulative/full IAE, PRIAE, first-100/500 post-change IAE and
PRIAE, event counts, TV/Linf jump sizes and immediate error changes are saved.
Additional scoring excludes the first 500 initialization samples without
restarting any estimator. Windows are half open, begin at annotated changes,
and end at the next annotated regime end or the sequence end. Only inherited
eligible observations count. The synthetic 300-sample regimes cannot supply
500 post-change observations, so these windows contain 300 samples each.

`results/per_sequence.csv` contains every sequence, scoring policy and alpha,
plus conventional SLWE. `results/per_transition.csv` contains the corresponding
individual transition windows. `results/summary.csv` reports pooled IAE sums,
PRIAE from pooled sums, sample-weighted TV, equal-sequence mean TV/PRIAE,
event-weighted mean jumps and maximum jumps. Negative PRIAE means worse than
SLWE. `results/skip_events.csv` records all detector triggers including zero
jumps, actual times, m, statistic, jump sizes and immediate before/after TV.
Only nonzero jumps count as executed skips; immediate changes within 1e-12
are neutral. At alpha=0, zero jumps are neither beneficial nor harmful skips.

Each compressed `results/runs/<run_id>.npz` contains:

- `observations`, `estimate_slwe`, `error_slwe`, true annotation `changes`
  (start, regime end), annotated `segments`, `window100` and `window500`.
- `mask_<scope>` and `reference_<scope>` for every scoring policy, used offline.
- For `a0p00`, `a0p10`, `a0p25`, `a0p50`, `a0p75`, `a1p00`:
  `<key>_estimate`, `_ordinary`, `_statistic`, `_error`, `_cumulative_IAE`,
  `_times`, `_m`, `_reference`, `_full`, `_executed`. Full/ordinary estimates
  have N rows; reference/full vectors have one row per trigger. `_reference`
  stores the skipping reference, not the empirical scoring target. `_error`
  uses the primary empirical/generating reference; apply the primary mask to
  score HASC. `_cumulative_IAE` already excludes unscored samples.

Indices are zero based and estimates are after the observation update and
any triggered jump. Saved reference vectors are evaluation-only data.

`results/event_case_vectors.json` and `results/event_vectors_long.csv` provide
the original t=3894/6001 states, fixed-state interpolation and actual replay
states for each alpha. They explicitly state whether an actual replay triggers
at the old event time. The fixed-state calculation must not be interpreted as
an additional forced event in that replay.

## Reproduction

From the PeARL project root in PowerShell, use the existing EMC environment:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m unittest discover -s experiments/partial_skipping/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping.run verify
```

The existing freeze and preflight are deliberately not overwritten. Reproduce
the sweep into a fresh output directory, using the frozen source/configuration
and the same hashed inputs:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping.run evaluate --output experiments/partial_skipping/replay_results
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping.analyze --output experiments/partial_skipping/replay_results
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.partial_skipping.finish --output experiments/partial_skipping/replay_results
```

Analysis regenerates only this study's derived plots and generated reports;
it never writes previous experiments. The original creation sequence was
`run freeze`, tests, `run preflight`, `run evaluate`, then `analyze`. Freeze
and preflight stages reject existing files. Unit tests and endpoint preflight
passed before the first full sweep. `-B` prevents bytecode changes in older
experiment directories. New Matplotlib caches stay inside this study.

`finish` performs a separate read-only audit of exported trajectory scores,
event counts and the previously reported baseline metrics, adds descriptive
interval scores and interpretation, and corrects the synthetic figure's
reference legend to “Generating reference.” This post-sweep analysis cannot
change online decisions or the frozen sweep configuration. Its own source
and all final derived files are recorded in `artifact_hashes.json` without
changing the original freeze. Analysis commands regenerate only this study's
reports and plots, not the saved original results.

`results/validation.json` contains the per-run independent audits and endpoint
comparisons. `analysis_validation.json` records report verification.
`preservation_inventory.json` records sizes and timestamps for all pre-existing
project files (excluding caches/environments and the newly added module).
Every such file is checked unchanged before completion; all consumed inputs
and estimator sources also have cryptographic hash checks. Existing source,
results, manuscript and figure files are preserved.

## Figures

PNG and vector PDF exports are in `plots/`. They show the complete alpha sweep,
average post-transition TV, full CWRU probability/error/cumulative-IAE
trajectories, the two old CWRU event neighborhoods with each run's own trigger
markers, fixed-state event interpolation, and one predeclared representative
from each dataset. No smoothing or new observations are used. The tables,
not these illustrative cases, support aggregate comparisons. The component
selection rule is largest absolute empirical change at the first annotated
transition; the full CWRU graph uses the previously illustrated category 19.
See `results/plot_selection.json` and `results/transition_curves.csv`.
