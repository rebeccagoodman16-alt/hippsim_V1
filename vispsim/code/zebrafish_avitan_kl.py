"""Berkes-style KL between spontaneous and evoked activity across development in the larval
zebrafish tectum (Avitan, Pujic, Mölter, Zhu, Sun & Goodhill 2021, eLife 10:e61942;
data doi:10.6084/m9.figshare.14402543).

Each fish: two-photon GCaMP6s dF/F of tectal periventricular neurons at about 2.16 Hz;
about 30 min of spontaneous activity in the dark, a light adjustment period, then about 60 min
of evoked activity to spots at 9-11 azimuths (one spot every 25 s). Ages 4, 5, 9 and 15 dpf.

Per fish: each neuron's trace is binarized at median + 3 x robust SD of its whole trace; words
are the binary patterns of 8 neurons in one imaging frame (about 0.46 s). For 20 random draws of
8 neurons among the 40 most active, KL (bits/s, neuro-kl estimator) is computed between
  evoked (first n frames)       and spontaneous (last n frames),
  spontaneous first n frames    and spontaneous last n frames  (baseline, about 15 min apart),
  evoked first n frames         and evoked last n frames       (time-matched, same condition),
with n equal for all comparisons, and the medians over draws are kept.

    python zebrafish_avitan_kl.py --files ~/data/avitan   # folder with the .mat files and ReadMe.pdf
Writes ../data/zebrafish_avitan_kl.csv and ../results/report/fig14_zebrafish.png.
"""
import argparse, re, subprocess, sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, h5py, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr, wilcoxon

HERE = Path(__file__).resolve().parent; DATA = HERE.parent / "data"
plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlelocation": "left", "savefig.dpi": 400, "savefig.bbox": "tight"})
AGES = (4, 5, 9, 15); COL = {4: "#F2B8D2", 5: "#E07AAE", 9: "#D63C8A", 15: "#7A1F4F"}


def ages_from_readme(folder):
    """Age of each file from the table in ReadMe.pdf; a file listed under two ages is left out."""
    txt = subprocess.run(["pdftotext", "-layout", str(folder / "ReadMe.pdf"), "-"], capture_output=True, text=True).stdout
    age = {}
    for line in txt.splitlines():
        for n in re.findall(r"(\d{8}-f\d-data\.mat)", line):
            pos = line.index(n); col = 0 if pos < 25 else 1 if pos < 52 else 2 if pos < 79 else 3
            age.setdefault(n, set()).add(AGES[col])
    return {k: v.pop() for k, v in age.items() if len(v) == 1}


def binarize(X):
    """X: frames x neurons dF/F -> 0/1 events above median + 3 robust SD (1.4826 MAD), per neuron."""
    med = np.nanmedian(X, 0); mad = np.nanmedian(np.abs(X - med), 0) * 1.4826
    return (X > med + 3 * np.maximum(mad, 1e-9)).astype(np.int8)


def analyse(path, age, draws=20, k=8, pool=40):
    import visp_ca1_adult as va
    bp = va.bp
    with h5py.File(path) as h:
        F = h["fish"]; fr = float(F["frameRateHz"][()].item())
        X = F["rasterAlltrials"][:].astype(float)                   # frames x neurons (MATLAB nNeurons x nTimepoints, transposed on disk)
        sa_end = int(F["SAendFrame"][()].item()); ea0 = int(F["EAstartFrame"][()].item())
    if X.shape[0] < X.shape[1]:
        X = X.T
    B = binarize(X); SA = B[:sa_end]; EA = B[ea0:]
    n = min(len(SA), len(EA)) // 2
    act = B.mean(0); top = np.argsort(act)[::-1][:min(pool, B.shape[1])]
    rng = np.random.default_rng(0); out = {k_: [] for k_ in ("ev_sp", "sp_sp", "ev_ev")}
    bin_s = 1 / fr
    KL = lambda p, q: bp.kl_bits_per_s(p, q, rng=np.random.default_rng(1), bin_s=bin_s)[0]
    for _ in range(draws):
        u = rng.choice(top, size=min(k, len(top)), replace=False)
        s, e = SA[:, u], EA[:, u]
        out["ev_sp"].append(KL(e[:n], s[-n:])); out["sp_sp"].append(KL(s[:n], s[-n:])); out["ev_ev"].append(KL(e[:n], e[-n:]))
    d = dict(fish=path.stem.replace("-data", ""), age_dpf=age, n_neurons=B.shape[1], frame_hz=fr, minutes_each=n / fr / 60,
             sa_minutes=len(SA) / fr / 60, ea_minutes=len(EA) / fr / 60,
             rate_sa=SA[:, top].mean() * fr, rate_ea=EA[:, top].mean() * fr,
             corr_sa=np.nanmean(np.corrcoef(SA[:, top].T)[np.triu_indices(len(top), 1)]),
             corr_ea=np.nanmean(np.corrcoef(EA[:, top].T)[np.triu_indices(len(top), 1)]))
    for k_, v in out.items():
        d[f"kl_{k_}"] = float(np.median(v))
    return d


def logy(ax, t):
    ax.set_yscale("log"); ax.set_yticks(t); ax.set_yticklabels([f"{x:g}" for x in t]); ax.minorticks_off()


