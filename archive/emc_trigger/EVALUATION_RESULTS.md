# Reserved evaluation: EMC-inspired online skipping trigger

## Main finding

The detector sharply reduced repeated skipping but **did not recover the oracle transition improvements on reserved 2/3 HP loads**. The selected detector was interval 25, entry H>0.1, exit H<=0.025, chosen only on 0/1 HP. No evaluation result was used to change it.

d=20 had full-sequence PRIAE **-3.4140%** and first-500 PRIAE **-7.3308%**. d=50 had a small full-sequence gain (**0.1214%**) but first-500 PRIAE **-1.1837%**. Excluding the first 500 observations of every stream makes both full scores negative: **-6.5901%** and **-2.9386%**. The small d=50 total gain is an initialization effect, not evidence of successful drift adaptation.

## Reserved data and primary results

Fourteen prescribed scenarios use 2/3 HP recordings, 204,000 observations and 20 artificial regime changes. Categories (K=27), ordering and empirical targets are unchanged. The same excerpts recur across scenarios; tables are descriptive exposure-weighted summaries, not independent repetitions. The development split and shared selection rule were frozen in advance. These loads appeared in earlier oracle studies and are therefore not pristine confirmatory data.

IAE sums post-observation total variation error, 0.5*sum_i |p_empirical,i-p_estimate,i|. PRIAE is 100*(IAE_SLWE-IAE_method)/IAE_SLWE. First-100 and first-500 are anchored to true boundaries and do not overlap between transitions; first-500 includes first-100. No label or empirical target enters the online controller or monitoring estimate.

| Method | Full IAE | Full PRIAE (%) | 100 IAE | 100 PRIAE (%) | 500 IAE | 500 PRIAE (%) | Skips | Skips / 1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 16973.4741 | 0.0000 | 614.1920 | 0.0000 | 1578.8396 | 0.0000 | 0 | 0.0000 |
| Original Skipping | 52774.7617 | -210.9249 | 816.2978 | -32.9060 | 3309.5864 | -109.6214 | 11288 | 55.3333 |
| Hellinger + Skipping, d=20 | 17552.9442 | -3.4140 | 636.7817 | -3.6780 | 1694.5813 | -7.3308 | 119 | 0.5833 |
| Hellinger + Skipping, d=50 | 16952.8682 | 0.1214 | 615.1608 | -0.1577 | 1597.5282 | -1.1837 | 119 | 0.5833 |

The two baselines are the prior frozen trajectories, not retuned implementations. Both new online variants beat the severely over-triggering original skipping method, but that comparison alone would exaggerate success: conventional SLWE is the zero-skip benchmark and is not improved during the transition windows. Each online delay improves only 5/20 first-500 windows; the remaining windows have higher error. d=50 is less harmful than d=20 here, not a demonstrated general solution.

## Results by motor load

| HP | Method | Full PRIAE (%) | 100 PRIAE (%) | 500 PRIAE (%) | Skips |
| --- | --- | --- | --- | --- | --- |
| 2 | SLWE | 0.0000 | 0.0000 | 0.0000 | 0 |
| 2 | Original Skipping | -212.5314 | -34.4983 | -110.8504 | 5787 |
| 2 | Hellinger + Skipping, d=20 | -3.1531 | -6.6774 | -10.2008 | 63 |
| 2 | Hellinger + Skipping, d=50 | -0.2681 | -1.7867 | -2.9364 | 63 |
| 3 | SLWE | 0.0000 | 0.0000 | 0.0000 | 0 |
| 3 | Original Skipping | -209.2238 | -31.1385 | -108.2948 | 5501 |
| 3 | Hellinger + Skipping, d=20 | -3.6902 | -0.3486 | -4.2326 | 56 |
| 3 | Hellinger + Skipping, d=50 | 0.5339 | 1.6504 | 0.7083 | 56 |

The small pooled d=50 total improvement does not hold uniformly across the two loads. No delay was silently selected after viewing these outcomes; both fixed delays remain reported.

## Results by recording condition

