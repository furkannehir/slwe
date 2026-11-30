# EMC datasets: preparation and reproducibility

Completed Phases 2 and 3 on 2026-11-06. [EMC_INVESTIGATION.md](EMC_INVESTIGATION.md) is preserved as the Phase 1 record. All new artifacts live in this directory; existing experiments and research-paper files were not edited.

## Sources and acquisition

EMC **main**, commit `c9f3f95597fe27898a68c245884816f79d1495c4`: [repository](https://github.com/coskunkut/emc/tree/c9f3f95597fe27898a68c245884816f79d1495c4). The scripts and saved model are retained byte-for-byte in [upstream/snapshot/](upstream/snapshot/), with original paths and SHA-256 hashes in [upstream_manifest.json](upstream_manifest.json). The initial Windows checkout failed because upstream filenames contain colons. Snapshot filenames replace colons with underscores; file contents are unchanged. acquire.py uses Git objects, so no source-code checkout repair or model conversion is needed.

CWRU: [official index](https://engineering.case.edu/bearingdatacenter/download-data-file), [normal recordings](https://engineering.case.edu/bearingdatacenter/normal-baseline-data), [12k drive-end fault recordings](https://engineering.case.edu/bearingdatacenter/12k-drive-end-bearing-fault-data). Downloaded 97-100, 105-108, 169-172, 209-212, 3001-3004, using each official `https://engineering.case.edu/sites/default/files/<id>.mat` link. All **20/20** succeeded; no files are missing and no alternate datasets were used. The download manifest records exact URLs, sizes and SHA-256 hashes. Raw files are unchanged in raw/cwru/.

EEG: [UCI EEG Eye State](https://archive.ics.uci.edu/dataset/264/eeg+eye+state), Roesler (2013), DOI [10.24432/C57G7J](https://doi.org/10.24432/C57G7J), CC BY 4.0. Downloaded the original archive and extracted `EEG Eye State.arff` without alteration. ARFF SHA-256: `e6eccba033d8ce56d38d2f0cca2087356705425a5a2ddbb1012ef3b892bd5a4b`. There are 14,980 rows, 14 EEG channels and a binary eye label. All chronological indices and labels are retained.

## Exact CWRU processing

Imported main's unchanged load_cwru_data, get_cwru_sample_key and grouped_decompose; redirected only the local dataset root. Read drive-end keys X097_DE_time, etc.; 3001-3004 correctly contain X056_DE_time through X059_DE_time. Every file has at least 12,000 finite selected samples. Full key inventories, lengths and RPM fields are in prepared/cwru/manifest.json.

Take the first 12,000 samples per condition, concatenate in each of main's **28 literal sample_cnd_seqs**, group into non-overlapping pairs, and call the shipped BKMeans.predict. No scaling, filtering, resampling, shuffling or alternate features. Test-time primitive length 2 differs from the stride-one windows used originally to train the model. Boundaries 12,000/24,000 raw samples become 6,000/12,000 symbols exactly. Pair ordering and all category predictions were checked against an independent nearest-centroid calculation. All regimes have 6,000 symbols; total exposure over repeated scenarios is 408,000 symbols (120,000 unique recording symbols).

The saved model SHA-256 is `50d06803ea7dd0aca1e8238b37af1b1f98a83134d8d1cb78c6b98360168e4e83`. It has 27 two-dimensional centers and m=27, while the committed build script specifies m=30. It was **reused, not refitted**, preserving the model used by main's test script. Contrary to the Phase 1 compatibility concern, unmodified loading and prediction worked under NumPy 1.26.4 despite the pickle's numpy._core references. No compatibility mapping was needed. Its historical training environment remains unverifiable, since the pickle lacks scikit-learn version metadata.

EMC's plotting code uses a 12,000-samples/s scale for every excerpt; we reproduce its sample selection without adding any resampling. The selected MAT variables do not certify a per-file sampling frequency. All comparisons use observation indices; the interpretation of every normal excerpt as exactly one physical second is not independently verified.

## Exact EEG processing and -1 policy

Executed main's exps/eeg/preprocess.py **verbatim via runpy**, redirecting only its input/output roots. Channel names and order come from the original ARFF. Raw numeric values are wrapped in MNE RawArray(sfreq=128, ch_types='eeg'); there is no voltage conversion, filtering, re-referencing, artifact removal, GFP-peak selection or chronological rearrangement. ModKMeans(n_clusters=8, random_state=42) fits the entire recording with n_jobs=8, n_init=100, max_iter=300, tol=1e-6. predict(factor=10) uses half_window_size=1, tol=1e-5, min_segment_length=0 and reject_edges=True.

The centered smoothing has offline future-sample access. The whole-recording map fit is transductive. Neither was replaced with a causal alternative. Original output data.pkl, fitted model, cluster maps, raw microstates, effective algorithm symbols, original indices, sample times and all eye annotations are retained in prepared/eeg/.

Raw -1 is retained at **25 edge observations**: first 13 and last 12. To reproduce EMC's symbols_are_indices=True behavior with an eight-category estimator, the explicit input-coordinate adapter maps -1 to 7. No sample is dropped and there is no ninth category. This is an encoding compatibility choice with EMC's existing NumPy indexing, not a claim that rejected edges belong to fitted state 7. A score-only sensitivity excludes those 25 raw -1 samples and recalculates segment references from accepted assignments; it never changes estimator inputs or trajectories.

Only five actual microstates (0,1,2,5,6) are occupied after the exact smoothing. Effective coordinate 7 contains only the 25 rejected edges; categories 3 and 4 remain unobserved. All eight fitted maps are retained. No reassignment was introduced to force all eight categories to appear. There are **23 annotated eye transitions**, at original chronological indices in prepared/eeg/manifest.json.

The upstream README claims the microstate sequence is shipped, but data.pkl is absent from main. Byte identity to the authors' sequence cannot be established. A second complete local run of the same pinned script reproduced every microstate and eye label; maximum center difference 0. Input extremes (86.6667 to 715897) were retained. The large GEV (0.997485) is not evidence of valid physiological classes or eye-state accuracy.

## Environment and evaluation freeze

Dedicated .venv: Python 3.12.10 on Windows. Principal numeric/preprocessing dependencies match main's environment: NumPy 1.26.4, SciPy 1.14.1, scikit-learn 1.5.2, BKMeans 1.3, pandas 2.2.2, MNE 1.8.0 and pycrostates 0.6.1. [requirements.txt](requirements.txt) pins principal packages; requirements-lock.txt records every installed package. OS, Python patch version, newer supporting packages and local BLAS scheduling differ from the authors' Linux conda environment. Native BLAS threads were limited to one while retaining the upstream eight fitting jobs. Local repeatability does not prove cross-platform or published-sequence identity.

Before either estimator was run on these datasets, config.json, scripts, original algorithm files, prior configurations/manifests, raw/prepared datasets and environment were frozen in frozen_manifest.json. Both hasc_realworld and four_method configs **and their frozen manifests** match lambda=.99, w=10, theta=.025. The older exploratory slwe_skipping default w=20 is not the selected frozen HASC setting.

Conventional SLWE and SLWESkipping are imported directly from pearl/estimator.py and pearl/skipping.py. The existing skipping formula, trigger threshold/comparison, post-update snapshot convention, history clearing, m counting, and SLWE equations are unchanged. Initialization is uniform 1/K with fixed category coordinates. Only offline evaluation code receives segment labels/references. No noise injection or parameter tuning was performed.

These frozen estimators track marginal category probabilities (order zero), as in the HASC experiment. EMC itself uses a second-order conditional tensor on CWRU and a first-order tensor on EEG; its tuned controller and mode-discovery ARI are not evaluated here. Reproducing EMC's input representation does not change the order or equations of our original algorithms.

Empirical targets are per contiguous annotated regime, not known generating probabilities and not pooled over recurring labels. Every scored target sums to one. The EEG primary uses all samples; suffix and rejected-edge-exclusion scores are separately labeled. Transition windows contain up to 100 observations and are truncated at the next annotation/end; CWRU has artificial transitions, EEG real annotated eye changes. No hypothesis tests treating repeated recordings/transitions as independent were used.

## Verification and outputs

Five protocol tests and the existing 14-test skipping suite validate alignment, edge exclusion, short windows, reference recurrence and original algorithm semantics. Independent saved-artifact verification passed for 29 sequences, 845,960 output vectors, 23,203 skips and 63 transition rows. Maximum metric recomputation discrepancy: 0; maximum direct weighted-skip discrepancy: 3.331e-15. Input/source/environment hashes passed before and after evaluation.

Reproduction commands and file descriptions: [README.md](README.md). Results: [CWRU_RESULTS.md](CWRU_RESULTS.md), [EEG_RESULTS.md](EEG_RESULTS.md), [CROSS_DATASET_COMPARISON.md](CROSS_DATASET_COMPARISON.md). This preserves the requested preprocessing; the documented issues are in the original pipeline or environment compatibility, not substituted methodology.
