# Experiments

Run from the repository root. Each folder has `run.py`, a README and a `results/` folder with small CSV
summaries that are kept in git. Inputs come from `datasets` (see the top-level README for `data/`).

| Folder | What it does | Run time |
|---|---|---|
| `synthetic_benchmark/` | Paper benchmark: SLWE, skipping (w=10, θ=0.025), SLWE-ALM, Hammer–Yazidi on 30 seeds, clean and 20% noise | < 1 min |
| `real_data/` | Paper setting on HASC (clean/noisy), CWRU and EEG, no tuning | ~3 min |
| `heldout_full_skipping/` | Long-window full skipping tuned on development data, held-out check, random-timing control, F1, noise sweep | ~10 min |
| `new_datasets/` | The frozen long-window settings on HAPT (never used for tuning), with random timing, F1 and a per-activity breakdown | ~10 min |
| `diagnostics/` | Cluster–label relation and within-regime dependence (τ, N_eff, S) per dataset | < 1 min |

`common.py` holds the inputs and noise conventions shared by every experiment and the dashboard;
`methods.py` runs the four estimators (SLWE-ALM and Hammer–Yazidi only when `external/` has them).
