# HASC, CWRU and EEG: original skipping trigger

## Actual findings

**The HASC pattern recurs on both datasets:** the original trigger produces frequent repeated skips while increasing empirical-reference IAE. Skipping worsened every CWRU scenario and the EEG recording; aggregate transition IAE also increased on both. Its higher error is not explained by invalid probability vectors: none failed the declared tolerance. These conclusions concern the empirical marginal targets and representations evaluated here.

CWRU: -211.0431% pooled PRIAE, 0/28 sequences improved; EEG: -68.1363% pooled PRIAE, 0/1 sequences improved. Read PRIAE's sign as the direction of the observed empirical-reference error change. The same original algorithm and frozen lambda=.99, w=10, theta=.025 were used throughout. HASC clean results are read from the existing frozen experiment, not rerun or overwritten; its noisy campaign is contextual and not mixed with these uncorrupted inputs.

| Dataset | Method | Mean TV/observation | Pooled PRIAE (%) | Mean sequence PRIAE (%) | Mean transition IAE | Skips/1,000 |
| --- | --- | --- | --- | --- | --- | --- |
| cwru | slwe | 0.0840 | 0.0000 | 0.0000 | 32.0031 | 0.0000 |
| cwru | skipping | 0.2612 | -211.0431 | -216.7774 | 40.4292 | 55.5564 |
| eeg | slwe | 0.2807 | 0.0000 | 0.0000 | 35.6689 | 0.0000 |
| eeg | skipping | 0.4720 | -68.1363 | -68.1363 | 59.7375 | 35.7810 |
| hasc_clean | slwe | 0.0880 | 0.0000 | 0.0000 | 28.8304 | 0.0000 |
| hasc_clean | skipping | 0.3124 | -254.8529 | -253.0217 | 33.8528 | 59.2843 |

Mean TV/observation normalizes sequence length. Pooled PRIAE is computed after summing IAEs; mean sequence PRIAE averages each sequence's relative reduction, so these columns need not agree. CWRU has 28 overlapping scenarios built from 20 excerpts; EEG has one recording; HASC has 18 sequences from seven subjects. No row is a set of independent repetitions. Summing CWRU is exposure over the prescribed scenarios, not unique data volume.

The existing HASC result was negative in all 18 clean sequences (mean sequence PRIAE -253.0217%, 12,648 skips). Whether the same practical failure recurs is judged by the new IAE sign together with the following trigger evidence, not simply by the presence of any skip.

| Dataset | Skips | Skips/1,000 | Outside windows (%) | Window coverage (%) | Inside/1,000 | Outside/1,000 | Median gap | Gaps=10 (%) | Gaps<=100 (%) |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| cwru | 22667 | 55.5564 | 98.8971 | 0.9804 | 62.5000 | 55.4876 | 12.0000 | 41.3578 | 99.4390 |
| eeg | 536 | 35.7810 | 88.6194 | 13.4513 | 30.2730 | 36.6371 | 10.0000 | 50.2804 | 94.9533 |
| hasc_clean | 12648 | 59.2843 | 91.9118 | 9.1401 | 52.4615 | 59.9706 | 10.0000 | 76.5004 | 99.3983 |

The trigger frequently fires away from the designated transition windows whenever the outside-window rate is large. Rates account for window exposure; percentages alone cannot establish false alarms. Short annotation windows and genuine within-regime changes limit interpretation. Consecutive gaps at 10 show repeated firing at the earliest legal opportunity after history clearing. Gaps <=100 are a common descriptive scale, not an additional trigger condition. The per-regime CSV also counts events after the first 100 samples of each regime, excluding initial adaptation and annotated onsets.

Transition IAE is a marginal-probability tracking metric, not eye classification accuracy or EMC mode-discovery ARI. CWRU windows are exactly 100 symbols after artificial joins; EEG includes shorter windows, and HASC full-rate updates have different physical duration. Consult per_transition.csv for every window length, delay, and pre/post rate. These differences preclude treating mean transition IAE as a dataset difficulty ranking.

