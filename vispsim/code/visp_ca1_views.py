"""Every VISp L2/3 vs CA1 comparison drawn several ways (report figures 1-8) and the power-law table.

Reads the per-mouse tables in ../data and writes figures to ../results/report/ and
the power-law fits to ../data/visp_ca1_powerlaw.csv.

    python visp_ca1_views.py            # all figures
    python visp_ca1_views.py --out DIR  # another output folder
"""
import argparse, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.lines import Line2D
from scipy.stats import wilcoxon, spearmanr
from sc_slow_input import powerlaw_fit

HERE = Path(__file__).resolve().parent; DATA = HERE.parent / "data"
VC, CC, GR = "#D63C8A", "#1F3F8F", "#4A4A4A"
COL = {"VISp": VC, "CA1": CC}; LS = {"spont": "--", "movie": "-"}
plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 7,
                     "ytick.labelsize": 7, "legend.fontsize": 7, "legend.frameon": False,
                     "axes.spines.top": False, "axes.spines.right": False, "axes.titlelocation": "left",
                     "savefig.dpi": 400, "savefig.bbox": "tight"})
RNG = np.random.default_rng(1)


def letters(axs, dx=-0.32, dy=1.1):
    for k, ax in enumerate(np.ravel(axs)):
        ax.text(dx, dy, "abcdefghijkl"[k], transform=ax.transAxes, fontweight="bold", fontsize=10, va="bottom")


def logx(ax):
    ax.set_xscale("log"); ax.set_xticks([1, 10, 100]); ax.set_xticklabels(["1", "10", "100"])


def logy(ax, ticks=(0.5, 1, 2, 3)):
    ax.set_yscale("log"); ax.set_yticks(ticks); ax.set_yticklabels([f"{t:g}" for t in ticks]); ax.minorticks_off()


def paired(ax, a, b, lab, color, ylab, ttl):
    a = np.asarray(a, float); b = np.asarray(b, float); m = np.isfinite(a) & np.isfinite(b)
    for x, y in zip(a[m], b[m]):
        ax.plot([0, 1], [x, y], color="0.75", lw=0.6, zorder=1)
    ax.scatter(np.zeros(m.sum()), a[m], s=10, color=color, alpha=.5, zorder=2)
    ax.scatter(np.ones(m.sum()), b[m], s=10, color=color, zorder=2)
    for x, v in ((0, a[m]), (1, b[m])):
        ax.plot([x - .18, x + .18], [np.median(v)] * 2, color="k", lw=2, zorder=3)
    p = wilcoxon(a[m], b[m]).pvalue
    ax.set_xticks([0, 1]); ax.set_xticklabels(lab); ax.set_xlim(-.4, 1.4); ax.set_ylabel(ylab)
    ax.set_title(f"{ttl}\nn = {m.sum()}, p = {p:.2g}")


def ident(ax, a, b, color, ttl, xl="Spont.", yl="Movie"):
    a = np.asarray(a, float); b = np.asarray(b, float); m = np.isfinite(a) & np.isfinite(b)
    ax.scatter(a[m], b[m], s=12, color=color, alpha=.8)
    lo, hi = min(a[m].min(), b[m].min()), max(a[m].max(), b[m].max())
    ax.plot([lo, hi], [lo, hi], ":", color="0.5", lw=.8); ax.set_xlabel(xl); ax.set_ylabel(yl); ax.set_title(ttl); ax.margins(.06)


def diffhist(ax, a, b, color, ttl):
    d = np.asarray(b, float) - np.asarray(a, float); d = d[np.isfinite(d)]
    ax.hist(d, bins=10, color=color, alpha=.75, edgecolor="white")
    ax.axvline(0, color="0.4", lw=.8); ax.axvline(np.median(d), color="k", lw=1.6)
    ax.set_xlabel("Movie − spont."); ax.set_ylabel("Mice"); ax.set_title(ttl)


def load():
    z = np.load(DATA / "visp_ca1_spectra_per_mouse.npz"); F = z["F"]
    SP = {(r, c): z[f"{r}__{c}__all"] for r in ("VISp", "CA1") for c in ("spont", "movie")}
    COH = {c: z[f"coh__{c}"] for c in ("spont", "movie")}
    return z["session"], F, SP, COH, pd.read_csv(DATA / "visp_ca1_sessions.csv"), pd.read_csv(DATA / "visp_ca1_running.csv")


