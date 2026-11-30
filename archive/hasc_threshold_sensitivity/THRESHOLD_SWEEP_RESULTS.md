# HASC threshold sensitivity for fixed partial SLWE skipping

Only the original detector threshold changes. Alpha=.25, w=40 and lambda=.99 remain fixed. Every threshold is an independent free-running call to the existing `PartialSLWESkipping` class; this experiment introduces no gate or new detector. Conventional SLWE and original full skipping (alpha=1, theta=.025, w=10) are controls.

All accuracy targets are the original **clean empirical per-annotated-segment distributions**, also retained for noisy scoring. They are not known true instantaneous probabilities. Online updates receive saved category indices only; annotations and reference distributions enter offline evaluation.

## Protocol, subjects and frozen selection

Development is person101-104 (nine recordings, each clean/noisy); subject-grouped exploratory validation is person105-107 (nine recordings, each clean/noisy). These recordings were examined previously, and inherited per-recording clustering used the whole clean recording. This is not independent confirmation or a newly causal preprocessing pipeline.

The predeclared development-only rule selected **t100, t075**. IDs encode theta in thousandths. Selection was frozen at 2026-11-17T20:59:10.296336+00:00 before the validation sweep. The first choice minimizes pooled clean+noisy full IAE on the eligible Pareto frontier; the second maximizes minimum-condition first100 PRIAE, with duplicates removed. Validation results never reselect a winner.

Eligibility requires, in both development conditions: lower full IAE than theta=.05, positive first100 PRIAE, reduced harmful incidence at age>=300, first200 executed-event coverage of at least half of genuine transitions and at least half of baseline early executed events. The activity requirements are explicit operational preferences, not statistical thresholds or online rules. There is no weighted objective and no fallback winner.

## Full six-threshold accuracy and controls

### development: clean

| Method | Full IAE | Full PRIAE % | First100 % | First200 % | First500 % | No-init500 full % | Outside500/no-init % | Full scored skips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 10040.070 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 |
| original | 36529.424 | -263.836 | -18.545 | -55.658 | -159.559 | -264.739 | -434.126 | 6823 |
| t025 | 10365.790 | -3.244 | 11.408 | 15.532 | 6.819 | -3.547 | -20.241 | 2191 |
| t050 | 10377.054 | -3.356 | 10.758 | 14.251 | 5.994 | -3.701 | -19.315 | 1929 |
| t075 | 10132.886 | -0.924 | 9.843 | 13.057 | 6.516 | -1.241 | -13.734 | 1417 |
| t100 | 9979.871 | 0.600 | 8.066 | 10.717 | 6.007 | 0.425 | -8.566 | 934 |
| t125 | 9872.764 | 1.666 | 6.160 | 8.591 | 5.243 | 1.404 | -4.778 | 624 |
| t150 | 9880.266 | 1.592 | 3.622 | 5.198 | 3.452 | 1.293 | -2.183 | 373 |

### development: noisy

| Method | Full IAE | Full PRIAE % | First100 % | First200 % | First500 % | No-init500 full % | Outside500/no-init % | Full scored skips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 16141.159 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 |
| original | 36970.430 | -129.044 | -16.919 | -42.074 | -86.861 | -129.687 | -183.515 | 7324 |
| t025 | 16178.244 | -0.230 | 9.312 | 10.229 | 3.916 | -0.531 | -6.120 | 2513 |
| t050 | 16170.975 | -0.185 | 8.629 | 9.427 | 3.457 | -0.507 | -5.490 | 1952 |
| t075 | 16017.081 | 0.769 | 7.595 | 8.122 | 3.537 | 0.492 | -3.336 | 1240 |
| t100 | 15920.677 | 1.366 | 5.352 | 6.100 | 3.077 | 1.119 | -1.342 | 736 |
| t125 | 15957.558 | 1.137 | 3.051 | 3.626 | 2.037 | 0.918 | -0.488 | 400 |
| t150 | 16009.367 | 0.816 | 1.489 | 1.956 | 1.170 | 0.630 | -0.048 | 195 |

