# Adaptive-window skipping: reserved CWRU evaluation

The adaptive window inferred useful **historical reference locations**, but detected changes too late to produce a substantial estimation improvement. The selected configuration reduced first500 IAE by **0.151881% at d20** and **0.039951% at d50**, with **no first100 improvement**. Full PRIAE was **+0.005896% / -0.005156%**; after excluding initialization it was **+0.006384% / -0.005582%**. Positive denotes improvement. The d50 method is slightly worse than SLWE overall.

It completed11 skips per delay, detected11/20 changes within500 observations and none within100, and made no startup skips. All11 detected reference starts were within10 observations of the nearest true change, but the actual d20 skips occurred at offsets139..399, with **m140..390**. Detection was late even when the inferred past cut was accurate. The unchanged extrapolation gain was consequently only about1.02..1.32, versus about5.49 for an oracle m20 interval. Better historical localization alone did not recover the earlier oracle benefit.

These are exploratory findings on reused recordings and artificial joins. The untuned anchor outperformed the selected configuration on reserved transition accuracy. No general performance improvement or calibrated false-alarm guarantee is established.

## Protocol and unchanged algorithms

All28 EMC-preprocessed CWRU scenarios are reused with K=27 and unchanged order inside each recording:14 load0/1 development scenarios and14 load2/3 evaluation scenarios,204,000 observations and20 reused artificial transitions per side. The selected configuration was frozen using audited development results before evaluation existed. Recordings were examined in previous experiments, so this split is not independent confirmation. There are no independence-based significance tests or confidence intervals across scenarios.

The categorical block detector receives observations only. It tests older/recent vector distributions with the bound described in [METHOD.md](METHOD.md), adapting a capped window by discarding an older side after significant changes. It never uses true boundaries, load/condition labels, empirical targets or skipped estimates for an online decision. Stored monitoring packets are causal prefix functions, read only at current time. Full histories are retained for reproducibility, not consulted from the future.

Every tracker uses lambda=.99 and the exact original SLWE/skip body. A detected cut r retrieves the actual stored estimate after x[r-1], leaves the current estimate unchanged, and sets m to the number of observations since r. References crossing a previous jump are rejected. Actual skip time is `max(detection_t+d,r+minimum_evidence-1)`; d is an **additional** post-detection wait. Thus configured d20 is not a20-observation reference interval. The minimum-evidence and actual-wait diagnostics are saved. No clipping, normalization, adaptive lambda, alternative extrapolation or replay that rewrites past estimates was introduced.

Conventional SLWE, original skipping (w10,theta .025), and the previous Hellinger detector (interval25, .10/.025) are exact reused trajectories. Higher-order Hellinger is not substituted for the requested previous order-zero comparator. The anchor and simple fixed window were also frozen before development.

## Accuracy and skip frequency

IAE sums post-observation total variation against the existing complete-regime empirical references. PRIAE=`100*(IAE_SLWE-IAE_method)/IAE_SLWE`. First100/500 windows align to the **true** boundary regardless of detection time; first500 includes first100. Startup exclusion removes samples0..499 from both sides. Empirical regimes may themselves fluctuate, so these targets are offline summaries rather than known instantaneous physical distributions.

| Method / fixed delay | Full IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | PRIAE excluding first500 % | Skips | Skips /1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 16973.4741 | 0.0000 | 614.1920 | 0.0000 | 1578.8396 | 0.0000 | 0.0000 | 0 | 0.0000 |
| Original Skipping | 52774.7617 | -210.9249 | 816.2978 | -32.9060 | 3309.5864 | -109.6214 | -227.6781 | 11288 | 55.3333 |
| Previous Hellinger, d=20 | 17552.9442 | -3.4140 | 636.7817 | -3.6780 | 1694.5813 | -7.3308 | -6.5901 | 119 | 0.5833 |
| Previous Hellinger, d=50 | 16952.8682 | 0.1214 | 615.1608 | -0.1577 | 1597.5282 | -1.1837 | -2.9386 | 119 | 0.5833 |
| Adaptive anchor, d=20 | 16968.6308 | 0.0285 | 614.1920 | 0.0000 | 1573.8863 | 0.3137 | 0.0309 | 2 | 0.0098 |
| Adaptive anchor, d=50 | 16970.1351 | 0.0197 | 614.1920 | 0.0000 | 1575.4018 | 0.2177 | 0.0213 | 2 | 0.0098 |
| Adaptive selected, d=20 | 16972.4734 | 0.0059 | 614.1920 | 0.0000 | 1576.4416 | 0.1519 | 0.0064 | 11 | 0.0539 |
| Adaptive selected, d=50 | 16974.3491 | -0.0052 | 614.1920 | 0.0000 | 1578.2088 | 0.0400 | -0.0056 | 11 | 0.0539 |
| Fixed window, d=20 | 16971.4952 | 0.0117 | 614.1920 | 0.0000 | 1576.7328 | 0.1334 | 0.0126 | 2 | 0.0098 |
| Fixed window, d=50 | 16971.8836 | 0.0094 | 614.1920 | 0.0000 | 1577.1204 | 0.1089 | 0.0101 | 2 | 0.0098 |

