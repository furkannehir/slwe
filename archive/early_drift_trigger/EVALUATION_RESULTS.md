# Early drift detection: exploratory reserved-load results

The new detectors act earlier and improve **first100 transition error**, but they do **not** provide reliable10–30-observation detection with low within-regime triggering. The short-window detector finds **1/20,1/20,5/20** changes within10/20/30 observations; the accumulator finds **2/20,6/20,8/20**. First100 PRIAE is **+4.5346% / +1.9050%** for short-window M20/M50 and **+0.1368% / +3.3118%** for sequential M20/M50. Positive denotes less error than SLWE.

Every selected method worsens first500 and full-sequence IAE. Short-window full PRIAE is **-6.0605% / -3.0469%**; sequential full PRIAE is **-31.3534% / -11.5621%**. Excluding initialization preserves these losses. Early action improves a narrow adaptation window but does not achieve the overall objective on these recordings.

The age-based implementation behaves as requested: all40 short-window M20 skips happen on the detection observation, with actual m23..32. M50 waits only until age50, rather than adding50 observations. Reference age is counted correctly and probabilities remain valid; the negative results are not caused by double updates or a changed extrapolation formula.

## Protocol, baselines and scoring

Reuse all28 prepared CWRU scenarios, K27, unchanged preprocessing/chronological ordering and artificial boundaries at6000/12000. Loads0/1 provide14 development scenarios;2/3 provide14 evaluation scenarios,204,000 observations and20 transitions per split. The two selected configurations were frozen before evaluation existed. Recordings and transition pairs recur across scenarios and were examined previously. Results are descriptive/exploratory, without independence-based significance tests or confidence intervals.

Both detectors receive categorical observations only. The historical q is an online estimate from preceding observations, not an empirical regime target. Stored score streams are causal prefix functions; controllers read only their current packet. Onsets use available observations and actual stored tracker snapshots. Lambda=.99, the original SLWE update, skip formula and post-skip behavior are unchanged. Original threshold skipping retains w10/theta .025. The previously selected adaptive-window trajectories are reused exactly.

IAE sums post-observation total variation against existing full-regime empirical references. PRIAE=`100*(IAE_SLWE-IAE_method)/IAE_SLWE`. True-boundary windows use offsets0..99/0..499 independently of detected timing. “Within B observations” uses offsets0..B-1; delay offset9 is the tenth post-change observation. Startup exclusion removes indices0..499 from both scores. Empirical regime targets summarize fluctuations; they are not known instantaneous physical distributions. No targets or true boundaries enter an online decision.

New M20/M50 are minimum **reference ages**. Previous adaptive d20/d50 are additional post-detection delays, preserved as earlier baselines. Their labels must not be mistaken for equal actual reference intervals. The scheduling distinction is explicit in the timing table.

## Accuracy at both age targets

| Method / age target | Full IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Excluding first500 % | Skips | Skips /1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 16973.4741 | 0.0000 | 614.1920 | 0.0000 | 1578.8396 | 0.0000 | 0.0000 | 0 | 0.0000 |
| Original Skipping | 52774.7617 | -210.9249 | 816.2978 | -32.9060 | 3309.5864 | -109.6214 | -227.6781 | 11288 | 55.3333 |
| Previous adaptive, d=20 | 16972.4734 | 0.0059 | 614.1920 | 0.0000 | 1576.4416 | 0.1519 | 0.0064 | 11 | 0.0539 |
| Previous adaptive, d=50 | 16974.3491 | -0.0052 | 614.1920 | 0.0000 | 1578.2088 | 0.0400 | -0.0056 | 11 | 0.0539 |
| Short, M=20 | 18002.1588 | -6.0605 | 586.3406 | 4.5346 | 1675.9224 | -6.1490 | -6.5624 | 40 | 0.1961 |
| Short, M=50 | 17490.6423 | -3.0469 | 602.4916 | 1.9050 | 1643.8345 | -4.1166 | -3.2992 | 40 | 0.1961 |
| Sequential, M=20 | 22295.2321 | -31.3534 | 613.3519 | 0.1368 | 1817.2374 | -15.0996 | -33.9496 | 236 | 1.1569 |
| Sequential, M=50 | 18935.9663 | -11.5621 | 593.8510 | 3.3118 | 1617.7579 | -2.4650 | -12.5195 | 231 | 1.1324 |

