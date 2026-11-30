# HASC real-world evaluation report

## Data and protocol (questions 1-8)

Found 558 CSV files, 558 metadata files and 18 label files. Evaluated all 18 continuous sequences HASC1001-HASC1018 from 7 subjects; the 540 isolated recordings were not used. The identifiers and directory structure match PeARL's HASC2010 Sample Data subset; byte identity to the original archive is unverified.
There are 213,345 observations per scenario, 213,305 scored observations, 214 segments and 195 real activity transitions. Activities: jog, skip, stDown, stUp, stay, walk. All files and checksums are in dataset_inventory.json; subject membership and sample timing are in DATASET_AUDIT.md and dataset_sequences.csv.
The existing generator reads timestamp,x,y,z, retains full sampling rate (nominal 100 Hz), and performs no normalization. BKMeans (m=4, random_state=0) fits each entire clean sequence once. Both scenarios and all estimators use the same representation. Alphabet size is sequence-specific, r=4-10, copied from fixed_omega.json. Centroids, complete assignments, parameters, seeds and lengths are saved in runs/*_preprocessing.*.
Each annotated segment has a separate empirical reference distribution, obtained from clean category counts divided by segment length. References are not pooled across reappearances of an activity. All scored references sum to one. Boundary times are rounded to 3 decimals and mapped to the nearest sample using unchanged repository code. Half-open label slices leave 40 unannotated observations: these remain estimator inputs but are excluded from IAE. Full empirical vectors, counts, times, indices and exclusions are saved in runs/*_references.json.
Transitions are annotated changes in activity name, not changes inferred from estimator output or reference vectors. One same-activity annotation split is excluded from the transition count. The HASC1017 gap-adjacent transition is flagged. Post-transition windows use up to 100 observations, truncated at the next transition, labeled run end or sequence end. Full-regime post-transition IAE is also retained in per_transition.csv.
The metric is the synthetic benchmark function total_variation_errors: e_t=0.5*sum(abs(p_ref(t)-p_est(t))); IAE is its sample sum. PRIAE=100*(IAE_SLWE-IAE_method)/IAE_SLWE, computed within each sequence/scenario before averaging. Estimates are post-observation. Parameters remain frozen from the synthetic benchmark; only dimension-dependent uniform initialization and HY degrees of freedom vary with r. No estimator receives activity labels or reference vectors. Offline clustering nevertheless uses future clean vectors, as in PeARL.

## Measured results (questions 9-13)

### Clean

| Method | Mean IAE | Std IAE | Median IAE | Mean transition IAE | Std transition IAE | Mean PRIAE (%) |
|---|---:|---:|---:|---:|---:|---:|
| SLWE | 1043.2945 | 182.5005 | 1031.5847 | 28.8304 | 17.9897 | 0.0000 |
| SLWE + Skipping | 3702.1603 | 825.3086 | 3586.2574 | 33.8528 | 21.5103 | -253.0217 |
| SLWE-ALM | 1388.1599 | 392.4084 | 1315.4893 | 22.8598 | 16.2200 | -30.8488 |
| Hammer–Yazidi | 974.2700 | 165.5283 | 983.4326 | 31.1657 | 18.9413 | 6.5092 |

### Noisy

| Method | Mean IAE | Std IAE | Median IAE | Mean transition IAE | Std transition IAE | Mean PRIAE (%) |
|---|---:|---:|---:|---:|---:|---:|
| SLWE | 1814.3078 | 168.2087 | 1797.7365 | 29.5269 | 14.0918 | 0.0000 |
| SLWE + Skipping | 3903.9942 | 638.5922 | 3757.0701 | 33.8940 | 13.5503 | -116.0100 |
| SLWE-ALM | 2013.9736 | 273.3300 | 1979.4533 | 25.0910 | 9.7777 | -10.8517 |
| Hammer–Yazidi | 1820.5264 | 177.1795 | 1817.1886 | 31.5356 | 15.4365 | -0.3174 |

Mean/SD/median IAE are across 18 sequences. Primary transition mean/SD are across 195 individual transition windows (not sums per sequence). All SDs use ddof=1. summary.json additionally gives IQR, extrema, total IAE, and the across-sequence distribution of mean and total transition IAE. Transitions and within-subject sequences are correlated; these are descriptive statistics, not independent-repetition significance tests.

| Scenario | Method | Total IAE | IAE IQR | Sequences below SLWE | Transitions below SLWE |
|---|---|---:|---:|---:|---:|
| clean | SLWE | 18779.3008 | 293.9543 | 0/18 | 0/195 |
| clean | SLWE + Skipping | 66638.8854 | 1158.7636 | 0/18 | 77/195 |
| clean | SLWE-ALM | 24986.8785 | 657.8151 | 0/18 | 132/195 |
| clean | Hammer–Yazidi | 17536.8609 | 255.8858 | 18/18 | 44/195 |
| noisy | SLWE | 32657.5407 | 277.0199 | 0/18 | 0/195 |
| noisy | SLWE + Skipping | 70271.8958 | 1245.8459 | 0/18 | 77/195 |
| noisy | SLWE-ALM | 36251.5243 | 258.2071 | 1/18 | 128/195 |
| noisy | Hammer–Yazidi | 32769.4746 | 340.3624 | 7/18 | 42/195 |

Positive PRIAE denotes lower error; negative PRIAE denotes higher error. The counts above describe consistency without inferring general superiority. Per-subject summaries are in per_subject.csv. A subject contributes two or three device sequences, so 18 sequences must not be described as 18 independent subjects.

## Diagnostics and validity (questions 14-15)

Clean: Skipping triggered 12,648 times; 11,625 (91.91%) were outside transition windows. Window coverage is 19,500/213,345 input observations (9.14%). There were 0 invalid predicted-equilibrium vectors at tolerance 1e-10. Outside-window events are diagnostics, not automatically false alarms: real within-activity variation and a short transition window can both contribute.
Noisy: Skipping triggered 13,819 times; 12,671 (91.69%) were outside transition windows. Window coverage is 19,500/213,345 input observations (9.14%). There were 0 invalid predicted-equilibrium vectors at tolerance 1e-10. Outside-window events are diagnostics, not automatically false alarms: real within-activity variation and a short transition window can both contribute.
All 144 estimator runs passed the numerical checks. Invalid reported probability vectors: 0 at tolerance 1e-10; raw strict-bound excursions: 226006. Detailed minima/maxima, sum errors and times are in validation.json. No clipping or probability renormalization was applied.
Validation reused conventional SLWE recurrence and the skipping weighted-observation oracle. HY uses the existing direct-weight statistic/recurrence oracle generalized only from K=3 to r. ALM updates were checked against their actual active observation weights; running moments were finite. Input consumption hashes and lengths match all four methods. The dataset, sources, configuration and environment match the pre-evaluation freeze.
runs/*_<scenario>.json contains skip events/timestamps and first-skip delays, ALM coefficient-switch events and post-transition switch delays, and HY scheduled statistics, jumps and delays. Censored delays mean no event before the activity-run end. NPZ files retain every reported estimate, ordinary skipping estimate/statistic, ALM rate/retention/mode/moments, HY internal SLWE, pre-jump stationary trajectory and effective count. Skip counts, ALM switches and HY jumps are not ranked against one another.

## Noise reconstruction and effect (questions 16-17)

The repository fixed-noise mechanism was reproduced by executing its original additive-noise block. For each sequence, exactly ceil(0.20*N) indices are selected without replacement. Independent axis-wise uniform draws bounded by the clean sequence axis minima/maxima are added to those measurements. Clean-fitted cluster exemplars map the result to categories, and clean empirical references remain unchanged. This stationary mechanism is neither Gaussian noise nor categorical label flipping. Uniform perturbations are not necessarily centered at zero.
Nominal rate is .20; one realization per sequence, master seed 1123 and derived run seed 261271. Realized categorical change rates range from 13.4688% to 17.0001%; selected vectors can retain their original category. Per-axis magnitude/bounds and exact corrupted raw vectors are saved. The original multi-level/repeated/nonstationary campaigns were not run; stochastic uncertainty across repeated noise draws is not estimated.

| Method | Mean noisy minus clean IAE | Sequences with higher noisy IAE |
|---|---:|---:|
| SLWE | 771.0133 | 18/18 |
| SLWE + Skipping | 201.8339 | 16/18 |
| SLWE-ALM | 625.8137 | 18/18 |
| Hammer–Yazidi | 846.2563 | 18/18 |

Full paired differences are in paired_noise_effects.csv. These compare the same recording, representation and clean reference under both scenarios.

## Reproduction boundaries and interpretation (questions 18-20)

Directly reused: PeARL CSV loading, label-to-index conversion, active full-rate/non-normalized preprocessing, BKMeans configuration/call, per-segment empirical-frequency definition, clean-fitted noisy mapping and fixed-noise arithmetic. Existing four estimator implementations, frozen parameters, initialization policies, ALM adapter and HY post-reset variance interpretation are retained.
Adaptations: dataset root test/data/hasc instead of data/hasc; safe extraction of side-effect-free generator blocks; deterministic pinned BKMeans 1.3 rather than unknown historical dependency versions; one fixed noise level/realization; fixed-omega category counts (6 rather than the changing-omega table's 16 for HASC1004/1005); explicit exclusion of unannotated score positions; TV IAE instead of original component-averaged MAE; annotation-based bounded transition windows; and added instrumentation/statistics. The SLWE-ALM paper's downsampling/normalization/Ward pipeline is not reproduced. See SOURCE_AUDIT.md.
For Section 4.5: state that the target is an empirical reference distribution, not a known generating distribution; references and discretization are estimated offline from the same clean recordings. Temporal dependence and within-activity nonstationarity violate an ideal IID multinomial interpretation. Alphabet size, sequence length and device differ; IAE is length-dependent and measured in sample units. Only seven subjects support population-level claims. No held-out representation test, parameter sweep, repeated-noise uncertainty, significance test or claim of universal superiority is provided. HY retains an approximate post-jump variance; outside-transition events have different semantics for each method.
The tables and diagnostics are measurements. Manuscript interpretation should be written after reviewing the per-sequence and per-transition evidence; no automatic claim that Skipping is superior is made.

## Figures and reproducibility

figures/ contains equivalent clean/noisy PNG and PDF versions of the full representative sequence, focused first-transition adaptation, sequence IAE distribution and transition IAE distribution. HASC1001 and its first transition were fixed before evaluation. All probability coordinates are shown. Shaded activity bands and dashed transition markers use original annotations.
Reproduction commands are in README.md. frozen_manifest.json records parameter, source, environment and input hashes. validation.json records numerical checks and execution.json records completion. All original data and estimator sources remain unchanged.


## Independent artifact verification and sequence-level transition statistics

Recalculated all 144 saved estimator runs independently from trajectory arrays, raw labels and category frequencies. Maximum discrepancy in full-sequence IAE: 0. Checked 1,560 per-method transition rows, masks, input hashes, alignment, source/data freeze, simplex validity, PRIAE and sample statistics. All checks passed.

The retained pre-evaluation test suites passed 42 tests: 14 skipping, 14 Hammer-Yazidi, 8 four-method/ALM, and 6 HASC-specific tests. See tests_validation.json. Figures were inspected for activity/transition alignment and legibility.

For an across-sequence transition statistic, the following supplemental tables use 18 sequence-level observations. Total transition IAE/sequence sums its annotated 100-sample windows (the same per-run aggregation as the synthetic benchmark). The final two columns instead describe the distribution of each sequence's mean window error. The primary tables above pool 195 transition windows; these different aggregation units are explicitly separated.

### Clean: across-sequence transition statistics

| Method | Mean total transition IAE/sequence | SD total transition IAE/sequence | Mean of sequence means | SD of sequence means |
|---|---:|---:|---:|---:|
| SLWE | 312.3291 | 34.2083 | 28.8375 | 3.0188 |
| SLWE + Skipping | 366.7386 | 65.3958 | 33.8958 | 6.1834 |
| SLWE-ALM | 247.6479 | 41.1244 | 22.8697 | 3.7200 |
| Hammer–Yazidi | 337.6284 | 36.6212 | 31.1784 | 3.2853 |

### Noisy: across-sequence transition statistics

| Method | Mean total transition IAE/sequence | SD total transition IAE/sequence | Mean of sequence means | SD of sequence means |
|---|---:|---:|---:|---:|
| SLWE | 319.8748 | 32.9744 | 29.5291 | 2.8410 |
| SLWE + Skipping | 367.1849 | 58.8077 | 33.9365 | 5.5691 |
| SLWE-ALM | 271.8192 | 37.8888 | 25.1078 | 3.4613 |
| Hammer–Yazidi | 341.6358 | 34.6936 | 31.5329 | 2.9327 |

Numerical-bound detail: all strict-bound excursions occur in Skipping. Its minimum coordinate was -3.774758283725532e-15, maximum 1.0000000000000033, and largest probability-sum error 4.440892098500626e-15. These deviations are at floating-point roundoff scale and below the predeclared 1e-10 tolerance. Their counts are retained; no projection or clipping was applied.

This verification and supplemental aggregation were added after evaluation, without changing estimator parameters, observations, references, transition windows or any run. The verifier records its own SHA-256 and the frozen source checks still pass. Rerun verify_outputs.ps1 after rebuilding the report.