The adaptive methods improve transition and startup-excluded accuracy relative to the prior Hellinger trigger, whose frequent later skips remain harmful. That comparison changes both event count and placement. The selected method's small gains over SLWE are not a consistent overall win: d20 helps very slightly, d50 loses slightly. The anchor's .3137% / .2177% first500 gains exceed the selected method. The optimized d50 full result also does not beat the previous Hellinger d50 full result, which benefited from startup; its startup-excluded score is much less harmful.

| HP | Method | Full PRIAE % | First100 % | First500 % | Excluding startup % | Skips |
| --- | --- | --- | --- | --- | --- | --- |
| 2 | Previous Hellinger, d=20 | -3.1531 | -6.6774 | -10.2008 | -5.5404 | 63 |
| 2 | Previous Hellinger, d=50 | -0.2681 | -1.7867 | -2.9364 | -3.1301 | 63 |
| 2 | Adaptive anchor, d=20 | 0.0116 | 0.0000 | 0.1472 | 0.0125 | 1 |
| 2 | Adaptive anchor, d=50 | 0.0023 | 0.0000 | 0.0462 | 0.0025 | 1 |
| 2 | Adaptive selected, d=20 | -0.0346 | 0.0000 | -0.2545 | -0.0373 | 6 |
| 2 | Adaptive selected, d=50 | -0.0466 | 0.0000 | -0.3796 | -0.0504 | 6 |
| 2 | Fixed window, d=20 | -0.0012 | 0.0000 | 0.0093 | -0.0013 | 1 |
| 2 | Fixed window, d=50 | -0.0019 | 0.0000 | 0.0013 | -0.0021 | 1 |
| 3 | Previous Hellinger, d=20 | -3.6902 | -0.3486 | -4.2326 | -7.7081 | 56 |
| 3 | Previous Hellinger, d=50 | 0.5339 | 1.6504 | 0.7083 | -2.7346 | 56 |
| 3 | Adaptive anchor, d=20 | 0.0465 | 0.0000 | 0.4934 | 0.0505 | 1 |
| 3 | Adaptive anchor, d=50 | 0.0381 | 0.0000 | 0.4029 | 0.0413 | 1 |
| 3 | Adaptive selected, d=20 | 0.0488 | 0.0000 | 0.5905 | 0.0530 | 5 |
| 3 | Adaptive selected, d=50 | 0.0388 | 0.0000 | 0.4929 | 0.0421 | 5 |
| 3 | Fixed window, d=20 | 0.0253 | 0.0000 | 0.2674 | 0.0274 | 1 |
| 3 | Fixed window, d=50 | 0.0213 | 0.0000 | 0.2250 | 0.0232 | 1 |

## Detection, missing transitions and repeated triggering

