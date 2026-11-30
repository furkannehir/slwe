# Development results

Only person101-person103: 7 sequences, both previously saved clean/noisy scenarios. Eight statistical candidates were evaluated once each under the predeclared grid. No new-trigger results for person104-person107 were used. Previous baseline outcomes for all subjects had already been diagnosed.

| Scenario | Method | Mean sequence IAE | Mean sequence transition IAE | Events/1,000 | Mean sequence PRIAE (%) |
|---|---|---:|---:|---:|---:|
| clean | SLWE | 1144.5567 | 314.8988 | 0.000 | 0.000 |
| clean | Original skipping | 4162.5506 | 383.8754 | 65.321 | -263.928 |
| clean | stationary_delta_a0.05 | 4128.3526 | 388.3352 | 65.465 | -260.975 |
| clean | stationary_delta_a0.01 | 4010.6211 | 388.8921 | 61.558 | -249.799 |
| clean | stationary_delta_a0.001 | 3720.6647 | 393.2667 | 52.753 | -223.205 |
| clean | stationary_delta_a0.0001 | 3390.1077 | 381.5292 | 44.516 | -193.456 |
| clean | conditional_innovation_a0.05 | 4223.5479 | 386.1214 | 63.873 | -270.174 |
| clean | conditional_innovation_a0.01 | 4010.2505 | 385.3846 | 54.358 | -250.497 |
| clean | conditional_innovation_a0.001 | 3702.5247 | 382.4671 | 42.828 | -222.630 |
| clean | conditional_innovation_a0.0001 | 3439.3502 | 389.3841 | 36.001 | -199.004 |
| noisy | SLWE | 1796.9547 | 320.6377 | 0.000 | 0.000 |
| noisy | Original skipping | 4194.8090 | 383.0604 | 69.892 | -135.507 |
| noisy | stationary_delta_a0.05 | 4126.5774 | 383.3139 | 69.735 | -131.485 |
| noisy | stationary_delta_a0.01 | 3917.1995 | 379.7845 | 59.459 | -119.229 |
| noisy | stationary_delta_a0.001 | 3586.7908 | 378.3926 | 46.301 | -99.992 |
| noisy | stationary_delta_a0.0001 | 3270.8531 | 367.7616 | 34.518 | -81.319 |
| noisy | conditional_innovation_a0.05 | 4227.3574 | 385.0835 | 63.451 | -137.164 |
| noisy | conditional_innovation_a0.01 | 4035.9775 | 379.9234 | 50.788 | -126.035 |
| noisy | conditional_innovation_a0.001 | 3701.5342 | 365.7508 | 37.304 | -106.333 |
| noisy | conditional_innovation_a0.0001 | 3389.9713 | 358.5376 | 28.632 | -87.999 |

Table transition IAE sums all bounded activity-change windows within each sequence. Main selection weights subjects equally within scenario; the descriptive sequence table does not claim independence.

| Candidate | Eligible | Full IAE ratio | Transition IAE ratio | Event ratio to original | Worst scenario transition ratio | Worst missed fraction | Compromise |
|---|---|---:|---:|---:|---:|---:|---:|
| stationary_delta_a0.05 | False | 2.9038 | 1.2076 | 1.0031 | 1.2274 | 0.2111 | 2.0557 |
| stationary_delta_a0.01 | False | 2.7968 | 1.2015 | 0.8991 | 1.2252 | 0.1848 | 1.9992 |
| stationary_delta_a0.001 | False | 2.5832 | 1.2066 | 0.7379 | 1.2402 | 0.2263 | 1.8949 |
| stationary_delta_a0.0001 | False | 2.3607 | 1.1728 | 0.5938 | 1.2048 | 0.2111 | 1.7668 |
| conditional_innovation_a0.05 | False | 2.9791 | 1.2082 | 0.9487 | 1.2229 | 0.1131 | 2.0936 |
| conditional_innovation_a0.01 | False | 2.8403 | 1.2053 | 0.7814 | 1.2259 | 0.1131 | 2.0228 |
| conditional_innovation_a0.001 | False | 2.6183 | 1.1767 | 0.5966 | 1.2172 | 0.1697 | 1.8975 |
| conditional_innovation_a0.0001 | False | 2.4264 | 1.1751 | 0.4859 | 1.2388 | 0.1697 | 1.8007 |

Selected by the predeclared rule: **conditional_innovation_a0.0001**. Guardrails passed: **False**.
If no candidate passes the guardrails, the selected configuration is a failed-guardrail exploratory candidate. A lower IAE than original skipping alone is insufficient evidence of successful adaptation; compare with SLWE, transition errors and missed events.

Stage 2 variance and stationary calibration: see THEORETICAL_DERIVATION.md, STATIONARY_CALIBRATION.md and calibration/. The direct stationary_delta proposal is an ablation with a known post-reset mean/variance mismatch. conditional_innovation removes dependence of its numerator on the previous skipped state, but remains approximate under estimated probabilities, rare categories and serial dependence.

Every trial passed simplex/ordinary-update/weighted-observation extrapolation checks. The fixed_absolute implementation reproduced the saved original HASC trajectories exactly. Both statistical variants retain the identical original extrapolation/reset code. No output is clipped or normalized.

Primary preprocessing and noise reuse: all observations, fitted clusters and clean empirical references are taken from the previous hash-protected HASC artifacts. No refitting, changed noise realization or categorical-flip substitute is introduced. This is transductive preprocessing using each full clean recording.

See development/per_sequence.csv, per_subject.csv, per_transition.csv, candidate_selection.csv and runs/ for complete measurements, event times, delays, censored transitions and raw trajectories.