def powerlaw_table(sessions, F, SP):
    rows = []
    for i, sid in enumerate(sessions):
        for (reg, cond), Y in SP.items():
            y = Y[i]
            if np.all(np.isfinite(y[(F >= 1) & (F <= 20)])):
                A, a, s = powerlaw_fit(F[F > 0], y[F > 0])
                rows.append(dict(session=int(sid), region=reg, cond=cond, A=A, alpha=a, loglog_slope_1_8=s))
    PL = pd.DataFrame(rows); PL.to_csv(DATA / "visp_ca1_powerlaw.csv", index=False)
    for reg in ("VISp", "CA1"):
        w = PL[PL.region == reg].pivot(index="session", columns="cond", values=["alpha", "loglog_slope_1_8", "A"]).dropna()
        for v in ("alpha", "loglog_slope_1_8", "A"):
            print(f"{reg} {v}: spont {w[(v,'spont')].median():.3f} movie {w[(v,'movie')].median():.3f} "
                  f"p = {wilcoxon(w[(v,'spont')], w[(v,'movie')]).pvalue:.3g} (n = {len(w)})")
    return PL


def fig_scales(F, MED, out):
    fm = (F >= 1) & (F <= 100)
    fig, axs = plt.subplots(3, 3, figsize=(7.2, 6.8))
    for j, ys in enumerate(("lin", "logx", "loglog")):
        for i, regs in enumerate((["VISp"], ["CA1"], ["VISp", "CA1"])):
            ax = axs[i, j]
            for reg in regs:
                for c in ("spont", "movie"):
                    ax.plot(F[fm], MED[(reg, c)][fm], color=COL[reg], ls=LS[c], lw=1.4, label=f"{reg}, {c}")
            ax.axhline(1, color="0.7", lw=.6, zorder=0)
            if ys != "lin": logx(ax)
            if ys == "loglog": logy(ax, (0.8, 1, 1.5, 2))
            if i == 0: ax.set_title(["Linear axes", "Log frequency", "Log–log"][j])
            if j == 0: ax.set_ylabel(["VISp L2/3", "CA1", "Superimposed"][i] + "\nPower / rate")
            if i == 2: ax.set_xlabel("Frequency (Hz)")
    h, l = axs[2, 2].get_legend_handles_labels(); fig.legend(h, l, loc="lower center", ncol=4, bbox_to_anchor=(.5, -.01))
    letters(axs, -0.3, 1.02); fig.subplots_adjust(hspace=.45, wspace=.45, bottom=.12)
    fig.savefig(out / "fig01_spectra_scales.png"); plt.close(fig)


