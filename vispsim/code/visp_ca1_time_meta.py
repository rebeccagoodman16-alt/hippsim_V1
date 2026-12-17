"""Time within the session, stimulus history and the mice themselves (report sections 9-11).

Three questions about the VISp L2/3 / CA1 sessions of visp_ca1_adult.py:
  1. Does activity change over the session? Every repeat of Natural Movie One (60 repeats in two
     blocks about 85 min apart): population rate, response reliability and running speed.
  2. How do the Berkes KL comparisons look against time-matched baselines? Movie block 1 and 2 vs
     the 30-min gray screen, the temporally shuffled movie, block 1 vs block 2, and early vs late
     gray screen, each against two non-overlapping stretches of the gray screen of the same length.
  3. Do any of the measures depend on age, sex or Cre line?

    python visp_ca1_time_meta.py --cache ~/allen_cache/visp_ca1   # compute (needs the session files)
    python visp_ca1_time_meta.py                                  # figures from ../data tables only

Session files are those written by visp_ca1_adult.py (fetch). The Allen session table
(sessions.csv) is read from the same cache folder.
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import wilcoxon, spearmanr, mannwhitneyu

HERE = Path(__file__).resolve().parent; DATA = HERE.parent / "data"
VC, CC, GR = "#D63C8A", "#1F3F8F", "#4A4A4A"; COL = {"VISp": VC, "CA1": CC}
plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 7,
                     "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "savefig.dpi": 400, "savefig.bbox": "tight"})
RNG = np.random.default_rng(1)


# ---------------------------------------------------------------- computation
def repeats(a, b, frames=900):
    """Movie repeats as (start, stop) from frame presentations (900 frames = one 30 s repeat)."""
    return [(a[i * frames], b[(i + 1) * frames - 1]) for i in range(len(a) // frames)]


def segments(a, b):
    g = np.where(np.diff(a) > 1)[0]; i = np.r_[0, g + 1, len(a)]
    return [(a[s], b[e - 1]) for s, e in zip(i[:-1], i[1:])]


def time_course(path, sid):
    import visp_ca1_adult as va
    sp, ep, (rt, rv) = va.load(path)
    reg = {r: [st for _, (rr, st) in sp.items() if rr == r] for r in ("VISp", "CA1")}
    reps = repeats(*ep["natural_movie_one_more_repeats_presentations"]); rows = []
    for r, lst in reg.items():
        X = np.array([[np.histogram(st, np.arange(t0, t0 + 30.0 + 1e-9, 0.1))[0][:300] for t0, _ in reps] for st in lst])
        X = X[X.sum((1, 2)) >= len(reps) * 30 * 0.5]          # units above 0.5 Hz during the movie
        blk = np.repeat([0, 1], len(reps) // 2)
        for i, (t0, t1) in enumerate(reps):
            same = blk == blk[i]; same[i] = False; ref = X[:, same].mean(1)
            c = [np.corrcoef(X[u, i], ref[u])[0, 1] for u in range(len(X)) if X[u, i].std() > 0 and ref[u].std() > 0]
            rows.append(dict(session=sid, region=r, rep=i, block=int(blk[i]), t_min=t0 / 60, rate=X[:, i].sum(1).mean() / 30,
                             reliability=np.nanmean(c) if c else np.nan, speed=np.abs(rv[(rt >= t0) & (rt < t1)]).mean(), n_units=len(X)))
    return pd.DataFrame(rows)


def kl_set(path, sid):
    import visp_ca1_adult as va
    bp = va.bp; sp, ep, _ = va.load(path)
    reg = {r: [st for _, (rr, st) in sp.items() if rr == r] for r in ("VISp", "CA1")}
    a, b = ep["spontaneous_presentations"]; spont = [(x, y) for x, y in zip(a, b) if y - x >= 30]
    long_ = max(spont, key=lambda s: s[1] - s[0]); early = [s for s in spont if s[1] <= long_[0]]
    mseg = segments(*ep["natural_movie_one_more_repeats_presentations"]); sseg = segments(*ep["natural_movie_one_shuffled_presentations"])
    out = []
    for r, lst in reg.items():
        top = sorted(lst, key=len, reverse=True)[:8]                 # 8 most active units, as in visp_ca1_adult.py
        X = {k: bp.binarize(top, iv) for k, iv in {"spont": [long_], "spont_early": early, "movieA": [mseg[0]],
                                                    "movieB": [mseg[1]], "shuffled": sseg}.items()}
        n = min(len(X["shuffled"]), len(X["movieA"]), len(X["movieB"]), len(X["spont"]) // 2)
        KL = lambda p, q: bp.kl_bits_per_s(p, q, rng=np.random.default_rng(1))[0]
        d = dict(session=sid, region=r, seconds=n * 0.002, units_in_file=len(lst))
        d["kl_movieA_spont"] = KL(X["movieA"][:n], X["spont"][:n]); d["kl_movieB_spont"] = KL(X["movieB"][:n], X["spont"][:n])
        d["kl_shuffled_spont"] = KL(X["shuffled"][:n], X["spont"][:n]); d["kl_movieA_movieB"] = KL(X["movieA"][:n], X["movieB"][:n])
        d["kl_spont_halves"] = KL(X["spont"][:n], X["spont"][-n:])
        m = min(len(X["spont_early"]), len(X["spont"]) // 2); d["early_seconds"] = m * 0.002
        d["kl_spont_early_late"] = KL(X["spont_early"][:m], X["spont"][-m:]); d["kl_spont_halves_m"] = KL(X["spont"][:m], X["spont"][-m:])
        for k in ("movieA", "movieB", "shuffled", "spont"):
            d[f"rate_{k}"] = X[k][:n].mean() / 0.002
        d.update(t_spont_long_min=long_[0] / 60, t_movieA_min=mseg[0][0] / 60, t_movieB_min=mseg[1][0] / 60, t_shuffled_min=sseg[0][0] / 60)
        out.append(d)
    return pd.DataFrame(out)


def compute(cache):
    files = sorted(Path(cache).glob("sess_*.h5"))
    sid = lambda f: int(f.stem.split("_")[1])
    pd.concat([time_course(f, sid(f)) for f in files]).to_csv(DATA / "visp_ca1_movie_repeats.csv", index=False)
    pd.concat([kl_set(f, sid(f)) for f in files]).to_csv(DATA / "visp_ca1_kl_time_shuffled.csv", index=False)
    S = pd.read_csv(Path(cache) / "sessions.csv").set_index("id")
    meta = S.loc[[sid(f) for f in files], ["age_in_days", "sex", "genotype"]].rename_axis("session").reset_index()
    meta["line"] = meta.genotype.str.extract(r"^(\w+)-IRES")[0].fillna("wt")
    meta.to_csv(DATA / "visp_ca1_mice_metadata.csv", index=False)


# ---------------------------------------------------------------- figures
def logy(ax, ticks):
    ax.set_yscale("log"); ax.set_yticks(ticks); ax.set_yticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()


def letters(axs, dx=-0.38, dy=1.12):
    for k, ax in enumerate(np.ravel(axs)):
        ax.text(dx, dy, "abcdefghijkl"[k], transform=ax.transAxes, fontweight="bold", fontsize=10, va="bottom")


def paired(ax, a, b, lab, color, ylab, ttl, log=False):
    a = np.asarray(a, float); b = np.asarray(b, float); m = np.isfinite(a) & np.isfinite(b)
    for x, y in zip(a[m], b[m]): ax.plot([0, 1], [x, y], color="0.75", lw=.6)
    ax.scatter(np.zeros(m.sum()), a[m], s=10, color=color, alpha=.5); ax.scatter(np.ones(m.sum()), b[m], s=10, color=color)
    for x, v in ((0, a[m]), (1, b[m])): ax.plot([x - .18, x + .18], [np.median(v)] * 2, color="k", lw=2)
    ax.set_xticks([0, 1]); ax.set_xticklabels(lab); ax.set_xlim(-.4, 1.4); ax.set_ylabel(ylab)
    ax.set_title(f"{ttl}\nn = {m.sum()}, p = {wilcoxon(a[m], b[m]).pvalue:.2g}")
    if log: logy(ax, (1, 3, 10, 30, 100))


def visp_ok(K):
    nf = K[K.region == "VISp"].set_index("session").units_in_file
    return nf[nf >= 8].index                                           # mice with at least 8 L2/3 units


def fig_time(T, K, out):
    ok = visp_ok(K); V = T[(T.region == "VISp") & T.session.isin(ok)]; A = T[T.region == "CA1"]
    k0 = K.iloc[0]
    fig, axs = plt.subplots(3, 3, figsize=(7.2, 7.4))
    ax = axs[0, 0]   # timeline
    blocks = [("Movie 1", k0.t_movieA_min, 15, VC), ("Shuffled", k0.t_shuffled_min, 5, "#C8961E"), ("Gray screen", k0.t_spont_long_min, 30, "0.6"),
              ("Shuffled", k0.t_shuffled_min + 65, 5, "#C8961E"), ("Movie 2", k0.t_movieB_min, 15, VC)]
    ypos = {"Movie 1": .55, "Movie 2": .55, "Gray screen": .55, "Shuffled": -.75}
    for n, t, d, c in blocks:
        ax.barh(0, d, left=t, color=c, height=.5)
    for n, x in (("Movie 1", k0.t_movieA_min + 7), ("Gray", k0.t_spont_long_min + 15), ("Movie 2", k0.t_movieB_min + 7)):
        ax.text(x, .45, n, ha="center", fontsize=6.5)
    ax.text(k0.t_shuffled_min + 35, -.75, "Shuffled (both)", ha="center", fontsize=6.5, color="#C8961E")
    ax.set_ylim(-1, 1); ax.set_yticks([]); ax.set_xlim(0, 145); ax.set_xlabel("Time in session (min)"); ax.set_title("Session order (all mice)")
    ax.spines["left"].set_visible(False)
    for j, (col, lab) in enumerate((("rate", "Population rate (Hz)"), ("speed", "Running speed (cm/s)"))):
        ax = axs[0, j + 1]
        for reg, D in (("VISp", V), ("CA1", A)):
            if col == "speed" and reg == "CA1": continue
            q = D.groupby("rep")[[col, "t_min"]].median(); lo = D.groupby("rep")[col].quantile(.25); hi = D.groupby("rep")[col].quantile(.75)
            for b in (0, 1):
                s = q.index < 30 if b == 0 else q.index >= 30
                ax.fill_between(q.t_min[s], lo[s], hi[s], color=COL[reg] if col == "rate" else GR, alpha=.2, lw=0)
                ax.plot(q.t_min[s], q[col][s], color=COL[reg] if col == "rate" else GR, lw=1.3, label=reg if b == 0 else None)
        ax.set_xlabel("Time in session (min)"); ax.set_ylabel(lab); ax.set_title(["Rate per repeat", "Running per repeat"][j])
        if col == "rate": ax.legend(loc="upper left")
    ax = axs[1, 0]; q = V.groupby("rep")[["reliability", "t_min"]].median()
    for b in (0, 1):
        s = q.index < 30 if b == 0 else q.index >= 30; ax.plot(q.t_min[s], q.reliability[s], color=VC, lw=1.3)
    ax.set_xlabel("Time in session (min)"); ax.set_ylabel("Reliability (r)"); ax.set_title("VISp response reliability")
    g = T.groupby(["session", "region", "block"])[["rate", "reliability", "speed"]].mean().unstack("block")
    gv = g.xs("VISp", level="region").loc[lambda d: d.index.isin(ok)]
    paired(axs[1, 1], gv[("rate", 0)], gv[("rate", 1)], ["Movie 1", "Movie 2"], VC, "VISp rate (Hz)", "VISp rate")
    paired(axs[1, 2], gv[("speed", 0)], gv[("speed", 1)], ["Movie 1", "Movie 2"], GR, "Speed (cm/s)", "Running")
    paired(axs[2, 0], gv[("reliability", 0)], gv[("reliability", 1)], ["Movie 1", "Movie 2"], VC, "Reliability (r)", "VISp reliability")
    kv = K[K.region == "VISp"].set_index("session").loc[ok]
    ax = axs[2, 1]; d_spd = gv[("speed", 1)] - gv[("speed", 0)]; r = spearmanr(d_spd, kv.kl_movieA_movieB.reindex(gv.index))
    ax.scatter(d_spd, kv.kl_movieA_movieB.reindex(gv.index), s=14, color=VC); logy(ax, (1, 3, 10, 30)); ax.axvline(0, color="0.6", lw=.6)
    ax.set_xlabel("Δ running, movie 2 − 1 (cm/s)"); ax.set_ylabel("KL movie 1 vs 2 (bits/s)"); ax.set_title(f"VISp drift follows running\nρ = {r.statistic:.2f}, p = {r.pvalue:.2g}")
    ax = axs[2, 2]; d_rate = gv[("rate", 1)] - gv[("rate", 0)]; r = spearmanr(d_spd, d_rate)
    ax.scatter(d_spd, d_rate, s=14, color=VC); ax.axhline(0, color="0.6", lw=.6); ax.axvline(0, color="0.6", lw=.6)
    ax.set_xlabel("Δ running (cm/s)"); ax.set_ylabel("Δ VISp rate (Hz)"); ax.set_title(f"Rate change vs running\nρ = {r.statistic:.2f}, p = {r.pvalue:.2g}")
    letters(axs, -0.42); fig.subplots_adjust(hspace=.95, wspace=.75)
    fig.savefig(out / "fig09_time_in_session.png"); plt.close(fig)


def fig_kl_baselines(K, out):
    ok = visp_ok(K)
    cmp_ = [("kl_spont_halves", "Gray, 2 stretches"), ("kl_spont_early_late", "Gray, early vs late"),
            ("kl_movieA_movieB", "Movie 1 vs 2"), ("kl_movieA_spont", "Movie 1 vs gray"), ("kl_movieB_spont", "Movie 2 vs gray"),
            ("kl_shuffled_spont", "Shuffled vs gray")]
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 5.2), gridspec_kw=dict(width_ratios=[1.6, 1, 1]))
    for i, reg in enumerate(("VISp", "CA1")):
        k = K[K.region == reg].set_index("session"); k = k.loc[ok] if reg == "VISp" else k
        ax = axs[i, 0]
        for j, (c, l) in enumerate(cmp_):
            v = k[c].values; ax.scatter(j + RNG.uniform(-.12, .12, len(v)), v, s=8, color=COL[reg], alpha=.7)
            ax.plot([j - .25, j + .25], [np.median(v)] * 2, color="k", lw=2)
        logy(ax, (1, 3, 10, 30, 100)); ax.set_xticks(range(len(cmp_))); ax.set_xticklabels([l for _, l in cmp_], fontsize=6, rotation=40, ha="right")
        ax.set_ylabel("KL (bits/s)"); ax.set_title(f"{reg}: equal-length KL (n = {len(k)})")
        ms = (k.kl_movieA_spont + k.kl_movieB_spont) / 2
        paired(axs[i, 1], k.kl_movieA_movieB, ms, ["Movie 1\nvs 2", "Movie\nvs gray"], COL[reg], "KL (bits/s)", f"{reg}: time-matched", log=True)
        paired(axs[i, 2], k.kl_movieA_spont, k.kl_shuffled_spont, ["Natural", "Shuffled"], COL[reg], "KL to gray (bits/s)", f"{reg}: natural vs shuffled", log=True)
    letters(axs, -0.32, 1.12); fig.subplots_adjust(hspace=1.1, wspace=.7)
    fig.savefig(out / "fig10_kl_baselines.png"); plt.close(fig)


def mouse_metrics(K):
    """Per-mouse summary metrics joined to age, sex and line."""
    meta = pd.read_csv(DATA / "visp_ca1_mice_metadata.csv").set_index("session")
    D = pd.read_csv(DATA / "visp_ca1_sessions.csv"); PL = pd.read_csv(DATA / "visp_ca1_powerlaw.csv")
    gv = lambda reg, cond, col: D[(D.region == reg) & (D.cond == cond) & (D.state == "all")].set_index("session")[col]
    pl = lambda reg, cond: PL[(PL.region == reg) & (PL.cond == cond)].set_index("session").loglog_slope_1_8
    M = meta.copy(); ok = visp_ok(K)
    M["VISp spont. rate (Hz)"] = gv("VISp", "spont", "rate_median")
    M["VISp 1–4 Hz gain, movie − spont."] = gv("VISp", "movie", "lowfreq_1_4") - gv("VISp", "spont", "lowfreq_1_4")
    M["VISp log–log slope, spont."] = pl("VISp", "spont")
    kv = K[K.region == "VISp"].set_index("session")
    M["VISp KL ratio, log₂(movie 1 / gray)"] = np.log2(kv.kl_movieA_spont / kv.kl_spont_halves).where(kv.index.isin(ok))
    M["CA1 theta index, spont."] = gv("CA1", "spont", "theta_index")
    M["VISp–CA1 correlation, spont."] = D[(D.region == "pairs") & (D.cond == "spont")].set_index("session").corr_between
    return M


def fig_meta(K, out):
    M = mouse_metrics(K); cols = [c for c in M.columns if c not in ("age_in_days", "sex", "genotype", "line")]
    rows = []
    fig, axs = plt.subplots(len(cols), 3, figsize=(7.2, 1.55 * len(cols) + .4))
    lines = ["wt", "Sst", "Pvalb", "Vip"]; lc = {"wt": GR, "Sst": "#2E8B57", "Pvalb": "#C8961E", "Vip": "#7A4FB0"}
    for i, c in enumerate(cols):
        x = M[c]; m = x.notna(); r = spearmanr(M.age_in_days[m], x[m])
        ax = axs[i, 0]
        for ln in lines:
            s = m & (M.line == ln); ax.scatter(M.age_in_days[s], x[s], s=12, color=lc[ln], marker="o" if ln == "wt" else "^", label=ln)
        ax.set_ylabel(c, fontsize=6.5); ax.set_title(f"Age: ρ = {r.statistic:.2f}, p = {r.pvalue:.2g}", fontsize=8)
        ax = axs[i, 1]
        for j, ln in enumerate(lines):
            v = x[m & (M.line == ln)]; ax.scatter(j + RNG.uniform(-.1, .1, len(v)), v, s=10, color=lc[ln], marker="o" if ln == "wt" else "^")
            if len(v): ax.plot([j - .22, j + .22], [v.median()] * 2, color="k", lw=1.6)
        pc = mannwhitneyu(x[m & (M.line == "wt")], x[m & (M.line != "wt")]).pvalue
        ax.set_xticks(range(4)); ax.set_xticklabels(lines); ax.set_title(f"wt vs Cre: p = {pc:.2g}", fontsize=8)
        ax = axs[i, 2]
        for j, sx in enumerate(("M", "F")):
            v = x[m & (M.sex == sx)]; ax.scatter(j + RNG.uniform(-.1, .1, len(v)), v, s=10, color=GR); ax.plot([j - .22, j + .22], [v.median()] * 2, color="k", lw=1.6)
        ps = mannwhitneyu(x[m & (M.sex == "M")], x[m & (M.sex == "F")]).pvalue
        ax.set_xticks([0, 1]); ax.set_xticklabels(["Male", "Female"]); ax.set_xlim(-.5, 1.5); ax.set_title(f"Sex: p = {ps:.2g}", fontsize=8)
        rows.append(dict(metric=c, n=int(m.sum()), age_rho=r.statistic, age_p=r.pvalue, cre_p=pc, sex_p=ps))
    axs[-1, 0].set_xlabel("Age (days)"); axs[0, 0].legend(fontsize=6, loc="upper left", bbox_to_anchor=(0, 1.9), ncol=4)
    fig.subplots_adjust(hspace=.9, wspace=.45)
    fig.savefig(out / "fig11_age_sex_line.png"); plt.close(fig)
    pd.DataFrame(rows).to_csv(DATA / "visp_ca1_metadata_tests.csv", index=False); M.to_csv(DATA / "visp_ca1_mice_metrics.csv")


def stats(T, K):
    ok = visp_ok(K)
    def w(a, b):
        m = np.isfinite(a) & np.isfinite(b)
        return f"{np.median(a[m]):.2f} vs {np.median(b[m]):.2f} ({np.sum(a[m] > b[m])}/{m.sum()} higher, p = {wilcoxon(a[m], b[m]).pvalue:.3g})"
    for reg in ("VISp", "CA1"):
        k = K[K.region == reg].set_index("session"); k = k.loc[ok] if reg == "VISp" else k
        print(f"{reg} (n = {len(k)})")
        for a, b in (("kl_movieA_spont", "kl_spont_halves"), ("kl_movieB_spont", "kl_spont_halves"), ("kl_movieA_movieB", "kl_spont_halves"),
                     ("kl_spont_early_late", "kl_spont_halves_m"), ("kl_shuffled_spont", "kl_movieA_spont")):
            print(f"  {a} vs {b}: {w(k[a].values, k[b].values)}")
        print(f"  movie vs gray (mean of 1, 2) vs movie 1 vs 2: {w(((k.kl_movieA_spont + k.kl_movieB_spont) / 2).values, k.kl_movieA_movieB.values)}")
    g = T.groupby(["session", "region", "block"])[["rate", "reliability", "speed"]].mean().unstack("block")
    for reg in ("VISp", "CA1"):
        q = g.xs(reg, level="region"); q = q.loc[q.index.isin(ok)] if reg == "VISp" else q
        for v in ("rate", "reliability", "speed"):
            print(f"  {reg} {v}, movie 2 vs movie 1: {w(q[(v, 1)].values, q[(v, 0)].values)}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--cache"); ap.add_argument("--out", default=str(HERE.parent / "results" / "report"))
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.cache: compute(a.cache)
    T = pd.read_csv(DATA / "visp_ca1_movie_repeats.csv"); K = pd.read_csv(DATA / "visp_ca1_kl_time_shuffled.csv")
    stats(T, K); fig_time(T, K, out); fig_kl_baselines(K, out); fig_meta(K, out)
