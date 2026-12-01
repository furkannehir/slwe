# Dataset diagnostics

    python -m experiments.diagnostics.run

Definitions are in the docstring of `run.py`. Dataset means (30 Nov 2026):

| Dataset | Cramér's V | NMI | 100-obs window accuracy | Majority label share | τ | N_eff | S (median) |
|---|---|---|---|---|---|---|---|
| HASC | 0.36 | 0.20 | 77% | 27% | 3.3 | 64 | 7.4 |
| HAPT | 0.63 | 0.47 | 75% | 19% | 10.0 | 42 | 6.7 |
| CWRU | 0.55 | 0.18 | 99% | 43% | 1.1 | 192 | 10.2 |
| EEG | 0.27 | 0.04 | 62% | 55% | 44 | 4.5 | 1.5 |

**Clusters vs labels.** A cluster is not a label: V is moderate and no category maps one-to-one to an
activity, but a 100-observation histogram identifies the label well above chance on HASC and almost
perfectly on CWRU. On EEG the eye-state label is barely visible in the microstates (62% vs 55% majority).
These per-recording values reproduce the earlier analysis exactly (HASC, CWRU, EEG).

**Dependence.** τ is the variance inflation of SLWE's estimate caused by dependent consecutive categories,
N_eff = (1+λ)/((1−λ)τ) the effective number of independent observations in SLWE's memory, and S the size
of a change in units of SLWE's own wobble. EEG: strong dependence (τ ≈ 44), few effective observations
and changes that hardly stand out (S ≈ 1.5) – the detector cannot tell real changes from wobble.

Note: τ here is a documented re-implementation (lags ≤ 400, pooled over categories and segments). Its
values differ from the rough numbers in our earlier chat analysis (EEG τ ≈ 14, HASC ≈ 1.4), which were not
saved as code; the ordering and the conclusion are the same. With short segments the estimate is biased
low (synthetic, 300-observation regimes: 0.54 instead of 1).
