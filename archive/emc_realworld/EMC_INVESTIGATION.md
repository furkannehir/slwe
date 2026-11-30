# EMC investigation (Phase 1)

Status: Phase 1 complete. No dataset has been downloaded and no PeARL estimator has been run. Phases 2 and 3 wait for review of this document.

Everything below distinguishes three kinds of statement: **code** (read from the EMC repository), **paper** (read from the EMC article), and **interpretation** (ours, marked as such). File references of the form `main:path:line` and `rev1:path:line` point into the two EMC branches; a verbatim copy of every cited file is pinned under [emc_reference/](emc_reference/) with commit hashes and SHA-256 digests in [emc_reference/MANIFEST.json](emc_reference/MANIFEST.json).

## 1. Sources examined

| Source | Identity | Notes |
|---|---|---|
| EMC repository, branch `main` | commit `c9f3f95` (2025-09-23) | Only two commits exist; `0b561de` (2024-11-07) "relocate repo" holds all code. Implements class `EMC`. |
| EMC repository, branch `rev1` | commit `93c8e76` (2025-09-22) | README: "The revised implementation with reduced time complexity is available in the `rev1` branch." Adds class `EMCLin`, an `SLWE` baseline, CluStream/DBStream/HMM/EPSTM baselines, and re-tuned parameters. |
| Paper, preprint | arXiv:2411.17528v1, 26 Nov 2024, "Evolving Markov Chains: Unsupervised Mode Discovery and Recognition from Data Streams", Coşkun, Tümer, Hiller, Becker | Matches the `main` branch. Section and equation numbers below refer to this version. |
| Paper, journal | IEEE TPAMI 48(6):6690–6702, 2026, DOI 10.1109/TPAMI.2026.3660046, "Evolving Markov Chains: Online Mode Discovery and Recognition From Data Streams" | Not read (paywalled). The `rev1` branch and its extra baselines correspond to this revision. |
| CWRU Bearing Data Center | engineering.case.edu/bearingdatacenter | File index pages read to confirm file numbers. Data not downloaded. |
| UCI EEG Eye State | DOI 10.24432/C57G7J (Roesler, 2013) | Dataset page read. Data not downloaded. |
| pycrostates 0.6.1, bkmeans 1.3 | library sources read | To establish what the preprocessing calls actually do. |

The local clone used for reading lives at `/private/tmp/claude-501/-Users-furkannehir-workspace-Thesis/23b48f62-c693-4d72-85f6-c42a75a9b57e/scratchpad/emc_repo` and will not survive the session; the pinned snapshot under `emc_reference/` is the durable record.

Note on equation numbering: the code comments say "EMC update (Eq. 2)" and "entropy regularization (Eq. 11)" (`main:src/emc/estimator/EMC.py:76,86`). In arXiv v1, the update is Eq. 2 but entropy regulation is Eq. 9 and Eq. 11 is the drift-threshold test. The code comments evidently follow an earlier draft.

## 2. What EMC is, as implemented

EMC maintains one exponentially weighted estimate of a k-th order transition tensor and wraps it in a two-state (steady / drift) controller plus a memory of previously seen modes. The estimate itself is an SLWE-style recursion applied to one conditional distribution at a time.

### 2.1 Estimate update (code `main:src/emc/estimator/EMC.py:79-84`; paper Sec. 5.1, Eq. 2)

For the current context `c` (the last k symbol indices) and observed symbol `s`:

```
P[c] <- lambda * P[c]
P[c][s] <- P[c][s] + (1 - lambda)
```

Only the conditional distribution of the current context is touched. The tensor is initialised uniform (`P0 = 1/alpha`, line 42). `lambda` is `lambda_slow` when the controller is in the steady state and `lambda_fast` otherwise (line 80). The first k symbols produce no update (line 204-209). Every estimate is appended to `P_hist`, so the full trajectory is retained.

Interpretation: with k = 0 this is exactly PeARL's `SLWE.update_estimate` in [pearl/estimator.py](../../pearl/estimator.py). The `rev1` `SLWE.py` baseline (`rev1:src/emc/estimator/SLWE.py`) is line-for-line the same recursion as ours.

### 2.2 Entropy regularisation (code lines 89-93; paper Sec. 5.2, Eq. 9)