The new methods improve first100 error over the previous adaptive trigger, which had0% improvement there. The previous adaptive first500/full effects are much better: its small positive first500 corrections avoid most of the new false-event cost. Thus “earlier detection” is not synonymous with a better estimator. Original threshold skipping remains much worse overall, but beating that baseline alone would not establish a useful improvement over conventional SLWE.

| HP | Method | Full PRIAE % | First100 % | First500 % | Excluding startup % | Skips |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | Short, M=20 | -4.4010 | 2.7299 | -0.5878 | -4.7520 | 15 |
| 2 | Short, M=50 | -2.2173 | 1.1447 | -1.2266 | -2.3941 | 15 |
| 2 | Sequential, M=20 | -27.3498 | -7.8320 | -14.8352 | -29.5311 | 106 |
| 2 | Sequential, M=50 | -10.2465 | 1.7756 | -2.0754 | -11.0638 | 106 |
| 3 | Short, M=20 | -7.8179 | 6.5379 | -12.1523 | -8.4906 | 25 |
| 3 | Short, M=50 | -3.9255 | 2.7489 | -7.2364 | -4.2632 | 25 |
| 3 | Sequential, M=20 | -35.5929 | 8.9822 | -15.3849 | -38.6557 | 130 |
| 3 | Sequential, M=50 | -12.9552 | 5.0170 | -2.8855 | -14.0700 | 125 |

## Early hits, misses and outside events

| Method | Raw hit10 /20 | Raw hit20 | Raw hit30 | Accepted hit10 | Accepted hit20 | Accepted hit30 | Missed100 /20 | Missed500 /20 | Median hit delay100 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Previous adaptive, d=20 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 9 | — |
| Previous adaptive, d=50 | 0 | 0 | 0 | 0 | 0 | 0 | 20 | 9 | — |
| Short, M=20 | 1 | 1 | 5 | 1 | 1 | 5 | 12 | 12 | 28.0000 |
| Short, M=50 | 1 | 1 | 5 | 1 | 1 | 5 | 12 | 12 | 28.0000 |
| Sequential, M=20 | 2 | 6 | 8 | 2 | 6 | 8 | 4 | 2 | 29.0000 |
| Sequential, M=50 | 2 | 6 | 8 | 2 | 6 | 8 | 4 | 2 | 29.0000 |

Coverage is not reliable in the requested range:75% of changes miss the short detector's first30 window, and60% miss the accumulator's. Sequential detection eventually finds18/20 within500, versus8/20 for short and11/20 for the adaptive baseline. Conditional median delays describe different subsets of hits and should not be compared as if all methods found the same changes.

| Method | Raw entries | Accepted | Suppressed | Outside100 | Outside100 /1k exposure | Outside500 | Outside500 /1k exposure | Skips | Skip gaps <=100 | Extra skips in500 | Startup skips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Previous adaptive, d=20 | 11 | 11 | 0 | 11 | 0.0545 | 0 | 0.0000 | 11 | 0 | 0.0000 | 0 |
| Previous adaptive, d=50 | 11 | 11 | 0 | 11 | 0.0545 | 0 | 0.0000 | 11 | 0 | 0.0000 | 0 |
| Short, M=20 | 40 | 40 | 0 | 32 | 0.1584 | 29 | 0.1495 | 40 | 0 | 3.0000 | 0 |
| Short, M=50 | 40 | 40 | 0 | 32 | 0.1584 | 29 | 0.1495 | 40 | 0 | 3.0000 | 0 |
| Sequential, M=20 | 253 | 236 | 17 | 220 | 1.0891 | 206 | 1.0619 | 236 | 0 | 12.0000 | 0 |
| Sequential, M=50 | 253 | 231 | 22 | 215 | 1.0644 | 201 | 1.0361 | 231 | 0 | 10.0000 | 0 |