### validation: clean

| Method | Full IAE | Full PRIAE % | First100 % | First200 % | First500 % | No-init500 full % | Outside500/no-init % | Full scored skips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 8739.231 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 |
| original | 30109.462 | -244.532 | -15.081 | -48.498 | -150.768 | -249.895 | -457.819 | 5823 |
| t025 | 8760.980 | -0.249 | 10.076 | 15.127 | 8.247 | -0.744 | -19.604 | 2021 |
| t050 | 8759.689 | -0.234 | 9.484 | 14.057 | 7.584 | -0.788 | -18.349 | 1694 |
| t075 | 8626.164 | 1.294 | 8.398 | 12.529 | 7.273 | 0.721 | -13.022 | 1215 |
| t100 | 8539.565 | 2.285 | 7.074 | 10.875 | 6.993 | 1.734 | -9.298 | 876 |
| t125 | 8486.907 | 2.887 | 5.691 | 9.014 | 6.313 | 2.450 | -5.654 | 593 |
| t150 | 8494.462 | 2.801 | 4.100 | 6.759 | 5.079 | 2.416 | -3.172 | 335 |

### validation: noisy

| Method | Full IAE | Full PRIAE % | First100 % | First200 % | First500 % | No-init500 full % | Outside500/no-init % | Full scored skips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 16516.382 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 |
| original | 33301.466 | -101.627 | -11.587 | -33.394 | -77.609 | -103.876 | -136.197 | 6491 |
| t025 | 16334.768 | 1.100 | 7.993 | 10.327 | 4.898 | 0.702 | -4.462 | 2467 |
| t050 | 16336.019 | 1.092 | 7.511 | 9.663 | 4.403 | 0.693 | -3.872 | 1775 |
| t075 | 16245.702 | 1.639 | 5.959 | 8.092 | 4.246 | 1.216 | -2.512 | 1127 |
| t100 | 16221.042 | 1.788 | 4.702 | 6.451 | 3.500 | 1.400 | -1.184 | 707 |
| t125 | 16241.799 | 1.662 | 3.385 | 4.948 | 2.843 | 1.362 | -0.461 | 378 |
| t150 | 16300.399 | 1.308 | 2.234 | 3.211 | 2.035 | 1.082 | -0.091 | 163 |

Complete full scores include initialization. `noinit500` removes the first 500 recording observations from scoring without restarting the estimator. `noninitial_segments` additionally excludes each whole recording-initial annotated segment and is reported separately in the CSVs. First100/200/500 and age bins include only genuine activity-label-change segments, clipped to their own annotation end. Outside500 is the scored complement of those strict first500 windows, also excluding recording observations 0-499.

## Exposure and strict segment policy

There are 195 genuine activity-change segments per condition overall, plus 18 recording-initial segments and one same-label annotation boundary, all retained separately. HASC1006 has a six-observation `skip` segment followed by a distinct same-label segment. A short segment never borrows observations from its successor. Original control metrics are independently reproduced under their legacy masks before this new strict analysis; differences in strict windows are deliberate and documented.

| Split | Age | Observations per condition | Segments per condition |
| --- | --- | --- | --- |
| development | 0-99 | 9506.000 | 96.000 |
| development | 100-199 | 9500.000 | 95.000 |
| development | 200-299 | 9500.000 | 95.000 |
| development | 300-499 | 18537.000 | 95.000 |
| development | 500-999 | 39730.000 | 87.000 |
| development | 1000-1999 | 8689.000 | 42.000 |
| development | 2000+ | 75.000 | 2.000 |
| validation | 0-99 | 9900.000 | 99.000 |
| validation | 100-199 | 9900.000 | 99.000 |
| validation | 200-299 | 9900.000 | 99.000 |
| validation | 300-499 | 19800.000 | 99.000 |
| validation | 500-999 | 46420.000 | 99.000 |
| validation | 1000-1999 | 1835.000 | 34.000 |
| validation | 2000+ | 0.000 | 0.000 |

