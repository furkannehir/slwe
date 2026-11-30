# CWRU probability-distribution trajectories

These figures use **recorded real-data trajectories**, checked by replaying the unchanged original implementations. No data are simulated, shuffled, smoothed, refitted or subsampled. The empirical reference is a complete-segment frequency distribution, **not a known instantaneous distribution**. The overlays show standard SLWE and **original threshold-based SLWE + Skipping**, not an oracle or a later detector.

## Figures

- [Full sequence, PNG](full_sequence.png) and [vector PDF](full_sequence.pdf): two informative probability components, both empirical reference levels, the known artificial recording join, and all753 actual skip events in a separate event strip.
- [Beneficial immediate skip, PNG](beneficial_skip.png) and [PDF](beneficial_skip.pdf): first post-boundary skip reducing full-vector error, at t=6001.
- [Harmful immediate skip, PNG](harmful_skip.png) and [PDF](harmful_skip.pdf): first post-boundary skip increasing full-vector error, at t=6038.

PNG resolution is450 dpi; PDFs preserve vector paths and embedded TrueType fonts. Fonts, colors and line styles are consistent across figures. Every native post-observation sample is plotted. Matplotlib path simplification is disabled; no smoothing, binning, thinning or rolling-average display is used. Lines connect discrete observations; they do not assert continuous-time measurements. All skip events in each displayed interval remain marked, including events other than the focus.

## Dataset and case selection

Case: **cwru_14_L2-OK_to_L2-IR07**, the first scenario in the original prepared-manifest order whose load belongs to the existing2/3 HP evaluation set. It is **2 HP normal (recording99) → inner-race fault0.007 in (recording107)**, with12,000 symbols, K=27, and boundary6000 (the first symbol from the new recording). Each regime has6000 symbols. The join is an artificial concatenation, not a physically observed bearing change.

Selection follows manifest order and does not rank scenarios by IAE, skips or appearance. These recordings were examined in earlier investigations; this is not a preregistered or unseen evaluation. This figure is an illustration, not a claim that one sequence represents the distribution of outcomes across CWRU.

Preprocessing is reused exactly: first12,000 DE samples per recording, non-overlapping sample pairs in chronological order, and the shipped27-category BKMeans alphabet from pinned EMC main commit `c9f3f95597fe27898a68c245884816f79d1495c4`. No new preprocessing or model fit occurs. Alphabet SHA-256 is `50d06803ea7dd0aca1e8238b37af1b1f98a83134d8d1cb78c6b98360168e4e83`. Prepared symbols/boundaries are compared bit-for-bit with the saved experiment inputs. Raw recordings99/107 and the model are hash-checked. Sampling-frequency caveats from the original preparation remain; the horizontal axis therefore uses observation indices, not seconds.

Categories are arbitrary cluster indices, not ordered measurements, regime labels or fault probabilities. The primary component **19** maximizes the range of empirical probability across this case's regimes, with lowest-index tie-break. The secondary component **23** has the largest mean post-initial-regime empirical probability among remaining categories. These rules use reference frequencies, not estimator performance:

| Category | Normal empirical probability | IR007 empirical probability |
| --- | ---: | ---: |
| 19 | 0.637500000 | 0.283166667 |
| 23 | 0.328500000 | 0.197833333 |

## Parameters, timing and source trajectories

Both estimators have **lambda=.99**, uniform initial probability1/27 and the original fixed category-coordinate mapping. Original skipping has **w=10, theta=.025**, including its original history convention, threshold comparison, counter, formula and post-skip behavior. It does not reset its reference at annotated boundaries. A skip is an extrapolation jump; it does not omit incoming observations.

The original files `pearl/estimator.py`, `pearl/skipping.py` and initialization helper are imported unchanged, and their hashes match the original oracle experiment's frozen sources. Replaying all observations reproduces both saved probability trajectories, every pre-skip ordinary estimate, every trigger statistic, and all753 original event records **bit-for-bit**. The oracle experiment's saved original baselines also match the first EMC real-world experiment bit-for-bit. No scheduler adapter is needed for these figures.

Every index t is zero-based and denotes the estimate **after processing observation x[t]**, including any skip at t. At a focus event, the open marker is the actual ordinary post-update value immediately before extrapolation; the filled marker is the actual post-skip value, at that same t. It is not the estimate at t-1. Vertical segments connect the recorded pre/post values without inventing an unskipped future trajectory.

The empirical reference in each segment `[a,b)` is `bincount(x[a:b],minlength=27)/(b-a)`. It is checked independently against the saved reference array and is used only offline. It uses the complete segment, so it has future-sample information unavailable online. It must not be interpreted as known physical generating probabilities or a true instantaneous distribution.

## Beneficial and harmful examples

The two focus events are selected by **earliest time**, not largest improvement/worsening, among events at or after the first annotated boundary. This deliberately excludes initialization and the initial recording: the examples concern skips after the artificial change. They necessarily condition on the observed error sign and do not estimate the frequency of useful skips.

Full-vector total variation is `TV=.5*sum_j(abs(p_est,j-p_emp,j))`. Immediate change is `TV_after-TV_before`, at the **same observation and same empirical target**. Changes below -1e-10 are beneficial, above +1e-10 harmful, and the rest numerical ties. Component absolute error is `abs(p_j-p_emp,j)` and is separately reported; it is not the full-vector error.

| Focus | t | Actual m | Full TV before | Full TV after | Immediate delta | Standard SLWE TV at t |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Beneficial | 6001 | 23 | 0.670308272 | 0.491405612 | -0.178902660 | 0.487231057 |
| Harmful | 6038 | 10 | 0.275456669 | 0.584166667 | +0.308709998 | 0.303516846 |

