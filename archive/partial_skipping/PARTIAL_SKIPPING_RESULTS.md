# Partial skipping results

This is a controlled exploratory sweep of jump magnitude, with the original threshold detector unchanged. Every requested α is reported. No α was selected or tuned using these results. CWRU loads 2/3 HP have been examined before and do not constitute independent confirmation.

## Protocol

`p_new = p_t + α(p_skip − p_t)`, with the inherited full destination `p_skip = p_ref + (p_t − p_ref)/(1 − λ^m)`. All runs use λ=0.99, w=10, θ=0.025, uniform initialization and the same saved observations. The subclass calls the frozen original update/trigger code, then replaces only the triggered destination. It sets the next reference to the applied partial estimate; m resets to zero and the original history is cleared. The conventional recurrence, statistic, threshold, lookback convention and safeguards are unchanged. α=1 is the exact original implementation, including legacy event fields. No clipping or normalization is added.

The reference, m and history still reset when α=0 triggers. They do not enter the ordinary SLWE recurrence, so α=0 reproduces conventional SLWE bit for bit. Such events are detector triggers, not executed jumps. An executed jump means any nonzero applied displacement (exact floating-point comparison); immediate beneficial/harmful classification uses TV changes beyond ±1e−12. Mean jump magnitude is event-weighted over all detector triggers, including zero jumps; maximum is over all triggers. Both TV (half-L1) and Linf jumps are saved.

TV is half the L1 distance after the observation update (and after a triggered jump). IAE is its sum, with no time rescaling. PRIAE = 100 × (SLWE IAE − method IAE) / SLWE IAE; positive is better. Real-data references are offline empirical frequencies for annotated segments, never true instantaneous distributions. Synthetic references are the inherited latent clean generating probabilities, including the noisy condition. No reference, annotation or future observation enters an estimator.

Windows start at the true annotated change, include that post-observation estimate, and stop after 100/500 observations or at the next annotated regime end/sequence end. Every α uses identical masks. HASC unannotated observations are processed and excluded from scoring; its references remain those computed from clean observations, including in the noisy condition. CWRU artificial boundaries are at 6000 and, where applicable, 12000. EEG eye-state annotations are scoring anchors, not guaranteed categorical-distribution changes. Synthetic regimes have length 300, so the nominal 500 window has only 300 observations per transition. EEG short segments are likewise truncated.

Aggregation below sums IAE across sequences and computes PRIAE from the pooled IAE sums. Mean TV divides pooled IAE by pooled scored observations. This weights longer sequences more; `summary.csv` also includes equal-sequence mean TV and mean per-sequence PRIAE. Jump means weight events, not sequences. No confidence intervals or independent-scenario significance tests are claimed: CWRU scenarios reuse recordings; HASC clean/noisy are paired; synthetic clean/noisy reuse seeds; EEG is one sequence.

## All datasets and α values

SLWE is listed separately from α=0 to expose both trajectory equivalence and different trigger counts. CWRU development, exploratory evaluation and combined scenarios are all shown. Full original skipping is α=1.

### CWRU: 0/1 HP development

| Method | α | Mean TV | Pooled IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Triggers | Jumps | Mean jump TV | Max jump TV | Beneficial | Harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | 0.085 | 17287.576 | 0.000 | 665.932 | 0.000 | 1674.954 | 0.000 | 0 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p00 | 0.000 | 0.085 | 17287.576 | 0.000 | 665.932 | 0.000 | 1674.954 | 0.000 | 9888 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p10 | 0.100 | 0.103 | 20977.490 | -21.344 | 607.014 | 8.848 | 1764.644 | -5.355 | 10256 | 10256 | 0.028 | 0.089 | 3485 | 6771 |
| a0p25 | 0.250 | 0.131 | 26726.479 | -54.599 | 596.607 | 10.410 | 2038.541 | -21.707 | 10414 | 10414 | 0.073 | 0.224 | 3969 | 6445 |
| a0p50 | 0.500 | 0.174 | 35424.486 | -104.913 | 635.679 | 4.543 | 2482.171 | -48.193 | 10472 | 10472 | 0.153 | 0.452 | 4193 | 6279 |
| a0p75 | 0.750 | 0.217 | 44317.903 | -156.357 | 707.167 | -6.192 | 2893.528 | -72.753 | 10922 | 10922 | 0.245 | 0.678 | 4615 | 6307 |
| a1p00 | 1.000 | 0.264 | 53791.859 | -211.159 | 800.870 | -20.263 | 3392.243 | -102.528 | 11379 | 11379 | 0.350 | 0.904 | 5002 | 6356 |

