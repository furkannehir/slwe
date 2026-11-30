# Hellinger-gated partial skipping: HASC results

This experiment adds exactly one fixed Hellinger authorization condition to the original partial-skipping candidate detector. α=0.25, θ=0.05, w=40 and λ=0.99 remain fixed. The estimator formulas and previous implementations are unchanged. No cooldown, adaptive threshold, hysteresis or new change detector is added.

## Causal implementation and rejection semantics

At observation t, after the ordinary SLWE update, the original Cₜ statistic proposes a candidate. P counts the older W observations `[t−2W+1, t−W+1)` and Q the following W observations `[t−W+1, t+1)`, on the saved common category coordinates. Both are divided by W, with no smoothing or scalar use of category IDs. The gate authorizes iff both complete windows exist and H(P,Q)>=τ. H uses the requested square-root formula, with roundoff-only clamping at [0,1]. Raw counts remain independent of estimated probabilities.

The new subclass calls unchanged `PartialSLWESkipping` to produce the ordinary update, candidate and proposed partial jump. On rejection it restores the exact ordinary estimate, the prior reference, counter m+1 and the unreset rolling probability history. The speculative jump cannot affect the next observation. On authorization it keeps the inherited applied estimate and all original resets, even if that jump is numerically zero. The raw-symbol Hellinger windows are never cleared. All rejected candidates are retained; persistent Cₜ crossings can produce candidates on consecutive observations.

The first possible original candidate is t=39. W=10/20 already have complete H windows then; W=40 needs 80 observations, so candidates before t=79 are rejected without state resets. Warm-up occurs once per recording, not after each skip. Explicitly disabling the gate bypasses warm-up and reproduces ungated partial skipping exactly. τ=0 with the gate enabled still requires complete windows and is therefore a different control.

## Subject grouping and selection

Development subjects are person101–104 (nine recordings), validation subjects person105–107 (nine recordings). Both clean/noisy versions of each recording remain with their subject. These recordings appeared in earlier research; this is exploratory subject-grouped validation, not independent external confirmation. Saved per-recording clustering and noise are inherited and never refitted.

One global H configuration is selected on development subjects only. Recording IAE is pooled within each subject/condition before computing PRIAE; subjects receive equal weight and clean/noisy are paired conditions. Primary eligibility requires material jump activity >=1% of ungated activity in each condition, positive first100 subject-mean PRIAE retaining at least 50% of the ungated benefit, and better full subject-mean PRIAE than ungated in both conditions. A full/first100 Pareto frontier is formed, then the highest full PRIAE is selected with deterministic tie breaks. Explicit diagnostic fallbacks are recorded. No weighted combination of full and early error is used.

After that choice is frozen, all 15 validation-grid cells are calculated to provide complete exploratory sensitivity results. They are not used to reselect a winner. The primary selected comparison is the predeclared choice, not the most favorable validation cell. No CWRU data are used for H-parameter selection.

## References, metrics and aggregation

TV is half-L1 error after the update and any authorized jump; IAE sums TV. PRIAE = 100×(SLWE IAE−method IAE)/SLWE IAE; positive is better. Targets are the saved clean empirical distributions for annotated segments in both conditions, not known instantaneous probabilities. Activity labels, boundaries, targets, timestamps and eligible masks are used offline only. Unannotated observations are processed but not scored.

First100/500 windows start at the annotated boundary, truncate at the next inherited regime end/recording end and use unchanged eligible masks. Outside100/500 exclude those window unions and the first 500 initialization samples. Initialization-excluded scores do not restart the estimator. All methods share exact input and scoring fingerprints. Pooled tables sum IAE; per-subject and equal-subject summaries are also saved. Clean/noisy and repeated recordings are not independent samples.

Candidate triggers are per-observation proposals on each method’s own trajectory. Authorized events include zero jumps; executed skips require exact nonzero displacement. Material skips additionally require TV jump >1e−12 as an offline diagnostic, never an authorization gate. Beneficial/harmful classes use actual immediate TV changes outside ±1e−12 and exclude unscored events. Their percentages divide by scored executed skips. Jump means divide by authorized events. Rejected candidates cause zero actual jump/error change; proposed rejected jumps are not counted as observed beneficial/harmful skips.

Coverage means at least one authorization within a first100 activity window; material coverage is reported separately. Delays are relative to annotations, conditional on an event in that window, with misses retained rather than replaced by zero. Offset 0 is the first post-change observation. A labeled activity change need not change the categorical distribution; an event outside a window need not be a false alarm. Contiguous H windows and consecutive candidates are temporally dependent. No IID false-alarm probability is claimed.

## development: HASC clean

