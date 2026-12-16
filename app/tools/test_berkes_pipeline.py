"""Tests for hippsim.analysis.berkes_pipeline on synthetic spike trains (no data download).
  python -m pytest tools/test_berkes_pipeline.py
"""
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from hippsim.analysis import berkes_pipeline as bp  # noqa: E402


def synth(rng, t0, t1, rates, drive_hz, gain, n_units=8):
    """Units firing with a shared fluctuating drive; returns spike times per unit in [t0, t1)."""
    dt = 0.002
    t = np.arange(t0, t1, dt)
    z = np.zeros(len(t)); a = np.exp(-dt / 0.05)
    noise = rng.standard_normal(len(t))
    for i in range(1, len(t)):
        z[i] = a * z[i - 1] + np.sqrt(1 - a * a) * noise[i]
    out = []
    for k in range(n_units):
        lam = rates[k] * np.clip(1 + gain * z, 0, None)
        out.append(t[rng.random(len(t)) < lam * dt] + rng.random() * dt * 0.5)
    return out


def merge(*parts):
    return [np.sort(np.concatenate(p)) for p in zip(*parts)]


def test_binarize_and_words():
    st = [np.array([0.0005, 0.0031]), np.array([0.0012])]
    r = bp.binarize(st, [(0.0, 0.004)])
    assert r.tolist() == [[1, 1], [0, 0]] or r.tolist() == [[1, 1], [1, 0]]
    assert r.shape == (2, 2)
    assert bp.words(np.array([[1, 0], [1, 1]])).tolist() == [2, 3]


def test_same_process_matches_different_does_not():
    rng = np.random.default_rng(0)
    rates = rng.uniform(2, 8, 8)                              # 8 units (256 words): 60,000 words is plenty
    spont = synth(rng, 0, 120, rates, 0, 1.2)
    same = synth(rng, 200, 320, rates, 0, 1.2)                 # evoked = same generative process
    diff = synth(rng, 400, 520, rates * 2.5, 0, 0.2)          # evoked = higher rates, weak shared drive
    st = merge(spont, same, diff)
    res = bp.analyse(st, {"spontaneous": [(0, 120)], "same": [(200, 320)], "different": [(400, 520)]})
    assert res["n_words"] == 60000 and res["n_units"] == 8
    assert res["same"]["kl_aEA_SA"] < 0.25 * res["different"]["kl_aEA_SA"]
    # SA is correlated through the shared drive: removing correlations moves it away from 'same'
    assert res["same"]["kl_aEA_SA_factorized"] > res["same"]["kl_aEA_SA"]
    assert res["same"]["baseline_self"] >= 0 or abs(res["same"]["baseline_self"]) < 5


def test_sixteen_units_need_long_recordings():
    """With 16 units (65,536 words) and 2 min per condition the estimate for two samples of one process is far
    from 0; the paper used 750,000 words (25 min) per condition. Guards the note in berkes_pipeline."""
    rng = np.random.default_rng(1)
    rates = rng.uniform(2, 8, 16)
    st = merge(synth(rng, 0, 120, rates, 0, 1.2, 16), synth(rng, 200, 320, rates, 0, 1.2, 16))
    res = bp.analyse(st, {"spontaneous": [(0, 120)], "same": [(200, 320)]})
    assert res["same"]["kl_aEA_SA"] > 50
