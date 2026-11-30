# Stationary IID calibration

Ten independent seeds per distribution/cardinality, 5,000 observations per run. The baseline p is constant. The trigger is never given p. Both startup-inclusive and post-1,000-observation eligible-decision rates are reported. Resets and overlapping windows make eligible decisions dependent; these frequencies are not independent test sizes. Ten seeds provide only coarse per-run probability estimates.

| r | Distribution | Method | Nominal alpha | Events/1,000 | Events/eligible | Post-burn-in rate | Runs with event |
|---|---|---|---:|---:|---:|---:|---:|
| 3 | uniform | fixed_absolute | None | 56.400 | 0.11482 | 0.11248 | 1.00 |
| 3 | uniform | stationary_delta_a0.01 | 0.01 | 5.040 | 0.00529 | 0.00496 | 1.00 |
| 3 | uniform | stationary_delta_a0.001 | 0.001 | 0.760 | 0.00077 | 0.00076 | 1.00 |
| 3 | uniform | conditional_innovation_a0.01 | 0.01 | 4.140 | 0.00431 | 0.00410 | 1.00 |
| 3 | uniform | conditional_innovation_a0.001 | 0.001 | 0.760 | 0.00077 | 0.00065 | 1.00 |
| 3 | dominant | fixed_absolute | None | 3.680 | 0.00381 | 0.00329 | 1.00 |
| 3 | dominant | stationary_delta_a0.01 | 0.01 | 8.900 | 0.00969 | 0.00950 | 1.00 |
| 3 | dominant | stationary_delta_a0.001 | 0.001 | 4.580 | 0.00479 | 0.00439 | 1.00 |
| 3 | dominant | conditional_innovation_a0.01 | 0.01 | 8.260 | 0.00894 | 0.00903 | 1.00 |
| 3 | dominant | conditional_innovation_a0.001 | 0.001 | 4.080 | 0.00424 | 0.00402 | 1.00 |
| 3 | rare | fixed_absolute | None | 0.200 | 0.00020 | 0.00000 | 1.00 |
| 3 | rare | stationary_delta_a0.01 | 0.01 | 1.340 | 0.00136 | 0.00129 | 1.00 |
| 3 | rare | stationary_delta_a0.001 | 0.001 | 1.280 | 0.00130 | 0.00121 | 1.00 |
| 3 | rare | conditional_innovation_a0.01 | 0.01 | 1.100 | 0.00111 | 0.00124 | 1.00 |
| 3 | rare | conditional_innovation_a0.001 | 0.001 | 1.100 | 0.00111 | 0.00124 | 1.00 |
| 8 | uniform | fixed_absolute | None | 46.240 | 0.07939 | 0.07850 | 1.00 |
| 8 | uniform | stationary_delta_a0.01 | 0.01 | 18.160 | 0.02175 | 0.02074 | 1.00 |
| 8 | uniform | stationary_delta_a0.001 | 0.001 | 6.520 | 0.00694 | 0.00640 | 1.00 |
| 8 | uniform | conditional_innovation_a0.01 | 0.01 | 15.220 | 0.01767 | 0.01691 | 1.00 |
| 8 | uniform | conditional_innovation_a0.001 | 0.001 | 6.000 | 0.00635 | 0.00595 | 1.00 |
| 8 | dominant | fixed_absolute | None | 2.820 | 0.00290 | 0.00261 | 1.00 |
| 8 | dominant | stationary_delta_a0.01 | 0.01 | 27.300 | 0.03626 | 0.03618 | 1.00 |
| 8 | dominant | stationary_delta_a0.001 | 0.001 | 19.860 | 0.02423 | 0.02423 | 1.00 |
| 8 | dominant | conditional_innovation_a0.01 | 0.01 | 26.420 | 0.03472 | 0.03499 | 1.00 |
| 8 | dominant | conditional_innovation_a0.001 | 0.001 | 12.820 | 0.01452 | 0.01443 | 1.00 |
| 8 | rare | fixed_absolute | None | 0.200 | 0.00020 | 0.00000 | 1.00 |
| 8 | rare | stationary_delta_a0.01 | 0.01 | 1.340 | 0.00136 | 0.00129 | 1.00 |
| 8 | rare | stationary_delta_a0.001 | 0.001 | 1.300 | 0.00132 | 0.00124 | 1.00 |
| 8 | rare | conditional_innovation_a0.01 | 0.01 | 1.300 | 0.00132 | 0.00124 | 1.00 |
| 8 | rare | conditional_innovation_a0.001 | 0.001 | 1.300 | 0.00132 | 0.00124 | 1.00 |
| 16 | uniform | fixed_absolute | None | 27.820 | 0.03719 | 0.03664 | 1.00 |
| 16 | uniform | stationary_delta_a0.01 | 0.01 | 39.960 | 0.06256 | 0.05983 | 1.00 |
| 16 | uniform | stationary_delta_a0.001 | 0.001 | 19.980 | 0.02441 | 0.02314 | 1.00 |
| 16 | uniform | conditional_innovation_a0.01 | 0.01 | 32.720 | 0.04649 | 0.04409 | 1.00 |
| 16 | uniform | conditional_innovation_a0.001 | 0.001 | 18.700 | 0.02253 | 0.02151 | 1.00 |
| 16 | dominant | fixed_absolute | None | 2.680 | 0.00275 | 0.00248 | 1.00 |
| 16 | dominant | stationary_delta_a0.01 | 0.01 | 54.800 | 0.10832 | 0.10972 | 1.00 |
| 16 | dominant | stationary_delta_a0.001 | 0.001 | 43.400 | 0.07135 | 0.07309 | 1.00 |
| 16 | dominant | conditional_innovation_a0.01 | 0.01 | 52.680 | 0.10032 | 0.10316 | 1.00 |
| 16 | dominant | conditional_innovation_a0.001 | 0.001 | 27.780 | 0.03712 | 0.03709 | 1.00 |
| 16 | rare | fixed_absolute | None | 0.200 | 0.00020 | 0.00000 | 1.00 |
| 16 | rare | stationary_delta_a0.01 | 0.01 | 1.320 | 0.00134 | 0.00126 | 1.00 |
| 16 | rare | stationary_delta_a0.001 | 0.001 | 1.300 | 0.00132 | 0.00124 | 1.00 |
| 16 | rare | conditional_innovation_a0.01 | 0.01 | 1.300 | 0.00132 | 0.00124 | 1.00 |
| 16 | rare | conditional_innovation_a0.001 | 0.001 | 1.300 | 0.00132 | 0.00124 | 1.00 |

These measurements show why nominal alpha must not be reported as the per-run false-trigger rate. Rare categories, short windows, pseudocount bias and parameter estimation can invalidate normal-tail calibration even under IID input. See THEORETICAL_DERIVATION.md. No calibration result changes the predeclared HASC candidate grid.

Independent ordinary-SLWE Monte Carlo: {'replicates': 30000, 'p': 0.2, 'lambda': 0.99, 'variance_theory': 0.0008040201005025133, 'variance_measured': 0.000784782270403359, 'difference_variance_theory': 0.00013906774273987418, 'difference_variance_measured': 0.00013944995591650658, 'passed': True}. Unit tests also compare exact squared observation weights to all variance formulas.