Clean/noisy exposures are identical by design. Missing late bins have undefined errors, never fabricated zeros. The 2000+ tail is sparse; see counts before interpreting its percentages.

## Early activity and late harm: free-running runs

| Split | Noise | Method | First100 skips | First100 coverage | First200 skips | First200 coverage | Material early jumps | Material early coverage | Late harmful /1000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development | clean | t025 | 224 | 0.979 | 405 | 0.990 | 405 | 0.990 | 16.291 |
| development | clean | t050 | 199 | 0.958 | 353 | 0.979 | 353 | 0.979 | 14.754 |
| development | clean | t075 | 168 | 0.948 | 287 | 0.969 | 287 | 0.969 | 10.443 |
| development | clean | t100 | 127 | 0.771 | 209 | 0.885 | 208 | 0.885 | 6.788 |
| development | clean | t125 | 99 | 0.667 | 155 | 0.771 | 152 | 0.771 | 4.476 |
| development | clean | t150 | 82 | 0.615 | 120 | 0.729 | 117 | 0.708 | 2.253 |
| development | noisy | t025 | 230 | 0.990 | 455 | 0.990 | 455 | 0.990 | 15.709 |
| development | noisy | t050 | 202 | 0.979 | 364 | 0.990 | 364 | 0.990 | 12.472 |
| development | noisy | t075 | 159 | 0.896 | 267 | 0.969 | 267 | 0.969 | 8.131 |
| development | noisy | t100 | 110 | 0.708 | 182 | 0.833 | 181 | 0.833 | 4.535 |
| development | noisy | t125 | 79 | 0.594 | 118 | 0.708 | 114 | 0.677 | 2.238 |
| development | noisy | t150 | 52 | 0.448 | 73 | 0.552 | 69 | 0.510 | 0.880 |
| validation | clean | t025 | 214 | 0.949 | 400 | 0.990 | 400 | 0.990 | 14.944 |
| validation | clean | t050 | 181 | 0.848 | 342 | 0.899 | 342 | 0.899 | 12.622 |
| validation | clean | t075 | 155 | 0.808 | 279 | 0.879 | 279 | 0.879 | 8.567 |
| validation | clean | t100 | 126 | 0.737 | 219 | 0.828 | 216 | 0.818 | 5.966 |
| validation | clean | t125 | 106 | 0.606 | 165 | 0.687 | 161 | 0.687 | 3.468 |
| validation | clean | t150 | 78 | 0.525 | 118 | 0.606 | 114 | 0.596 | 1.793 |
| validation | noisy | t025 | 239 | 1.000 | 462 | 1.000 | 462 | 1.000 | 14.973 |
| validation | noisy | t050 | 190 | 0.909 | 351 | 0.960 | 351 | 0.960 | 11.094 |
| validation | noisy | t075 | 149 | 0.798 | 256 | 0.879 | 256 | 0.879 | 7.009 |
| validation | noisy | t100 | 113 | 0.657 | 184 | 0.727 | 180 | 0.727 | 4.085 |
| validation | noisy | t125 | 83 | 0.545 | 129 | 0.606 | 126 | 0.596 | 1.881 |
| validation | noisy | t150 | 51 | 0.364 | 72 | 0.465 | 70 | 0.455 | 0.602 |

Coverage is the fraction of genuine transition segments with an executed event inside the specified strict window. Material jumps have TV displacement >1e-10; exact nonzero execution is the unchanged implementation definition used in the primary counts and frozen selection rule.

## Event strength: hypothesis test by descriptive measurement

An event is beneficial/harmful if its immediate TV change relative to its own ordinary estimate before the jump is below/above the inherited numerical tolerance 1e-10. Neutral events fall within that tolerance. This comparison holds the current observation fixed; it is different from comparison with conventional SLWE.

The next table compares theta=.05 early beneficial events (ages 0-199) with late harmful events (age>=300). The pairwise probability counts all cross-group pairs and gives half weight to ties. It is a descriptive ordering probability, not an IID statistical test or confidence guarantee. Values near .5 indicate little ordering; substantial distribution overlap can coexist with values above .5.

