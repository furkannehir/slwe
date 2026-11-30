# Held-out trigger comparison

Frozen statistical method: **conditional_innovation_a0.0001**; configuration `{'name': 'conditional_innovation_a0.0001', 'strategy': 'normalized_statistical', 'variant': 'conditional_innovation', 'alpha': 0.0001, 'probability_window': 200, 'pseudocount': 0.5, 'bernoulli_floor': 1e-06, 'absolute_variance_floor': 1e-30}`.
None of the eight development candidates passed all predeclared guardrails. This is the deterministic failed-guardrail fallback, evaluated for evidence rather than promoted as a successful method.
Evaluated exactly once on person104-person107: 11 sequences and 4 subjects, clean and saved PeARL-style noisy observations. Subjects were disjoint from new-trigger development. Prior original-method outcomes and Stage 1 diagnosis covered all subjects, so this is exploratory held-out evidence, not untouched confirmatory testing.

## Measured HASC results

| Scenario | Method | Mean sequence IAE | Mean sequence transition IAE | Events/1,000 | Mean sequence PRIAE (%) |
|---|---|---:|---:|---:|---:|
| clean | SLWE | 978.8549 | 310.6939 | 0.000 | 0.000 |
| clean | Original skipping | 3409.1846 | 355.8334 | 55.447 | -246.082 |
| clean | conditional_innovation_a0.0001 | 2731.5999 | 369.1472 | 26.750 | -172.278 |
| noisy | SLWE | 1825.3507 | 319.3893 | 0.000 | 0.000 |
| noisy | Original skipping | 3718.9302 | 357.0823 | 61.519 | -103.603 |
| noisy | conditional_innovation_a0.0001 | 3060.8796 | 361.0901 | 21.766 | -67.224 |

Full and transition IAE in this table are per-sequence means; transition IAE is the sum across that sequence's bounded windows. PRIAE in the table is a mean of sequence ratios. The subject-balanced comparisons below are the basis for consistency claims; do not interpret sequences or transitions as independent people.

| Scenario | Subject | Full IAE ratio to SLWE | Transition IAE ratio to SLWE | Improvement over original (%) | Events/1,000 | Missed / transitions |
|---|---|---:|---:|---:|---:|---:|
| clean | person104 | 3.0166 | 1.1703 | 17.227 | 28.269 | 6/22 |
| clean | person105 | 3.0080 | 1.2167 | 15.535 | 31.947 | 5/33 |
| clean | person106 | 2.6160 | 1.2235 | 24.863 | 23.632 | 7/33 |
| clean | person107 | 2.5530 | 1.1379 | 22.197 | 23.664 | 8/33 |
| noisy | person104 | 1.7999 | 1.1136 | 15.705 | 23.360 | 0/22 |
| noisy | person105 | 1.8776 | 1.2071 | 11.731 | 27.564 | 0/33 |
| noisy | person106 | 1.5636 | 1.1407 | 22.361 | 18.040 | 0/33 |
| noisy | person107 | 1.4900 | 1.0539 | 21.581 | 18.640 | 1/33 |

Subject-level paired raw differences, normalized differences and event statistics are in heldout/per_subject.csv. subject_uncertainty.csv supplies sample SD, IQR and a 10,000-resample paired subject bootstrap percentile range (fixed bootstrap seed 95137). Four subjects give very coarse descriptive uncertainty; these ranges are not a reliable population guarantee and no significance claim is made.

## Answers to the research questions

