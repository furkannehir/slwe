# Joint optimization of SLWE partial skipping

All 36 requested configurations were evaluated on the 14 CWRU 0/1 HP development scenarios. Candidate parameters were selected using the frozen development-only rule and locked before exploratory evaluation on CWRU loads 2/3 HP, HASC, EEG and synthetic data. Reused scenarios and recordings are not independent confirmation.

## Method and scoring

The unchanged `PartialSLWESkipping` implementation uses λ=0.99, `p_skip = p_ref + (p_t − p_ref)/(1 − λ^m)` and `p_new = p_t + α(p_skip − p_t)`. The original statistic is the maximum coordinate difference between the newest and oldest of w post-update snapshots, spanning w−1 ordinary updates. Only θ and w are configured; no new gate, cooldown or detector is added. At each trigger, the applied partial estimate becomes the next reference, m=0, and history clears. Monitoring remains coupled to that run’s own estimates, so event times evolve independently.

TV is half-L1 error after the observation update and any jump. IAE sums TV; PRIAE is 100 × (pooled SLWE IAE − pooled method IAE)/pooled SLWE IAE. Real-data targets are inherited offline empirical segment frequencies, not true instantaneous probabilities; synthetic targets are saved latent clean generating probabilities, including noisy runs. References and annotations never enter the estimator.

First100/500 windows start at true annotated boundaries and end at the next regime end or sequence end, using inherited scoring masks. Outside100/500 additionally exclude the first 500 observations. HASC unannotated samples are processed but not scored; noisy HASC retains clean references. EEG retains the original -1 → coordinate 7 input policy and its extra scoring masks. Synthetic regimes last only 300 observations, so nominal 500 windows have 300 observations per transition. No preprocessing, noise or seeds are regenerated.

Pooled IAE/PRIAE weight the original observation exposures. Equal-sequence mean TV and PRIAE are also saved. Jump means weight all triggers, including zero jumps; benefit/harm percentages divide by scored nonzero jumps, with changes within ±1e−12 neutral. No-jump percentages are undefined. `detected100/500` is only a diagnostic for at least one executed skip in the annotated window; it is not an independent detector-accuracy label. Fewer events outside windows do not prove better change detection or stationarity.

## Complete development grid

