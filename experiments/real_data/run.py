"""The paper setting on the real datasets: SLWE and skipping (w=10, θ=0.025, no tuning) and,
when available, SLWE-ALM and Hammer–Yazidi, on HASC (clean and 20% raw-signal noise),
CWRU (28 scenarios) and EEG.

    python -m experiments.real_data.run

Writes results/per_sequence.csv and results/summary.csv. Transition IAE = the first 100
observations after each annotated change.
"""

from multiprocessing import Pool
from pathlib import Path

import pandas as pd

from datasets import catalog, load
from experiments.common import compare_methods, summarize_methods
from experiments.methods import available

OUT = Path(__file__).resolve().parent / "results"


def _job(args):
    dataset, sequence, condition, methods = args
    return compare_methods(load(dataset, sequence, condition), methods)


def main():
    OUT.mkdir(exist_ok=True)
    methods = available()
    c = catalog()
    jobs = [(r.dataset, r.sequence, r.condition, methods) for r in c[c.dataset != "Synthetic"].itertuples()]
    with Pool() as pool:
        rows = [r for chunk in pool.map(_job, jobs) for r in chunk]
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "per_sequence.csv", index=False)
    summary = summarize_methods(frame)
    summary.to_csv(OUT / "summary.csv", index=False)
    print("methods:", ", ".join(methods))
    print(summary.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