Short makes40 accepted entries,29 outside first500 windows. Sequential accepts236 /231 entries,206 /201 outside500, suppressing17 /22 additional raw entries. These are timing diagnostics rather than independently verified physical false positives: the recording excerpts can fluctuate internally. Nevertheless they expose the considerable within-regime triggering cost relative to20 artificial transitions.

There are zero<=100-observation skip gaps, enforced by the cooldown design. That does **not** mean excessive triggering is solved: the accumulator still produces hundreds of accepted events separated by longer gaps, and multiple events occur within some true first500 windows. The latch guarantees at most one skip per accepted episode, not one per physical distribution transition. [transition_diagnostics.csv](evaluation/transition_diagnostics.csv) records pre-boundary detector states, early scores and first accepted references. A detector already in drift/cooldown at a true change can miss a new entry.

![Detection and skip timelines](evaluation/figures/detection_timelines.png)

Circles are accepted detections; ticks are actual skips. Shading marks first30 observations. The plotted indices map to scenarios/boundaries in [timeline_mapping.csv](evaluation/timeline_mapping.csv). Repeated recording pairs are not independent successes.

## Actual references, eligibility and immediate effects

| Method | Min actual m | Median m | Max m | Same-sample skips | Median wait | Max wait | Median extrapolation gain | Median reference offset in500 | Min ref offset | Max ref offset |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Previous adaptive, d=20 | 140 | 280.0000 | 390 | 0 | 20.0000 | 20 | 1.0638 | 0.0000 | -10 | 10 |
| Previous adaptive, d=50 | 170 | 310.0000 | 420 | 0 | 50.0000 | 50 | 1.0464 | 0.0000 | -10 | 10 |
| Sequential, M=20 | 20 | 25.0000 | 58 | 195 | 0.0000 | 7 | 4.5009 | 23.0000 | -24 | 478 |
| Sequential, M=50 | 50 | 50.0000 | 58 | 4 | 25.0000 | 37 | 2.5317 | 18.0000 | -24 | 442 |
| Short, M=20 | 23 | 30.0000 | 32 | 40 | 0.0000 | 0 | 3.8417 | 4.0000 | -15 | 257 |
| Short, M=50 | 50 | 50.0000 | 50 | 0 | 20.0000 | 27 | 2.5317 | 4.0000 | -15 | 257 |

Short M20 performs all40 skips immediately with m23..32; short M50 has m50 throughout and waits up to27 observations, just enough for its reference to age. Sequential M20 skips immediately195/236 times; M50 only4/231 times because most detected references are younger than50. Its actual m ranges20..58 /50..58. Previous adaptive m140..390 /170..420 illustrates how this experiment removes the earlier extra wait and avoids nearly inert old-reference extrapolations.

The inferred reference is not consistently accurate. Among all skips in true first500 windows, short reference offsets range-15..257; sequential ranges-24..478 for M20. These ranges include later repeat events; [reference_skip_timing.csv](evaluation/reference_skip_timing.csv) and the first-entry diagnostics distinguish them. A bounded recent suffix estimate can localize a fresh excursion rather than the original annotated transition. No true boundary is used to correct it.

| Method | Immediate improved | Immediate worse | Same-sample skips | Total skips |
| --- | --- | --- | --- | --- |
| Short, M=20 | 6 | 34 | 40 | 40 |
| Short, M=50 | 4 | 36 | 0 | 40 |
| Sequential, M=20 | 9 | 227 | 195 | 236 |
| Sequential, M=50 | 10 | 221 | 4 | 231 |

| Method | Mean immediate TV change | Mean excluding startup |
| --- | --- | --- |
| Previous adaptive, d=20 | -0.0047 | -0.0047 |
| Previous adaptive, d=50 | 0.0035 | 0.0035 |
| Sequential, M=20 | 0.2980 | 0.2980 |
| Sequential, M=50 | 0.1328 | 0.1328 |
| Short, M=20 | 0.3559 | 0.3559 |
| Short, M=50 | 0.1988 | 0.1988 |