| Method | Raw entries/cuts | Accepted | Missed100 /20 | Missed500 /20 | Median hit delay500 | Entries outside100 | Skips | Skip gaps <=100 | Extra skips in500 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Previous Hellinger, d=20 | 121 | 121 | 8 | 4 | 24.0000 | 109 | 119 | 0 | 4.0000 |
| Previous Hellinger, d=50 | 121 | 121 | 8 | 4 | 24.0000 | 109 | 119 | 0 | 4.0000 |
| Adaptive anchor, d=20 | 2 | 2 | 20 | 18 | 184.0000 | 2 | 2 | 0 | 0.0000 |
| Adaptive anchor, d=50 | 2 | 2 | 20 | 18 | 184.0000 | 2 | 2 | 0 | 0.0000 |
| Adaptive selected, d=20 | 11 | 11 | 20 | 9 | 259.0000 | 11 | 11 | 0 | 0.0000 |
| Adaptive selected, d=50 | 11 | 11 | 20 | 9 | 259.0000 | 11 | 11 | 0 | 0.0000 |
| Fixed window, d=20 | 5 | 2 | 20 | 18 | 249.0000 | 2 | 2 | 0 | 0.0000 |
| Fixed window, d=50 | 5 | 2 | 20 | 18 | 249.0000 | 2 | 2 | 0 | 0.0000 |

The selected adaptive detector's11 raw cuts were all accepted and completed, one in each of11 post500 windows. All are outside post100. It has no detections outside the first500 windows, no initialization skips, no <=100 skip gaps and no repeated skips within a true first500 window. Fewer events have not been mistaken for perfect recall:9/20 changes remain missed, compared with4/20 for the prior Hellinger detector in500. The anchor/fixed baselines detect only2/20 in500. Outside-window counts are timing diagnostics, not validated physical false-positive labels.

The controller allows one skip per accepted episode, with a100-observation cooldown, eligible quiet checks and references after the previous skip. Without labels, it cannot guarantee one event per physical change. Re-arming values2/4 often yield identical results because no new qualifying episode arises before either condition passes.

## Historical localization, waiting and immediate error

| Method | Skips | Median reference offset | Median skip offset | Min m | Median m | Max m | Median gain | Median wait | Evidence guard extensions | Immediate improved | Immediate worse | Mean TV change |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| Adaptive selected, d=20 | 11 | 0.0000 | 279.0000 | 140 | 280.0000 | 390 | 1.0638 | 20.0000 | 0 | 2 | 9 | -0.0047 |
| Adaptive selected, d=50 | 11 | 0.0000 | 309.0000 | 170 | 310.0000 | 420 | 1.0464 | 50.0000 | 0 | 4 | 7 | 0.0035 |
| Adaptive anchor, d=20 | 2 | 5.0000 | 204.0000 | 195 | 200.0000 | 205 | 1.1550 | 20.0000 | 0 | 2 | 0 | -0.0275 |
| Adaptive anchor, d=50 | 2 | 5.0000 | 234.0000 | 225 | 230.0000 | 235 | 1.1102 | 50.0000 | 0 | 2 | 0 | -0.0132 |
| Fixed window, d=20 | 2 | 0.0000 | 269.0000 | 270 | 270.0000 | 270 | 1.0710 | 20.0000 | 0 | 2 | 0 | -0.0118 |
| Fixed window, d=50 | 2 | 0.0000 | 299.0000 | 300 | 300.0000 | 300 | 1.0516 | 50.0000 | 0 | 1 | 1 | -0.0001 |

For selected d20, reference offsets range **-10..10** among detected post500 cases. Those11 hits represent7 distinct load/condition transition pairs, with several recordings reused. Localization is conditioned on detection and says nothing about the9 misses. Detection offsets range119..379; the same detector events feed both delays. Actual d50 m values range170..420, further reducing extrapolation strength. No evidence guard extension was needed in the selected evaluation runs: detected intervals were already long enough.

For selected d20, **2/11 skips improve immediate error and9/11 worsen it**; d50 improves4 and worsens7. Good reference alignment does not ensure that extrapolating the particular recent sample histogram helps against a full-regime target. Both reference age and temporally varying observations matter. Immediate change compares the ordinary pre-jump and post-jump estimate at the same observation and target, not adjacent samples. Phase-specific counts are below; all selected skips occur after initialization and inside post500.

| Method | Phase | Skips | Improved | Worse | Mean TV change |
| --- | --- | --- | --- | --- | --- |
| Adaptive selected, d=20 | post100_499 | 11 | 2 | 9 | -0.0047 |
| Adaptive selected, d=50 | post100_499 | 11 | 4 | 7 | 0.0035 |

