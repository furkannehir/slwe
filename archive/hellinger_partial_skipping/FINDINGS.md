# Findings: Hellinger-gated partial skipping on HASC

The tested empirical-window Hellinger gate **does not improve the existing
tuned partial-skipping configuration consistently**. It retains some early
adaptation, but the development-selected diagnostic setting has worse
cumulative error than ungated partial skipping in both validation conditions
and all six validation subject/condition pairs.

This is a negative result for the proposed incremental authorization rule,
not evidence that every use of Hellinger distance must fail. No further
detector, threshold adjustment or cooldown is implemented.

## Protocol and the frozen diagnostic choice

The estimator is fixed at α=0.25, θ=0.05, w=40 and λ=0.99. Only H-window
W={10,20,40} and tau={0.05,0.10,0.15,0.20,0.30} vary. All original HASC
categorical observations, noise realizations, initialization, category ordering,
eligible masks and clean empirical segment references are preserved.

Subjects 101–104 form development and 105–107 validation, nine recordings
on each side, with clean/noisy versions kept together. H parameters are
selected using development subjects only. All validation grid cells are
reported as exploratory sensitivity after freezing the choice; no favorable
validation setting is substituted for it. The recordings have been examined
before, so this is subject-grouped exploratory validation, not independent
external confirmation. CWRU is not used to select H parameters.

No gate satisfies the predeclared primary eligibility conditions. None
satisfies the first fallback requiring better overall development full
accuracy with positive adaptation in both conditions. The second, explicitly
diagnostic fallback therefore selects **W=40, tau=0.15** from active
configurations. It is not presented as an optimized successful method.

Selection uses equal subject weights, pooling recordings within each subject
and condition before calculating PRIAE. On development, the paired-subject
mean full PRIAE is −1.627% for ungated partial skipping versus −2.084% for
the selected gate. First100 means are +9.810% versus +9.257%. Thus the chosen
fallback retains most early benefit but already fails the incremental
cumulative-accuracy hypothesis on development subjects.

## Frozen setting on validation subjects

Positive PRIAE is better than SLWE. These are pooled recording IAE ratios
within the three validation subjects, distinct from the equal-subject means
used to select parameters.

| Condition | Method | Full PRIAE | First100 PRIAE | First500 PRIAE | Full PRIAE excluding initialization |
| --- | --- | --- | --- | --- | --- |
| Clean | Ungated tuned partial | −0.234% | +9.484% | +7.584% | −0.788% |
| Clean | Frozen H40_tau15 | −1.257% | +8.785% | +6.505% | −1.422% |
| Noisy | Ungated tuned partial | +1.092% | +7.511% | +4.403% | +0.693% |
| Noisy | Frozen H40_tau15 | +0.891% | +7.246% | +4.339% | +0.673% |

The gate improves both full and early error relative to conventional SLWE
in noisy validation data, but ungated partial skipping already does so and
has the larger full and early gains. It does not improve clean full error
relative to SLWE. Removing the first 500 initialization observations does
not reverse either incremental comparison.

On validation subject 105/106/107, clean full PRIAE changes from
−2.374% / +1.242% / +0.752% ungated to −3.371% / −0.066% / −0.028% gated.
Noisy full PRIAE changes from +0.443% / +1.283% / +1.604% to
+0.132% / +1.071% / +1.531%. All six subject/condition comparisons worsen,
without treating paired conditions or recordings as independent trials.

Every tested gate worsens clean full IAE relative to the ungated control
on both development and validation. Some noisy validation cells produce tiny
numerical gains over ungated partial skipping. For example H10_tau15 has
full/first100 PRIAE +1.109% / +7.519%, versus +1.092% / +7.511% ungated.
Those differences are only about 0.017 and 0.008 percentage points. They are
reported, but the setting was not selected before validation and is not
adopted or claimed as generalization evidence.

## Complete-cohort descriptive comparison

The following reproduces the original 18-recording cohort for context. It
combines development and validation subjects and is not a validation estimate.

| Condition | Method | Full PRIAE | First100 PRIAE | First500 PRIAE | Outside500 PRIAE |
| --- | --- | --- | --- | --- | --- |
| Clean | Ungated tuned partial | −1.903% | +10.116% | +6.689% | −18.957% |
| Clean | Frozen H40_tau15 | −2.791% | +9.322% | +5.519% | −18.486% |
| Noisy | Ungated tuned partial | +0.461% | +8.051% | +3.893% | −4.656% |
| Noisy | Frozen H40_tau15 | +0.287% | +7.818% | +3.814% | −4.593% |

Outside500 excludes the first 500 observations and the truncated first500
post-change windows. The gate makes that particular error component slightly
less bad, but loses enough adaptation to worsen total IAE. Activity labels
are scoring anchors; these empirical segment references are not known true
instantaneous distributions.

## Candidate counts are not avoided-skip counts

For the complete cohort, H40_tau15 gives:

| Condition | Candidates | Authorized | Rejected | Ungated skips | Gated harmful | Ungated harmful |
| --- | --- | --- | --- | --- | --- | --- |
| Clean | 6,530 | 3,519 | 3,011 | 3,623 | 2,685 | 2,758 |
| Noisy | 5,512 | 3,640 | 1,872 | 3,728 | 2,288 | 2,345 |

