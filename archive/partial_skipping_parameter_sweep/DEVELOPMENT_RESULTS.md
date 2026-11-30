# Joint parameter sweep: development results

All 36 configurations below use CWRU loads 0/1 HP only. Full estimator and trigger equations are unchanged; only fixed α, θ and w vary. Results are exploratory because these recordings have been reused. No evaluation outcome enters this analysis or the frozen selection rule.

| ID | α | θ | w | Full PRIAE % | First100 % | First500 % | Outside500 % | Skips | Harmful | Harmful % | Mean m |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a005_t025_w10 | 0.050 | 0.025 | 10.000 | -9.985 | 6.400 | -0.810 | -13.932 | 10138 | 6986 | 68.909 | 20.094 |
| a005_t050_w10 | 0.050 | 0.050 | 10.000 | 0.869 | 0.487 | 0.262 | -0.215 | 585 | 372 | 63.590 | 256.699 |
| a005_t075_w10 | 0.050 | 0.075 | 10.000 | 0.155 | 0.000 | 0.000 | 0.000 | 7 | 0 | 0.000 | 14.000 |
| a005_t100_w10 | 0.050 | 0.100 | 10.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 | 0 | — | — |
| a010_t025_w10 | 0.100 | 0.025 | 10.000 | -21.344 | 8.848 | -5.355 | -27.959 | 10256 | 6771 | 66.020 | 19.862 |
| a010_t050_w10 | 0.100 | 0.050 | 10.000 | 1.252 | 0.911 | 0.485 | -0.529 | 564 | 365 | 64.716 | 266.257 |
| a010_t075_w10 | 0.100 | 0.075 | 10.000 | 0.309 | 0.000 | 0.000 | 0.001 | 7 | 0 | 0.000 | 14.000 |
| a010_t100_w10 | 0.100 | 0.100 | 10.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 | 0 | — | — |
| a025_t025_w10 | 0.250 | 0.025 | 10.000 | -54.599 | 10.410 | -21.707 | -67.060 | 10414 | 6445 | 61.888 | 19.561 |
| a025_t050_w10 | 0.250 | 0.050 | 10.000 | 1.580 | 1.807 | 0.494 | -1.579 | 538 | 365 | 67.844 | 279.125 |
| a025_t075_w10 | 0.250 | 0.075 | 10.000 | 0.766 | 0.000 | 0.000 | 0.002 | 7 | 0 | 0.000 | 14.000 |
| a025_t100_w10 | 0.250 | 0.100 | 10.000 | 0.000 | 0.000 | 0.000 | 0.000 | 0 | 0 | — | — |
| a005_t025_w20 | 0.050 | 0.025 | 20.000 | -6.948 | 4.159 | -0.425 | -9.538 | 8189 | 5953 | 72.695 | 24.880 |
| a005_t050_w20 | 0.050 | 0.050 | 20.000 | -0.878 | 2.658 | 1.147 | -2.348 | 2817 | 2201 | 78.133 | 63.950 |
| a005_t075_w20 | 0.050 | 0.075 | 20.000 | 0.739 | 1.425 | 1.053 | -0.046 | 571 | 362 | 63.398 | 285.755 |
| a005_t100_w20 | 0.050 | 0.100 | 20.000 | 0.286 | 0.004 | 0.003 | 0.002 | 75 | 19 | 25.333 | 1140.547 |
| a010_t025_w20 | 0.100 | 0.025 | 20.000 | -14.522 | 7.218 | -2.394 | -19.194 | 8231 | 5941 | 72.178 | 24.753 |
| a010_t050_w20 | 0.100 | 0.050 | 20.000 | -2.328 | 4.725 | 1.376 | -4.851 | 2826 | 2135 | 75.548 | 63.737 |
| a010_t075_w20 | 0.100 | 0.075 | 20.000 | 1.015 | 2.043 | 1.378 | -0.111 | 540 | 355 | 65.741 | 302.122 |
| a010_t100_w20 | 0.100 | 0.100 | 20.000 | 0.563 | 0.007 | 0.006 | 0.003 | 75 | 19 | 25.333 | 1140.547 |
| a025_t025_w20 | 0.250 | 0.025 | 20.000 | -37.899 | 11.641 | -12.350 | -47.376 | 8239 | 5652 | 68.601 | 24.727 |
| a025_t050_w20 | 0.250 | 0.050 | 20.000 | -8.912 | 8.934 | -0.666 | -13.677 | 2871 | 2176 | 75.792 | 62.731 |
| a025_t075_w20 | 0.250 | 0.075 | 20.000 | 1.860 | 3.883 | 2.438 | -0.351 | 546 | 362 | 66.300 | 298.766 |
| a025_t100_w20 | 0.250 | 0.100 | 20.000 | 1.336 | 0.018 | 0.015 | 0.008 | 75 | 19 | 25.333 | 1140.547 |
| a005_t025_w40 | 0.050 | 0.025 | 40.000 | -3.124 | 1.693 | -0.122 | -4.385 | 4777 | 3754 | 78.585 | 42.655 |
| a005_t050_w40 | 0.050 | 0.050 | 40.000 | -1.038 | 1.646 | 0.604 | -1.936 | 2706 | 2212 | 81.744 | 74.700 |
| a005_t075_w40 | 0.050 | 0.075 | 40.000 | 0.232 | 1.093 | 1.047 | -0.439 | 1143 | 944 | 82.590 | 154.433 |
| a005_t100_w40 | 0.050 | 0.100 | 40.000 | 0.460 | 0.568 | 0.614 | 0.000 | 388 | 268 | 69.072 | 402.356 |
| a010_t025_w40 | 0.100 | 0.025 | 40.000 | -6.488 | 3.214 | -0.787 | -8.877 | 4796 | 3768 | 78.565 | 42.493 |
| a010_t050_w40 | 0.100 | 0.050 | 40.000 | -2.404 | 3.142 | 0.868 | -4.115 | 2738 | 2254 | 82.323 | 73.827 |
| a010_t075_w40 | 0.100 | 0.075 | 40.000 | 0.318 | 2.064 | 1.879 | -0.940 | 1167 | 981 | 84.062 | 151.257 |
| a010_t100_w40 | 0.100 | 0.100 | 40.000 | 0.852 | 1.095 | 1.051 | -0.012 | 384 | 268 | 69.792 | 406.547 |
| a025_t025_w40 | 0.250 | 0.025 | 40.000 | -17.882 | 6.398 | -5.040 | -23.176 | 4833 | 3688 | 76.309 | 42.162 |
| a025_t050_w40 | 0.250 | 0.050 | 40.000 | -7.702 | 6.852 | 0.188 | -11.491 | 2733 | 2197 | 80.388 | 73.891 |
| a025_t075_w40 | 0.250 | 0.075 | 40.000 | -0.489 | 4.540 | 3.135 | -3.035 | 1143 | 965 | 84.427 | 154.398 |
| a025_t100_w40 | 0.250 | 0.100 | 40.000 | 1.571 | 2.408 | 2.261 | -0.157 | 377 | 268 | 71.088 | 414.095 |

