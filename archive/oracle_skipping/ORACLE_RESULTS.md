# Oracle-triggered skipping on EMC-preprocessed CWRU

## Answer to the key question

Knowing the change time while retaining the old reference produced **112/112 scenario-delay results tied with SLWE** at absolute IAE tolerance 1e-9. Its largest actual coordinate jump was 1.11e-16, at roundoff scale. Reference age makes this oracle skip effectively inert.

With the reference refreshed at each known change, **3/4 tested delays lowered pooled full-sequence IAE** relative to SLWE. Every delay is reported: d=10: -0.0529% full, -0.7767% first-100, -0.5527% first-500; d=20: +0.5288% full, +10.2719% first-100, +5.5890% first-500; d=50: +0.3953% full, +6.1774% first-100, +4.2049% first-500; d=100: +0.1607% full, +0.0693% first-100, +1.7484% first-500. Positive PRIAE means lower empirical-reference error. Individual scenario and transition outcomes vary; these are descriptive results on reused recordings.

## Protocol and preservation

The same 28 prepared CWRU scenarios, 408,000 observations, alphabet 27 and 40 artificial transitions at 6,000/12,000 were used. These scenarios reuse 20 recording excerpts and are not 28 independent experiments. No new data, preprocessing or noise was introduced. Offline targets are exactly the saved per-regime empirical frequency arrays from emc_realworld, validated against the prepared categories. Labels/references never enter the estimates. Only known boundaries enter the oracle scheduler.

Lambda is 0.99. Conventional SLWE and Original Skipping are the unchanged repository classes; Original Skipping retains w=10 and theta=0.025. Both newly executed trajectories match the previous EMC experiment **bit for bit**. Source/data/output hashes of that experiment passed before and after this run; no manuscript files were edited.

Boundary s is the first new-regime observation. A delay d triggers after d new observations, at zero-based index **s+d-1**. Thus d=100 acts on the last scored observation in the first-100 window. Oracle Skipping retains its original reference and update counter until the scheduled skip; the first event has m=6000+d and a second event, when present, has m=6000. Oracle + Reference Reset sets p_ref to its own current estimate and m=0 **before processing x[s]**; it does not change the estimate. At the skip, m=d. No extra automatic skips occur in either oracle approach: exactly 40 events per oracle configuration (one per annotated change), 320 total across eight configurations.

The scheduler compiles an isolated copy of the original skipping class with only its threshold return gate replaced by a scheduled boolean (and its class name changed). Every other class syntax-tree node is identical; arithmetic, SLWE calls, extrapolation, event diagnostics, reference refresh after a skip, m reset and history clearing are preserved. Replaying the original event schedule through the adapter reproduces the original output exactly. Boundary reference refreshes do not clear/reset the probability estimate. See oracle.py, adapter_audit.json and the scheduling tests.

There are no oracle skips at initial stream start. All approaches initialize uniformly at 1/27. No adaptive threshold, new detector, alternate extrapolation or probability repair is used. Delays and scoring choices were frozen before oracle performance was inspected. No best delay was selected as a deployable method.

## All fixed-delay results

IAE is the sum of post-observation total variation error, 0.5*sum_i |p_empirical,i-p_estimate,i|. PRIAE=100*(IAE_SLWE-IAE_method)/IAE_SLWE. First-100 and first-500 windows begin at each boundary and are pooled over all 40 transitions; first-500 includes first-100. SLWE window totals are 1280.124129 and 3253.793405, respectively. No transition windows overlap here.

