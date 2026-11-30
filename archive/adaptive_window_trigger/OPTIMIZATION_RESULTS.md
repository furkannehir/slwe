# Adaptive-window development search

The frozen search selected **a28**, shared by both delays: minimum segment **100**, maximum window **2,000**, nominal delta **0.1**, minimum evidence **50**, and **2** quiet checks to re-arm. Block size5, check cadence10, cut stride10, cooldown100 and lambda=.99 remained fixed. Selection occurred at `2026-11-08T16:45:58.442203+00:00`, after the independent development audit and while evaluation output did not exist. [selected_config.json](selected_config.json) hashes the audited development files.

Its equal-weight load/delay first500 PRIAE was **0.265051%**, first100 PRIAE **0.000000%**, startup-excluded full PRIAE **0.026993%**, with **26** completed skips across both delay runs. Utility **0.085684** exceeded the anchor's **-0.007129**. This is a small positive development criterion, not evidence of a large or reliably transferable acceleration effect. All 32/32 candidates met the activity rule; no zero-event setting was presented as success.

## Predeclared selection rule

The 32-point full factorial covers minimum segment25/100, cap500/2000, delta .01/.1, minimum evidence50/200, and re-arming2/4 eligible quiet checks. Both d20/50 are evaluated for every point; no winning delay is selected. Loads0/1 are development; loads2/3 remain reserved until this choice is frozen. Reused recordings make both stages exploratory.

For each development load/delay cell, utility is `.4*PRIAE100 + .4*PRIAE500 + .2*PRIAE_after_startup - .25*skips_per1000 - .25*immediate_worse_per1000 - 1.0*skip_pairs_le100_per1000`. Cells have equal weight, rather than pooling loads with different baseline errors. A setting must skip at least once in every cell to qualify as active. Ties within1e-9 use first500 accuracy, startup-excluded accuracy, harmful-event rate, then ID. These weights, bounds, tie rules and activity rules were frozen before new development results.

| ID | Min segment | Max window | Delta | Min evidence | Quiet checks | Utility | Mean100 % | Mean500 % | Mean excluding startup % | Skips across delays |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| a00 | 25 | 500 | 0.0100 | 50 | 2 | -0.0071 | 0.0000 | -0.0088 | 0.0003 | 4 |
| a01 | 25 | 500 | 0.0100 | 50 | 4 | -0.0071 | 0.0000 | -0.0088 | 0.0003 | 4 |
| a02 | 25 | 500 | 0.0100 | 200 | 2 | -0.0071 | 0.0000 | -0.0088 | 0.0003 | 4 |
| a03 | 25 | 500 | 0.0100 | 200 | 4 | -0.0071 | 0.0000 | -0.0088 | 0.0003 | 4 |
| a04 | 25 | 500 | 0.1000 | 50 | 2 | 0.0517 | 0.0000 | 0.1394 | 0.0164 | 8 |
| a05 | 25 | 500 | 0.1000 | 50 | 4 | 0.0517 | 0.0000 | 0.1394 | 0.0164 | 8 |
| a06 | 25 | 500 | 0.1000 | 200 | 2 | 0.0517 | 0.0000 | 0.1394 | 0.0164 | 8 |
| a07 | 25 | 500 | 0.1000 | 200 | 4 | 0.0517 | 0.0000 | 0.1394 | 0.0164 | 8 |
| a08 | 25 | 2000 | 0.0100 | 50 | 2 | 0.0064 | 0.0000 | 0.0699 | 0.0085 | 24 |
| a09 | 25 | 2000 | 0.0100 | 50 | 4 | 0.0064 | 0.0000 | 0.0699 | 0.0085 | 24 |
| a10 | 25 | 2000 | 0.0100 | 200 | 2 | -0.0373 | 0.0000 | -0.0339 | -0.0024 | 24 |
| a11 | 25 | 2000 | 0.0100 | 200 | 4 | -0.0373 | 0.0000 | -0.0339 | -0.0024 | 24 |
| a12 | 25 | 2000 | 0.1000 | 50 | 2 | 0.0611 | 0.0000 | 0.2060 | 0.0222 | 26 |
| a13 | 25 | 2000 | 0.1000 | 50 | 4 | 0.0611 | 0.0000 | 0.2060 | 0.0222 | 26 |
| a14 | 25 | 2000 | 0.1000 | 200 | 2 | -0.0182 | 0.0000 | 0.0175 | 0.0024 | 26 |
| a15 | 25 | 2000 | 0.1000 | 200 | 4 | -0.0182 | 0.0000 | 0.0175 | 0.0024 | 26 |
| a16 | 100 | 500 | 0.0100 | 50 | 2 | -0.0048 | 0.0000 | -0.0032 | 0.0010 | 4 |
| a17 | 100 | 500 | 0.0100 | 50 | 4 | -0.0048 | 0.0000 | -0.0032 | 0.0010 | 4 |
| a18 | 100 | 500 | 0.0100 | 200 | 2 | -0.0048 | 0.0000 | -0.0032 | 0.0010 | 4 |
| a19 | 100 | 500 | 0.0100 | 200 | 4 | -0.0048 | 0.0000 | -0.0032 | 0.0010 | 4 |
| a20 | 100 | 500 | 0.1000 | 50 | 2 | 0.0560 | 0.0000 | 0.1496 | 0.0174 | 8 |
| a21 | 100 | 500 | 0.1000 | 50 | 4 | 0.0560 | 0.0000 | 0.1496 | 0.0174 | 8 |
| a22 | 100 | 500 | 0.1000 | 200 | 2 | 0.0499 | 0.0000 | 0.1352 | 0.0159 | 8 |
| a23 | 100 | 500 | 0.1000 | 200 | 4 | 0.0499 | 0.0000 | 0.1352 | 0.0159 | 8 |
| a24 | 100 | 2000 | 0.0100 | 50 | 2 | 0.0182 | 0.0000 | 0.1012 | 0.0111 | 24 |
| a25 | 100 | 2000 | 0.0100 | 50 | 4 | 0.0182 | 0.0000 | 0.1012 | 0.0111 | 24 |
| a26 | 100 | 2000 | 0.0100 | 200 | 2 | -0.0276 | 0.0000 | -0.0076 | -0.0004 | 24 |
| a27 | 100 | 2000 | 0.0100 | 200 | 4 | -0.0276 | 0.0000 | -0.0076 | -0.0004 | 24 |
| a28 | 100 | 2000 | 0.1000 | 50 | 2 | 0.0857 | 0.0000 | 0.2651 | 0.0270 | 26 |
| a29 | 100 | 2000 | 0.1000 | 50 | 4 | 0.0857 | 0.0000 | 0.2651 | 0.0270 | 26 |
| a30 | 100 | 2000 | 0.1000 | 200 | 2 | -0.0157 | 0.0000 | 0.0243 | 0.0016 | 26 |
| a31 | 100 | 2000 | 0.1000 | 200 | 4 | -0.0157 | 0.0000 | 0.0243 | 0.0016 | 26 |

