"""VISp L2/3 and CA1 in adult mice: spike-train spectra, cross-region coupling and Berkes KL.

Data: Allen Visual Coding - Neuropixels, functional-connectivity sessions (Siegle et al. 2021).

  python vispsim/code/visp_ca1_adult.py --cache ~/allen_cache/visp_ca1

1. Metadata (sessions, units, channels, probes .csv) from the Allen S3 bucket.
2. Sessions with >= 16 good VISp and >= 16 good CA1 units (Allen quality defaults).
3. For each, streams only the chosen units' spike times, the stimulus epochs and running speed
   (h5py over HTTP range reads with remfile; about 20-60 s and 50-160 MB per session).
4. Spectra (Spectra in spike_spectra.py), VISp-CA1 coherence of summed spike trains,
   50 ms pairwise count correlations, and Berkes KL on the 8 most active units per region
   (hippsim.analysis.berkes_pipeline).
5. Writes visp_ca1_sessions.csv (one row per session x region x condition) and curves_<session>.npz.
6. Running vs still: coupling and CA1 theta in running and still windows -> visp_ca1_running.csv.

Needs numpy, pandas, scipy, h5py, remfile.
"""
from __future__ import annotations

import argparse
import os
import sys
import urllib.request
from pathlib import Path

import h5py
import numpy as np
import pandas as pd
import remfile

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parents[1]))
sys.path.insert(0, str(HERE))
from hippsim.analysis import berkes_pipeline as bp  # noqa: E402
from spike_spectra import Spectra, band, merge_segments  # noqa: E402

BUCKET = "https://allen-brain-observatory.s3.us-west-2.amazonaws.com/visual-coding-neuropixels/ecephys-cache/"
L23 = (0.11, 0.39)          # L2/3 as a fraction of VISp depth along the probe (fixed band, as in Part 6)
STILL_CM_S = 2.0            # a 2 s window is "still" when mean |wheel speed| is below this
SP = Spectra(dt=0.002, win=2.0, nw=2, k=3)


def get(cache: Path, name: str) -> Path:
    p = cache / name
    if not p.exists():
        with urllib.request.urlopen(BUCKET + name, timeout=300) as r:
            p.write_bytes(r.read())
    return p


def good_units(cache: Path) -> tuple[pd.DataFrame, pd.DataFrame]:
    sess = pd.read_csv(get(cache, "sessions.csv"))
    units = pd.read_csv(get(cache, "units.csv"))
    ch = pd.read_csv(get(cache, "channels.csv"))
    pr = pd.read_csv(get(cache, "probes.csv"))
    u = units.merge(ch[["id", "ecephys_probe_id", "probe_vertical_position", "ecephys_structure_acronym"]]
                    .rename(columns={"id": "ecephys_channel_id"}), on="ecephys_channel_id")
    u = u.merge(pr[["id", "ecephys_session_id"]].rename(columns={"id": "ecephys_probe_id"}), on="ecephys_probe_id")
    g = u[(u.isi_violations < 0.5) & (u.amplitude_cutoff < 0.1) & (u.presence_ratio > 0.9)].copy()
    vis = ch[ch.ecephys_structure_acronym == "VISp"].groupby("ecephys_probe_id").probe_vertical_position.agg(["min", "max"])
    g = g.join(vis, on="ecephys_probe_id")
    g["vfrac"] = (g["max"] - g.probe_vertical_position) / (g["max"] - g["min"])
    return sess, g


def fetch(cache: Path, sid: int, good: pd.DataFrame) -> Path:
    out = cache / f"sess_{sid}.h5"
    if out.exists():
        return out
    g = good[good.ecephys_session_id == sid]
    v = g[(g.ecephys_structure_acronym == "VISp") & g.vfrac.between(*L23)]
    c = g[g.ecephys_structure_acronym == "CA1"]
    want = {**{int(i): "VISp" for i in v.id}, **{int(i): "CA1" for i in c.id}}
    f = h5py.File(remfile.File(BUCKET + f"session_{sid}/session_{sid}.nwb"), "r")
    ids, idx, st = f["units/id"][:], f["units/spike_times_index"][:], f["units/spike_times"]
    pos = {int(k): j for j, k in enumerate(ids)}
    tmp = out.with_suffix(".tmp")
    with h5py.File(tmp, "w") as o:
        for uid, reg in want.items():
            j = pos.get(uid)
            if j is None:
                continue
            d = o.create_dataset(f"spikes/{uid}", data=st[(idx[j - 1] if j else 0):idx[j]])
            d.attrs["region"] = reg
        for name in f["intervals"]:
            if name.endswith("_presentations"):
                o.create_dataset(f"epochs/{name}/start", data=f[f"intervals/{name}/start_time"][:])
                o.create_dataset(f"epochs/{name}/stop", data=f[f"intervals/{name}/stop_time"][:])
        rs = f["processing/running/running_speed"]
        o.create_dataset("running/speed", data=rs["data"][:])
        o.create_dataset("running/t", data=rs["timestamps"][:])
    os.replace(tmp, out)
    return out