def fig_per_mouse(F, SP, out):
    fm = (F >= 1) & (F <= 100); lf = np.log10(F[fm])
    fig, axs = plt.subplots(3, 4, figsize=(7.2, 6.8))
    for j, (reg, c) in enumerate(SP):
        Y = SP[(reg, c)][:, fm]; ax = axs[0, j]
        for y in Y: ax.plot(F[fm], y, color=COL[reg], lw=.5, alpha=.3)
        ax.plot(F[fm], np.nanmedian(Y, 0), color="k", lw=1.6); ax.axhline(1, color="0.6", lw=.6)
        logx(ax); logy(ax, (0.5, 1, 2, 4)); ax.set_title(f"{reg}, {c}"); ax.set_xlabel("Frequency (Hz)")
        ax = axs[1, j]; order = np.argsort(SP[(reg, "spont")][:, (F >= 1) & (F < 4)].mean(1))
        im = ax.pcolormesh(lf, np.arange(len(Y) + 1), np.log2(Y[order][:, :-1]), cmap="RdBu_r", vmin=-1.5, vmax=1.5)
        ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["1", "10", "100"]); ax.set_xlabel("Frequency (Hz)"); ax.set_title(f"{reg}, {c}")
        if j: ax.set_yticklabels([])
        else: ax.set_ylabel("Mouse (sorted)")
    fig.colorbar(im, ax=axs[1, :], fraction=.025, pad=.02).set_label("log₂(power / rate)")
    for j, reg in enumerate(("VISp", "CA1")):
        Dm = np.log2(SP[(reg, "movie")][:, fm]) - np.log2(SP[(reg, "spont")][:, fm])
        ax = axs[2, 2 * j]; order = np.argsort(Dm[:, F[fm] < 4].mean(1))
        im2 = ax.pcolormesh(lf, np.arange(len(Dm) + 1), Dm[order][:, :-1], cmap="PuOr_r", vmin=-.6, vmax=.6)
        ax.set_xticks([0, 1, 2]); ax.set_xticklabels(["1", "10", "100"]); ax.set_xlabel("Frequency (Hz)"); ax.set_title(f"{reg} difference")
        if j: ax.set_yticklabels([])
        else: ax.set_ylabel("Mouse (sorted)")
        ax = axs[2, 2 * j + 1]; q = np.nanpercentile(Dm, [25, 50, 75], 0)
        ax.fill_between(F[fm], q[0], q[2], color=COL[reg], alpha=.25, lw=0); ax.plot(F[fm], q[1], color=COL[reg], lw=1.5)
        ax.axhline(0, color="0.5", lw=.7); logx(ax); ax.set_xlabel("Frequency (Hz)"); ax.set_title(f"{reg} median, IQR")
    axs[2, 1].set_ylabel("log₂ ratio"); axs[0, 0].set_ylabel("Power / rate")
    fig.colorbar(im2, ax=axs[2, :], fraction=.025, pad=.02).set_label("log₂ movie / spont.")
    letters(axs, -0.32, 1.08); fig.subplots_adjust(hspace=.7, wspace=.5, right=.86)
    fig.savefig(out / "fig02_spectra_per_mouse.png"); plt.close(fig)


def fig_powerlaw(F, MED, PL, out):
    mm = (F >= 1) & (F <= 20)
    w = {r: PL[PL.region == r].pivot(index="session", columns="cond", values=["alpha", "loglog_slope_1_8", "A"]) for r in ("VISp", "CA1")}
    fig, axs = plt.subplots(3, 3, figsize=(7.2, 7.2))
    for j, regs in enumerate((["VISp"], ["CA1"], ["VISp", "CA1"])):
        ax = axs[0, j]
        for reg in regs:
            for c in ("spont", "movie"):
                y = MED[(reg, c)]; A, a, _ = powerlaw_fit(F[F > 0], y[F > 0]); ex = y[mm] - 1; ok = ex > 0
                ax.plot(F[mm][ok], ex[ok], color=COL[reg], ls=LS[c], lw=1.3, label=f"{reg}, {c}")
                ax.plot(F[mm], A * F[mm] ** (-a), color=COL[reg], ls=":", lw=.9)
        ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xticks([1, 2, 5, 10, 20]); ax.set_xticklabels(["1", "2", "5", "10", "20"])
        ax.set_xlabel("Frequency (Hz)"); ax.set_title(["VISp: excess over Poisson", "CA1: excess over Poisson", "Superimposed"][j])
    axs[0, 0].set_ylabel("Power / rate − 1")
    h, l = axs[0, 2].get_legend_handles_labels()
    fig.legend(h + [Line2D([], [], color="0.4", ls=":")], l + ["Power-law fit"], loc="lower center", ncol=5, bbox_to_anchor=(.5, -.01))
    k = "loglog_slope_1_8"
    paired(axs[1, 0], w["VISp"][(k, "spont")], w["VISp"][(k, "movie")], ["Spont.", "Movie"], VC, "Log–log slope, 1–8 Hz", "VISp slope")
    paired(axs[1, 1], w["CA1"][(k, "spont")], w["CA1"][(k, "movie")], ["Spont.", "Movie"], CC, "Log–log slope, 1–8 Hz", "CA1 slope")
    ax = axs[1, 2]
    for reg in ("VISp", "CA1"): ax.scatter(w[reg][(k, "spont")], w[reg][(k, "movie")], s=12, color=COL[reg])
    ax.text(.05, .88, "CA1 (upper right)", color=CC, transform=ax.transAxes, fontsize=7)
    ax.text(.05, .78, "VISp (lower left)", color=VC, transform=ax.transAxes, fontsize=7)
    lo, hi = PL[k].min(), PL[k].max(); ax.plot([lo, hi], [lo, hi], ":", color="0.5", lw=.8)
    ax.set_xlabel("Slope, spont."); ax.set_ylabel("Slope, movie"); ax.set_title("Each mouse, both regions")
    paired(axs[2, 0], w["VISp"][("A", "spont")], w["VISp"][("A", "movie")], ["Spont.", "Movie"], VC, "Amplitude A", "VISp amplitude")
    paired(axs[2, 1], w["VISp"][("alpha", "spont")], w["VISp"][("alpha", "movie")], ["Spont.", "Movie"], VC, "Exponent α", "VISp exponent")
    ax = axs[2, 2]
    for reg in ("VISp", "CA1"):
        for c, mk, fc in (("spont", "o", "none"), ("movie", "^", COL[reg])):
            q = PL[(PL.region == reg) & (PL.cond == c)]
            ax.scatter(q.alpha, q.A, s=14, marker=mk, edgecolor=COL[reg], facecolor=fc, lw=.8, label=f"{reg}, {c}")
    ax.set_xlabel("Exponent α"); ax.set_ylabel("Amplitude A"); ax.set_title("Exponent vs amplitude")
    ax.legend(fontsize=6.5, loc="upper left", bbox_to_anchor=(1, 1))
    letters(axs, -0.32, 1.08); fig.subplots_adjust(hspace=.8, wspace=.55, bottom=.1)
    fig.savefig(out / "fig03_power_law.png"); plt.close(fig)


