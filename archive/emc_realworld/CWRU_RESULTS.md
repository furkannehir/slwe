# CWRU: original SLWE + Skipping evaluation

Skipping increased aggregate empirical-reference IAE: pooled PRIAE **-211.0431%**. It had lower full-sequence IAE in **0/28** sequences and lower transition-window IAE in **8/40** annotated transitions. These are descriptive comparisons with fixed parameters, not significance tests.

| Method | Total IAE | Mean IAE/sequence | Mean TV/observation | Pooled PRIAE (%) | Mean transition IAE | Skips | Skips/1,000 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 34261.0498 | 1223.6089 | 0.0840 | 0.0000 | 32.0031 | 0 | 0.0000 |
| skipping | 106566.6212 | 3805.9508 | 0.2612 | -211.0431 | 40.4292 | 22667 | 55.5564 |

IAE = sum_t 0.5 * sum_i |p_empirical,i(t) - p_estimate,i(t)|, using post-observation estimates. PRIAE = 100 * (IAE_SLWE - IAE_skipping) / IAE_SLWE; negative values mean higher error. Transition IAE uses at most 100 observations after an annotated change, truncated at the next change or stream end. The 100 observations are category updates, not a common duration across datasets.

Both algorithms use lambda = 0.99. Skipping uses w = 10, theta = 0.025, an empty initial history and uniform 1/K initialization. The original repository implementations are imported unchanged. Its statistic compares the oldest and newest of w post-update snapshots (w-1 updates); a skip clears this history. The interval m counts all observations since the last skip/reference. Neither labels nor empirical reference distributions enter either estimator.

## Trigger behavior

There were **22,667 skips**, or **55.5564 per 1,000 observations**. **22,417 (98.90%)** fell outside post-transition windows; those windows cover **0.98%** of the stream. Inside-window rate: **62.500/1,000**; outside-window rate: **55.488/1,000**. Outside-window events are not automatically false positives: the annotations need not mark every distribution change.

Among 22,639 consecutive skip pairs within a sequence, **9,363 (41.36%)** had the minimum possible separation of 10 observations; **22,512 (99.44%)** were at most 100 observations apart. Median gap: **12 observations**. The 100-observation repetition threshold is descriptive, fixed before evaluation, and is not a detector parameter.

At least one skip occurred inside 40/40 bounded post-transition windows. First subsequent skip was absent before the next transition/end in 0/40 cases. The saved per-transition CSV includes the first-skip delay and both 100-observation pre/post rates. A first skip after an annotation is temporal association, not proof of a correct detection. Windows are truncated at short regimes.

## Probability validity and reproducibility

Invalid output vectors at tolerance 1e-10: **0**. Strict-bound roundoff excursions occurred in **271,139** vectors. Minimum coordinate: -1.9984014443252818e-15; maximum coordinate: 1.000000000000002; largest sum error: 3.664e-15. No clipping, renormalization or invalid-vector repair was applied. All skip predictions and saved trajectories passed the ordinary-update and direct weighted-observation oracles, and every trigger/reset was independently reconstructed.

Per-sequence/segment errors, trigger events, before/after windows and complete trajectories are in [results/](results/). See [DATASET_PREPARATION.md](DATASET_PREPARATION.md) for original preprocessing and [CROSS_DATASET_COMPARISON.md](CROSS_DATASET_COMPARISON.md) for interpretation.

## Dataset and limits

All 20 required official recordings were available. The saved 27-category BKMeans model was reused without refitting. Each regime is the first 12,000 original drive-end samples, mapped in consecutive non-overlapping pairs to 6,000 symbols. All 28 upstream scenarios retain their condition order and artificial boundaries at 6,000 (and 12,000) symbols: 16 two-regime and 12 three-regime streams, 408,000 total algorithm observations and 40 transitions. These concatenate separate recordings; they are not measured physical fault onsets. Each scenario starts fresh.

The same recording excerpts recur in several scenarios, so pooled observations and 40 transitions are not independent replications. Full-scenario and per-regime CSVs expose this reuse. The empirical reference is a separate frequency vector for each artificial regime. Alphabet size 27 is fixed even when a recording visits fewer categories. No generating distribution is known; reference error can reflect ordinary sampling variation and within-recording nonstationarity.