| HP | Condition | Scenario occurrences | Scored exposure N | SLWE IAE | d20 PRIAE (%) | d50 PRIAE (%) | d20 skips | d50 skips |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 2 | L2-IR:07 | 2 | 12000 | 1107.1105 | -1.3635 | -0.3987 | 2 | 2 |
| 2 | L2-IR:14 | 3 | 18000 | 1249.9903 | -31.2745 | -18.7217 | 50 | 50 |
| 2 | L2-IR:21 | 3 | 18000 | 2804.5622 | -1.9277 | -0.9306 | 3 | 3 |
| 2 | L2-IR:28 | 2 | 12000 | 1705.8961 | 0.5900 | 0.5540 | 1 | 1 |
| 2 | L2-OK | 7 | 42000 | 1862.0840 | 9.3854 | 12.4418 | 7 | 7 |
| 3 | L3-IR:07 | 2 | 12000 | 1098.0507 | 1.0501 | 1.2198 | 2 | 2 |
| 3 | L3-IR:14 | 3 | 18000 | 1194.5324 | -48.4014 | -18.6205 | 44 | 44 |
| 3 | L3-IR:21 | 3 | 18000 | 2513.4540 | -1.2664 | -0.5905 | 2 | 2 |
| 3 | L3-IR:28 | 2 | 12000 | 1659.8241 | 0.6468 | 0.8357 | 1 | 1 |
| 3 | L3-OK | 7 | 42000 | 1777.9696 | 15.9464 | 14.2868 | 7 | 7 |

Each underlying excerpt has 6,000 symbols. Scenario occurrences indicate reuse; exposure N is not unique data volume. Initial OK regimes also contain initialization behavior. evaluation/by_condition.csv retains every method/control, counts and normalized TV; per_regime.csv exposes every occurrence rather than treating repeated excerpts as new independent recordings.

## Can the detector identify changes without labels?

It has some temporal signal but incomplete coverage and many entries away from the designated windows. Both delays have the same separate ordinary monitor and the same raw detector state trajectory. Each records 121 raw/accepted entries: 12/20 transitions have an entry in the first 100 observations, and 16/20 in the first 500. Thus 8 and 4 transitions are missed under those operational matching windows. Median detected delay is 24 observations among first-100 matches; misses are not assigned zero delay.

| Delay | Raw entries | Accepted entries | Actual skips | Missed / 20 at 100 | Missed / 20 at 500 | Entries outside post-100 | Median matched delay | Inside-window entries / 1,000 | Outside-window entries / 1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| 20.0000 | 121.0000 | 121.0000 | 119.0000 | 8.0000 | 4.0000 | 109.0000 | 24.0000 | 6.0000 | 0.5396 |
| 50.0000 | 121.0000 | 121.0000 | 119.0000 | 8.0000 | 4.0000 | 109.0000 | 24.0000 | 6.0000 | 0.5396 |

There are 109/121 entries outside post-100 windows. Those windows occupy only 2,000/204,000 observations (0.98%), so the exposure-normalized rates are necessary: entries are enriched near the known joins even though most are outside them. Outside-window entries are diagnostics, not verified false positives; within-recording variation need not be annotated. All raw/accepted detections have signed nearest-boundary distances and pre-100 flags in detections.csv.

The first-100 detections occurred at offsets 24, 49 after the true boundary. Actual skips follow at detection+d, not at detection itself. Because online refresh is *after* observation t, its equivalent before-observation oracle reference offset is **t+1-s**, one greater than the logged detection delay. Thus detections at +24/+49 correspond to the earlier sensitivity study's +25/+50 reference offsets. This timing relationship is consistent with the observed sensitivity; it is not a causal proof that interval choice alone explains every error difference.

Of the 4 transitions missed within 500 observations, 4 began while the detector was already in drift. 4 had a sampled H score above the entry threshold within the first 500 observations. These facts point to state persistence for the observed misses rather than a complete absence of threshold crossings. Detailed empirical marginal distances, state-at-change and maximum sampled H scores are in transition_diagnostics.csv. These diagnostics were not used to retune parameters.

## Does it prevent repeated skipping?

It eliminates duplicate pending skips and the rapid repeated firing seen in the original method, but does not make every accepted cycle correspond to a true change. Each delay performs 119 skips instead of 11,288. Selected-run entries are separated enough that there are no busy suppressions; the guard was exercised and audited in other development-grid runs and in tests.

| Delay | Minimum skip gap | Median skip gap | Skip pairs <=100 apart | Fraction observations in drift |
| --- | --- | --- | --- | --- |
| 20.0000 | 150.0000 | 400.0000 | 0.0000 | 0.5490 |
| 50.0000 | 150.0000 | 400.0000 | 0.0000 | 0.5490 |