| Approach / fixed delay | Full IAE | Full PRIAE (%) | First-100 IAE | First-100 PRIAE (%) | First-500 IAE | First-500 PRIAE (%) | Skips | Scenario wins/ties/losses |
| --- | --- | --- | --- | --- | --- | --- | --- | --- |
| SLWE | 34261.0498 | 0.0000 | 1280.1241 | 0.0000 | 3253.7934 | 0.0000 | 0 | 0/28/0 |
| Original Skipping | 106566.6212 | -211.0431 | 1617.1674 | -26.3290 | 6701.8296 | -105.9697 | 22667 | 0/0/28 |
| Oracle Skipping, d=10 | 34261.0498 | 0.0000 | 1280.1241 | 0.0000 | 3253.7934 | 0.0000 | 40 | 0/28/0 |
| Oracle Skipping, d=20 | 34261.0498 | 0.0000 | 1280.1241 | 0.0000 | 3253.7934 | 0.0000 | 40 | 0/28/0 |
| Oracle Skipping, d=50 | 34261.0498 | 0.0000 | 1280.1241 | 0.0000 | 3253.7934 | 0.0000 | 40 | 0/28/0 |
| Oracle Skipping, d=100 | 34261.0498 | 0.0000 | 1280.1241 | 0.0000 | 3253.7934 | 0.0000 | 40 | 0/28/0 |
| Oracle + Reference Reset, d=10 | 34279.1669 | -0.0529 | 1290.0671 | -0.7767 | 3271.7759 | -0.5527 | 40 | 17/0/11 |
| Oracle + Reference Reset, d=20 | 34079.8842 | 0.5288 | 1148.6315 | 10.2719 | 3071.9399 | 5.5890 | 40 | 19/0/9 |
| Oracle + Reference Reset, d=50 | 34125.6258 | 0.3953 | 1201.0454 | 6.1774 | 3116.9755 | 4.2049 | 40 | 20/0/8 |
| Oracle + Reference Reset, d=100 | 34205.9962 | 0.1607 | 1279.2364 | 0.0693 | 3196.9031 | 1.7484 | 40 | 18/0/10 |

Full-sequence relative reductions are diluted by the unchanged initial regime and long within-regime tails. Pooled and mean sequence PRIAE are both retained in summary.csv; they have different weighting. Differences smaller than 1e-9 absolute IAE are numerical ties. There are no significance tests or independent-repetition confidence intervals.

## Does reference refresh change usefulness?

Yes, it changes the interval used by the *same* formula. No-reset m is at least 6,000, making lambda^m about 10^-27 to 10^-26 and 1/(1-lambda^m) round to one. At a reset-oracle skip, m is 10/20/50/100, giving nontrivial extrapolation. The normalized exponentially weighted histogram identity was independently checked for every skip: with reset it uses only post-change observations; without reset it uses the long interval since the preceding reference. Neither approach substitutes empirical target probabilities into this calculation.

| Delay | Reset minus no-reset IAE | Reset vs no-reset PRIAE (%) | Scenarios helped / 28 |
| --- | --- | --- | --- |
| 10.0000 | 18.1171 | -0.0529 | 17.0000 |
| 20.0000 | -181.1656 | 0.5288 | 19.0000 |
| 50.0000 | -135.4240 | 0.3953 | 20.0000 |
| 100.0000 | -55.0536 | 0.1607 | 18.0000 |

All 160 boundary reference refreshes left their probability estimate exactly unchanged. The experiment therefore distinguishes a reference refresh from a probability jump. It also shows why an oracle event schedule with an old reference is not an oracle equilibrium estimate.

## Which skips help or hurt immediately?

The following compares the ordinary post-observation estimate immediately before each jump with the estimate immediately after it, at the **same sample and against the same empirical target**. A negative TV change is beneficial. This is not the error change between two successive observations. Counts use 1e-10 TV tolerance and include 40 reused transitions per row.

| Reset delay | Mean TV before | Mean TV after | Mean change | Improved | Tied | Worse | Extrapolation gain |
| --- | --- | --- | --- | --- | --- | --- | --- |
| 10 | 0.4411 | 0.4362 | -0.0049 | 23 | 0 | 17 | 10.4583 |
| 20 | 0.4031 | 0.3261 | -0.0770 | 33 | 0 | 7 | 5.4917 |
| 50 | 0.3110 | 0.2492 | -0.0618 | 33 | 0 | 7 | 2.5317 |
| 100 | 0.2046 | 0.1824 | -0.0222 | 28 | 0 | 12 | 1.5774 |

Without reset, all immediate effects are numerical ties. Exact before/after probabilities, m, lambda^m, denominator, jump norms and event timing are saved for every event; skip_events.csv and immediate_skip_summary.csv retain these diagnostics. A beneficial average does not mean every skip helps, and the reference itself is empirical.

## Transition improvement versus later error

The partition below reports **IAE_method - IAE_SLWE**. Negative values help. First-100 covers offsets 0-99, the next part covers 100-499, and the operational stable tail covers offsets 500 to regime end. It is called a tail, not a claim that the vibration process is physically stationary. Initial-regime changes are reported separately.