| ID | α | θ | w | Full IAE | Full % | First100 IAE | First100 % | First500 % | Outside500 IAE | Outside500 % | Skips | Harmful | Harmful % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a005_t025_w10 | 0.050 | 0.025 | 10.000 | 19013.825 | -9.985 | 623.311 | 6.400 | -0.810 | 16304.241 | -13.932 | 10138 | 6986 | 68.909 |
| a005_t050_w10 | 0.050 | 0.050 | 10.000 | 17137.389 | 0.869 | 662.690 | 0.487 | 0.262 | 14341.301 | -0.215 | 585 | 372 | 63.590 |
| a005_t075_w10 | 0.050 | 0.075 | 10.000 | 17260.845 | 0.155 | 665.932 | 0.000 | 0.000 | 14310.481 | 0.000 | 7 | 0 | 0.000 |
| a005_t100_w10 | 0.050 | 0.100 | 10.000 | 17287.576 | 0.000 | 665.932 | 0.000 | 0.000 | 14310.530 | 0.000 | 0 | 0 | — |
| a010_t025_w10 | 0.100 | 0.025 | 10.000 | 20977.490 | -21.344 | 607.014 | 8.848 | -5.355 | 18311.648 | -27.959 | 10256 | 6771 | 66.020 |
| a010_t050_w10 | 0.100 | 0.050 | 10.000 | 17071.086 | 1.252 | 659.867 | 0.911 | 0.485 | 14386.188 | -0.529 | 564 | 365 | 64.716 |
| a010_t075_w10 | 0.100 | 0.075 | 10.000 | 17234.231 | 0.309 | 665.932 | 0.000 | 0.000 | 14310.432 | 0.001 | 7 | 0 | 0.000 |
| a010_t100_w10 | 0.100 | 0.100 | 10.000 | 17287.576 | 0.000 | 665.932 | 0.000 | 0.000 | 14310.530 | 0.000 | 0 | 0 | — |
| a025_t025_w10 | 0.250 | 0.025 | 10.000 | 26726.479 | -54.599 | 596.607 | 10.410 | -21.707 | 23907.220 | -67.060 | 10414 | 6445 | 61.888 |
| a025_t050_w10 | 0.250 | 0.050 | 10.000 | 17014.493 | 1.580 | 653.899 | 1.807 | 0.494 | 14536.497 | -1.579 | 538 | 365 | 67.844 |
| a025_t075_w10 | 0.250 | 0.075 | 10.000 | 17155.092 | 0.766 | 665.932 | 0.000 | 0.000 | 14310.287 | 0.002 | 7 | 0 | 0.000 |
| a025_t100_w10 | 0.250 | 0.100 | 10.000 | 17287.576 | 0.000 | 665.932 | 0.000 | 0.000 | 14310.530 | 0.000 | 0 | 0 | — |
| a005_t025_w20 | 0.050 | 0.025 | 20.000 | 18488.761 | -6.948 | 638.234 | 4.159 | -0.425 | 15675.446 | -9.538 | 8189 | 5953 | 72.695 |
| a005_t050_w20 | 0.050 | 0.050 | 20.000 | 17439.280 | -0.878 | 648.228 | 2.658 | 1.147 | 14646.537 | -2.348 | 2817 | 2201 | 78.133 |
| a005_t075_w20 | 0.050 | 0.075 | 20.000 | 17159.853 | 0.739 | 656.444 | 1.425 | 1.053 | 14317.166 | -0.046 | 571 | 362 | 63.398 |
| a005_t100_w20 | 0.050 | 0.100 | 20.000 | 17238.184 | 0.286 | 665.908 | 0.004 | 0.003 | 14310.282 | 0.002 | 75 | 19 | 25.333 |
| a010_t025_w20 | 0.100 | 0.025 | 20.000 | 19798.148 | -14.522 | 617.864 | 7.218 | -2.394 | 17057.231 | -19.194 | 8231 | 5941 | 72.178 |
| a010_t050_w20 | 0.100 | 0.050 | 20.000 | 17690.093 | -2.328 | 634.469 | 4.725 | 1.376 | 15004.792 | -4.851 | 2826 | 2135 | 75.548 |
| a010_t075_w20 | 0.100 | 0.075 | 20.000 | 17112.187 | 1.015 | 652.330 | 2.043 | 1.378 | 14326.409 | -0.111 | 540 | 355 | 65.741 |
| a010_t100_w20 | 0.100 | 0.100 | 20.000 | 17190.312 | 0.563 | 665.884 | 0.007 | 0.006 | 14310.049 | 0.003 | 75 | 19 | 25.333 |
| a025_t025_w20 | 0.250 | 0.025 | 20.000 | 23839.399 | -37.899 | 588.409 | 11.641 | -12.350 | 21090.274 | -47.376 | 8239 | 5652 | 68.601 |
| a025_t050_w20 | 0.250 | 0.050 | 20.000 | 18828.257 | -8.912 | 606.439 | 8.934 | -0.666 | 16267.750 | -13.677 | 2871 | 2176 | 75.792 |
| a025_t075_w20 | 0.250 | 0.075 | 20.000 | 16966.047 | 1.860 | 640.073 | 3.883 | 2.438 | 14360.748 | -0.351 | 546 | 362 | 66.300 |
| a025_t100_w20 | 0.250 | 0.100 | 20.000 | 17056.587 | 1.336 | 665.811 | 0.018 | 0.015 | 14309.426 | 0.008 | 75 | 19 | 25.333 |
| a005_t025_w40 | 0.050 | 0.025 | 40.000 | 17827.560 | -3.124 | 654.655 | 1.693 | -0.122 | 14938.003 | -4.385 | 4777 | 3754 | 78.585 |
| a005_t050_w40 | 0.050 | 0.050 | 40.000 | 17466.966 | -1.038 | 654.968 | 1.646 | 0.604 | 14587.521 | -1.936 | 2706 | 2212 | 81.744 |
| a005_t075_w40 | 0.050 | 0.075 | 40.000 | 17247.450 | 0.232 | 658.654 | 1.093 | 1.047 | 14373.325 | -0.439 | 1143 | 944 | 82.590 |
| a005_t100_w40 | 0.050 | 0.100 | 40.000 | 17208.008 | 0.460 | 662.153 | 0.568 | 0.614 | 14310.501 | 0.000 | 388 | 268 | 69.072 |
| a010_t025_w40 | 0.100 | 0.025 | 40.000 | 18409.255 | -6.488 | 644.530 | 3.214 | -0.787 | 15580.859 | -8.877 | 4796 | 3768 | 78.565 |
| a010_t050_w40 | 0.100 | 0.050 | 40.000 | 17703.160 | -2.404 | 645.011 | 3.142 | 0.868 | 14899.465 | -4.115 | 2738 | 2254 | 82.323 |
| a010_t075_w40 | 0.100 | 0.075 | 40.000 | 17232.559 | 0.318 | 652.185 | 2.064 | 1.879 | 14445.005 | -0.940 | 1167 | 981 | 84.062 |
| a010_t100_w40 | 0.100 | 0.100 | 40.000 | 17140.335 | 0.852 | 658.639 | 1.095 | 1.051 | 14312.214 | -0.012 | 384 | 268 | 69.792 |
| a025_t025_w40 | 0.250 | 0.025 | 40.000 | 20378.856 | -17.882 | 623.324 | 6.398 | -5.040 | 17627.180 | -23.176 | 4833 | 3688 | 76.309 |
| a025_t050_w40 | 0.250 | 0.050 | 40.000 | 18619.122 | -7.702 | 620.304 | 6.852 | 0.188 | 15954.923 | -11.491 | 2733 | 2197 | 80.388 |
| a025_t075_w40 | 0.250 | 0.075 | 40.000 | 17372.154 | -0.489 | 635.701 | 4.540 | 3.135 | 14744.869 | -3.035 | 1143 | 965 | 84.427 |
| a025_t100_w40 | 0.250 | 0.100 | 40.000 | 17016.050 | 1.571 | 649.894 | 2.408 | 2.261 | 14333.007 | -0.157 | 377 | 268 | 71.088 |

