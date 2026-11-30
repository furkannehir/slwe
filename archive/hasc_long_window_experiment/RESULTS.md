# HASC long-window results

The four methods share categorical observations, references and scoring masks within each stream. Development uses person101–104 and exploratory validation uses person105–107. Full-cohort results pool all 18 recordings within each condition.

Each accuracy cell gives IAE and PRIAE relative to conventional SLWE. Lower IAE and positive PRIAE indicate lower error. Differences between PRIAEs are percentage points (pp). IAE is summed before calculating pooled PRIAE. A dash indicates undefined exposure or statistic.

For interpretation and full-precision artifact links, see [FINDINGS.md](FINDINGS.md) and [README.md](README.md).

## Development

### Clean

#### IAE and PRIAE

| Scoring scope | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | ΔIAE long − .10 |
| --- | --- | --- | --- | --- | --- | --- |
| Full sequence | 106,516 | 10,040.070 (+0.00%) | 10,377.054 (-3.36%) | 9,979.871 (+0.60%) | 10,018.522 (+0.21%) | +38.650 |
| Full, excluding recording indices 0–499 | 102,016 | 9,553.143 (+0.00%) | 9,906.724 (-3.70%) | 9,512.587 (+0.42%) | 9,534.482 (+0.20%) | +21.895 |
| First 100 after a change | 9,506 | 2,821.265 (+0.00%) | 2,517.756 (+10.76%) | 2,593.698 (+8.07%) | 2,821.330 (-0.00231%) | +227.632 |
| First 200 after a change | 19,006 | 4,065.367 (+0.00%) | 3,485.995 (+14.25%) | 3,629.669 (+10.72%) | 4,063.110 (+0.06%) | +433.441 |
| First 500 after a change | 47,043 | 5,893.558 (+0.00%) | 5,540.289 (+5.99%) | 5,539.540 (+6.01%) | 5,874.661 (+0.32%) | +335.121 |
| Outside first 500 | 59,473 | 4,146.512 (+0.00%) | 4,836.766 (-16.65%) | 4,440.331 (-7.09%) | 4,143.861 (+0.06%) | -296.470 |
| Outside first 500, excluding indices 0–499 | 54,973 | 3,659.585 (+0.00%) | 4,366.435 (-19.32%) | 3,973.047 (-8.57%) | 3,659.822 (-0.00646%) | -313.226 |
| Age 500+ after a change | 48,494 | 3,238.883 (+0.00%) | 3,875.256 (-19.65%) | 3,520.548 (-8.70%) | 3,239.122 (-0.00736%) | -281.426 |

#### Genuine activity-change segments

Each method cell gives PRIAE and executed skip count. An age bin ends at its own segment boundary. Initial and same-label segments have their own rows in [age_summary.csv](results/age_summary.csv).