| Approach / delay | Initial regime delta | First-100 delta | Offsets 100-499 delta | Tail >=500 delta |
| --- | --- | --- | --- | --- |
| SLWE | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Original Skipping | 21468.3495 | 337.0433 | 3110.9929 | 47389.1856 |
| Oracle Skipping, d=10 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Oracle Skipping, d=20 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Oracle Skipping, d=50 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Oracle Skipping, d=100 | 0.0000 | 0.0000 | 0.0000 | 0.0000 |
| Oracle + Reference Reset, d=10 | 0.0000 | 9.9429 | 8.0396 | 0.1346 |
| Oracle + Reference Reset, d=20 | 0.0000 | -131.4926 | -50.3609 | 0.6879 |
| Oracle + Reference Reset, d=50 | 0.0000 | -79.0787 | -57.7392 | 1.3939 |
| Oracle + Reference Reset, d=100 | 0.0000 | -0.8877 | -56.0026 | 1.8367 |

This decomposition answers whether gains merely move error into later samples. Per-transition first-100/500 win counts are in summary.csv; every transition and full-regime tail is in per_transition.csv. Oracle approaches do not keep skipping during the tail. Between jumps, the difference between two estimates receiving the same observations decays by lambda each update, so an isolated jump's effect fades; repeated automatic skips need not fade in this way.

The measured answer is that reset delays 20, 50 and 100 helped during the first 500 observations but slightly hurt the later tails. Their first-500 IAE reductions were 181.8535, 136.8179 and 56.8903, against tail increases of only 0.6879, 1.3939 and 1.8367. These later costs did not erase the transition gains. Delay 10 increased error in both intervals. This is a pooled finding; individual transitions need not follow the same pattern.

Immediate improvement also does not guarantee a lower integrated error: delay 10 improved 23 of 40 skips immediately and lowered mean instantaneous TV by 0.0049, yet increased both first-100 and first-500 IAE. The complete post-skip trajectory matters when judging a delay.

## What can be concluded about the original trigger?

Original Skipping increased full IAE by 211.0431% and produced 22,667 skips. The oracle schedules produce only 40 skips per configuration. The paired interventions show what happens on these fixed streams when repeated automatic triggering is removed, and when the reference interval is additionally refreshed. They are evidence about these explicit implementations and empirical targets.

Replacing the trigger times alone was ineffective with the old reference. Consequently these results do **not** establish that a better detector alone, retaining all current reference/counter behavior, will improve CWRU estimation. Where reset-oracle gains occur, they show that the existing extrapolation formula can be useful with a short post-change reference interval and an appropriate scheduled sample count. Timing and reference age act together; assigning the degradation primarily to one factor is not isolated by this experiment. Transductive encoding, empirical reference estimation, finite post-change samples and repeated recordings limit generalization.

Short intervals can remove old-regime bias while increasing short-sample variability; longer intervals contain more evidence and offer a smaller jump but wait longer. This is a mechanistic interpretation of the unchanged formula, not a demonstrated causal explanation of all between-delay differences. All four delays remain exploratory oracle conditions, not tuned real-world algorithms.

## Recommended next experiment

Repeat this schedule-only study with predeclared early/late errors in the boundary time used for reference refresh and scheduling, retaining all four delays and the same formula. Use disjoint recordings or held-out loads, and report all timing-error conditions without selecting the best outcome. That would test whether the reset-oracle gains tolerate imperfect timing and survive beyond reused excerpts before designing or claiming a deployable trigger. It introduces no new detector or algorithm into the present experiment.

## Graphs and verification

![Mean transition error for every fixed delay](results/figures/transition_error_mean.png)

The mean curves pool 40 transitions descriptively. Shading marks offsets 0-99; dotted lines mark the actual scheduled sample d-1. The blue no-reset curve can overlap SLWE because its effect is at roundoff scale. [Representative transition](results/figures/transition_error_representative.png) and [all-delay PRIAE](results/figures/all_delay_PRIAE.png) figures are also available, with matching PDF files. The representative was fixed before evaluation; aligned numerical curves are retained in aligned_transition_errors.csv.

Independent verification passed for **280 estimator runs**, **4,080,000 output vectors**, **320 oracle skips** and **22,667 original skips**. Invalid vectors at tolerance 1e-10: **0**; no clipping/renormalization was applied. Minimum coordinate -1.9984014443252818e-15, maximum 1.000000000000002, largest sum error 3.664e-15; strict-bound roundoff excursions remain recorded in probability_validation.csv. Maximum independently recomputed IAE discrepancy: 0. Maximum weighted-skip discrepancy: 3.358e-15. Complete reset/event state and trajectories are retained. See README.md for reproduction and file descriptions.
