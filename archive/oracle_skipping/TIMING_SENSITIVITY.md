# Oracle skipping: detection timing sensitivity on CWRU

## Main findings

Evaluated **all 28 combinations** of detection offsets -50, -25, -10, 0, +10, +25 and +50 with skip delays 10, 20, 50 and 100 on all 28 existing CWRU scenarios. Every combination is reported; no offset or delay was selected as a tuned method. The scenarios reuse 20 recording excerpts, so all counts, means and graphs are exploratory descriptions.

The previous perfect-timing d=20 result was reproduced exactly: first-100 PRIAE **10.2719%**. For d=20, first-100 gains survive at the tested offsets **-10, 0, +10**; first-500 gains survive at **-10, 0, +10**. Positive PRIAE means lower error than conventional SLWE. Full-sequence gains, imperfect reference intervals and per-transition consistency must also be considered, as detailed below.

## Schedule, scoring and preservation

Detected change = s+offset. The reference is refreshed to the estimator's own current probability vector and m reset to zero **immediately before x[s+offset]**. The estimate itself is unchanged. The existing skip fires after d observations, at **s+offset+d-1**, with m=d. There is exactly one skip associated with each true transition and no additional automatic skips. Both operations follow the detected point, not the true boundary.

The frozen run_scheduled function and ScheduledSkipping adapter from the previous experiment are reused unchanged, with a shifted boundary list. True boundaries only construct the simulated detections and annotate/score output. Lambda=.99; the original SLWE recurrence, entire extrapolation body and post-skip behavior are unchanged. The existing automatic baseline retains w=10 and theta=.025. Its saved trajectories and conventional SLWE are reused as frozen controls; they were not refitted, changed or rerun with alternative settings.

All scoring windows stay aligned to the true regime changes at symbols 6,000 and 12,000. First-100 means [s,s+100), first-500 means [s,s+500); first-500 includes first-100. Empirical references are exactly the prior saved per-regime arrays, used only after estimation. At an early skip, immediate before/after error uses the *previous* regime's empirical target because that is the actual current regime. Per-transition future-window errors still use the new regime's target after s. No future target enters the estimator.

This extension lives in timing_sensitivity/ and adds only this top-level report. Previous source files, configurations, freezes, CSVs, trajectories and graphs were preserved and hash-verified. The research paper was not edited. New choices and all 28 combinations were frozen before timing-sensitivity performance was inspected.

## Complete offset-delay table

Counts are improved/tied/worsened out of 40 associated true transitions, using absolute IAE tie tolerance 1e-9. The skip-time column is t_skip-s; a negative value means an actual skip before the real change. Full IAE and window IAEs are sample sums of post-observation total variation error; PRIAE=100*(IAE_SLWE-IAE_method)/IAE_SLWE. Pooled values sum over the prescribed scenarios, not independent replicates.

