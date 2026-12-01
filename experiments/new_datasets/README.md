# A new dataset: HAPT (no tuning)

Run on 30 Nov 2026. The skipping settings were chosen on HASC and CWRU development data
(`heldout_full_skipping/results/selection.json`) before HAPT was downloaded, so this is a
genuinely held-out test. Nothing was tuned here.

## Data

HAPT is prepared with the HASC protocol (`datasets/prepare/common.py`): the raw 3-axis accelerometer of
each recording, BKMeans (m=4, random_state=0), K = lowest Davies–Bouldin index over 4–10 (this search
reproduces 15 of HASC's 18 K values; the HASC clusters themselves are reproduced exactly for a given K).
Noisy = the HASC raw-signal noise at 20%.

| | HAPT (UCI 341) |
|---|---|
| Sensor | smartphone on the waist, 50 Hz, g |
| Recordings | 61 from 30 people |
| Labels | 6 activities + 6 postural transitions |
| Annotated changes | 1,078 |
| Scored share | 73% (unlabelled samples between intervals are not scored) |
| K | 4–10 (25 recordings K=4) |

## Results

λ = 0.99, full skipping; PRIAE pooled over recordings; random timing = same number of skips at random
times, 10 repeats; F1 as in `heldout_full_skipping` (0–200 observations, first 500 excluded).

| Dataset | Setting | PRIAE | Random timing | F1 (random) | Skips / 1,000 | Improved |
|---|---|---|---|---|---|---|
| HAPT clean | HASC choice (w=80, θ=0.175) | **+12.68%** | +1.53% | 0.45 (0.24) | 2.2 | 59 / 61 |
| HAPT 20% noise | HASC choice | **+4.87%** | +0.48% | 0.46 (0.24) | 1.9 | 59 / 61 |
| HAPT clean | CWRU choice (w=40, θ=0.15) | +10.45% | +1.63% | 0.35 (0.24) | 2.3 | 56 / 61 |
| HAPT clean | w=120, θ=0.25 | +9.81% | +0.88% | 0.54 (0.24) | 1.7 | 60 / 61 |
| HAPT clean | paper setting (w=10, θ=0.025) | −80.22% | – | 0.04 | 30.0 | 4 / 61 |

Full table: `results/summary.csv`; per recording: `results/runs.csv`; per activity: `results/activity_breakdown.csv`.

* **HAPT confirms the HASC/CWRU result on new data**: every long-window setting helps, nearly every
  recording improves, the gain is 6–11 times the random-timing control, and the skips land after real
  changes about twice as often as random skips.
* In HAPT the gain comes from the static postures after a transition (lying +50%, standing +52%,
  sitting +42%); the 2–5-second transitions themselves get slightly worse (−1% to −13%).

## Noise

HASC setting, raw-signal noise, three noise draws per ratio (`results/noise_summary.csv`; no
random-timing control in this sweep):

| ω | 0 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 |
|---|---|---|---|---|---|---|---|---|
| Changed categories | 0% | 7% | 14% | 21% | 28% | 36% | 43% | 50% |
| PRIAE | +12.68% | +7.72% | +4.83% | +3.24% | +2.36% | +1.72% | +1.19% | +0.71% |
| Skips / 1,000 | 2.2 | 2.1 | 1.9 | 1.8 | 1.6 | 1.3 | 1.1 | 0.8 |

HAPT keeps a gain much longer than HASC (which reaches 0 at ω = 0.6).

## Takeaway for the paper

The long-window settings chosen on HASC and CWRU transfer to a new dataset, new device and new people
without any retuning.

    python -m experiments.new_datasets.run              # everything (~10 min)
    python -m experiments.new_datasets.run activities   # only the per-activity breakdown
    python -m experiments.new_datasets.run noise        # PRIAE against the noise ratio (~5 min)