### Development controls

| Method | Full IAE | Full % | First100 % | First500 % | Triggers | Jumps |
| --- | --- | --- | --- | --- | --- | --- |
| a010_t025_w10 | 20977.490 | -21.344 | 8.848 | -5.355 | 10256 | 10256 |
| slwe | 17287.576 | 0.000 | 0.000 | 0.000 | 0 | 0 |
| original | 53791.859 | -211.159 | -20.263 | -102.528 | 11379 | 11379 |
| zero | 17287.576 | 0.000 | 0.000 | 0.000 | 9888 | 0 |

## Frozen candidate selection

Selection mode: `primary_eligibility`. Selection timestamp: `2026-11-16T21:29:40.694352+00:00`. `selection.json` includes hashes of the complete development evidence, eligible and Pareto sets, exact rule and reasons. It existed before evaluation; its checksum is recorded in evaluation execution metadata.

| ID | α | θ | w | Development-only reason |
| --- | --- | --- | --- | --- |
| a025_t050_w40 | 0.250 | 0.050 | 40 | lowest full IAE |
| a025_t050_w20 | 0.250 | 0.050 | 20 | lowest first100 IAE; fewest harmful skips |

Only 2 distinct candidate(s) were selected; duplicate objective representatives were not replaced by extra candidates. This respects “up to three” and avoids adding an unplanned diversity score.