| Age | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | Long − .05 (pp) | Long − .10 (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0-99 | 9,506 | +0.00% / 0 | +10.76% / 199 | +8.07% / 127 | -0.00231% / 46 | -10.76 | -8.07 |
| 100-199 | 9,500 | +0.00% / 0 | +22.17% / 154 | +16.73% / 82 | +0.19% / 30 | -21.99 | -16.54 |
| 200-299 | 9,500 | +0.00% / 0 | -3.95% / 154 | +1.06% / 79 | +1.87% / 28 | +5.82 | +0.81 |
| 300-499 | 18,537 | +0.00% / 0 | -17.43% / 317 | -7.79% / 135 | +0.33% / 3 | +17.76 | +8.12 |
| 500-999 | 39,730 | +0.00% / 0 | -19.81% / 719 | -8.83% / 346 | -0.00921% / 9 | +19.80 | +8.83 |
| 1000-1999 | 8,689 | +0.00% / 0 | -19.09% / 169 | -8.23% / 73 | -0.000477% / 5 | +19.08 | +8.23 |
| 2000+ | 75 | +0.00% / 0 | -11.98% / 1 | +0.01% / 0 | +1.69e-07% / 0 | +11.98 | -0.01 |

#### Executed skips and immediate effects

Rates and event classes use scored observations. Mean reference age and both TV magnitudes use scored executed skips.

| Method | Executed (whole stream) | Executed (scored) | Beneficial | Harmful | Neutral | Harmful / 1,000 | Age 500+ skips | Age 500+ harmful | Age 500+ harmful / 1,000 | Mean m | Mean jump TV | Mean full extrapolation TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0 | 0 | 0 | 0 | 0 | 0.000 | 0 | 0 | 0.000 | — | — | — |
| w=40, θ=.05 | 1,929 | 1,929 | 468 | 1,461 | 0 | 13.716 | 889 | 733 | 15.115 | 55.1 | 0.04879 | 0.19516 |
| w=40, θ=.10 | 934 | 934 | 257 | 675 | 2 | 6.337 | 419 | 344 | 7.094 | 113.1 | 0.04020 | 0.16082 |
| w=200, θ=.30 | 128 | 128 | 87 | 35 | 6 | 0.329 | 14 | 13 | 0.268 | 761.4 | 0.00526 | 0.02103 |

#### First skip after a transition

Delays are conditional on a skip within the same segment. Coverage includes all genuine transitions, including segments shorter than the stated window.

| Method | Skip in first 100 | Skip in first 200 | Skip in first 500 | Skip in segment | No skip in segment | No checks in first 100 | Median delay (obs.) | P90 delay (obs.) | Median delay (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0/96 | 0/96 | 0/96 | 0/96 | 96 | 96 | — | — | — |
| w=40, θ=.05 | 92/96 | 94/96 | 94/96 | 94/96 | 2 | 1 | 22.0 | 48.7 | 0.223 |
| w=40, θ=.10 | 74/96 | 85/96 | 86/96 | 86/96 | 10 | 0 | 32.5 | 110.5 | 0.329 |
| w=200, θ=.30 | 46/96 | 76/96 | 80/96 | 83/96 | 13 | 12 | 85.0 | 189.2 | 0.863 |

#### Detector checks and skip spacing

Gaps are index differences between consecutive executed skips in the same recording. These statistics use the whole stream, including observations outside the scoring mask.

| Method | Eligible C checks | C median | C P90 | Executed C median | Executed C P90 | Min gap | Mean gap | Median gap | P90 gap | Median first skip index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w=40, θ=.05 | 31,101 (29.2%) | 0.0111 | 0.0436 | 0.0704 | 0.1452 | 40 | 55.2 | 40.0 | 56.0 | 39.0 |
| w=40, θ=.10 | 69,838 (65.5%) | 0.0398 | 0.0784 | 0.1055 | 0.1502 | 40 | 113.8 | 55.0 | 158.0 | 39.0 |
| w=200, θ=.30 | 79,281 (74.4%) | 0.0676 | 0.1658 | 0.3045 | 0.4716 | 200 | 773.3 | 795.0 | 1,831.0 | 202.0 |

### Noisy

#### IAE and PRIAE

| Scoring scope | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | ΔIAE long − .10 |
| --- | --- | --- | --- | --- | --- | --- |
| Full sequence | 106,516 | 16,141.159 (+0.00%) | 16,170.975 (-0.18%) | 15,920.677 (+1.37%) | 16,129.910 (+0.07%) | +209.233 |
| Full, excluding recording indices 0–499 | 102,016 | 15,412.743 (+0.00%) | 15,490.921 (-0.51%) | 15,240.297 (+1.12%) | 15,405.513 (+0.05%) | +165.217 |
| First 100 after a change | 9,506 | 2,824.922 (+0.00%) | 2,581.162 (+8.63%) | 2,673.740 (+5.35%) | 2,825.106 (-0.00652%) | +151.366 |
| First 200 after a change | 19,006 | 4,537.865 (+0.00%) | 4,110.096 (+9.43%) | 4,261.074 (+6.10%) | 4,536.924 (+0.02%) | +275.850 |
| First 500 after a change | 47,043 | 8,583.632 (+0.00%) | 8,286.919 (+3.46%) | 8,319.549 (+3.08%) | 8,576.343 (+0.08%) | +256.795 |
| Outside first 500 | 59,473 | 7,557.526 (+0.00%) | 7,884.056 (-4.32%) | 7,601.128 (-0.58%) | 7,553.567 (+0.05%) | -47.562 |
| Outside first 500, excluding indices 0–499 | 54,973 | 6,829.111 (+0.00%) | 7,204.002 (-5.49%) | 6,920.748 (-1.34%) | 6,829.170 (-0.000863%) | -91.578 |
| Age 500+ after a change | 48,494 | 6,180.037 (+0.00%) | 6,515.885 (-5.43%) | 6,270.000 (-1.46%) | 6,180.290 (-0.0041%) | -89.710 |

#### Genuine activity-change segments

Each method cell gives PRIAE and executed skip count. An age bin ends at its own segment boundary. Initial and same-label segments have their own rows in [age_summary.csv](results/age_summary.csv).

| Age | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | Long − .05 (pp) | Long − .10 (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0-99 | 9,506 | +0.00% / 0 | +8.63% / 202 | +5.35% / 110 | -0.00652% / 35 | -8.64 | -5.36 |
| 100-199 | 9,500 | +0.00% / 0 | +10.74% / 162 | +7.33% / 72 | +0.07% / 32 | -10.68 | -7.27 |
| 200-299 | 9,500 | +0.00% / 0 | -1.33% / 163 | +1.18% / 60 | +0.34% / 17 | +1.67 | -0.84 |
| 300-499 | 18,537 | +0.00% / 0 | -4.26% / 312 | -1.12% / 108 | +0.06% / 2 | +4.32 | +1.18 |
| 500-999 | 39,730 | +0.00% / 0 | -4.99% / 718 | -1.40% / 270 | -0.00476% / 5 | +4.98 | +1.40 |
| 1000-1999 | 8,689 | +0.00% / 0 | -8.05% / 176 | -1.78% / 55 | -0.000323% / 2 | +8.04 | +1.78 |
| 2000+ | 75 | +0.00% / 0 | -5.54% / 0 | +0.00922% / 0 | +7.62e-08% / 0 | +5.54 | -0.00922 |

#### Executed skips and immediate effects

Rates and event classes use scored observations. Mean reference age and both TV magnitudes use scored executed skips.

| Method | Executed (whole stream) | Executed (scored) | Beneficial | Harmful | Neutral | Harmful / 1,000 | Age 500+ skips | Age 500+ harmful | Age 500+ harmful / 1,000 | Mean m | Mean jump TV | Mean full extrapolation TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0 | 0 | 0 | 0 | 0 | 0.000 | 0 | 0 | 0.000 | — | — | — |
| w=40, θ=.05 | 1,953 | 1,952 | 719 | 1,233 | 0 | 11.576 | 894 | 623 | 12.847 | 54.4 | 0.04264 | 0.17058 |
| w=40, θ=.10 | 736 | 736 | 291 | 443 | 2 | 4.159 | 325 | 220 | 4.537 | 142.3 | 0.03285 | 0.13139 |
| w=200, θ=.30 | 97 | 97 | 56 | 28 | 13 | 0.263 | 7 | 7 | 0.144 | 1,007.5 | 0.00308 | 0.01233 |

#### First skip after a transition

Delays are conditional on a skip within the same segment. Coverage includes all genuine transitions, including segments shorter than the stated window.

| Method | Skip in first 100 | Skip in first 200 | Skip in first 500 | Skip in segment | No skip in segment | No checks in first 100 | Median delay (obs.) | P90 delay (obs.) | Median delay (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0/96 | 0/96 | 0/96 | 0/96 | 96 | 96 | — | — | — |
| w=40, θ=.05 | 94/96 | 95/96 | 95/96 | 95/96 | 1 | 1 | 25.0 | 54.8 | 0.254 |
| w=40, θ=.10 | 68/96 | 80/96 | 82/96 | 85/96 | 11 | 0 | 36.0 | 137.2 | 0.363 |
| w=200, θ=.30 | 35/96 | 67/96 | 72/96 | 72/96 | 24 | 7 | 109.5 | 192.5 | 1.113 |

#### Detector checks and skip spacing

Gaps are index differences between consecutive executed skips in the same recording. These statistics use the whole stream, including observations outside the scoring mask.

| Method | Eligible C checks | C median | C P90 | Executed C median | Executed C P90 | Min gap | Mean gap | Median gap | P90 gap | Median first skip index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w=40, θ=.05 | 30,171 (28.3%) | 0.0253 | 0.0460 | 0.0603 | 0.1203 | 40 | 54.5 | 40.0 | 66.7 | 39.0 |
| w=40, θ=.10 | 77,564 (72.8%) | 0.0414 | 0.0763 | 0.1047 | 0.1260 | 40 | 138.5 | 60.0 | 257.4 | 39.0 |
| w=200, θ=.30 | 85,450 (80.2%) | 0.0675 | 0.1585 | 0.3038 | 0.3401 | 200 | 1,012.1 | 912.5 | 1,979.0 | 1,029.0 |

## Exploratory validation

### Clean

#### IAE and PRIAE

| Scoring scope | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | ΔIAE long − .10 |
| --- | --- | --- | --- | --- | --- | --- |
| Full sequence | 106,789 | 8,739.231 (+0.00%) | 8,759.689 (-0.23%) | 8,539.565 (+2.28%) | 8,715.452 (+0.27%) | +175.887 |
| Full, excluding recording indices 0–499 | 102,289 | 8,191.390 (+0.00%) | 8,255.934 (-0.79%) | 8,049.363 (+1.73%) | 8,172.827 (+0.23%) | +123.465 |
| First 100 after a change | 9,900 | 2,790.369 (+0.00%) | 2,525.725 (+9.48%) | 2,592.968 (+7.07%) | 2,790.066 (+0.01%) | +197.098 |
| First 200 after a change | 19,800 | 4,009.309 (+0.00%) | 3,445.737 (+14.06%) | 3,573.311 (+10.87%) | 4,007.039 (+0.06%) | +433.728 |
| First 500 after a change | 49,500 | 5,546.914 (+0.00%) | 5,126.213 (+7.58%) | 5,159.010 (+6.99%) | 5,526.589 (+0.37%) | +367.579 |
| Outside first 500 | 57,289 | 3,192.317 (+0.00%) | 3,633.477 (-13.82%) | 3,380.555 (-5.90%) | 3,188.863 (+0.11%) | -191.692 |
| Outside first 500, excluding indices 0–499 | 52,789 | 2,644.476 (+0.00%) | 3,129.721 (-18.35%) | 2,890.353 (-9.30%) | 2,646.238 (-0.07%) | -244.115 |
| Age 500+ after a change | 48,255 | 2,402.644 (+0.00%) | 2,827.654 (-17.69%) | 2,620.068 (-9.05%) | 2,404.323 (-0.07%) | -215.745 |

#### Genuine activity-change segments

Each method cell gives PRIAE and executed skip count. An age bin ends at its own segment boundary. Initial and same-label segments have their own rows in [age_summary.csv](results/age_summary.csv).

| Age | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | Long − .05 (pp) | Long − .10 (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0-99 | 9,900 | +0.00% / 0 | +9.48% / 181 | +7.07% / 126 | +0.01% / 38 | -9.47 | -7.06 |
| 100-199 | 9,900 | +0.00% / 0 | +24.52% / 161 | +19.57% / 93 | +0.16% / 14 | -24.36 | -19.41 |
| 200-299 | 9,900 | +0.00% / 0 | +2.88% / 151 | +5.83% / 74 | +2.43% / 31 | -0.45 | -3.40 |
| 300-499 | 19,800 | +0.00% / 0 | -17.54% / 272 | -9.20% / 133 | +0.32% / 5 | +17.86 | +9.52 |
| 500-999 | 46,420 | +0.00% / 0 | -17.13% / 697 | -8.39% / 316 | -0.07% / 4 | +17.06 | +8.32 |
| 1000-1999 | 1,835 | +0.00% / 0 | -25.69% / 41 | -18.50% / 20 | -0.02% / 5 | +25.67 | +18.48 |
| 2000+ | 0 | — | — | — | — | — | — |

#### Executed skips and immediate effects

Rates and event classes use scored observations. Mean reference age and both TV magnitudes use scored executed skips.

| Method | Executed (whole stream) | Executed (scored) | Beneficial | Harmful | Neutral | Harmful / 1,000 | Age 500+ skips | Age 500+ harmful | Age 500+ harmful / 1,000 | Mean m | Mean jump TV | Mean full extrapolation TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0 | 0 | 0 | 0 | 0 | 0.000 | 0 | 0 | 0.000 | — | — | — |
| w=40, θ=.05 | 1,694 | 1,694 | 397 | 1,297 | 0 | 12.145 | 738 | 629 | 13.035 | 62.4 | 0.04661 | 0.18643 |
| w=40, θ=.10 | 876 | 876 | 217 | 656 | 3 | 6.143 | 336 | 285 | 5.906 | 113.4 | 0.04333 | 0.17332 |
| w=200, θ=.30 | 105 | 105 | 76 | 25 | 4 | 0.234 | 9 | 8 | 0.166 | 739.8 | 0.00693 | 0.02771 |

#### First skip after a transition

Delays are conditional on a skip within the same segment. Coverage includes all genuine transitions, including segments shorter than the stated window.

| Method | Skip in first 100 | Skip in first 200 | Skip in first 500 | Skip in segment | No skip in segment | No checks in first 100 | Median delay (obs.) | P90 delay (obs.) | Median delay (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0/99 | 0/99 | 0/99 | 0/99 | 99 | 99 | — | — | — |
| w=40, θ=.05 | 84/99 | 89/99 | 91/99 | 91/99 | 8 | 0 | 27.0 | 63.0 | 0.270 |
| w=40, θ=.10 | 73/99 | 82/99 | 83/99 | 83/99 | 16 | 0 | 31.0 | 113.8 | 0.310 |
| w=200, θ=.30 | 38/99 | 52/99 | 62/99 | 64/99 | 35 | 7 | 78.5 | 256.6 | 0.798 |

#### Detector checks and skip spacing

Gaps are index differences between consecutive executed skips in the same recording. These statistics use the whole stream, including observations outside the scoring mask.

| Method | Eligible C checks | C median | C P90 | Executed C median | Executed C P90 | Min gap | Mean gap | Median gap | P90 gap | Median first skip index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w=40, θ=.05 | 40,496 (37.9%) | 0.0066 | 0.0405 | 0.0685 | 0.1479 | 40 | 62.5 | 40.0 | 68.0 | 39.0 |
| w=40, θ=.10 | 72,312 (67.7%) | 0.0301 | 0.0737 | 0.1057 | 0.1575 | 40 | 114.1 | 56.0 | 111.4 | 39.0 |
| w=200, θ=.30 | 83,518 (78.2%) | 0.0518 | 0.1452 | 0.3054 | 0.5033 | 200 | 931.1 | 802.5 | 1,840.0 | 199.0 |

### Noisy

#### IAE and PRIAE

| Scoring scope | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | ΔIAE long − .10 |
| --- | --- | --- | --- | --- | --- | --- |
| Full sequence | 106,789 | 16,516.382 (+0.00%) | 16,336.019 (+1.09%) | 16,221.042 (+1.79%) | 16,503.773 (+0.08%) | +282.731 |
| Full, excluding recording indices 0–499 | 102,289 | 15,621.077 (+0.00%) | 15,512.803 (+0.69%) | 15,402.352 (+1.40%) | 15,611.631 (+0.06%) | +209.279 |
| First 100 after a change | 9,900 | 2,924.062 (+0.00%) | 2,704.432 (+7.51%) | 2,786.574 (+4.70%) | 2,923.837 (+0.00771%) | +137.263 |
| First 200 after a change | 19,800 | 4,680.092 (+0.00%) | 4,227.861 (+9.66%) | 4,378.175 (+6.45%) | 4,678.957 (+0.02%) | +300.782 |
| First 500 after a change | 49,500 | 8,617.788 (+0.00%) | 8,238.336 (+4.40%) | 8,316.125 (+3.50%) | 8,608.162 (+0.11%) | +292.036 |
| Outside first 500 | 57,289 | 7,898.594 (+0.00%) | 8,097.683 (-2.52%) | 7,904.916 (-0.08%) | 7,895.611 (+0.04%) | -9.305 |
| Outside first 500, excluding indices 0–499 | 52,789 | 7,003.289 (+0.00%) | 7,274.466 (-3.87%) | 7,086.226 (-1.18%) | 7,003.469 (-0.00257%) | -82.757 |
| Age 500+ after a change | 48,255 | 6,415.053 (+0.00%) | 6,662.027 (-3.85%) | 6,487.936 (-1.14%) | 6,415.394 (-0.00532%) | -72.542 |

#### Genuine activity-change segments

Each method cell gives PRIAE and executed skip count. An age bin ends at its own segment boundary. Initial and same-label segments have their own rows in [age_summary.csv](results/age_summary.csv).

| Age | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | Long − .05 (pp) | Long − .10 (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0-99 | 9,900 | +0.00% / 0 | +7.51% / 190 | +4.70% / 113 | +0.00771% / 30 | -7.50 | -4.69 |
| 100-199 | 9,900 | +0.00% / 0 | +13.25% / 161 | +9.36% / 71 | +0.05% / 14 | -13.19 | -9.31 |
| 200-299 | 9,900 | +0.00% / 0 | +1.26% / 161 | +2.30% / 62 | +0.48% / 17 | -0.78 | -1.82 |
| 300-499 | 19,800 | +0.00% / 0 | -3.52% / 310 | -1.25% / 104 | +0.07% / 4 | +3.60 | +1.32 |
| 500-999 | 46,420 | +0.00% / 0 | -3.67% / 722 | -1.01% / 246 | -0.00544% / 2 | +3.67 | +1.01 |
| 1000-1999 | 1,835 | +0.00% / 0 | -8.61% / 44 | -4.41% / 17 | -0.00207% / 3 | +8.61 | +4.41 |
| 2000+ | 0 | — | — | — | — | — | — |

#### Executed skips and immediate effects

Rates and event classes use scored observations. Mean reference age and both TV magnitudes use scored executed skips.

| Method | Executed (whole stream) | Executed (scored) | Beneficial | Harmful | Neutral | Harmful / 1,000 | Age 500+ skips | Age 500+ harmful | Age 500+ harmful / 1,000 | Mean m | Mean jump TV | Mean full extrapolation TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0 | 0 | 0 | 0 | 0 | 0.000 | 0 | 0 | 0.000 | — | — | — |
| w=40, θ=.05 | 1,775 | 1,775 | 663 | 1,112 | 0 | 10.413 | 766 | 534 | 11.066 | 59.8 | 0.03978 | 0.15910 |
| w=40, θ=.10 | 707 | 707 | 251 | 451 | 5 | 4.223 | 263 | 199 | 4.124 | 140.2 | 0.03665 | 0.14659 |
| w=200, θ=.30 | 73 | 73 | 50 | 16 | 7 | 0.150 | 5 | 5 | 0.104 | 873.5 | 0.00465 | 0.01858 |

#### First skip after a transition

Delays are conditional on a skip within the same segment. Coverage includes all genuine transitions, including segments shorter than the stated window.

| Method | Skip in first 100 | Skip in first 200 | Skip in first 500 | Skip in segment | No skip in segment | No checks in first 100 | Median delay (obs.) | P90 delay (obs.) | Median delay (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0/99 | 0/99 | 0/99 | 0/99 | 99 | 99 | — | — | — |
| w=40, θ=.05 | 90/99 | 95/99 | 98/99 | 99/99 | 0 | 0 | 25.0 | 69.8 | 0.255 |
| w=40, θ=.10 | 65/99 | 72/99 | 76/99 | 77/99 | 22 | 0 | 29.0 | 122.4 | 0.295 |
| w=200, θ=.30 | 30/99 | 44/99 | 49/99 | 50/99 | 49 | 4 | 69.5 | 209.7 | 0.708 |

#### Detector checks and skip spacing

Gaps are index differences between consecutive executed skips in the same recording. These statistics use the whole stream, including observations outside the scoring mask.

| Method | Eligible C checks | C median | C P90 | Executed C median | Executed C P90 | Min gap | Mean gap | Median gap | P90 gap | Median first skip index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w=40, θ=.05 | 37,371 (35.0%) | 0.0244 | 0.0438 | 0.0588 | 0.1206 | 40 | 59.9 | 40.0 | 79.0 | 39.0 |
| w=40, θ=.10 | 78,877 (73.9%) | 0.0348 | 0.0734 | 0.1050 | 0.1307 | 40 | 141.4 | 60.5 | 184.0 | 39.0 |
| w=200, θ=.30 | 89,289 (83.6%) | 0.0573 | 0.1457 | 0.3048 | 0.3719 | 200 | 1,140.9 | 869.5 | 2,587.4 | 1,027.0 |

## Full cohort (descriptive)

### Clean

#### IAE and PRIAE

| Scoring scope | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | ΔIAE long − .10 |
| --- | --- | --- | --- | --- | --- | --- |
| Full sequence | 213,305 | 18,779.301 (+0.00%) | 19,136.743 (-1.90%) | 18,519.436 (+1.38%) | 18,733.974 (+0.24%) | +214.538 |
| Full, excluding recording indices 0–499 | 204,305 | 17,744.533 (+0.00%) | 18,162.657 (-2.36%) | 17,561.950 (+1.03%) | 17,707.309 (+0.21%) | +145.360 |
| First 100 after a change | 19,406 | 5,611.634 (+0.00%) | 5,043.481 (+10.12%) | 5,186.666 (+7.57%) | 5,611.396 (+0.00423%) | +424.730 |
| First 200 after a change | 38,806 | 8,074.675 (+0.00%) | 6,931.732 (+14.15%) | 7,202.980 (+10.80%) | 8,070.149 (+0.06%) | +867.169 |
| First 500 after a change | 96,543 | 11,440.472 (+0.00%) | 10,666.501 (+6.77%) | 10,698.550 (+6.49%) | 11,401.250 (+0.34%) | +702.700 |
| Outside first 500 | 116,762 | 7,338.829 (+0.00%) | 8,470.242 (-15.42%) | 7,820.886 (-6.57%) | 7,332.724 (+0.08%) | -488.163 |
| Outside first 500, excluding indices 0–499 | 107,762 | 6,304.061 (+0.00%) | 7,496.156 (-18.91%) | 6,863.400 (-8.87%) | 6,306.059 (-0.03%) | -557.341 |
| Age 500+ after a change | 96,749 | 5,641.527 (+0.00%) | 6,702.911 (-18.81%) | 6,140.616 (-8.85%) | 5,643.445 (-0.03%) | -497.171 |

#### Genuine activity-change segments

Each method cell gives PRIAE and executed skip count. An age bin ends at its own segment boundary. Initial and same-label segments have their own rows in [age_summary.csv](results/age_summary.csv).

| Age | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | Long − .05 (pp) | Long − .10 (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0-99 | 19,406 | +0.00% / 0 | +10.12% / 380 | +7.57% / 253 | +0.00423% / 84 | -10.12 | -7.57 |
| 100-199 | 19,400 | +0.00% / 0 | +23.34% / 315 | +18.14% / 175 | +0.17% / 44 | -23.16 | -17.96 |
| 200-299 | 19,400 | +0.00% / 0 | -0.71% / 305 | +3.33% / 153 | +2.14% / 59 | +2.84 | -1.19 |
| 300-499 | 38,337 | +0.00% / 0 | -17.48% / 589 | -8.42% / 268 | +0.33% / 8 | +17.81 | +8.75 |
| 500-999 | 86,150 | +0.00% / 0 | -18.56% / 1,416 | -8.63% / 662 | -0.04% / 13 | +18.52 | +8.59 |
| 1000-1999 | 10,524 | +0.00% / 0 | -20.32% / 210 | -10.15% / 93 | -0.00379% / 10 | +20.32 | +10.15 |
| 2000+ | 75 | +0.00% / 0 | -11.98% / 1 | +0.01% / 0 | +1.69e-07% / 0 | +11.98 | -0.01 |

#### Executed skips and immediate effects

Rates and event classes use scored observations. Mean reference age and both TV magnitudes use scored executed skips.

| Method | Executed (whole stream) | Executed (scored) | Beneficial | Harmful | Neutral | Harmful / 1,000 | Age 500+ skips | Age 500+ harmful | Age 500+ harmful / 1,000 | Mean m | Mean jump TV | Mean full extrapolation TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0 | 0 | 0 | 0 | 0 | 0.000 | 0 | 0 | 0.000 | — | — | — |
| w=40, θ=.05 | 3,623 | 3,623 | 865 | 2,758 | 0 | 12.930 | 1,627 | 1,362 | 14.078 | 58.5 | 0.04777 | 0.19108 |
| w=40, θ=.10 | 1,810 | 1,810 | 474 | 1,331 | 5 | 6.240 | 755 | 629 | 6.501 | 113.2 | 0.04172 | 0.16687 |
| w=200, θ=.30 | 233 | 233 | 163 | 60 | 10 | 0.281 | 23 | 21 | 0.217 | 751.6 | 0.00601 | 0.02404 |

#### First skip after a transition

Delays are conditional on a skip within the same segment. Coverage includes all genuine transitions, including segments shorter than the stated window.

| Method | Skip in first 100 | Skip in first 200 | Skip in first 500 | Skip in segment | No skip in segment | No checks in first 100 | Median delay (obs.) | P90 delay (obs.) | Median delay (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0/195 | 0/195 | 0/195 | 0/195 | 195 | 195 | — | — | — |
| w=40, θ=.05 | 176/195 | 183/195 | 185/195 | 185/195 | 10 | 1 | 24.0 | 53.6 | 0.245 |
| w=40, θ=.10 | 147/195 | 167/195 | 169/195 | 169/195 | 26 | 0 | 31.0 | 114.0 | 0.316 |
| w=200, θ=.30 | 84/195 | 128/195 | 142/195 | 147/195 | 48 | 19 | 81.0 | 219.0 | 0.825 |

#### Detector checks and skip spacing

Gaps are index differences between consecutive executed skips in the same recording. These statistics use the whole stream, including observations outside the scoring mask.

| Method | Eligible C checks | C median | C P90 | Executed C median | Executed C P90 | Min gap | Mean gap | Median gap | P90 gap | Median first skip index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w=40, θ=.05 | 71,597 (33.6%) | 0.0086 | 0.0417 | 0.0695 | 0.1466 | 40 | 58.6 | 40.0 | 61.0 | 39.0 |
| w=40, θ=.10 | 142,150 (66.6%) | 0.0347 | 0.0764 | 0.1056 | 0.1543 | 40 | 114.0 | 55.0 | 129.0 | 39.0 |
| w=200, θ=.30 | 162,799 (76.3%) | 0.0595 | 0.1557 | 0.3049 | 0.4887 | 200 | 843.8 | 798.0 | 1,836.6 | 199.0 |

### Noisy

#### IAE and PRIAE

| Scoring scope | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | ΔIAE long − .10 |
| --- | --- | --- | --- | --- | --- | --- |
| Full sequence | 213,305 | 32,657.541 (+0.00%) | 32,506.994 (+0.46%) | 32,141.719 (+1.58%) | 32,633.683 (+0.07%) | +491.965 |
| Full, excluding recording indices 0–499 | 204,305 | 31,033.820 (+0.00%) | 31,003.723 (+0.10%) | 30,642.648 (+1.26%) | 31,017.144 (+0.05%) | +374.496 |
| First 100 after a change | 19,406 | 5,748.985 (+0.00%) | 5,285.594 (+8.06%) | 5,460.314 (+5.02%) | 5,748.943 (+0.00072%) | +288.629 |
| First 200 after a change | 38,806 | 9,217.957 (+0.00%) | 8,337.956 (+9.55%) | 8,639.249 (+6.28%) | 9,215.881 (+0.02%) | +576.632 |
| First 500 after a change | 96,543 | 17,201.420 (+0.00%) | 16,525.255 (+3.93%) | 16,635.674 (+3.29%) | 17,184.505 (+0.10%) | +548.831 |
| Outside first 500 | 116,762 | 15,456.121 (+0.00%) | 15,981.739 (-3.40%) | 15,506.045 (-0.32%) | 15,449.178 (+0.04%) | -56.867 |
| Outside first 500, excluding indices 0–499 | 107,762 | 13,832.400 (+0.00%) | 14,478.468 (-4.67%) | 14,006.974 (-1.26%) | 13,832.639 (-0.00173%) | -174.335 |
| Age 500+ after a change | 96,749 | 12,595.089 (+0.00%) | 13,177.912 (-4.63%) | 12,757.936 (-1.29%) | 12,595.684 (-0.00472%) | -162.252 |

#### Genuine activity-change segments

Each method cell gives PRIAE and executed skip count. An age bin ends at its own segment boundary. Initial and same-label segments have their own rows in [age_summary.csv](results/age_summary.csv).

| Age | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | Long − .05 (pp) | Long − .10 (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 0-99 | 19,406 | +0.00% / 0 | +8.06% / 392 | +5.02% / 223 | +0.00072% / 65 | -8.06 | -5.02 |
| 100-199 | 19,400 | +0.00% / 0 | +12.01% / 323 | +8.36% / 143 | +0.06% / 46 | -11.95 | -8.30 |
| 200-299 | 19,400 | +0.00% / 0 | -0.05% / 324 | +1.73% / 122 | +0.41% / 34 | +0.46 | -1.32 |
| 300-499 | 38,337 | +0.00% / 0 | -3.90% / 622 | -1.18% / 212 | +0.07% / 6 | +3.97 | +1.25 |
| 500-999 | 86,150 | +0.00% / 0 | -4.28% / 1,440 | -1.19% / 516 | -0.00513% / 7 | +4.27 | +1.19 |
| 1000-1999 | 10,524 | +0.00% / 0 | -8.16% / 220 | -2.31% / 72 | -0.000678% / 5 | +8.16 | +2.31 |
| 2000+ | 75 | +0.00% / 0 | -5.54% / 0 | +0.00922% / 0 | +7.62e-08% / 0 | +5.54 | -0.00922 |

#### Executed skips and immediate effects

Rates and event classes use scored observations. Mean reference age and both TV magnitudes use scored executed skips.

| Method | Executed (whole stream) | Executed (scored) | Beneficial | Harmful | Neutral | Harmful / 1,000 | Age 500+ skips | Age 500+ harmful | Age 500+ harmful / 1,000 | Mean m | Mean jump TV | Mean full extrapolation TV |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0 | 0 | 0 | 0 | 0 | 0.000 | 0 | 0 | 0.000 | — | — | — |
| w=40, θ=.05 | 3,728 | 3,727 | 1,382 | 2,345 | 0 | 10.994 | 1,660 | 1,157 | 11.959 | 57.0 | 0.04128 | 0.16511 |
| w=40, θ=.10 | 1,443 | 1,443 | 542 | 894 | 7 | 4.191 | 588 | 419 | 4.331 | 141.2 | 0.03471 | 0.13884 |
| w=200, θ=.30 | 170 | 170 | 106 | 44 | 20 | 0.206 | 12 | 12 | 0.124 | 950.0 | 0.00375 | 0.01501 |

#### First skip after a transition

Delays are conditional on a skip within the same segment. Coverage includes all genuine transitions, including segments shorter than the stated window.

| Method | Skip in first 100 | Skip in first 200 | Skip in first 500 | Skip in segment | No skip in segment | No checks in first 100 | Median delay (obs.) | P90 delay (obs.) | Median delay (s) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 0/195 | 0/195 | 0/195 | 0/195 | 195 | 195 | — | — | — |
| w=40, θ=.05 | 184/195 | 190/195 | 193/195 | 194/195 | 1 | 1 | 25.0 | 62.1 | 0.254 |
| w=40, θ=.10 | 133/195 | 152/195 | 158/195 | 162/195 | 33 | 0 | 32.0 | 125.7 | 0.326 |
| w=200, θ=.30 | 65/195 | 111/195 | 121/195 | 122/195 | 73 | 11 | 89.0 | 193.9 | 0.896 |

#### Detector checks and skip spacing

Gaps are index differences between consecutive executed skips in the same recording. These statistics use the whole stream, including observations outside the scoring mask.

| Method | Eligible C checks | C median | C P90 | Executed C median | Executed C P90 | Min gap | Mean gap | Median gap | P90 gap | Median first skip index |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| w=40, θ=.05 | 67,542 (31.7%) | 0.0248 | 0.0448 | 0.0594 | 0.1205 | 40 | 57.0 | 40.0 | 74.0 | 39.0 |
| w=40, θ=.10 | 156,441 (73.3%) | 0.0381 | 0.0750 | 0.1048 | 0.1288 | 40 | 139.9 | 60.0 | 243.6 | 39.0 |
| w=200, θ=.30 | 174,739 (81.9%) | 0.0621 | 0.1525 | 0.3040 | 0.3516 | 200 | 1,066.3 | 892.0 | 2,015.8 | 1,028.0 |

## Direct comparisons

### Early benefit relative to the previous setting

| Cohort | Condition | Window | .05 PRIAE (%) | .10 PRIAE (%) | Long PRIAE (%) | Long − .10 (pp) | Long share of .10 gain (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Development | clean | first100 | +10.76 | +8.07 | -0.00231 | -8.07 | -0.03 |
| Development | clean | first200 | +14.25 | +10.72 | +0.06 | -10.66 | +0.52 |
| Development | clean | first500 | +5.99 | +6.01 | +0.32 | -5.69 | +5.34 |
| Development | noisy | first100 | +8.63 | +5.35 | -0.00652 | -5.36 | -0.12 |
| Development | noisy | first200 | +9.43 | +6.10 | +0.02 | -6.08 | +0.34 |
| Development | noisy | first500 | +3.46 | +3.08 | +0.08 | -2.99 | +2.76 |
| Exploratory validation | clean | first100 | +9.48 | +7.07 | +0.01 | -7.06 | +0.15 |
| Exploratory validation | clean | first200 | +14.06 | +10.87 | +0.06 | -10.82 | +0.52 |
| Exploratory validation | clean | first500 | +7.58 | +6.99 | +0.37 | -6.63 | +5.24 |
| Exploratory validation | noisy | first100 | +7.51 | +4.70 | +0.00771 | -4.69 | +0.16 |
| Exploratory validation | noisy | first200 | +9.66 | +6.45 | +0.02 | -6.43 | +0.38 |
| Exploratory validation | noisy | first500 | +4.40 | +3.50 | +0.11 | -3.39 | +3.19 |
| Full cohort (descriptive) | clean | first100 | +10.12 | +7.57 | +0.00423 | -7.57 | +0.06 |
| Full cohort (descriptive) | clean | first200 | +14.15 | +10.80 | +0.06 | -10.74 | +0.52 |
| Full cohort (descriptive) | clean | first500 | +6.77 | +6.49 | +0.34 | -6.14 | +5.29 |
| Full cohort (descriptive) | noisy | first100 | +8.06 | +5.02 | +0.00072 | -5.02 | +0.01 |
| Full cohort (descriptive) | noisy | first200 | +9.55 | +6.28 | +0.02 | -6.26 | +0.36 |
| Full cohort (descriptive) | noisy | first500 | +3.93 | +3.29 | +0.10 | -3.19 | +2.99 |

### Observed schedule overlap

An index matches only within the same recording and condition.

| Condition | Comparator | Shared executed indices | Long only | Comparator only |
| --- | --- | --- | --- | --- |
| clean | w=40, θ=.05 | 10 | 223 | 3,613 |
| clean | w=40, θ=.10 | 5 | 228 | 1,805 |
| noisy | w=40, θ=.05 | 4 | 166 | 3,724 |
| noisy | w=40, θ=.10 | 3 | 167 | 1,440 |

### Paired transition coverage and delay

Paired delays are long-window age minus comparator age, among transitions reached by both methods in the specified window. Positive values mean a later long-window skip.

| Condition | Comparator | Window | Both | Long only | Comparator only | Neither | Median paired delay difference |
| --- | --- | --- | --- | --- | --- | --- | --- |
| clean | w=40, θ=.05 | first100 | 82 | 2 | 94 | 17 | +34.5 |
| clean | w=40, θ=.05 | first200 | 126 | 2 | 57 | 10 | +45.5 |
| clean | w=40, θ=.05 | first500 | 140 | 2 | 45 | 8 | +50.5 |
| clean | w=40, θ=.05 | segment | 145 | 2 | 40 | 8 | +53.0 |
| clean | w=40, θ=.10 | first100 | 75 | 9 | 72 | 39 | +29.0 |
| clean | w=40, θ=.10 | first200 | 117 | 11 | 50 | 17 | +35.0 |
| clean | w=40, θ=.10 | first500 | 131 | 11 | 38 | 15 | +38.0 |
| clean | w=40, θ=.10 | segment | 136 | 11 | 33 | 15 | +38.5 |
| noisy | w=40, θ=.05 | first100 | 64 | 1 | 120 | 10 | +37.5 |
| noisy | w=40, θ=.05 | first200 | 110 | 1 | 80 | 4 | +55.5 |
| noisy | w=40, θ=.05 | first500 | 121 | 0 | 72 | 2 | +63.0 |
| noisy | w=40, θ=.05 | segment | 122 | 0 | 72 | 1 | +64.0 |
| noisy | w=40, θ=.10 | first100 | 57 | 8 | 76 | 54 | +34.0 |
| noisy | w=40, θ=.10 | first200 | 99 | 12 | 53 | 31 | +47.0 |
| noisy | w=40, θ=.10 | first500 | 109 | 12 | 49 | 25 | +52.0 |
| noisy | w=40, θ=.10 | segment | 111 | 11 | 51 | 22 | +52.0 |

## Subject and activity breakdowns

### Per subject, full sequence

| Subject | Condition | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | Long − .05 (pp) | Long − .10 (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| person101 | clean | 23,623 | 2,168.283 (+0.00%) | 2,189.864 (-1.00%) | 2,132.471 (+1.65%) | 2,161.067 (+0.33%) | +1.33 | -1.32 |
| person101 | noisy | 23,623 | 3,576.211 (+0.00%) | 3,535.578 (+1.14%) | 3,522.633 (+1.50%) | 3,570.600 (+0.16%) | -0.98 | -1.34 |
| person102 | clean | 35,656 | 3,275.812 (+0.00%) | 3,405.625 (-3.96%) | 3,250.372 (+0.78%) | 3,268.192 (+0.23%) | +4.20 | -0.54 |
| person102 | noisy | 35,656 | 4,821.506 (+0.00%) | 4,859.784 (-0.79%) | 4,770.952 (+1.05%) | 4,817.917 (+0.07%) | +0.87 | -0.97 |
| person103 | clean | 23,609 | 2,567.803 (+0.00%) | 2,705.549 (-5.36%) | 2,587.783 (-0.78%) | 2,564.830 (+0.12%) | +5.48 | +0.89 |
| person103 | noisy | 23,609 | 4,180.966 (+0.00%) | 4,235.792 (-1.31%) | 4,136.160 (+1.07%) | 4,180.118 (+0.02%) | +1.33 | -1.05 |
| person104 | clean | 23,628 | 2,028.173 (+0.00%) | 2,076.016 (-2.36%) | 2,009.245 (+0.93%) | 2,024.433 (+0.18%) | +2.54 | -0.75 |
| person104 | noisy | 23,628 | 3,562.476 (+0.00%) | 3,539.821 (+0.64%) | 3,490.932 (+2.01%) | 3,561.276 (+0.03%) | -0.60 | -1.97 |
| person105 | clean | 35,587 | 3,181.366 (+0.00%) | 3,256.903 (-2.37%) | 3,127.739 (+1.69%) | 3,170.212 (+0.35%) | +2.72 | -1.34 |
| person105 | noisy | 35,587 | 5,844.550 (+0.00%) | 5,818.685 (+0.44%) | 5,753.923 (+1.55%) | 5,839.702 (+0.08%) | -0.36 | -1.47 |
| person106 | clean | 35,585 | 2,709.904 (+0.00%) | 2,676.249 (+1.24%) | 2,637.461 (+2.67%) | 2,701.992 (+0.29%) | -0.95 | -2.38 |
| person106 | noisy | 35,585 | 5,203.617 (+0.00%) | 5,136.829 (+1.28%) | 5,113.683 (+1.73%) | 5,202.150 (+0.03%) | -1.26 | -1.70 |
| person107 | clean | 35,617 | 2,847.961 (+0.00%) | 2,826.537 (+0.75%) | 2,774.365 (+2.58%) | 2,843.248 (+0.17%) | -0.59 | -2.42 |
| person107 | noisy | 35,617 | 5,468.214 (+0.00%) | 5,380.505 (+1.60%) | 5,353.436 (+2.10%) | 5,461.921 (+0.12%) | -1.49 | -1.98 |

### Per activity, full cohort

The table pools all annotated observations for each activity. Full split, role, and age breakdowns are available in [per_activity.csv](results/per_activity.csv) and [per_activity_age.csv](results/per_activity_age.csv).

| Activity | Condition | N | SLWE | w=40, θ=.05 | w=40, θ=.10 | w=200, θ=.30 | Long − .05 (pp) | Long − .10 (pp) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| jog | clean | 43,245 | 4,300.284 (+0.00%) | 4,285.097 (+0.35%) | 4,107.709 (+4.48%) | 4,297.138 (+0.07%) | -0.28 | -4.41 |
| jog | noisy | 43,245 | 4,651.103 (+0.00%) | 4,692.132 (-0.88%) | 4,548.999 (+2.20%) | 4,653.420 (-0.05%) | +0.83 | -2.25 |
| skip | clean | 33,750 | 4,079.544 (+0.00%) | 4,205.262 (-3.08%) | 4,063.407 (+0.40%) | 4,078.274 (+0.03%) | +3.11 | -0.36 |
| skip | noisy | 33,750 | 4,103.555 (+0.00%) | 4,251.510 (-3.61%) | 4,094.584 (+0.22%) | 4,104.422 (-0.02%) | +3.58 | -0.24 |
| stDown | clean | 20,275 | 1,969.355 (+0.00%) | 2,180.287 (-10.71%) | 2,061.448 (-4.68%) | 1,973.568 (-0.21%) | +10.50 | +4.46 |
| stDown | noisy | 20,275 | 3,004.968 (+0.00%) | 3,148.632 (-4.78%) | 3,051.065 (-1.53%) | 3,005.616 (-0.02%) | +4.76 | +1.51 |
| stUp | clean | 20,730 | 1,916.614 (+0.00%) | 2,249.833 (-17.39%) | 2,103.074 (-9.73%) | 1,918.285 (-0.09%) | +17.30 | +9.64 |
| stUp | noisy | 20,730 | 3,272.398 (+0.00%) | 3,436.697 (-5.02%) | 3,323.542 (-1.56%) | 3,273.347 (-0.03%) | +4.99 | +1.53 |
| stay | clean | 44,042 | 1,863.071 (+0.00%) | 1,198.593 (+35.67%) | 1,398.418 (+24.94%) | 1,826.736 (+1.95%) | -33.72 | -22.99 |
| stay | noisy | 44,042 | 9,407.800 (+0.00%) | 8,807.093 (+6.39%) | 9,077.640 (+3.51%) | 9,387.714 (+0.21%) | -6.17 | -3.30 |
| walk | clean | 51,263 | 4,650.433 (+0.00%) | 5,017.671 (-7.90%) | 4,785.380 (-2.90%) | 4,639.973 (+0.22%) | +8.12 | +3.13 |
| walk | noisy | 51,263 | 8,217.717 (+0.00%) | 8,170.930 (+0.57%) | 8,045.889 (+2.09%) | 8,209.165 (+0.10%) | -0.47 | -1.99 |
