# EEG Eye State: original SLWE + Skipping evaluation

Skipping increased aggregate empirical-reference IAE: pooled PRIAE **-68.1363%**. It had lower full-sequence IAE in **0/1** sequences and lower transition-window IAE in **2/23** annotated transitions. These are descriptive comparisons with fixed parameters, not significance tests.

| Method | Total IAE | Mean IAE/sequence | Mean TV/observation | Pooled PRIAE (%) | Mean transition IAE | Skips | Skips/1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 4205.1824 | 4205.1824 | 0.2807 | 0.0000 | 35.6689 | 0 | 0.0000 |
| skipping | 7070.4374 | 7070.4374 | 0.4720 | -68.1363 | 59.7375 | 536 | 35.7810 |

IAE = sum_t 0.5 * sum_i |p_empirical,i(t) - p_estimate,i(t)|, using post-observation estimates. PRIAE = 100 * (IAE_SLWE - IAE_skipping) / IAE_SLWE; negative values mean higher error. Transition IAE uses at most 100 observations after an annotated change, truncated at the next change or stream end. The 100 observations are category updates, not a common duration across datasets.

Both algorithms use lambda = 0.99. Skipping uses w = 10, theta = 0.025, an empty initial history and uniform 1/K initialization. The original repository implementations are imported unchanged. Its statistic compares the oldest and newest of w post-update snapshots (w-1 updates); a skip clears this history. The interval m counts all observations since the last skip/reference. Neither labels nor empirical reference distributions enter either estimator.

## Trigger behavior

There were **536 skips**, or **35.7810 per 1,000 observations**. **475 (88.62%)** fell outside post-transition windows; those windows cover **13.45%** of the stream. Inside-window rate: **30.273/1,000**; outside-window rate: **36.637/1,000**. Outside-window events are not automatically false positives: the annotations need not mark every distribution change.

Among 535 consecutive skip pairs within a sequence, **269 (50.28%)** had the minimum possible separation of 10 observations; **508 (94.95%)** were at most 100 observations apart. Median gap: **10 observations**. The 100-observation repetition threshold is descriptive, fixed before evaluation, and is not a detector parameter.

At least one skip occurred inside 20/23 bounded post-transition windows. First subsequent skip was absent before the next transition/end in 0/23 cases. The saved per-transition CSV includes the first-skip delay and both 100-observation pre/post rates. A first skip after an annotation is temporal association, not proof of a correct detection. Windows are truncated at short regimes.

## Probability validity and reproducibility

Invalid output vectors at tolerance 1e-10: **0**. Strict-bound roundoff excursions occurred in **10,125** vectors. Minimum coordinate: -1.4432899320127035e-15; maximum coordinate: 1.0000000000000018; largest sum error: 2.887e-15. No clipping, renormalization or invalid-vector repair was applied. All skip predictions and saved trajectories passed the ordinary-update and direct weighted-observation oracles, and every trigger/reset was independently reconstructed.

Per-sequence/segment errors, trigger events, before/after windows and complete trajectories are in [results/](results/). See [DATASET_PREPARATION.md](DATASET_PREPARATION.md) for original preprocessing and [CROSS_DATASET_COMPARISON.md](CROSS_DATASET_COMPARISON.md) for interpretation.

## Chronology, unlabeled edges and sensitivity

One chronological recording, 14,980 observations, 24 contiguous eye-state segments and 23 real eye-label transitions. Labels are 0=open, 1=closed. The exact upstream MNE 1.8.0 / pycrostates 0.6.1 script fitted eight maps to the whole recording (seed 42), then predicted with factor 10 and default edge rejection. Raw assignments visit only **five of the eight fitted microstates**: 0, 1, 2, 5 and 6; categories 3, 4 and 7 are unassigned before edge handling. This is the actual eight-map output, not an altered alphabet.

The 25 raw -1 assignments are indices 0-12 and 14,968-14,979. They remain -1 in raw artifacts. For the two algorithms, -1 maps explicitly to coordinate 7 to match EMC's direct NumPy indexing. This preserves all observations and eight coordinates; it does not turn -1 into an independently learned microstate. The primary references include that same effective assignment. The final eye-state segment has only 21 samples, including 12 raw -1 labels, so its reference is especially fragile.

Sensitivity scores keep the identical estimator trajectories: (1) exclude the 25 raw -1 samples from reference counts and scoring, retaining them as inputs; (2) score indices 3,000 onward, matching EMC's evaluation suffix, without restarting either estimator. Suffix references still use the full contiguous eye-state segment; this is not held-out reference estimation.

| Scoring scope | Scored N | Skipping IAE | PRIAE (%) | Transition IAE |
| --- | --- | --- | --- | --- |
| primary_all | 14980 | 7070.4374 | -68.1363 | 1373.9632 |
| exclude_unlabeled_scores | 14955 | 7047.2722 | -67.8888 | 1364.1474 |
| emc_suffix_3000 | 11980 | 5462.1692 | -64.8216 | 918.7602 |

The primary sequence is not an independent validation cohort. Microstate maps use all samples; smoothing is centered and uses neighboring future labels. Input values range from 86.6667 to 715897, retained without artifact correction as required by EMC. Eight fitted maps need not yield eight occupied categories after smoothing. These choices can affect persistence and the empirical-reference interpretation. Local regeneration reproduced every raw assignment and eye label exactly (maximum map difference 0); published sequence identity is uncheckable because upstream data.pkl is missing.