## Exploratory evaluation

### CWRU 2/3 HP exploratory evaluation

| Method | Full IAE | Full % | First100 IAE | First100 % | First500 % | Outside500 % | Triggers | Jumps | Beneficial % | Harmful % | Mean jump TV | Max jump TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a025_t050_w40 | 18266.097 | -7.616 | 569.181 | 7.328 | 0.434 | -11.487 | 2829 | 2829 | 19.300 | 80.559 | 0.030 | 0.153 |
| a025_t050_w20 | 18633.902 | -9.782 | 553.771 | 9.838 | 0.307 | -15.130 | 3178 | 3178 | 26.526 | 73.411 | 0.036 | 0.182 |
| slwe | 16973.474 | 0.000 | 614.192 | 0.000 | 0.000 | 0.000 | 0 | 0 | — | — | 0.000 | 0.000 |
| original | 52774.762 | -210.925 | 816.298 | -32.906 | -109.621 | -240.901 | 11288 | 11288 | 44.942 | 54.970 | 0.349 | 0.904 |
| a010_t025_w10 | 20454.916 | -20.511 | 540.123 | 12.060 | -2.303 | -27.408 | 10147 | 10147 | 35.291 | 64.709 | 0.028 | 0.090 |
| zero | 16973.474 | 0.000 | 614.192 | 0.000 | 0.000 | 0.000 | 9854 | 0 | — | — | 0.000 | 0.000 |

### HASC clean

| Method | Full IAE | Full % | First100 IAE | First100 % | First500 % | Outside500 % | Triggers | Jumps | Beneficial % | Harmful % | Mean jump TV | Max jump TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a025_t050_w40 | 19136.743 | -1.903 | 5053.231 | 10.116 | 6.689 | -18.957 | 3623 | 3623 | 23.875 | 76.125 | 0.048 | 0.158 |
| a025_t050_w20 | 22134.289 | -17.865 | 4813.815 | 14.374 | -1.303 | -50.592 | 6388 | 6388 | 28.777 | 71.223 | 0.079 | 0.196 |
| slwe | 18779.301 | 0.000 | 5621.924 | 0.000 | 0.000 | 0.000 | 0 | 0 | — | — | 0.000 | 0.000 |
| original | 66638.885 | -254.853 | 6601.295 | -17.421 | -156.643 | -443.691 | 12648 | 12648 | 47.501 | 51.336 | 0.498 | 0.904 |
| a010_t025_w10 | 22153.319 | -17.967 | 4838.462 | 13.936 | -1.832 | -49.619 | 13473 | 13473 | 36.684 | 63.316 | 0.043 | 0.090 |
| zero | 18779.301 | 0.000 | 5621.924 | 0.000 | 0.000 | 0.000 | 13641 | 0 | — | — | 0.000 | 0.000 |

### HASC noisy

| Method | Full IAE | Full % | First100 IAE | First100 % | First500 % | Outside500 % | Triggers | Jumps | Beneficial % | Harmful % | Mean jump TV | Max jump TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a025_t050_w40 | 32506.994 | 0.461 | 5294.164 | 8.051 | 3.893 | -4.656 | 3728 | 3728 | 37.081 | 62.919 | 0.041 | 0.136 |
| a025_t050_w20 | 34236.573 | -4.835 | 5092.813 | 11.548 | 0.963 | -13.455 | 6034 | 6034 | 36.257 | 63.743 | 0.069 | 0.184 |
| slwe | 32657.541 | 0.000 | 5757.746 | 0.000 | 0.000 | 0.000 | 0 | 0 | — | — | 0.000 | 0.000 |
| original | 70271.896 | -115.178 | 6609.328 | -14.790 | -83.169 | -158.673 | 13819 | 13819 | 46.927 | 52.769 | 0.452 | 0.904 |
| a010_t025_w10 | 34502.221 | -5.649 | 5104.015 | 11.354 | 0.194 | -14.263 | 13793 | 13793 | 42.625 | 57.375 | 0.038 | 0.087 |
| zero | 32657.541 | 0.000 | 5757.746 | 0.000 | 0.000 | 0.000 | 13829 | 0 | — | — | 0.000 | 0.000 |

