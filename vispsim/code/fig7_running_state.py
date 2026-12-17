"""Fig. 7: slow (1-4 Hz) power, still (< 1 cm/s) vs running (> 5 cm/s), spontaneous and natural movie."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from scipy.stats import wilcoxon
from spike_spectra import FILES, PAL, Spectra, condition_windows, band, sessions

sp = Spectra(dt=0.002, win=2.0); F = sp.freqs
rows = []
for path in FILES:
    for key, g in sessions(path):
        rs, rt = g["running_speed/data"][:], g["running_speed/timestamps"][:]
        if rt.ndim > 1: rt = rt.mean(1)
        W = condition_windows(g["epochs"], sp.win)
        st = {u: g["spike_times"][u][:] for u in g["spike_times"]}
        pop_t = np.sort(np.concatenate(list(st.values())))
        for c in ["Spontaneous", "Natural movie"]:
            w = np.array(W[c])
            speed = np.array([np.nanmean(rs[a:b]) if b > a else np.nan
                              for a, b in zip(np.searchsorted(rt, w), np.searchsorted(rt, w + sp.win))])
            for state, mask in [("Still", speed < 1.0), ("Running", speed > 5.0)]:
                if mask.sum() < 60: continue        # >= 2 min per state
                ws = w[mask]
                uS = [sp.psd(st[u], ws) for u in st]
                act = [s for s, r in uS if r > 0.5]
                rows.append(dict(session=key, cond=c, state=state,
                                 pop_1_4=band(F, sp.psd(pop_t, ws)[0], 1, 4),
                                 unit_1_4=np.nanmedian([band(F, s, 1, 4) for s in act]) if len(act) >= 3 else np.nan))
R = pd.DataFrame(rows)
pv = R.pivot_table(index="session", columns=["cond", "state"], values="pop_1_4")
for c in ["Spontaneous", "Natural movie"]:
    d = pv[[(c, "Still"), (c, "Running")]].dropna()
    print(c, "still vs running p =", wilcoxon(d.iloc[:, 0], d.iloc[:, 1]).pvalue)

fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.8))
cats = [("Spontaneous", "Still"), ("Spontaneous", "Running"), ("Natural movie", "Still"), ("Natural movie", "Running")]
for ax, m in zip(axs, ["pop_1_4", "unit_1_4"]):
    pv = R.pivot_table(index="session", columns=["cond", "state"], values=m)
    for i, (c, s) in enumerate(cats):
        v = pv[(c, s)].dropna().values
        ax.scatter(np.full(len(v), i), v, s=10, color=PAL[c], marker="o" if s == "Still" else "^")
        ax.plot([i - .18, i + .18], [np.median(v)] * 2, color="k", lw=2)
    ax.set_xticks(range(4)); ax.set_xticklabels(["Spont.\nstill", "Spont.\nrunning", "Movie\nstill", "Movie\nrunning"])
    ax.axhline(1, color="#6B6B6B", lw=0.6)
axs[0].set_ylabel("Band power / firing rate (Poisson = 1)")
fig.tight_layout(); fig.savefig("running_state_slow_power_42mice.png", dpi=400)
