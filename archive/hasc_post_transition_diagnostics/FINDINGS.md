# Findings: why partial skipping loses HASC accuracy later

The best-supported explanation is **continued extrapolation toward short, temporally dependent categorical histories, after the initial adaptation benefit has largely passed**. Many later jumps increase error against the prescribed empirical segment target. Their effects persist through subsequent ordinary updates, and new jumps replenish that deviation. This is supported by exact state/error identities and clearly labeled offline interventions. It does not establish that all within-label changes are spurious or that the empirical reference equals a true instantaneous distribution.

All measurements below use the existing, unchanged **alpha=.25, theta=.05, w=40, lambda=.99** partial-skipping trajectories and conventional SLWE on identical observations. No Hellinger distance, new detector, parameter selection, noise generation, preprocessing or estimator modification is involved. Full tables/methods are in [POST_TRANSITION_ANALYSIS.md](POST_TRANSITION_ANALYSIS.md) and [README.md](README.md).

## 1. When does the advantage disappear?

There are two different questions: when a **new interval** has higher error, and when the **previously accumulated advantage** has been spent. They have different answers.

| Segment age | Contributing segments / condition | Observations / condition | Clean interval PRIAE % | Noisy interval PRIAE % |
| --- | --- | --- | --- | --- |
| 0-99 | 195 | 19,406 | +10.125 | +8.060 |
| 100-199 | 194 | 19,400 | +23.337 | +12.010 |
| 200-299 | 194 | 19,400 | -0.707 | -0.053 |
| 300-499 | 194 | 38,337 | -17.479 | -3.899 |
| 500-999 | 186 | 86,150 | -18.557 | -4.276 |
| 1000-1999 | 76 | 10,524 | -20.319 | -8.160 |
| 2000+ | 2 | 75 | -11.983 | -5.543 |

Positive PRIAE means less partial-skipping error. These are strict own-segment activity-change windows, with recording initialization separate. The local benefit is clear in the first 200 observations, near parity in 200-299, and deterioration from 300 onward. This is an interval-level observation, not an exact universal crossover at age 200 or 500. The final bin has too little exposure for a broad claim.

For pooled accrued `G(u)=sum(TV_partial-TV_SLWE)` across the 195 activity-change segments, clean data first lose an accrued advantage at **age u=942** (zero-based). Finished segments retain their final G in this curve. Clean final G is **+287.412 IAE**, giving -1.683% PRIAE over those segments. Noisy data have later intervals with higher error but **do not lose their pooled accrued advantage**: final G=-93.343 and PRIAE=+0.313%. Thus the premise of eventual total deterioration is supported for pooled clean data, not for pooled noisy data within the available lengths.

Across all scored recording observations, including initialization and the same-label boundary, the original scores reproduce exactly: clean PRIAE=-1.903%, noisy=+0.461%. These differ from the primary post-transition cohort by design.

![Age intervals, accuracy and skip-event rates](plots/age_bin_accuracy_and_skips.png)

![Pointwise errors, pooled accrued G and changing exposure](plots/pooled_G_and_time_since_transition.png)

## 2. Does timing vary by recording, activity, subject and noise?

Yes. A pooled crossing is not a typical segment's crossing.

| Activity-change segments | Clean | Noisy |
| --- | --- | --- |
| Total segments | 195 | 195 |
| Ever accumulate an advantage | 170 | 173 |
| Ever lose a previously gained advantage | 88 | 84 |
| Median first loss, among segments that cross | 351.5 | 237 |
| Interquartile range of first loss | 106-572.5 | 70.25-564.5 |
| Range of first loss | 4-2005 | 1-1407 |
| End with higher accumulated partial error | 111 | 100 |
| End with lower accumulated partial error | 84 | 95 |
| Ever recover after losing an advantage | 19 | 25 |
| Sustained positive suffix with at least 100 observations remaining | 77 | 70 |

The first-loss median excludes segments that never gain, never cross, or end before a possible crossing; it is not a survival-adjusted population estimate. Different segments contribute at different ages. Segments can lose and recover more than once. Recording-initial segments are tabulated separately and do not determine these figures.