### CWRU: 2/3 HP exploratory evaluation

| Method | α | Mean TV | Pooled IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Triggers | Jumps | Mean jump TV | Max jump TV | Beneficial | Harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | 0.083 | 16973.474 | 0.000 | 614.192 | 0.000 | 1578.840 | 0.000 | 0 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p00 | 0.000 | 0.083 | 16973.474 | 0.000 | 614.192 | 0.000 | 1578.840 | 0.000 | 9854 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p10 | 0.100 | 0.100 | 20454.916 | -20.511 | 540.123 | 12.060 | 1615.198 | -2.303 | 10147 | 10147 | 0.028 | 0.090 | 3581 | 6566 |
| a0p25 | 0.250 | 0.127 | 25887.839 | -52.519 | 539.441 | 12.171 | 1837.702 | -16.396 | 10190 | 10190 | 0.071 | 0.226 | 3992 | 6198 |
| a0p50 | 0.500 | 0.169 | 34431.848 | -102.857 | 598.156 | 2.611 | 2287.266 | -44.870 | 10456 | 10456 | 0.150 | 0.452 | 4398 | 6058 |
| a0p75 | 0.750 | 0.211 | 43134.498 | -154.129 | 698.921 | -13.795 | 2707.632 | -71.495 | 10802 | 10802 | 0.240 | 0.678 | 4773 | 6029 |
| a1p00 | 1.000 | 0.259 | 52774.762 | -210.925 | 816.298 | -32.906 | 3309.586 | -109.621 | 11288 | 11288 | 0.349 | 0.904 | 5073 | 6205 |

### CWRU: all 28 scenarios

| Method | α | Mean TV | Pooled IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Triggers | Jumps | Mean jump TV | Max jump TV | Beneficial | Harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | 0.084 | 34261.050 | 0.000 | 1280.124 | 0.000 | 3253.793 | 0.000 | 0 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p00 | 0.000 | 0.084 | 34261.050 | 0.000 | 1280.124 | 0.000 | 3253.793 | 0.000 | 19742 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p10 | 0.100 | 0.102 | 41432.406 | -20.932 | 1147.137 | 10.389 | 3379.842 | -3.874 | 20403 | 20403 | 0.028 | 0.090 | 7066 | 13337 |
| a0p25 | 0.250 | 0.129 | 52614.318 | -53.569 | 1136.049 | 11.255 | 3876.243 | -19.130 | 20604 | 20604 | 0.072 | 0.226 | 7961 | 12643 |
| a0p50 | 0.500 | 0.171 | 69856.334 | -103.894 | 1233.835 | 3.616 | 4769.437 | -46.581 | 20928 | 20928 | 0.152 | 0.452 | 8591 | 12337 |
| a0p75 | 0.750 | 0.214 | 87452.402 | -155.253 | 1406.088 | -9.840 | 5601.160 | -72.142 | 21724 | 21724 | 0.242 | 0.678 | 9388 | 12336 |
| a1p00 | 1.000 | 0.261 | 106566.621 | -211.043 | 1617.167 | -26.329 | 6701.830 | -105.970 | 22667 | 22667 | 0.349 | 0.904 | 10075 | 12561 |

### HASC: clean