| Split | Noise | Early beneficial n | Late harmful n | Early mean C | Late mean C | P(early > late), half ties |
| --- | --- | --- | --- | --- | --- | --- |
| development | clean | 190 | 989 | 0.116 | 0.084 | 0.662 |
| development | noisy | 224 | 836 | 0.089 | 0.075 | 0.568 |
| validation | clean | 175 | 859 | 0.114 | 0.084 | 0.641 |
| validation | noisy | 214 | 755 | 0.091 | 0.074 | 0.585 |

The full distributions, quartiles, class counts and observation exposure are in `event_distributions.csv`, `event_C_histograms.csv`, `event_C_ECDF.csv` and `event_strength_separation.csv` under each split. They include early (0-199), crossover (200-299), late (>=300) and very-late (>=500) cohorts, per-subject and per-activity results. Late and very-late cohorts overlap and must not be added.

## Fixed-trajectory sensitivity, not actual threshold performance

| Split | Noise | Alternative theta | Early beneficial below % | Late harmful below % | Difference, pp |
| --- | --- | --- | --- | --- | --- |
| development | clean | 0.025 | 0.000 | 0.000 | 0.000 |
| development | clean | 0.050 | 0.000 | 0.000 | 0.000 |
| development | clean | 0.075 | 35.789 | 54.803 | 19.013 |
| development | clean | 0.100 | 50.000 | 75.228 | 25.228 |
| development | clean | 0.125 | 60.000 | 85.339 | 25.339 |
| development | clean | 0.150 | 74.211 | 92.518 | 18.307 |
| development | noisy | 0.025 | 0.000 | 0.000 | 0.000 |
| development | noisy | 0.050 | 0.000 | 0.000 | 0.000 |
| development | noisy | 0.075 | 55.804 | 65.072 | 9.268 |
| development | noisy | 0.100 | 66.518 | 83.612 | 17.095 |
| development | noisy | 0.125 | 78.571 | 92.823 | 14.252 |
| development | noisy | 0.150 | 90.179 | 97.608 | 7.429 |
| validation | clean | 0.025 | 0.000 | 0.000 | 0.000 |
| validation | clean | 0.050 | 0.000 | 0.000 | 0.000 |
| validation | clean | 0.075 | 40.000 | 56.461 | 16.461 |
| validation | clean | 0.100 | 52.000 | 73.690 | 21.690 |
| validation | clean | 0.125 | 63.429 | 84.284 | 20.855 |
| validation | clean | 0.150 | 74.857 | 92.782 | 17.925 |
| validation | noisy | 0.025 | 0.000 | 0.000 | 0.000 |
| validation | noisy | 0.050 | 0.000 | 0.000 | 0.000 |
| validation | noisy | 0.075 | 56.075 | 66.490 | 10.415 |
| validation | noisy | 0.100 | 67.757 | 83.046 | 15.289 |
| validation | noisy | 0.125 | 79.439 | 92.980 | 13.541 |
| validation | noisy | 0.150 | 85.981 | 97.483 | 11.502 |

These percentages ask which recorded theta=.05 events fall below another threshold on that same saved trajectory. They cannot predict later estimates or event schedules, do not introduce a gate, and cannot recover extra theta=.025 candidates. Actual conclusions above use independent runs.

## Reference age, jump size and harmful-event proportion