Immediate change compares pre-jump and post-jump errors at the same observation and target. Positive is harmful. Short M20 worsens34/40 events and M50 worsens36/40; sequential worsens227/236 and221/231. These effects are compatible with valid probability vectors: the unchanged formula yields a normalized weighted histogram of the inferred interval, which can be an inaccurate estimate of a full-regime distribution. Correct age accounting ensures the intended operation; it does not guarantee beneficial estimates from short, dependent or selected samples.

| Method | Phase | Skips | Improved | Worse | Mean TV change |
| --- | --- | --- | --- | --- | --- |
| Sequential, M=20 | startup_first500 | 0 | 0 | 0 | — |
| Sequential, M=20 | post100 | 16 | 9 | 7 | -0.0107 |
| Sequential, M=20 | post100_499 | 14 | 0 | 14 | 0.3475 |
| Sequential, M=20 | outside_post500_excluding_startup | 206 | 0 | 206 | 0.3187 |
| Sequential, M=50 | startup_first500 | 0 | 0 | 0 | — |
| Sequential, M=50 | post100 | 16 | 10 | 6 | -0.0421 |
| Sequential, M=50 | post100_499 | 12 | 0 | 12 | 0.1404 |
| Sequential, M=50 | outside_post500_excluding_startup | 203 | 0 | 203 | 0.1462 |
| Short, M=20 | startup_first500 | 0 | 0 | 0 | — |
| Short, M=20 | post100 | 8 | 6 | 2 | -0.0724 |
| Short, M=20 | post100_499 | 3 | 0 | 3 | 0.4530 |
| Short, M=20 | outside_post500_excluding_startup | 29 | 0 | 29 | 0.4640 |
| Short, M=50 | startup_first500 | 0 | 0 | 0 | — |
| Short, M=50 | post100 | 7 | 4 | 3 | -0.0811 |
| Short, M=50 | post100_499 | 4 | 0 | 4 | 0.2810 |
| Short, M=50 | outside_post500_excluding_startup | 29 | 0 | 29 | 0.2551 |

## First100 gains versus later losses

| Method | 100 improved /20 | 100 tied | 100 worse | 500 improved /20 | 500 tied | 500 worse |
| --- | --- | --- | --- | --- | --- | --- |
| Previous adaptive, d=20 | 0.0000 | 20.0000 | 0.0000 | 4.0000 | 9.0000 | 7.0000 |
| Previous adaptive, d=50 | 0.0000 | 20.0000 | 0.0000 | 4.0000 | 9.0000 | 7.0000 |
| Short, M=20 | 8.0000 | 10.0000 | 2.0000 | 4.0000 | 10.0000 | 6.0000 |
| Short, M=50 | 6.0000 | 11.0000 | 3.0000 | 3.0000 | 10.0000 | 7.0000 |
| Sequential, M=20 | 9.0000 | 2.0000 | 9.0000 | 4.0000 | 0.0000 | 16.0000 |
| Sequential, M=50 | 10.0000 | 2.0000 | 8.0000 | 7.0000 | 0.0000 | 13.0000 |

The following partitions `IAE_method-IAE_SLWE`, so negative helps. “Tail” means later-regime offsets>=500, not a claim of physical stationarity.

| Method | Initial regime delta | First100 delta | 100..499 delta | Tail delta |
| --- | --- | --- | --- | --- |
| Original Skipping | 11555.3595 | 202.1059 | 1528.6409 | 22515.1814 |
| Previous adaptive, d=20 | 0.0000 | 0.0000 | -2.3980 | 1.3972 |
| Previous adaptive, d=50 | 0.0000 | 0.0000 | -0.6308 | 1.5058 |
| Sequential, M=20 | 0.0000 | -0.8401 | 239.2380 | 5083.3602 |
| Sequential, M=50 | 0.0000 | -20.3410 | 59.2593 | 1923.5738 |
| SLWE | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Short, M=20 | 0.0000 | -27.8514 | 124.9342 | 931.6019 |
| Short, M=50 | 0.0000 | -11.7003 | 76.6953 | 452.1733 |

All selected new methods make zero startup skips. Their full-sequence losses therefore remain after removing initialization: short **-6.5624% / -3.2992%**, sequential **-33.9496% / -12.5195%**. The negative result is not hidden or reversed by startup gains. First100 improvements are offset by later errors and within-regime events.

