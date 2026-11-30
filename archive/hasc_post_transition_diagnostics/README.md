# Fixed partial skipping: HASC post-transition diagnostics

This folder analyzes saved trajectories from 18 HASC recordings in clean and noisy conditions. It does not run a new estimator, tune a parameter, change preprocessing/noise, or implement a fix. The fixed configuration is **alpha=0.25, theta=0.05, w=40, lambda=0.99**, without a Hellinger gate.

Start with [FINDINGS.md](FINDINGS.md) for answers and evidence limits, and [POST_TRANSITION_ANALYSIS.md](POST_TRANSITION_ANALYSIS.md) for the main metric tables and definitions. All errors use the existing offline **empirical segment reference**, not a known true instantaneous distribution.

## Inputs and unchanged estimator

All paths below are relative to the repository root `pearl/`:

| Source | Use |
| --- | --- |
| `experiments/hasc_realworld/dataset_sequences.csv` | Recording/subject identities: 18 recordings, seven subjects |
| `experiments/hasc_realworld/config.json` | Existing preprocessing, initialization, category counts and noise specification |
| `experiments/hasc_realworld/runs/HASCxxxx_{clean,noisy}.npz` | Original categorical observations, conventional SLWE estimates, timestamps, empirical references and scoring masks |
| `experiments/hasc_realworld/runs/HASCxxxx_references.json` | Original segment starts/ends, activity labels and clean empirical category frequencies |
| `experiments/partial_skipping_parameter_sweep/evaluation/runs/HASCxxxx_{clean,noisy}--a025_t050_w40.npz` | Saved partial, ordinary pre-jump and full-destination estimates, trigger statistics, references, counters and events |
| `experiments/partial_skipping_parameter_sweep/evaluation/per_sequence.csv` | Exact verification of the prior HASC full and post-transition scores; other datasets' outcomes are not analyzed |
| `pearl/estimator.py`, `pearl/skipping.py`, `pearl/partial_skipping.py` | Original recurrence and skipping implementation, preserved and hashed |

The clean empirical reference is retained for both conditions, exactly as in the existing experiment. Actual noisy segment frequencies appear only in descriptive observation-stream diagnostics. This distinguishes variation within the noisy stream from mismatch between its frequencies and the clean scoring target. Each recording keeps its original category alphabet (4-10 categories); a category coordinate is not comparable across independently clustered recordings.

For categorical observation x_t, the ordinary partial-estimator update is

`p_minus[t] = lambda * p_plus[t-1] + (1-lambda) * one_hot(x_t)`.

The unchanged detector compares the newest and oldest of w=40 ordinary post-update snapshots: `C_t = max_j |p_minus[t,j]-p_minus[t-39,j]|`. A trigger occurs when `C_t >= 0.05`; history clears after the trigger. This spans **39 updates**, not 40. With the saved skipping reference r and exact update count m, the original full destination is

`p_full = r + (p_minus-r)/(1-lambda**m)`.

The actual partial jump is `p_plus = p_minus + 0.25*(p_full-p_minus)`. The applied estimate becomes the next reference and m resets. Off events, `p_plus=p_minus`. Neither clipping nor renormalization is introduced. Conventional SLWE uses the same ordinary recurrence and observations, without jumps. Saved estimates are indexed **after** the observation, using zero-based observation indices throughout.

`run.py` verifies the ordinary recurrence and trigger timeline exactly against the saved arrays. It also checks interpolation, probability validity, original IAE values and the state-deviation identity. Independent `audit.py` checks every event's raw/exponentially weighted interval frequencies, among other diagnostics. A replay of the original free-running estimator was unnecessary because complete saved trajectories were available and passed these checks.

## Segment policy and metrics

Every annotated segment is half-open `[start,end)` and diagnostic age is `u=t-start`. The requested bins are `[0,100)`, `[100,200)`, `[200,300)`, `[300,500)`, `[500,1000)`, `[1000,2000)` and `[2000,end)`, clipped to that segment. Empty exposure remains explicit; undefined means/PRIAE remain missing.

There are, per condition, **18 initial segments, 195 activity-label-change segments and one same-label annotation boundary**. The primary post-transition cohort is `role=activity_change`. HASC1006 has a six-observation `skip` segment at `[7914,7920)` followed by another `skip` segment at `[7920,8781)`. These retain separate diagnostic ages and targets. Events record both annotated-segment age and time since the last actual activity-label change. The supplemental `all_non_initial` cohort includes the 195 changes plus the same-label boundary; do not sum it with its constituent roles.