| Method | α | Mean TV | Pooled IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Triggers | Jumps | Mean jump TV | Max jump TV | Beneficial | Harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | 0.088 | 18779.301 | 0.000 | 5621.924 | 0.000 | 11485.898 | 0.000 | 0 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p00 | 0.000 | 0.088 | 18779.301 | 0.000 | 5621.924 | 0.000 | 11485.898 | 0.000 | 13641 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p10 | 0.100 | 0.104 | 22153.319 | -17.967 | 4838.462 | 13.936 | 11696.375 | -1.832 | 13473 | 13473 | 0.043 | 0.090 | 4941 | 8528 |
| a0p25 | 0.250 | 0.139 | 29569.453 | -57.458 | 4724.210 | 15.968 | 14290.185 | -24.415 | 13289 | 13289 | 0.111 | 0.226 | 5285 | 8000 |
| a0p50 | 0.500 | 0.197 | 41921.351 | -123.232 | 5177.255 | 7.910 | 19192.182 | -67.093 | 13005 | 13005 | 0.233 | 0.452 | 5552 | 7449 |
| a0p75 | 0.750 | 0.252 | 53724.781 | -186.085 | 5797.836 | -3.129 | 24013.296 | -109.068 | 12735 | 12735 | 0.361 | 0.678 | 5684 | 7048 |
| a1p00 | 1.000 | 0.312 | 66638.885 | -254.853 | 6601.295 | -17.421 | 29477.702 | -156.643 | 12648 | 12648 | 0.498 | 0.904 | 6007 | 6492 |

### HASC: noisy

| Method | α | Mean TV | Pooled IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Triggers | Jumps | Mean jump TV | Max jump TV | Beneficial | Harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | 0.153 | 32657.541 | 0.000 | 5757.746 | 0.000 | 17254.099 | 0.000 | 0 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p00 | 0.000 | 0.153 | 32657.541 | 0.000 | 5757.746 | 0.000 | 17254.099 | 0.000 | 13829 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p10 | 0.100 | 0.162 | 34502.221 | -5.649 | 5104.015 | 11.354 | 17220.549 | 0.194 | 13793 | 13793 | 0.038 | 0.087 | 5878 | 7912 |
| a0p25 | 0.250 | 0.185 | 39508.345 | -20.978 | 4958.416 | 13.883 | 18924.244 | -9.680 | 13770 | 13770 | 0.098 | 0.222 | 5915 | 7852 |
| a0p50 | 0.500 | 0.231 | 49244.051 | -50.789 | 5334.191 | 7.356 | 22824.196 | -32.283 | 13761 | 13761 | 0.206 | 0.451 | 6067 | 7692 |
| a0p75 | 0.750 | 0.278 | 59322.280 | -81.650 | 5911.028 | -2.662 | 26992.970 | -56.444 | 13701 | 13701 | 0.325 | 0.678 | 6270 | 7429 |
| a1p00 | 1.000 | 0.329 | 70271.896 | -115.178 | 6609.328 | -14.790 | 31604.136 | -83.169 | 13819 | 13819 | 0.452 | 0.904 | 6483 | 7290 |

### EEG Eye State

| Method | α | Mean TV | Pooled IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Triggers | Jumps | Mean jump TV | Max jump TV | Beneficial | Harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | 0.281 | 4205.182 | 0.000 | 820.384 | 0.000 | 2535.288 | 0.000 | 0 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p00 | 0.000 | 0.281 | 4205.182 | 0.000 | 820.384 | 0.000 | 2535.288 | 0.000 | 1024 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p10 | 0.100 | 0.328 | 4914.276 | -16.862 | 1037.183 | -26.427 | 3024.447 | -19.294 | 834 | 834 | 0.039 | 0.090 | 302 | 531 |
| a0p25 | 0.250 | 0.363 | 5433.852 | -29.218 | 1174.757 | -43.196 | 3355.922 | -32.368 | 700 | 700 | 0.088 | 0.219 | 262 | 437 |
| a0p50 | 0.500 | 0.398 | 5964.048 | -41.826 | 1240.739 | -51.239 | 3669.341 | -44.731 | 598 | 598 | 0.162 | 0.452 | 236 | 358 |
| a0p75 | 0.750 | 0.431 | 6460.576 | -53.634 | 1265.706 | -54.282 | 3924.450 | -54.793 | 544 | 544 | 0.234 | 0.678 | 229 | 314 |
| a1p00 | 1.000 | 0.472 | 7070.437 | -68.136 | 1373.963 | -67.478 | 4326.645 | -70.657 | 536 | 536 | 0.320 | 0.904 | 275 | 242 |