The original method has 11,199 consecutive skip pairs <=100 observations apart. The online variants have zero such pairs, with minimum gap 150. They still generate many within-regime cycles. Each delay leaves 2 accepted detections right-censored at stream end, so 121 accepted entries become 119 completed skips; no observations were padded. Re-arming, accepted/suppressed entries and refresh/skip times are recorded separately.

## Initialization and immediate extrapolation quality

| Method | Full PRIAE (%) | PRIAE after excluding initial 500 (%) | Skips in initial 500 |
| --- | --- | --- | --- |
| SLWE | 0.0000 | 0.0000 | 0 |
| Hellinger + Skipping, d=20 | -3.4140 | -6.5901 | 14 |
| Hellinger + Skipping, d=50 | 0.1214 | -2.9386 | 14 |

For d=50, removing startup changes PRIAE from 0.1214% to -2.9386%. Its first-500-of-stream IAE reduction is 481.2398, which outweighs later increases to produce the small full-stream gain. Startup drift entries can simply reflect convergence from uniform initialization; they are not discoveries of physical fault onset.

Immediate TV changes compare the ordinary post-observation estimate with the jumped estimate at the same sample and against the same current empirical target. Negative changes help. Refreshing the reference itself changes no probability estimate.

| Delay | Region | Skips | Mean immediate TV change | Improved | Worsened | Tied |
| --- | --- | --- | --- | --- | --- | --- |
| 20 | all | 119 | 0.0626 | 18 | 101 | 0 |
| 20 | startup_first500 | 14 | -0.2890 | 14 | 0 | 0 |
| 20 | after_startup500 | 105 | 0.1095 | 4 | 101 | 0 |
| 50 | all | 119 | -0.0012 | 26 | 93 | 0 |
| 50 | startup_first500 | 14 | -0.3858 | 14 | 0 | 0 |
| 50 | after_startup500 | 105 | 0.0500 | 12 | 93 | 0 |

Most non-startup extrapolations increase immediate empirical-reference error. The d=20 and d=50 extrapolation gains are 5.4917 and 2.5317, respectively; their weighted-histogram identities were verified. Probability validity therefore does not guarantee an accurate estimate, and a label-free displacement event does not guarantee that the following short evidence interval represents the new regime's empirical marginal.

## Count-matched random timing: genuine targeting or fewer skips?

Five fixed random-timing replicates per delay match the completed skip count of every online sequence exactly. They use the same post-detection reference refresh, same d and same formula, with no true boundaries used to choose times. They are offline diagnostics, not detector candidates or deployable competitors. Ranges below describe random event placement on the same recordings, not population confidence intervals.

| Delay | Online/matched count | Online 500 PRIAE (%) | Random mean 500 PRIAE (%) | Random min (%) | Random max (%) | Online better than / 5 |
| --- | --- | --- | --- | --- | --- | --- |
| 20.0000 | 119.0000 | -7.3308 | -4.4050 | -6.4017 | -3.0815 | 0.0000 |
| 50.0000 | 119.0000 | -1.1837 | -0.2520 | -1.0859 | 1.4322 | 0.0000 |

The online variants beat 0/5 and 0/5 count-matched controls on first-500 IAE. Their transition errors are not improved merely because event placement uses the Hellinger detector. Full-stream results favor the online timing over random placement, but startup gives it a substantial advantage; after startup exclusion its full score lies within the random-control ranges. Combined with the conventional-SLWE comparison, the evidence does not demonstrate a useful non-startup timing advantage. See count_matched_control_summary.csv for full/100/500/startup-excluded scores and all five placements.

## How close is it to the earlier oracle results?

The following context is recalculated on the **same reserved loads only**, not copied from all-load averages. Oracles use true boundaries and are not deployable competitors. The perfect oracle refreshes before the first new observation; the online controller refreshes after a detected observation, with the one-sample convention described above.