### EEG Eye State

| Method | Full IAE | Full % | First100 IAE | First100 % | First500 % | Outside500 % | Triggers | Jumps | Beneficial % | Harmful % | Mean jump TV | Max jump TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a025_t050_w40 | 4831.066 | -14.884 | 969.890 | -18.224 | -16.744 | -12.562 | 313 | 313 | 30.032 | 69.649 | 0.064 | 0.164 |
| a025_t050_w20 | 5121.635 | -21.793 | 1087.086 | -32.509 | -24.848 | -17.690 | 424 | 424 | 35.142 | 64.623 | 0.082 | 0.204 |
| slwe | 4205.182 | 0.000 | 820.384 | 0.000 | 0.000 | 0.000 | 0 | 0 | — | — | 0.000 | 0.000 |
| original | 7070.437 | -68.136 | 1373.963 | -67.478 | -70.657 | -65.119 | 536 | 536 | 51.306 | 45.149 | 0.320 | 0.904 |
| a010_t025_w10 | 4914.276 | -16.862 | 1037.183 | -26.427 | -19.294 | -13.619 | 834 | 834 | 36.211 | 63.669 | 0.039 | 0.090 |
| zero | 4205.182 | 0.000 | 820.384 | 0.000 | 0.000 | 0.000 | 1024 | 0 | — | — | 0.000 | 0.000 |

### Synthetic clean

| Method | Full IAE | Full % | First100 IAE | First100 % | First500 % | Outside500 % | Triggers | Jumps | Beneficial % | Harmful % | Mean jump TV | Max jump TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a025_t050_w40 | 4019.903 | 23.138 | 2268.796 | 10.422 | 23.006 | — | 391 | 391 | 88.491 | 11.509 | 0.044 | 0.127 |
| a025_t050_w20 | 3481.612 | 33.430 | 1914.108 | 24.426 | 33.881 | — | 332 | 332 | 87.048 | 12.952 | 0.067 | 0.158 |
| slwe | 5230.035 | 0.000 | 2532.765 | 0.000 | 0.000 | — | 0 | 0 | — | — | 0.000 | 0.000 |
| original | 2169.436 | 58.520 | 926.399 | 63.423 | 59.545 | — | 556 | 556 | 55.036 | 44.964 | 0.184 | 0.755 |
| a010_t025_w10 | 3529.687 | 32.511 | 1905.754 | 24.756 | 33.439 | — | 897 | 897 | 86.734 | 13.266 | 0.026 | 0.075 |
| zero | 5230.035 | 0.000 | 2532.765 | 0.000 | 0.000 | — | 1310 | 0 | — | — | 0.000 | 0.000 |

### Synthetic noisy

| Method | Full IAE | Full % | First100 IAE | First100 % | First500 % | Outside500 % | Triggers | Jumps | Beneficial % | Harmful % | Mean jump TV | Max jump TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a025_t050_w40 | 6109.511 | 13.481 | 2263.639 | 8.845 | 14.292 | — | 414 | 414 | 87.440 | 12.560 | 0.033 | 0.104 |
| a025_t050_w20 | 5828.472 | 17.461 | 2072.104 | 16.558 | 18.926 | — | 336 | 336 | 90.476 | 9.524 | 0.047 | 0.148 |
| slwe | 7061.440 | 0.000 | 2483.294 | 0.000 | 0.000 | — | 0 | 0 | — | — | 0.000 | 0.000 |
| original | 4502.190 | 36.243 | 1198.564 | 51.735 | 38.246 | — | 1140 | 1140 | 51.930 | 48.070 | 0.195 | 0.700 |
| a010_t025_w10 | 5781.298 | 18.129 | 2042.577 | 17.747 | 19.638 | — | 1099 | 1099 | 76.706 | 23.294 | 0.020 | 0.072 |
| zero | 7061.440 | 0.000 | 2483.294 | 0.000 | 0.000 | — | 1328 | 0 | — | — | 0.000 | 0.000 |

