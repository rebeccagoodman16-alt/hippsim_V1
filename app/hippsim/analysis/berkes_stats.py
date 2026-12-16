"""Group statistics and sparseness from Berkes et al. (2011), Supporting Online Material.

m-test (Eqs. S16-S33): are two small groups of per-animal values (e.g. KL divergences) from one population?
  Values of both groups are shifted and rescaled together to mean 0 and variance 1. Three models:
    M0  one Gaussian for both groups            mu  ~ N(mean(y), 1/N),        sigma0 ~ U(eps, 3)
    M1  two means, one shared SD                mu_i ~ N(mean(y_i), 1/N_i),   sigma12 ~ U(eps, 1)
    M2  two means, two SDs                      mu_i as M1,                   sigma_i ~ U(eps, 1)
  (1/N is a variance, as in Eq. S16; eps = 1e-3.) The marginal likelihood of each model integrates over its
  priors (here by Monte Carlo), m = max(P(y|M1), P(y|M2)) / P(y|M0), and P = P(m >= m_obs | M0) comes from
  datasets simulated under M0 with the same group sizes.

Sparseness (Eqs. S34-S37), from firing rates in 10 ms bins (rows = time, columns = channels):
  lifetime    TR per channel over time, averaged over channels
  population  rates divided by each channel's RMS over time, then TR across channels at each time, averaged
  activity    AS = mean over time of (1 - n_t / N), n_t = channels above their own 68th percentile
  TR(r) = [1 / (1 - 1/n)] * [1 - (sum r / n)^2 / (sum r^2 / n)] over the n values of r.

Spearman's rho across animals for trends with age: `age_trend`.
"""
from __future__ import annotations

import numpy as np

EPS = 1e-3
_L2P = 0.5 * np.log(2 * np.pi)


# ---------------------------------------------------------------- m-test

def _normalize(a, b):
    a, b = np.asarray(a, float), np.asarray(b, float)
    y = np.concatenate([a, b])
    s = y.std() or 1.0
    return (a - y.mean()) / s, (b - y.mean()) / s


def _loglik(y, mu, sd):
    """Sum over y of log N(y; mu, sd), for vectors of mu and sd (one per prior draw)."""
    z = (y[None, :] - mu[:, None]) / sd[:, None]
    return (-0.5 * z * z).sum(1) - len(y) * (np.log(sd) + _L2P)


def _lse_mean(a):
    m = a.max()
    return float(m + np.log(np.exp(a - m).mean()))


def log_marginals(y1, y2, n_draws=20000, rng=None):
    """Monte Carlo log marginal likelihoods (natural log) of M0, M1, M2 for already normalized groups."""
    rng = rng or np.random.default_rng()
    y1, y2 = np.asarray(y1, float), np.asarray(y2, float)
    y = np.concatenate([y1, y2])
    mu0 = y.mean() + rng.standard_normal(n_draws) / np.sqrt(len(y))
    s0 = rng.uniform(EPS, 3, n_draws)
    u1 = y1.mean() + rng.standard_normal(n_draws) / np.sqrt(len(y1))
    u2 = y2.mean() + rng.standard_normal(n_draws) / np.sqrt(len(y2))
    s12 = rng.uniform(EPS, 1, n_draws)
    s1, s2 = rng.uniform(EPS, 1, n_draws), rng.uniform(EPS, 1, n_draws)
    l0 = _lse_mean(_loglik(y, mu0, s0))
    l1 = _lse_mean(_loglik(y1, u1, s12) + _loglik(y2, u2, s12))
    l2 = _lse_mean(_loglik(y1, u1, s1) + _loglik(y2, u2, s2))
    return l0, l1, l2


def _log_m(y1, y2, n_draws, rng):
    l0, l1, l2 = log_marginals(y1, y2, n_draws, rng)
    return max(l1 - l0, l2 - l0), (l0, l1, l2)