| Method | W | τ | Full IAE | Full PRIAE % | First100 IAE | First100 % | First500 IAE | First500 % | Outside500 IAE | Outside500 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | — | 10040.070 | 0.000 | 2831.555 | 0.000 | 5938.984 | 0.000 | 3614.160 | 0.000 |
| original | — | — | 36529.424 | -263.836 | 3390.102 | -19.726 | 15567.794 | -162.129 | 19276.261 | -433.354 |
| partial | — | — | 10377.054 | -3.356 | 2527.507 | 10.738 | 5591.380 | 5.853 | 4315.344 | -19.401 |
| H10_tau05 | 10.000 | 0.050 | 10584.680 | -5.424 | 2670.813 | 5.677 | 5883.395 | 0.936 | 4222.959 | -16.845 |
| H10_tau10 | 10.000 | 0.100 | 10583.791 | -5.416 | 2670.713 | 5.680 | 5881.768 | 0.963 | 4223.601 | -16.863 |
| H10_tau15 | 10.000 | 0.150 | 10580.580 | -5.384 | 2669.129 | 5.736 | 5879.240 | 1.006 | 4223.335 | -16.855 |
| H10_tau20 | 10.000 | 0.200 | 10575.213 | -5.330 | 2664.338 | 5.906 | 5871.152 | 1.142 | 4226.046 | -16.930 |
| H10_tau30 | 10.000 | 0.300 | 10558.474 | -5.163 | 2667.548 | 5.792 | 5873.642 | 1.100 | 4202.901 | -16.290 |
| H20_tau05 | 20.000 | 0.050 | 10563.937 | -5.218 | 2619.407 | 7.492 | 5802.269 | 2.302 | 4282.035 | -18.479 |
| H20_tau10 | 20.000 | 0.100 | 10562.274 | -5.201 | 2618.951 | 7.508 | 5801.715 | 2.311 | 4280.926 | -18.449 |
| H20_tau15 | 20.000 | 0.150 | 10559.341 | -5.172 | 2616.611 | 7.591 | 5797.855 | 2.376 | 4281.852 | -18.474 |
| H20_tau20 | 20.000 | 0.200 | 10553.175 | -5.111 | 2623.805 | 7.337 | 5809.938 | 2.173 | 4264.269 | -17.988 |
| H20_tau30 | 20.000 | 0.300 | 10513.191 | -4.712 | 2634.731 | 6.951 | 5815.080 | 2.086 | 4217.839 | -16.703 |
| H40_tau05 | 40.000 | 0.050 | 10465.287 | -4.235 | 2548.703 | 9.989 | 5660.431 | 4.690 | 4310.942 | -19.279 |
| H40_tau10 | 40.000 | 0.100 | 10465.958 | -4.242 | 2550.252 | 9.935 | 5661.612 | 4.670 | 4309.833 | -19.249 |
| H40_tau15 | 40.000 | 0.150 | 10454.325 | -4.126 | 2552.623 | 9.851 | 5665.927 | 4.598 | 4293.842 | -18.806 |
| H40_tau20 | 40.000 | 0.200 | 10466.126 | -4.244 | 2565.604 | 9.392 | 5689.077 | 4.208 | 4280.682 | -18.442 |
| H40_tau30 | 40.000 | 0.300 | 10431.424 | -3.898 | 2595.528 | 8.336 | 5730.708 | 3.507 | 4204.851 | -16.344 |

### Trigger and authorization diagnostics

