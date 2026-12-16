"""Entropy and KL divergence of binary-word distributions, as in Berkes et al. (2011).

Python 3 port of neuro-kl (Pietro Berkes and Dmitriy Lisitsyn, 2011; https://github.com/pberkes/neuro-kl,
commit 7ec3594, unmodified copy in vendor/neuro-kl/). The estimator is the one in the paper's Supporting
Online Material, "Dissimilarity of neural activity distributions":

- each distribution gets a Dirichlet posterior, counts + alpha (alpha = 1, Eq. S9);
- KL and negative entropy are their posterior means, in bits (closed form with digamma functions);
- they are computed on the whole data (N), on halves (N/2) and on quarters (N/4), and extrapolated to
  infinite data by fitting est(N) = b0 + b1/N + b2/N**2 and keeping b0 (Eqs. S14-S15).

Changes from the original, none of which alters a result: Python 3 syntax; numpy in place of the scipy
aliases removed from scipy; `states2transition_dict` used an undefined `outer` and a float block length,
now `np.outer` and integer division, with the time-shuffled surrogate scaled to the same total count as the
real transitions (the original multiplied raw counts, which no test covered); the shuffle in `states2dict` takes an optional numpy Generator so a
run can be repeated.

Added here, not in neuro-kl: `raster_marginals_shuffle` and `spikes2poprate_dict`, the population-rate surrogate
of Okun et al. (2012).

License: GPL v3, as the original (vendor/neuro-kl/LICENSE.txt).
"""
from __future__ import annotations

import numpy as np
from scipy.special import digamma

__all__ = ["kl", "entropy", "mean_H_estimate", "mean_KL_estimate", "kl_estimation", "h_estimation",
           "spikes2states", "states2distr", "states2dict", "spikes2indep_dict", "transition_matrix",
           "states2transition_dict", "raster_marginals_shuffle", "spikes2poprate_dict"]


def kl(p, q):
    """KL(p || q) = sum_x p(x) log2(p(x) / q(x)) for two discrete distributions, in bits."""
    p, q = np.asarray(p, float), np.asarray(q, float)
    if (p == 0.).sum() + (q == 0.).sum() > 0:
        raise ValueError("Zero bins found")
    return float((p * (np.log2(p) - np.log2(q))).sum())


def entropy(p):
    """NEGATIVE entropy, sum_x p(x) log2 p(x), in bits (the sign convention of the original)."""
    p = np.asarray(p, float)
    if (p == 0.).sum() > 0:
        raise ValueError("Zero bins found")
    return float((p * np.log2(p)).sum())


def mean_H_estimate(alpha):
    """Posterior mean of the NEGATIVE entropy under a Dirichlet(alpha) posterior over p, in bits."""
    alpha = np.asarray(alpha, float)
    alpha0 = alpha.sum()
    res = (alpha * digamma(alpha + 1)).sum() / alpha0 - digamma(alpha0 + 1)
    return float(res / np.log(2.))


def mean_KL_estimate(alpha, beta):
    """Posterior mean of KL(p || q), with p ~ Dirichlet(alpha) and q ~ Dirichlet(beta), in bits."""
    alpha, beta = np.asarray(alpha, float), np.asarray(beta, float)
    alpha0, beta0 = alpha.sum(), beta.sum()
    return float(mean_H_estimate(alpha) - (alpha / alpha0 * (digamma(beta) - digamma(beta0))).sum() / np.log(2.))


def _extrapolate(Ns, est):
    # fit N**2 * est(N) = b0 N**2 + b1 N + b2, i.e. est(N) = b0 + b1/N + b2/N**2; b0 is the N -> infinity value
    return float(np.polyfit(Ns, Ns * Ns * est, 2)[0])