| Detection offset | Delay d | Actual skip offset | Skips before change | Full IAE | Full PRIAE (%) | First-100 IAE | First-100 PRIAE (%) | 100 wins/ties/losses | First-500 IAE | First-500 PRIAE (%) | 500 wins/ties/losses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| -50 | 10 | -41 | 40 | 34731.0839 | -1.3719 | 1393.4715 | -8.8544 | 9/0/31 | 3420.9457 | -5.1372 | 11/0/29 |
| -50 | 20 | -31 | 40 | 34602.9112 | -0.9978 | 1380.3929 | -7.8327 | 9/0/31 | 3406.7547 | -4.7010 | 11/0/29 |
| -50 | 50 | -1 | 40 | 34314.7310 | -0.1567 | 1311.8862 | -2.4812 | 11/0/29 | 3304.8267 | -1.5684 | 12/0/28 |
| -50 | 100 | 49 | 0 | 34100.1527 | 0.4696 | 1191.6780 | 6.9092 | 38/0/2 | 3092.4295 | 4.9593 | 37/0/3 |
| -25 | 10 | -16 | 40 | 34642.9557 | -1.1147 | 1443.4444 | -12.7582 | 12/0/28 | 3479.9747 | -6.9513 | 12/0/28 |
| -25 | 20 | -6 | 40 | 34527.5326 | -0.7778 | 1432.4533 | -11.8996 | 11/0/29 | 3477.4897 | -6.8749 | 11/0/29 |
| -25 | 50 | 24 | 0 | 34055.6411 | 0.5995 | 1138.9532 | 11.0279 | 29/0/11 | 3048.3847 | 6.3129 | 33/0/7 |
| -25 | 100 | 74 | 0 | 34116.8876 | 0.4208 | 1235.0529 | 3.5208 | 32/0/8 | 3108.8207 | 4.4555 | 33/0/7 |
| -10 | 10 | -1 | 40 | 34625.2908 | -1.0631 | 1521.8997 | -18.8869 | 6/0/34 | 3610.3022 | -10.9567 | 6/0/34 |
| -10 | 20 | 9 | 0 | 34167.3368 | 0.2735 | 1210.6741 | 5.4253 | 27/0/13 | 3160.4770 | 2.8679 | 30/0/10 |
| -10 | 50 | 39 | 0 | 34051.9666 | 0.6103 | 1158.6905 | 9.4861 | 33/0/7 | 3044.0664 | 6.4456 | 35/0/5 |
| -10 | 100 | 89 | 0 | 34168.6479 | 0.2697 | 1265.8972 | 1.1114 | 28/0/12 | 3159.9634 | 2.8837 | 27/0/13 |
| 0 | 10 | 9 | 0 | 34279.1669 | -0.0529 | 1290.0671 | -0.7767 | 24/0/16 | 3271.7759 | -0.5527 | 26/0/14 |
| 0 | 20 | 19 | 0 | 34079.8842 | 0.5288 | 1148.6315 | 10.2719 | 33/0/7 | 3071.9399 | 5.5890 | 28/0/12 |
| 0 | 50 | 49 | 0 | 34125.6258 | 0.3953 | 1201.0454 | 6.1774 | 28/0/12 | 3116.9755 | 4.2049 | 28/0/12 |
| 0 | 100 | 99 | 0 | 34205.9962 | 0.1607 | 1279.2364 | 0.0693 | 28/0/12 | 3196.9031 | 1.7484 | 23/0/17 |
| +10 | 10 | 19 | 0 | 34346.7656 | -0.2502 | 1319.8013 | -3.0995 | 19/0/21 | 3338.1235 | -2.5917 | 18/0/22 |
| +10 | 20 | 29 | 0 | 34226.5942 | 0.1006 | 1234.1657 | 3.5902 | 25/0/15 | 3217.8203 | 1.1056 | 20/0/20 |
| +10 | 50 | 59 | 0 | 34188.6321 | 0.2114 | 1243.3337 | 2.8740 | 26/0/14 | 3179.2819 | 2.2900 | 25/0/15 |
| +10 | 100 | 109 | 0 | 34224.9193 | 0.1055 | 1280.1241 | 0.0000 | 0/40/0 | 3215.4826 | 1.1774 | 23/0/17 |
| +25 | 10 | 34 | 0 | 34771.1856 | -1.4890 | 1575.5208 | -23.0756 | 13/0/27 | 3762.3618 | -15.6300 | 17/0/23 |
| +25 | 20 | 44 | 0 | 34472.5808 | -0.6174 | 1384.7876 | -8.1760 | 18/0/22 | 3463.8766 | -6.4566 | 20/0/20 |
| +25 | 50 | 74 | 0 | 34259.4633 | 0.0046 | 1282.8764 | -0.2150 | 21/0/19 | 3249.9942 | 0.1168 | 18/0/22 |
| +25 | 100 | 124 | 0 | 34261.2092 | -0.0005 | 1280.1241 | 0.0000 | 0/40/0 | 3251.3625 | 0.0747 | 23/0/17 |
| +50 | 10 | 59 | 0 | 34908.3338 | -1.8893 | 1539.4190 | -20.2554 | 4/0/36 | 3897.2575 | -19.7758 | 5/0/35 |
| +50 | 20 | 69 | 0 | 34571.8431 | -0.9071 | 1393.1945 | -8.8328 | 12/0/28 | 3561.2135 | -9.4481 | 9/0/31 |
| +50 | 50 | 99 | 0 | 34366.1464 | -0.3068 | 1281.3947 | -0.0993 | 20/0/20 | 3356.2551 | -3.1490 | 14/0/26 |
| +50 | 100 | 149 | 0 | 34291.2244 | -0.0881 | 1280.1241 | 0.0000 | 0/40/0 | 3280.9722 | -0.8353 | 17/0/23 |