### Synthetic: clean

| Method | α | Mean TV | Pooled IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Triggers | Jumps | Mean jump TV | Max jump TV | Beneficial | Harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | 0.194 | 5230.035 | 0.000 | 2532.765 | 0.000 | 3888.346 | 0.000 | 0 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p00 | 0.000 | 0.194 | 5230.035 | 0.000 | 2532.765 | 0.000 | 3888.346 | 0.000 | 1310 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p10 | 0.100 | 0.131 | 3529.687 | 32.511 | 1905.754 | 24.756 | 2588.133 | 33.439 | 897 | 897 | 0.026 | 0.075 | 778 | 119 |
| a0p25 | 0.250 | 0.097 | 2626.763 | 49.775 | 1403.868 | 44.572 | 1911.991 | 50.828 | 686 | 686 | 0.056 | 0.188 | 519 | 167 |
| a0p50 | 0.500 | 0.078 | 2116.787 | 59.526 | 1045.124 | 58.736 | 1542.812 | 60.322 | 570 | 570 | 0.098 | 0.376 | 377 | 193 |
| a0p75 | 0.750 | 0.075 | 2026.197 | 61.258 | 901.701 | 64.399 | 1462.312 | 62.392 | 535 | 535 | 0.136 | 0.565 | 306 | 229 |
| a1p00 | 1.000 | 0.080 | 2169.436 | 58.520 | 926.399 | 63.423 | 1573.022 | 59.545 | 556 | 556 | 0.184 | 0.755 | 306 | 250 |

### Synthetic: noisy

| Method | α | Mean TV | Pooled IAE | Full PRIAE % | First100 IAE | First100 PRIAE % | First500 IAE | First500 PRIAE % | Triggers | Jumps | Mean jump TV | Max jump TV | Beneficial | Harmful |
| --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- | --- |
| slwe | — | 0.262 | 7061.440 | 0.000 | 2483.294 | 0.000 | 4896.819 | 0.000 | 0 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p00 | 0.000 | 0.262 | 7061.440 | 0.000 | 2483.294 | 0.000 | 4896.819 | 0.000 | 1328 | 0 | 0.000 | 0.000 | 0 | 0 |
| a0p10 | 0.100 | 0.214 | 5781.298 | 18.129 | 2042.577 | 17.747 | 3935.169 | 19.638 | 1099 | 1099 | 0.020 | 0.072 | 843 | 256 |
| a0p25 | 0.250 | 0.186 | 5020.422 | 28.904 | 1673.972 | 32.591 | 3376.644 | 31.044 | 1013 | 1013 | 0.045 | 0.179 | 683 | 330 |
| a0p50 | 0.500 | 0.166 | 4473.972 | 36.642 | 1367.478 | 44.933 | 3005.820 | 38.617 | 1011 | 1011 | 0.085 | 0.357 | 597 | 414 |
| a0p75 | 0.750 | 0.161 | 4355.357 | 38.322 | 1245.545 | 49.843 | 2928.932 | 40.187 | 1050 | 1050 | 0.132 | 0.531 | 569 | 481 |
| a1p00 | 1.000 | 0.167 | 4502.190 | 36.243 | 1198.564 | 51.735 | 3023.979 | 38.246 | 1140 | 1140 | 0.195 | 0.700 | 592 | 548 |

## Initialization and EEG scoring sensitivity

All sequences are replayed from the inherited uniform initialization; excluding samples changes scoring only. Every α and SLWE is reported after the first 500 observations, as well as the inherited EEG sensitivity masks. Event counts remain whole-run diagnostics; error-benefit counts use the stated mask.

