"""Tests for hippsim.analysis.berkes_stats (m-test, sparseness) and the extended pipeline.
  python -m pytest tools/test_berkes_stats.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hippsim.analysis import berkes_stats as bs  # noqa: E402
from hippsim.analysis import neuro_kl as nk  # noqa: E402


def test_m_test_separates_groups():
    rng = np.random.default_rng(0)
    far = bs.m_test(rng.normal(0, 1, 6), rng.normal(4, 1, 6), n_draws=8000, n_null=400, rng=rng)
    same = bs.m_test(rng.normal(0, 1, 5), rng.normal(0, 1, 5), n_draws=8000, n_null=400, rng=rng)
    assert far["log_m"] > 2 and far["p"] < 0.05
    assert same["p"] > 0.05


def test_m_test_null_is_calibrated():
    """Under M0 the P-value is roughly uniform: about 5 % of datasets fall below 0.05."""
    rng = np.random.default_rng(1)
    nul = bs.null_log_m(4, 5, n_null=600, n_draws=2000, rng=rng)
    obs = bs.null_log_m(4, 5, n_null=200, n_draws=2000, rng=rng)
    p = np.array([(nul >= o).mean() for o in obs])
    assert 0.0 <= (p < 0.05).mean() <= 0.12


def test_sparseness_measures():
    T = 1000
    dense = np.ones((T, 10)) * 5.0                            # every channel always at 5 Hz
    sparse = np.zeros((T, 10)); sparse[::10, 0] = 50.0        # one channel, one bin in ten
    assert bs.lifetime_sparseness(dense) < 1e-9
    assert abs(bs.lifetime_sparseness(sparse[:, :1]) - 0.9 / (1 - 1 / T)) < 1e-9   # active in 10 % of bins
    assert bs.population_sparseness(sparse) > 0.95
    assert abs(bs.activity_sparseness(sparse) - (1 - 0.1 / 10)) < 1e-9


def test_poprate_surrogate_mixes_and_keeps_marginals():
    rng = np.random.default_rng(2)
    T = 200000
    z = rng.random(T) < 0.05
    x = ((rng.random((T, 8)) < 0.01) | (z[:, None] & (rng.random((T, 8)) < 0.3))).astype(np.int8)
    x[:, 1] = np.where(rng.random(T) < 0.9, x[:, 0], x[:, 1])   # units 0 and 1 locked beyond the population rate
    for batch in (True, False):
        y = nk.raster_marginals_shuffle(x, rng=rng, batch=batch)
        assert (x.sum(0) == y.sum(0)).all() and (x.sum(1) == y.sum(1)).all()
        assert np.corrcoef(y[:, 0], y[:, 1])[0, 1] < 0.4       # the lock is gone
        assert abs(np.corrcoef(y[:, 2], y[:, 3])[0, 1] - np.corrcoef(x[:, 2], x[:, 3])[0, 1]) < 0.05   # shared drive stays
