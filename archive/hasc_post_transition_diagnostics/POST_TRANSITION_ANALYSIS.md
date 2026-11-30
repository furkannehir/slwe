# Why fixed partial skipping loses HASC accuracy over time

This is a diagnostic analysis of the existing α=0.25, θ=0.05, w=40, λ=0.99 ungated partial-skipping trajectories. No estimator, threshold, preprocessing, noise realization or parameter is modified. All results use the same observations and offline clean empirical segment references as the original HASC experiments. These references are not known true instantaneous distributions.

## Units, short segments and initialization

Age resets at every original annotated segment and every bin is clipped to its own end. Recording-initial segments, actual activity-label changes and same-label annotation boundaries are reported separately. HASC1006 contains a six-observation skip segment followed by a separate 861-observation skip segment. The second is a same-label boundary, not a new activity-label change. It is retained rather than silently dropped or merged. Event tables provide both segment age and time since the last activity-label change.

There are 195 activity-change segments, 18 recording-initial segments and one same-label continuation per condition. Short segments cannot contribute to later age bins. The 2000+ bin has extremely limited support; segment and observation counts accompany all comparisons. Pooled metrics sum IAE across the available original observations; PRIAE=100×(SLWE IAE−partial IAE)/SLWE IAE. The separate equal-subject table does not count clean/noisy recordings as independent replications.

## Strict activity-change segment intervals

### clean

| Age | Observations | Segments | Mean TV SLWE | Mean TV partial | IAE SLWE | IAE partial | PRIAE % | Skips | Harmful | Beneficial | Mean jump TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0-99 | 19406.000 | 195.000 | 0.289 | 0.260 | 5611.634 | 5043.481 | 10.125 | 380.000 | 142.000 | 238.000 | 0.057 |
| 100-199 | 19400.000 | 194.000 | 0.127 | 0.097 | 2463.042 | 1888.251 | 23.337 | 315.000 | 188.000 | 127.000 | 0.053 |
| 200-299 | 19400.000 | 194.000 | 0.067 | 0.068 | 1307.769 | 1317.012 | -0.707 | 305.000 | 250.000 | 55.000 | 0.047 |
| 300-499 | 38337.000 | 194.000 | 0.054 | 0.063 | 2058.028 | 2417.757 | -17.479 | 589.000 | 486.000 | 103.000 | 0.044 |
| 500-999 | 86150.000 | 186.000 | 0.056 | 0.066 | 4798.920 | 5689.457 | -18.557 | 1416.000 | 1190.000 | 226.000 | 0.046 |
| 1000-1999 | 10524.000 | 76.000 | 0.080 | 0.096 | 838.205 | 1008.523 | -20.319 | 210.000 | 171.000 | 39.000 | 0.046 |
| 2000+ | 75.000 | 2.000 | 0.059 | 0.066 | 4.403 | 4.930 | -11.983 | 1.000 | 1.000 | 0.000 | 0.000 |

### noisy

| Age | Observations | Segments | Mean TV SLWE | Mean TV partial | IAE SLWE | IAE partial | PRIAE % | Skips | Harmful | Beneficial | Mean jump TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 0-99 | 19406.000 | 195.000 | 0.296 | 0.272 | 5748.985 | 5285.594 | 8.060 | 392.000 | 114.000 | 278.000 | 0.049 |
| 100-199 | 19400.000 | 194.000 | 0.179 | 0.157 | 3468.972 | 3052.363 | 12.010 | 323.000 | 163.000 | 160.000 | 0.044 |
| 200-299 | 19400.000 | 194.000 | 0.144 | 0.144 | 2793.838 | 2795.320 | -0.053 | 324.000 | 219.000 | 105.000 | 0.040 |
| 300-499 | 38337.000 | 194.000 | 0.135 | 0.141 | 5189.625 | 5391.979 | -3.899 | 622.000 | 434.000 | 188.000 | 0.039 |
| 500-999 | 86150.000 | 186.000 | 0.133 | 0.139 | 11451.405 | 11941.103 | -4.276 | 1440.000 | 1000.000 | 440.000 | 0.039 |
| 1000-1999 | 10524.000 | 76.000 | 0.108 | 0.117 | 1136.071 | 1228.774 | -8.160 | 220.000 | 157.000 | 63.000 | 0.041 |
| 2000+ | 75.000 | 2.000 | 0.102 | 0.107 | 7.613 | 8.035 | -5.543 | 0.000 | 0.000 | 0.000 | — |