If `beta > 0`, after every update every context *other than the current one* is moved toward uniform: `P <- (1-beta) P + beta U`. The paper recommends `beta = 0` for cost reasons (Sec. 5.7); both real-world configurations nevertheless use small positive values (0.0028 on CWRU, 0.001 on EEG).

### 2.3 Deviation check and steady/drift controller (code lines 96-126; paper Sec. 5.3, Eq. 10-11, Alg. 2)

Every `tau` observations (`obs_count % tau == 0`, line 231) EMC computes

```
deviation = max over contexts of Hellinger( P_hist[-1][c], P_hist[-tau][c] )
```

(`hellinger_distance` in `main:src/emc/utils/compare.py:4` reduces along the last axis, then `np.max` over the remaining axes, line 99). Because `P_hist` includes the current estimate, the two compared tensors are `tau - 1` updates apart. The scalar is appended to `deviation_history`.

The controller then applies, with `is_stationary` starting `False` (line 37):

| Current state | Condition | Action (code) |
|---|---|---|
| steady | `deviation > delta_slow` | append `obs_count` to `detected_drifts`; set non-steady; call `identify_regime()` |
| steady | otherwise | nothing |
| non-steady | `deviation > delta_fast` | stay non-steady; call `identify_regime()` |
| non-steady | otherwise | set steady; call `identify_regime()` |

Two thresholds are used, one per state (`delta_fast`, `delta_slow`). The paper writes a single `delta` in Eq. 11 and Alg. 2 and says in Sec. 5.5 that `delta` and `eta` "may have different values for fast and slow learning modes"; the code always carries both.

### 2.4 Mode memory (code lines 130-174, 212-225; paper Sec. 5.4, Alg. 3)

