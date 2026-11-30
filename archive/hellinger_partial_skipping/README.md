# Hellinger-gated partial skipping on HASC

Read [HELLINGER_PARTIAL_RESULTS.md](HELLINGER_PARTIAL_RESULTS.md) for all 15
configurations, controls and subject-grouped results, and
[FINDINGS.md](FINDINGS.md) for the interpretation. The new implementation is
[online.py](online.py); original estimator and experiment files are unchanged.

## Fixed estimator and new authorization condition

The experiment uses the existing `PartialSLWESkipping` with α=0.25, θ=0.05,
w=40 and λ=0.99. The original conventional recurrence and full/partial
extrapolation formulas are untouched. The first stage remains the maximum
coordinate difference between the newest and oldest of w ordinary
post-update snapshots; these span w−1 updates.

At a first-stage candidate after observation t, compare normalized empirical
counts from two adjacent, non-overlapping W-observation windows:

```text
older P:  observations[t - 2*W + 1 : t - W + 1]
recent Q: observations[t - W + 1  : t + 1]
H = sqrt(0.5 * sum((sqrt(P) - sqrt(Q))**2))
authorize iff both complete windows exist and H >= tau
```

The saved category coordinates are shared by both frequency vectors, including
zero-count categories. There is no smoothing and no numerical averaging of
arbitrary category IDs. Only raw observations through t enter the gate.
Rolling integer counts maintain the same vectors as direct `bincount` replay.
Tiny roundoff outside [0,1] in the distance alone is clamped after asserting
the raw formula is within 1e-12 of that range. Probability estimates are not
clipped, projected or renormalized.

`HellingerGatedPartialSkipping` inherits the original class. It calls the
unchanged update to calculate the ordinary estimate, original candidate and
proposed partial jump. If rejected, it restores the exact ordinary estimate,
prior reference, incremented counter and ordinary rolling history before
returning. No later observation sees the speculative jump. If authorized,
the inherited jump, applied-estimate reference update, counter reset and
history clearing remain in force, even for a zero-size jump.

On rejection **nothing resets**: m advances normally and the original history
continues rolling. A threshold crossing can therefore produce candidates on
consecutive observations. There is no cooldown, hysteresis, adaptive threshold
or other detector. Raw-symbol H windows remain intact across both rejection
and authorization. Each gate setting develops its own trajectory and candidate
schedule; proposal lists are not held fixed across methods.

```python
from experiments.hellinger_partial_skipping.online import HellingerGatedPartialSkipping

model = HellingerGatedPartialSkipping(
    alphabet_cardinality=4, learning_coefficient=0.99,
    lookback_window=40, threshold=0.05, alpha=0.25,
    H_window=20, tau=0.10,
)
# This experiment preserves saved categorical coordinates directly:
for category_index in saved_observations:
    model.update_estimate(int(category_index))
```

## Warm-up and validation controls

Both windows must exist: W=10/20/40 require 20/40/80 observations, respectively.
The original w=40 detector can first propose at t=39 (the 40th observation).
Thus only W=40 adds a possible warm-up rejection period, ending at t=79.
This warm-up occurs once at recording start; the raw window is never restarted.

`gate_mode='disabled'` bypasses both H and its availability requirement and
must reproduce ungated partial skipping exactly. `gate_mode='reject_all'`
validates exact SLWE equivalence despite repeated candidates. These modes are
validation controls, not sweep settings. Enabling a tau=0 gate still requires
complete windows and is not equivalent to disabling it.

The preflight checks both modes on all 36 saved HASC recording/condition
streams and exactly reproduces the previous tuned partial trajectories and
reported metrics. The actual comparison controls are conventional SLWE,
original full skipping (α=1, θ=0.025, w=10), and the tuned ungated partial
configuration. The original full control uses the frozen original class
directly; the ungated partial control uses the frozen partial class directly.

## Data and subject split

All 18 original HASC recordings are reused in clean and noisy conditions.
No preprocessing, category mapping, noise or initialization is regenerated.
Each recording retains its saved alphabet size (K=4–10), uniform 1/K
initialization, observations, annotation records and scoring masks.

