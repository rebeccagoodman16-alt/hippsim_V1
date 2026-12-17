"""Fig. 3: replication in the 19 functional_connectivity mice (one long gray-screen block)."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import wilcoxon
from spike_spectra import FILES, PAL, Spectra, condition_windows, band, sessions

sp = Spectra(dt=0.002, win=2.0); F = sp.freqs
rows = []
for key, g in sessions(FILES[1]):          # functional_connectivity sessions
    W = condition_windows(g["epochs"], sp.win)
    st = {u: g["spike_times"][u][:] for u in g["spike_times"]}
    pop_t = np.sort(np.concatenate(list(st.values())))
    for c, w in W.items():
        P = sp.psd(pop_t, w)[0]
        uS = [sp.psd(st[u], w) for u in st]
        act = [s for s, r in uS if r > 0.5]          # active in this condition
        U = np.nanmedian(act, 0) if len(act) >= 3 else np.full(len(F), np.nan)
        for b, (lo, hi) in {"1-4 Hz": (1, 4), "4-8 Hz": (4, 8)}.items():
            rows.append(dict(session=key, condition=c, band=b, population=band(F, P, lo, hi), unit_median=band(F, U, lo, hi)))
fc = pd.DataFrame(rows)

fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.7))
for ax, (lvl, b, c, t) in zip(axs, [("unit_median", "1-4 Hz", "Natural movie", "Single units, 1-4 Hz"),
                                   ("population", "1-4 Hz", "Natural movie", "Population, 1-4 Hz"),
                                   ("population", "4-8 Hz", "Drifting gratings", "Population, 4-8 Hz")]):
    x = fc[(fc.band == b) & (fc.condition == "Spontaneous")].set_index("session")[lvl]
    y = fc[(fc.band == b) & (fc.condition == c)].set_index("session")[lvl]
    d = pd.concat([x, y], axis=1).dropna().values
    for r in d: ax.plot([0, 1], r, color="#9A9A9A", lw=0.6)
    ax.scatter(np.zeros(len(d)), d[:, 0], s=12, color=PAL["Spontaneous"])
    ax.scatter(np.ones(len(d)), d[:, 1], s=12, color=PAL[c])
    for i in (0, 1): ax.plot([i - .15, i + .15], [np.median(d[:, i])] * 2, color="k", lw=2)
    ax.set_title(f"{t}\n(n = {len(d)} mice, Wilcoxon p = {wilcoxon(d[:, 0], d[:, 1]).pvalue:.2g})", fontsize=8)
    ax.set_xticks([0, 1]); ax.set_xticklabels(["Spont.", "Movie 1" if "movie" in c else "Gratings"])
axs[0].set_ylabel("Band power / firing rate")
fig.tight_layout(); fig.savefig("band_power_paired_functional_connectivity_19mice.png", dpi=400)
