# External methods (not in git)

Other people's code used for comparison stays here, outside version control:

    external/pearl/               the PeARL repository (provides pearl/hammer_yazidi.py, pearl/tools/stats.py)
    external/slwe_alm/slwe_alm.py SLWE-ALM
    external/emc/                 EMC upstream snapshot (only needed to re-prepare CWRU/EEG from raw files)

`experiments/methods.py` uses them when present; without them the experiments run SLWE and skipping only.
Set SLWE_EXTERNAL to keep them elsewhere.