## Initialization and EEG sensitivity

These scores do not restart estimators. All configurations retain the same inputs and masks.

| Group | Policy | Method | IAE | Full % | First100 % | First500 % |
| --- | --- | --- | --- | --- | --- | --- |
| cwru_eval | exclude_first500 | a025_t050_w40 | 17287.895 | -10.286 | 7.328 | 0.434 |
| cwru_eval | exclude_first500 | a025_t050_w20 | 17803.502 | -13.576 | 9.838 | 0.307 |
| cwru_eval | exclude_first500 | slwe | 15675.473 | 0.000 | 0.000 | 0.000 |
| cwru_eval | exclude_first500 | original | 51365.093 | -227.678 | -32.906 | -109.621 |
| cwru_eval | exclude_first500 | a010_t025_w10 | 19575.398 | -24.879 | 12.060 | -2.303 |
| cwru_eval | exclude_first500 | zero | 15675.473 | 0.000 | 0.000 | 0.000 |
| eeg | exclude_unlabeled_scores | a025_t050_w40 | 4820.160 | -14.832 | -18.412 | -16.799 |
| eeg | emc_suffix_3000 | a025_t050_w40 | 3788.819 | -14.328 | -19.603 | -16.006 |
| eeg | exclude_first500 | a025_t050_w40 | 4643.710 | -15.177 | -18.225 | -16.924 |
| eeg | exclude_unlabeled_scores | a025_t050_w20 | 5109.918 | -21.735 | -32.891 | -24.943 |
| eeg | emc_suffix_3000 | a025_t050_w20 | 3985.683 | -20.268 | -33.606 | -23.002 |
| eeg | exclude_first500 | a025_t050_w20 | 4921.738 | -22.073 | -31.965 | -25.000 |
| eeg | exclude_unlabeled_scores | slwe | 4197.584 | 0.000 | 0.000 | 0.000 |
| eeg | emc_suffix_3000 | slwe | 3313.988 | 0.000 | 0.000 | 0.000 |
| eeg | exclude_first500 | slwe | 4031.802 | 0.000 | 0.000 | 0.000 |
| eeg | exclude_unlabeled_scores | original | 7047.272 | -67.889 | -68.104 | -70.869 |
| eeg | emc_suffix_3000 | original | 5462.169 | -64.822 | -70.256 | -66.716 |
| eeg | exclude_first500 | original | 6804.462 | -68.770 | -67.431 | -71.208 |
| eeg | exclude_unlabeled_scores | a010_t025_w10 | 4903.138 | -16.809 | -26.760 | -19.376 |
| eeg | emc_suffix_3000 | a010_t025_w10 | 3824.841 | -15.415 | -27.115 | -17.553 |
| eeg | exclude_first500 | a010_t025_w10 | 4719.995 | -17.069 | -26.058 | -19.373 |
| eeg | exclude_unlabeled_scores | zero | 4197.584 | 0.000 | 0.000 | 0.000 |
| eeg | emc_suffix_3000 | zero | 3313.988 | 0.000 | 0.000 | 0.000 |
| eeg | exclude_first500 | zero | 4031.802 | 0.000 | 0.000 | 0.000 |
| hasc_clean | exclude_first500 | a025_t050_w40 | 18162.657 | -2.356 | 10.116 | 6.689 |
| hasc_clean | exclude_first500 | a025_t050_w20 | 21060.574 | -18.688 | 14.374 | -1.303 |
| hasc_clean | exclude_first500 | slwe | 17744.533 | 0.000 | 0.000 | 0.000 |
| hasc_clean | exclude_first500 | original | 63505.340 | -257.887 | -17.421 | -156.643 |
| hasc_clean | exclude_first500 | a010_t025_w10 | 21060.475 | -18.687 | 13.936 | -1.832 |
| hasc_clean | exclude_first500 | zero | 17744.533 | 0.000 | 0.000 | 0.000 |
| hasc_noisy | exclude_first500 | a025_t050_w40 | 31003.723 | 0.097 | 8.051 | 3.893 |
| hasc_noisy | exclude_first500 | a025_t050_w20 | 32721.642 | -5.439 | 11.548 | 0.963 |
| hasc_noisy | exclude_first500 | slwe | 31033.820 | 0.000 | 0.000 | 0.000 |
| hasc_noisy | exclude_first500 | original | 67248.554 | -116.694 | -14.790 | -83.169 |
| hasc_noisy | exclude_first500 | a010_t025_w10 | 32965.734 | -6.225 | 11.354 | 0.194 |
| hasc_noisy | exclude_first500 | zero | 31033.820 | 0.000 | 0.000 | 0.000 |
| synthetic_clean | exclude_first500 | a025_t050_w40 | 1606.431 | 24.835 | 10.239 | 24.835 |
| synthetic_clean | exclude_first500 | a025_t050_w20 | 1391.045 | 34.913 | 23.919 | 34.913 |
| synthetic_clean | exclude_first500 | slwe | 2137.206 | 0.000 | 0.000 | 0.000 |
| synthetic_clean | exclude_first500 | original | 983.212 | 53.995 | 61.927 | 53.995 |
| synthetic_clean | exclude_first500 | a010_t025_w10 | 1410.048 | 34.024 | 23.992 | 34.024 |
| synthetic_clean | exclude_first500 | zero | 2137.206 | 0.000 | 0.000 | 0.000 |
| synthetic_noisy | exclude_first500 | a025_t050_w40 | 2528.803 | 14.478 | 9.274 | 14.478 |
| synthetic_noisy | exclude_first500 | a025_t050_w20 | 2417.678 | 18.236 | 16.545 | 18.236 |
| synthetic_noisy | exclude_first500 | slwe | 2956.901 | 0.000 | 0.000 | 0.000 |
| synthetic_noisy | exclude_first500 | original | 1985.373 | 32.856 | 52.500 | 32.856 |
| synthetic_noisy | exclude_first500 | a010_t025_w10 | 2398.239 | 18.894 | 18.130 | 18.894 |
| synthetic_noisy | exclude_first500 | zero | 2956.901 | 0.000 | 0.000 | 0.000 |

