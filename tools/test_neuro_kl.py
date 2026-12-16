"""Tests for hippsim.analysis.neuro_kl: the original neuro-kl tests (vendor/neuro-kl/python/neuro_kl/test_kl.py),
seeded, plus checks of the bias correction and of the time-shuffled surrogate.
  python -m pytest tools/test_neuro_kl.py
"""
import sys
from pathlib import Path

import numpy as np
from numpy.testing import assert_almost_equal, assert_array_almost_equal, assert_array_equal

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hippsim.analysis import neuro_kl as nk  # noqa: E402

D1 = np.array([0.1, 0.3, 0.05, 0.05, 0.2, 0.1, 0.1, 0.1])
D2 = np.array([0.4, 0.2, 0.01, 0.09, 0.05, 0.05, 0.03, 0.17])


def test_spikes2states():
    assert_array_equal(nk.spikes2states([[1, 0, 1, 0], [1, 1, 1, 1], [0, 0, 0, 0]]), [10, 15, 0])


def test_states2distr():
    s = nk.spikes2states([[1, 0, 1, 0]] * 3 + [[1, 1, 1, 1], [0, 0, 0, 0]])
    want = np.zeros(16); want[10], want[15], want[0] = 3, 1, 1
    assert_array_equal(nk.states2distr(s, 4), want)
    assert_array_equal(nk.states2distr(s, 4, normed=True), want / 5)


def test_states2dict():
    s = np.array([0] * 10 + [1] * 10 + [2] * 10 + [3] * 10)
    d = nk.states2dict(s, 2, shuffle=False)
    assert_array_equal(d[1][0], [10, 10, 10, 10])
    assert_array_equal(d[2][0], [10, 10, 0, 0]); assert_array_equal(d[2][1], [0, 0, 10, 10])
    d = nk.states2dict(s, 2, shuffle=True, rng=np.random.default_rng(0))
    assert_array_equal(d[1][0], [10, 10, 10, 10])
    assert not np.all(d[2][0] == [10, 10, 0, 0]) and d[2][0].sum() == 20


def test_spikes2indep_dict():
    d = nk.spikes2indep_dict(np.array([[0, 0], [1, 0], [1, 0], [0, 1], [1, 0]]))
    assert_array_almost_equal(np.array([8., 2., 12., 3.]) / 25, d[1][0] / 5, 6)


def test_transition_matrix():
    s = nk.spikes2states([[0, 0], [0, 1], [0, 1], [1, 1], [0, 0], [0, 1]])
    want = np.zeros((4, 4)); want[0, 1], want[1, 1], want[1, 3], want[3, 0] = 2, 1, 1, 1
    assert_array_equal(nk.transition_matrix(s, 4, dt=1), want)
    want = np.zeros((4, 4)); want[0, 1], want[1, 3], want[1, 0], want[3, 1] = 1, 1, 1, 1
    assert_array_equal(nk.transition_matrix(s, 4, dt=2), want)


def test_entropy():
    assert abs(-nk.mean_H_estimate(np.zeros(16) + 10000) - 4) < 1e-4
    real = -np.sum(D1 * np.log2(D1))
    assert_almost_equal(-nk.entropy(D1), real, 2)
    assert_almost_equal(-nk.mean_H_estimate(D1 * 100000), real, 2)
    s = np.random.default_rng(1).choice(8, size=100000, p=D1)
    d = nk.states2dict(s, 3, rng=np.random.default_rng(2))
    assert_almost_equal(-nk.mean_H_estimate(d[1][0]), real, 2)
    assert_almost_equal(-nk.h_estimation(d, s.shape[0]), real, 2)


def test_kl_zero():
    rng = np.random.default_rng(3)
    s = rng.choice(8, size=100000, p=D1); s2 = rng.permutation(s)
    assert_almost_equal(nk.mean_KL_estimate(nk.states2distr(s, 3), nk.states2distr(s2, 3)), 0., 3)
    k, _ = nk.kl_estimation(nk.states2dict(s, 3, rng=rng), nk.states2dict(s2, 3, rng=rng), 100000)
    assert_almost_equal(k, 0., 3)


def test_kl():
    real = float((D1 * np.log2(D1 / D2)).sum())
    assert_almost_equal(nk.kl(D1, D2), real, 6)
    assert_almost_equal(nk.mean_KL_estimate(D1 * 100000, D2 * 100000), real, 3)
    rng = np.random.default_rng(4)
    s, s2 = rng.choice(8, size=100000, p=D1), rng.choice(8, size=100000, p=D2)
    k, _ = nk.kl_estimation(nk.states2dict(s, 3, rng=rng), nk.states2dict(s2, 3, rng=rng), 100000)
    assert_almost_equal(k, real, 2)


def test_extrapolation_reduces_bias():
    """256 states, 2,000 samples each: the extrapolated estimate is closer to the true KL than the plug-in one."""
    rng = np.random.default_rng(5)
    p = rng.dirichlet(np.ones(256) * 0.3); q = 0.7 * p + 0.3 * rng.dirichlet(np.ones(256) * 0.3)
    real = float((p * np.log2(p / q)).sum())
    errs_plug, errs_ext = [], []
    for _ in range(20):
        a, b = rng.choice(256, 2000, p=p), rng.choice(256, 2000, p=q)
        ca, cb = nk.states2distr(a, 8), nk.states2distr(b, 8)
        m = (ca > 0) & (cb > 0)
        pa, pb = ca / ca.sum(), cb / cb.sum()
        errs_plug.append(abs(float((pa[m] * np.log2(pa[m] / pb[m])).sum()) - real))
        k, _ = nk.kl_estimation(nk.states2dict(a, 8, rng=rng), nk.states2dict(b, 8, rng=rng), 2000)
        errs_ext.append(abs(k - real))
    assert np.mean(errs_ext) < np.mean(errs_plug)


def test_time_shuffled_surrogate_totals():
    s = np.random.default_rng(6).integers(0, 16, 4000)
    real, shuf = nk.states2transition_dict(s, 4), nk.states2transition_dict(s, 4, indep=True)
    for d in (1, 2, 4):
        for r, q in zip(real[d], shuf[d]):
            assert_almost_equal(r.sum(), q.sum(), 6)


def test_raster_marginals_shuffle_keeps_rates_and_population_rate():
    rng = np.random.default_rng(7)
    T, N = 5000, 8
    common = rng.random(T) < 0.1                                   # shared drive: correlated units
    x = ((rng.random((T, N)) < 0.03) | (common[:, None] & (rng.random((T, N)) < 0.5))).astype(int)
    y = nk.raster_marginals_shuffle(x, rng=rng)
    assert_array_equal(x.sum(0), y.sum(0))                         # each unit's rate
    assert_array_equal(x.sum(1), y.sum(1))                         # population count in every bin
    assert not np.array_equal(x, y)
    # pairwise structure beyond the population rate is scrambled: the surrogate's KL to the data is small
    # compared with the factorized surrogate's, because most correlation here comes from the shared drive
    d = nk.states2dict(nk.spikes2states(x), N, rng=rng)
    k_pop, _ = nk.kl_estimation(d, nk.spikes2poprate_dict(x, rng=rng), T)
    k_ind, _ = nk.kl_estimation(d, nk.spikes2indep_dict(x), T)
    assert k_pop < k_ind
