"""Berkes et al. (2011) analysis on spike trains: binary words, KL[aEA || SA], entropy and the three surrogates.

The core takes spike times in seconds and condition intervals, so it runs on any recording; `allen_session`
in tools/run_berkes_allen.py feeds it an Allen Brain Observatory Neuropixels session.

Steps, as in the paper's Supporting Online Material:
1. bin each unit's spikes at 2 ms and binarize (1 if any spike in the bin) -> 16-bit words (`words`);
2. pool the bins of every interval of a condition, cut all conditions to the same number of words;
3. KL[aEA || SA] and entropy with the neuro-kl estimator (Dirichlet alpha = 1, N, N/2, N/4 extrapolation);
4. surrogates for SA: factorized (Eq. S2), population rate (Okun 2012), and a movie-vs-itself baseline
   (contiguous halves, both directions averaged).
KL and entropy are returned in bits per second: bits per word x words per second (500 at 2 ms).

Data length matters. For two samples of one synthetic 16-unit process (rates 2-8 Hz, shared drive), the
extrapolated KL came out at about 212 bits/s from 2 min per condition and 19 bits/s from 10 min, against 0;
the estimator was validated at 2^16 words x 750,000 samples (25 min at 2 ms). Use the paper's length, or
fewer units (8 units: 256 words), and always report the movie-vs-itself baseline beside each KL.
"""
from __future__ import annotations

import numpy as np

from . import neuro_kl as nk

BIN_S = 0.002


def binarize(spike_times, intervals, bin_s=BIN_S):
    """Binary raster (bins x units) of the bins inside the given intervals, pooled in order.

    spike_times -- list of arrays, one per unit, in seconds
    intervals -- list of (start, stop) in seconds
    """
    blocks = []
    for a, b in intervals:
        edges = np.arange(a, b + bin_s / 2, bin_s)
        if len(edges) < 2:
            continue
        blocks.append(np.stack([np.histogram(st, edges)[0] > 0 for st in spike_times], axis=1))
    return np.concatenate(blocks).astype(np.int8) if blocks else np.zeros((0, len(spike_times)), np.int8)


def words(raster):
    """Binary raster -> state numbers (first unit = highest bit)."""
    return nk.spikes2states(raster)


def kl_bits_per_s(raster_p, raster_q, n=None, rng=None, bin_s=BIN_S):
    """Extrapolated KL[p || q] and p's entropy, in bits/s, from two rasters of the same units."""
    rng = rng or np.random.default_rng()
    n = n or min(len(raster_p), len(raster_q))
    nunits = raster_p.shape[1]
    p = nk.states2dict(words(raster_p[:n]), nunits, rng=rng)
    q = nk.states2dict(words(raster_q[:n]), nunits, rng=rng)
    k, negh = nk.kl_estimation(p, q, n)
    return k / bin_s, -negh / bin_s


def baseline_bits_per_s(raster, n=None, rng=None, bin_s=BIN_S):
    """Divergence of a condition with itself: first vs second contiguous half, both directions averaged."""
    rng = rng or np.random.default_rng()
    n = n or len(raster)
    h = n // 2
    a, b = raster[:h], raster[h:2 * h]
    return 0.5 * (kl_bits_per_s(a, b, rng=rng, bin_s=bin_s)[0] + kl_bits_per_s(b, a, rng=rng, bin_s=bin_s)[0])


def analyse(spike_times, conditions, spont="spontaneous", n_words=None, rng=None, bin_s=BIN_S):
    """KL of every condition's words to the spontaneous words, with surrogates and a baseline.

    spike_times -- list of arrays (s), one per unit (16 in the paper)
    conditions -- {name: [(start, stop), ...]}, must include `spont`
    n_words -- words per condition (default: the shortest condition's length)
    Returns a dict of results in bits/s plus the word counts used.
    """
    rng = rng or np.random.default_rng(0)
    rasters = {c: binarize(spike_times, iv, bin_s) for c, iv in conditions.items()}
    n = n_words or min(len(r) for r in rasters.values())
    if n < 4:
        raise ValueError("too few words")
    sa = rasters[spont][:n]
    nunits = sa.shape[1]
    out = {"n_words": int(n), "n_units": int(nunits), "seconds_per_condition": n * bin_s,
           "rate_hz": {c: (r[:n].mean(0) / bin_s).round(3).tolist() for c, r in rasters.items()}}
    sa_ind = nk.spikes2indep_dict(sa)
    sa_pop = nk.spikes2poprate_dict(sa, rng=rng)
    for c, r in rasters.items():
        if c == spont:
            continue
        ev = r[:n]
        pd = nk.states2dict(words(ev), nunits, rng=rng)
        kl, negh = nk.kl_estimation(pd, nk.states2dict(words(sa), nunits, rng=rng), n)
        out[c] = {"kl_aEA_SA": kl / bin_s, "entropy_aEA": -negh / bin_s,
                  "kl_aEA_SA_factorized": nk.kl_estimation(pd, sa_ind, n)[0] / bin_s,
                  "kl_aEA_SA_poprate": nk.kl_estimation(pd, sa_pop, n)[0] / bin_s,
                  "baseline_self": baseline_bits_per_s(ev, rng=rng, bin_s=bin_s)}
    out["entropy_SA"] = -nk.h_estimation(nk.states2dict(words(sa), nunits, rng=rng), n) / bin_s
    return out
