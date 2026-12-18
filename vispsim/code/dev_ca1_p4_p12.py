"""CA1 spontaneous spiking across early development (P4-P12) set against adult CA1.

Data: Pochinok, Stöber, Triesch, Chini & Hanganu-Opatz (2024), Nature Communications 15:738,
doi:10.1038/s41467-024-44983-z; dataset doi:10.12751/g-node.bcds1m (CC0), folder baseline/hp/sua:
single units from CA1 of 111 non-anesthetized, head-fixed P4-P12 mice, about 60 min of spontaneous activity each.
Adult reference: the 24 Allen functional-connectivity mice of visp_ca1_adult.py (gray screen).

    python dev_ca1_p4_p12.py --cache ~/data/dev_ca1      # download (18 MB), compute, figure
Writes ../data/dev_ca1_p4_p12.csv, ../data/dev_ca1_curves.npz and ../results/report/fig13_dev_ca1.png.
"""
import argparse, os, re, sys, urllib.request
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parent))
import numpy as np, pandas as pd, scipy.io as sio, matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from scipy.stats import spearmanr

HERE = Path(__file__).resolve().parent; DATA = HERE.parent / "data"
R = "https://gin.g-node.org/iinnpp/ripples_emergence_inhibition/"
FS = 32000.0                                   # spike timestamps are in samples at 32 kHz
plt.rcParams.update({"font.size": 9, "axes.titlesize": 9, "axes.labelsize": 9, "xtick.labelsize": 7, "ytick.labelsize": 7,
                     "legend.fontsize": 7, "legend.frameon": False, "axes.spines.top": False, "axes.spines.right": False,
                     "axes.titlelocation": "left", "savefig.dpi": 400, "savefig.bbox": "tight"})
CC = "#1F3F8F"; AGE_COL = {"P4–6": "#9DB7E6", "P7–9": "#5A82C8", "P10–12": "#1F3F8F", "Adult": "#111418"}


def download(cache):
    cache.mkdir(parents=True, exist_ok=True)
    (cache / "dataset_info.csv").write_bytes(urllib.request.urlopen(R + "raw/master/baseline/dataset_info.csv", timeout=60).read())
    html = urllib.request.urlopen(R + "src/master/baseline/hp/sua", timeout=60).read().decode()
    for p in sorted(set(re.findall(r'src/master/(baseline/hp/sua/[^"]+\.mat)"', html))):
        out = cache / os.path.basename(p)
        if not out.exists():
            out.write_bytes(urllib.request.urlopen(R + "raw/master/" + p, timeout=300).read())


def compute(cache):
    import visp_ca1_adult as va
    from sc_slow_input import powerlaw_fit
    SP = va.SP; F = SP.freqs
    I = pd.read_csv(cache / "dataset_info.csv").set_index("animal_id")
    rows, curves = [], {}
    for f in sorted(cache.glob("*.mat")):
        aid = f.stem
        v = sio.loadmat(f, simplify_cells=True)["SUAinfo"]
        v = [u for u in (v if isinstance(v, list) else [v]) if isinstance(u, dict) and "Timestamps" in u]
        if not v:
            rows.append(dict(animal_id=aid, n_units=0)); continue
        sts = [np.atleast_1d(np.asarray(u["Timestamps"], float)) / FS for u in v]
        # 6 recordings have spikes past the listed length (up to 1.36x); use whichever is longer
        T = max(I.loc[aid, "rec_length_min"] * 60, max(s.max() for s in sts if len(s)) + 1.0)
        rates = np.array([len(s) / T for s in sts]); starts = list(np.arange(0, T - 2, 2.0))
        S = [SP.psd(s, starts)[0] for s, r in zip(sts, rates) if r >= 0.1]     # units above 0.1 Hz
        d = dict(animal_id=aid, n_units=len(sts), rate_median=np.median(rates), n_spec=len(S))
        if S:
            S = np.array(S); med = np.nanmedian(S, 0); curves[aid] = med
            d["low_1_4"] = np.nanmedian(va.band(F, S, 1, 4))
            fl = (va.band(F, S, 2, 4) + va.band(F, S, 14, 20)) / 2; d["theta_index"] = np.nanmedian(va.band(F, S, 6, 10) / fl)
            try:
                A, a, sl = powerlaw_fit(F[F > 0], med[F > 0]); d.update(A=A, alpha=a, loglog_slope_1_8=sl)
            except Exception:
                pass
        pop = np.histogram(np.concatenate(sts), np.arange(0, T, 1.0))[0]
        d["silent_frac_1s"] = (pop == 0).mean(); d["pop_fano_1s"] = pop.var() / max(pop.mean(), 1e-9)
        if len(sts) >= 2:
            C = np.array([np.histogram(s, np.arange(0, T, 0.05))[0] for s in sts]); C = C[C.std(1) > 0]
            if len(C) >= 2:
                d["corr_50ms"] = np.nanmean(np.corrcoef(C)[np.triu_indices(len(C), 1)])
        rows.append(d)
    DV = pd.DataFrame(rows).set_index("animal_id").join(I[["sex", "age", "weight"]])
    DV.to_csv(DATA / "dev_ca1_p4_p12.csv"); np.savez_compressed(DATA / "dev_ca1_curves.npz", F=F, **curves)