| Method | 100 improved /20 | 100 tied | 100 worse | 500 improved /20 | 500 tied | 500 worse |
| --- | --- | --- | --- | --- | --- | --- |
| Previous Hellinger, d=20 | 5.0000 | 6.0000 | 9.0000 | 5.0000 | 2.0000 | 13.0000 |
| Previous Hellinger, d=50 | 5.0000 | 6.0000 | 9.0000 | 5.0000 | 2.0000 | 13.0000 |
| Adaptive anchor, d=20 | 0.0000 | 20.0000 | 0.0000 | 2.0000 | 18.0000 | 0.0000 |
| Adaptive anchor, d=50 | 0.0000 | 20.0000 | 0.0000 | 2.0000 | 18.0000 | 0.0000 |
| Adaptive selected, d=20 | 0.0000 | 20.0000 | 0.0000 | 4.0000 | 9.0000 | 7.0000 |
| Adaptive selected, d=50 | 0.0000 | 20.0000 | 0.0000 | 4.0000 | 9.0000 | 7.0000 |
| Fixed window, d=20 | 0.0000 | 20.0000 | 0.0000 | 2.0000 | 18.0000 | 0.0000 |
| Fixed window, d=50 | 0.0000 | 20.0000 | 0.0000 | 2.0000 | 18.0000 | 0.0000 |

The error partition reports `IAE_method-IAE_SLWE`, so negative is better. “Tail” means offsets>=500 within later regimes, without asserting stationarity.

| Method | Initial regime delta | First100 delta | 100..499 delta | Tail delta |
| --- | --- | --- | --- | --- |
| Adaptive anchor, d=20 | 0.0000 | 0.0000 | -4.9532 | 0.1099 |
| Adaptive anchor, d=50 | 0.0000 | 0.0000 | -3.4377 | 0.0987 |
| Adaptive selected, d=20 | 0.0000 | 0.0000 | -2.3980 | 1.3972 |
| Adaptive selected, d=50 | 0.0000 | 0.0000 | -0.6308 | 1.5058 |
| Fixed window, d=20 | 0.0000 | 0.0000 | -2.1067 | 0.1279 |
| Fixed window, d=50 | 0.0000 | 0.0000 | -1.7192 | 0.1287 |
| Previous Hellinger, d=20 | -458.2879 | 22.5897 | 93.1520 | 922.0163 |
| Previous Hellinger, d=50 | -485.6925 | 0.9688 | 17.7198 | 446.3979 |
| Original Skipping | 11555.3595 | 202.1059 | 1528.6409 | 22515.1814 |
| SLWE | 0.0000 | 0.0000 | 0.0000 | 0.0000 |

Because the new window methods make no initial-regime or startup skips, excluding initialization cannot explain away or create their absolute error differences. The surviving selected d20 advantage is only .006384% of the remaining full IAE; d50 remains negative. This is statistically undescribed, very small practical improvement, not the earlier multi-percent oracle transition benefit.

## Count-and-reference-age-matched random controls

Five fixed-seed controls match the selected/fixed method's event count, ordered m values, and reference-to-detection ages per scenario. They place nonoverlapping intervals without labels, then restore their own stored historical references and execute the same formula. This preserves extrapolation strength as well as count; it is stronger than a count-only comparison. Controls remain offline diagnostics, with different spacing and no corresponding monitor states.

| Method | Online500 % | Random mean500 % | Random min500 % | Random max500 % | Online better /5 | Online excluding startup % | Random mean excluding startup % |
| --- | --- | --- | --- | --- | --- | --- | --- |
| Adaptive selected, d=20 | 0.1519 | 0.0005 | -0.0047 | 0.0070 | 5 | 0.0064 | -0.0269 |
| Adaptive selected, d=50 | 0.0400 | 0.0737 | -0.0086 | 0.3770 | 4 | -0.0056 | -0.0130 |
| Fixed window, d=20 | 0.1334 | -0.0000 | -0.0000 | 0.0000 | 5 | 0.0126 | -0.0045 |
| Fixed window, d=50 | 0.1089 | -0.0000 | -0.0000 | 0.0000 | 5 | 0.0101 | -0.0013 |

Selected d20 beats all5 controls on first500 and startup-excluded full IAE. Selected d50 beats4/5 on first500 but its mean first500 PRIAE is below the random mean because one control is better. Thus there is some descriptive timing signal for d20, but neither consistent dominance across delays nor enough independent evidence to attribute a general benefit. Count/age matching does not remove every difference between detected and random intervals.

## Comparison with previous oracle experiments