def get(D, reg, cond, col, state="all"):
    return D[(D.region == reg) & (D.cond == cond) & (D.state == state)].set_index("session")[col]


def fig_metrics(D, out):
    rows = [("VISp", "lowfreq_1_4", "1–4 Hz power"), ("VISp", "theta_index", "Theta index"),
            ("CA1", "theta_index", "Theta index"), ("CA1", "lowfreq_1_4", "1–4 Hz power")]
    fig, axs = plt.subplots(4, 3, figsize=(7.2, 8.6))
    for i, (reg, col, lab) in enumerate(rows):
        a = get(D, reg, "spont", col); b = get(D, reg, "movie", col).reindex(a.index)
        paired(axs[i, 0], a, b, ["Spont.", "Movie"], COL[reg], lab, f"{reg}: paired")
        ident(axs[i, 1], a, b, COL[reg], f"{reg}: movie vs spont.")
        diffhist(axs[i, 2], a, b, COL[reg], f"{reg}: differences")
    letters(axs, -0.4, 1.08); fig.subplots_adjust(hspace=.95, wspace=.55)
    fig.savefig(out / "fig04_spectral_metrics_views.png"); plt.close(fig)


def fig_coupling(F, COH, D, out):
    PR = {c: D[(D.region == "pairs") & (D.cond == c)].set_index("session") for c in ("spont", "movie")}
    cols = [("corr_within_VISp", "Within\nVISp", VC), ("corr_within_CA1", "Within\nCA1", CC), ("corr_between", "VISp–\nCA1", GR)]
    fig, axs = plt.subplots(3, 3, figsize=(7.2, 7.2)); ax = axs[0, 0]
    for k, (c, l, cc) in enumerate(cols):
        for d, (cond, fc) in enumerate((("spont", "none"), ("movie", cc))):
            v = PR[cond][c].values; x0 = k + (d - .5) * .36
            ax.scatter(x0 + RNG.uniform(-.06, .06, len(v)), v, s=9, edgecolor=cc, facecolor=fc, lw=.7)
            ax.plot([x0 - .12, x0 + .12], [np.median(v)] * 2, color="k", lw=1.8)
    ax.axhline(0, color="0.6", lw=.6); ax.set_xticks(range(3)); ax.set_xticklabels([c[1] for c in cols])
    ax.set_ylabel("Correlation (50 ms)"); ax.set_title("Open = spont., filled = movie")
    ax = axs[0, 1]
    for c, l, cc in cols: ax.scatter(PR["spont"][c], PR["movie"][c].reindex(PR["spont"].index), s=12, color=cc, label=l.replace("\n", " "))
    ax.plot([-.01, .12], [-.01, .12], ":", color="0.5", lw=.8); ax.set_xlabel("Spont."); ax.set_ylabel("Movie")
    ax.set_title("All three superimposed"); ax.legend(loc="upper left")
    ax = axs[0, 2]
    for c, l, cc in cols:
        d = PR["movie"][c] - PR["spont"][c].reindex(PR["movie"].index)
        ax.plot(np.sort(d), np.linspace(0, 1, len(d)), color=cc, lw=1.4, label=l.replace("\n", " "))
    ax.axvline(0, color="0.6", lw=.6); ax.set_xlabel("Movie − spont."); ax.set_ylabel("Fraction of mice")
    ax.set_title("Cumulative differences"); ax.legend(loc="lower right")
    a, b = PR["spont"]["corr_between"], PR["movie"]["corr_between"].reindex(PR["spont"].index)
    paired(axs[1, 0], a, b, ["Spont.", "Movie"], GR, "Correlation", "VISp–CA1")
    ident(axs[1, 1], a, b, GR, "VISp–CA1 scatter"); diffhist(axs[1, 2], a, b, GR, "VISp–CA1 differences")
    m = (F >= 1) & (F <= 100)
    for j in (0, 1):
        ax = axs[2, j]
        for c in ("spont", "movie"):
            ax.plot(F[m], np.clip(np.nanmedian(COH[c], 0)[m], 1e-5, None), color=GR, ls=LS[c], lw=1.3, label=c)
        logx(ax); ax.set_xlabel("Frequency (Hz)")
        if j: ax.set_yscale("log"); ax.set_title("Coherence, log–log")
        else: ax.set_ylabel("Coherence"); ax.set_title("Coherence, log frequency"); ax.legend(loc="upper right")
    a, b = PR["spont"]["coh_low_1_4"], PR["movie"]["coh_low_1_4"].reindex(PR["spont"].index)
    paired(axs[2, 2], a, b, ["Spont.", "Movie"], GR, "Coherence, 1–4 Hz", "Slow coherence")
    letters(axs, -0.42, 1.2); fig.subplots_adjust(hspace=.95, wspace=.65)
    fig.savefig(out / "fig05_coupling_views.png"); plt.close(fig)