| Split | Noise | Method | Late observations | Late skips | Harmful | Harmful % | Mean m | Median m | m 90th %ile | Mean jump TV | Mean full gain | Late PRIAE % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| development | clean | t025 | 67031 | 1352 | 1092 | 80.769 | 41.159 | 40.000 | 40.000 | 0.046 | 2.981 | -19.812 |
| development | clean | t050 | 67031 | 1206 | 989 | 82.007 | 45.605 | 40.000 | 55.500 | 0.047 | 2.855 | -19.070 |
| development | clean | t075 | 67031 | 855 | 700 | 81.871 | 62.415 | 46.000 | 86.600 | 0.040 | 2.540 | -13.303 |
| development | clean | t100 | 67031 | 554 | 455 | 82.130 | 88.540 | 57.000 | 134.700 | 0.034 | 2.260 | -8.461 |
| development | clean | t125 | 67031 | 361 | 300 | 83.102 | 133.471 | 62.000 | 251.000 | 0.031 | 2.054 | -4.924 |
| development | clean | t150 | 67031 | 198 | 151 | 76.263 | 212.354 | 97.500 | 518.900 | 0.024 | 1.756 | -2.309 |
| development | noisy | t025 | 67031 | 1580 | 1053 | 66.646 | 42.441 | 40.000 | 45.000 | 0.038 | 2.935 | -5.433 |
| development | noisy | t050 | 67031 | 1206 | 836 | 69.320 | 51.920 | 40.000 | 63.000 | 0.041 | 2.779 | -5.085 |
| development | noisy | t075 | 67031 | 743 | 545 | 73.351 | 73.061 | 51.000 | 114.000 | 0.035 | 2.399 | -3.091 |
| development | noisy | t100 | 67031 | 433 | 304 | 70.208 | 114.554 | 62.000 | 215.800 | 0.028 | 2.060 | -1.354 |
| development | noisy | t125 | 67031 | 222 | 150 | 67.568 | 191.730 | 88.500 | 487.400 | 0.023 | 1.809 | -0.425 |
| development | noisy | t150 | 67031 | 92 | 59 | 64.130 | 386.033 | 211.000 | 1011.000 | 0.013 | 1.394 | -0.057 |
| validation | clean | t025 | 68055 | 1233 | 1017 | 82.482 | 42.800 | 40.000 | 41.000 | 0.042 | 2.966 | -19.192 |
| validation | clean | t050 | 68055 | 1010 | 859 | 85.050 | 49.790 | 40.000 | 69.000 | 0.043 | 2.781 | -17.648 |
| validation | clean | t075 | 68055 | 679 | 583 | 85.862 | 62.720 | 40.000 | 80.000 | 0.045 | 2.624 | -12.956 |
| validation | clean | t100 | 68055 | 469 | 406 | 86.567 | 73.748 | 58.000 | 91.200 | 0.039 | 2.346 | -9.091 |
| validation | clean | t125 | 68055 | 296 | 236 | 79.730 | 96.497 | 66.000 | 145.500 | 0.030 | 2.030 | -5.048 |
| validation | clean | t150 | 68055 | 146 | 122 | 83.562 | 153.959 | 73.000 | 355.000 | 0.030 | 1.864 | -2.813 |
| validation | noisy | t025 | 68055 | 1560 | 1019 | 65.321 | 43.519 | 40.000 | 51.000 | 0.034 | 2.896 | -4.180 |
| validation | noisy | t050 | 68055 | 1076 | 755 | 70.167 | 61.450 | 40.000 | 83.000 | 0.038 | 2.679 | -3.757 |
| validation | noisy | t075 | 68055 | 636 | 477 | 75.000 | 75.577 | 52.000 | 112.000 | 0.037 | 2.418 | -2.205 |
| validation | noisy | t100 | 68055 | 367 | 278 | 75.749 | 93.850 | 63.000 | 138.000 | 0.032 | 2.142 | -1.169 |
| validation | noisy | t125 | 68055 | 173 | 128 | 73.988 | 148.983 | 74.000 | 346.400 | 0.027 | 1.863 | -0.528 |
| validation | noisy | t150 | 68055 | 62 | 41 | 66.129 | 378.968 | 147.500 | 919.600 | 0.019 | 1.528 | -0.070 |

Each threshold changes reference intervals and future state. Higher m generally lowers the remaining extrapolation factor lambda^m/(1-lambda^m), but individual/conditional mean jump magnitudes need not decrease monotonically. Full destination distance, gain, m quantiles and immediate/inherited error sums are in `comparison/event_cohorts.csv`; the exact event state vectors are in the trajectory NPZ files.

