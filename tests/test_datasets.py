"""Datasets: the synthetic generator, and the prepared files when data/ exists."""
import numpy as np
import pytest

from datasets import DATA, catalog, load
from datasets.synthetic import benchmark

needs_data = pytest.mark.skipif(not (DATA / "catalog.csv").exists(),
                                reason="data/ not prepared (python -m datasets.prepare.from_legacy)")


def test_synthetic_benchmark_shape():
    b = benchmark(2000)
    assert b["clean"].n == 900 and b["clean"].k == 3
    assert b["clean"].change_times == [300, 600]
    flags = b["noisy"].noise_flags
    assert np.array_equal(flags, b["clean"].observations != b["noisy"].observations)
    assert 0.15 < flags.mean() < 0.25


def test_synthetic_first_draws_are_stable():
    # First observations of seed 2000 in the paper's benchmark (PeARL draw order).
    assert benchmark(2000)["clean"].observations[:10].tolist() == FIRST_2000


@needs_data
def test_every_prepared_sequence_loads():
    c = catalog()
    for row in c[c.dataset != "Synthetic"].itertuples():
        s = load(row.dataset, row.sequence, row.condition)
        assert s.n == int(row.n) and s.k == int(row.k)


@needs_data
def test_hasc_noise_reproduces_saved_recordings():
    from datasets import hasc
    assert hasc.reproduces_saved()


FIRST_2000 = [0, 0, 0, 0, 0, 0, 2, 0, 0, 0]  # from the saved four_method run clean_2000.json