def figure(out):
    D = pd.read_csv(DATA / "zebrafish_avitan_kl.csv")
    D["ratio_base"] = np.log2(D.kl_ev_sp / D.kl_sp_sp); D["ratio_time"] = np.log2(D.kl_ev_sp / D.kl_ev_ev)
    rng = np.random.default_rng(1)
    fig, axs = plt.subplots(2, 3, figsize=(7.2, 5.0))
    def by_age(ax, col, lab, log=False, ref=None):
        for a in AGES:
            v = D[D.age_dpf == a][col].dropna(); x = AGES.index(a)
            ax.scatter(x + rng.uniform(-.12, .12, len(v)), v, s=12, color=COL[a]); ax.plot([x - .25, x + .25], [v.median()] * 2, color="k", lw=2)
        if ref is not None: ax.axhline(ref, color="0.5", lw=.7)
        r = spearmanr(D.age_dpf, D[col], nan_policy="omit")
        ax.set_xticks(range(4)); ax.set_xticklabels([f"{a} dpf" for a in AGES]); ax.set_ylabel(lab)
        ax.set_title(f"ρ = {r.statistic:+.2f}, p = {r.pvalue:.2g}", fontsize=8)
        if log: logy(ax, (1, 2, 4, 8))
    by_age(axs[0, 0], "kl_ev_sp", "KL evoked vs spont. (bits/s)", log=True)
    ax = axs[0, 1]
    for k_, lab, c in (("kl_sp_sp", "spont. vs spont.", "0.6"), ("kl_ev_ev", "evoked vs evoked", "#C8961E"), ("kl_ev_sp", "evoked vs spont.", "#D63C8A")):
        med = D.groupby("age_dpf")[k_].median().reindex(AGES); ax.plot(range(4), med.values, "-o", color=c, lw=1.5, ms=4, label=lab)
    logy(ax, (0.5, 1, 2, 4)); ax.set_xticks(range(4)); ax.set_xticklabels([f"{a}" for a in AGES]); ax.set_xlabel("Age (dpf)")
    ax.set_ylabel("KL, median (bits/s)"); ax.set_title("All three comparisons"); ax.legend(loc="best", fontsize=6)
    by_age(axs[0, 2], "ratio_base", "log₂(ev.–spont. / spont. baseline)", ref=0)
    by_age(axs[1, 0], "ratio_time", "log₂(ev.–spont. / ev.–ev.)", ref=0)
    ax = axs[1, 1]
    for a in AGES:
        s = D[D.age_dpf == a]; ax.scatter(s.kl_sp_sp, s.kl_ev_sp, s=14, color=COL[a], label=f"{a} dpf")
    lim = [D[["kl_sp_sp", "kl_ev_sp"]].min().min() * .8, D[["kl_sp_sp", "kl_ev_sp"]].max().max() * 1.2]
    ax.plot(lim, lim, ":", color="0.5", lw=.8); logy(ax, (0.5, 1, 2, 4, 8)); ax.set_xscale("log"); ax.set_xticks((0.5, 1, 2)); ax.set_xticklabels(["0.5", "1", "2"]); ax.minorticks_off()
    ax.set_xlabel("Spont. baseline (bits/s)"); ax.set_ylabel("Evoked vs spont. (bits/s)"); ax.set_title("Each fish"); ax.legend(fontsize=6, loc="lower right")
    by_age(axs[1, 2], "rate_ea", "Event rate, evoked (Hz)")
    for k_, ax in enumerate(axs.flat):
        ax.text(-0.38, 1.12, "abcdef"[k_], transform=ax.transAxes, fontweight="bold", fontsize=10, va="bottom")
    fig.subplots_adjust(hspace=.8, wspace=.65)
    fig.savefig(out / "fig14_zebrafish.png"); plt.close(fig)
    for c in ("kl_ev_sp", "kl_sp_sp", "kl_ev_ev", "ratio_base", "ratio_time", "rate_sa", "rate_ea", "corr_sa", "corr_ea"):
        r = spearmanr(D.age_dpf, D[c], nan_policy="omit")
        print(f"{c:12s} medians by age {D.groupby('age_dpf')[c].median().round(3).to_dict()}  rho {r.statistic:+.2f} p {r.pvalue:.2g}")
    for c, b in (("kl_ev_sp", "kl_sp_sp"), ("kl_ev_sp", "kl_ev_ev")):
        m = D[[c, b]].dropna(); p = wilcoxon(m[c], m[b]).pvalue
        print(f"{c} vs {b}: {(m[c] > m[b]).sum()}/{len(m)} fish higher, p = {p:.3g}")


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--files"); ap.add_argument("--out", default=str(HERE.parent / "results" / "report"))
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.files:
        folder = Path(a.files).expanduser(); age = ages_from_readme(folder); rows = []
        for f in sorted(folder.glob("*-data.mat")):
            if f.name not in age:
                print("left out (age not given once in ReadMe):", f.name); continue
            rows.append(analyse(f, age[f.name])); print(f.name, age[f.name], "dpf", flush=True)
        pd.DataFrame(rows).to_csv(DATA / "zebrafish_avitan_kl.csv", index=False)
    figure(out)
