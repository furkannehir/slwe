# SLWE skipping

Code for the thesis / paper on **skipping for the Stochastic Learning Weak Estimator (SLWE)**: an SLWE that,
when a detector sees a change, jumps ahead to where the estimate is heading instead of waiting for the
exponential forgetting to get there.

```
slwe/            the method: SLWE, full/partial skipping, detectors, metrics (IAE, PRIAE, F1), noise
datasets/        one prepared format for HASC, HAPT, CWRU, EEG; the synthetic benchmark generator
experiments/     the paper's experiments, each with run.py, README and small results
dashboards/      one Streamlit app: Data and Experiments sections
tests/           equivalence with the original implementation, metrics, datasets
archive/         write-ups of earlier exploratory experiments; early_scripts/
external/        other people's methods (PeARL, SLWE-ALM, EMC) – local only, not in git
data/            prepared datasets – local only, not in git
```

## Setup

```bash
python3 -m venv .venv
.venv/bin/pip install -r requirements.txt
```

Prepare `data/` once from the old project (copies the existing category streams, references and raw
signals; no clustering is rerun):

```bash
.venv/bin/python -m datasets.prepare.from_legacy ~/workspace/Thesis261118/pearl
```

HAPT is prepared from the UCI download in `data/raw/` (clustering needs the extra packages):

```bash
.venv/bin/pip install -r requirements-prepare.txt
.venv/bin/python -m datasets.prepare.hapt data/raw/hapt
```

For the SLWE-ALM and Hammer–Yazidi comparisons put their code in `external/` (see `external/README.md`).

## Use

```bash
.venv/bin/python -m pytest                                  # tests
.venv/bin/python -m experiments.synthetic_benchmark.run     # and real_data, heldout_full_skipping, diagnostics
.venv/bin/streamlit run dashboards/app.py                   # dashboard
```

```python
from datasets import load
from slwe import slwe, run_skipping, iae, priae

seq = load("HASC", "HASC1013", "clean")
base = iae(seq.reference, slwe(seq.observations, seq.k, 0.99), seq.mask)
run = run_skipping(seq.observations, seq.k, 0.99, w=80, theta=0.175)
print(priae(base, iae(seq.reference, run.estimates, seq.mask)), len(run.skip_times))
```

## Reproduction check

Re-run after the restructuring (30 Nov 2026); every number equals the earlier project's output.

| Result | Value |
|---|---|
| Synthetic benchmark, skipping vs SLWE, pooled PRIAE | +58.52% clean, +36.24% noisy (mean per seed +58.49% / +36.34%) |
| Paper setting on real data, pooled PRIAE | HASC −254.85%, HASC noisy −115.18%, CWRU −211.04%, EEG −68.14% |
| Long-window full skipping, held-out PRIAE | HASC +5.27%, HASC noisy +2.37%, CWRU +3.87%, EEG −22.75% |
| Long-window full skipping, F1 (random timing) | HASC 0.47 (0.24), CWRU 0.33 (0.03), EEG 0.28 (0.29) |
| HASC 20% noisy recordings regenerated from seed 261271 | identical categories and noise flags (raw signals equal up to ~1e-15 rounding) |
| Cluster–label relation (Cramér's V) | HASC 0.36, CWRU 0.55, EEG 0.27 |

New since then (`experiments/new_datasets`): with the settings frozen on HASC/CWRU, HAPT +12.68% clean /
+4.87% noisy (59 of 61 recordings improved).

The core estimator is tested against outputs of the original `pearl/skipping.py`,
`pearl/partial_skipping.py` and the Hellinger gate (`tests/fixtures/`).