| Method | Candidates | Authorized | Rejected | Executed | Material | Warm-up rejects | Beneficial | Harmful | Harmful % | Mean jump TV | Max jump TV | First100 auth coverage % | Material coverage % | Mean auth delay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 0.000 | 0.000 | 0.000 | 0.000 | — |
| original | 6825 | 6825 | 0 | 6825 | 6825 | 0 | 3235 | 3507 | 51.400 | 0.506 | 0.904 | 77.083 | 77.083 | 17.378 |
| partial | 1929 | 1929 | 0 | 1929 | 1929 | 0 | 468 | 1461 | 75.739 | 0.049 | 0.150 | 96.875 | 96.875 | 24.699 |
| H10_tau05 | 8235 | 1786 | 6449 | 1786 | 1786 | 0 | 381 | 1405 | 78.667 | 0.048 | 0.147 | 75.000 | 75.000 | 29.833 |
| H10_tau10 | 8257 | 1786 | 6471 | 1786 | 1786 | 0 | 381 | 1405 | 78.667 | 0.048 | 0.147 | 75.000 | 75.000 | 29.847 |
| H10_tau15 | 8289 | 1783 | 6506 | 1783 | 1783 | 0 | 379 | 1404 | 78.744 | 0.048 | 0.147 | 75.000 | 75.000 | 29.875 |
| H10_tau20 | 8289 | 1782 | 6507 | 1782 | 1782 | 0 | 375 | 1407 | 78.956 | 0.048 | 0.147 | 75.000 | 75.000 | 29.597 |
| H10_tau30 | 9695 | 1741 | 7954 | 1741 | 1741 | 0 | 355 | 1386 | 79.609 | 0.048 | 0.147 | 72.917 | 72.917 | 28.986 |
| H20_tau05 | 4748 | 1863 | 2885 | 1863 | 1863 | 0 | 420 | 1443 | 77.456 | 0.049 | 0.150 | 81.250 | 81.250 | 25.051 |
| H20_tau10 | 4753 | 1863 | 2890 | 1863 | 1863 | 0 | 420 | 1443 | 77.456 | 0.049 | 0.150 | 81.250 | 81.250 | 25.231 |
| H20_tau15 | 4769 | 1859 | 2910 | 1859 | 1859 | 0 | 417 | 1442 | 77.569 | 0.049 | 0.150 | 81.250 | 81.250 | 26.115 |
| H20_tau20 | 5149 | 1845 | 3304 | 1845 | 1845 | 0 | 416 | 1429 | 77.453 | 0.048 | 0.150 | 80.208 | 80.208 | 27.260 |
| H20_tau30 | 6694 | 1793 | 4901 | 1793 | 1793 | 0 | 412 | 1381 | 77.022 | 0.048 | 0.150 | 79.167 | 79.167 | 27.474 |
| H40_tau05 | 3021 | 1898 | 1123 | 1898 | 1898 | 350 | 443 | 1455 | 76.660 | 0.049 | 0.150 | 91.667 | 91.667 | 24.705 |
| H40_tau10 | 3132 | 1893 | 1239 | 1893 | 1893 | 350 | 444 | 1449 | 76.545 | 0.049 | 0.150 | 91.667 | 91.667 | 25.102 |
| H40_tau15 | 3475 | 1871 | 1604 | 1871 | 1871 | 350 | 447 | 1424 | 76.109 | 0.049 | 0.150 | 91.667 | 91.667 | 25.795 |
| H40_tau20 | 4547 | 1823 | 2724 | 1823 | 1823 | 350 | 434 | 1389 | 76.193 | 0.049 | 0.150 | 87.500 | 87.500 | 25.179 |
| H40_tau30 | 7772 | 1670 | 6102 | 1670 | 1670 | 350 | 366 | 1304 | 78.084 | 0.049 | 0.149 | 86.458 | 86.458 | 27.120 |

## development: HASC noisy

| Method | W | τ | Full IAE | Full PRIAE % | First100 IAE | First100 % | First500 IAE | First500 % | Outside500 IAE | Outside500 % |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | — | 16141.159 | 0.000 | 2833.684 | 0.000 | 8636.312 | 0.000 | 6776.432 | 0.000 |
| original | — | — | 36970.430 | -129.044 | 3346.456 | -18.096 | 16298.167 | -88.717 | 19102.838 | -181.901 |
| partial | — | — | 16170.975 | -0.185 | 2589.733 | 8.609 | 8344.068 | 3.384 | 7146.853 | -5.466 |
| H10_tau05 | 10.000 | 0.050 | 16179.310 | -0.236 | 2590.453 | 8.584 | 8349.924 | 3.316 | 7149.331 | -5.503 |
| H10_tau10 | 10.000 | 0.100 | 16178.741 | -0.233 | 2590.002 | 8.599 | 8349.717 | 3.318 | 7148.877 | -5.496 |
| H10_tau15 | 10.000 | 0.150 | 16180.310 | -0.243 | 2589.442 | 8.619 | 8350.021 | 3.315 | 7148.886 | -5.496 |
| H10_tau20 | 10.000 | 0.200 | 16175.216 | -0.211 | 2589.740 | 8.609 | 8348.519 | 3.332 | 7144.130 | -5.426 |
| H10_tau30 | 10.000 | 0.300 | 16192.404 | -0.317 | 2598.030 | 8.316 | 8356.894 | 3.235 | 7142.903 | -5.408 |
| H20_tau05 | 20.000 | 0.050 | 16170.734 | -0.183 | 2589.699 | 8.610 | 8344.013 | 3.385 | 7146.666 | -5.464 |
| H20_tau10 | 20.000 | 0.100 | 16169.709 | -0.177 | 2589.101 | 8.631 | 8342.573 | 3.401 | 7146.283 | -5.458 |
| H20_tau15 | 20.000 | 0.150 | 16170.998 | -0.185 | 2591.185 | 8.558 | 8342.598 | 3.401 | 7147.245 | -5.472 |
| H20_tau20 | 20.000 | 0.200 | 16179.366 | -0.237 | 2594.648 | 8.436 | 8350.738 | 3.307 | 7147.338 | -5.473 |
| H20_tau30 | 20.000 | 0.300 | 16233.466 | -0.572 | 2615.005 | 7.717 | 8394.937 | 2.795 | 7146.646 | -5.463 |
| H40_tau05 | 40.000 | 0.050 | 16194.232 | -0.329 | 2590.669 | 8.576 | 8347.101 | 3.349 | 7144.303 | -5.429 |
| H40_tau10 | 40.000 | 0.100 | 16191.271 | -0.310 | 2591.760 | 8.537 | 8345.056 | 3.372 | 7143.958 | -5.424 |
| H40_tau15 | 40.000 | 0.150 | 16194.737 | -0.332 | 2595.403 | 8.409 | 8352.111 | 3.291 | 7140.600 | -5.374 |
| H40_tau20 | 40.000 | 0.200 | 16203.493 | -0.386 | 2613.001 | 7.788 | 8377.048 | 3.002 | 7122.298 | -5.104 |
| H40_tau30 | 40.000 | 0.300 | 16271.021 | -0.805 | 2664.695 | 5.964 | 8478.226 | 1.830 | 7085.767 | -4.565 |

