# Development: EMC-inspired online trigger

## Frozen design and load split

Only the fourteen 0/1 HP scenarios were used for development: 204,000 observations and 20 artificial transitions, with extensive recording reuse. The 2/3 HP evaluation directory did not exist when the shared detector setting was selected. The grid, scoring windows and tie-break rule were frozen before development runs. Existing estimator equations, lambda=.99, category sequences and empirical targets were preserved.

There are 15 detector settings: check intervals 10/25/50, entry thresholds .05/.10/.15 and exit thresholds .025/.05, restricted to exit < entry. Both d=20 and d=50 are evaluated for every setting. One setting is selected for both delays. The objective is the equally weighted mean of first-500 PRIAE across four cells: load 0 × d20, load 0 × d50, load 1 × d20, load 1 × d50. This avoids selecting one delay's preferred detector or allowing a longer scenario to dominate a load/delay cell. Negative scores mean greater error than SLWE.

Ties within 1e-9 percentage points prefer fewer accepted detections, larger entry threshold, larger interval, smaller exit threshold, then candidate id. No reserved-load outcome enters this calculation. Selection is recorded in selected_config.json with hashes of all development artifacts.

## Complete development grid

| Candidate | Check interval | Entry H | Exit H | Joint score (%) | Accepted entries across both delays | 0 HP / d20 (%) | 0 HP / d50 (%) | 1 HP / d20 (%) | 1 HP / d50 (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| c06 | 25 | 0.1000 | 0.0250 | -0.3030 | 268 | -2.0486 | 0.5973 | -2.6705 | 2.9100 |
| c08 | 25 | 0.1500 | 0.0250 | -2.8072 | 186 | -5.4646 | -0.6990 | -5.7342 | 0.6689 |
| c11 | 50 | 0.1000 | 0.0250 | -3.1155 | 70 | -7.7914 | -1.2710 | -3.7115 | 0.3120 |
| c13 | 50 | 0.1500 | 0.0250 | -3.1155 | 56 | -7.7914 | -1.2710 | -3.7115 | 0.3120 |
| c10 | 50 | 0.0500 | 0.0250 | -3.1212 | 336 | -7.8296 | -1.2730 | -3.7022 | 0.3200 |
| c12 | 50 | 0.1000 | 0.0500 | -3.7658 | 270 | -8.3306 | -2.8672 | -4.2996 | 0.4342 |
| c05 | 25 | 0.0500 | 0.0250 | -4.0097 | 786 | -12.3949 | -0.6674 | -2.5083 | -0.4681 |
| c09 | 25 | 0.1500 | 0.0500 | -4.4743 | 276 | -9.5416 | -2.2842 | -6.1447 | 0.0735 |
| c07 | 25 | 0.1000 | 0.0500 | -4.5259 | 582 | -9.3480 | -1.2504 | -8.2145 | 0.7092 |
| c14 | 50 | 0.1500 | 0.0500 | -5.0093 | 206 | -11.7412 | -4.3520 | -4.1980 | 0.2540 |
| c03 | 10 | 0.1500 | 0.0250 | -5.1179 | 170 | -8.4158 | -2.4340 | -7.9727 | -1.6492 |
| c04 | 10 | 0.1500 | 0.0500 | -7.6606 | 200 | -14.9680 | -6.0523 | -7.9727 | -1.6492 |
| c01 | 10 | 0.1000 | 0.0250 | -8.4149 | 485 | -7.6197 | -0.3514 | -20.3865 | -5.3021 |
| c00 | 10 | 0.0500 | 0.0250 | -19.3699 | 1297 | -31.0582 | -6.9543 | -29.6755 | -9.7914 |
| c02 | 10 | 0.1000 | 0.0500 | -20.4832 | 965 | -31.2622 | -11.7438 | -29.4534 | -9.4732 |

The selected setting is **c06: interval=25, entry=0.1, exit=0.025**. Its joint development score is **-0.302973%**. This is the most favorable setting in the predeclared grid, but it does **not** demonstrate a positive joint first-500 improvement. No fallback grid, delay selection or reserved-data tuning was performed.

## Selected setting, both delays

| Delay | Full IAE | Full PRIAE (%) | 100 PRIAE (%) | 500 PRIAE (%) | PRIAE excluding startup 500 (%) | Raw entries | Skips |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 20 | 17715.1208 | -2.4731 | -1.7636 | -2.3619 | -6.4858 | 134 | 134 |
| 50 | 17133.4481 | 0.8916 | 0.9799 | 1.7621 | -1.7015 | 134 | 132 |

All 32 method configurations, including the two frozen baselines and 30 detector/delay configurations, are in development/all_methods_summary.csv. Per-sequence and per-regime files retain load/condition identities and repeated exposure. No sequence-level or transition-level confidence intervals treat the reused excerpts as independent trials. First-100/500 targets are offline empirical regime frequencies, not known generating distributions.

## Checks before selection

Independent development verification passed for 448 method runs (420 online runs), 6,528,000 output vectors and 6125 online skips across the grid. Every monitoring trajectory equals conventional SLWE, and the same detector setting gives identical monitoring scores/states at both delays. The audit independently reconstructs detector states, pending-event suppression, re-arming, refresh timing, delayed skip arithmetic, probability validity and true-boundary scores.

The source/scoring freeze, independent verification and frozen selection were completed before the reserved evaluation. The reserved loads were nevertheless used in earlier oracle studies, so this is an internal detector-development split rather than a pristine confirmatory cohort. See [implementation](DETECTOR_IMPLEMENTATION.md), [reproduction](README.md), and [reserved evaluation](EVALUATION_RESULTS.md).
