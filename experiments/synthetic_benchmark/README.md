# Synthetic benchmark

Three regimes of 300 observations, K = 3, probabilities
(0.8, 0.15, 0.05) → (0.1, 0.8, 0.1) → (0.15, 0.1, 0.75); seeds 2000–2029; noisy = 20% category replacement.
λ = 0.99 for SLWE and skipping (w = 10, θ = 0.025). SLWE-ALM and Hammer–Yazidi use the settings in
`experiments/methods.py` and run only when `external/` has them.

    python -m experiments.synthetic_benchmark.run

Results (30 Nov 2026, identical to the old `four_method` runs to 1e-13):

| Condition | Method | Pooled PRIAE | Mean per-seed PRIAE | Transition PRIAE (first 100) | Seeds better than SLWE |
|---|---|---|---|---|---|
| clean | skipping | **+58.52%** | +58.49% | +63.42% | 30 / 30 |
| noisy | skipping | **+36.24%** | +36.34% | +51.73% | 30 / 30 |
| clean | SLWE-ALM | +53.80% | +53.81% | +50.60% | 30 / 30 |
| noisy | SLWE-ALM | +32.84% | +32.93% | +35.39% | 30 / 30 |
| clean | Hammer–Yazidi | +1.12% | +1.02% | −8.89% | 24 / 30 |
| noisy | Hammer–Yazidi | +3.20% | +3.21% | −8.84% | 28 / 30 |

"Pooled" divides summed IAEs; "mean" averages the per-seed PRIAE. Use one consistently in the paper.