def kl_estimation(p_dict, q_dict, npoints, alpha=1., Ns=None):
    """Extrapolated Bayesian estimate of KL(p || q) and of p's negative entropy, in bits.

    p_dict, q_dict -- from `states2dict` (counts for fractions 1, 2 and 4 of the data)
    npoints -- number of data points behind p_dict
    Returns (kl_estimate, negative_entropy_estimate).
    """
    ns = np.array([4, 2, 1], dtype="int64")
    h_estimate, kl_estimate = np.zeros(len(ns)), np.zeros(len(ns))
    for j, d in enumerate(ns):
        h_est, kl_est = np.zeros(d), np.zeros(d)
        for i in range(d):
            p = np.asarray(p_dict[d][i], float).ravel()          # ravel: joint (transition) distributions too
            q = np.asarray(q_dict[d][i], float).ravel()
            h_est[i] = mean_H_estimate(p + alpha)
            kl_est[i] = mean_KL_estimate(p + alpha, q + alpha)
        h_estimate[j], kl_estimate[j] = h_est.mean(), kl_est.mean()
    Ns = (npoints / ns if Ns is None else np.asarray(Ns)).astype("d")
    return _extrapolate(Ns, kl_estimate), _extrapolate(Ns, h_estimate)


def h_estimation(p_dict, npoints, alpha=1., Ns=None):
    """Extrapolated Bayesian estimate of the NEGATIVE entropy of p, in bits."""
    ns = np.array([4, 2, 1], dtype="int64")
    h_estimate = np.zeros(len(ns))
    for j, d in enumerate(ns):
        h_estimate[j] = np.mean([mean_H_estimate(np.asarray(p_dict[d][i], float).ravel() + alpha) for i in range(d)])
    Ns = (npoints / ns if Ns is None else np.asarray(Ns)).astype("d")
    return _extrapolate(Ns, h_estimate)


# ---------------------------------------------------------------- data manipulation

def spikes2states(spikes):
    """Binary spikes (rows = time bins, columns = channels) -> state numbers; the first column is the highest bit."""
    spikes = np.asarray(spikes)
    if not np.all((spikes >= 0) & (spikes <= 1)):
        raise ValueError("Input array must be binary")
    nchannels = spikes.shape[1]
    pow2 = np.array([2 ** i for i in range(nchannels - 1, -1, -1)], dtype="int64")
    return (spikes.astype("int64") * pow2).sum(axis=1)


def states2distr(states, nchannels, normed=False):
    """Histogram over all 2**nchannels states: counts, or fractions if normed."""
    distr = np.bincount(np.asarray(states, dtype="int64").ravel(), minlength=2 ** nchannels).astype("d")
    return distr / distr.sum() if normed else distr


def states2dict(states, nchannels, npoints=None, fractions=(1, 2, 4), shuffle=True, rng=None):
    """Unnormalized state counts for the whole data and its halves and quarters: {fraction: [counts, ...]}.

    shuffle -- shuffle the time points first, as in the original, so the blocks share any slow trend
    rng -- numpy Generator for the shuffle (default: a new unseeded one)
    """
    states = np.asarray(states)
    if npoints is None:
        npoints = states.shape[0]
    if shuffle:
        states = states[(rng or np.random.default_rng()).permutation(states.shape[0])]
    distr = {}
    for d in fractions:
        block_len = npoints // d
        distr[d] = [states2distr(states[i * block_len:(i + 1) * block_len], nchannels) for i in range(d)]
    _check_dict_consistency(distr, npoints)
    return distr


def spikes2indep_dict(spikes, npoints=None, fractions=(1, 2, 4)):
    """Like `states2dict`, but for the distribution with all dependencies between channels removed:
    the product of each channel's firing probability (the factorized surrogate, Eq. S2)."""
    spikes = np.asarray(spikes)
    if npoints is None:
        npoints = spikes.shape[0]
    nchannels = spikes.shape[1]
    p1 = spikes.sum(0).astype("d") / spikes.shape[0]
    bits = (np.arange(2 ** nchannels)[:, None] >> np.arange(nchannels - 1, -1, -1)[None, :]) & 1
    indep = np.prod(np.where(bits == 1, p1[None, :], 1. - p1[None, :]), axis=1)
    distr = {d: [indep * (npoints / d)] * d for d in fractions}
    _check_dict_consistency(distr, npoints)
    return distr


def _check_dict_consistency(distr, npoints):
    for d in (k for k in (2, 4) if k in distr):
        sm = np.sum([np.asarray(x) for x in distr[d]], axis=0)
        assert np.sum(sm) - npoints < 1e-4
        assert np.all((sm.astype("int32") - np.asarray(distr[1][0])) < 1e-4)


def transition_matrix(y, nstates, dt=1):
    """Counts of (state at t, state at t + dt)."""
    y = np.asarray(y, dtype="int64")
    return np.bincount(y[:-dt] * nstates + y[dt:], minlength=nstates * nstates).reshape(nstates, nstates).astype("d")