def null_log_m(n1, n2, n_null=2000, n_draws=4000, rng=None):
    """log m for datasets simulated under M0 (one Gaussian), normalized like the data."""
    rng = rng or np.random.default_rng()
    out = np.empty(n_null)
    for i in range(n_null):
        a, b = _normalize(rng.standard_normal(n1), rng.standard_normal(n2))
        out[i] = _log_m(a, b, n_draws, rng)[0]
    return out


def m_test(group1, group2, n_draws=20000, n_null=2000, rng=None):
    """Berkes et al. (2011) m-test of two groups. Returns log m (natural log), m, P and the log marginals.

    P is the share of M0-simulated datasets with log m at or above the observed one: a frequentist P-value for
    the Bayes-factor statistic, not the probability that M0 is true. Its resolution is 1 / n_null.
    """
    rng = rng or np.random.default_rng(0)
    if min(len(group1), len(group2)) < 2:
        raise ValueError("each group needs at least 2 values")
    a, b = _normalize(group1, group2)
    lm, (l0, l1, l2) = _log_m(a, b, n_draws, rng)
    nul = null_log_m(len(a), len(b), n_null=n_null, n_draws=max(1000, n_draws // 5), rng=rng)
    p = float((nul >= lm).mean())
    return {"log_m": float(lm), "m": float(np.exp(lm)), "p": p, "p_resolution": 1 / n_null,
            "log_marginal": {"M0": l0, "M1": l1, "M2": l2}, "best": ["M1", "M2"][int(l2 > l1)],
            "n": [len(a), len(b)]}


# ---------------------------------------------------------------- trends with age

def age_trend(ages, values):
    """Spearman's rho and its P-value across animals (scipy)."""
    from scipy.stats import spearmanr
    r = spearmanr(ages, values)
    return {"rho": float(r.statistic if hasattr(r, "statistic") else r[0]), "p": float(r.pvalue if hasattr(r, "pvalue") else r[1]),
            "n": int(len(values))}


# ---------------------------------------------------------------- sparseness

def rates(spike_times, intervals, bin_s=0.01):
    """Firing rates (Hz) in bins of bin_s inside the intervals, pooled in order: rows = bins, columns = units."""
    blocks = []
    for a, b in intervals:
        edges = np.arange(a, b + bin_s / 2, bin_s)
        if len(edges) < 2:
            continue
        blocks.append(np.stack([np.histogram(st, edges)[0] for st in spike_times], axis=1) / bin_s)
    return np.concatenate(blocks) if blocks else np.zeros((0, len(spike_times)))


def _tr(r, axis):
    n = r.shape[axis]
    m1 = r.mean(axis)
    m2 = (r * r).mean(axis)
    with np.errstate(invalid="ignore", divide="ignore"):
        s = (1 - m1 * m1 / m2) / (1 - 1 / n)
    return s


def lifetime_sparseness(r):
    """Eq. S34: TR of each channel over time, averaged over channels (silent channels left out)."""
    return float(np.nanmean(_tr(np.asarray(r, float), 0)))


def population_sparseness(r):
    """Eqs. S35-S36: rates divided by each channel's RMS over time, then TR across channels per time bin,
    averaged over bins in which any channel fired."""
    r = np.asarray(r, float)
    rms = np.sqrt((r * r).mean(0))
    r = np.divide(r, rms, out=np.zeros_like(r), where=rms > 0)   # a silent channel stays at 0
    return float(np.nanmean(_tr(r, 1)))


def activity_sparseness(r, percentile=68):
    """Eq. S37: mean over time of the fraction of channels NOT above their own `percentile` (68th)."""
    r = np.asarray(r, float)
    thr = np.percentile(r, percentile, axis=0)
    active = r > thr[None, :]
    return float((1 - active.mean(1)).mean())


def sparseness(r):
    """All three measures for one rate matrix."""
    return {"lifetime": lifetime_sparseness(r), "population": population_sparseness(r), "activity": activity_sparseness(r)}
