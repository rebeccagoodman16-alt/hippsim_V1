"""
Shared functions for the spike-train spectra figures (Figs. 1-7).

Inputs (from the Allen Visual Coding Neuropixels sessions, L2/3 V1 units):
    allen_V1_L23_spikes_brain_observatory_23sessions.h5
    allen_V1_L23_spikes_functional_connectivity_19sessions.h5

Each file: one group per session ->
    attrs        session_type, age_in_days, genotype, n_V1, n_L23
    units/       id, ndepth, firing_rate, ...
    spike_times/ <unit_id> -> spike times (s)
    epochs/      <stimulus>/start_time, stop_time
    running_speed/data, timestamps
"""
import h5py
import numpy as np
from scipy.signal.windows import dpss

FILES = ["allen_V1_L23_spikes_brain_observatory_23sessions.h5",
         "allen_V1_L23_spikes_functional_connectivity_19sessions.h5"]

# colors used in every figure
PAL = {"Spontaneous": "#1F3F8F", "Natural movie 3": "#D63C8A",
       "Natural movie 1": "#9E2A6B", "Natural movie": "#D63C8A",
       "Drifting gratings": "#3C82CF"}
LS = {"Spontaneous": "-", "Natural movie 3": "-", "Natural movie 1": "--",
      "Natural movie": "--", "Drifting gratings": ":"}

MOVIES = ["natural_movie_one", "natural_movie_three", "natural_movie_one_more_repeats"]
GRATINGS = ["drifting_gratings", "drifting_gratings_75_repeats"]


def merge_segments(start, stop, gap=0.1):
    """Merge back-to-back presentations (movie frames, grating trials) into segments."""
    order = np.argsort(start)
    start, stop = start[order], stop[order]
    segs, (a, b) = [], (start[0], stop[0])
    for s, e in zip(start[1:], stop[1:]):
        if s - b < gap:
            b = max(b, e)
        else:
            segs.append((a, b))
            a, b = s, e
    segs.append((a, b))
    return segs


def condition_windows(epochs, win, split_movies=False):
    """Non-overlapping window starts (s) inside each condition.
    Spontaneous: gray-screen blocks >= 30 s. Movies: merged frames.
    Gratings: one window set per 2 s trial."""
    def starts(segs):
        return [t for a, b in segs for t in np.arange(a, b - win + 1e-9, win)]
    out = {}
    if "spontaneous" in epochs:
        e = epochs["spontaneous"]
        out["Spontaneous"] = starts([(a, b) for a, b in zip(e["start_time"][:], e["stop_time"][:]) if b - a >= 30])
    for n in MOVIES:
        if n in epochs:
            name = {"natural_movie_three": "Natural movie 3"}.get(n, "Natural movie 1") if split_movies else "Natural movie"
            e = epochs[n]
            out.setdefault(name, []).extend(starts(merge_segments(e["start_time"][:], e["stop_time"][:])))
    for n in GRATINGS:
        if n in epochs:
            e = epochs[n]
            out["Drifting gratings"] = starts(list(zip(e["start_time"][:], e["stop_time"][:])))
    return {k: v for k, v in out.items() if len(v)}


class Spectra:
    """Multitaper spike-train spectrum for one bin width and window length."""

    def __init__(self, dt=0.002, win=2.0, nw=2, k=3):
        self.dt, self.win = dt, win
        self.nb = int(round(win / dt))
        self.tapers = dpss(self.nb, nw, k)          # unit-norm DPSS tapers, shape (k, nb)
        self.k = k
        self.freqs = np.fft.rfftfreq(self.nb, dt)

    def counts(self, t, t0):
        idx = ((t[(t >= t0) & (t < t0 + self.win)] - t0) / self.dt).astype(int)
        return np.bincount(idx, minlength=self.nb)[:self.nb].astype(float)

    def psd(self, t, starts, unit="poisson"):
        """unit='poisson': divided by mean count per bin, so a Poisson train = 1.
        unit='hz': (spikes/s)^2/Hz = 1/s, saturating at the firing rate (Pena 2018, Eq. 5)."""
        P, m = np.zeros(len(self.freqs)), 0.0
        for t0 in starts:
            n = self.counts(t, t0)
            m += n.mean()
            P += (np.abs(np.fft.rfft(self.tapers * (n - n.mean()), axis=1)) ** 2).mean(0)
        P /= len(starts)
        m /= len(starts)
        rate = m / self.dt
        if unit == "poisson":
            return (P / m if m > 0 else np.full_like(P, np.nan)), rate
        return P / self.dt, rate

    def acf(self, t, starts, max_lag=1.0):
        """Unbiased autocorrelation of the mean-subtracted rate, (spikes/s)^2, from the zero-padded FFT."""
        L = int(max_lag / self.dt)
        overlap = self.nb - np.abs(np.arange(-L, L + 1))
        A = np.zeros(2 * L + 1)
        for t0 in starts:
            r = self.counts(t, t0) / self.dt
            r -= r.mean()
            c = np.fft.irfft(np.abs(np.fft.rfft(r, 2 * self.nb)) ** 2, 2 * self.nb)
            A += np.concatenate([c[-L:], c[:L + 1]])
        return np.arange(-L, L + 1) * self.dt, A / len(starts) / overlap


def band(freqs, S, lo, hi):
    m = (freqs >= lo) & (freqs < hi)
    return np.nanmean(S[..., m], axis=-1)


def sessions(path):
    """Yield (session_key, group) for every session in one file."""
    with h5py.File(path, "r") as f:
        for key in f:
            yield key, f[key]
