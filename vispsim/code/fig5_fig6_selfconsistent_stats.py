"""Fig. 5 (spectrum and autocorrelation) and Fig. 6 (Fano factor and tau_c, after Pena et al. 2018, Fig. 5).
Definitions (Pena 2018): S(f) -> nu at high f (Eq. 5); FF = S(0)/nu (Eq. 6);
tau_c = integral (S(f) - nu)^2 / nu^4 df over -f_max..f_max (Eq. 7)."""
import numpy as np, pandas as pd, matplotlib.pyplot as plt
from spike_spectra import FILES, PAL, LS, Spectra, condition_windows, sessions

sp = Spectra(dt=0.001, win=4.096)          # 1 ms bins, 0.24 Hz resolution
F, df = sp.freqs, sp.freqs[1]
S_rel, C_rel, S_abs, rows = {}, {}, {}, []
for path in FILES:
    for key, g in sessions(path):
        W = condition_windows(g["epochs"], sp.win)
        for c, w in W.items():
            for u in g["spike_times"]:
                t = g["spike_times"][u][:]
                S, nu = sp.psd(t, w, unit="hz")              # 1/s
                if nu <= 0.5: continue
                lags, C = sp.acf(t, w)
                S_abs.setdefault(c, []).append(S)
                S_rel.setdefault(c, []).append(S / nu)
                C_rel.setdefault(c, []).append(C / nu ** 2)
                ff = S[(F > 0) & (F <= 1)].mean() / nu
                b = (F > 0) & (F <= 500)
                excess = (S[b] - nu) ** 2 - S[b] ** 2 / (sp.k * len(w))   # remove estimator variance
                tau_c = 2 * excess.sum() * df / nu ** 4
                rows.append(dict(session=key, unit=u, cond=c, rate=nu, FF=ff, tau_c_ms=tau_c * 1e3))
st = pd.DataFrame(rows)
order = ["Spontaneous", "Natural movie", "Drifting gratings"]

# ---- Fig. 5
mf, ml = (F >= 0.25) & (F <= 500), (lags >= 0.001) & (lags <= 0.5)
fig, axs = plt.subplots(1, 3, figsize=(7.2, 2.6))
for c in order:
    axs[1].plot(F[mf], np.median(np.array(S_rel[c])[:, mf], 0), color=PAL[c], ls=LS[c], label=c)
    axs[2].plot(lags[ml] * 1e3, np.median(np.array(C_rel[c])[:, ml], 0), color=PAL[c], ls=LS[c])
for ax in axs[1:]: ax.set_xscale("log")
axs[1].set_ylabel("S(f) / r"); axs[2].set_ylabel("C(tau) / r^2"); axs[2].set_xlabel("Lag (ms)")
fig.tight_layout(); fig.savefig("spike_spectrum_acf_42mice.png", dpi=400)

# ---- Fig. 6
fig = plt.figure(figsize=(7.2, 3.2)); gs = fig.add_gridspec(2, 2, width_ratios=[1.25, 1])
axA, axB, axC = fig.add_subplot(gs[:, 0]), fig.add_subplot(gs[0, 1]), fig.add_subplot(gs[1, 1])
mf = (F >= 0.5) & (F <= 500)
for c in order:
    axA.plot(F[mf], np.median(np.array(S_abs[c])[:, mf], 0), color=PAL[c], ls=LS[c], label=c)
    d = st[st.cond == c]
    for ax, col in [(axB, "FF"), (axC, "tau_c_ms")]:
        ax.scatter(d.rate, d[col], s=4, color=PAL[c], alpha=0.25)
for ax in (axA, axB, axC): ax.set_xscale("log"); ax.set_yscale("log")
axA.set_ylabel("Spike-train power spectrum (1/s)"); axB.set_ylabel("Fano factor"); axC.set_ylabel("tau_c (ms)")
axC.set_xlabel("Firing rate (Hz)"); axA.legend(fontsize=7)
fig.tight_layout(); fig.savefig("pena_style_spectrum_fano_tauc_42mice.png", dpi=400)