def figure(out):
    DV = pd.read_csv(DATA / "dev_ca1_p4_p12.csv"); X = DV[DV.n_units > 0].copy()
    z = np.load(DATA / "dev_ca1_curves.npz"); F = z["F"]
    adult = pd.read_csv(DATA / "visp_ca1_sessions.csv"); adult = adult[(adult.region == "CA1") & (adult.cond == "spont") & (adult.state == "all")]
    PL = pd.read_csv(DATA / "visp_ca1_powerlaw.csv"); aslope = PL[(PL.region == "CA1") & (PL.cond == "spont")].loglog_slope_1_8
    pairs = pd.read_csv(DATA / "visp_ca1_sessions.csv"); acorr = pairs[(pairs.region == "pairs") & (pairs.cond == "spont")].corr_within_CA1
    az = np.load(DATA / "visp_ca1_spectra_per_mouse.npz"); aF = az["F"]; aS = az["CA1__spont__all"]
    X["group"] = pd.cut(X.age, [3, 6, 9, 12], labels=["P4–6", "P7–9", "P10–12"])
    fig, axs = plt.subplots(3, 3, figsize=(7.2, 7.2))
    ax = axs[0, 0]; m = (F >= 1) & (F <= 100)
    for g in ("P4–6", "P7–9", "P10–12"):
        ids = X[(X.group == g)].animal_id; C = np.array([z[i] for i in ids if i in z.files])
        ax.plot(F[m], np.nanmedian(C, 0)[m], color=AGE_COL[g], lw=1.5, label=f"{g} ({len(C)} mice)")
    ma = (aF >= 1) & (aF <= 100); ax.plot(aF[ma], np.nanmedian(aS, 0)[ma], color="k", lw=1.5, ls="--", label=f"Adult ({len(aS)} mice)")
    ax.axhline(1, color="0.7", lw=.6); ax.set_xscale("log"); ax.set_yscale("log"); ax.set_xticks([1, 10, 100]); ax.set_xticklabels(["1", "10", "100"])
    ax.set_yticks([0.5, 1, 2, 4]); ax.set_yticklabels(["0.5", "1", "2", "4"]); ax.minorticks_off()
    ax.set_xlabel("Frequency (Hz)"); ax.set_ylabel("Power / rate"); ax.set_title("CA1 spectra by age, log–log"); ax.legend(fontsize=6, loc="upper right")
    panels = [("rate_median", "Rate per unit (Hz)", adult.rate_median, True), ("silent_frac_1s", "Silent 1 s bins (fraction)", None, False),
              ("pop_fano_1s", "Population Fano factor (1 s)", None, True), ("low_1_4", "1–4 Hz power / rate", adult.lowfreq_1_4, False),
              ("theta_index", "Theta index", adult.theta_index, False), ("loglog_slope_1_8", "Log–log slope, 1–8 Hz", aslope, False),
              ("corr_50ms", "Pairwise correlation (50 ms)", acorr, False), ("n_units", "Units per mouse", None, False)]
    rng = np.random.default_rng(1)
    for ax, (c, lab, ad, logy) in zip(axs.flat[1:], panels):
        x = X[X[c].notna()]; r = spearmanr(x.age, x[c])
        ax.scatter(x.age + rng.uniform(-.2, .2, len(x)), x[c], s=8, color=CC, alpha=.5)
        med = x.groupby("age")[c].median(); ax.plot(med.index, med.values, color=CC, lw=1.6)
        if ad is not None:
            ad = ad.dropna(); ax.scatter(15 + rng.uniform(-.3, .3, len(ad)), ad, s=8, color="k", alpha=.5); ax.plot([14.5, 15.5], [ad.median()] * 2, color="k", lw=2)
            ax.set_xticks([4, 6, 8, 10, 12, 15]); ax.set_xticklabels(["4", "6", "8", "10", "12", "Adult"])
        else:
            ax.set_xticks([4, 6, 8, 10, 12])
        if logy: ax.set_yscale("log")
        ax.set_xlabel("Postnatal day"); ax.set_ylabel(lab, fontsize=7.5); ax.set_title(f"ρ = {r.statistic:+.2f}, p = {r.pvalue:.2g}", fontsize=8)
    for k, ax in enumerate(axs.flat):
        ax.text(-0.38, 1.1, "abcdefghi"[k], transform=ax.transAxes, fontweight="bold", fontsize=10, va="bottom")
    fig.subplots_adjust(hspace=.8, wspace=.6)
    fig.savefig(out / "fig13_dev_ca1.png"); plt.close(fig)


if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("--cache"); ap.add_argument("--out", default=str(HERE.parent / "results" / "report"))
    a = ap.parse_args(); out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    if a.cache:
        c = Path(a.cache).expanduser(); download(c); compute(c)
    figure(out)