### Trigger and authorization diagnostics

| Method | Candidates | Authorized | Rejected | Executed | Material | Warm-up rejects | Beneficial | Harmful | Harmful % | Mean jump TV | Max jump TV | First100 auth coverage % | Material coverage % | Mean auth delay |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | 0 | 0 | 0 | 0 | 0 | 0 | 0 | 0 | — | 0.000 | 0.000 | 0.000 | 0.000 | — |
| original | 7326 | 7326 | 0 | 7326 | 7326 | 0 | 3426 | 3874 | 52.895 | 0.464 | 0.904 | 91.667 | 91.667 | 12.545 |
| partial | 1953 | 1953 | 0 | 1953 | 1953 | 0 | 719 | 1233 | 63.166 | 0.043 | 0.132 | 98.958 | 98.958 | 26.589 |
| H10_tau05 | 2049 | 1949 | 100 | 1949 | 1949 | 0 | 712 | 1236 | 63.450 | 0.043 | 0.132 | 98.958 | 98.958 | 27.284 |
| H10_tau10 | 2060 | 1948 | 112 | 1948 | 1948 | 0 | 713 | 1234 | 63.380 | 0.043 | 0.132 | 98.958 | 98.958 | 27.295 |
| H10_tau15 | 2156 | 1945 | 211 | 1945 | 1945 | 0 | 704 | 1240 | 63.786 | 0.043 | 0.132 | 98.958 | 98.958 | 27.537 |
| H10_tau20 | 2208 | 1940 | 268 | 1940 | 1940 | 0 | 704 | 1235 | 63.693 | 0.043 | 0.132 | 98.958 | 98.958 | 28.284 |
| H10_tau30 | 3031 | 1896 | 1135 | 1896 | 1896 | 0 | 670 | 1225 | 64.644 | 0.043 | 0.128 | 98.958 | 98.958 | 29.295 |
| H20_tau05 | 1958 | 1953 | 5 | 1953 | 1953 | 0 | 719 | 1233 | 63.166 | 0.043 | 0.132 | 98.958 | 98.958 | 26.621 |
| H20_tau10 | 2002 | 1950 | 52 | 1950 | 1950 | 0 | 722 | 1227 | 62.955 | 0.043 | 0.132 | 98.958 | 98.958 | 26.737 |
| H20_tau15 | 2071 | 1947 | 124 | 1947 | 1947 | 0 | 709 | 1237 | 63.566 | 0.043 | 0.132 | 98.958 | 98.958 | 26.611 |
| H20_tau20 | 2365 | 1921 | 444 | 1921 | 1921 | 0 | 702 | 1218 | 63.438 | 0.042 | 0.132 | 97.917 | 97.917 | 28.617 |
| H20_tau30 | 3973 | 1823 | 2150 | 1823 | 1823 | 0 | 642 | 1180 | 64.764 | 0.042 | 0.132 | 96.875 | 96.875 | 29.753 |
| H40_tau05 | 2287 | 1942 | 345 | 1942 | 1942 | 331 | 715 | 1226 | 63.163 | 0.042 | 0.132 | 98.958 | 98.958 | 26.568 |
| H40_tau10 | 2384 | 1933 | 451 | 1933 | 1933 | 331 | 720 | 1212 | 62.733 | 0.042 | 0.132 | 98.958 | 98.958 | 26.589 |
| H40_tau15 | 2848 | 1909 | 939 | 1909 | 1909 | 331 | 699 | 1208 | 63.346 | 0.042 | 0.132 | 97.917 | 97.917 | 28.011 |
| H40_tau20 | 4098 | 1830 | 2268 | 1830 | 1830 | 331 | 663 | 1166 | 63.751 | 0.042 | 0.132 | 95.833 | 95.833 | 27.011 |
| H40_tau30 | 9650 | 1528 | 8122 | 1528 | 1528 | 331 | 530 | 996 | 65.269 | 0.041 | 0.132 | 86.458 | 86.458 | 27.675 |