### exclude_first500

| Group | Method | IAE | PRIAE % | First100 PRIAE % | First500 PRIAE % |
| --- | --- | --- | --- | --- | --- |
| cwru_dev | slwe | 15985.484 | 0.000 | 0.000 | 0.000 |
| cwru_dev | a0p00 | 15985.484 | 0.000 | 0.000 | 0.000 |
| cwru_dev | a0p10 | 20076.292 | -25.591 | 8.848 | -5.355 |
| cwru_dev | a0p25 | 25945.761 | -62.308 | 10.410 | -21.707 |
| cwru_dev | a0p50 | 34595.518 | -116.418 | 4.543 | -48.193 |
| cwru_dev | a0p75 | 43288.721 | -170.800 | -6.192 | -72.753 |
| cwru_dev | a1p00 | 52585.534 | -228.958 | -20.263 | -102.528 |
| cwru_eval | slwe | 15675.473 | 0.000 | 0.000 | 0.000 |
| cwru_eval | a0p00 | 15675.473 | 0.000 | 0.000 | 0.000 |
| cwru_eval | a0p10 | 19575.398 | -24.879 | 12.060 | -2.303 |
| cwru_eval | a0p25 | 25123.710 | -60.274 | 12.171 | -16.396 |
| cwru_eval | a0p50 | 33528.108 | -113.889 | 2.611 | -44.870 |
| cwru_eval | a0p75 | 41954.032 | -167.641 | -13.795 | -71.495 |
| cwru_eval | a1p00 | 51365.093 | -227.678 | -32.906 | -109.621 |
| eeg | slwe | 4031.802 | 0.000 | 0.000 | 0.000 |
| eeg | a0p00 | 4031.802 | 0.000 | 0.000 | 0.000 |
| eeg | a0p10 | 4719.995 | -17.069 | -26.058 | -19.373 |
| eeg | a0p25 | 5222.618 | -29.536 | -42.495 | -32.635 |
| eeg | a0p50 | 5739.166 | -42.347 | -50.506 | -45.325 |
| eeg | a0p75 | 6213.651 | -54.116 | -53.570 | -55.203 |
| eeg | a1p00 | 6804.462 | -68.770 | -67.431 | -71.208 |
| hasc_clean | slwe | 17744.533 | 0.000 | 0.000 | 0.000 |
| hasc_clean | a0p00 | 17744.533 | 0.000 | 0.000 | 0.000 |
| hasc_clean | a0p10 | 21060.475 | -18.687 | 13.936 | -1.832 |
| hasc_clean | a0p25 | 28127.480 | -58.513 | 15.968 | -24.415 |
| hasc_clean | a0p50 | 39886.434 | -124.782 | 7.910 | -67.093 |
| hasc_clean | a0p75 | 51170.263 | -188.372 | -3.129 | -109.068 |
| hasc_clean | a1p00 | 63505.340 | -257.887 | -17.421 | -156.643 |
| hasc_noisy | slwe | 31033.820 | 0.000 | 0.000 | 0.000 |
| hasc_noisy | a0p00 | 31033.820 | 0.000 | 0.000 | 0.000 |
| hasc_noisy | a0p10 | 32965.734 | -6.225 | 11.354 | 0.194 |
| hasc_noisy | a0p25 | 37807.504 | -21.827 | 13.883 | -9.680 |
| hasc_noisy | a0p50 | 47132.044 | -51.873 | 7.356 | -32.283 |
| hasc_noisy | a0p75 | 56772.278 | -82.937 | -2.662 | -56.444 |
| hasc_noisy | a1p00 | 67248.554 | -116.694 | -14.790 | -83.169 |
| synthetic_clean | slwe | 2137.206 | 0.000 | 0.000 | 0.000 |
| synthetic_clean | a0p00 | 2137.206 | 0.000 | 0.000 | 0.000 |
| synthetic_clean | a0p10 | 1410.048 | 34.024 | 23.992 | 34.024 |
| synthetic_clean | a0p25 | 1072.845 | 49.802 | 43.506 | 49.802 |
| synthetic_clean | a0p50 | 912.876 | 57.287 | 57.129 | 57.287 |
| synthetic_clean | a0p75 | 893.617 | 58.188 | 63.282 | 58.188 |
| synthetic_clean | a1p00 | 983.212 | 53.995 | 61.927 | 53.995 |
| synthetic_noisy | slwe | 2956.901 | 0.000 | 0.000 | 0.000 |
| synthetic_noisy | a0p00 | 2956.901 | 0.000 | 0.000 | 0.000 |
| synthetic_noisy | a0p10 | 2398.239 | 18.894 | 18.130 | 18.894 |
| synthetic_noisy | a0p25 | 2104.146 | 28.839 | 33.484 | 28.839 |
| synthetic_noisy | a0p50 | 1931.586 | 34.675 | 45.349 | 34.675 |
| synthetic_noisy | a0p75 | 1910.834 | 35.377 | 50.188 | 35.377 |
| synthetic_noisy | a1p00 | 1985.373 | 32.856 | 52.500 | 32.856 |

