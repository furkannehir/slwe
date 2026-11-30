# Findings: joint parameter optimization

Joint tuning substantially reduces the original partial method's real-data
damage, but does not give the two selected candidates lower cumulative CWRU
error than SLWE. The main tradeoff remains early adaptation versus subsequent
error. There are small positive-full development results, and one small
positive-full noisy-HASC evaluation result; these should not be hidden or
presented as a general solution.

## What was selected, and what was not

All 36 configurations ran on the 14 CWRU 0/1 HP development scenarios. The
selection rule was frozen before that sweep: retain at least +5% first-100
PRIAE, improve full IAE/outside500 IAE/harmful count over the original partial
control, require nonzero jumps, and choose distinct objective representatives
from the eligible full/first100 Pareto frontier. No weighted score was used.

Two configurations qualified as Pareto representatives:

| ID | α | θ | w | Development full PRIAE | Development first100 PRIAE |
| --- | --- | --- | --- | --- | --- |
| a025_t050_w40 | 0.25 | 0.05 | 40 | −7.70% | +6.85% |
| a025_t050_w20 | 0.25 | 0.05 | 20 | −8.91% | +8.93% |

The first minimizes eligible full IAE; the second minimizes first100 IAE and
harmful-event count. The last two criteria selected the same configuration,
so only two unique candidates were carried forward. Their parameters were
frozen, with development artifact hashes, before exploratory evaluation.
They were not adjusted after seeing other datasets.

**Seventeen of the 36 development configurations have positive full PRIAE;
fourteen also have positive first-100 PRIAE.** The highest full development
gain is α=0.25, θ=0.075, w=20: +1.86% full, +3.88% first100 and +2.44%
first500, with 546 jumps. Its full PRIAE becomes −0.06% after excluding the
first 500 initialization samples. Another example, α=0.25, θ=0.10, w=40,
gives +1.57% full and +2.41% first100; its initialization-excluded full gain
is +0.096%. These configurations are reported but were **not evaluated as
selected candidates**, because they fail the predeclared +5% early-benefit
criterion. That operational cutoff reflects a preference, not a universal
definition of scientific usefulness. The selection procedure consequently
does not test every possible attractive tradeoff on evaluation data.

There is no development grid configuration that combines positive full PRIAE
with the predeclared >=5% first100 benefit. Retuning that criterion after
seeing evaluation results would answer a different experiment. Small
development gains are exploratory tuning outcomes, not confirmatory evidence.

## Parameter interactions

### α versus θ: attenuation and trigger frequency are coupled

At w=10, θ=0.025, increasing α from 0.05 to 0.10 to 0.25 changes full PRIAE
from −9.99% to −21.34% to −54.60%, while first100 gains rise from +6.40%
to +8.85% to +10.41%. Frequent low-threshold extrapolations improve the
short initial correction but accumulate much larger error afterward.

At the same w with θ=0.05, those full PRIAEs become +0.87%, +1.25%, +1.58%,
and first100 gains are only +0.49%, +0.91%, +1.81%. Event counts fall from
roughly 10,000 to 538–585. Thus a higher threshold can reverse the full-error
relationship with α in this dataset, but the retained transition advantage
is small. Initialization-excluded full PRIAE for these three cells is still
negative (−0.17%, −0.42%, −1.36%).

Changing α also changes subsequent estimates, reference states and trigger
times. These are independent free-running configurations, not a fixed event
schedule with scaled jumps. The interaction cannot be reduced to multiplying
one set of recorded displacements.

### α versus w: a longer lookback changes both evidence and extrapolation age

For α=0.25, θ=0.025, increasing w=10 → 20 → 40 changes full PRIAE
−54.60% → −37.90% → −17.88%, and event counts 10,414 → 8,239 → 4,833.
First100 PRIAE is +10.41% → +11.64% → +6.40%: the adaptation effect is not
monotonic in w. Longer lookback is not automatically a fixed detection delay.