All32 settings and128 load/delay cells are retained in [optimization_grid.csv](development/optimization_grid.csv) and [optimization_cells.csv](development/optimization_cells.csv). Scenario-level outcomes for all64 configuration/delay combinations appear in per_sequence.csv. Equal scores are real ties; the larger quiet-count setting a29 tied the selected setting and lost the predefined ID tie-break. Many guard/rearming choices do not bind when detections are sparse and late, so this experiment does not identify their values precisely. Repeated parameter points producing identical behavior are not independent trials.

## Both delays and comparison with the anchor

The following table pools the14 development scenarios and20 transitions; its PRIAE weights differ from the equal-cell selection score. Positive means lower error than conventional SLWE.

| Method / fixed delay | Full IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | PRIAE excluding first500 % | Skips | Skips /1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Hellinger, d=20 | 17715.1208 | -2.4731 | 677.6762 | -1.7636 | 1714.5138 | -2.3619 | -6.4858 | 134 | 0.6569 |
| Previous Hellinger, d=50 | 17133.4481 | 0.8916 | 659.4064 | 0.9799 | 1645.4398 | 1.7621 | -1.7015 | 132 | 0.6471 |
| Adaptive anchor, d=20 | 17287.1457 | 0.0025 | 665.9322 | 0.0000 | 1674.6688 | 0.0170 | 0.0027 | 2 | 0.0098 |
| Adaptive anchor, d=50 | 17287.9824 | -0.0024 | 665.9322 | 0.0000 | 1675.4771 | -0.0312 | -0.0025 | 2 | 0.0098 |
| Adaptive selected, d=20 | 17280.1082 | 0.0432 | 665.9322 | 0.0000 | 1667.2146 | 0.4621 | 0.0467 | 13 | 0.0637 |
| Adaptive selected, d=50 | 17286.6247 | 0.0055 | 665.9322 | 0.0000 | 1673.6745 | 0.0764 | 0.0059 | 13 | 0.0637 |
| Fixed window, d=20 | 17287.7796 | -0.0012 | 665.9322 | 0.0000 | 1675.3003 | -0.0207 | -0.0013 | 2 | 0.0098 |
| Fixed window, d=50 | 17288.3148 | -0.0043 | 665.9322 | 0.0000 | 1675.8077 | -0.0510 | -0.0046 | 2 | 0.0098 |

The anchor is the first predeclared grid point, with min25, cap500, delta .01, evidence50 and quiet2. The simple fixed-window baseline uses those same settings but always compares equal halves of a full500-observation window. It is not separately optimized. The previous Hellinger baseline is the previously selected order-zero detector, with interval25, entry .10 and exit .025, reused exactly.

## What optimization did and did not establish

On development, optimization improved the declared transition-weighted objective and increased activity. Every candidate left first100 error unchanged: the statistical evidence arrived after that window. Selection therefore improved only later, small corrections. On reserved loads, the selected configuration did **not** improve on the anchor: first500 PRIAE was .1519% / .0400% for selected d20 /50, versus .3137% / .2177% for the anchor. Full and startup-excluded accuracy were also better for the anchor. This is a failure of transfer of the development ranking, not a reason to switch the claimed winner after evaluation.

The selected and anchor configurations are both reported in [EVALUATION_RESULTS.md](EVALUATION_RESULTS.md). Neither equations, windows, confidence settings, delays nor objective were revised after that evaluation. No additional approach was implemented.