Development: subjects person101–104, nine recordings, each clean and noisy.
Validation: subjects person105–107, nine recordings, each clean and noisy.
The rule uses ascending subject IDs and was frozen before gated results.
`subjects.json` contains every recording-to-subject assignment. A subject's
recordings and their paired conditions never cross the split.

These recordings have been examined in previous work. Results are
**exploratory subject-grouped validation**, not independent external
confirmation. Per-recording clustering already used the complete clean
recording in the inherited preprocessing; it is reused, not fitted anew on
validation data in this study. Online causality here concerns processing the
saved categorical streams, not a new causal clustering pipeline.

Input sources are `experiments/hasc_realworld/runs/`, its saved activity
annotations, and prior HASC tuned-partial trajectories under
`experiments/partial_skipping_parameter_sweep/evaluation/runs/`.
`frozen_manifest.json` lists exact source/input paths and hashes. Only HASC
development subjects are used to select H parameters; CWRU is not used.

## Grid and frozen primary choice

The full 15-cell grid is W={10,20,40} and tau={0.05,0.10,0.15,0.20,0.30}.
IDs such as `H20_tau15` encode W=20, tau=0.15. Alpha, theta, w and lambda are
never retuned.

One global gate setting is selected on development subjects only. Recording
IAE is pooled within each subject and condition before calculating PRIAE;
subjects then receive equal weight and clean/noisy are paired conditions.
The primary selection pool requires, in both conditions:

1. Material-jump activity >=1% of the ungated control's activity.
2. Positive subject-mean first100 PRIAE retaining >=50% of the ungated benefit.
3. Better subject-mean full PRIAE than the ungated control.

The eligible full/first100 Pareto frontier is formed. Highest mean full PRIAE
selects the primary setting; ties favor higher first100 benefit, fewer harmful
events per 1,000, then method ID. Objectives are not combined into a weighted
score. Explicit fallback rules in `config.json` report when the main objectives
are unattainable; they do not imply success. Activity and retention cutoffs
are operational research preferences, not universal significance thresholds.

`selection.json` freezes the choice, profiles, reasons, near-inactive settings
and all development artifact hashes **before** any validation grid runs.
Afterward, all 15 settings are run on validation subjects for complete
exploratory sensitivity tables. The single preselected setting is the primary
selected comparison. Favorable validation cells are not substituted for it.
`combined/` pools all subjects descriptively and includes development subjects;
its results are not a validation estimate.

## Scoring and diagnostics

TV = half-L1 distance after the current observation update and any authorized
jump. IAE sums TV; PRIAE = 100*(SLWE IAE−method IAE)/SLWE IAE. Positive is
better. References are the original **clean empirical frequencies per annotated
segment**, used for both clean and noisy scoring. They are not known
instantaneous probabilities and never enter an online method. Unannotated
observations are processed but excluded from scoring.

First100/500 windows start at annotated activity changes and stop at the next
inherited regime end or sequence end. Outside100/500 scores also exclude
the first 500 initialization observations. All methods use identical masks;
excluding initialization changes scoring without restarting an estimator.
Pooled metrics sum recording IAE; per-subject pooled and equal-subject
summaries are saved separately. Event counts and coverage are whole-stream
diagnostics; benefit/harm classes respect the specified scoring scope.

The new tables distinguish:

- **Candidates:** every original threshold crossing on the current trajectory.
  The legacy `triggers` field is an alias for `candidate_triggers` in this study.
- **Authorized:** candidates passed by the gate, including zero-size jumps.
- **Executed:** exact nonzero applied probability displacements.
- **Material:** actual jump TV >1e-12, an offline diagnostic only.
- **Rejected:** warm-up or H below tau; no actual displacement or immediate
  error change is assigned. Proposed rejected vectors are saved for audit,
  not counted as observed useful/harmful skips.

Beneficial/harmful counts use actual immediate TV change outside ±1e-12;
remaining scored executed events are neutral. Percentages divide by scored
executed skips. Jump means divide by authorized events. Tiny/zero jump counts
are reported so infrequent or ineffective extrapolation is not mistaken for
meaningful acceleration.

