# Full skipping with a long detector window: held-out check, F1 and noise ratio

First run on 24 Nov 2026 in the old project; ported and re-run on 30 Nov 2026 with identical numbers.
This is exploratory: all recordings were looked at in earlier studies.

## Question

Full skipping with the synthetic setting (w=10, θ=0.025) is far worse than SLWE on real data (HASC −255%,
CWRU −211%). A much longer detector window and a higher threshold (e.g. w=120, θ=0.25) looked clearly
positive on HASC. Is that real, or only tuning on the evaluation recordings / skipping less?

## Protocol

* Estimator: full skipping (`slwe.run_skipping`, α=1), λ=0.99. The core package is tested to reproduce the
  original `pearl/skipping.py` bit for bit (`tests/test_core.py`).
* Grid: w ∈ {40, 60, 80, 100, 120, 140, 160, 200} × θ ∈ {0.15, 0.175, 0.2, 0.225, 0.25, 0.275, 0.3, 0.35}.
* Selection on development data only, rule fixed before evaluation:
  * HASC: subjects 101–104, maximise the mean of clean and 20%-noise pooled PRIAE → **w=80, θ=0.175**
  * CWRU: loads 0/1 HP, maximise pooled PRIAE → **w=40, θ=0.15**
* Held-out: HASC subjects 105–107 (9 recordings), CWRU 2/3 HP (14 scenarios), EEG (one recording).
* Random-timing control: the same number of skips per input at random times (at least w apart, the same
  jump formula and reference reset), 30 repeats. It separates good timing from simply skipping less.
* Scoring: pooled IAE against the clean offline reference; PRIAE = 100·(IAE_SLWE − IAE_skipping)/IAE_SLWE.
* Detection F1 (added 30 Nov): each skip is treated as a change detection. A skip detects an annotated change
  if it comes 0–200 observations after it; matching is one-to-one; changes and skips in the first 500
  observations are left out. Pooled over inputs: F1 = 2·matched / (skips + changes). The random-timing
  control gets the same F1.

## Held-out results

| Input | Setting (chosen on development data) | PRIAE | Random timing, mean / best of 30 | F1 (random) | Skips / 1,000 | Improved |
|---|---|---|---|---|---|---|
| HASC clean | w=80, θ=0.175 | **+5.27%** | +0.43% / +1.36% | 0.47 (0.24) | 1.9 | 9 / 9 |
| HASC 20% noise | w=80, θ=0.175 | **+2.37%** | +0.19% / +0.50% | 0.50 (0.21) | 1.4 | 9 / 9 |
| CWRU | w=40, θ=0.15 | **+3.87%** | +0.07% / +0.31% | 0.33 (0.03) | 0.18 | 14 / 14 |
| CWRU | HASC choice (w=80, θ=0.175) | +2.38% | +0.02% / +0.16% | 0.50 (0.05) | 0.21 | 14 / 14 |
| EEG | HASC choice | **−22.75%** | −15.68% / −12.88% | 0.28 (0.29) | 8.4 | – |
| EEG | CWRU choice | −34.87% | −20.67% / −18.12% | 0.24 (0.24) | 10.1 | – |

* On HASC and CWRU the chosen settings improve every held-out input and are far above random timing at the
  same skip count: the detector's timing, not just a lower skip rate, produces the gain.
* The settings transfer between HASC and CWRU. w=120, θ=0.25 (picked earlier with all HASC data) also holds:
  HASC clean +3.25%, noisy +1.10%, CWRU +1.60%, all inputs improved.
* F1 tells the same story: on HASC and CWRU the skips land after real changes about two (HASC) to ten (CWRU)
  times more often than random skips; on EEG they match random timing exactly.
* EEG is negative for all 64 settings (`results/grid_summary.csv`); the best possible EEG result is 0, i.e.
  no skips. On EEG the detector is even worse than random timing.

## Noise ratio

Same held-out inputs and chosen settings; 3 noise draws per rate (10 random-timing repeats each).
HASC uses the thesis raw-signal noise (seed 261271 + replicate; 0.20 / replicate 0 equals the saved noisy
data). CWRU, EEG and synthetic use category replacement noise; for CWRU and EEG this is hypothetical,
no noise was added to them in the thesis. Full table: `results/noise_summary.csv`; interactive figure:
`results/noise_priae.html`.

PRIAE (%):

| Noise rate ω | 0 | 0.05 | 0.1 | 0.2 | 0.3 | 0.4 | 0.5 | 0.6 | 0.7 |
|---|---|---|---|---|---|---|---|---|---|
| HASC (w=80, θ=0.175) | 5.27 | 4.70 | 3.88 | 2.23 | 1.19 | 0.61 | 0.18 | 0.00 | 0.00 |
| CWRU (w=40, θ=0.15) | 3.87 | 3.45 | 2.80 | 1.71 | 0.99 | 0.49 | 0.08 | 0.02 | 0.00 |
| EEG (w=80, θ=0.175) | −22.75 | −21.43 | −19.22 | −14.04 | −7.85 | −2.99 | −0.31 | −0.04 | 0.00 |
| Synthetic (w=80, θ=0.175) | 22.57 | 24.08 | 21.29 | 10.90 | 2.11 | 0.15 | 0.00 | 0.00 | 0.00 |
| Synthetic, paper setting (w=10, θ=0.025) | 58.52 | 54.89 | 48.55 | 35.50 | 25.11 | 16.57 | 8.78 | 3.18 | −2.28 |

Share of categories actually changed by the noise: equal to ω for category replacement; for HASC raw-signal
noise 3.9%, 7.8%, 15.5%, 23.3%, 31.1%, 38.9%, 46.6%, 54.5% at ω = 0.05 … 0.7.

* The benefit shrinks steadily with noise on every dataset where skipping helps, and the detector fires less
  (HASC 1.9 → 0.03 skips per 1,000). At ω = 0.2 HASC keeps +2.2% and CWRU +1.7%.
* EEG approaches 0 from below only because skipping stops firing (8.4 → 0.02 skips per 1,000).
* On synthetic data the long-window setting is weaker than the paper setting (22.6% vs 58.5% clean) and
  fades out by ω ≈ 0.4: a long window waits for changes that the short synthetic regimes and noise hide.

## Caveats

* HASC held-out data is three subjects. CWRU scenarios reuse the same recordings; all loads were examined
  before. The single EEG recording cannot support general claims.
* Real-data references are clean per-segment frequencies (offline, constant within a segment).
* Noise rates are not comparable across mechanisms: HASC ω disturbs raw rows, the others replace categories.

## Files

* `run.py` – everything above; `python -m experiments.heldout_full_skipping.run [grid|select|heldout|noise]`
* `results/grid.csv`, `grid_summary.csv` – all settings, all inputs (clean HASC/CWRU/EEG and 20%-noise HASC)
* `results/selection.json` – the development-only choices and rules
* `results/heldout_runs.csv`, `heldout_summary.csv` – held-out inputs, random-timing control and F1
* `results/noise_runs.csv`, `noise_summary.csv`, `noise_priae.html` – the noise sweep