The interval IAE is the sum within that non-overlapping interval, not an average of segment PRIAEs. Zero exposure is retained explicitly, with undefined mean/error ratios rather than fabricated zero error. Full initialization and same-label tables are in `results/age_summary.csv`.

## Cumulative advantage and crossing definitions

`G_s(u)=sum_{i=0..u}(TV_partial−TV_SLWE)` is computed separately for each annotated segment. Negative values indicate an accrued advantage. We retain the first negative-to-positive crossing beyond 1e−9, every later crossing, recoveries, final sign, and the positive suffix through segment end. A separate flag requires at least 100 observations of support after sustained loss. Segments that never gain and segments that end before a crossing are not assigned a fake crossing age.

| Condition | Role | Segments | Ever gain | Ever lose gained advantage | Median first loss among crossings | Sustained loss with >=100 remaining | End worse | End better |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| clean | initial | 18 | 18 | 12 | 443.500 | 11 | 12 | 6 |
| clean | activity_change | 195 | 170 | 88 | 351.500 | 77 | 111 | 84 |
| noisy | initial | 18 | 18 | 5 | 817.000 | 2 | 5 | 13 |
| noisy | activity_change | 195 | 173 | 84 | 237.000 | 70 | 100 | 95 |
| clean | same_activity_boundary | 1 | 1 | 1 | 183.000 | 1 | 1 | 0 |
| noisy | same_activity_boundary | 1 | 1 | 1 | 143.000 | 1 | 1 | 0 |
| clean | all_non_initial | 196 | 171 | 89 | 349.000 | 78 | 112 | 84 |
| noisy | all_non_initial | 196 | 174 | 85 | 234.000 | 71 | 101 | 95 |

The pooled accrued curve sums each segment only until its end and retains its final accrued error afterward. Thus its late changes come only from segments that still have observations; ended segments are not dropped from the cumulative total. Pointwise mean TV has a changing contributing population, shown by a separate count curve. A pooled crossing is not the typical individual segment crossing.

| Condition | Role | Segments | Maximum age | Pooled first loss age | Final pooled G | Full segment PRIAE % |
| --- | --- | --- | --- | --- | --- | --- |
| clean | initial | 18 | 1566 | 756.000 | 58.519 | -3.605 |
| clean | activity_change | 195 | 2058 | 942.000 | 287.412 | -1.683 |
| clean | same_activity_boundary | 1 | 860 | 183.000 | 11.511 | -15.554 |
| clean | all_non_initial | 196 | 2058 | 936.000 | 298.923 | -1.742 |
| noisy | initial | 18 | 1566 | — | -65.352 | 2.359 |
| noisy | activity_change | 195 | 2058 | — | -93.343 | 0.313 |
| noisy | same_activity_boundary | 1 | 860 | 143.000 | 8.148 | -9.015 |
| noisy | all_non_initial | 196 | 2058 | — | -85.194 | 0.285 |

## Exact immediate-versus-inherited decomposition

Let p⁻ be the ordinary pre-jump estimate, p⁺ the actual applied estimate, q conventional SLWE, and J=p⁺−p⁻. The saved states satisfy `p⁺_t−q_t = λ(p⁺_{t−1}−q_{t−1}) + J_t`. Between new jumps, the vector deviation decays exactly at λ=0.99. Its half-life is about 69 observations; 95% and 99% attenuation require about 299 and 459 ordinary updates. A persistent difference is therefore continually replenished when jumps recur every few dozen observations.

At every scored observation, excess TV splits exactly into `A=TV(p⁺,r)−TV(p⁻,r)` and `B=TV(p⁻,r)−TV(q,r)`, so total excess is A+B. A is zero outside actual jump times. B is the error difference carried into the ordinary update from all earlier jumps, evaluated against the current target. Summing this identity partitions the actual measured IAE difference; it is not a unique additive causal attribution to individual past jumps because TV is nonlinear.