For α=0.25, θ=0.05, w=20 versus w=40 gives 2,871 versus 2,733 development
events, mean reference ages m=62.73 versus 73.89, and mean jump TV 0.03983
versus 0.03151. The longer window gives lower cumulative error but less early
gain. Both mean jumps are actually larger than the original α=0.10 partial
control's 0.02848; improvement here comes from the joint configuration, not
simply smaller average jumps.

History clears after each trigger, so m is at least w. A longer inter-trigger
interval reduces the residual factor λ^m and changes the interval histogram
behind the extrapolated destination. It also changes the detector's evidence
span. These mathematical effects are coupled in this experiment; the results
do not isolate “more reliable extrapolation” as a separate cause.

### θ versus w: the same threshold has different attainable strength

The statistic's upper bound is `1 − λ^(w−1)`: about 0.08648 for w=10,
0.17383 for w=20 and 0.32427 for w=40. This follows by expanding the unchanged
ordinary recurrence over the w−1 updates between the two snapshots. No jump
intervenes because the original history is cleared after a jump.

Consequently, **θ=0.10, w=10 never triggers for any α**. The estimates equal
SLWE exactly and have zero acceleration. At θ=0.075, w=10, each α produces
just seven development jumps, all at t=13 during initialization, and none
within 500 observations of any of the 20 annotated development transitions.
Their positive full PRIAEs (+0.15% to +0.77%) do not establish post-change
acceleration. The seven scenarios share their first recording and are not
seven independent pieces of evidence.

At α=0.25, θ=0.075, increasing w from 10 to 20 to 40 instead produces
7, 546 and 1,143 jumps, covering 0, 13 and 19 of the 20 first100 transition
windows. At θ=0.05, w=10 → 20 increases events 538 → 2,871 rather than
reducing them. A longer window allows accumulated coordinate differences to
cross thresholds that a short window cannot reach. Window and threshold
must therefore be interpreted jointly, even though no statistic was changed.

`interaction_effects.csv`, the complete 36-cell tables and paired heatmaps
show every adjacent comparison, including negative results and zero-jump cells.

## Exploratory evaluation of the frozen candidates

Every value below compares against SLWE on the same saved inputs and scoring
masks. CWRU scenarios reuse recordings; evaluation is not independent
confirmation.

| Dataset | Candidate w | Full PRIAE | First100 PRIAE | First500 PRIAE | Full PRIAE excluding initialization |
| --- | --- | --- | --- | --- | --- |
| CWRU 2/3 HP | 20 | −9.78% | +9.84% | +0.31% | −13.58% |
| CWRU 2/3 HP | 40 | −7.62% | +7.33% | +0.43% | −10.29% |
| HASC clean | 20 | −17.87% | +14.37% | −1.30% | −18.69% |
| HASC clean | 40 | −1.90% | +10.12% | +6.69% | −2.36% |
| HASC noisy | 20 | −4.84% | +11.55% | +0.96% | −5.44% |
| HASC noisy | 40 | +0.46% | +8.05% | +3.89% | +0.097% |
| EEG | 20 | −21.79% | −32.51% | −24.85% | −22.07% |
| EEG | 40 | −14.88% | −18.22% | −16.74% | −15.18% |
| Synthetic clean | 20 | +33.43% | +24.43% | +33.88% | +34.91% |
| Synthetic clean | 40 | +23.14% | +10.42% | +23.01% | +24.84% |
| Synthetic noisy | 20 | +17.46% | +16.56% | +18.93% | +18.24% |
| Synthetic noisy | 40 | +13.48% | +8.85% | +14.29% | +14.48% |

Synthetic first500 windows contain only 300 observations per change because
of the inherited regime length. Real targets are offline empirical segment
distributions; synthetic targets are known saved generating probabilities.
Absolute metric magnitudes across datasets do not share the same target meaning.

### CWRU: much less damage, but still no full-sequence win