def states2transition_dict(states, nchannels, dt=1, ds=(1, 2, 4), indep=False):
    """Transition counts for N, N/2 and N/4 points; indep=True gives the time-shuffled surrogate
    (the outer product of the state histogram with itself)."""
    states = np.asarray(states)
    npoints, nstates = states.shape[0], 2 ** nchannels
    distr = {}
    for d in ds:
        block_len = npoints // d
        distr[d] = []
        for i in range(d):
            part = states[i * block_len:(i + 1) * block_len]
            if not indep:
                distr[d].append(transition_matrix(part, nstates, dt=dt))
            else:
                m = states2distr(part, nchannels)
                distr[d].append(np.outer(m, m) / m.sum() ** 2 * (part.shape[0] - 1))
    return distr


# ---------------------------------------------------------------- population-rate surrogate (hippsim addition)

def raster_marginals_shuffle(spikes, n_swaps=None, rng=None, batch=True):
    """Shuffle a binary raster keeping every unit's spike count and every time bin's population count.

    Not part of neuro-kl. This is the surrogate argued for by Okun et al. (2012, J Neurosci 32:17108): it keeps
    each unit's firing rate and the distribution of population rate, and destroys any other structure, so a
    KL match that survives it is explained by rates and population-rate fluctuations alone. Each move is a
    checkerboard swap: two spikes (t1, i) and (t2, j) with no spike at (t1, j) or (t2, i) become (t1, j) and
    (t2, i). Moves start from two random spikes, so most attempts succeed even in sparse rasters.

    spikes -- binary array, rows = time bins, columns = units
    n_swaps -- attempted swaps (default: 10 x the number of spikes)
    rng -- numpy Generator
    batch -- True: attempt many swaps at once (vectorized; swaps that share a spike or a cell are dropped, so
             every applied move is valid); False: one at a time
    """
    x = np.array(spikes, dtype=np.int8, copy=True)
    rng = rng or np.random.default_rng()
    T, N = x.shape
    pt, pu = np.nonzero(x)                                   # spike positions: time bin, unit
    S = len(pt)
    n_swaps = int(10 * S) if n_swaps is None else int(n_swaps)
    if S < 2 or N < 2:
        return x
    if not batch:
        for _ in range(n_swaps):
            a, b = rng.integers(0, S, 2)
            t1, i, t2, j = pt[a], pu[a], pt[b], pu[b]
            if t1 == t2 or i == j or x[t1, j] or x[t2, i]:
                continue
            x[t1, i] = x[t2, j] = 0
            x[t1, j] = x[t2, i] = 1
            pu[a], pu[b] = j, i
        return x
    flat = x.reshape(-1)
    size = max(1024, S // 8)
    done = 0
    while done < n_swaps:
        k = min(size, n_swaps - done)
        done += k
        a, b = rng.integers(0, S, k), rng.integers(0, S, k)
        t1, i, t2, j = pt[a], pu[a], pt[b], pu[b]
        c = np.stack([t1 * N + i, t2 * N + j, t1 * N + j, t2 * N + i], 1)
        ok = (t1 != t2) & (i != j) & (flat[c[:, 2]] == 0) & (flat[c[:, 3]] == 0)
        a, b, c = a[ok], b[ok], c[ok]
        if not len(c):
            continue
        u, cnt = np.unique(np.concatenate([c.ravel(), (-1 - np.concatenate([a, b]))]), return_counts=True)
        dup = u[cnt > 1]
        keep = ~(np.isin(c, dup).any(1) | np.isin(-1 - a, dup) | np.isin(-1 - b, dup))
        a, b, c = a[keep], b[keep], c[keep]
        flat[c[:, :2].ravel()] = 0
        flat[c[:, 2:].ravel()] = 1
        pu[a], pu[b] = c[:, 2] % N, c[:, 3] % N
    return x


def spikes2poprate_dict(spikes, npoints=None, fractions=(1, 2, 4), n_swaps=None, rng=None):
    """Like `states2dict`, for the population-rate surrogate of `raster_marginals_shuffle`."""
    rng = rng or np.random.default_rng()
    x = raster_marginals_shuffle(spikes, n_swaps=n_swaps, rng=rng)
    return states2dict(spikes2states(x), np.asarray(spikes).shape[1], npoints=npoints, fractions=fractions, rng=rng)
