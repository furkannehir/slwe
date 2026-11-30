# Early-detector development results

The predeclared search selected **short-window w17** (w30, H>.65,3 consecutive crossings) and **sequential s16** (w30, accumulator limit2,1 positive increment required). Each choice is shared by age targets20/50. Selection was frozen at `2026-11-09T16:54:34.323410+00:00` after the independent development audit and before evaluation existed. It uses only0/1 HP results; all loads were examined in earlier work, so later evaluation remains exploratory.

The selected short-window utility is **+1.599795**, but its equal-cell full error is already worse than SLWE. Its positive utility reflects early coverage and a small first500 gain, not consistent successful acceleration. The best sequential utility is **-2.531463**, with a first100 gain outweighed by later errors and outside events. It is retained as the best active result in that family and explicitly remains negative. All36 configurations were active in every load/age cell; no zero-event method was declared successful.

## Frozen design and objective

The two families share the same disjoint250-observation historical reference, Hellinger score, common causal onset estimator,10-observation quiet exit rule and100-observation tracker cooldown. Each has18 configurations: recent w10/20/30,3 entry thresholds or accumulation limits, and persistence1/3. Both M20/M50 run for every configuration. No delay/family is chosen after reserved outcomes.

Utility equally weights the four load/age cells: `.4*PRIAE100+.3*PRIAE500+.2*PRIAE_after_startup+.1*accepted_hit30_percent-.5*outside100_per1000-.5*immediate_worse_per1000-skip_pairs_le100_per1000`. Offline true boundaries/targets enter this objective only. Activity requires a skip in every cell. Ties within1e-9 prefer higher first100 accuracy, lower outside-event rate, lower harmful-event rate, then ID. The objective permits a tradeoff between coverage and accuracy; it is not a guarantee of a positive full-sequence result.