### exclude_unlabeled_scores

| Group | Method | IAE | PRIAE % | First100 PRIAE % | First500 PRIAE % |
| --- | --- | --- | --- | --- | --- |
| eeg | slwe | 4197.584 | 0.000 | 0.000 | 0.000 |
| eeg | a0p00 | 4197.584 | 0.000 | 0.000 | 0.000 |
| eeg | a0p10 | 4903.138 | -16.809 | -26.760 | -19.376 |
| eeg | a0p25 | 5420.477 | -29.133 | -43.748 | -32.508 |
| eeg | a0p50 | 5946.938 | -41.675 | -51.838 | -44.900 |
| eeg | a0p75 | 6440.799 | -53.441 | -54.893 | -54.991 |
| eeg | a1p00 | 7047.272 | -67.889 | -68.104 | -70.869 |

### emc_suffix_3000

| Group | Method | IAE | PRIAE % | First100 PRIAE % | First500 PRIAE % |
| --- | --- | --- | --- | --- | --- |
| eeg | slwe | 3313.988 | 0.000 | 0.000 | 0.000 |
| eeg | a0p00 | 3313.988 | 0.000 | 0.000 | 0.000 |
| eeg | a0p10 | 3824.841 | -15.415 | -27.115 | -17.553 |
| eeg | a0p25 | 4197.093 | -26.648 | -43.679 | -29.116 |
| eeg | a0p50 | 4598.500 | -38.760 | -51.378 | -40.709 |
| eeg | a0p75 | 4988.853 | -50.539 | -55.307 | -50.370 |
| eeg | a1p00 | 5462.169 | -64.822 | -70.256 | -66.716 |

## Observations and interpretation

**CWRU: 2/3 HP exploratory evaluation.** α=0: full +0.00%, first100 +0.00%, first500 +0.00%; α=0.1: full -20.51%, first100 +12.06%, first500 -2.30%; α=0.25: full -52.52%, first100 +12.17%, first500 -16.40%; α=0.5: full -102.86%, first100 +2.61%, first500 -44.87%; α=0.75: full -154.13%, first100 -13.80%, first500 -71.50%; α=1: full -210.92%, first100 -32.91%, first500 -109.62%.

**CWRU: 0/1 HP development.** α=0: full +0.00%, first100 +0.00%, first500 +0.00%; α=0.1: full -21.34%, first100 +8.85%, first500 -5.35%; α=0.25: full -54.60%, first100 +10.41%, first500 -21.71%; α=0.5: full -104.91%, first100 +4.54%, first500 -48.19%; α=0.75: full -156.36%, first100 -6.19%, first500 -72.75%; α=1: full -211.16%, first100 -20.26%, first500 -102.53%.