The following recomputes perfect-reference-reset oracle results on the **same reserved loads**, without feeding their labels to any online method. The oracle resets immediately before the true first new observation and skips after d observations; its actual reference age equals d. The adaptive d instead counts additional observations **after detection**, so actual ages/times are also reported rather than treating the d labels as equal intervals.

| Oracle context | Full % | First100 % | First500 % | Excluding startup % | Skips |
| --- | --- | --- | --- | --- | --- |
| Perfect-reference oracle, d=20 | 0.4395 | 11.0784 | 4.7931 | 0.4759 | 20 |
| Perfect-reference oracle, d=50 | 0.1864 | 4.1150 | 2.0953 | 0.2019 | 20 |

The earlier [timing-sensitivity experiment](../oracle_skipping/TIMING_SENSITIVITY.md) used detected boundary offsets[-50,-25,-10,0,10,25,50]. At d20/50 its actual skip offsets range -31..69 / -1..99. The selected adaptive skips occur at139..399 /169..429, later than those ranges despite reference offsets within10 of truth. Accurate retrospective onset estimates do not recover the opportunity to act earlier. A causally restored older snapshot is valid, but its large m makes the unchanged extrapolation nearly inert. This is an observed mechanism in these runs, not proof that every adaptive-window design must detect so late.

![Reference and actual skip timing](evaluation/figures/reference_and_skip_timing.png)

## Autocorrelation and nominal significance