Every row has 40 skips. In total **240 of 1120 skips** occur before the associated real change. Those six early-skip combinations are offset/d pairs (-50,10), (-50,20), (-50,50), (-25,10), (-25,20), and (-10,10), with actual skip offsets -41, -31, -1, -16, -6 and -1. All early events are retained and individually flagged in skip_events.csv; none were shifted to the true change or removed from scoring.

## Heatmaps

![True-boundary transition PRIAE](timing_sensitivity/results/figures/transition_PRIAE_heatmap.png)

The outlined row is perfect timing. Each panel uses its displayed symmetric color scale. Numerical ties are shown as zero. Late configurations whose skip falls after s+99 cannot change the first-100 trajectory except for negligible carryover from an earlier regime; a zero in that panel is a window consequence, not evidence that later adaptation cannot help.

## Comparison with the perfect-timing oracle

Every imperfect condition is compared with offset=0 at the **same delay**. Positive PRIAE here means lower error than that delay's perfect-timing oracle; negative values mean worse. This does not replace the primary comparison with SLWE. All 112 offset-zero scenario/delay trajectories are bit-identical to the previous oracle experiment.

| Detection offset | Delay | Full IAE minus perfect | Full PRIAE vs perfect (%) | 100 IAE minus perfect | 100 PRIAE vs perfect (%) | 500 IAE minus perfect | 500 PRIAE vs perfect (%) |
| --- | --- | --- | --- | --- | --- | --- | --- |
| -50 | 10 | 451.9170 | -1.3183 | 103.4044 | -8.0154 | 149.1698 | -4.5593 |
| -50 | 20 | 523.0270 | -1.5347 | 231.7614 | -20.1772 | 334.8148 | -10.8991 |
| -50 | 50 | 189.1051 | -0.5541 | 110.8407 | -9.2287 | 187.8512 | -6.0267 |
| -50 | 100 | -105.8435 | 0.3094 | -87.5585 | 6.8446 | -104.4736 | 3.2680 |
| -25 | 10 | 363.7887 | -1.0613 | 153.3773 | -11.8891 | 208.1987 | -6.3635 |
| -25 | 20 | 447.6484 | -1.3135 | 283.8218 | -24.7096 | 405.5498 | -13.2017 |
| -25 | 50 | -69.9847 | 0.2051 | -62.0923 | 5.1699 | -68.5908 | 2.2006 |
| -25 | 100 | -89.1086 | 0.2605 | -44.1835 | 3.4539 | -88.0824 | 2.7552 |
| -10 | 10 | 346.1239 | -1.0097 | 231.8327 | -17.9706 | 338.5263 | -10.3469 |
| -10 | 20 | 87.4526 | -0.2566 | 62.0426 | -5.4014 | 88.5371 | -2.8821 |
| -10 | 50 | -73.6593 | 0.2158 | -42.3549 | 3.5265 | -72.9091 | 2.3391 |
| -10 | 100 | -37.3483 | 0.1092 | -13.3392 | 1.0427 | -36.9397 | 1.1555 |
| 0 | 10 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 0 | 20 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 0 | 50 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| 0 | 100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| +10 | 10 | 67.5987 | -0.1972 | 29.7343 | -2.3049 | 66.3475 | -2.0279 |
| +10 | 20 | 146.7100 | -0.4305 | 85.5342 | -7.4466 | 145.8804 | -4.7488 |
| +10 | 50 | 63.0063 | -0.1846 | 42.2882 | -3.5210 | 62.3064 | -1.9989 |
| +10 | 100 | 18.9231 | -0.0553 | 0.8877 | -0.0694 | 18.5795 | -0.5812 |
| +25 | 10 | 492.0187 | -1.4353 | 285.4537 | -22.1270 | 490.5859 | -14.9945 |
| +25 | 20 | 392.6967 | -1.1523 | 236.1561 | -20.5598 | 391.9368 | -12.7586 |
| +25 | 50 | 133.8375 | -0.3922 | 81.8309 | -6.8133 | 133.0187 | -4.2676 |
| +25 | 100 | 55.2130 | -0.1614 | 0.8877 | -0.0694 | 54.4594 | -1.7035 |
| +50 | 10 | 629.1668 | -1.8354 | 249.3519 | -19.3286 | 625.4816 | -19.1175 |
| +50 | 20 | 491.9590 | -1.4435 | 244.5630 | -21.2917 | 489.2736 | -15.9272 |
| +50 | 50 | 240.5206 | -0.7048 | 80.3493 | -6.6899 | 239.2796 | -7.6767 |
| +50 | 100 | 85.2282 | -0.2492 | 0.8877 | -0.0694 | 84.0691 | -2.6297 |