def fig_kl(D, out):
    K = {r: D[(D.region == r) & (D.cond == "KL")].set_index("session") for r in ("VISp", "CA1")}
    nfile = {r: get(D, r, "spont", "units_in_file") for r in ("VISp", "CA1")}
    K["VISp"] = K["VISp"].loc[nfile["VISp"][nfile["VISp"] >= 8].index]   # at least 8 L2/3 units
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 4.9))
    for j, reg in enumerate(("VISp", "CA1")):
        paired(axs[0, j], K[reg].kl_spont_splithalf, K[reg].kl_movie_spont, ["Split-half\n(spont.)", "Movie vs\nspont."], COL[reg], "KL (bits/s)", reg)
        axs[0, j].set_yscale("log")
    ax = axs[0, 2]
    for reg in ("VISp", "CA1"): ax.scatter(K[reg].kl_spont_splithalf, K[reg].kl_movie_spont, s=14, color=COL[reg])
    ax.text(.62, .2, "CA1", color=CC, transform=ax.transAxes); ax.text(.05, .55, "VISp", color=VC, transform=ax.transAxes)
    ax.set_xscale("log"); ax.set_yscale("log"); ax.plot([.5, 60], [.5, 60], ":", color="0.5", lw=.8)
    ax.set_xlabel("Split-half KL (bits/s)"); ax.set_ylabel("Movie KL (bits/s)"); ax.set_title("Both regions")
    ax = axs[1, 0]
    for i, reg in enumerate(("VISp", "CA1")):
        r = np.log2(K[reg].kl_movie_spont / K[reg].kl_spont_splithalf)
        ax.scatter(i + RNG.uniform(-.1, .1, len(r)), r, s=12, color=COL[reg]); ax.plot([i - .2, i + .2], [r.median()] * 2, color="k", lw=2)
    ax.axhline(0, color="0.5", lw=.7); ax.set_xticks([0, 1]); ax.set_xticklabels(["VISp", "CA1"]); ax.set_xlim(-.5, 1.5)
    ax.set_ylabel("log₂(movie / split-half)"); ax.set_title("Ratio per mouse")
    ax = axs[1, 1]
    for reg in ("VISp", "CA1"):
        for col, ls in (("kl_spont_splithalf", "--"), ("kl_movie_spont", "-")):
            v = np.sort(K[reg][col]); ax.plot(v, np.linspace(0, 1, len(v)), color=COL[reg], ls=ls, lw=1.3)
    ax.set_xscale("log"); ax.set_xlabel("KL (bits/s)"); ax.set_ylabel("Fraction of mice"); ax.set_title("Dashed = split-half")
    ax.text(.68, .3, "VISp", color=VC, transform=ax.transAxes); ax.text(.68, .15, "CA1", color=CC, transform=ax.transAxes)
    ax = axs[1, 2]
    for reg in ("VISp", "CA1"):
        ax.scatter(nfile[reg].reindex(K[reg].index), K[reg].kl_movie_spont / K[reg].kl_spont_splithalf, s=12, color=COL[reg])
    ax.set_xscale("log"); ax.set_yscale("log"); ax.axhline(1, color="0.5", lw=.7)
    ax.set_xlabel("Units in recording"); ax.set_ylabel("Movie / split-half"); ax.set_title("Ratio vs units recorded")
    letters(axs, -0.4, 1.12); fig.subplots_adjust(hspace=.85, wspace=.6)
    fig.savefig(out / "fig06_kl_views.png"); plt.close(fig)