| Oracle context | Reference offset | Delay | Full PRIAE (%) | 100 PRIAE (%) | 500 PRIAE (%) |
| --- | --- | --- | --- | --- | --- |
| imperfect oracle | -50 | 20 | -1.1879 | -7.9104 | -5.8221 |
| imperfect oracle | -50 | 50 | -0.0664 | -0.1808 | -0.6143 |
| imperfect oracle | -25 | 20 | -0.6530 | -11.8241 | -5.9315 |
| imperfect oracle | -25 | 50 | 0.6663 | 12.1842 | 7.1910 |
| imperfect oracle | -10 | 20 | 0.2922 | 5.5900 | 3.1656 |
| imperfect oracle | -10 | 50 | 0.5809 | 9.5192 | 6.3039 |
| perfect oracle | 0 | 20 | 0.4395 | 11.0784 | 4.7931 |
| perfect oracle | 0 | 50 | 0.1864 | 4.1150 | 2.0953 |
| imperfect oracle | 10 | 20 | 0.0532 | 3.2255 | 0.6483 |
| imperfect oracle | 10 | 50 | 0.0032 | 1.6872 | 0.1436 |
| imperfect oracle | 25 | 20 | -1.1159 | -13.3701 | -11.9032 |
| imperfect oracle | 25 | 50 | -0.2372 | -1.5187 | -2.4166 |
| imperfect oracle | 50 | 20 | -0.9803 | -8.4673 | -10.3496 |
| imperfect oracle | 50 | 50 | -0.4055 | -0.1127 | -4.2130 |

For d=20, the online first-500 score is -7.3308% versus 4.7931% for the perfect oracle; the online IAE gap is 191.4165. For d=50, the corresponding values are -1.1837% versus 2.0953%, with an IAE gap of 51.7697. The existing formula can help with favorable reference timing, but these causal online events did not approach those gains. No favorable imperfect offset was chosen as a new setting.

## Curves, limitations and next study

![Reserved transition errors and event timing](evaluation/figures/transition_error_and_events.png)

The means and rasters cover 20 reused transitions without independent-repetition confidence bands. Accepted detections and actual skips are distinct marks. [Fixed first-scenario examples for each load](evaluation/figures/representative_errors.png) and [ordinary-monitor Hellinger scores](evaluation/figures/monitor_Hellinger.png) are also available, with matching PDFs and plotted mean curves as CSV.

Measured limitations include delayed periodic detections, missed fault-to-fault transitions, persistent drift states, and many harmful non-startup extrapolations. The monitor's 24-update displacement is not a calibrated probability that a regime change occurred. CWRU vibration categories are temporally dependent; a 20- or 50-observation histogram can be unrepresentative. EMC's published CWRU detector uses an order-two conditional tensor and different learning coefficients, whereas this experiment deliberately uses a marginal order-zero monitor. That difference is a hypothesis about lost signal, not evidence from an implemented higher-order comparison.

The starting-steady policy, selected hysteresis and small development grid also limit this particular design. The grid's best joint development score was already negative, and the reserved outcomes were not used for a second search. Existing empirical references use full regime excerpts and are not known generating distributions. Artificial joins and recording reuse constrain external validity; prior oracle exposure means the reserved split is not a pristine new dataset.

The practical conclusion is that reducing the original trigger's repeated skips is insufficient. Any next study should predeclare how initialization is handled and measure latency, misses and false-event schedules on fresh or disjoint recordings, using development data only for any additional detector choices. No further threshold, lag, delay or equation changes were introduced after these reserved results.

## Verification and artifacts

Eight unit tests cover the exact EMC Hellinger definition, snapshot/check convention, threshold equality, causal-prefix behavior, independent monitoring, next-d-observation timing, busy suppression/re-arming, terminal censoring and count-matched schedules. Independent verification covers 448 development and 196 evaluation/control runs, totaling 9,384,000 probability vectors. All outputs satisfy the simplex at tolerance 1e-10; strict roundoff excursions are logged separately. No clipping or renormalization was applied.

The audit independently reconstructs every monitoring check/state, accepted/suppressed detection, reference refresh, re-arm, scheduled skip and weighted-observation prediction. Maximum update error is 0; maximum weighted-skip discrepancy is 3.358e-15. Both development and evaluation metrics were recomputed from saved trajectories. Original source and previous experiment hashes remain intact. Full per-sequence/transition/regime CSVs, checks, detections, skip events, state logs, probability validations, trajectories, frozen configurations and random-control seeds are retained. See [README.md](README.md) and [DETECTOR_IMPLEMENTATION.md](DETECTOR_IMPLEMENTATION.md).
