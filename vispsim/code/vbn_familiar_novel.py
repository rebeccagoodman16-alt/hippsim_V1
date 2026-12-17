"""Familiar vs novel images in the Allen Visual Behavior Neuropixels dataset: is evoked activity to
familiar images closer to spontaneous activity than evoked activity to novel images (Berkes et al. 2011's
learned prior), in VISp L2/3 and CA1, within each mouse?

Each mouse has two sessions: one with its trained (familiar) image set and one with a novel set.
Per session: the 289 s gray screen (about 76 min in), the passive replay of the task images (86-146 min),
and the last part of the active task block (ending about 60 min). All KL comparisons use the same
length (half the gray screen) and the 8 most active units per region.

    python vbn_familiar_novel.py --cache ~/allen_cache/vbn            # all eligible mice
    python vbn_familiar_novel.py --cache ~/allen_cache/vbn --mice 4   # pilot

Writes ../data/vbn_familiar_novel.csv and ../data/vbn_sessions.csv.
"""
import argparse, os, sys, time, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, h5py

HERE = Path(__file__).resolve().parent; DATA = HERE.parent / "data"
B = "https://visual-behavior-neuropixels-data.s3.us-west-2.amazonaws.com/visual-behavior-neuropixels/"
META = ("project_metadata/ecephys_sessions.csv", "project_metadata/units.csv", "project_metadata/channels.csv")


def tables(cache):
    for f in META:
        p = cache / os.path.basename(f)
        if not p.exists():
            p.write_bytes(urllib.request.urlopen(B + f, timeout=300).read())
    S = pd.read_csv(cache / "ecephys_sessions.csv")
    U = pd.read_csv(cache / "units.csv", usecols=["unit_id", "ecephys_probe_id", "ecephys_session_id", "amplitude_cutoff", "isi_violations",
                                                   "presence_ratio", "structure_acronym", "probe_vertical_position", "quality", "valid_data"])
    Ch = pd.read_csv(cache / "channels.csv", usecols=["ecephys_probe_id", "probe_vertical_position", "structure_acronym"])
    good = U[(U.isi_violations < 0.5) & (U.amplitude_cutoff < 0.1) & (U.presence_ratio > 0.9) & (U.quality == "good") & (U.valid_data != False)].copy()
    span = Ch[Ch.structure_acronym == "VISp"].groupby("ecephys_probe_id").probe_vertical_position.agg(["min", "max"])
    v = good[good.structure_acronym == "VISp"].join(span, on="ecephys_probe_id")
    depth = (v["max"] - v.probe_vertical_position) / (v["max"] - v["min"])   # 0 = top of VISp on the probe, 1 = bottom
    good["l23"] = False; good.loc[v.index, "l23"] = depth.between(0.11, 0.39)
    cnt = good.groupby("ecephys_session_id").apply(lambda d: pd.Series(dict(visp_l23=int(d.l23.sum()), ca1=int((d.structure_acronym == "CA1").sum()))))
    S = S.join(cnt, on="ecephys_session_id")
    S["clean"] = S.abnormal_histology.isna() & S.abnormal_activity.isna()
    return S, good


def eligible(S, min_l23=8, min_ca1=20):
    m = S.groupby("mouse_id").agg(n=("ecephys_session_id", "size"), l23=("visp_l23", "min"), ca1=("ca1", "min"),
                                  levels=("experience_level", lambda x: set(x)))
    keep = m[(m.n == 2) & (m.l23 >= min_l23) & (m.ca1 >= min_ca1) & m.levels.apply(lambda s: s == {"Familiar", "Novel"})]
    return S[S.mouse_id.isin(keep.index)].sort_values(["mouse_id", "session_number"])