1. **Why frequent original triggering?** The old absolute threshold is only 28.91% of the h=9 displacement bound. Roughly 90-92% of events follow another within 20 observations. Sensor category repetition strongly exceeds IID expectations, and short-history jumps have a positive mean immediate error increment. This supports within-activity fluctuation triggering plus high-variance extrapolation; it does not label every outside-window event a false alarm.
2. **Alphabet size?** Original sequence-level Spearman correlations of r with event rate were 0.672 clean and 0.551 noisy. This is measurable association, confounded by subject/device/cluster choice, not a demonstrated causal r effect. Synthetic higher-r tests below give a controlled complement.
3-6, 8-9. **Clean measurement:** event count decreased by 51.76% relative to original skipping. Subject-mean PRIAE versus SLWE is -179.839%; subject-mean IAE improvement over original skipping is 19.955%. Lower full IAE than SLWE in 0/4 subjects and lower transition IAE in 0/4; lower full IAE than original skipping in 4/4. There were 3001 outside-window events and 26/121 transitions without a subsequent skip before regime end. See saved event delays for suppression versus responsiveness. Reduced events alone are not evidence of improved estimation.
3-6, 8-9. **Noisy measurement:** event count decreased by 64.62% relative to original skipping. Subject-mean PRIAE versus SLWE is -68.277%; subject-mean IAE improvement over original skipping is 17.844%. Lower full IAE than SLWE in 0/4 subjects and lower transition IAE in 0/4; lower full IAE than original skipping in 4/4. There were 2450 outside-window events and 1/121 transitions without a subsequent skip before regime end. See saved event delays for suppression versus responsiveness. Reduced events alone are not evidence of improved estimation.
7. **Synthetic acceleration tradeoff:** normalization retains some acceleration but reduces the original small-alphabet benefit. For r=3 clean streams, mean IAE was 175.42 for SLWE, 76.31 for original Skipping and 95.98 for normalized Skipping; mean PRIAE was 56.45% original versus 45.25% normalized. Normalized transition IAE exceeded original Skipping in every tested synthetic scenario. r=3 uses the original probabilities/durations exactly; higher r use a fixed 10% tail mass, common within each matched comparison. Known generating probabilities are used only for scoring.
10. **Adaptive threshold needed?** A separate proposal was motivated by DEVELOPMENT results before held-out evaluation: {'made_at_utc': '2026-10-09T11:53:47.456516+00:00', 'based_on': 'development only, before heldout freeze', 'proposal_needed': True, 'outside_events_per_1000_total_samples': 28.65619798827701, 'transition_ratio': 1.238833622067568, 'missed_fraction': 0.16969696969696968, 'predefined_rule': 'outside events/1000 >5 OR transition ratio >1.10 OR missed fraction >.25; diagnostic motivation, not proof of false alarms'}. It is a future research proposal, not a proven fix. Nothing adaptive was fitted to held-out results.
11. **Theory limits:** stationary variance assumes ordinary IID SLWE with a constant p. Initialization and skips break the stationary state assumption. The corrected innovation removes previous-state dependence algebraically but estimated p, pseudocount bias, rare categories, h=9, overlapping windows, stopping/eligibility selection and autocorrelated observations still prevent a normal-tail false-alarm guarantee. Stationary IID empirical event rates and per-run event probabilities are reported separately in STATIONARY_CALIBRATION.md.
12. **Publication evidence:** a new untouched cohort, more independent subjects, repeated accelerometer-noise draws, a development-fitted common representation, additional stationary/autocorrelated controls, threshold sensitivity and equal-time-horizon sequential calibration are needed. The present noise result uses one realization at the previously frozen .20 continuous corruption rate, with clean empirical reference distributions retained. Multiple comparisons on development and prior baseline inspection limit confirmation.

## Fresh synthetic regression

| r | Scenario | Method | Mean IAE | SD IAE | Mean transition IAE | Mean PRIAE (%) | Mean skips | Lower IAE than SLWE / 30 |
|---|---|---|---:|---:|---:|---:|---:|---:|
| 3 | clean | SLWE | 175.4175 | 9.0806 | 84.4288 | 0.000 | 0.00 | 0 |
| 3 | clean | Original skipping | 76.3094 | 9.6565 | 32.3068 | 56.446 | 21.13 | 30 |
| 3 | clean | conditional_innovation_a0.0001 | 95.9788 | 12.2967 | 37.7889 | 45.252 | 10.27 | 30 |
| 3 | noisy | SLWE | 237.4551 | 13.1559 | 83.0377 | 0.000 | 0.00 | 0 |
| 3 | noisy | Original skipping | 157.9568 | 17.2126 | 42.4101 | 33.614 | 38.87 | 30 |
| 3 | noisy | conditional_innovation_a0.0001 | 188.1694 | 35.7362 | 60.2179 | 21.078 | 4.27 | 28 |
| 4 | clean | SLWE | 168.5969 | 9.1368 | 77.9319 | 0.000 | 0.00 | 0 |
| 4 | clean | Original skipping | 107.1318 | 10.9161 | 36.0204 | 36.385 | 31.20 | 30 |
| 4 | clean | conditional_innovation_a0.0001 | 103.1573 | 12.2779 | 42.1248 | 38.715 | 9.57 | 30 |
| 4 | noisy | SLWE | 223.1672 | 14.1273 | 77.4983 | 0.000 | 0.00 | 0 |
| 4 | noisy | Original skipping | 165.1442 | 15.8282 | 43.1201 | 26.006 | 41.90 | 30 |
| 4 | noisy | conditional_innovation_a0.0001 | 175.7879 | 29.0129 | 56.2988 | 21.520 | 5.00 | 30 |
| 8 | clean | SLWE | 189.6891 | 8.8735 | 80.3641 | 0.000 | 0.00 | 0 |
| 8 | clean | Original skipping | 130.7809 | 13.4060 | 42.4917 | 31.029 | 29.43 | 30 |
| 8 | clean | conditional_innovation_a0.0001 | 128.1743 | 13.9505 | 47.3826 | 32.367 | 14.27 | 30 |
| 8 | noisy | SLWE | 258.4447 | 11.5448 | 85.6727 | 0.000 | 0.00 | 0 |
| 8 | noisy | Original skipping | 210.1479 | 16.3834 | 55.1510 | 18.686 | 39.90 | 30 |
| 8 | noisy | conditional_innovation_a0.0001 | 199.0602 | 23.3307 | 61.2624 | 23.016 | 10.83 | 29 |
| 16 | clean | SLWE | 208.7281 | 8.2299 | 82.7807 | 0.000 | 0.00 | 0 |
| 16 | clean | Original skipping | 147.7468 | 12.5553 | 45.8247 | 29.187 | 29.37 | 30 |
| 16 | clean | conditional_innovation_a0.0001 | 160.9439 | 19.2337 | 50.8280 | 22.849 | 27.30 | 30 |
| 16 | noisy | SLWE | 284.7428 | 10.9145 | 90.5519 | 0.000 | 0.00 | 0 |
| 16 | noisy | Original skipping | 236.3165 | 14.4732 | 61.3086 | 16.991 | 36.93 | 30 |
| 16 | noisy | conditional_innovation_a0.0001 | 238.1570 | 15.3875 | 66.0220 | 16.342 | 23.60 | 30 |

