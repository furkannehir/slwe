# Paper setting on real data

SLWE and skipping with the synthetic setting (λ = 0.99, w = 10, θ = 0.025, no tuning) on HASC (18
recordings, clean and 20% raw-signal noise), CWRU (28 scenarios) and EEG (one recording); plus SLWE-ALM
and Hammer–Yazidi when available. Scored against the clean per-segment category frequencies.

    python -m experiments.real_data.run

Results (30 Nov 2026, identical to the old `hasc_realworld` / `emc_realworld` runs):

| Dataset | Skipping, pooled PRIAE | Mean PRIAE | Inputs better than SLWE |
|---|---|---|---|
| HASC clean | −254.85% | −253.02% | 0 / 18 |
| HASC 20% noise | −115.18% | −116.01% | 0 / 18 |
| CWRU | −211.04% | −216.78% | 0 / 28 |
| EEG | −68.14% | −68.14% | 0 / 1 |

SLWE-ALM (pooled PRIAE): HASC −33.06%, HASC noisy −11.01%, CWRU −88.98%, EEG −36.23%.
Hammer–Yazidi: HASC +6.62%, HASC noisy −0.34%, CWRU +41.87%, EEG +4.07%. The HASC ALM and
Hammer–Yazidi values equal the old `hasc_realworld` runs; CWRU/EEG had not been run with them before.

The short window fires constantly on real data (dependent observations inside a regime). See
`heldout_full_skipping/` for the long-window setting that does help on HASC and CWRU.