def extract(cache, sid, good):
    import remfile
    out = cache / f"sess_{sid}.h5"
    if out.exists():
        return out
    f = h5py.File(remfile.File(B + f"behavior_ecephys_sessions/{sid}/ecephys_session_{sid}.nwb"), "r")
    want = good[(good.ecephys_session_id == sid) & (good.l23 | (good.structure_acronym == "CA1"))].set_index("unit_id")
    ids = f["units/id"][:]; idx = f["units/spike_times_index"][:]; row = {u: i for i, u in enumerate(ids)}
    tmp = out.with_suffix(".part")
    with h5py.File(tmp, "w") as o:
        for u, r in want.iterrows():
            i = row[u]; a = idx[i - 1] if i > 0 else 0
            d = o.create_dataset(f"spikes/{u}", data=f["units/spike_times"][a:idx[i]])
            d.attrs["region"] = "VISp" if r.structure_acronym == "VISp" else "CA1"
        I = f["intervals"][[k for k in f["intervals"] if k.startswith("Natural_Images")][0]]
        for c in ("start_time", "stop_time", "active", "is_change", "omitted", "is_image_novel", "stimulus_block"):
            o.create_dataset(f"images/{c}", data=I[c][:])
        for c in ("start_time", "stop_time"):
            o.create_dataset(f"spont/{c}", data=f["intervals/spontaneous_presentations"][c][:])
        o.create_dataset("running/t", data=f["processing/running/speed/timestamps"][:])
        o.create_dataset("running/speed", data=f["processing/running/speed/data"][:])
    tmp.rename(out); return out


def analyse(p, sid):
    import visp_ca1_adult as va
    bp, SP = va.bp, va.SP
    with h5py.File(p, "r") as o:
        sp = {int(k): (o["spikes"][k].attrs["region"], o["spikes"][k][:]) for k in o["spikes"]}
        im = {k: o["images"][k][:] for k in o["images"]}
        s0, s1 = o["spont/start_time"][:], o["spont/stop_time"][:]; rt, rv = o["running/t"][:], o["running/speed"][:]
    k = np.argmax(s1 - s0); spont = (s0[k], s1[k])
    act = im["active"].astype(bool)
    active = (im["start_time"][act].min(), im["stop_time"][act].max()); pas = (im["start_time"][~act].min(), im["stop_time"][~act].max())
    h = (spont[1] - spont[0]) / 2
    seg = {"spont_a": (spont[0], spont[0] + h), "spont_b": (spont[1] - h, spont[1]), "passive_early": (pas[0], pas[0] + h),
           "passive_late": (pas[1] - h, pas[1]), "active_late": (active[1] - h, active[1])}
    reg = {r: [st for _, (rr, st) in sp.items() if rr == r] for r in ("VISp", "CA1")}
    spd = lambda iv: np.abs(rv[(rt >= iv[0]) & (rt < iv[1])]).mean()
    rows = []
    for r, lst in reg.items():
        top = sorted(lst, key=lambda s: ((s > spont[0]) & (s < pas[1])).sum(), reverse=True)[:8]
        X = {k_: bp.binarize(top, [iv]) for k_, iv in seg.items()}; n = min(len(x) for x in X.values())
        KL = lambda a, b: bp.kl_bits_per_s(X[a][:n], X[b][:n], rng=np.random.default_rng(1))[0]
        d = dict(session=sid, region=r, n_units=len(lst), seconds=n * 0.002,
                 kl_spont_halves=KL("spont_a", "spont_b"), kl_passive_spont=KL("passive_early", "spont_b"),
                 kl_passive_late_spont=KL("passive_late", "spont_b"), kl_active_spont=KL("active_late", "spont_a"),
                 kl_passive_early_late=KL("passive_early", "passive_late"))
        for k_ in seg:
            d[f"rate_{k_}"] = X[k_][:n].mean() / 0.002
        for cond, (a, b) in (("spont", spont), ("passive", (pas[0], min(pas[1], pas[0] + 1800)))):
            starts = list(np.arange(a, b - 2, 2.0)); S = []
            for st in lst:
                P, rate = SP.psd(st, starts)
                if rate >= 0.5: S.append(P)
            S = np.array(S)
            d[f"low_{cond}"] = np.nanmedian(va.band(SP.freqs, S, 1, 4))
            fl = (va.band(SP.freqs, S, 2, 4) + va.band(SP.freqs, S, 14, 20)) / 2
            d[f"theta_{cond}"] = np.nanmedian(va.band(SP.freqs, S, 6, 10) / fl)
        d.update(speed_spont=spd(spont), speed_passive=spd(pas), speed_active=spd(active), t_spont_min=spont[0] / 60, t_passive_min=pas[0] / 60)
        rows.append(d)
    return pd.DataFrame(rows)