Summed activity-change error is worse in 11/18 clean recordings and 6/18 noisy recordings. Within-recording median first-loss ages range from 85.5 to 743.5 clean and 22.5 to 544 noisy. Subject-level median first losses range from 231 to 457 clean and 100 to 393 noisy. Per-subject pooled post-transition PRIAE spans -4.83% to +1.62% clean and -1.22% to +1.27% noisy. These observations do not support one universal failure age.

| Activity | Clean whole activity-change-segment PRIAE % | Noisy PRIAE % |
| --- | --- | --- |
| jog | +0.887 | -0.690 |
| stay | +35.666 | +6.385 |
| stDown | -10.711 | -4.781 |
| stUp | -17.386 | -5.021 |
| walk | -10.008 | -0.516 |
| skip (activity label) | -2.851 | -3.484 |

In clean `stay` segments, there are **no new skips at age>=300** and no loss of a gained advantage in the crossover summary. Late active-motion activity rates are about 16.7-24.2 skips per 1,000 observations. Noisy `stay` has 91 late skips over 28,742 observations (3.17/1,000), still much less frequent than the other activities. The label `skip` in activity tables denotes the physical activity; executed skipping events have their own columns.

See `results/per_recording_age_bins.csv`, `per_subject_age_bins.csv`, `per_activity_age_bins.csv`, corresponding crossover tables and `equal_subject_age_summary.csv`. Recordings share subjects, and noisy data reuse clean recordings. These are paired, descriptive comparisons, not independent replications or confirmatory significance tests.

## 3. Are failures isolated large jumps or persistent error?

Both current jumps and their persistence matter, but **most late accumulated excess is inherited through ordinary updates**, rather than appearing only at the jump observation.

Let p-minus be the ordinary estimate before the current jump, p-plus the applied estimate, q conventional SLWE, and J=p-plus minus p-minus. The saved arrays satisfy exactly

`p_plus[t]-q[t] = .99*(p_plus[t-1]-q[t-1]) + J[t]`.

Without another jump, their state difference contracts with half-life about **69 updates**; 95% attenuation takes about 299 and 99% about 459. There is no mechanism by which an isolated fixed displacement grows autonomously between jumps. Its TV error relative to a moving observation-driven estimate and a target can nevertheless change sign or magnitude.

The exact measured-error decomposition is

`excess_TV = [TV(p_plus,r)-TV(p_minus,r)] + [TV(p_minus,r)-TV(q,r)] = A+B`.

| All activity-change observations at age>=300 | Clean | Noisy |
| --- | --- | --- |
| Current-jump immediate A sum | +56.115 | +30.430 |
| Inherited-state B sum | +1,364.998 | +754.747 |
| Total excess IAE | +1,421.113 | +785.176 |
| Excess accruing at observations without a new jump | +1,356.156 | +748.530 |

About **96%** of the net late excess is B in both conditions. Only 6/88 clean and 8/84 noisy first-loss crossings occur on a skip observation; the current jump is necessary to cross zero at 5 and 7 of these respectively. Most G deterioration therefore accrues gradually between jumps. This does not exclude an earlier jump as its source, and nonlinear TV prevents assigning B uniquely to individual previous jumps.

Late event rates do not explode, nor do mean jumps grow. From age 0-99 to 500-999, clean rates change from 19.58 to 16.44/1,000, while the immediately harmful fraction rises from 37.4% to 84.0%. Noisy rates change from 20.20 to 16.72/1,000 and harmful fractions from 29.1% to 69.4%. The change is chiefly **less useful events at a continuing rate**, not a late surge of larger events.

![Exact instantaneous and inherited error partition](plots/instantaneous_and_inherited_error.png)

### Offline persistence checks

To investigate an individual actual jump, the paired offline arms start from its actual before/after states and suppress all subsequent jumps in both arms. Among immediately harmful age>=300 events with a full 100-observation horizon, the jump also has positive net 100-observation cost in **1,193/1,598 clean** and **1,082/1,362 noisy** cases. Mean additional IAE is +0.623 and +0.789. The remaining 405 clean and 280 noisy jumps reverse their immediate harm over that horizon. Immediate harm is therefore informative but not equivalent to long-horizon harm.