## Count-and-age-matched random timing

Five fixed-seed controls match each selected method's per-scenario completed count, ordered actual reference ages m and detection ages. Nonoverlapping intervals are placed without labels and replayed through the same historical-reference and age-eligibility operation, including immediate jumps. They are offline controls, not deployable detectors. Cooldown spacing, reference location and episode states differ; this is not a complete causal decomposition.

| Method | Online100 % | Random mean100 % | Better /5 for100 | Online500 % | Random mean500 % | Better /5 for500 | Online full % | Random mean full % | Better /5 full |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Short, M=20 | 4.5346 | -0.0590 | 5 | -6.1490 | -1.0660 | 0 | -6.0605 | -2.5701 | 0 |
| Short, M=50 | 1.9050 | -0.0919 | 5 | -4.1166 | -1.2294 | 0 | -3.0469 | -1.6630 | 0 |
| Sequential, M=20 | 0.1368 | -1.8593 | 5 | -15.0996 | -6.8622 | 0 | -31.3534 | -11.5598 | 0 |
| Sequential, M=50 | 3.3118 | 0.2582 | 5 | -2.4650 | -3.5924 | 4 | -11.5621 | -5.7384 | 0 |

Every selected configuration beats all5 controls on first100 error, but loses to all5 on full IAE. This is evidence that event placement matters beyond total count and reference age on these fixed streams, with opposing early and long-run effects. Triggering on strong recent empirical excursions plausibly selects particularly noisy intervals; the large immediate errors support that explanation but do not establish it as the sole cause. Random controls also worsen full error relative to SLWE, so fewer/other placements alone do not demonstrate general usefulness of these short-interval extrapolations.

Full ranges and startup-excluded comparisons are in [matched_control_comparison.csv](evaluation/matched_control_comparison.csv). No configuration is chosen from the reserved or random-control outcomes.

## Oracle context and reference-age interpretation

Earlier perfect-reference-reset oracle results are recomputed on the same reserved loads. They use true boundaries only in their own offline schedules; those labels never enter the new methods.

| Oracle context | First100 % | First500 % | Full % | Skips |
| --- | --- | --- | --- | --- |
| Perfect-reference oracle, d=20 | 11.0784 | 4.7931 | 0.4395 | 20 |
| Perfect-reference oracle, d=50 | 4.1150 | 2.0953 | 0.1864 | 20 |

These schedules provide an upper-performance **reference**, not a deployable competitor or a universal mathematical bound. Their reference is exactly at the true boundary, m exactly20/50, with one skip per transition. The new methods often have uncertain references, extra events and m above the target. They recover some first100 benefit but do not reproduce the oracle's favorable first500/full behavior.

Correct reference-age accounting is mathematically necessary and independently verified here: m includes all observations since the stored snapshot, including the detector's observation exactly once. We do not implement an incorrect-count comparator because that would change the requested skipping mathematics. Relative to the previous adaptive experiment, detection, onset estimates, actual ages, event counts and waiting semantics all change together; their individual causal contributions cannot be inferred from that baseline comparison alone.

## Dependence and false-alarm limitations

Thresholds/limits are empirical parameters, not IID-calibrated significance levels. Overlapping recent windows are strongly dependent, and serially dependent categorical observations can generate sustained distances under an unchanged mechanism. The previous CWRU vector-autocorrelation measurements are reused with source hashes in dependence_provenance.json. Their oscillatory values and block correlations do not justify independence.

| Representation | Lag observations | Median rho | Min rho | Max rho |
| --- | --- | --- | --- | --- |
| block_vector | 5 | 0.2083 | -0.0280 | 0.4537 |
| block_vector | 25 | -0.0934 | -0.2816 | -0.0031 |
| block_vector | 50 | 0.0283 | -0.0616 | 0.0551 |
| block_vector | 125 | -0.0022 | -0.0569 | 0.2099 |
| block_vector | 250 | -0.1150 | -0.1621 | 0.0438 |
| symbol_onehot | 1 | -0.0134 | -0.1037 | 0.3006 |
| symbol_onehot | 5 | 0.1250 | -0.0232 | 0.2281 |
| symbol_onehot | 10 | -0.0191 | -0.0697 | 0.0152 |
| symbol_onehot | 25 | -0.0133 | -0.1728 | 0.0161 |
| symbol_onehot | 50 | -0.0282 | -0.1090 | 0.0180 |