def figure(out):
    """Familiar vs novel, paired within mice, several views; prints the statistics."""
    import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
    from scipy.stats import wilcoxon
    plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
                         "legend.fontsize": 7, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
                         "axes.titlelocation": "left", "savefig.dpi": 400, "savefig.bbox": "tight"})
    COL = {"VISp": "#D63C8A", "CA1": "#1F3F8F"}
    V = pd.read_csv(DATA / "vbn_familiar_novel.csv"); S = pd.read_csv(DATA / "vbn_sessions.csv")
    order = S.sort_values("session_number").groupby("mouse_id").experience_level.first().rename("first")
    V["log_ratio"] = np.log2(V.kl_passive_spont / V.kl_spont_halves)
    W = V.pivot_table(index=["mouse_id", "region"], columns="experience",
                      values=["kl_passive_spont", "kl_spont_halves", "log_ratio", "kl_passive_early_late", "rate_passive_early", "rate_spont_a", "speed_passive"]).reset_index()
    W.columns = [c[0] if c[1] == "" else c for c in W.columns]
    W["first"] = W["mouse_id"].map(order)
    def st(a, b):
        m = np.isfinite(a) & np.isfinite(b); return np.median(a[m]), np.median(b[m]), int((b[m] > a[m]).sum()), int(m.sum()), wilcoxon(a[m], b[m]).pvalue
    def logy(ax, t=(1, 3, 10, 30, 100)):
        ax.set_yscale("log"); ax.set_yticks(t); ax.set_yticklabels([f"{x:g}" for x in t]); ax.minorticks_off()
    fig, axs = plt.subplots(3, 3, figsize=(7.2, 7.4))
    for i, reg in enumerate(("VISp", "CA1")):
        w = W[W.region == reg]
        for j, (col, lab, lg) in enumerate((("kl_passive_spont", "KL images vs gray (bits/s)", True), ("log_ratio", "log₂(KL / gray baseline)", False))):
            ax = axs[i, j]; a = w[(col, "Familiar")].values; b = w[(col, "Novel")].values
            for x, y, f in zip(a, b, w["first"]):
                ax.plot([0, 1], [x, y], color="0.75" if f == "Familiar" else "#C8961E", lw=.7)
            ax.scatter(np.zeros(len(a)), a, s=10, color=COL[reg], alpha=.5); ax.scatter(np.ones(len(b)), b, s=10, color=COL[reg])
            for x, v in ((0, a), (1, b)): ax.plot([x - .18, x + .18], [np.nanmedian(v)] * 2, color="k", lw=2)
            ma, mb, k, n, p = st(a, b); print(f"{reg} {col}: familiar {ma:.2f}, novel {mb:.2f}, novel higher {k}/{n}, p = {p:.3g}")
            ax.set_xticks([0, 1]); ax.set_xticklabels(["Familiar", "Novel"]); ax.set_xlim(-.4, 1.4); ax.set_ylabel(lab)
            ax.set_title(f"{reg}\nnovel higher {k}/{n}, p = {p:.2g}")
            if lg: logy(ax)
        ax = axs[i, 2]; a = w[("kl_passive_spont", "Familiar")]; b = w[("kl_passive_spont", "Novel")]
        for f, mk in (("Familiar", "o"), ("Novel", "^")):
            s = w["first"] == f; ax.scatter(a[s], b[s], s=16, marker=mk, color=COL[reg], label=f"{f.lower()} day first")
        lo, hi = np.nanmin([a.min(), b.min()]), np.nanmax([a.max(), b.max()]); ax.plot([lo, hi], [lo, hi], ":", color="0.5", lw=.8)
        logy(ax, (1, 3, 10, 30, 100)); ax.set_xscale("log"); ax.set_xticks((1, 3, 10, 30, 100)); ax.set_xticklabels(["1", "3", "10", "30", "100"])
        ax.set_xlabel("Familiar day (bits/s)"); ax.set_ylabel("Novel day (bits/s)"); ax.set_title(f"{reg}: KL images vs gray"); ax.legend(loc="lower right", fontsize=6)
    ax = axs[2, 0]
    for k_, reg in enumerate(("VISp", "CA1")):
        w = W[W.region == reg]; d = np.log2(w[("kl_passive_spont", "Novel")] / w[("kl_passive_spont", "Familiar")])
        for f, off, c in (("Familiar", -.15, "0.5"), ("Novel", .15, "#C8961E")):
            v = d[w["first"] == f]; ax.scatter(k_ + off + np.random.default_rng(1).uniform(-.05, .05, len(v)), v, s=12, color=c)
    ax.axhline(0, color="0.5", lw=.7); ax.set_xticks([0, 1]); ax.set_xticklabels(["VISp", "CA1"]); ax.set_ylabel("log₂(novel / familiar KL)")
    ax.set_title("By day order (gray: familiar first)")
    ax = axs[2, 1]
    for reg in ("VISp", "CA1"):
        w = W[W.region == reg]
        for e, mk in (("Familiar", "o"), ("Novel", "^")):
            ax.scatter(w[("kl_passive_early_late", e)], w[("kl_passive_spont", e)], s=12, marker=mk, color=COL[reg], alpha=.7)
    ax.plot([.3, 300], [.3, 300], ":", color="0.5", lw=.8); ax.set_xscale("log"); ax.set_yscale("log")
    ax.set_xlabel("KL replay start vs end"); ax.set_ylabel("KL images vs gray"); ax.set_title("Against drift within the replay")
    ax = axs[2, 2]; w = W[W.region == "VISp"]
    a = w[("rate_passive_early", "Familiar")] - w[("rate_spont_a", "Familiar")]; b = w[("rate_passive_early", "Novel")] - w[("rate_spont_a", "Novel")]
    for x, y in zip(a, b): ax.plot([0, 1], [x, y], color="0.75", lw=.7)
    ax.scatter(np.zeros(len(a)), a, s=10, color=COL["VISp"], alpha=.5); ax.scatter(np.ones(len(b)), b, s=10, color=COL["VISp"])
    ma, mb, k, n, p = st(a.values, b.values); print(f"VISp rate gain images - gray: familiar {ma:.2f}, novel {mb:.2f}, {k}/{n}, p = {p:.3g}")
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Familiar", "Novel"]); ax.set_xlim(-.4, 1.4); ax.set_ylabel("Rate, images − gray (Hz)")
    ax.set_title(f"VISp rate gain (8 units)\np = {p:.2g}")
    for e in ("Familiar", "Novel"):
        print(f"running during replay, {e}: {np.nanmedian(W[W.region=='VISp'][('speed_passive', e)]):.2f} cm/s")
    print("day order:", order.value_counts().to_dict())
    for k_, ax in enumerate(axs.flat):
        ax.text(-0.38, 1.12, "abcdefghi"[k_], transform=ax.transAxes, fontweight="bold", fontsize=10, va="bottom")
    fig.subplots_adjust(hspace=.95, wspace=.6)
    fig.savefig(out / "fig12_familiar_novel.png"); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--cache"); ap.add_argument("--mice", type=int); ap.add_argument("--figure")
    a = ap.parse_args()
    if a.figure:
        figure(Path(a.figure)); sys.exit()
    cache = Path(a.cache).expanduser(); cache.mkdir(parents=True, exist_ok=True)
    S, good = tables(cache); E = eligible(S)
    if a.mice:
        E = E[E.mouse_id.isin(E.mouse_id.unique()[:a.mice])]
    cols = ["mouse_id", "ecephys_session_id", "session_number", "experience_level", "image_set", "prior_exposures_to_image_set",
            "age_in_days", "sex", "genotype", "visp_l23", "ca1", "clean"]
    E[cols].to_csv(DATA / "vbn_sessions.csv", index=False)
    print(f"{E.mouse_id.nunique()} mice, {len(E)} sessions", flush=True)
    out = []
    for _, r in E.iterrows():
        t0 = time.time(); sid = int(r.ecephys_session_id)
        try:
            d = analyse(extract(cache, sid, good), sid)
        except Exception as e:
            print(sid, "failed:", e, flush=True); continue
        d["mouse_id"] = r.mouse_id; d["day"] = r.session_number; d["experience"] = r.experience_level
        out.append(d); print(sid, r.experience_level, f"{time.time() - t0:.0f} s", flush=True)
        pd.concat(out).to_csv(DATA / "vbn_familiar_novel.csv", index=False)
