# Source audit and decisions made before evaluation

## Primary sources

- Local `test/systematic_tests/hasc/main/generator.py`, `runner.py`, `analyzer.py`, and both batch configurations; preliminary clustering scripts were also inspected.
- [PeARL paper, Section 5.2.1, pp. 7-9](https://openaccess.marmara.edu.tr/server/api/core/bitstreams/6044d5d8-1430-4875-b351-a999d178ce5a/content): Coskun and Tumer, *Learning under concept drift and non-stationary noise: Introduction of the concept of persistence*, Engineering Applications of Artificial Intelligence 123 (2023), 106363.
- Local `../../../.research/slwe_alm_paper.txt`, Section 5.3.1 and Table 3 (published 2022 paper). This is a different HASC preprocessing protocol from PeARL.
- Existing `experiments/four_method/config.json`, `FROZEN_CONFIGURATION.md`, and estimator/validation implementations. HY interpretation: `experiments/hammer_yazidi/SOURCE_NOTES.md`.

## Repository behavior

The generator loads timestamp,x,y,z via NumPy genfromtxt. Decimation by 3, FIR decimation and unit-vector normalization appear only as commented alternatives. Active processing uses every raw vector. Timestamp rounding to 3 decimals is used only for label matching. Labels are nearest-sample half-open ranges.

BKMeans is fit once per clean sequence with the configured category count, m=4 and random_state=0. Clean and noisy vectors are predicted using that same fitted model. Counts differ by sequence. The fixed-noise config supplies r=4..10; HASC1004 and HASC1005 have r=6. The changing-noise config instead uses r=16 for those two files. We select the fixed-noise configuration for BOTH clean and stationary-noise evaluation, without optimizing any category counts.

Each annotated segment has its own clean categorical frequency vector, including zero-frequency categories. Reappearances of the same activity are NOT pooled. The analyzer expands these vectors across their annotated indices, aligns category columns and scores post-observation estimates. It uses component/time MAE, whereas this task requires the existing synthetic total-variation IAE implementation. At uncovered label positions, its reference remains zero; we exclude those positions from scoring while processing the complete stream. There is one same-activity label boundary: it remains a segment boundary but is not counted as an activity change.

The command-line generator cannot safely be imported: it expects arguments, creates directories and removes old experiment files. `source_adapter.py` executes only its unchanged loading, index mapping, clustering and fixed-noise blocks. Its compiled source and the entire source file are hashed in the freeze. No PeARL estimator is instantiated. NumPy bincount implements the same normalized frequencies as the original pandas value_counts, checked independently in validation.

## Papers versus executable code

The PeARL paper describes clean-fitted BKMeans discretization and additive continuous noise, consistent with the active pipeline. Its changing-noise table uses r=16 for HASC1004/1005 and averages 50 runs; it is not the selected fixed-noise protocol. The older SLWE-ALM paper describes factor-3 downsampling, unit-norm vectors and Ward hierarchical clustering. Those operations are not enabled here. Results must not be presented as a reproduction of that paper's numerical table.

The PeARL text describes corruption probability; code selects exactly ceil(N*omega) distinct indices without replacement. We preserve code. For each selected measurement and each axis d, add an independent Uniform(min(X_clean[:,d]), max(X_clean[:,d])) draw. This is additive, not replacement, Gaussian noise, or categorical flips. It is not generally zero-mean; its magnitude depends on the clean sequence's axis extrema. The noisy assignment can remain unchanged. Report both continuous corruption and categorical change rates.

## Frozen choices and scope

- Preserve SLWE lambda=.99; skipping lambda=.99, theta=.025, w=10; all six frozen ALM settings; HY lambda=.99, alpha=.001, D=10, first-observation initialization and effective_sample_mean variance interpretation. Generalize only uniform initialization to 1/r and HY's existing chi-square degrees of freedom to r-1. No mathematical incompatibility requires changing skipping parameters: its attainable statistic bound 1-.99^9 exceeds .025 independently of r.
- Fit the clean representation once per sequence, share it across both scenarios and all four methods. BKMeans 1.3 is pinned because it fixes deterministic-seed and predict/labels consistency defects; historical dependency versions were not pinned by PeARL. This is a reproducibility adaptation, not byte-identical historical clustering. Save centroids and assignments. [BKMeans release notes](https://pypi.org/project/bkmeans/).
- Use the stationary additive-noise mechanism at omega=.20 (on the repository's .05 grid, also the synthetic benchmark's nominal rate), one realization per sequence. Use the first run seed generated by the repository master seed 1123 and its continuous RNG across sorted sequences. Omitting the original grid's other levels changes RNG consumption; exact historical noise samples are not claimed. This is a scoped noisy evaluation, not the original 21-level, 20-repetition sweep or 50-run nonstationary experiment. No noise setting is selected from results.
- All 18 continuous sequences are separate estimator runs, with resets only at sequence boundaries. No use of the 540 isolated activity recordings.
- Transition windows start at a new activity's mapped start and end at min(start+100, next actual activity transition, sequence end, current labeled activity-run end). The 100-observation window is approximately one second at full rate. It measures early adaptation, not convergence over an entire activity. Retain full post-transition regime IAE as a separate field.
- Do not derive transition times by comparing reference probability rows: a same-activity annotation split is not an activity transition, and equal frequency vectors do not invalidate an annotated change. One 3-sample annotation gap is retained; the following transition is placed at the next annotated start and flagged as gap-adjacent.
- Representative: first sequence in sorted path order (HASC1001); focused transition: first actual activity change in that sequence. No performance-based selection.
- Sequence statistics use sample SD (ddof=1), median and linear-interpolation IQR. Transition statistics pool actual transitions descriptively. Also report the per-sequence mean transition IAE distribution and subject-level aggregates. Sequences from one person and transitions from one sequence are clustered observations, not independent samples for significance tests. No p-values or superiority conclusions.

## Limitations and unverified details

Dataset IDs/structure match the sample subset, but no upstream archive checksums were provided; original corpus page was unavailable. Original dependency versions, historical cluster exemplars and complete historical random states are absent. Clustering is offline and uses the entire clean sequence (including future vectors), as in PeARL. This is an offline representation benchmark of causal estimators, not fully online deployment. References use the same clean observations being evaluated and assume stationarity within each activity; they are empirical reference distributions, not known generating distributions. Estimators themselves receive no labels, references or future observations. HY's post-jump variance remains the documented approximation. Different r, recording lengths, device characteristics and temporal dependence constrain cross-sequence interpretation. Primary IAE is a sample sum, not an integral weighted by elapsed seconds.
