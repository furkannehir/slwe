# HASC-specific threshold sensitivity for partial SLWE skipping

This is a fixed six-threshold study of the existing `PartialSLWESkipping`, using saved real HASC categorical streams. Read [FINDINGS.md](FINDINGS.md) for explicit research answers and [THRESHOLD_SWEEP_RESULTS.md](THRESHOLD_SWEEP_RESULTS.md) for complete tables. No estimator, preprocessing, noise realization, previous experiment, figure or manuscript file is modified.

## Fixed experiment

Alpha=.25, w=40 and lambda=.99. The only grid parameter is theta in **[.025, .05, .075, .10, .125, .15]**. IDs `t025` through `t150` encode thousandths. The `t050` grid run is also the tuned-partial control; it is not counted as a separate independent method. Other controls are conventional SLWE and original full skipping (alpha=1, theta=.025, w=10).

All grid runs instantiate `pearl.partial_skipping.PartialSLWESkipping` directly. Full skipping uses the existing `SLWESkipping`; conventional SLWE uses `SLWE`. The original `update_estimate(int(category_index))` receives only the next saved categorical observation. Subjects, annotations, masks and empirical probability targets are never estimator inputs. No Hellinger gate, adaptive threshold, cooldown, hysteresis or additional detector is implemented.

The unchanged ordinary update is `p_minus[t]=.99*p_plus[t-1]+.01*one_hot(x_t)`. The detector stores w=40 ordinary post-update estimates; its newest-oldest comparison spans **39 updates**, `C_t=max(abs(p_minus[t]-p_minus[t-39]))`, and triggers at C_t>=theta. Its history is empty at initialization and clears after every trigger. There are therefore 39 unavailable checks after a reset, as inherited from the original implementation; no additional waiting condition is added.

At a trigger, with original reference r and exact update count m,

```text
p_full = r + (p_minus-r)/(1-.99**m)
p_plus = p_minus + .25*(p_full-p_minus)
```

The applied estimate becomes the next reference and m resets to zero. Initial r is uniform 1/K and the first m counts all observations since initialization. Original `expm1` safeguards are retained; no probability clipping or normalization is added. These formulas, references, history and reset semantics are verified on every run. Changing theta changes states and future C_t values; schedules are not constructed by filtering theta=.05 events.

## Data and control reproduction

Sources relative to repository root `pearl/`:

| File(s) | Purpose |
| --- | --- |
| `experiments/hasc_realworld/config.json`, `dataset_sequences.csv` | Original preprocessing/noise specification and recording-to-subject mapping |
| `experiments/hasc_realworld/runs/HASCxxxx_{clean,noisy}.npz` | Saved category indices/order, SLWE/full-skipping trajectories, ordinary estimates/statistics, timestamps, scoring masks and empirical references |
| `experiments/hasc_realworld/runs/HASCxxxx_references.json` | Original activity annotations, segment boundaries and empirical distributions |
| `experiments/hasc_realworld/per_sequence.csv` | Original control metrics |
| `experiments/partial_skipping_parameter_sweep/evaluation/runs/HASCxxxx_{clean,noisy}--a025_t050_w40.npz` | Previously tuned partial trajectory, pre-jump estimates, exact events, reference/counter, full destinations and statistics |
| `experiments/partial_skipping_parameter_sweep/evaluation/per_sequence.csv` | Prior full and legacy first100/500 scores for exact control checks |
| `experiments/hellinger_partial_skipping/config.json` | Subject split only; no Hellinger estimator/code/outcomes are used |
| `pearl/estimator.py`, `pearl/skipping.py`, `pearl/partial_skipping.py` | Unchanged original implementations |

All 18 recordings are used clean and noisy (36 streams), retaining their individual alphabets K=4-10. Category coordinates are not shared between independently clustered recordings. Existing noise is reused byte-for-byte; there is no new clustering or noise generation. The same saved clean empirical segment target is used for both conditions, as prescribed by previous experiments. It is **not a known true instantaneous distribution**, especially under noisy-condition mismatch.