def load(path: Path):
    with h5py.File(path) as o:
        sp = {int(k): (o["spikes"][k].attrs["region"], o["spikes"][k][:]) for k in o["spikes"]}
        ep = {k: (o["epochs"][k]["start"][:], o["epochs"][k]["stop"][:]) for k in o["epochs"]}
        run = (o["running/t"][:], o["running/speed"][:])
    return sp, ep, run


def windows(ep, win=2.0):
    starts = lambda segs: [t for a, b in segs for t in np.arange(a, b - win + 1e-9, win)]
    a, b = ep["spontaneous_presentations"]
    spont = [(x, y) for x, y in zip(a, b) if y - x >= 30]
    movie = merge_segments(*ep["natural_movie_one_more_repeats_presentations"])
    return {"spont": (spont, starts(spont)), "movie": (movie, starts(movie))}


def still(starts, run, win=2.0):
    t, v = run
    out = []
    for t0 in starts:
        sel = (t >= t0) & (t < t0 + win)
        if sel.any() and np.nanmean(np.abs(v[sel])) < STILL_CM_S:
            out.append(t0)
    return out


def analyse(path: Path, sid: int, n_ca1_corr=60):
    rng = np.random.default_rng(0)
    sp, ep, run = load(path)
    W = windows(ep)
    reg = {r: [(uid, st) for uid, (rr, st) in sp.items() if rr == r] for r in ("VISp", "CA1")}
    rows, curves = [], {}
    for cond, (iv, starts) in W.items():
        for state, st0 in (("all", starts), ("still", still(starts, run))):
            if len(st0) < 30:
                continue
            for r, lst in reg.items():
                S, rates = [], []
                for _, st in lst:
                    P, rate = SP.psd(st, st0)
                    if rate >= 0.5:
                        S.append(P); rates.append(rate)
                S = np.array(S)
                curves[f"{r}|{cond}|{state}"] = np.nanmedian(S, 0)
                th = band(SP.freqs, S, 6, 10)
                flank = (band(SP.freqs, S, 2, 4) + band(SP.freqs, S, 14, 20)) / 2
                rows.append(dict(session=sid, region=r, cond=cond, state=state, n_units=len(S), n_windows=len(st0),
                                 seconds=len(st0) * 2.0, rate_median=np.median(rates),
                                 lowfreq_1_4=np.nanmedian(band(SP.freqs, S, 1, 4)), theta_6_10=np.nanmedian(th),
                                 theta_index=np.nanmedian(th / flank)))
        X = Y = XY = 0
        for t0 in starts:
            a = sum(SP.counts(s, t0) for _, s in reg["VISp"]); b = sum(SP.counts(s, t0) for _, s in reg["CA1"])
            fa = np.fft.rfft(SP.tapers * (a - a.mean()), axis=1); fb = np.fft.rfft(SP.tapers * (b - b.mean()), axis=1)
            X = X + (abs(fa) ** 2).sum(0); Y = Y + (abs(fb) ** 2).sum(0); XY = XY + (fa * fb.conj()).sum(0)
        coh = abs(XY) ** 2 / (X * Y)
        curves[f"coh|{cond}"] = coh
        counts = lambda st: np.concatenate([np.histogram(st, np.arange(a, b, 0.05))[0] for a, b in iv])
        V = np.array([counts(s) for _, s in reg["VISp"]])
        ca = reg["CA1"]
        if len(ca) > n_ca1_corr:
            ca = [ca[i] for i in rng.choice(len(ca), n_ca1_corr, replace=False)]
        A = np.array([counts(s) for _, s in ca])
        M = np.corrcoef(np.vstack([V, A])); nv = len(V); iu = lambda k: np.triu_indices(k, 1)
        rows.append(dict(session=sid, region="pairs", cond=cond, state="all",
                         corr_within_VISp=np.nanmean(M[:nv, :nv][iu(nv)]), corr_within_CA1=np.nanmean(M[nv:, nv:][iu(len(A))]),
                         corr_between=np.nanmean(M[:nv, nv:]), coh_theta_6_10=band(SP.freqs, coh, 6, 10),
                         coh_low_1_4=band(SP.freqs, coh, 1, 4)))
    for r, lst in reg.items():
        rates = {uid: len(st) for uid, st in lst}
        top = sorted(rates, key=rates.get, reverse=True)[:8]
        sts = [dict(lst)[u] for u in top]
        rs = {c: bp.binarize(sts, W[c][0]) for c in W}
        n = min(len(x) for x in rs.values())
        kl, _ = bp.kl_bits_per_s(rs["movie"][:n], rs["spont"][:n], rng=np.random.default_rng(1))
        base = bp.baseline_bits_per_s(rs["spont"][:n], rng=np.random.default_rng(2))
        rows.append(dict(session=sid, region=r, cond="KL", state="all", kl_movie_spont=kl,
                         kl_spont_splithalf=base, kl_seconds=n * 0.002, units_in_file=len(lst)))
    return pd.DataFrame(rows), curves


