# Findings: original detector threshold sensitivity on HASC

**Increasing the fixed threshold helps, with a measurable early-adaptation trade-off.** The original statistic contains some information that distinguishes useful early events from harmful later events, especially in clean data. It does not cleanly separate beneficial from harmful skips. The development-selected theta=.10 improves pooled full-sequence accuracy against SLWE in both development and exploratory validation conditions while retaining positive early gains. Remaining late estimates still have higher error than SLWE, and remaining late events are not more reliably beneficial.

All results use the existing estimator with alpha=.25, w=40 and lambda=.99. Only theta changes. Every threshold has its own free-running estimator history, references, counters and events. Data, category coordinates, noise, empirical scoring targets, existing estimator implementations and manuscript files are unchanged. No new detector or gate is implemented.

## Frozen choices and all six thresholds

Development subjects are person101-104; **subject-grouped exploratory validation** is person105-107. Selection rules were frozen before the new development results. Theta=.10 was selected for full error and theta=.075 for early adaptation, with the decision and development hashes frozen before validation. Validation never selects a replacement winner. These recordings were previously examined, so the split does not provide independent confirmation.

| Theta | Development full PRIAE clean % | Development full PRIAE noisy % | Validation full PRIAE clean % | Validation full PRIAE noisy % | Validation first100 clean % | Validation first100 noisy % |
| --- | --- | --- | --- | --- | --- | --- |
| .025 | -3.244 | -.230 | -.249 | +1.100 | +10.076 | +7.993 |
| .050 (existing partial) | -3.356 | -.185 | -.234 | +1.092 | +9.484 | +7.511 |
| .075 (selected) | -.924 | +.769 | +1.294 | +1.639 | +8.398 | +5.959 |
| .100 (selected) | +.600 | +1.366 | +2.285 | +1.788 | +7.074 | +4.702 |
| .125 | +1.666 | +1.137 | +2.887 | +1.662 | +5.691 | +3.385 |
| .150 | +1.592 | +.816 | +2.801 | +1.308 | +4.100 | +2.234 |

PRIAE is relative to conventional SLWE; positive is better. Accuracy is measured against the **existing empirical segment reference**, not a known true instantaneous distribution. The complete report includes original full skipping, which is substantially worse than SLWE here, and every requested score scope, age interval and group breakdown.

The predefined rule requires better full error than theta=.05 and positive first100 gains in both development conditions, reduced harmful late incidence, meaningful first200 coverage and at least half of baseline early executed events. Theta=.125 and .15 failed that last activity requirement, despite some favorable full scores. They remain fully reported descriptive sensitivity settings. The same activity filter is not retroactively changed to select them after validation. The two frozen choices express different trade-offs; theta=.075 is not claimed to beat SLWE on development clean full error.

![Full-sequence PRIAE over all six thresholds](plots/full_PRIAE_vs_threshold.png)

## 1. Are harmful late jumps associated with weaker original statistics?

**On average across the pooled theta=.05 events, yes; separation is partial and condition-dependent.**

| Split / condition | Early beneficial events | Mean C, early beneficial | Late harmful events | Mean C, late harmful | P(early C > late C), half ties |
| --- | --- | --- | --- | --- | --- |
| Development clean | 190 | .1160 | 989 | .0838 | .6620 |
| Development noisy | 224 | .0892 | 836 | .0746 | .5676 |
| Validation clean | 175 | .1140 | 859 | .0842 | .6412 |
| Validation noisy | 214 | .0912 | 755 | .0741 | .5853 |

Early means segment ages 0-199; late means age>=300. Crossovers 200-299 and very-late>=500 have separate distributions in the CSVs and plots. The ordering probability is descriptive, with no IID p-value or confidence claim. Histories reset and events depend on previous estimates; these are conditioned first-crossing distributions, not independent classifier samples. Raising theta necessarily truncates event C from below and changes the underlying trajectory, so a larger mean C in a higher-threshold run alone is not evidence of better discrimination.

Within each subject, the pooled early-versus-late ordering probability remains above .5: clean ranges .608-.724 across development subjects and .639-.651 across validation subjects; noisy ranges .530-.637 and .568-.622. It does not hold uniformly within every activity. Noisy `stUp` reverses the ordering (.418 development, .462 validation; 15/12 early beneficial events). Noisy validation `stDown` also reverses it (.404, nine early beneficial events). Clean `stay` has no late harmful theta=.05 events, so its comparison is undefined. Thus pooled separation cannot be treated as a universal within-activity law.

![Beneficial/harmful C distributions on the frozen baseline trajectory](plots/baseline_C_ECDF.png)

## 2. Does a higher threshold disproportionately suppress harmful late events?

**Relative to useful early events, the fixed-trajectory diagnostic supports this direction, but it also removes many useful events.** At alternative theta=.10, on the frozen theta=.05 trajectory:

| Split / condition | Early beneficial events below .10 % | Late harmful events below .10 % |
| --- | --- | --- |
| Development clean | 50.0 | 75.2 |
| Development noisy | 66.5 | 83.6 |
| Validation clean | 52.0 | 73.7 |
| Validation noisy | 67.8 | 83.0 |

These are recorded-event exclusion percentages, not free-running results. All six alternative thresholds and every class/age cohort are retained in `fixed_trajectory_diagnostic.csv`; it cannot recover additional low-threshold candidates or predict later states.

The **actual independent theta=.10 runs** reduce harmful late-event incidence as follows:

| Split / condition | Late observations | Harmful count: .05 → .10 | Harmful per 1,000: .05 → .10 | Incidence reduction |
| --- | --- | --- | --- | --- |
| Development clean | 67,031 | 989 → 455 | 14.754 → 6.788 | 54.0% |
| Development noisy | 67,031 | 836 → 304 | 12.472 → 4.535 | 63.6% |
| Validation clean | 68,055 | 859 → 406 | 12.622 → 5.966 | 52.7% |
| Validation noisy | 68,055 | 755 → 278 | 11.094 → 4.085 | 63.2% |

Actual early beneficial event counts also fall: 190→125 and 224→115 on development clean/noisy; 175→112 and 214→106 on validation. These are comparisons of counts, not identities of filtered events. More than 96% of theta=.10 whole-stream event indices are absent from the theta=.05 schedule in each split/condition.

**Higher C is not a reliable within-late-period beneficial-event test.** On the fixed theta=.05 trajectory, .10 would exclude late beneficial events even more often than late harmful events: 82.9% vs 75.2% development clean, 86.2% vs 83.6% development noisy, 93.4% vs 73.7% validation clean, and 89.4% vs 83.0% validation noisy. The main discrimination is between early and late cohorts, not a clean classification of harm within each cohort.

The actual harmful fraction among remaining late skips does not improve at theta=.10: development clean 82.0%→82.1%, noisy 69.3%→70.2%; validation clean 85.0%→86.6%, noisy 70.2%→75.7%. It helps primarily by reducing harmful-event **incidence** and changing reference intervals/jumps, while continuing to execute many harmful events. Reducing the number of skips is not equivalent to making each remaining skip more likely to help.

![Fixed-trajectory threshold sensitivity](plots/fixed_trajectory_threshold_sensitivity.png)

## 3. Does a fixed threshold preserve early adaptation and improve full accuracy over SLWE?

**Theta=.10 meets that qualitative goal in both splits/conditions, but does not preserve the full magnitude of the theta=.05 early gain.**

| Split / condition | Theta=.10 first100 PRIAE % | First200 PRIAE % | Full PRIAE % | Full PRIAE excluding recording observations 0-499 % |
| --- | --- | --- | --- | --- |
| Development clean | +8.066 | +10.717 | +.600 | +.425 |
| Development noisy | +5.352 | +6.100 | +1.366 | +1.119 |
| Validation clean | +7.074 | +10.875 | +2.285 | +1.734 |
| Validation noisy | +4.702 | +6.451 | +1.788 | +1.400 |

Relative to theta=.05, theta=.10 lowers complete full IAE by 3.828%/1.548% on development clean/noisy and 2.513%/.704% on validation. These percentages use the partial baseline denominator, unlike PRIAE against SLWE above. Removing initialization does not eliminate the pooled gains. Equal-subject full/noinit summaries preserve their positive signs as well.

The first100 benefit at .10 retains about 75% of the .05 clean benefit and 62% of the noisy benefit in both splits. There is a real adaptation cost; increasing the threshold does not improve full accuracy for free.

It is not an inactive configuration. Theta=.10 executes 209/182 early events on development clean/noisy and 219/184 on validation, covering 88.5%/83.3% and 82.8%/72.7% of first200 transition windows. Material displacements >1e-10 are 208/181 and 216/180 respectively. First100 coverage is lower: 77.1%/70.8% development and 73.7%/65.7% validation. This experiment measures accuracy, not computational speed-up.

The limitation remains visible outside transitions. Theta=.10 outside-first500 PRIAE, also excluding the first 500 recording observations, is **-8.566% clean/-1.342% noisy development and -9.298%/-1.184% validation**. Age>=300 PRIAE is also negative in all four groups. Full gains arise because retained early advantages now outweigh reduced later costs, not because later-period degradation is solved. Outside-transition windows do not establish stationarity of the categorical stream.

![Every threshold and strict age interval, with exposure](plots/age_PRIAE_all_thresholds.png)

## 4. How do reference age, jump magnitude and persistence change?

Longer reference intervals accompany the reduced event frequency. For age>=300:

| Split / condition | Mean m: .05 → .10 | Mean jump TV: .05 → .10 | Inherited excess IAE: .05 → .10 |
| --- | --- | --- | --- |
| Development clean | 45.61 → 88.54 | .04675 → .03363 | +805.32 → +359.99 |
| Development noisy | 51.92 → 114.55 | .04140 → .02758 | +432.00 → +115.33 |
| Validation clean | 49.79 → 73.75 | .04346 → .03868 | +559.67 → +290.00 |
| Validation noisy | 61.45 → 93.85 | .03759 → .03217 | +322.75 → +100.16 |

The update counter remains the true age of the last executed skipping reference, not time since the activity boundary. In early transition cohorts, m can be much larger than segment age when a previous stable period has not triggered. Increasing m reduces lambda^m/(1-lambda^m), the remaining extrapolation multiplier, independently of C. Changes in jump magnitudes are not strictly monotonic: validation clean late mean jump TV rises from .04346 at .05 to .04528 at .075 before falling at .10. Selection of different observations/destinations also matters.

The contraction between jumps is unchanged: D_t=.99 D_(t-1)+J_t. Its half-life is about 69 ordinary updates at every threshold. Higher thresholds do not change that decay law; they reduce how often new jumps replenish deviations and can change their magnitude/direction. The immediate/inherited error split and all m/gain quantiles are in the comparison tables.

Remaining harmful jumps can still have persistent costs. In validation late immediately harmful events with a full 100-observation paired offline replay, net added IAE remains positive in 269/349 clean and 190/231 noisy theta=.10 cases. Mean effects are +.5105 and +.5469 IAE, compared with +.5185 and +.7338 for theta=.05. The replay suppresses subsequent jumps in both arms and is conditional on actual event states; it is not the free-running estimator, and overlapping event costs cannot be added. These measurements support reduced cumulative burden, not elimination of harmful persistence.

## 5. Does effectiveness differ across noise conditions, subjects and activities?

Yes. C separation is stronger in clean pooled data, but noisy late-event incidence is reduced more at .10. Clean/noisy scoring retains the same clean empirical target, so differences include inherited noisy-reference mismatch. Noisy streams are paired perturbations of these recordings, not independent replications.

Theta=.10 improves full IAE over theta=.05 in every validation clean recording but only 5/9 validation noisy recordings; it beats SLWE in 7/9 clean and 9/9 noisy validation recordings. All three validation subjects improve in pooled full error against SLWE in both conditions. Development person103 clean still has negative full PRIAE (-.778%), despite improving substantially over theta=.05. Thus a positive pooled result is not a uniform guarantee.

Activity effects remain substantial. In validation genuine activity-change segments:

| Activity | Clean .05 PRIAE % | Clean .10 PRIAE % | Noisy .05 PRIAE % | Noisy .10 PRIAE % |
| --- | --- | --- | --- | --- |
| jog | +3.048 | +6.235 | +.432 | +3.474 |
| skip (physical activity) | -1.411 | -.192 | -2.483 | -.175 |
| stDown | -9.856 | -4.192 | -3.513 | -1.133 |
| stUp | -20.106 | -8.925 | -3.534 | -.375 |
| stay | +34.363 | +23.985 | +5.342 | +2.872 |
| walk | -8.205 | -4.110 | +.017 | +1.422 |

Increasing theta improves many active-motion activities while sacrificing some of the strong `stay` adaptation benefit. It does not make every activity's full score positive. Per-recording/subject/activity tables and equal-subject sensitivity retain all thresholds, not only selected results.

## 6. Is failure due to overlapping signals or endogenous later trajectories?

The outcome is **partial success**, with evidence for both limitations. Original C carries some useful early-versus-late ordering; simple threshold tuning is sufficient for a modest pooled full-sequence improvement while retaining positive early adaptation. It would be inaccurate to report that this study found no useful detector information.

However, the class distributions overlap strongly, separation reverses in some small activity strata, and beneficial late events often have even weaker signals than harmful late events. A high threshold cannot reliably classify event usefulness. Independent schedules are also very different: altered references, m and states generate new C values and destinations. Fixed-state event filtering therefore cannot explain or predict all free-running outcomes. The observed gain cannot be attributed solely to removing a particular fixed set of weak harmful events.

The supported conclusion is a trade-off: **a larger fixed threshold reduces continuing late extrapolation enough for retained early gains to dominate pooled IAE on these reused HASC streams**, while leaving harmful late behavior and activity-specific losses. The frozen .10/.075 comparisons are suitable for further evaluation on genuinely unseen subjects/recordings; this study supplies exploratory evidence, not a universally optimal threshold or a new algorithm. No additional approach, main-estimator setting change or manuscript edit is implemented.

All control reproductions, source/input hashes, strict scoring, probability checks, selection chronology and preservation results are recorded in the audit artifacts described in [README.md](README.md). The complete all-threshold tables are in [THRESHOLD_SWEEP_RESULTS.md](THRESHOLD_SWEEP_RESULTS.md).