The complete per-sequence and pooled IAE values, percentages, jump sizes, masks and transition diagnostics are in `development/*.csv`. Positive PRIAE is better than SLWE. Outside500 excludes the first 500 initialization samples and every truncated first-500 transition window; outside100 is also saved.

An important structural interaction is the upper bound `C_t <= 1 - λ^(w−1)` between w post-update snapshots. Bounds at λ=0.99 are w=10: 0.086483, w=20: 0.173831, w=40: 0.324271. Therefore θ=0.10, w=10 cannot trigger. Zero-skip equality with SLWE is not an adaptation success.

Candidate selection uses the predeclared 5% minimum first-100 benefit, lower full IAE/outside500 IAE/harmful count than the original partial control, and nonzero jumps. Eligible configurations form a two-objective Pareto frontier in full and first100 IAE. Unique representatives minimize full IAE, first100 IAE and harmful count. The selection code records explicit diagnostic fallbacks if the primary pool is empty. No weighted score is used.

Plots: [full PRIAE heatmaps](plots/development_full_priae.png), [first100 heatmaps](plots/development_first100_priae.png), [Pareto tradeoff](plots/development_pareto.png), [skip frequency](plots/development_skip_frequency.png), [harmful fraction](plots/development_harmful_fraction.png), [harmful events per 1000](plots/development_harmful_frequency.png).