An imperfect point that happens to beat offset=0 is an observed condition on this grid, not a selected offset for a detector or evidence that inaccurate detection is intrinsically desirable. [Heatmap relative to perfect timing](timing_sensitivity/results/figures/heatmap_vs_perfect.png).

## How much detection delay is tolerated?

| Skip delay | Beneficial tested offsets: 100 | Beneficial tested offsets: 500 | Beneficial tested offsets: full | Beneficial in all three |
| --- | --- | --- | --- | --- |
| 10 | none | none | none | none |
| 20 | -10, 0, +10 | -10, 0, +10 | -10, 0, +10 | -10, 0, +10 |
| 50 | -25, -10, 0, +10 | -25, -10, 0, +10, +25 | -25, -10, 0, +10, +25 | -25, -10, 0, +10 |
| 100 | -50, -25, -10, 0 | -50, -25, -10, 0, +10, +25 | -50, -25, -10, 0, +10 | -50, -25, -10, 0 |

These are **sets of tested offsets**, not an inferred continuous safe interval. For d=20, the largest tested beneficial positive offset is +10 observations for first-100 and +10 for first-500. Nothing beyond the tested +50 offset was measured. Other delays can have different acceptable sets because both the evidence interval and actual skip time change with offset.

## Is early detection more harmful than late detection?

For equal offset magnitudes 10, 25 and 50 at every delay, early timing had higher pooled first-100 IAE in **3/12** pairs and higher first-500 IAE in **2/12** pairs. This is a descriptive count; the paired grid entries and reused transitions are not independent repetitions. Full matched differences are in early_late_comparison.csv.

Early detection can include old-regime observations in the d-sample reference interval or execute the entire skip before the new regime begins. A late reference interval contains only new-regime observations but postpones adaptation. These are measured schedule/evidence differences; they do not establish a universal causal ranking of early and late detections. For each event, the CSV records the old/new observation counts in its reference interval and its actual skip offset.

## Does d=20 remain useful?

| Detection offset | Full PRIAE (%) | 100 PRIAE (%) | 100 wins/ties/losses | 500 PRIAE (%) | 500 wins/ties/losses | Mean immediate TV change |
| --- | --- | --- | --- | --- | --- | --- |
| -50 | -0.9978 | -7.8327 | 9/0/31 | -4.7010 | 11/0/29 | 0.1943 |
| -25 | -0.7778 | -11.8996 | 11/0/29 | -6.8749 | 11/0/29 | 0.1857 |
| -10 | 0.2735 | 5.4253 | 27/0/13 | 2.8679 | 30/0/10 | -0.0364 |
| 0 | 0.5288 | 10.2719 | 33/0/7 | 5.5890 | 28/0/12 | -0.0770 |
| 10 | 0.1006 | 3.5902 | 25/0/15 | 1.1056 | 20/0/20 | -0.0386 |
| 25 | -0.6174 | -8.1760 | 18/0/22 | -6.4566 | 20/0/20 | 0.0481 |
| 50 | -0.9071 | -8.8328 | 12/0/28 | -9.4481 | 9/0/31 | 0.1084 |

The table separates pooled improvement from how many individual transition windows improved. An immediate error reduction is measured at the same sample before/after the jump and does not by itself guarantee a better future error trajectory. Immediate improved/tied/worse counts and full per-event values are retained for **every** offset/delay in summary.csv and skip_events.csv.