At every observation, partial-minus-SLWE state deviation satisfies D_t=.99 D_(t-1)+J_t. Excess TV splits exactly into current immediate change A=TV(after,r)-TV(ordinary,r) and inherited B=TV(ordinary,r)-TV(SLWE,r). Later jumps can replenish a deviation that would otherwise decay. This is an exact measured-error partition, not independent attribution to each past jump.

The paired offline event replay starts from actual before/after states and suppresses all later jumps in both arms for 100/500 observations, clipped to that segment end. It is conditional on the factual event state, not the original free-running estimator; overlapping event effects must not be summed. `event_persistence.csv` reports complete horizons and net effects separately by threshold, class and age cohort.

## Schedules are not filtered baseline event lists

| Split | Noise | Method | Whole-stream executed | Same indices as t050 | New indices absent from t050 |
| --- | --- | --- | --- | --- | --- |
| development | clean | t025 | 2192 | 92 | 2100 |
| development | clean | t050 | 1929 | 1929 | 0 |
| development | clean | t075 | 1418 | 47 | 1371 |
| development | clean | t100 | 934 | 35 | 899 |
| development | clean | t125 | 624 | 20 | 604 |
| development | clean | t150 | 373 | 12 | 361 |
| development | noisy | t025 | 2514 | 119 | 2395 |
| development | noisy | t050 | 1953 | 1953 | 0 |
| development | noisy | t075 | 1241 | 30 | 1211 |
| development | noisy | t100 | 736 | 23 | 713 |
| development | noisy | t125 | 400 | 10 | 390 |
| development | noisy | t150 | 195 | 3 | 192 |
| validation | clean | t025 | 2022 | 67 | 1955 |
| validation | clean | t050 | 1694 | 1694 | 0 |
| validation | clean | t075 | 1215 | 26 | 1189 |
| validation | clean | t100 | 876 | 26 | 850 |
| validation | clean | t125 | 593 | 24 | 569 |
| validation | clean | t150 | 335 | 16 | 319 |
| validation | noisy | t025 | 2468 | 68 | 2400 |
| validation | noisy | t050 | 1775 | 1775 | 0 |
| validation | noisy | t075 | 1127 | 35 | 1092 |
| validation | noisy | t100 | 707 | 22 | 685 |
| validation | noisy | t125 | 378 | 10 | 368 |
| validation | noisy | t150 | 163 | 7 | 156 |

New event indices show that changing theta alters timing and trajectory, not merely retention of baseline events. Whole-stream counts here include any unscored events; metric tables restrict events to the corresponding scored exposure.

## Subject/activity differences and figures

`per_recording_scopes.csv`, `per_subject_scopes.csv`, `per_activity_full.csv` and the corresponding age tables retain all thresholds. Equal-subject sensitivity is in `equal_subject_summary.csv`; it averages subject-specific PRIAEs after pooling recordings within each subject/condition. The frozen selection rule instead pools recording IAE, as declared before results. Subject/noise pairs and repeated events are not independent samples.

Figures are in `plots/` in PNG/PDF. They include full/first100/200/500 and initialization-excluded accuracy versus theta; age PRIAE/harm heatmaps with exposure; age skip rates; class-conditioned C histograms/ECDFs; fixed-trajectory sensitivity; cumulative G with changing segment exposure; and full/zoomed component probabilities with actual events.

Representative recordings are HASC1001 (development) and HASC1010 (validation), the first sorted recording in each split, both clean/noisy. The component has the largest empirical reference change at the first genuine transition, chosen by annotations rather than estimator results. Every plotted estimate is read from the saved exact run, with empirical reference and boundaries labeled. These examples illustrate trajectories; they do not replace aggregate results.

## Reproduction and validation

See [README.md](README.md) for commands, source paths and schemas, [FINDINGS.md](FINDINGS.md) for explicit answers, and `preflight/validation.json`, per-split execution/analysis audits and `final_validation.json` for verification. `frozen_manifest.json` and `selection.json` preserve source/input hashes, rules, selections and development-artifact fingerprints. All previous data, experiment outputs, estimator files and manuscript files remain unchanged.