A fixed stress diagnostic generates five5000-observation stationary streams per condition with categorical probabilities(.7,.2,.1), either IID or with .97 persistence. Both selected detectors give zero IID entries here but **79 short /124 sequential entries** on persistent stationary streams. The generating mechanism never changes. These are raw entries, before tracker cooldown; the counts illustrate dependence sensitivity, not a calibrated CWRU false-alarm estimate.

| Family | Persistence | Streams | Total stationary entries | Mean entries | Max entries |
| --- | --- | --- | --- | --- | --- |
| sequential | 0.0000 | 5 | 0 | 0.0000 | 0 |
| sequential | 0.9700 | 5 | 124 | 24.8000 | 27 |
| short | 0.0000 | 5 | 0 | 0.0000 | 0 |
| short | 0.9700 | 5 | 79 | 15.8000 | 20 |

The accumulator adapts the rectified-sum idea described by [NIST](https://itl.nist.gov/div898/software/dataplot/refman1/auxillar/cusum.htm); it is not the classical standardized CUSUM with its calibration. The additional categorical-window fitting, overlap and temporal dependence are reasons those guarantees cannot be transferred. No stress results are used to retune the selected configurations.

## Curves and answers

![Average transition errors](evaluation/figures/transition_errors.png)

![Error difference from SLWE](evaluation/figures/transition_error_difference.png)

The means describe20 reused transitions; shading in the main curves distinguishes first30 and the rest of first100. [Representative curves](evaluation/figures/representative_errors.png) use the first scenario/first change of each reserved load as fixed before evaluation. Matching PDFs and numerical aligned curves are saved.

1. **Can we reliably detect meaningful changes in10–30 observations?** Not with these selected detectors on these streams: only5/20 or8/20 changes receive accepted entries within30, and both generate many outside-window events. Earlier detection is demonstrated for some cases, not reliable detection with low false triggering.
2. **Does early detection improve skipping versus adaptive windows?** Yes for first100 PRIAE at both target ages, but no for first500/full accuracy. Removing the extra wait works, while harmful events overwhelm the overall result.
3. **Does correctly counting reference age improve extrapolation?** It implements the intended valid operation and enables same-sample skipping when eligible. It does not itself establish better estimation; no incorrect-counter experiment is included, and the adaptive comparison changes several timing variables together.
4. **Can these methods beat SLWE at real-world transitions without excessive false alarms?** They beat it in the first100 window but fail the combined criterion: first500/full errors increase, most jumps worsen immediate error, and within-regime events remain frequent. No consistently useful online trigger is established.

The limits are specific to this small predeclared search, marginal histogram detector, retrospective onset heuristic, fixed controller and empirical CWRU targets. Reused recordings/artificial boundaries limit generalization. The result does not prove that every possible early detector or the unchanged skip formula must fail. No additional algorithm is implemented after these outcomes.

## Validation and preservation

All12 validation tests pass, including the explicit detection-age25/M20 immediate-skip and M50 exact-age cases. Independent audits passed **1064 development** and **392 evaluation** method runs, **21,216,000 probability vectors**, **7,752,000 per-observation detector decisions**, and280 count/age-matched controls. They reconstruct scores from raw prefix counts, verify episode/accumulator states, replay pre-update restoration and one ordinary update per symbol, check every actual age/due time, compare unchanged formulas with weighted histograms, recompute early-hit/error metrics and verify prior baselines exactly.

Invalid probability vectors at1e-10 tolerance: **0**. No clipping or renormalization is introduced. Maximum independently recomputed metric discrepancy is 9.09e-13; maximum weighted-skip discrepancy is 3.36e-15. Roundoff diagnostics remain recorded.

The source/grid/objective freeze and pre-evaluation selection hashes protect the protocol. The previous experiment chain and manuscript hashes are verified; all outputs here are new. [README.md](README.md) gives reproduction commands and file descriptions. No research-paper file was modified.