## Which conditions consistently worsen estimation?

Conditions worse than SLWE in **all three pooled scores** (full, first-100 and first-500): (offset -50, d=10); (offset -50, d=20); (offset -50, d=50); (offset -25, d=10); (offset -25, d=20); (offset -10, d=10); (offset 0, d=10); (offset +10, d=10); (offset +25, d=10); (offset +25, d=20); (offset +50, d=10); (offset +50, d=20); (offset +50, d=50).

Conditions worsening a **strict majority** of the 40 transition windows in both first-100 and first-500 scores: (offset -50, d=10); (offset -50, d=20); (offset -50, d=50); (offset -25, d=10); (offset -25, d=20); (offset -10, d=10); (offset +10, d=10); (offset +25, d=10); (offset +50, d=10); (offset +50, d=20). Conditions worsening every first-100 transition: none. Conditions worsening every first-500 transition: none. These distinct criteria avoid equating a pooled loss with universal harm.

## Curves around true changes

![Predeclared d=20 configurations](timing_sensitivity/results/figures/representative_d20_curves.png)

The configurations (-50,-10,0,+10,+50) at d=20 and the first upstream scenario were fixed before evaluation. Dotted lines indicate the actual skip times; shading marks the first 100 after the **true** change. The left panel averages 40 reused-recording transitions; the right is the fixed L0 OK→IR007 example. [All offsets and all delays](timing_sensitivity/results/figures/mean_error_all_delays.png) are plotted separately. Matching PDFs and all plotted mean curves as CSV are retained.

## Is the useful range enough to justify an online trigger study?

Some imperfect-timing conditions retain gains in all three pooled scores, which supports a further study of timing accuracy and false-alarm control. The grid contains 8 imperfect-timing combinations with lower pooled full, first-100 and first-500 IAE. That is evidence about these schedules and empirical targets, not a deployable detector, a tuned delay, or a claim of population-level robustness.

This simulation always associates exactly one detection and one skip with every true transition. It does not test missed changes, false detections away from changes, repeated triggering, or a detector's ability to achieve the measured timing offsets. A next experiment should predeclare held-out recordings/loads and timing-error/false-event schedules while preserving the same formula and all four delays. No new detector or estimator equation was introduced here.

## Baselines and verification

| Frozen baseline / perfect oracle | Full IAE | Full PRIAE (%) | 100 IAE | 100 PRIAE (%) | 500 IAE | 500 PRIAE (%) | Skips |
| --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 34261.0498 | 0.0000 | 1280.1241 | 0.0000 | 3253.7934 | 0.0000 | 0 |
| original_skipping | 106566.6212 | -211.0431 | 1617.1674 | -26.3290 | 6701.8296 | -105.9697 | 22667 |
| oracle_reset_d10 | 34279.1669 | -0.0529 | 1290.0671 | -0.7767 | 3271.7759 | -0.5527 | 40 |
| oracle_reset_d20 | 34079.8842 | 0.5288 | 1148.6315 | 10.2719 | 3071.9399 | 5.5890 | 40 |
| oracle_reset_d50 | 34125.6258 | 0.3953 | 1201.0454 | 6.1774 | 3116.9755 | 4.2049 | 40 |
| oracle_reset_d100 | 34205.9962 | 0.1607 | 1279.2364 | 0.0693 | 3196.9031 | 1.7484 | 40 |

Independent saved-artifact verification passed for **784 new estimator runs**, **11,424,000 probability vectors**, **1120 non-jumping reference refreshes**, **1120 skips** and **1120 true-boundary transition rows**. Invalid vectors at tolerance 1e-10: zero; no clipping or renormalization. Maximum ordinary-update discrepancy 0; maximum direct weighted-histogram skip discrepancy 2.331e-15; maximum IAE recomputation discrepancy 4.547e-13. Strict floating-point bound excursions are retained separately in probability_validation.csv. Previous experiment hashes still match. See [reproduction instructions](timing_sensitivity/README.md), frozen_manifest.json and the new CSV/trajectory artifacts under timing_sensitivity/.