Coverage is the fraction of annotated transitions with an authorization in
the first100 observations; material coverage is also recorded. Delays are
conditional on an event in the truncated window, with misses retained in
counts and missing delays left blank. Offset 0 means the first post-boundary
observation; seconds use saved timestamps. Candidate and authorization delays
are reported separately. An activity-label transition need not change the
categorical distribution, and an event outside an annotated window need not
be false. Temporal dependence, sparse category counts and overlapping windows
across consecutive time steps prevent IID false-alarm interpretations.

## Saved artifacts

Each phase (`development/`, `validation/`) contains:

- `per_recording.csv`, `per_subject.csv`, `summary.csv`: primary and
  initialization-excluded metrics, activity and gate diagnostics.
- `per_transition.csv`: IAE, coverage, event counts, candidate/authorization
  delays in observations and seconds, with missing windows explicit.
- `candidates.csv`: every first-stage proposal, C_t, H, window boundaries,
  decision/reason, candidate gaps and state lengths. It includes repeated
  proposals and all warm-up rejections.
- `authorized_events.csv`: actual jump magnitude, immediate TV changes,
  reference age, and window membership for authorized events only.
- `inputs/<run_id>.npz`: shared observations, masks, offline references,
  original SLWE baseline, annotations, timestamps and windows.
- `runs/<run_id>--<method>.npz`: applied `estimate`, ordinary `ordinary`,
  per-observation `statistic`, `authorized_times`, authorized `m`, skipping
  `reference`, `full_destination`, `executed`, and candidate times, H values,
  decisions and m. Gated methods additionally save each candidate's integer
  `older_counts`/`recent_counts`, pre/post reference, proposed partial vector
  and full destination. Missing warm-up counts use -1 sentinels. Controls
  have no gate-evidence vectors; their optional arrays are empty.
- Frozen configurations, input metadata, execution status and runtime audit.

All times are zero-based observation indices. Estimates and candidates are
post-observation. Skipping references are estimator state, distinct from
offline empirical scoring references.

`plots/` contains PNG and vector PDF parameter heatmaps, candidate versus
authorization frequency diagnostics, raw error/cumulative-IAE trajectories,
gate timelines, per-subject comparisons and average transition error curves.
Representative identities are fixed in `config.json`; graphs are illustrative
and not selected for successful outcomes. Curves are not smoothed.
`transition_curves.csv` records pointwise contributions.
`matched_transition_comparison.csv` and `matched_transition_summary.csv`
compare the same annotated transitions against ungated partial skipping,
retaining misses and reporting extra authorization delay only when both
methods authorize. Those comparisons are descriptive and do not force a
common candidate schedule.

## Reproduction

From the PeARL project root, use the existing environment:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m unittest discover -s experiments/hellinger_partial_skipping/tests -v
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.hellinger_partial_skipping.run verify
```

Original run order: `run freeze`, `run preflight`, `run development`,
`analyze development`, `run select`, `run validation`, `analyze all`, `audit`.
Existing freezes, preflight and selection files are not overwritten, and
run stages reject nonempty output directories. Reproduce trajectories with
the same frozen selection into fresh directories:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.hellinger_partial_skipping.run development --output experiments/hellinger_partial_skipping/replay_development
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.hellinger_partial_skipping.run validation --output experiments/hellinger_partial_skipping/replay_validation
```

Regenerate derived plots/reports from the original saved phase results:

```powershell
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.hellinger_partial_skipping.analyze all
experiments/emc_realworld/.venv/Scripts/python.exe -B -m experiments.hellinger_partial_skipping.audit
```

`FINDINGS.md` is the written interpretation of these exported results.
Analysis scripts are separate from the frozen experimental decision code
and are recorded in the final artifact catalog. `-B` prevents bytecode
writes in older experiments; Matplotlib caches stay inside this new study.

`preflight.json` preserves exact control reproduction. Phase audits
independently reconstruct recurrence, original proposals, raw counts,
Hellinger values, authorization, state restoration and extrapolation.
`final_validation.json` independently checks exported states and metrics,
subject grouping and frozen selection. `preservation_inventory.json` checks
all pre-existing project file sizes/timestamps except caches/environments;
consumed datasets and original estimator sources also receive hash checks.
`artifact_hashes.json` records final results, reports and analysis code.
Previous experiments, estimator code and manuscript files remain unchanged.