**HASC: clean.** α=0: full +0.00%, first100 +0.00%, first500 +0.00%; α=0.1: full -17.97%, first100 +13.94%, first500 -1.83%; α=0.25: full -57.46%, first100 +15.97%, first500 -24.42%; α=0.5: full -123.23%, first100 +7.91%, first500 -67.09%; α=0.75: full -186.09%, first100 -3.13%, first500 -109.07%; α=1: full -254.85%, first100 -17.42%, first500 -156.64%.

**HASC: noisy.** α=0: full +0.00%, first100 +0.00%, first500 +0.00%; α=0.1: full -5.65%, first100 +11.35%, first500 +0.19%; α=0.25: full -20.98%, first100 +13.88%, first500 -9.68%; α=0.5: full -50.79%, first100 +7.36%, first500 -32.28%; α=0.75: full -81.65%, first100 -2.66%, first500 -56.44%; α=1: full -115.18%, first100 -14.79%, first500 -83.17%.

**EEG Eye State.** α=0: full +0.00%, first100 +0.00%, first500 +0.00%; α=0.1: full -16.86%, first100 -26.43%, first500 -19.29%; α=0.25: full -29.22%, first100 -43.20%, first500 -32.37%; α=0.5: full -41.83%, first100 -51.24%, first500 -44.73%; α=0.75: full -53.63%, first100 -54.28%, first500 -54.79%; α=1: full -68.14%, first100 -67.48%, first500 -70.66%.

**Synthetic: clean.** α=0: full +0.00%, first100 +0.00%, first500 +0.00%; α=0.1: full +32.51%, first100 +24.76%, first500 +33.44%; α=0.25: full +49.78%, first100 +44.57%, first500 +50.83%; α=0.5: full +59.53%, first100 +58.74%, first500 +60.32%; α=0.75: full +61.26%, first100 +64.40%, first500 +62.39%; α=1: full +58.52%, first100 +63.42%, first500 +59.55%.

**Synthetic: noisy.** α=0: full +0.00%, first100 +0.00%, first500 +0.00%; α=0.1: full +18.13%, first100 +17.75%, first500 +19.64%; α=0.25: full +28.90%, first100 +32.59%, first500 +31.04%; α=0.5: full +36.64%, first100 +44.93%, first500 +38.62%; α=0.75: full +38.32%, first100 +49.84%, first500 +40.19%; α=1: full +36.24%, first100 +51.73%, first500 +38.25%.

The detector equation is unchanged, but the closed-loop sequence of estimates changes its evidence and therefore subsequent event timing. In CWRU exploratory evaluation: α=0.1: 10147 triggers, 2966 coincident with original trigger indices; α=0.25: 10190 triggers, 3517 coincident with original trigger indices; α=0.5: 10456 triggers, 4381 coincident with original trigger indices; α=0.75: 10802 triggers, 5686 coincident with original trigger indices; α=1: 11288 triggers, 11288 coincident with original trigger indices. This prevents attributing free-running aggregate differences solely to scaling a fixed set of jumps. The fixed-original-state event diagnostic isolates immediate magnitude effects only.

## The two reproduced CWRU events

### Original event t=3894

| α | Original ordinary TV | Fixed-state after TV | SLWE TV | Own trigger here | Actual replay TV |
| --- | --- | --- | --- | --- | --- |
| 0.000 | 0.016 | 0.016 | 0.028 | True | 0.028 |
| 0.100 | 0.016 | 0.081 | 0.028 | True | 0.100 |
| 0.250 | 0.016 | 0.180 | 0.028 | True | 0.206 |
| 0.500 | 0.016 | 0.344 | 0.028 | True | 0.379 |
| 0.750 | 0.016 | 0.508 | 0.028 | True | 0.537 |
| 1.000 | 0.016 | 0.671 | 0.028 | True | 0.671 |

### Original event t=6001

