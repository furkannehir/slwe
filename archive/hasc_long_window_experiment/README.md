# HASC partial skipping with a 200-observation lookback

This experiment compares conventional SLWE and three fixed partial-skipping configurations on 18 saved HASC recordings, each in clean and noisy conditions. Development covers person101–104 and exploratory validation covers person105–107. Each split has nine recordings per condition. The full cohort pools both splits within each condition. [Numerical results](RESULTS.md) · [Findings](FINDINGS.md)

| Method ID | Method | α | θ | w | λ |
| --- | --- | ---: | ---: | ---: | ---: |
| `slwe` | Conventional SLWE | — | — | — | 0.99 |
| `w40_t050` | Earlier partial skipping | 0.25 | 0.05 | 40 | 0.99 |
| `w40_t100` | Improved-threshold partial skipping | 0.25 | 0.10 | 40 | 0.99 |
| `w200_t300` | Prespecified long-window experiment | 0.25 | 0.30 | 200 | 0.99 |

The runner instantiates the existing `PartialSLWESkipping` on the 36 saved categorical streams for the new method only. Each detector check compares the newest and oldest ordinary post-update state in a full 200-element history. The lag is 199, so `C[t] = max(abs(p_minus[t] - p_minus[t-199]))`. A value at or above 0.30 triggers the original extrapolation and applies `p_plus = p_minus + 0.25 * (p_full - p_minus)`. The applied state becomes the extrapolation reference, the reference age counter resets, and the history clears. The first eligible check is at zero-based index 199. With a trigger at t, the next check can occur at t+200 after 199 unavailable checks. Activity annotations are used offline for scoring.

## Inputs and controls

- [Original HASC experiment](../hasc_realworld/README.md) supplies the saved observations, noise realizations, references, score masks, timestamps, and annotations. Each condition uses the saved category order and uniform initialization. The score mask and empirical references are shared between the paired clean and noisy conditions.
- [Threshold sensitivity experiment](../hasc_threshold_sensitivity/README.md) supplies the three baseline trajectories, their scores, and the subject split. The conventional SLWE trajectory is also checked exactly against the original HASC archive. The runner checks published file hashes, the ordinary recurrence against the saved observations, original threshold crossings and jumps, and archived scores and exposure.
- [Frozen manifest](frozen_manifest.json) records the configuration, source hashes, published input hashes, and recording assignments. Its creation precedes trajectory generation. This is a single configuration comparison with no parameter selection. The window and threshold change together.

## Scoring and event definitions

- **IAE** is the sum of per-observation total variation, `TV(p,r) = 0.5 * sum(abs(p-r))`. **PRIAE** is `100 * (IAE_SLWE - IAE_method) / IAE_SLWE`, calculated after summing errors in the group. Positive values indicate improvement. All methods share the same scored exposure within each row and condition.
- **Full sequence** covers the original scoring mask. **First 100, 200, and 500** start at genuine annotated label changes and stop at the end of the same half-open annotation segment. **Outside first 500** is the scored complement of that window. **Full excluding initialization** omits recording indices 0–499 from scoring. The scored complement with these indices removed is also reported as `outside500_noinit500`, matching the earlier study.
- **Segment age** is zero-based within each original annotation segment. Age bins are 0–99, 100–199, 200–299, 300–499, 500–999, 1000–1999, and 2000+. Initial segments and the same-label boundary have separate roles. **Stable-age exposure** (`stable500`) means age 500+ within genuine activity-change segments and measures late behavior under the annotations. The validation split has no exposure at age 2000+.
- A trigger is an eligible check at or above θ. An **executed skip** changes at least one coordinate exactly, including displacements below numerical scoring tolerance. **Beneficial** and **harmful** mean an immediate TV decrease or increase, respectively, greater than `1e-10` relative to the same method’s ordinary post-observation estimate. Otherwise a scored executed skip is neutral. Whole-stream counts include unscored skips when present. Event classes and rates use the original scoring mask.
- **Reference age m** counts updates since initialization or the most recent trigger. **Jump TV** is TV between the ordinary and applied states. **Full extrapolation TV** is TV from the ordinary state to the unscaled destination. Pooled means use executed events. The saved NPZs retain both destinations and the reference vectors.
- **Skip gaps** are index differences between consecutive executed jumps within a stream. The event table also gives the number of observations strictly between them and the gap since the preceding trigger. **First-skip delay** is measured from the first saved observation of a genuine transition to the first executed skip within that same segment. The optional delay in seconds uses the saved timestamps. A segment without a skip is censored at its end. Delay summaries condition on a skip. Coverage and paired tables show how many transitions contribute.
- **Detector distributions** are measured separately on eligible checks and on executed events for each method’s actual trajectory. Missing history is stored as NaN. The number of eligible checks and actual event overlap are reported alongside the distributions.