`identify_regime()` compares the current tensor with every stored mode (`max` over contexts of Hellinger to the mode's running mean, line 173):

- memory empty: if steady, store the current tensor as mode 1;
- closest stored mode within `eta` (`eta_slow` if steady, else `eta_fast`): predict that mode;
- otherwise: if steady, store a new mode and predict it; if non-steady, leave the prediction unchanged.

While steady and `live_memory=True` (default), every observation updates the predicted mode's stored tensor with an incremental mean (`ExpectedTensor.update`, `main:src/emc/utils/stats.py:49`). `P_exp_hist` records the stored mode's mean while steady and the raw estimate while non-steady (lines 219-225); this is the quantity scored in the synthetic probability-tracking experiment (`exps/synthetic/01_pt/test.py`). `pred_mode_hist` records the predicted mode per observation (mode 1 before anything is stored, line 213). `detected_changes` records the observation at which the predicted mode differs from the previous one (lines 216-217). `stationarity_history` records the state per observation (line 227).

### 2.5 Parameters (constructor lines 13-25)

| Parameter | Role | Real-world values, `main` (CWRU / EEG) | `rev1` (CWRU / EEG) |
|---|---|---|---|
| `alpha` | alphabet size | 27 / 8 | 27 / 8 |
| `order` | Markov order k | 2 / 1 | 2 / 1 |
| `lambda_fast` | retention while non-steady | 0.9401 / 0.93 | 0.94 / 0.91 |
| `lambda_slow` | retention while steady | 0.9622 / 0.96 | 0.95 / 0.98 |
| `beta` | regularisation toward uniform | 0.0028 / 0.001 | 0.0037 / 0.00017 |
| `delta_fast` | deviation threshold while non-steady | 0.1492 / 0.30 | 0.44 / 0.16 |
| `delta_slow` | deviation threshold while steady | 0.0855 / 0.15 | 0.04 / 0.10 |
| `eta_fast` | mode-match threshold while non-steady | 0.0716 / 0.20 | 0.04 / 0.07 |
| `eta_slow` | mode-match threshold while steady | 0.2123 / 0.45 | 0.26 / 0.47 |
| `tau` | observations between checks | 25 / 25 | 74 / 10 |

Values from `exps/cwru/output/params.json` and `exps/eeg/output/params.json` on each branch. The paper's guidance (Sec. 5.7) is `lambda_f` near 0.9, `lambda_s` near 0.99, `delta` in [0.1, 0.3], `eta` in [0.25, 0.5], `tau` about `1/(1-lambda)`, `beta = 0`. The tuned values depart from this guidance in several places (for example `delta_slow = 0.04` and `eta_fast = 0.04` on `rev1` CWRU).

### 2.6 `rev1` differences that matter for us

`EMCLin` (`rev1:src/emc/estimator/EMC.py:253-600`) keeps the same controller but stores only visited contexts in a dict, compares against a reference copy `P_ref` refreshed at every check (`update_reference`), computes the drift score only over contexts updated since the last check (`compute_drift_score`), and maintains per-mode maximum-context distances incrementally. The deviation history is renamed `drift_scores`. Entropy regularisation is applied to all stored contexts except the current one. The two implementations are therefore not numerically identical, and the `rev1` parameters were re-tuned for `EMCLin`. Phase 2 should reproduce the `main` pipeline, which is what the published `cwru_ari.csv` on both branches was produced with (the file is byte-identical on both branches, git blob `6afe985` for the alphabet and identical CSV content).

## 3. CWRU preprocessing

### 3.1 Origin and subset (code `main:src/emc/utils/loader.py:74-123`)

Data are read from `data/cwru/samples/{id}.mat` (path from `main:src/emc/utils/paths.py:20-22`); the directory is not in the repository. The condition map (`cnd_id_map`, lines 86-107) uses twenty files, all drive-end (DE) accelerometer, 12 kHz, inner-race faults:

| Condition | 0 HP | 1 HP | 2 HP | 3 HP | CWRU name |
|---|---|---|---|---|---|
| OK (normal baseline) | 97 | 98 | 99 | 100 | Normal_0..3 |
| IR 0.007" | 105 | 106 | 107 | 108 | IR007_0..3 |
| IR 0.014" | 169 | 170 | 171 | 172 | IR014_0..3 |
| IR 0.021" | 209 | 210 | 211 | 212 | IR021_0..3 |
| IR 0.028" | 3001 | 3002 | 3003 | 3004 | IR028_0..3 |

The file numbers were checked against the Bearing Data Center index pages ("Normal Baseline Data" and "12k Drive End Bearing Fault Data"); nominal speeds are 1797, 1772, 1750 and 1730 rpm for 0-3 HP. No ball, outer-race, fan-end or 48 kHz files are used. The variable read from each file is `X{id:03d}_DE_time`; for files 3001-3004 the loader substitutes keys `X056`..`X059` (`get_cwru_sample_key`, lines 65-72), implying those `.mat` files carry the older variable names internally. This must be verified when the files are downloaded.

From every file only the **first `points_per_condition = 12000` samples** are kept (line 118), i.e. one second of signal. The conditions of a scenario are concatenated in the listed order; `change_points` are cumulative sample counts and `y_true` is the condition index per sample (lines 119-121). No sample-level labels exist in CWRU; the label is the file identity.

### 3.2 From samples to symbols

Alphabet construction (`main:exps/cwru/build_alphabet.py`):

1. Load the two-condition sequence `["L0-IR:07", "L0-IR:28"]` (24,000 samples; line 27). No normal-baseline data enter alphabet construction.
2. `windowed_decompose(X, 2)` (`main:src/emc/utils/data.py:6-11`): sliding windows of length 2, stride 1, giving 23,999 two-dimensional points. No scaling is applied (contrast HAR, which fits a `StandardScaler`).
3. For `n_clusters` in 6..40 fit `BKMeans(n_clusters, m=5, random_state=42)` and record the Davies-Bouldin score (lines 35-41); the sweep is only plotted, the choice `alp_car = 27` is hard-coded (line 52).
4. Fit `BKMeans(n_clusters=27, m=30, random_state=42)` and pickle it (lines 53-57).

`BKMeans` (bkmeans 1.3, "breathing k-means", Fritzke) subclasses scikit-learn `KMeans`, starts from k-means++ and then applies `m` breathing cycles; the stored object keeps `init='k-means++'`, `n_init=1`, `max_iter=300`, `tol=1e-4`, `algorithm='lloyd'`, `random_state=42`.

Symbolisation of every test scenario (`main:exps/cwru/test.py:83-86`): `grouped_decompose(X, 2)` (`data.py:15-23`) cuts the signal into **non-overlapping** pairs (24,000 samples become 12,000 symbols; 36,000 become 18,000) and `alphabet.predict` assigns each pair to its nearest centroid. Each symbol therefore depends on exactly two consecutive samples and nothing else; the symbol stream is causal and change points fall at symbol 6,000 (and 12,000).

### 3.3 Scenarios, ordering and boundaries (`main:exps/cwru/test.py:45-78`)

28 scenarios: for each load, four two-regime sequences OK→IR:07/14/21/28 and three three-regime sequences OK→IR:07→IR:14, OK→IR:14→IR:21, OK→IR:21→IR:28. Chronological order inside each one-second excerpt is preserved; the regime boundaries are **artificial concatenations of separate recordings**, not transitions that occurred physically. Regime length is identical everywhere (6,000 symbols). EMC is run from a fresh instance on each scenario.

### 3.4 Use of labels and future data

- Alphabet construction uses the whole of the two chosen one-second excerpts in batch (transductive with respect to those recordings) but no labels.
- Hyperparameter optimisation (`main:exps/cwru/optimize_params.py`) runs Optuna TPE (seed 42, 250 trials) maximising the **ARI against the true condition labels** on the sequence `["L0-IR:07", "L0-IR:28"]`, i.e. the same excerpts used for the alphabet. Those two excerpts also appear inside the test scenarios `L0-OK→L0-IR:07`, `L0-OK→L0-IR:28`, `L0-OK→L0-IR:07→L0-IR:14` and `L0-OK→L0-IR:21→L0-IR:28`, so the tuning data are not disjoint from the test data. The search ranges are `lambda_f` in [0.92, 0.95], `lambda_s` in [0.96, 0.98], `beta` in [0, 0.01], the four thresholds in [0.05, 0.5], `tau` in [20, 100], `order` fixed at 2.
- EMC itself receives only the symbol stream; labels enter only the ARI computation.

### 3.5 Evaluation and reported results (`main:exps/cwru/test.py:123-138`, `output/results/cwru_ari.csv`)

Predicted mode per symbol is repeated twice to sample resolution and compared with `y_true` by adjusted Rand index. Three numbers per scenario: `ari`, `ari_s` (ARI restricted to samples flagged steady) and `drift_ratio` (fraction of samples flagged non-steady). Averages over 28 scenarios: ARI 0.92, ARI-S 0.94, drift ratio 0.24. Per-scenario ARI ranges from 0.78 (2 HP, OK→FD:14) to 0.98. The paper's Table 5 reports the same averages. The `rev1` table adds baselines (mean ARI: CluStream 0.06, DBStream 0.07, HMM 0.10, EPSTM with true change points 1.00, EPSTM with delayed change points 0.87, BOSD 0.57).

### 3.6 Artefact shipped in the repository

`exps/cwru/output/alphabet/ac:27_pl:2.pkl` (97 KB, SHA-256 `50d06803…`) is present on both branches. Inspecting it without unpickling shows `n_clusters=27`, `n_features_in_=2`, `random_state=42`, `n_iter_=15`, `inertia_=1504.29`, pickle protocol 4 and `numpy._core` module paths, but **`m=27`**, whereas the committed script fits with `m=30`. It also carries no `_sklearn_version` field. The shipped alphabet is therefore not exactly the output of the committed script, and it was written under NumPy 2.x although `environment.yaml` pins NumPy 1.26.4. For Phase 2 the pickle itself should be reused (that is what produced the published results); refitting is a fallback that must be reported as a deviation.

## 4. EEG preprocessing

### 4.1 Origin (code `main:exps/eeg/preprocess.py:21-27`)

`data/eeg_eye_state/EEG Eye State.arff` from the UCI repository: one continuous 117 s recording of one person with a 14-channel Emotiv headset, 14,980 rows in chronological order, label `eyeDetection` (1 = closed, 0 = open) added afterwards from video. The 14 channel columns become `X`, the label becomes `Y`.

### 4.2 From channels to symbols (lines 29-39)

1. Wrap `X` as an MNE `RawArray` with `sfreq=128` and channel type `eeg`. No filtering, re-referencing or artefact handling is applied.
2. `ModKMeans(n_clusters=8, random_state=42).fit(X_mne, n_jobs=8)`: pycrostates' modified k-means (Pascual-Marqui et al. 1995). Defaults `n_init=100`, `max_iter=300`, `tol=1e-6`. It is fitted on **all 14,980 samples of the entire recording** (no GFP-peak extraction, no train/test split), so the symbol maps are transductive with respect to the whole evaluation stream. Assignment is polarity-invariant (argmax of |map·sample|).
3. `ModK.predict(X_mne, factor=10)`: assigns each sample to the microstate with the largest absolute spatial correlation, then smooths labels with pycrostates' implementation of the Pascual-Marqui smoothing: `factor=10` with default `half_window_size=1`, i.e. a centred three-sample window that rewards agreement with the **previous and the next sample**, iterated to `tol=1e-5`. Default `reject_edges=True` sets the first and the last segment to the unlabeled value **-1**; `min_segment_length=0` so no further relabelling.
4. `segmentation.labels` (values in {-1, 0, …, 7}) is pickled with `Y` as `exps/eeg/output/data.pkl`.

The paper (Sec. 6.4) states only "microstate segmentation [50] … implemented in pycrostates [51], |Σ| = 8"; the smoothing and the edge rejection are visible only in the code. The test script's y-ticks `[-1, 0, …, 8]` (`main:exps/eeg/test.py:72`) confirm that -1 appears in the sequence.

Interpretation of a code detail: `EMC` is constructed with `symbols_are_indices=True` and `alpha=8`, so the symbol -1 is used directly as a NumPy index and silently updates (and conditions on) slot 7. This only affects the first and last segment of the recording, but any re-implementation that maps symbols to indices (such as ours, which would treat -1 as a ninth category) will differ there. Phase 2 must decide and document how to handle -1 (the obvious choice is to keep EMC's sequence as-is and report the count of -1 samples).

### 4.3 Ordering, boundaries, labels, future data

The stream is a single genuine chronological recording; regime boundaries are the real label changes (`np.diff(Y)`), not concatenations. Hyperparameters are tuned with Optuna (10,000 trials, seed 42) by maximising ARI against the labels on the **first 3,000 samples (about 20 %)** with EMC run on those samples only (`main:exps/eeg/optimize_params.py:28-65`; `rev1` uses 2,927). Evaluation (`main:exps/eeg/test.py:34-55`) runs EMC over the **whole** sequence from the start and computes ARI and ARI-S on samples 3,000 onward only. Because the microstate maps were fitted on the whole recording, the evaluation portion is not held out from preprocessing, only from tuning.

### 4.4 Reported results

`main` prints ARI and ARI-S but stores no CSV; the paper's Fig. 6 caption says ARI "becomes 0.9 if only the predictions made during steady condition are considered" and that discovered modes 2 and 3 correspond to closed and open eyes. `rev1:exps/eeg/output/results/eeg_ari.csv`: EMC 0.90, EMC steady-only 0.91, CluStream 0.00, DBStream 0.01, HMM 0.03, EPSTM with true change points 0.55, with delayed change points 0.16, BOSD 0.07.

### 4.5 Artefact status

The README claims "The microstate sequence and hyperparameters are included in the repo", but `exps/eeg/output/data.pkl` is **absent on both branches** (only `params.json` and the figure exist). The microstate sequence must be regenerated in Phase 2 with mne 1.8.0 and pycrostates 0.6.1 from `environment.yaml`, and its reproducibility is only as good as those pinned versions; the published sequence cannot be compared byte-for-byte.

## 5. HAR (for contrast only)

`main:exps/har/build_alphabet.py`: RealWorld HAR chest accelerometer, subject 1, all eight activities, `StandardScaler`, sliding windows of 5 samples × 3 axes = 15-dimensional primitives, `BKMeans` with 7 clusters (Davies-Bouldin sweep 4..20), scaler and alphabet pickled. `exps/har/test.py`: subjects 2-15, ten random ten-activity orderings, non-overlapping grouping, nearest-centroid symbolisation, first-order EMC. Paper Table 4: ARI 0.72 ± 0.17, ARI-S 0.76 ± 0.18, drift ratio 0.29 ± 0.08. Not part of our task; listed because the CWRU pipeline is the same recipe without scaling and with a univariate signal.

## 6. Drift detection and adaptation: what is implemented

**Does EMC explicitly detect concept drift or change points?** Yes, in a narrow sense. There is an explicit, thresholded statistic: the maximum Hellinger distance between the current estimate and the estimate `tau` observations earlier, evaluated every `tau` observations (Sec. 2.3 above; code lines 96-126). Crossing `delta_slow` from the steady state is logged as a drift (`detected_drifts`). This is not a classical change detector with a null hypothesis, a false-alarm rate or a reference window of raw observations; it tests displacement of the estimator's own state, exactly as our skip trigger does with `C_t`.

A second, different notion of "change" is used for change-point evaluation: in the synthetic experiment (`main:exps/synthetic/02_cpd/test.py:50-56`) EMC's detected change points are `detected_changes`, the observations at which the **predicted mode switches**, which requires the memory and the `eta` match. The paper (Sec. 6.1.2) does not say which list it scores; the code is unambiguous. Detections before the true change count as false positives, and the acceptance margin is 250 observations (one sixth of the shortest regime).

**Does it distinguish stable periods from transitions?** Yes, through the binary indicator `is_stationary` (paper φ). It is produced and consumed: learning rate, memory updates, mode creation and the ARI-S/drift-ratio metrics all depend on it. There is no third state and no graded confidence, although `deviation_history` is plotted as a heat map under the discovered modes (`main:src/emc/utils/plot.py:316-335`).

**Does it identify drift types?** No. The paper lists "sudden, gradual, incremental and recurring" drift (Sec. 3.1) and states "we focus on mode switches that are sudden and possibly recurring". Recurrence is the only type given dedicated machinery (mode memory and recognition). Gradual or incremental change has no representation; interpretation: it would appear as a prolonged non-steady state or as toggling between states, and a momentary dip of the deviation below `delta_fast` would create a new mode in the middle of a drift.

**How does EMC respond when the distribution changes?** Four things, and nothing else:

1. the retention coefficient switches from `lambda_slow` to `lambda_fast` (faster forgetting);
2. memory updates stop (the stored mode is protected from contamination);
3. at every subsequent check, the memory is searched with the looser `eta_fast`; a recognised mode is re-predicted immediately;
4. when the deviation falls below `delta_fast`, the state returns to steady and either an existing mode is recognised (`eta_slow`) or a new one is stored.

The estimate is never reset, re-initialised, extrapolated or jumped. Adaptation speed is entirely `lambda_fast`; with the tuned values (0.93-0.94) the fast mode still has an effective memory of roughly 15 observations. Interpretation: this is the main structural difference from our skipping method, which keeps one λ and jumps the estimate to a predicted equilibrium.

**Which parameters control the response?** `tau` (how often the check runs and how far apart the compared estimates are), `delta_slow` (sensitivity of leaving steady), `delta_fast` (how settled the estimate must be to return), `lambda_fast`/`lambda_slow` (speed in each state, which also scales the size of the deviation statistic), `eta_fast`/`eta_slow` (recognition), `beta` (keeps unvisited contexts near uniform, which bounds their contribution to the maximum-over-contexts statistic), and `order` (number of contexts, hence the number of terms inside the maximum). All real-world values were chosen by label-driven Optuna search per dataset.

**Theoretical claims versus mechanisms.** The paper proves asymptotic convergence of the update (contribution 1, Sec. 5.1) and describes the controller and memory algorithmically (Alg. 2-3). It does not provide a detection-delay or false-alarm analysis for the deviation test, and no part of the code estimates the stationary distribution of the deviation statistic; the thresholds are tuned constants. Statements such as "waits for steady conditions before initializing a new mode" are implemented exactly as stated.

## 7. Consequences for Phase 2

- **Environment.** No local interpreter currently has NumPy, scikit-learn, bkmeans, mne or pycrostates (system Python 3.9.6 and Homebrew 3.14 are bare; `pearl/.venv` is a Windows venv). A fresh virtual environment is required. To reproduce EMC's EEG step it should pin `mne==1.8.0`, `pycrostates==0.6.1`, `scikit-learn==1.5.2`, `bkmeans==1.3`, `scipy==1.14.1`; NumPy will have to be 2.x to load the shipped alphabet pickle, which conflicts with the pinned 1.26.4 for the EEG step. Expect to document one of the two as a deviation or use two environments.
- **CWRU.** Download the twenty `.mat` files listed in Sec. 3.1, verify the internal variable names (especially 3001-3004), take the first 12,000 drive-end samples, group into non-overlapping pairs and predict with the shipped pickle. The categorical sequences can then be regenerated exactly, since the pipeline after the pickle is deterministic. Reference distributions: there is no generating distribution; the only defensible references are per-regime empirical symbol frequencies, as in the HASC study, and the regime boundaries are the known concatenation points.
- **EEG.** Regenerate the microstate sequence with the pinned libraries and seed 42; record that byte-level agreement with the authors' sequence cannot be checked. Keep the -1 edge labels in the stored sequence and decide their treatment explicitly. Reference distributions: per-label-segment empirical frequencies; transitions are the label changes recorded in the file (their count is to be measured in Phase 2, not assumed).
- **Tuning data overlap.** Our parameters are frozen (λ = 0.99, w = 10, θ = 0.025), so EMC's tuning overlap does not affect us, but it should be stated when comparing with EMC's published ARI.
- **Scale.** CWRU scenarios have 12,000-18,000 symbols with alphabet 27; EEG has 14,980 symbols with alphabet 8 (plus -1); HASC had alphabets 4-10. The equilibrium-skip formula is dimension-free, but the trigger's stationary behaviour depends on the alphabet size, which Phase 3 should keep in view.

## 8. Research questions 1-3, provisional answers

1. **How does EMC preprocess CWRU and EEG?** CWRU: first second of twenty 12 kHz drive-end inner-race recordings, no scaling, pairs of samples clustered by breathing k-means into 27 symbols (alphabet fitted on the 0 HP 0.007"→0.028" pair), scenarios formed by concatenating one-second excerpts. EEG: whole 117 s recording clustered into 8 polarity-invariant microstate maps with modified k-means, labels smoothed with a centred three-sample window, first and last segment unlabeled. Details and line references in Sec. 3-4.
2. **Does EMC explicitly detect drift or simply adapt?** Both, in a coupled way: an explicit threshold test on its own estimate's displacement (every `tau` steps) flips a binary state, and the state selects the learning rate and gates the memory. It does not adapt continuously or proportionally, and it never corrects the estimate itself.
3. **Can EMC's approach inform our future skipping trigger?** Hypotheses only, to be tested in Phase 3, not conclusions: (a) EMC's statistic is the same kind as ours (estimate displacement over a lag), so it will share the stationary false-trigger behaviour we saw on HASC unless the threshold is matched to the alphabet and λ; EMC's drift ratio of about 0.24 on CWRU with constant-length artificial regimes suggests it also spends a quarter of the time flagged. (b) Two features we do not have and could consider later are the state-dependent threshold pair (`delta_slow` to enter, `delta_fast` to leave, a hysteresis) and sparse checking every `tau` steps, both of which suppress repeated triggering after one event. (c) EMC's response (speed switch) and ours (jump) are complementary rather than competing; nothing in EMC resolves the question of how far to jump. None of this changes the frozen trigger for Phases 2-3.

## 9. References

- Coşkun, K., Tümer, B., Hiller, B. C., Becker, M. "Evolving Markov Chains: Unsupervised Mode Discovery and Recognition from Data Streams." arXiv:2411.17528v1, 2024. Journal version: IEEE TPAMI 48(6), 2026, DOI 10.1109/TPAMI.2026.3660046.
- Repository: https://github.com/coskunkut/emc (MIT), branches `main` and `rev1`.
- Case Western Reserve University Bearing Data Center, https://engineering.case.edu/bearingdatacenter (paper ref. [48]).
- Roesler, O. "EEG Eye State." UCI Machine Learning Repository, 2013, DOI 10.24432/C57G7J (paper ref. [49]).
- Pascual-Marqui, R. D., Michel, C. M., Lehmann, D. "Segmentation of brain electrical activity into microstates: model estimation and validation." IEEE Trans. Biomed. Eng. 42(7), 1995 (paper ref. [50]).
- Férat, V. et al. "Pycrostates: a Python library to study EEG microstates." JOSS 7(78):4564, 2022 (paper ref. [51]).
- Fritzke, B. "Breathing k-means." arXiv:2006.15666 (paper ref. [46]); package `bkmeans` 1.3.
- Davies, D. L., Bouldin, D. W. "A cluster separation measure." IEEE TPAMI 1(2), 1979 (paper ref. [47]).
- Coşkun, K., Kumralbaş, Z., Çavuş, H., Tümer, B. "A syntactic pattern recognition based approach to online anomaly detection and identification on electric motors." LNCS 13485, 2022 (paper ref. [23], the alphabet-construction recipe).
- Oommen, B. J., Rueda, L. "Stochastic learning-based weak estimation of multinomial random variables…" Pattern Recognition 39(3), 2006 (paper ref. [32], the SLWE update).