def fig_running(R, out):
    RW = {s: R[R.state == s].set_index("session") for s in ("still", "running")}
    idx = RW["still"].index.intersection(RW["running"].index); S, Rn = RW["still"].loc[idx], RW["running"].loc[idx]
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 5.0))
    paired(axs[0, 0], S.ca1_theta_index, Rn.ca1_theta_index, ["Still", "Running"], CC, "CA1 theta index", "CA1 theta")
    paired(axs[0, 1], S.corr_between, Rn.corr_between, ["Still", "Running"], GR, "Correlation", "VISp–CA1 correlation")
    paired(axs[0, 2], S.coh_theta, Rn.coh_theta, ["Still", "Running"], GR, "Coherence, 6–10 Hz", "Theta coherence")
    ident(axs[1, 0], S.ca1_theta_index, Rn.ca1_theta_index, CC, "CA1 theta scatter", "Still", "Running")
    ax = axs[1, 1]
    mets = [("ca1_theta_index", "CA1\nθ", CC), ("corr_within_VISp", "VISp\nr", VC), ("corr_between", "Betw.\nr", GR),
            ("coh_theta", "θ\ncoh.", GR), ("coh_low", "Slow\ncoh.", GR)]
    for i, (c, l, cc) in enumerate(mets):
        d = np.clip((Rn[c].values - S[c].values) / np.nanmedian(np.abs(S[c].values)), -3, 3)
        ax.scatter(i + RNG.uniform(-.12, .12, len(d)), d, s=8, color=cc, alpha=.8); ax.plot([i - .22, i + .22], [np.nanmedian(d)] * 2, color="k", lw=2)
    ax.axhline(0, color="0.5", lw=.7); ax.set_xticks(range(len(mets))); ax.set_xticklabels([m[1] for m in mets])
    ax.set_ylabel("Scaled change"); ax.set_title("All metrics superimposed")
    d1 = Rn.ca1_theta_index - S.ca1_theta_index; d2 = Rn.corr_between - S.corr_between; rs = spearmanr(d1, d2)
    ax = axs[1, 2]; ax.scatter(d1, d2, s=14, color=GR); ax.axhline(0, color="0.6", lw=.6); ax.axvline(0, color="0.6", lw=.6)
    ax.set_xlabel("Δ CA1 theta index"); ax.set_ylabel("Δ VISp–CA1 correlation")
    ax.set_title(f"Theta vs coupling\nSpearman ρ = {rs.statistic:.2f}, p = {rs.pvalue:.2g}")
    letters(axs, -0.42, 1.15); fig.subplots_adjust(hspace=.9, wspace=.65)
    fig.savefig(out / "fig07_running_views.png"); plt.close(fig)