| α | Original ordinary TV | Fixed-state after TV | SLWE TV | Own trigger here | Actual replay TV |
| --- | --- | --- | --- | --- | --- |
| 0.000 | 0.670 | 0.670 | 0.487 | False | 0.487 |
| 0.100 | 0.670 | 0.652 | 0.487 | False | 0.484 |
| 0.250 | 0.670 | 0.626 | 0.487 | False | 0.483 |
| 0.500 | 0.670 | 0.581 | 0.487 | False | 0.499 |
| 0.750 | 0.670 | 0.536 | 0.487 | False | 0.561 |
| 1.000 | 0.670 | 0.491 | 0.487 | True | 0.491 |

All 27-coordinate before/after vectors and the empirical references for every α appear in [EVENT_ANALYSIS.md](EVENT_ANALYSIS.md), `event_case_vectors.json` and the long-form vector CSV. If a replay has no trigger at an original event time, its actual before/after estimates coincide there; no synthetic skip is inserted.

At t=3894, the fixed-state full jump overshoots a small ordinary error. Partial interpolation can reduce that overshoot relative to the full jump, but must still be compared with the already accurate ordinary estimate. At t=6001, the original jump lowers immediate error but remains worse than standard SLWE at the same observation; an immediate benefit relative to its own trajectory is insufficient evidence of superiority. Scaling a useful jump can also sacrifice its immediate correction. These are illustrative selected events from the earlier analysis, not representative aggregate estimates.

## Validation and artifacts

The endpoint preflight ran before the sweep, on the first saved sequence of each dataset/condition group. α=1 reproduced both original estimates and legacy event fields exactly; α=0 reproduced conventional SLWE exactly. During the full sweep, both endpoints were checked bitwise against saved trajectories for every sequence. Every α was independently audited for ordinary recurrence, the full original trigger schedule, reference and counter resets, the weighted-histogram interpretation of the full destination, interpolation and simplex validity. See `preflight.json` and `results/validation.json`. Causal-prefix tests check that extending the observation stream cannot change earlier states/events. No future/reference data are estimator arguments.

The sweep uses 28 CWRU scenarios, 36 HASC sequences (18 clean, 18 noisy), one EEG sequence, and 60 saved synthetic sequences (30 paired seeds per condition): 125 sequences and 750 partial-skipping replays. All pre-existing experiment and manuscript file sizes/modification timestamps were checked unchanged; every consumed input and frozen estimator source was hash-checked before and after. The reports add no new detector and select no α.

Plots: [α sweep](plots/alpha_sweep.png), [transition curves](plots/transition_error_curves.png), [CWRU full sequence](plots/cwru_full_sequence.png), [fixed-state event diagnostic](plots/fixed_state_event_interpolation.png). Each plot is also exported as a vector PDF. Representative sequence identities were fixed in `config.json` before the sweep; the component selection rule uses empirical change magnitude, not estimation success. The earlier CWRU sequence was selected for illustration in the prior graph task and is not an independent random sample.

## Conclusion

This sweep tests attenuation of the existing extrapolation. Reducing jump size can remove part of the damage from full skipping without necessarily providing an advantage over SLWE; the zero endpoint provides no acceleration. Positive transition PRIAE is evidence of estimation improvement on the stated reused recordings, not computational speedup or independent confirmation. Results must be read across all positive α values, stable-period scores and synthetic conditions before proposing any fixed α for a future experiment. No best α is adopted here.

For a future study, predeclare any candidate attenuation from development data and test it on new recordings. Do not infer a deployable change detector or a universal beneficial jump magnitude from these exploratory comparisons.

## Concrete findings from this sweep

Smaller jumps reduce damage relative to full skipping, but every tested positive α still worsens full-sequence real-data IAE. In CWRU exploratory evaluation, α=0.10/0.25 improve first-100 IAE by 12.06%/12.17%, while full IAE worsens by 20.51%/52.52%. These short-window gains disappear by 500 observations and are outweighed by later errors; excluding initialization does not reverse the result. Synthetic data retain substantial adaptation gains, with α=0.10 sacrificing much of full skipping’s early correction. No α is adopted. See [FINDINGS.md](FINDINGS.md) for the concrete cross-dataset interpretation, interval scores, event analysis and numerical limits.