Initialization is separate and no observations from a following segment extend a short segment's bin. The 2000+ bin has only 75 observations from two segments per condition. Unannotated observations remain in the original estimator history but do not contribute to scored segment statistics.

`TV(p,r)=0.5*sum_j(abs(p_j-r_j))`; IAE is the unweighted sum of per-observation TV, as in the existing experiments. `PRIAE=100*(IAE_SLWE-IAE_partial)/IAE_SLWE`; positive is better. Aggregate PRIAE is computed from summed IAEs, not averaged segment percentages. Separate equal-subject summaries are provided.

An immediately harmful event increases TV relative to the **ordinary estimate after the same observation and before the jump** by more than 1e-12. Beneficial decreases it by more than 1e-12; otherwise it is neutral. This is distinct from comparison with conventional SLWE, which can already have a different state. Jump magnitude is `TV(p_plus,p_minus)`. Counts distinguish threshold triggers from actually executed nonzero jumps.

`G_s(u)` is cumulative partial-minus-SLWE TV within one segment. Crossings use a 1e-9 tolerance; never-gained, recovered and sustained-loss segments are retained. The pooled accrued curve retains each finished segment's final G rather than dropping it at later ages. Pointwise mean TV instead includes only segments still observed at that age; its exposure curve is plotted.

Strict segment clipping changes prior first-100/500 exposure only in HASC1006: legacy activity-change windows extended 94/494 observations into the following same-label segment. Original full and legacy transition scores still reproduce exactly. Both policies' exposure counts are saved; no prior outputs are replaced.

## Observation and mechanism diagnostics

Complete trailing categorical frequency windows of 20/50/100/200 observations never cross an annotation boundary; warm-up is missing. Reports include TV to the original target and actual-condition full-segment frequency, entropy/normalized entropy, squared-frequency concentration, maximum frequency, segment-clipped categorical runs and adjacent repetition. Adjacent non-overlapping 100-observation blocks characterize within-label frequency changes. No assertion of stationarity follows from an activity label.

Autocorrelation uses category indicators at lags 1/2/5/10/20/50/100. Per-category Pearson correlations retain undefined constant indicators; the aggregate is a centered one-hot trace correlation with covariance-energy normalization and pair weighting. Numeric category IDs are never autocorrelated. Dependent samples and overlapping windows preclude an IID significance interpretation.

`proximity.py` additionally compares each estimate with overlapping trailing observed frequencies and matches the same segments when comparing early/late rolling variability. These are descriptive distances, **not alternative accuracy scores or independent ground truth**. Every predefined rolling window is retained.

The exact excess-TV split is `A=TV(p_plus,r)-TV(p_minus,r)` and `B=TV(p_minus,r)-TV(SLWE,r)`. Total excess equals A+B. A is the current jump's immediate error change; B is the inherited state effect. This partitions measured error, not independent causal contributions from individual past jumps. `extra.py` also decomposes the actual detector's vector movement into conventional-SLWE movement on the same comparison pair plus inherited relaxation; it does not run another detector.

Low-error strata use offline TV cutoffs .05 and .10, including a prior-50-observation criterion. Both event counts and observation exposure are reported, so a large harmful-event fraction is not confused with a high trigger rate. Low empirical-target error is evidence of proximity to that target, not proof of convergence to a physical instantaneous distribution.

## Offline interventions

Two explicitly diagnostic counterfactuals are included, with no new online decisions:

1. At each predeclared annotated-segment age 0, 100 or 500, keep the actual prefix and suppress all subsequent jumps through that segment's end. Process saved observations using ordinary SLWE updates. All cutoffs are reported. Known annotations enter this intervention offline only; no deployable cutoff is selected.
2. At each actual event, compare arms starting from the ordinary pre-jump versus actual post-jump states, suppressing every subsequent jump in both arms. Evaluate horizons of 100 and 500 samples including the jump observation, clipped at segment end; report the actual exposure and full-horizon counts. These arms are not the original free-running trajectory. Overlapping event effects cannot be added as independent contributions to factual IAE.

## Reproduction

Run from `C:\workspace\Thesis\pearl` using the existing experiment environment (NumPy, pandas, Matplotlib and the local `pearl` package). `environment.json` records the versions used. No network, download or preprocessing is needed.