def fig_model(F, MED, PL, out):
    z = np.load(DATA / "sc_model_spectra.npz")
    sty = {"no_slow": (":", "#8A8F98", "No slow input"), "slow_5mV_0p5s": ("-.", "#C8961E", "+5 mV, 0.5 s slow input"),
           "shape_fit": ("--", "k", "Shape fit (0.1 s)")}
    MS = {r: {k: ((z[f"{r}__f"] if k != "shape_fit" else z[f"{r}__shape_fit_f"]), z[f"{r}__{k}"]) for k in sty} for r in ("VISp", "CA1")}
    fm = (F >= 1) & (F <= 100)
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 5.2))
    for j, reg in enumerate(("VISp", "CA1")):
        for i in (0, 1):
            ax = axs[i, j]; ax.plot(F[fm], MED[(reg, "spont")][fm], color=COL[reg], lw=2.2)
            for k, (f_, s_) in MS[reg].items():
                mk = (f_ >= 1) & (f_ <= 100); ax.plot(f_[mk], s_[mk], ls=sty[k][0], color=sty[k][1], lw=1.3)
            ax.axhline(1, color="0.7", lw=.6, zorder=0); logx(ax)
            if i == 0: logy(ax)
            ax.set_title(f"{reg}, {'log–log' if i == 0 else 'log frequency'}"); ax.set_xlabel("Frequency (Hz)")
            if j == 0: ax.set_ylabel("Power / rate")
    ax = axs[0, 2]
    for reg in ("VISp", "CA1"):
        ax.plot(F[fm], MED[(reg, "spont")][fm], color=COL[reg], lw=2.2); f_, s_ = MS[reg]["shape_fit"]; mk = (f_ >= 1) & (f_ <= 100)
        ax.plot(f_[mk], s_[mk], color=COL[reg], ls="--", lw=1.2)
    ax.axhline(1, color="0.7", lw=.6, zorder=0); logx(ax); logy(ax); ax.set_title("Both, data vs shape fit"); ax.set_xlabel("Frequency (Hz)")
    ax = axs[1, 2]
    for i, reg in enumerate(("VISp", "CA1")):
        v = PL[(PL.region == reg) & (PL.cond == "spont")].loglog_slope_1_8
        ax.scatter(i + RNG.uniform(-.1, .1, len(v)), v, s=10, color=COL[reg], alpha=.6); ax.plot([i - .2, i + .2], [v.median()] * 2, color=COL[reg], lw=2)
        for k, (f_, s_) in MS[reg].items():
            ax.plot([i + .28, i + .48], [powerlaw_fit(f_[f_ > 0], s_[f_ > 0])[2]] * 2, color=sty[k][1], lw=2.2)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["VISp", "CA1"]); ax.set_xlim(-.4, 1.7); ax.set_ylabel("Log–log slope, 1–8 Hz"); ax.set_title("Slope: mice vs models")
    h = [Line2D([], [], color=VC, lw=2.2), Line2D([], [], color=CC, lw=2.2)] + [Line2D([], [], ls=s[0], color=s[1], lw=1.3) for s in sty.values()]
    fig.legend(h, ["VISp data", "CA1 data"] + [s[2] for s in sty.values()], loc="lower center", ncol=5, bbox_to_anchor=(.5, -.02))
    letters(axs, -0.4, 1.1); fig.subplots_adjust(hspace=.65, wspace=.55, bottom=.17)
    fig.savefig(out / "fig08_data_vs_model.png"); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--out", default=str(HERE.parent / "results" / "report"))
    out = Path(ap.parse_args().out); out.mkdir(parents=True, exist_ok=True)
    sessions, F, SP, COH, D, R = load()
    MED = {k: np.nanmedian(v, 0) for k, v in SP.items()}
    PL = powerlaw_table(sessions, F, SP)
    fig_scales(F, MED, out); fig_per_mouse(F, SP, out); fig_powerlaw(F, MED, PL, out); fig_metrics(D, out)
    fig_coupling(F, COH, D, out); fig_kl(D, out); fig_running(R, out); fig_model(F, MED, PL, out)
    print("figures written to", out)