The vector test applies a conservative Hoeffding bound with block counts and a union correction over categories and all possible suffix start/split pairs. It is not scalar ADWIN on category IDs and is not ADWIN2. [METHOD.md](METHOD.md) gives the derivation and the distinction from the original [ADWIN paper](https://doi.org/10.1137/1.9781611972771.42). At independent, identically distributed blocks the bound applies per fixed check; repeated checks do not give a global delta guarantee. Data-dependent start selection is covered by the finite comparison bound. Autocorrelation between blocks still invalidates the independence assumption.

These offline diagnostics center within each annotated regime. They summarize the dot-product lag covariance divided by the vector variance; block lags are in five-observation units. Reused regimes are descriptive duplicates, not independent evidence. Some correlations may be oscillatory; a negative single lag is not proof of independence.

| Representation | Lag units | Lag observations | Median rho | Min rho | Max rho |
| --- | --- | --- | --- | --- | --- |
| block_vector | 1 | 5 | 0.2083 | -0.0280 | 0.4537 |
| block_vector | 5 | 25 | -0.0934 | -0.2816 | -0.0031 |
| block_vector | 10 | 50 | 0.0283 | -0.0616 | 0.0551 |
| block_vector | 25 | 125 | -0.0022 | -0.0569 | 0.2099 |
| block_vector | 50 | 250 | -0.1150 | -0.1621 | 0.0438 |
| symbol_onehot | 1 | 1 | -0.0134 | -0.1037 | 0.3006 |
| symbol_onehot | 5 | 5 | 0.1250 | -0.0232 | 0.2281 |
| symbol_onehot | 10 | 10 | -0.0191 | -0.0697 | 0.0152 |
| symbol_onehot | 25 | 25 | -0.0133 | -0.1728 | 0.0161 |
| symbol_onehot | 50 | 50 | -0.0282 | -0.1090 | 0.0180 |

A fixed diagnostic generates ten stationary5000-observation streams with categorical probabilities(.7,.2,.1) and either IID sampling or persistence .97. It uses the frozen anchor detector at each grid sensitivity, without tuning anything. The generating mechanism stays stationary throughout, so detected cuts represent fluctuations rather than changes to it. This illustrates sensitivity to dependence, not measured CWRU false-positive calibration. There were zero IID cuts and119 /159 persistent-stream cuts at delta .01 /.1 across the ten streams each; blocking does not eliminate the problem.

| Generator | Delta | Replicates | Total stationary cuts | Mean cuts | Max cuts |
| --- | --- | --- | --- | --- | --- |
| IID | 0.0100 | 10 | 0 | 0.0000 | 0 |
| IID | 0.1000 | 10 | 0 | 0.0000 | 0 |
| persistent_0.97 | 0.0100 | 10 | 119 | 11.9000 | 15 |
| persistent_0.97 | 0.1000 | 10 | 159 | 15.9000 | 27 |

Blocking is a precaution, not a guarantee that adjacent blocks are independent. The conservative bound also imposes a tradeoff: enough evidence to reject noise can arrive after ordinary SLWE has largely adapted. Arbitrary temporal dependence cannot be assigned a justified significance level from this heuristic alone. These diagnostics do not alter parameters after evaluation.

| Window detector | Checks | Eligible checks | Cuts | Median retained width | Min width | Max width |
| --- | --- | --- | --- | --- | --- | --- |
| adaptive_m100_W2000_q0.1 | 20400 | 20118 | 11 | 2000.0000 | 10 | 2000 |
| adaptive_m25_W500_q0.01 | 20400 | 20344 | 2 | 500.0000 | 10 | 500 |
| fixed_m25_W500_q0.01 | 20400 | 19714 | 5 | 500.0000 | 10 | 500 |

## Curves and final questions

![Average transition error](evaluation/figures/transition_errors.png)

![Mean error difference from SLWE](evaluation/figures/transition_error_difference.png)

![Selected adaptive-window diagnostics](evaluation/figures/adaptive_window_diagnostics.png)

Means describe20 reused transitions. The small adaptive corrections often overlap SLWE at this scale; exact differences are in the CSVs. [Representative curves](evaluation/figures/representative_errors.png) use the first scenario/first true change of each reserved load, fixed before evaluation. Matching PDFs and numerical aligned curves are retained.

1. **Can an adaptive window identify useful reference points?** It localizes the11 detected onsets within10 observations and restores valid causal snapshots. It misses9 others and its later skips are usually immediately harmful, so localization alone is insufficient.
2. **Does it tolerate imperfect detection?** Historical restoration works with the observed119..379-observation detection lag without invalidating the original equation. It yields only small later gains and no first100 improvement. This is not evidence of a broad useful timing tolerance or calibrated onset uncertainty.
3. **Does optimization improve transition accuracy?** It improves the predeclared development objective, but loses to the anchor on reserved first500 error at both delays. The chosen setting is kept frozen and reported without substituting the anchor as a new winner.
4. **Does it outperform conventional SLWE?** Selected d20 helps by a very small amount overall and in first500; d50 slightly worsens overall while marginally improving first500. First100 is unchanged at both delays. There is no consistent substantial advantage.
5. **Does it improve on the previous Hellinger trigger?** It produces much fewer events and better transition/startup-excluded scores, with worse recall. The count/age-matched controls support a limited timing signal at d20. Improvement over a harmful baseline is not by itself a useful improvement over SLWE.
6. **Are gains meaningful after excluding initialization?** They survive numerically for selected d20 but are only .006384%; selected d50 remains negative. The anchor's small gains also survive because none of these methods skips during startup. Practical value is unestablished.
7. **What limitations remain?** Dependence invalidates nominal significance, marginal tests miss some changes, large evidence windows delay detection, old references weaken extrapolation, optimization ranking transfers poorly, and empirical targets/artificial joins/reused recordings limit generalization. Parameter ties do not identify optimal re-arming or evidence limits. No alternative detector or estimator is implemented after this result.

The next justified research step is independent validation of the frozen configurations on genuinely unexamined recordings before making a general timing or acceleration claim. That is a recommendation, not an additional implementation in this experiment.

## Validation and preservation

All11 validation tests pass. Independent audits passed **980 development** and **420 evaluation** method runs, **20,400,000 probability vectors**, **244,800 detector checks** and280 count/age-matched controls. They recompute the detector from raw prefix counts, reconstruct re-arming/scheduling, replay the original recurrence, verify neutral historical restoration and all subsequent counts, check weighted-histogram skip identities, validate probabilities, recompute true-boundary scores and verify exact previous-baseline outputs. There were **zero invalid vectors** at1e-10 tolerance and no corrective clipping/normalization. Maximum score discrepancy was 9.09e-13; maximum weighted-skip discrepancy 3.36e-15; detector discrepancies were zero.

The pre-development source/objective freeze, pre-evaluation selected-config freeze, complete grid/cell results, audit sources/hashes and raw events remain available. The previous experiment chain and manuscript hashes are checked independently. All new outputs reside here; earlier experiment and manuscript files are preserved. See [README.md](README.md) for reproduction.