### Selected-alpha stationary null (post-freeze, no tuning)

New seeds 8100-8109, 5,000 observations per run. These test the finally selected alpha after freeze, independently of the earlier .01/.001 calibration. They cannot change the selected configuration. Rates are descriptive, including overlapping windows and reset eligibility.

| r | Distribution | Nominal alpha | Events/1,000 | Events/eligible | Post-burn-in events/eligible | Runs with any event |
|---|---|---:|---:|---:|---:|---:|
| 3 | uniform | 0.0001 | 0.1400 | 0.000140 | 0.000100 | 5/10 |
| 3 | dominant | 0.0001 | 2.1600 | 0.002207 | 0.002244 | 10/10 |
| 3 | rare | 0.0001 | 0.8600 | 0.000868 | 0.000882 | 10/10 |
| 8 | uniform | 0.0001 | 2.5600 | 0.002625 | 0.002610 | 10/10 |
| 8 | dominant | 0.0001 | 11.4200 | 0.012754 | 0.012707 | 10/10 |
| 8 | rare | 0.0001 | 0.9600 | 0.000970 | 0.000907 | 10/10 |
| 16 | uniform | 0.0001 | 9.9200 | 0.010912 | 0.010686 | 10/10 |
| 16 | dominant | 0.0001 | 27.9600 | 0.037443 | 0.037560 | 10/10 |
| 16 | rare | 0.0001 | 1.2200 | 0.001236 | 0.000984 | 10/10 |

Synthetic noise uses the repository multinomial generator's categorical corruption, as in the previous synthetic benchmark. This is separate from HASC continuous accelerometer corruption; it was not substituted for HASC noise.

## Validation, provenance and interpretation

Independent artifact verification passed: 12 unit tests, all 926 development/held-out/synthetic trial IAEs reproduced with zero discrepancy, and 111,298 skip events checked against the weighted-observation oracle (maximum coordinate error 4.00e-15). Source/environment freezes and protected previous artifacts were verified unchanged. Verification reads saved trajectories; it does not repeat held-out estimator execution.

Every run validates consumed observations, post-update alignment, raw simplex diagnostics, the original ordinary-update recurrence and weighted-observation skip oracle. The entire original extrapolation/reset block is compiled unchanged; only its decision predicate is delegated. A fixed_absolute equivalence test checks the full original trajectories/events; forced-equal decisions check both strategies from identical states. The original baseline implementations, previous outputs and dataset are hash-protected and unchanged.
No candidate was replaced after held-out evaluation. frozen_manifest.json records source hashes, environment, split and parameters; heldout_started.json and completion.json record the single execution. This study changes the trigger only. It does not rewrite the manuscript or claim universal superiority.
The proposed strict representation protocol and online threshold investigation are separate future designs in ADAPTIVE_THRESHOLD_PROPOSAL.md. The current full-clean-sequence clustering uses future unlabeled evaluation vectors. Estimators and trigger probability estimates use no future observations, activity labels or reference vectors.
Artifacts include heldout/per_sequence.csv, per_subject.csv, per_transition.csv, subject_uncertainty.csv, validation.json, raw runs and figures. First-skip delays are censored at the next annotated activity change/labeled regime end; absent events are not filled with arbitrary numeric delays. Conventional SLWE has no skip events, so its event-delay fields are not detection-quality metrics.
