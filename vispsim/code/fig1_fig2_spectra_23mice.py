"""Fig. 1 (spectra across 23 mice) and Fig. 2 (paired band power, 23 mice)."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import wilcoxon
from spike_spectra import FILES, PAL, LS, Spectra, condition_windows, band, sessions

sp = Spectra(dt=0.002, win=2.0)            # 2 ms bins, 2 s windows, +-1 Hz
F = sp.freqs
conds = ["Spontaneous", "Natural movie 3", "Natural movie 1", "Drifting gratings"]
unit_med, pop, rows = {c: [] for c in conds}, {c: [] for c in conds}, []

for key, g in sessions(FILES[0]):          # brain_observatory_1.1 sessions
    W = condition_windows(g["epochs"], sp.win, split_movies=True)
    st = {u: g["spike_times"][u][:] for u in g["spike_times"]}
    # units firing > 0.5 Hz in every condition
    rates = {c: {u: sp.psd(st[u], W[c])[1] for u in st} for c in conds}
    active = [u for u in st if all(rates[c][u] > 0.5 for c in conds)]
    for c in conds:
        P = sp.psd(np.sort(np.concatenate(list(st.values()))), W[c])[0]   # summed L2/3 population
        U = np.nanmedian([sp.psd(st[u], W[c])[0] for u in active], 0) if len(active) >= 3 else np.full(len(F), np.nan)
        pop[c].append(P); unit_med[c].append(U)
        for b, (lo, hi) in {"1-4 Hz": (1, 4), "4-8 Hz": (4, 8)}.items():
            rows.append(dict(session=key, condition=c, band=b, population=band(F, P, lo, hi), unit_median=band(F, U, lo, hi)))
bp = pd.DataFrame(rows)

# ---- Fig. 1: median and IQR across mice
m = (F >= 1) & (F <= 250)
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.9))
for c in conds:
    for ax, A in zip(axs, [np.array(unit_med[c]), np.array(pop[c])]):
        q1, q3 = np.nanpercentile(A[:, m], [25, 75], 0)
        key = "Spontaneous" if c == "Spontaneous" else c
        ax.fill_between(F[m], q1, q3, color=PAL[key], alpha=0.12, lw=0)
        ax.plot(F[m], np.nanmedian(A[:, m], 0), color=PAL[key], ls=LS[key], lw=1.3, label=c)
for ax in axs:
    ax.set_xscale("log"); ax.axhline(1, color="#6B6B6B", lw=0.6); ax.set_xlabel("Frequency (Hz)")
axs[0].set_ylabel("Power / firing rate (Poisson = 1)"); axs[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig("spike_spectra_L23_23mice.png", dpi=400)

# ---- Fig. 2: paired per-mouse band power
def paired(ax, level, b, cond, title):
    x = bp[(bp.band == b) & (bp.condition == "Spontaneous")].set_index("session")[level]
    y = bp[(bp.band == b) & (bp.condition == cond)].set_index("session")[level]
    d = pd.concat([x, y], axis=1).dropna().values
    for r in d: ax.plot([0, 1], r, color="#9A9A9A", lw=0.6)
    ax.scatter(np.zeros(len(d)), d[:, 0], s=12, color=PAL["Spontaneous"])
    ax.scatter(np.ones(len(d)), d[:, 1], s=12, color=PAL[cond])
    for i in (0, 1): ax.plot([i - .15, i + .15], [np.median(d[:, i])] * 2, color="k", lw=2)
    ax.set_title(f"{title}\n(n = {len(d)} mice, Wilcoxon p = {wilcoxon(d[:, 0], d[:, 1]).pvalue:.2g})", fontsize=8)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Spont.", cond.replace("Natural movie", "Movie").replace("Drifting gratings", "Gratings")])

fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.7))
paired(axs[0], "unit_median", "1-4 Hz", "Natural movie 3", "Single units, 1-4 Hz")
paired(axs[1], "population", "1-4 Hz", "Natural movie 3", "Population, 1-4 Hz")
paired(axs[2], "population", "4-8 Hz", "Drifting gratings", "Population, 4-8 Hz")
axs[0].set_ylabel("Band power / firing rate")
fig.tight_layout(); fig.savefig("band_power_paired_23mice.png", dpi=400)