Rejecting 3,011 clean proposals does not prevent 3,011 skips relative to the
control: the actual reduction is only 104. Rejection leaves the ordinary
history and counter intact, so the same threshold crossing can propose again
on subsequent observations and later be authorized. Candidate schedules also
diverge across configurations because their applied estimates differ.

Consecutive candidate streaks reach 101 observations for clean and 46 for
noisy streams at the frozen setting. The ungated partial method clears
history after every proposal and has no consecutive proposals. These repeated
candidates are the specified rejection semantics, not an added cooldown or
an accidental reference reset.

Immediately harmful fractions barely change: 76.12% → 76.30% for clean and
62.92% → 62.89% for noisy. Fewer harmful events are accompanied by fewer
beneficial events (865 → 834 clean, 1,382 → 1,350 noisy). The gate provides
little evidence of useful event discrimination at the frozen setting.
Immediate classifications compare the actual pre/post jump to the same
offline reference and are not online authorization inputs.

All 15 grid settings remain active. Across the complete cohort, they retain
roughly 86–99% of ungated clean authorizations and 77–100% of noisy ones.
No configuration meets the predeclared near-inactivity definition. All
authorized events in this grid exceed the offline 1e-12 material-jump cutoff;
there are no zero/micro-jump explanations for the reported gains. The
reject-all validation control is exactly SLWE and is not an acceleration
success. These are separate facts from the moderate decrease in skip count.

## Threshold and H-window interactions

Increasing tau generally reduces authorized and harmful event counts, but
full error and early benefit are not monotonic. Raising W=40 tau from 0.05
to 0.30 in noisy complete-cohort data changes full PRIAE +0.298% → −0.221%
and first100 PRIAE +8.035% → +5.243%. Harmful counts fall, yet useful
adaptation is lost before cumulative accuracy improves. Lower event counts
are not automatically better change detection.

At tau=0.15, increasing W=10 → 20 → 40 gives clean full PRIAE
−3.877% → −3.616% → −2.791%, and first100 PRIAE
+5.336% → +7.239% → +9.322%. The longer H window preserves more useful
timing here, but still does not outperform the ungated method. Shorter
windows do not automatically react faster in this two-stage arrangement:
H is consulted only when the fixed w=40 first stage proposes.

One plausible reason is that by a delayed first-stage proposal, two short
windows can both lie after the activity change and have similar counts.
Then a real first-stage response may be rejected even though a wider window
still straddles the change. This explanation is consistent with the
coverage/error patterns; this experiment does not isolate it causally from
the changes in trajectory, reference age and candidate schedule.

At the frozen setting, complete-cohort first100 authorization coverage falls
from 90.77% to 87.18% on clean data and 94.87% to 94.36% on noisy data.
The matched-transition diagnostics retain missed windows. On validation clean
data the gate loses two windows covered by ungated partial skipping and
adds none; among the 82 windows where both authorize, mean extra first-event
delay is only 0.012 observations (median 0). On noisy validation data both
cover the same 90/99 windows, with mean extra delay 0.678 (median 0).
Small conditional average delays therefore do not exclude harmful changes
in coverage, jump timing or trajectory error. Rejections do not force a fixed
additional delay, and the free-running paths need not share events.

## Warm-up, noise and statistical limits

W=40 needs 80 observations, while the original detector can first propose
after 40. The frozen gate rejects 692 clean and 637 noisy warm-up candidates
over the complete cohort. W=10 and W=20 have no additional candidate warm-up
rejections. The raw observation windows are not restarted after a skip.
Initialization-excluded scores are provided, but changing the scoring mask
does not undo the gate's earlier changes to estimator state. Warm-up is a
documented component of the intervention, not a fully isolated causal effect.

The empirical H scores depend on categorical noise, window size, alphabet
size and temporal dependence. In development at tau=0.15, mean H among
W=10 candidates is about 0.121 clean versus 0.480 noisy; at W=20 it is
0.213 versus 0.449. These are candidate-conditioned descriptions, not
unconditional null distributions. Short sparse windows can generate large
Hellinger differences from ordinary fluctuations. Consecutive comparisons
share almost all observations, so repeated rejections are strongly dependent.
No IID false-alarm guarantees, calibrated p-values or independence-based
significance tests are claimed.

The HASC category alphabets vary from 4 to 10. A common numerical tau is not
automatically a common false-alarm operating point across those recordings.
The source preprocessing also fitted each saved clean recording as a whole;
this study preserves that methodology and tests causal processing of those
saved categorical streams, not a newly causal preprocessing pipeline.

## Conclusion

This specific Hellinger authorization rule does not justify replacing the
ungated tuned partial method. It preserves positive early adaptation and
some noisy-data cumulative gain against SLWE, but those advantages already
exist without the gate. The frozen diagnostic gate worsens the incremental
cumulative comparison and removes some useful adaptation while only modestly
reducing actual skips.

The result limits the tested two-stage empirical-window gate with unreset
rejection history. It does not demonstrate that Hellinger distance cannot
be useful in another setting. Keep the negative result, complete parameter
grid and subject diagnostics; no new trigger design is implemented afterward.
Any future gate study should predeclare how to distinguish activity-label
changes, categorical fluctuations and useful extrapolation, and should use
new recordings for stronger generalization evidence.

Twelve tests passed before the grid, including exact controls, empirical
window counts, probability validity, deterministic/causal replay, rejection
state, and development-only grouping/selection. Runtime and exported-state
audits check every actual candidate and authorization. Prior estimators,
experiments and manuscript files remain unchanged.