Before the sweep, all three controls were replayed on all 36 streams. Their complete trajectories and original scores match the saved outputs; tuned partial also matches ordinary/statistic arrays, event indices, m, reference, full destination and execution flags exactly. `preflight/validation.json` exports pass/fail checks rather than validation performance tables. This preflight necessarily includes already-known validation controls, as required by the task. New threshold validation runs occur only after development selection freezes. Cached preflight controls are reused within each split after exact replay, avoiding redundant runs without replacing independent threshold histories.

## Subject split and selection chronology

Development: person101-104, nine recordings, clean/noisy paired. **Subject-grouped exploratory validation**: person105-107, nine recordings, clean/noisy paired. All recordings and conditions for a subject remain together. `subjects.json` records assignments and the frozen manifest verifies them against the prior split. Recordings have appeared in earlier work; neither these subjects nor the inherited whole-clean-recording clustering constitute independent external confirmation or newly causal preprocessing.

The selection rule was frozen in `config.json` and its source/input manifest **before** new outcomes. In each development condition, a candidate must have:

1. Lower complete full IAE than theta=.05.
2. Positive first100 PRIAE relative to SLWE.
3. Lower harmful-event incidence at age>=300.
4. Executed-event coverage in at least 50% of genuine first200 transition windows, and at least 50% of baseline early executed events.

Pool recording IAE within condition and rank on the sum of clean/noisy full IAE; no arbitrary weighted score is used. Among eligible candidates, form a Pareto frontier minimizing that sum and maximizing minimum-condition first100 PRIAE. Select the full-error and early-adaptation representatives, deduplicate, at most two. Exact ties use the recorded lexicographic rules. If nothing qualifies, select nothing. Coverage/activity requirements are operational safeguards against near-inactivity, not statistical guarantees, estimator gates or claims of runtime acceleration. Equal-subject results are supplied as a separate descriptive sensitivity.

This rule selected **theta=.10 (`t100`)** and **theta=.075 (`t075`)**, frozen in `selection.json` with hashes of every existing development result. `.125` and `.15` were not selected: each failed the predefined early-activity count requirement despite some favorable full scores. Selection precedes `validation/started.json`, which records the immutable selection hash. All six validation thresholds are descriptive sensitivity results; validation does not replace the chosen settings. Post-hoc illustrative CSVs added later do not alter the hashed development evidence used for selection.

## Scoring, exposure and initialization

Every original annotated segment is half-open `[start,end)` with zero-based age u=t-start. Bins are 0-99,100-199,200-299,300-499,500-999,1000-1999,2000+, clipped at that segment end. Empty exposure is retained with missing means/ratios, never fabricated zero error. There are 195 genuine activity-label-change segments per condition (96 development, 99 validation), 18 initial segments and one same-label boundary. These roles remain separate.

HASC1006 contains a six-observation `skip` activity segment at [7914,7920), then another `skip` segment at [7920,8781). The latter is a same-label annotation boundary and has its own age. Strict first100/500 windows stop at the first segment end rather than borrowing 94/494 observations from its successor. Prior full and legacy-window scores still reproduce exactly; new strict-window results intentionally use this task's clipping rule. The 2000+ activity-change bin has only 75 observations from two development segments per condition; validation has no exposure there.

`TV(p,r)=.5*sum(abs(p-r))`; IAE is the existing unweighted per-observation sum. `PRIAE=100*(IAE_SLWE-IAE_method)/IAE_SLWE`, so positive is better. Pooled PRIAE uses summed IAEs, not an average of segment ratios. Report scopes are:

| Scope | Exposure |
| --- | --- |
| `full` | All originally scored observations, including initialization |
| `noinit500` | Original score mask after removing recording observations 0-499; no estimator restart |
| `noninitial_segments` | All scored non-initial annotated segments, also including the separately identified same-label boundary |
| `activity_changes` | Whole genuine activity-change segments only |
| `first100`, `first200`, `first500` | First N samples of genuine activity-change segments, strictly clipped |
| `outside100_noinit500`, `outside500_noinit500` | Scored complement of the corresponding strict transition window, excluding recording observations 0-499 |

Unannotated samples remain in estimator histories but not scored errors or scored event distributions. Whole-stream schedule counts retain unscored events explicitly. Clean/noisy conditions have identical annotation exposure, and all methods use identical masks and empirical targets. Subject, recording and activity breakdowns are retained for every threshold.

## Event strength, fixed-state and persistence diagnostics

An **executed** event is an exact nonzero applied displacement, following the inherited definition. A trigger can have a zero or numerically tiny jump; trigger counts and material displacements >1e-10 are also recorded. Immediate effect compares after-jump versus ordinary pre-jump TV **after the same observation**: harmful if change>1e-10, beneficial if change<-1e-10, neutral otherwise. The inherited numerical tolerance is used throughout; this differs from the preceding diagnostic study's stricter 1e-12 event-class cutoff, without changing any trajectory or score.

Every age interval includes observation/segment exposure, available C checks, their distribution/mean, scored skip rate, class counts/fractions, jump magnitudes and m distributions. Event distributions use actual scored, executed events. C_t is only defined with a full inherited history; missing checks are not assigned C=0. Event C/m/jump quantiles are pooled from raw events rather than averaged segment quantiles. Available-check moments and per-segment quantiles are separately named `C_checks_*`.

The four event cohorts are early 0-199, crossover 200-299, late>=300 and very-late>=500. Late/very-late overlap and must not be summed. Histograms, exact empirical CDF rows, range-specific harmful fractions and exposure-normalized event counts are provided, including per-subject/activity comparisons. A descriptive cross-cohort ordering probability P(C_early_beneficial>C_late_harmful), with half weight for ties, measures separation without a significance claim. Events, reused subjects and paired noise conditions are dependent; no IID p-values/confidence guarantees are asserted. Executed-event distributions are conditioned on first crossings, history resets and each threshold's own trajectory.

The fixed-trajectory diagnostic asks which **recorded theta=.05** events would satisfy other thresholds. It cannot reconstruct extra theta=.025 events or predict the outcome of changed timing/references. All performance conclusions come from the independent free-running runs. Scope/range/class tables retain neutral and missing cases explicitly.

At each observation, D_t=p_partial-p_SLWE satisfies `D_t=.99*D_(t-1)+J_t`. The exact excess-TV split is current jump A=TV(after,r)-TV(ordinary,r) plus inherited state B=TV(ordinary,r)-TV(SLWE,r). Its sums partition measured error; nonlinear TV prevents unique additive attribution to individual prior jumps.

Offline paired event replays start from actual before/after states, suppress all subsequent jumps in **both** arms and use the same future saved observations for horizons 100/500 including the event observation. They stop at that segment's end, report actual/complete exposure and never drive online decisions. These are conditional offline counterfactuals, not the actual free-running estimator, and their overlapping effects must not be summed as independent costs.

## Outputs and reproduction