An annotation-dependent intervention keeps the actual trajectory prefix and then stops all new jumps from a fixed segment age. Every predefined cutoff is reported:

| Method over all 195 activity-change segments | Clean PRIAE % vs SLWE | Noisy PRIAE % |
| --- | --- | --- |
| Actual free-running partial skipping | -1.683 | +0.313 |
| Offline: no new jumps from age 0 | +1.481 | +0.791 |
| Offline: no new jumps from age 100 | +6.965 | +3.093 |
| Offline: no new jumps from age 500 | +4.176 | +2.079 |

Age 0 retains the factual state entering the segment, including previous-segment carryover; it is not a reset to conventional SLWE. These interventions show that continued jumps have a net cost relative to suppressing them on these saved data. They do **not** establish that each later jump is unnecessary, that an online rule could identify the same cutoffs, or that age 100 should be selected as a fix. All use annotations offline only. Overlapping isolated-event counterfactual effects must not be summed as independent causal contributions.

![Offline no-further-jump comparisons; not deployable methods](plots/offline_no_further_jumps.png)

## 4. What does extrapolation use at late events?

The original full destination is algebraically the **normalized exponentially weighted category histogram over the actual m observations since the skipping reference**. The audit confirms this for every recorded event. It is a valid probability vector; validity alone does not make that short history representative of the full activity segment. The actual partial jump moves one quarter of the way toward that destination.

| Age>=300 executed events | Clean | Noisy |
| --- | --- | --- |
| Events | 2,216 | 2,282 |
| Immediately harmful | 1,848 | 1,591 |
| Mean reference age m | 47.51 | 56.41 |
| Mean pre-jump TV to scoring target | 0.0792 | 0.1262 |
| Mean post-jump TV | 0.1045 | 0.1396 |
| Mean conventional-SLWE TV at the same observation | 0.0752 | 0.1235 |
| Mean full weighted-histogram TV to target | 0.2241 | 0.2217 |
| Mean unweighted interval-frequency TV to target | 0.2197 | 0.2177 |
| Mean applied jump magnitude, TV | 0.0453 | 0.0396 |

The short extrapolation destinations are substantially farther from the prescribed scoring target than the pre-jump estimates on average. This directly connects jumps to short-history distribution differences. It is consistent with amplifying correlated local fluctuations after initial adaptation, but cannot distinguish sampling variation from real unannotated distribution change.

The actual detector's movement also contains relaxation of earlier jump deviations. On the actual 39-update comparison pair, a vector decomposition separates conventional-SLWE movement from inherited relaxation. The latter is necessary for crossing theta in 287/2,216 late clean events and 380/2,282 noisy events (13.0% and 16.7%). Most actual pairs would still exceed theta using conventional-SLWE movement on that pair. Earlier jump feedback exists, but these measurements do not support a predominantly self-triggering cascade. This same-pair check is not a free-running alternative detector schedule.

## 5. Were estimates already close to the reference before harmful skips?

Often, yes, with an important qualification: proximity to an empirical full-segment distribution is not proof of physical convergence or stationarity.

At age>=300 with pre-jump TV<=.05, **526/615 clean** and **87/112 noisy** jumps are immediately harmful (85.5% and 77.7%). Requiring both current ordinary TV<=.05 and the previous 50 partial estimates' mean TV<=.05 still gives **212/250 clean** and **15/22 noisy** harmful jumps. Thus some harmful events follow a sustained low-error period, not merely the first instant of arrival near the target.

Exposure-adjusted rates prevent a misleading conclusion. Clean low-error states contain 57,481 observations, 615 skips and 526 harmful skips, versus 77,605 observations, 1,601 skips and 1,322 harmful skips in higher-error states: harmful-event incidence is **9.15 vs 17.03 per 1,000 observations**. Corresponding noisy incidence is 14.87 vs 11.64/1,000, but its low-error stratum has only 5,850 observations and 112 events; the sustained-low-error stratum has only 22 events. There is no universal increase in trigger frequency after convergence. What is established is that many jumps can be harmful even when the estimator is already close to its scoring reference.

Cutoffs .05 and .10 and the prior-50 criterion are offline diagnostic strata only. They are not new trigger conditions. Full results retain both thresholds and both error states.