| Condition | Age | Instantaneous A sum | Inherited B sum | Total excess IAE |
| --- | --- | --- | --- | --- |
| clean | 0-99 | -10.155 | -557.997 | -568.152 |
| clean | 100-199 | 1.250 | -576.041 | -574.791 |
| clean | 200-299 | 7.476 | 1.767 | 9.242 |
| clean | 300-499 | 14.122 | 345.608 | 359.730 |
| clean | 500-999 | 36.159 | 854.379 | 890.537 |
| clean | 1000-1999 | 5.834 | 164.484 | 170.318 |
| clean | 2000+ | 0.000 | 0.527 | 0.528 |
| noisy | 0-99 | -7.705 | -455.686 | -463.391 |
| noisy | 100-199 | 0.581 | -417.190 | -416.610 |
| noisy | 200-299 | 4.028 | -2.546 | 1.482 |
| noisy | 300-499 | 8.626 | 193.728 | 202.354 |
| noisy | 500-999 | 18.062 | 471.636 | 489.698 |
| noisy | 1000-1999 | 3.742 | 88.960 | 92.703 |
| noisy | 2000+ | 0.000 | 0.422 | 0.422 |

## Observation-stream diagnostics

Rolling frequency windows W=20/50/100/200 are trailing, complete and wholly within an annotated segment. Warm-up stays missing. TV is measured both to the inherited clean scoring target and to the actual-condition full-segment frequency, separating noisy-reference mismatch from local variation. Entropy, maximum frequency and concentration are category-label invariant. Raw frequency vectors are saved per recording; category coordinates are never averaged across recordings.

Run lengths are segment-clipped and boundary continuation is flagged. Adjacent-repeat fractions and length-so-far are reported by age bin. Category-indicator Pearson correlations are retained individually, with constant indicators undefined. The aggregate trace correlation uses centered one-hot covariances and variance energies, with pair weighting; it never autocorrelates arbitrary numeric category IDs. Full segments and every age bin are analyzed at lags 1/2/5/10/20/50/100 without crossing boundaries.

| Condition | Age | Complete W100 windows | Mean rolling TV to target | TV to own segment frequency | Normalized entropy | Max frequency | Adjacent repeats |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clean | 0-99 | 194 | 0.125 | 0.125 | 0.512 | 0.660 | 0.878 |
| clean | 100-199 | 19400 | 0.086 | 0.086 | 0.529 | 0.655 | 0.870 |
| clean | 200-299 | 19400 | 0.072 | 0.072 | 0.536 | 0.648 | 0.866 |
| clean | 300-499 | 38337 | 0.070 | 0.070 | 0.540 | 0.646 | 0.864 |
| clean | 500-999 | 86150 | 0.074 | 0.074 | 0.567 | 0.628 | 0.857 |
| clean | 1000-1999 | 10524 | 0.109 | 0.109 | 0.640 | 0.572 | 0.844 |
| clean | 2000+ | 75 | 0.086 | 0.086 | 0.829 | 0.436 | 0.781 |
| noisy | 0-99 | 194 | 0.179 | 0.120 | 0.713 | 0.557 | 0.639 |
| noisy | 100-199 | 19400 | 0.152 | 0.092 | 0.718 | 0.556 | 0.639 |
| noisy | 200-299 | 19400 | 0.150 | 0.082 | 0.726 | 0.549 | 0.635 |
| noisy | 300-499 | 38337 | 0.146 | 0.080 | 0.726 | 0.548 | 0.639 |
| noisy | 500-999 | 86150 | 0.146 | 0.083 | 0.745 | 0.532 | 0.631 |
| noisy | 1000-1999 | 10524 | 0.126 | 0.105 | 0.787 | 0.489 | 0.618 |
| noisy | 2000+ | 75 | 0.133 | 0.087 | 0.937 | 0.364 | 0.479 |

These are descriptive measurements. Large rolling deviations and autocorrelation can arise from stationary dependent processes as well as unlabeled changes; they do not prove drift or provide IID significance guarantees. Activity labels need not define stationary category distributions.

## Offline counterfactuals, not proposed fixes

At predeclared segment ages 0,100,500, an offline intervention preserves the actual earlier prefix and then processes the remaining saved observations with ordinary SLWE updates only. It uses known annotation offsets and is not an online method. Every cutoff is reported, not selected for its result. The matched single-jump replay compares before/after states while suppressing all later jumps in both arms; horizons of 100/500 are clipped to the current segment end. These effects must not be summed as independent contributions to factual G.

