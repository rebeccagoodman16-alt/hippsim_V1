"""Fig. 4: pilot mouse, session 732592105 (brain_observatory_1.1)."""
import h5py, numpy as np, matplotlib.pyplot as plt
from spike_spectra import FILES, PAL, LS, Spectra, condition_windows

sp = Spectra(dt=0.002, win=2.0); F = sp.freqs
with h5py.File(FILES[0], "r") as f:
    g = f["session_732592105"]
    W = condition_windows(g["epochs"], sp.win, split_movies=True)
    st = {u: g["spike_times"][u][:] for u in g["spike_times"]}
conds = ["Spontaneous", "Natural movie 3", "Natural movie 1", "Drifting gratings"]
active = [u for u in st if all(sp.psd(st[u], W[c])[1] > 0.5 for c in conds)]
pop_t = np.sort(np.concatenate(list(st.values())))

m = (F >= 1) & (F <= 250)
fig, axs = plt.subplots(1, 2, figsize=(7.2, 2.8))
for c in conds:
    U = np.nanmedian([sp.psd(st[u], W[c])[0] for u in active], 0)
    P = sp.psd(pop_t, W[c])[0]
    axs[0].plot(F[m], U[m], color=PAL[c], ls=LS[c], lw=1.3, label=c)
    axs[1].plot(F[m], P[m], color=PAL[c], ls=LS[c], lw=1.3, label=c)
axs[0].set_title(f"Single L2/3 units (median, n = {len(active)})"); axs[1].set_title(f"Summed L2/3 population ({len(st)} units)")
for ax in axs:
    ax.set_xscale("log"); ax.axhline(1, color="#6B6B6B", lw=0.6); ax.set_xlabel("Frequency (Hz)")
axs[0].set_ylabel("Power / firing rate (Poisson = 1)"); axs[1].legend(fontsize=7)
fig.tight_layout(); fig.savefig("spike_spectra_L23_session732592105.png", dpi=400)