| Location | Contents |
| --- | --- |
| `config.json`, `subjects.json`, `frozen_manifest.json`, `selection.json` | Fixed grid/rules, split, hashes, frozen development choices and chronology |
| `preflight/` | Three replayed controls per stream and exact reproduction audit |
| `{development,validation}/runs/*.npz` | Eight independent method trajectories per stream: estimate, ordinary, statistic, times, m, reference, full_destination, executed |
| `per_recording_scopes.csv`, `summary.csv`, `per_subject_scopes.csv`, `equal_subject_summary.csv` in each split | All requested full/transition/initialization-excluded/outside metrics |
| `per_segment_age_bins.csv`, `age_summary.csv`, `per_recording_age.csv`, `per_subject_age.csv`, `per_activity_age.csv`, `per_activity_full.csv` | Strict age metrics and detailed group breakdowns |
| `events.csv`, `transition_coverage.csv`, `coverage_summary.csv`, `schedule_comparison.csv`, `segments.csv`, `age_curves.csv` | Every trigger, execution/class, actual timing/reference age, coverage, schedule divergence and G |
| `event_distributions.csv`, `event_C_histograms.csv`, `event_C_ECDF.csv`, `event_strength_separation.csv`, `fixed_trajectory_diagnostic.csv`, `event_persistence.csv` in each split | Strength distributions, fixed-state comparisons and offline persistence |
| `comparison/` | All-threshold trade-offs, event cohorts, exposure, paired subject/activity comparisons, fixed-state contrast, schedule overlap and probability diagnostics |
| `plots/`, `illustrative_selection.json`, per-split `*_illustrative_component.csv` | PNG/PDF figures and exact plotted probability component values/selection reasons |
| Per-split execution/analysis JSON, `test_results.txt`, `final_validation.json`, `environment.json`, `artifact_hashes.json`, `preservation_inventory.json` | Validation evidence, versions, hashes and preservation audit |

NPZ indices are post-observation estimates, zero-based. Use `(run_id,method,event)` or `(run_id,method,segment,age_bin)` keys; segment/event IDs are not global. `ordinary` is the current method's pre-jump estimate, which can differ from conventional SLWE. Raw input observations/targets remain in the frozen input NPZs, not regenerated copies. CSV missing values are undefined exposure/statistics rather than zero.

Run from `C:\workspace\Thesis\pearl` with the existing experiment Python environment (NumPy, pandas, Matplotlib and local package; versions in `environment.json`). No downloads are needed. For a fresh source/config-only copy of this experiment, reproduce in order:

```powershell
$py = '.\experiments\emc_realworld\.venv\Scripts\python.exe'
& $py -B -m unittest discover -s experiments/hasc_threshold_sensitivity/tests -v
& $py -B -m experiments.hasc_threshold_sensitivity.run freeze
& $py -B -m experiments.hasc_threshold_sensitivity.run preflight
& $py -B -m experiments.hasc_threshold_sensitivity.run development
& $py -B -m experiments.hasc_threshold_sensitivity.run select
& $py -B -m experiments.hasc_threshold_sensitivity.run validation
& $py -B -m experiments.hasc_threshold_sensitivity.report
& $py -B -m experiments.hasc_threshold_sensitivity.plots
& $py -B -m experiments.hasc_threshold_sensitivity.audit
```

The completed folder intentionally refuses to overwrite a freeze/selection, rerun development after selection, or overwrite validation trajectories. For the supplied completed results, use `run verify` and `audit`; regenerate presentation tables/figures with `report`/`plots` if desired, then regenerate the audit/hash inventory. Keep this README and FINDINGS in a fresh reproduction; `audit` also checks their presence. Images/PDFs can differ in metadata/rendering bytes between environments; numeric trajectories and metrics are the scientific reproduction targets. Saved hashes describe the actual delivered artifact snapshot.

Representative recordings are chosen by identity before outcomes: HASC1001 development and HASC1010 validation, both conditions. Their illustrated component maximizes the empirical reference change at their first genuine transition, not a performance gain. Full plots show empirical reference, SLWE, original full skipping and every grid threshold, with actual executed-event rugs and annotation boundaries. Zooms show each threshold with SLWE, empirical reference and actual event markers. They illustrate trajectories; aggregate results use all eligible data.

Five protocol tests cover strict clipping/roles, neutral tolerance, missing exposure, grid identity and development-only selection/no fallback. The final audit checks all 288 delivered method/stream trajectories, exact control equality, recurrence/formula/history/reference resets, strict metrics/coverage, state identities, event destinations and offline replays, selection chronology/hashes, grouped table reconstruction, probability validity and pre-existing-file preservation. No new method is deployed or manuscript changed.