def running_vs_still(path: Path, sid: int, run_cm_s: float = 5.0, min_windows: int = 60):
    """Coupling and CA1 theta in running (> run_cm_s) vs still (< STILL_CM_S) 2 s windows,
    spontaneous and movie pooled. Returns one row per state with enough windows."""
    sp, ep, run = load(path)
    W = windows(ep)
    reg = {r: [s for _, (rr, s) in sp.items() if rr == r] for r in ("VISp", "CA1")}
    t, v = run
    states = {"still": [], "running": []}
    for t0 in W["spont"][1] + W["movie"][1]:
        sel = (t >= t0) & (t < t0 + 2.0)
        if not sel.any():
            continue
        s = np.nanmean(np.abs(v[sel]))
        if s < STILL_CM_S:
            states["still"].append(t0)
        elif s > run_cm_s:
            states["running"].append(t0)
    rng = np.random.default_rng(0)
    pick = rng.choice(len(reg["CA1"]), min(60, len(reg["CA1"])), replace=False)
    rows = []
    for state, st0 in states.items():
        if len(st0) < min_windows:
            continue
        X = Y = XY = 0
        for t0 in st0:
            a = sum(SP.counts(s, t0) for s in reg["VISp"]); b = sum(SP.counts(s, t0) for s in reg["CA1"])
            fa = np.fft.rfft(SP.tapers * (a - a.mean()), axis=1); fb = np.fft.rfft(SP.tapers * (b - b.mean()), axis=1)
            X = X + (abs(fa) ** 2).sum(0); Y = Y + (abs(fb) ** 2).sum(0); XY = XY + (fa * fb.conj()).sum(0)
        coh = abs(XY) ** 2 / (X * Y)
        cnt = lambda st: np.concatenate([np.histogram(st, np.arange(t0, t0 + 2.0 + 1e-9, 0.05))[0] for t0 in st0])
        Mv = np.array([cnt(s) for s in reg["VISp"]]); Ma = np.array([cnt(reg["CA1"][i]) for i in pick])
        M = np.corrcoef(np.vstack([Mv, Ma])); nv = len(Mv)
        S = np.array([P for P, r in (SP.psd(s, st0) for s in reg["CA1"]) if r >= 0.5])
        th = band(SP.freqs, S, 6, 10) / ((band(SP.freqs, S, 2, 4) + band(SP.freqs, S, 14, 20)) / 2)
        rows.append(dict(session=sid, state=state, n_windows=len(st0), coh_theta=band(SP.freqs, coh, 6, 10),
                         coh_low=band(SP.freqs, coh, 1, 4), corr_between=np.nanmean(M[:nv, nv:]),
                         corr_within_VISp=np.nanmean(M[:nv, :nv][np.triu_indices(nv, 1)]), ca1_theta_index=np.nanmedian(th)))
    return pd.DataFrame(rows)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("--cache", default=str(Path.home() / "allen_cache" / "visp_ca1"))
    ap.add_argument("--out", default="visp_ca1_sessions.csv")
    a = ap.parse_args()
    cache = Path(a.cache).expanduser(); cache.mkdir(parents=True, exist_ok=True)
    sess, good = good_units(cache)
    fc = sess[sess.session_type == "functional_connectivity"].id
    tab = good[good.ecephys_session_id.isin(fc)].groupby(["ecephys_session_id", "ecephys_structure_acronym"]).size().unstack(fill_value=0)
    sids = [int(s) for s in tab.index if tab.loc[s, "VISp"] >= 16 and tab.loc[s, "CA1"] >= 16]
    frames = []
    for sid in sids:
        d, curves = analyse(fetch(cache, sid, good), sid)
        np.savez(cache / f"curves_{sid}.npz", F=SP.freqs, **curves)
        frames.append(d); print(sid, "done", flush=True)
    pd.concat(frames, ignore_index=True).to_csv(a.out, index=False)
    pd.concat([running_vs_still(cache / f"sess_{s}.h5", s) for s in sids], ignore_index=True).to_csv(
        Path(a.out).with_name("visp_ca1_running.csv"), index=False)


if __name__ == "__main__":
    main()
