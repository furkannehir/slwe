"""The paper's synthetic benchmark: SLWE, skipping (w=10, θ=0.025) and, when available,
SLWE-ALM and Hammer–Yazidi on 30 seeds, clean and with 20% category replacement noise.

    python -m experiments.synthetic_benchmark.run

Writes results/per_seed.csv and results/summary.csv. PRIAE is against SLWE; "pooled" uses
summed IAE over the 30 seeds, "mean" averages the per-seed PRIAE.
"""

from pathlib import Path

import pandas as pd

from datasets.synthetic import BENCHMARK, benchmark
from experiments.common import compare_methods, summarize_methods
from experiments.methods import available

OUT = Path(__file__).resolve().parent / "results"


def main():
    OUT.mkdir(exist_ok=True)
    methods = available()
    rows = [r for seed in BENCHMARK["evaluation_seeds"] for condition in ("clean", "noisy")
            for r in compare_methods(benchmark(seed)[condition], methods)]
    frame = pd.DataFrame(rows)
    frame.to_csv(OUT / "per_seed.csv", index=False)
    summary = summarize_methods(frame, ("condition", "method"))
    summary.to_csv(OUT / "summary.csv", index=False)
    print("methods:", ", ".join(methods))
    print(summary.round(2).to_string(index=False))


if __name__ == "__main__":
    main()