## Measured temporal structure and alphabet size

| Dataset | Observed K | Effective K | Lag-1 equality | Adjusted equality | Lag-10 equality | Lag-1 MI/H | Run length p95 |
| --- | --- | --- | --- | --- | --- | --- | --- |
| cwru | 20.5000 | 10.5418 | 0.2352 | 0.0248 | 0.2310 | 0.2303 | 3.6500 |
| eeg | 6.0000 | 3.3169 | 0.9289 | 0.8884 | 0.7649 | 0.7621 | 56.7500 |
| hasc_clean | 5.4444 | 3.7886 | 0.8583 | 0.7810 | 0.5416 | 0.5897 | 21.0889 |

CWRU values are equal-weight means over **20 unique recordings**, not 68 reused regimes; HASC values are equal-weight means over 18 clean sequences; EEG is one stream. Equality and lag-one mutual information use within-annotation pairs and exclude HASC's unannotated gaps. Effective K = 2^(marginal entropy in bits). Adjusted equality = (observed lag-one equality - independence equality)/(1 - independence equality), with the null from the two pair marginals. MI/H is descriptive and its finite-sample bias differs with alphabet and length; high dependence can occur even with low equality, such as deterministic alternation.

K is 27 for CWRU, 8 for EEG and 4-10 for HASC. EEG occupies only five fitted states plus the edge-alias coordinate; nominal K and occupied/effective K differ. Full per-recording/sequence lag-1,2,5,10,25,100 values, entropy, mutual information and run lengths are in results/dependence.csv. Marginal concentration changes the chance of repeated symbols, so raw equality alone does not isolate dependence.

The measured ordering does not support a simple monotonic explanation by persistence or alphabet size. CWRU has much lower lag-one equality than HASC, yet a similar skip rate (55.56 versus 59.28 per 1,000) and higher error in all scenarios. Long identical-symbol runs are therefore not necessary for this observed failure. EEG has the highest lag-one equality but the lowest overall skip rate (35.78 per 1,000); half of its consecutive skip gaps still equal the minimum 10. A 27-category alphabet did not remove the problem, and these three datasets do not isolate a causal effect of alphabet size.

## Mechanistic interpretation and hypotheses

The unchanged skip at an event is the normalized exponentially weighted histogram of the m observations since the previous reference. This identity was independently verified on every event. When m is short, it replaces a roughly 100-observation retention scale with a short-interval estimate, which can have higher empirical-reference error. At w=10 the displacement statistic spans nine updates. Clearing history prevents a jump itself from being re-used as change evidence, but it does not prevent another trigger ten observations later.

**Hypotheses, not causal findings:** long runs and centered microstate smoothing can produce large short-window estimator movements even inside one eye/activity annotation. Oscillatory CWRU categories may spread mass among 27 coordinates, reducing the maximum coordinate displacement for a given total movement; dependence can also be strong without long identical runs. Nominal/occupied alphabet size, marginal imbalance, raw noise/outliers and estimator state all influence the uncalibrated absolute threshold. The dependence measurements describe these differences but do not isolate their causal effects. No shuffling, synthetic controls, preprocessing alternatives, threshold tuning or alphabet sweep was introduced.

The datasets' reference definitions also differ in plausibility: fixed CWRU recording identity supports a local empirical regime target, whereas an EEG eye annotation need not imply a stable microstate marginal distribution. Artificial CWRU joins provide exact boundaries; EEG labels and smoothing can blur the relationship between eye changes and microstate changes. Transductive encoding and references estimated from the same data limit external validity in all three campaigns. These measured results test the requested original trigger on these representations; they do not establish a universal ranking or validate a revised trigger.

## Reproducibility

All 58 new estimator runs passed independent recurrence, trigger/reset, weighted-skip and simplex checks; no estimated vector was clipped or projected. Complete config/source/data hashes, CSVs and trajectories are retained. See [DATASET_PREPARATION.md](DATASET_PREPARATION.md) and [results/independent_verification.json](results/independent_verification.json). The research paper and previous experiments were preserved.
