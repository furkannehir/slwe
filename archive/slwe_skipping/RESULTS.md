# Initial validation results

Executed with the supplied `config.json`: seed 1123, retention lambda=0.99,
theta=0.025, three 300-observation regimes, uniform initialization and a
100-observation transition window. Both estimators and every w use the same
900 observations. This is one reproducible diagnostic case, not a statistical
performance claim or a tuned parameter recommendation.

All 14 automated tests passed. Ordinary updates matched the upstream SLWE
recurrence exactly. In the five-window run, the largest discrepancy from the
independent weighted-observation oracle was 2.56e-15. The upstream estimator,
generator and existing systematic pipeline files were unchanged.

Baseline IAE was **168.7286** and baseline transition IAE was **84.8795**.

| w | Skip IAE | PRIAE (%) | Skip transition IAE | Skips | Mean first-skip delay | Invalid predictions |
| --- | --- | --- | --- | --- | --- | --- |
| 5 | 80.5536 | 52.2585 | 30.1317 | 9 | 2.5 | 0 |
| 10 | 59.4786 | 64.7489 | 24.9435 | 13 | 2.0 | 0 |
| 20 | 91.4198 | 45.8184 | 36.8055 | 25 | 2.5 | 0 |
| 40 | 100.6664 | 40.3383 | 49.9100 | 17 | 7.0 | 0 |
| 80 | 125.8691 | 25.4014 | 71.7807 | 11 | 30.0 | 0 |

Both changes had a subsequent skip within their regime for every w. This temporal
association does not prove that the skip detected the change, nor that the first
skip removed all tracking lag. For sanity w=20 the first-skip delays were 2 and 3
observations. Startup and stationary-period skips also occurred.

No prediction or post-update estimate violated the probability checks at absolute
tolerance 1e-10. **Eleven events** across the five w runs had raw negative
components within numerical tolerance; counts for w=[5,10,20,40,80] were
[3,2,3,2,1]. The smallest component was -1.4433e-15 (w=5, t=607). No prediction
had a component above one. Maximum absolute sum error was 3.5528e-15. All raw
values and flags are saved unchanged. The w=20 sanity run is the same case as the
w=20 sensitivity row, not an independent replication.

The invalid-state handling test deliberately corrupted a reference and confirmed
that a warning is emitted and the invalid vector is recorded/applied without
clipping or normalization. That injected failure is not an observed experiment
overshoot.

Generated evidence is under
`test/systematic_tests/multinomial/batch_output/slwe_skipping/`:

- `sanity/experiment_files/w_20.json` and `sanity/figures/w_20.png` / `.pdf`.
- `sensitivity/experiment_files/w_*.json`, `sensitivity/summary.json`,
  `sensitivity/run_logs.csv`, and `sensitivity/figures/sensitivity.png` / `.pdf`.
- Each stage has the exact config, environment versions and source hashes.
- `sanity_initial/` preserves the first run before the plotting-only adjustment
  to show isolated C_t points and keep Matplotlib's cache local.

The observed relationship is not monotonic: w=10 had lower IAE than w=5, and
w=20 had more skips than either. Follow up with paired seeds and a stationary
control before interpreting w as a sensitivity/stability tradeoff. No larger
sweeps or adaptive PeARL baseline were added.

See [README.md](README.md) for exact setup, sanity, sensitivity and rerun commands,
all parameter definitions, artifact schemas and timestamp conventions.