| Family | ID | Recent w | Threshold/limit | Persistence | Utility | Mean100 % | Mean500 % | Mean excluding startup % | Mean hit30 % | Outside100 /1k | Skips across ages |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| short | w00 | 10 | 0.3500 | 1 | -9.3358 | -0.5607 | -3.2175 | -31.0191 | 10.0000 | 3.0613 | 1258 |
| short | w01 | 10 | 0.3500 | 3 | -3.7851 | 4.7921 | -2.5637 | -33.6041 | 45.0000 | 2.7794 | 1157 |
| short | w02 | 10 | 0.5000 | 1 | -4.9918 | 3.8017 | -12.2842 | -27.2427 | 40.0000 | 1.3995 | 589 |
| short | w03 | 10 | 0.5000 | 3 | -4.1171 | 4.4729 | -12.9371 | -24.6967 | 40.0000 | 1.0882 | 470 |
| short | w04 | 10 | 0.6500 | 1 | -15.3745 | -0.0220 | -26.0591 | -42.0477 | 27.5000 | 1.9240 | 797 |
| short | w05 | 10 | 0.6500 | 3 | -13.7275 | -2.5265 | -23.5461 | -36.8500 | 32.5000 | 1.5196 | 650 |
| short | w06 | 20 | 0.3500 | 1 | -5.3819 | 5.0275 | -5.8947 | -37.2525 | 37.5000 | 1.9657 | 821 |
| short | w07 | 20 | 0.3500 | 3 | -4.7111 | 3.1868 | -6.1240 | -31.3372 | 37.5000 | 1.6593 | 692 |
| short | w08 | 20 | 0.5000 | 1 | -8.3365 | 0.7915 | -15.7654 | -30.1076 | 32.5000 | 1.1324 | 493 |
| short | w09 | 20 | 0.5000 | 3 | -9.5782 | -3.2381 | -15.6349 | -25.8302 | 25.0000 | 0.9020 | 400 |
| short | w10 | 20 | 0.6500 | 1 | -10.2033 | 1.1252 | -17.7084 | -36.1039 | 30.0000 | 1.1078 | 472 |
| short | w11 | 20 | 0.6500 | 3 | -10.6270 | 0.9271 | -19.2885 | -33.4587 | 25.0000 | 1.0049 | 432 |
| short | w12 | 30 | 0.3500 | 1 | -1.8188 | 6.7619 | -9.9995 | -23.4826 | 42.5000 | 1.0784 | 471 |
| short | w13 | 30 | 0.3500 | 3 | -2.2583 | 4.9245 | -10.2432 | -22.0318 | 42.5000 | 0.9951 | 437 |
| short | w14 | 30 | 0.5000 | 1 | -3.3895 | 2.6233 | -14.6725 | -14.6521 | 35.0000 | 0.5956 | 267 |
| short | w15 | 30 | 0.5000 | 3 | -4.2892 | 2.3732 | -14.4041 | -14.1759 | 25.0000 | 0.5735 | 254 |
| short | w16 | 30 | 0.6500 | 1 | 1.5990 | -0.4192 | -0.1713 | -2.8767 | 25.0000 | 0.0931 | 58 |
| short | w17 | 30 | 0.6500 | 3 | 1.5998 | 0.0155 | 0.4302 | -2.2178 | 20.0000 | 0.0784 | 52 |
| sequential | s00 | 10 | 0.5000 | 1 | -7.3053 | 3.9628 | -7.7635 | -38.6096 | 40.0000 | 2.9191 | 1213 |
| sequential | s01 | 10 | 0.5000 | 3 | -7.2880 | 3.9628 | -7.7635 | -38.4804 | 40.0000 | 2.9191 | 1213 |
| sequential | s02 | 10 | 1.0000 | 1 | -6.2628 | 4.2770 | -8.4480 | -37.7966 | 45.0000 | 2.4338 | 1017 |
| sequential | s03 | 10 | 1.0000 | 3 | -6.2628 | 4.2770 | -8.4480 | -37.7966 | 45.0000 | 2.4338 | 1017 |
| sequential | s04 | 10 | 2.0000 | 1 | -4.0437 | 5.3272 | -7.3338 | -30.8034 | 37.5000 | 1.5833 | 659 |
| sequential | s05 | 10 | 2.0000 | 3 | -4.0437 | 5.3272 | -7.3338 | -30.8034 | 37.5000 | 1.5833 | 659 |
| sequential | s06 | 20 | 0.5000 | 1 | -6.3627 | 3.4866 | -11.4012 | -34.0197 | 42.5000 | 1.8015 | 752 |
| sequential | s07 | 20 | 0.5000 | 3 | -6.3627 | 3.4866 | -11.4012 | -34.0197 | 42.5000 | 1.8015 | 752 |
| sequential | s08 | 20 | 1.0000 | 1 | -4.7755 | 3.7431 | -12.9597 | -29.0690 | 47.5000 | 1.3088 | 567 |
| sequential | s09 | 20 | 1.0000 | 3 | -4.7755 | 3.7431 | -12.9597 | -29.0690 | 47.5000 | 1.3088 | 567 |
| sequential | s10 | 20 | 2.0000 | 1 | -3.5085 | 4.0267 | -11.4580 | -22.5205 | 37.5000 | 0.9118 | 405 |
| sequential | s11 | 20 | 2.0000 | 3 | -3.3822 | 4.2358 | -11.3389 | -22.4858 | 37.5000 | 0.9118 | 405 |
| sequential | s12 | 30 | 0.5000 | 1 | -5.1819 | 3.4980 | -14.8545 | -27.3456 | 47.5000 | 1.3946 | 601 |
| sequential | s13 | 30 | 0.5000 | 3 | -5.1819 | 3.4980 | -14.8545 | -27.3456 | 47.5000 | 1.3946 | 601 |
| sequential | s14 | 30 | 1.0000 | 1 | -5.1294 | 2.9968 | -13.8138 | -23.8610 | 37.5000 | 1.1471 | 503 |
| sequential | s15 | 30 | 1.0000 | 3 | -5.1294 | 2.9968 | -13.8138 | -23.8610 | 37.5000 | 1.1471 | 503 |
| sequential | s16 | 30 | 2.0000 | 1 | -2.5315 | 4.1527 | -7.2212 | -18.2620 | 25.0000 | 0.8627 | 382 |
| sequential | s17 | 30 | 2.0000 | 3 | -2.5315 | 4.1527 | -7.2212 | -18.2620 | 25.0000 | 0.8627 | 382 |

Every configuration and all144 load/age cells are retained in [optimization_grid.csv](development/optimization_grid.csv) and [optimization_cells.csv](development/optimization_cells.csv). Per-sequence results cover72 detector/age combinations plus frozen baselines. Equal-cell means used for selection differ from pooled PRIAE below. Parameter ties represent identical/near-identical behaviors, not independent evidence.

## Selected methods at both ages

| Method / age target | Full IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Excluding first500 % | Skips | Skips /1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Short, M=20 | 17776.0249 | -2.8254 | 671.4434 | -0.8276 | 1686.4072 | -0.6838 | -3.0556 | 26 | 0.1275 |
| Short, M=50 | 17517.3579 | -1.3292 | 660.2527 | 0.8529 | 1648.8522 | 1.5583 | -1.4374 | 26 | 0.1275 |
| Sequential, M=20 | 21831.5172 | -26.2844 | 642.0911 | 3.5801 | 1913.7213 | -14.2552 | -28.4254 | 192 | 0.9412 |
| Sequential, M=50 | 18581.3247 | -7.4837 | 634.3273 | 4.7460 | 1677.6643 | -0.1618 | -8.0933 | 190 | 0.9314 |

No estimator equation, threshold grid, onset rule, objective or chosen configuration changed after evaluation. The selected families are both reported even when one performs poorly. The freeze and hashed audited development artifacts are in [selected_configurations.json](selected_configurations.json); the original protocol is in [frozen_manifest.json](frozen_manifest.json).

The search favors earlier, more active detection relative to the previous adaptive window, but already reveals the risk of trading first100 gains for harmful within-regime events. Reserved outcomes are described separately in [EVALUATION_RESULTS.md](EVALUATION_RESULTS.md), without replacing the choices with another configuration.