The original partial control gives −20.51% full, +12.06% first100 and −2.30%
first500 PRIAE. Both candidates sacrifice some early gain, improve the
first500 aggregate slightly above SLWE, and reduce full losses to −7.62%
and −9.78%. They still accumulate excess error outside the transition
windows: outside500 PRIAE is −11.49% for w=40 and −15.13% for w=20. Removing
initialization does not reverse that finding.

Executed skips fall from 10,147 to 2,829 (w=40) and 3,178 (w=20). Immediately
harmful events fall from 6,566 to 2,279 and 2,333. However, their conditional
harmful fractions rise from 64.71% to 80.56% and 73.41%. The method is much
less active, but the remaining events are not more often immediately useful.
Fewer harmful events and a lower harmful fraction are different properties.

All 20 evaluation transitions receive a w=40 skip within 100 observations,
with conditional median first-skip delay 38; w=20 covers 18/20, with median
15 among covered transitions, and those two remain uncovered by 500.
The original partial control covers 19/20 within 100, with conditional median
6. These are observation-index delays (0 is the first post-change update),
not guaranteed drift-localization accuracy. w=40's higher coverage and slower
median illustrate that fewer missed windows need not produce a larger early
benefit. No information about these boundaries was available online.

Only 2/14 CWRU evaluation sequences have lower full IAE than SLWE with w=40;
w=20 improves 1/14. Aggregate negative results are not just one isolated case.
These scenario counts do not support independent-binomial significance tests.

### Transfer and synthetic costs

The w=40 configuration is numerically the more favorable real-data tradeoff
among the two selected candidates on several pooled scores. That is an
evaluation observation, not a new parameter-selection step. It still loses
on CWRU, clean HASC and EEG full IAE. Its +0.46% noisy-HASC full gain, with
12/18 sequences improved, shows that simultaneous early and full improvement
is possible on this particular dataset/condition. The gain shrinks to about
+0.10% after initialization, while outside500 error is still worse by 4.66%.
It is a small exploratory effect, not evidence of a robust general improvement.

For synthetic clean/noisy data, full skipping has first100 PRIAE +63.42% /
+51.73%, compared with +24.43% / +16.56% for w=20 and +10.42% / +8.85% for
w=40. The tuned real-data tradeoffs retain positive synthetic gains, but lose
a substantial fraction of full skipping's adaptation advantage. Synthetic
beneficial-event fractions are much higher than on CWRU, consistent with
different sequence properties, without proving a single causal explanation.

## Recommendations and limits

Keep conventional SLWE as the CWRU cumulative-error baseline. Neither selected
candidate meets both the early-adaptation and full-sequence objectives there.
If discussing a candidate for a later study, describe w=40 as a lower-damage
exploratory tradeoff and w=20 as the stronger early-adaptation tradeoff; do not
call either a generally successful replacement or retune it on these results.

The high-threshold development candidates with smaller early gains deserve
explicit mention as a different tradeoff, not silent dismissal. They were
excluded by the predeclared preference and have no selected-candidate
evaluation in this experiment. A future protocol could predeclare a different
minimum benefit and test it on genuinely new recordings; nothing further is
implemented here.

The observations are consistent with repeated extrapolations amplifying
within-recording categorical fluctuations, while the original detector cannot
reliably distinguish them from useful drift. Temporal dependence and the
distance between short interval histograms and segment-wide references are
plausible contributors. Counts, trajectories and deterministic parameter
comparisons support that interpretation, not a causal proof that one factor
alone explains failure across datasets.

“Faster adaptation” here means lower post-change estimation error, not measured
wall-clock speedup. Every observation still receives an SLWE update. Thresholds
are fixed heuristic values; no IID false-alarm guarantees are claimed. References
remain offline scoring targets and known annotations are never online inputs.

The estimator implementations, earlier experiments and manuscript were left
unchanged. Six tests passed before the grid, including every configuration's
recurrence, α=0 equivalence, causal prefixes, unreachable-threshold behavior
and development-only selection. Runtime audits, independent exported-metric
verification and source/input hashes are retained with the raw results.