## Outputs

| File or directory | Contents |
| --- | --- |
| [RESULTS.md](RESULTS.md) | Numerical comparisons for each split and condition, strict age bins, schedules, subjects, and activities |
| [FINDINGS.md](FINDINGS.md) | Answers to the seven research questions |
| [results/per_recording.csv](results/per_recording.csv), [summary.csv](results/summary.csv), [per_subject.csv](results/per_subject.csv) | All scoring scopes with IAE, PRIAE, exposure, event counts and incidence, and magnitude means |
| [results/per_segment_age.csv](results/per_segment_age.csv), [age_summary.csv](results/age_summary.csv), [per_activity.csv](results/per_activity.csv), [per_activity_age.csv](results/per_activity_age.csv) | Strict age and activity breakdowns with initial, genuine-change, and same-label roles |
| [results/skip_events.csv](results/skip_events.csv) | Every trigger, detector history endpoints, skip status, event effect, reference age, jump/extrapolation size, and within-stream timing |
| [results/skip_schedule.csv](results/skip_schedule.csv), [schedule_summary.csv](results/schedule_summary.csv), [schedule_overlap.csv](results/schedule_overlap.csv), [distributions.csv](results/distributions.csv) | Whole-stream counts, unscored events, first checks and skips, schedule overlap, gap distributions, and distributions of detector checks and executed events |
| [results/transition_timing.csv](results/transition_timing.csv), [timing_summary.csv](results/timing_summary.csv), [paired_timing.csv](results/paired_timing.csv) | First-skip timing, no-skip censoring, history availability, and coverage for strict transition windows |
| `runs/*--w200_t300.npz` | All 36 new trajectories with post-observation estimates and detector/event state. The original input archive and threshold baseline paths are in the frozen manifest. |
| [test_results.txt](test_results.txt), [validation.json](validation.json), [verification.txt](verification.txt) | Unit tests, trajectory checks, source verification, and output readback |

### Figures

Identity-based illustrations use HASC1001 (development) and HASC1010 (validation), with full and first-transition views for clean and noisy. Each aligns TV error, cumulative TV difference versus SLWE, observed categories, exact executed skips, and each partial detector’s statistic and threshold. Vertical boundaries mark the annotations, and the cumulative difference starts at the left edge of the displayed interval.

| Recording | Full sequence | First transition |
| --- | --- | --- |
| HASC1001 clean | [PNG](plots/HASC1001_clean_full.png) | [PNG](plots/HASC1001_clean_first_transition.png) |
| HASC1001 noisy | [PNG](plots/HASC1001_noisy_full.png) | [PNG](plots/HASC1001_noisy_first_transition.png) |
| HASC1010 clean | [PNG](plots/HASC1010_clean_full.png) | [PNG](plots/HASC1010_clean_first_transition.png) |
| HASC1010 noisy | [PNG](plots/HASC1010_noisy_full.png) | [PNG](plots/HASC1010_noisy_first_transition.png) |

Full-cohort figures show [accuracy and skip incidence by segment age](plots/segment_age.png), [beneficial and harmful skips](plots/skip_outcomes.png), [detector statistic distributions](plots/detector_distribution.png), [first-skip coverage](plots/transition_timing.png), and the [direct paired comparison of w=40, θ=.10 and w=200, θ=.30](plots/w40_t100_vs_w200_t300.png).

## Reproduce or verify

Run from the `pearl/` project directory with Python 3.12. On Windows, use `py -3.12 -m venv` to create the environment and invoke its `.venv/Scripts/python.exe`.

```sh
experiment=experiments/hasc_long_window_experiment
python3.12 -m venv "$experiment/.venv"
py="$experiment/.venv/bin/python"
"$py" -m pip install -r "$experiment/requirements.txt"
"$py" -B -m unittest discover -s "$experiment/tests" -v
"$py" -B -m experiments.hasc_long_window_experiment.run verify
```

To reproduce in a fresh directory, replace the last command with the following commands. The `run` stage writes the frozen manifest before generating trajectories and reuses any completed new trajectory from that same manifest when resumed.

```sh
"$py" -B -m experiments.hasc_long_window_experiment.run run --output ./hasc_long_window_reproduction
"$py" -B -m experiments.hasc_long_window_experiment.run verify --output ./hasc_long_window_reproduction
```