```powershell
$py = '.\experiments\emc_realworld\.venv\Scripts\python.exe'
& $py -B -m unittest discover -s experiments/hasc_post_transition_diagnostics/tests -v
& $py -B -m experiments.hasc_post_transition_diagnostics.run verify
& $py -B -m experiments.hasc_post_transition_diagnostics.run analyze
& $py -B -m experiments.hasc_post_transition_diagnostics.report
& $py -B -m experiments.hasc_post_transition_diagnostics.extra
& $py -B -m experiments.hasc_post_transition_diagnostics.proximity
& $py -B -m experiments.hasc_post_transition_diagnostics.audit
```

The first execution used `run freeze` before `analyze`; freeze intentionally refuses to replace an existing manifest. Retain the supplied manifest and use `verify` for reproduction. Rebuilding regenerates files **only within this diagnostics folder**; it does not change previous experiments. PNG/PDF bytes can depend on rendering metadata/environment; compare numeric artifacts with tolerance rather than requiring identical regenerated image hashes. `audit.py` regenerates the artifact inventory, so run it last after all diagnostic scripts.

## Output map

| Artifacts | Contents |
| --- | --- |
| `config.json`, `frozen_manifest.json`, `preservation_inventory.json` | Fixed settings, SHA-256 input/source fingerprints and pre-existing-file inventory |
| `results/per_segment_age_bins.csv`, `age_summary.csv` | All requested interval metrics, observation/segment exposure, jump counts/magnitudes, instantaneous and inherited sums |
| `results/per_recording_age_bins.csv`, `per_subject_age_bins.csv`, `per_activity_age_bins.csv`, `equal_subject_age_summary.csv` | Grouped intervals; subjects and paired noise conditions remain identifiable |
| `results/per_recording.csv`, `segments.csv`, `crossings.csv`, `*crossovers.csv`, `crossover_summary.csv`, `pooled_crossover_summary.csv` | Whole-recording scores, segment G crossings/recoveries and grouped summaries |
| `results/skip_events.csv`, `skip_probability_vectors.csv` | Every actual event: index, ages, m, C_t, before/after/SLWE errors, jump, interval counts/frequencies, full destination, component vectors and offline horizon effects |
| `results/rolling_by_segment_age.csv`, `observation_age_summary.csv`, `observation_by_activity.csv`, `categorical_blocks.csv`, `categorical_runs.csv`, `*autocorrelation*.csv` | Observation-distribution diagnostics at all predefined scales |
| `results/error_accrual_*.csv`, `low_error_*.csv`, `individual_jump_persistence_summary.csv`, `detector_*components.csv`, `detector_component_summary.csv` | Error mechanism, exposure-adjusted near-reference events, isolated-jump persistence and actual detector movement |
| `results/rolling_estimate_proximity_*.csv`, `matched_observation_*.csv` | Supplemental descriptive frequency proximity and matched early/late variation |
| `results/offline_segment_counterfactuals.csv`, `offline_counterfactual_summary.csv`, `counterfactual_age_curves.csv` | Annotation-dependent offline no-further-jump interventions, all cutoffs |
| `results/runs/*.npz` | 36 self-contained diagnostic trajectories, category observations, estimates, errors, G, age/role, rolling frequency vectors and offline replay errors |
| `plots/*.png`, `plots/*.pdf` | 13 figures in both formats; aggregate clean/noisy comparisons and explicitly illustrative recording/event examples |
| `results/validation.json`, `final_validation.json`, `proximity_validation.json`, `artifact_hashes.json` | Exact trajectory verification, independent numeric audits, supplemental checks and artifact hashes |

In NPZs, `role_code` is -1 for unannotated, 0 initial, 1 activity change, 2 same-label boundary. Missing diagnostic values remain NaN. CSVs retain the string role and condition; segment IDs are local to a recording, so use `(run_id,segment)` as the key. `ordinary` is the partial estimator's pre-jump trajectory, not conventional SLWE. `instant_jump_error` and `inherited_error` correspond to A and B above.

HASC1001 is the first sorted recording, fixed before this analysis. First-transition panels use its first actual activity change. Harmful-event panels intentionally select the first harmful event at age>=500 with before-TV<=.05 (documented fallbacks if absent). This is outcome-conditioned illustration, not an unbiased event sample; aggregate conclusions use every eligible recording and segment. Selection indices/reasons are in `illustrative_event_selection.json`.

Six unit tests and the independent audit passed: 36 recording-conditions, 428 segments, 7,351 events, 1,550,476 complete rolling windows, 1,284 stepwise replay checks, 17,410 indicator-correlation checks and 35,952 low-error-stratum checks. The preservation audit found all 6,595 inventoried pre-existing files unchanged. Core sources and input trajectories also pass SHA-256 verification. These are descriptive results on reused recordings, not independent confirmatory evidence.