![Explicitly selected late harmful event, HASC1001 clean](plots/HASC1001_clean_harmful_event.png)

The illustration is intentionally outcome-conditioned: the first late harmful event with before-TV<=.05 in the first sorted recording, at t=1558 and segment age 569. Its immediate error change is small and its paired future effects need not keep the same sign. It does not represent the average harmful event; conclusions above use all events. The corresponding noisy illustration is at t=8402. Selection reasons are saved.

## 6. What changes in the categorical observation stream?

There is substantial dependence and within-label variation. Whole-segment lag-1 centered category-indicator trace correlation is **0.710 clean and 0.397 noisy**. Adjacent-repeat fractions are .862 and .634, above respective segment-marginal equality probabilities .523 and .393. Segment-clipped run lengths average 7.19 clean (median 3) and 2.73 noisy (median 1). These correlated short histories limit how representative m around 48-56 observations can be. Lag profiles also have weak negative correlations at longer lags, compatible with structured activity patterns, without proving their cause.

Adjacent non-overlapping 100-observation blocks within a label have mean TV differences .107 clean and .121 noisy, with maxima .67 and .58. Activity labels therefore do not imply identical local category frequencies. These are descriptive differences, not statistical proof of latent drift.

However, there is **no common rise in rolling variation at age 500**. For the same 186 segments observed in both 100-199 and 500-999, equal-segment mean W100 rolling TV to the scoring target changes from .0887 to .0713 clean and .1517 to .1463 noisy. Over the more selective 76-segment 1000-1999 tail, mean changes are +.0275 clean and +.0091 noisy, while median changes are -.0022 and +.0039. Long segments are different, and the increases are not uniform. Late observation variability alone does not explain the shared onset of error deterioration around ages 200-300.

The clean `stay` activity is a useful contrast: W100 maximum category frequency is .9999 and normalized entropy .0003, with virtually no within-segment variation and no late skips. Active activities have greater categorical variation. Noisy `stay` has maximum frequency .8201 and entropy .4203; its rolling TV to the **clean** scoring target is .1792, illustrating why noise-reference mismatch must not be mistaken for underlying activity drift.

An additional timescale check compares estimates with overlapping trailing frequencies, without replacing the prescribed IAE target:

| Age>=300, mean descriptive distance | Clean SLWE | Clean partial | Noisy SLWE | Noisy partial |
| --- | --- | --- | --- | --- |
| W20 observed frequency | .2280 | .2286 | .2296 | .2304 |
| W50 observed frequency | .1015 | .0923 | .1038 | .0957 |
| W100 observed frequency | .0450 | .0436 | .0474 | .0454 |
| W200 observed frequency | .0310 | .0382 | .0334 | .0413 |

Partial estimates are closer to observed 50/100-sample frequencies but farther from 200-sample frequencies and, on average late in segments, the full-segment scoring target. These overlapping frequencies are neither independent validation targets nor known instantaneous probabilities. This supports a timescale/bias-variance interpretation; it does not establish that tracking a short-scale change is physically wrong.

![Categorical distribution and repetition diagnostics](plots/categorical_observation_diagnostics.png)

## 7. Supported explanation and remaining uncertainty

The observed sequence is consistent across the principal diagnostics: useful early adaptation, near parity around 200-299, continuing short-history jumps with a rising harmful fraction, and inherited excess accumulating between jumps. The exact contraction identity rules out permanent autonomous growth of an isolated old displacement. The offline interventions show that continuing new jumps, rather than unavoidable persistence alone, worsens these fixed saved trajectories on average. Strong temporal dependence and short-interval destinations far from the segment reference give a concrete reason those jumps can be unhelpful for the specified estimation target.

The measurements do not identify a known true instantaneous distribution, establish within-label stationarity, prove a single physical cause of all detections, or supply a usable online test for harmful events. Results vary substantially across activities, subjects, recordings and noise. No universal age cutoff is inferred, no parameter is tuned, and **no fix is implemented**. Existing datasets, preprocessing, source estimators, previous outputs and manuscript files remain unchanged; the source and preservation audits pass.