For each focus, choose the most visibly affected component among the two reference-selected components whose absolute-error change agrees with the full-vector sign. If neither agrees, choose the largest aligned component among all27 and flag the fallback. The beneficial zoom uses category19 (fallback=False); harmful uses category19 (fallback=False). Both selected components improve/worsen in the same direction as the full-vector focus classification. This conditional component choice is for explaining the jump, not evidence of aggregate performance.

At the beneficial focus, component probability changes from0.953474938 to0.774572279, against empirical0.283166667. Its interval starts at5979 and includes samples from both recordings. At the harmful focus, component probability changes from0.356761800 to5.55111512e-17, against empirical0.283166667; its interval starts at6029. An apparent zero in a printed axis is not clipping: full-precision values, including negligible negative roundoff in other coordinates, are retained.

The beneficial step reduces error within the skipping estimator, yet its **post-jump full TV remains slightly higher than standard SLWE's at that same sample**. This makes “beneficial” an immediate local description, not a claim that the skipping method wins against SLWE or over the following interval. The zooms include all subsequent recorded behavior in the fixed40-before/80-after window; favorable future effects are not assumed.

## Aggregate context and limits

Across all753 skips in this selected case: **347 beneficial**, **405 harmful**, **1 ties** under the immediate criterion. After the first boundary: 164 / 228 / 0. Both focus events and all other events are in skip_events.csv. Immediate classifications are not full-sequence method comparisons.

| Scope | Scenarios | Observations | Standard SLWE IAE | Original skipping IAE | PRIAE (%) | Skips |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| Selected illustration | 1 | 12000 | 819.567268 | 3062.432226 | -273.664535 | 753 |
| Existing2/3 HP evaluation cohort | 14 | 204000 | 16973.474066 | 52774.761680 | -210.924926 | 11288 |

IAE sums post-observation full-vector TV and PRIAE is100*(IAE_SLWE-IAE_skipping)/IAE_SLWE. The cohort is the existing14 scenarios, not a newly selected subset or an independent replication. Scenarios reuse recordings, so this is descriptive context with no independence-based confidence interval. A beneficial example does not reverse the overall degradation. The graphs establish neither a true instantaneous distribution nor causation about an online detector.

## Machine-readable files

- `trajectories.npz`: all27 coordinates of the empirical reference, both estimates and ordinary pre-skip values; original observations/boundaries/error arrays, every event time/vector/reference, interval m, and the plotted-component indices. Float64 values are copied exactly; load with `allow_pickle=False`.
- `trajectory_components.csv`: all12,000 observations for every plotted component, category/regime indices, boundary/skip flags and full-vector TV errors. Decimal data are exported at17 significant digits and checked for exact binary round trip.
- `skip_events.json`: unchanged complete original event records. `skip_events.csv` adds independently checked immediate errors and plotted components; all753 events are retained.
- `selection.json`, `config_snapshot.json`: exact selection rules, selected case/components/focus events and fixed zoom bounds.
- `cohort_context.csv`: the recorded case/cohort comparisons above.
- `provenance.json`: repository-relative source paths/hashes, versions, full source identity and selection/config/script hashes.
- `validation.json`: exact replay/input/reference/export checks, simplex tolerances, preservation results and rendered-image metadata.
- `preservation_inventory.json`: preexisting workspace research-file sizes and mtimes before/after generation; caches/environment internals are excluded. Explicit input/source hashes are also checked unchanged.
- `artifact_hashes.json`: integrity catalog for these derivative outputs.

The figures contain raw, unclipped saved coordinates. The numerical validity tolerance is1e-10; minimum raw coordinate is-1.443e-15, maximum1.0000000000000018, and largest row-sum error3.109e-15. All24,000 estimator vectors are valid at that tolerance. Independent weighted-histogram skip verification has maximum coordinate discrepancy2.776e-15.

## Source files and reproduction

Authoritative trajectories/events are `experiments/oracle_skipping/results/runs/cwru_14_L2-OK_to_L2-IR07.npz` and its JSON, with recorded same-sample metrics in `experiments/oracle_skipping/results/skip_events.csv`. They are checked against `experiments/emc_realworld/results/runs/cwru_14_L2-OK_to_L2-IR07.npz` and `experiments/emc_realworld/prepared/cwru/cwru_14_L2-OK_to_L2-IR07.npz`. Prepared-manifest/raw/model sources and implementation paths/hashes appear in provenance.json. The earlier [dataset preparation report](../emc_realworld/DATASET_PREPARATION.md) documents the unchanged preprocessing and caveats; the earlier [CWRU report](../emc_realworld/CWRU_RESULTS.md) and [oracle report](../oracle_skipping/ORACLE_RESULTS.md) provide experimental context. These relative links assume the default output folder.

From `C:/workspace/Thesis/pearl`, use the existing environment without installing or altering dependencies:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.cwru_probability_trajectory.generate
```

The first invocation produces and validates these artifacts. If a completed export already exists, this command verifies it without rewriting it. To render afresh into a separate directory:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.cwru_probability_trajectory.generate --output experiments/cwru_probability_trajectory/reproduction_01
```

`--overwrite` deliberately regenerates only derivative files in this new export tree; it never changes prior inputs, implementations, experiments or manuscripts. Graph export environment is recorded. Container/font metadata can vary on a different environment; data equality is checked independently of image bytes. No preprocessing rerun or synthetic generator is invoked.