## Diagnostics and limitations

Complete per-sequence, per-transition and per-event CSVs are retained for both phases. Every run is independently checked for SLWE recurrence, the original trigger schedule, interval counter/reference resets, weighted-histogram full destination, interpolation, matching inputs/masks and simplex validity. Controls match previous saved trajectories and reported metrics; α=0 is exactly SLWE while retaining trigger resets. Per-event CSVs record immediate error changes, TV jumps, counters and event timing. Positive offline error changes are harmful, not evidence used online.

The post-change coverage and first-skip delays in `per_transition.csv` are descriptive. A later event can be unrelated to the annotated boundary; an absent event can reflect an ineffective trigger or a transition that did not create sufficient marginal-estimate change. EEG eye annotations in particular need not indicate a categorical probability change. No IID false-alarm guarantees or independence-based significance claims are made.

Read [FINDINGS.md](FINDINGS.md) for the parameter interactions and recommendations. The representative sequences were fixed before the sweep; plotting components use the largest empirical change at the first annotated transition, not successful method behavior. The average curves truncate each transition at its next regime end; sample counts at each offset are saved. All plots use recorded trajectories, without smoothing.

See [README.md](README.md) for reproduction commands, data provenance, configuration IDs and artifact schemas. Existing experiments, estimator implementations and manuscript files are preserved.