| Condition | Role | No new jumps from age | Segments | SLWE IAE | Actual partial IAE | Offline replay IAE | Replay PRIAE % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clean | activity_change | 0 | 195 | 17082.000 | 17369.412 | 16829.042 | 1.481 |
| clean | activity_change | 100 | 195 | 17082.000 | 17369.412 | 15892.320 | 6.965 |
| clean | activity_change | 500 | 195 | 17082.000 | 17369.412 | 16368.737 | 4.176 |
| clean | all_non_initial | 0 | 196 | 17156.011 | 17454.934 | 16902.741 | 1.476 |
| clean | all_non_initial | 100 | 196 | 17156.011 | 17454.934 | 15966.164 | 6.935 |
| clean | all_non_initial | 500 | 196 | 17156.011 | 17454.934 | 16449.966 | 4.115 |
| clean | initial | 0 | 18 | 1623.290 | 1681.809 | 1623.290 | 0.000 |
| clean | initial | 100 | 18 | 1623.290 | 1681.809 | 1502.113 | 7.465 |
| clean | initial | 500 | 18 | 1623.290 | 1681.809 | 1567.538 | 3.434 |
| clean | same_activity_boundary | 0 | 1 | 74.011 | 85.522 | 73.699 | 0.422 |
| clean | same_activity_boundary | 100 | 1 | 74.011 | 85.522 | 73.844 | 0.226 |
| clean | same_activity_boundary | 500 | 1 | 74.011 | 85.522 | 81.229 | -9.753 |
| noisy | activity_change | 0 | 195 | 29796.509 | 29703.167 | 29560.892 | 0.791 |
| noisy | activity_change | 100 | 195 | 29796.509 | 29703.167 | 28874.849 | 3.093 |
| noisy | activity_change | 500 | 195 | 29796.509 | 29703.167 | 29176.931 | 2.079 |
| noisy | all_non_initial | 0 | 196 | 29886.897 | 29801.703 | 29650.923 | 0.790 |
| noisy | all_non_initial | 100 | 196 | 29886.897 | 29801.703 | 28964.332 | 3.087 |
| noisy | all_non_initial | 500 | 196 | 29886.897 | 29801.703 | 29274.988 | 2.047 |
| noisy | initial | 0 | 18 | 2770.643 | 2705.291 | 2770.643 | 0.000 |
| noisy | initial | 100 | 18 | 2770.643 | 2705.291 | 2653.753 | 4.219 |
| noisy | initial | 500 | 18 | 2770.643 | 2705.291 | 2650.333 | 4.342 |
| noisy | same_activity_boundary | 0 | 1 | 90.388 | 98.536 | 90.031 | 0.395 |
| noisy | same_activity_boundary | 100 | 1 | 90.388 | 98.536 | 89.483 | 1.002 |
| noisy | same_activity_boundary | 500 | 1 | 90.388 | 98.536 | 98.057 | -8.485 |

## Comparability with prior transition windows

Original full scores and original merged activity-change windows are reproduced exactly from the saved trajectories. Strict own-segment windows differ only where a legacy window crossed the six-observation annotation into the following same-label segment. The difference is required by this task’s segment-clipping rule, not a preprocessing or scoring-reference change. The old and new exposure counts are retained per recording.

| Recording | Legacy100 N | Strict100 N | Legacy500 N | Strict500 N |
| --- | --- | --- | --- | --- |
| HASC1006_clean | 1100 | 1006 | 5500 | 5006 |
| HASC1006_noisy | 1100 | 1006 | 5500 | 5006 |

## Artifacts and evidence limits

See [README.md](README.md) for reproduction and schemas, [FINDINGS.md](FINDINGS.md) for the measured conclusions, and `results/validation.json` / `final_validation.json` for source/trajectory audits. Per-recording, per-subject, per-activity, per-segment and per-event results are saved. References, labels and future samples enter only offline scoring/diagnostics. No estimator implementation, original data, prior experiment or manuscript is changed. Reused subjects and paired noise conditions are not independent confirmation.
