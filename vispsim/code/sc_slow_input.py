"""Self-consistent spike-train spectra with an added slow input, compared with VISp L2/3 and CA1.

One LIF neuron stands for a homogeneous E/I network (Pena et al. 2018 scheme; Dummer et al. 2014).
An Ornstein-Uhlenbeck input with spectrum S_ext(f) = 2 sigma^2 tau_s / (1 + (2 pi f tau_s)^2)
is added to the recurrent input spectrum at every generation.

Needs pena_scheme.py and pena2018_params.py from the sc_cortex repository
(05_Pena2018_Replication). Pass that folder with --scheme.

    python sc_slow_input.py --scheme ../../sc_cortex/05_Pena2018_Replication --grid
    python sc_slow_input.py --scheme ... --best      # 800-trial runs of the best shape fits

Outputs go to ../data: sc_shape_fit_grid.csv (grid) and sc_model_spectra.npz (curves).
"""
import argparse, sys
from pathlib import Path
import numpy as np, pandas as pd
from scipy.optimize import curve_fit

HERE = Path(__file__).resolve().parent
DATA = HERE.parent / "data"


def load_scheme(folder):
    sys.path.insert(0, str(Path(folder).resolve()))
    import pena_scheme as ps, pena2018_params as pp
    p = pp.params_for(4)
    p["tau_ref"] = 2.0          # refractory period, ms
    p["T_transient"] = 500.0    # ms
    return ps, p


def coefs(g, p):
    """Single unit for a homogeneous E/I network: (C_E - g C_I) J and (C_E + g^2 C_I) J^2."""
    CE, CI, J = p["C_E"], p["C_I"], p["J"]
    return [[(CE - g * CI) * J]], [[(CE + g ** 2 * CI) * J ** 2]]


def run_slow(ps, p, g, RI, sig, tau_slow=0.5, n_trials=300, n_gen=12, seed=0):
    """Rate (Hz), mean 1-4 Hz power/rate, frequency grid and spectrum of the final generations."""
    rng = np.random.default_rng(seed)
    cf = coefs(g, p); A_mu = np.array(cf[0]); A_var = np.array(cf[1])
    tau = np.array([0.02]); _, _, f = ps.window_grid(p); K2 = ps.filter_power(f, p.get("tau_s", 0.0))
    S_ext = 2 * sig ** 2 * tau_slow / (1 + (2 * np.pi * f * tau_slow) ** 2)
    nu_hat = ps.mean_field_rates([20.0], [RI], None, None, p, coefs=cf)
    S_prev = np.repeat(nu_hat[:, None], f.size, 1)
    rates = []; S_fin = 0; n = 0
    for gen in range(n_gen + 1):
        mu = RI + tau * (A_mu @ nu_hat)
        S_in = tau[:, None] ** 2 * K2[None] * (A_var @ S_prev) + S_ext[None]
        r, S, _ = ps.simulate_units(mu, [20.0], S_in, f, n_trials, p, rng); rates.append(r)
        if gen > n_gen - 4:
            S_fin = S_fin + S; n += 1
        S_prev = S.copy(); S_prev[:, 0] = S_prev[:, 1]
        nu_hat = np.mean(rates[1:] if gen > 0 else rates, axis=0)
        S_prev = S_prev * (nu_hat[:, None] / np.maximum(r[:, None], 1e-9)) if r[0] > 0 \
            else np.repeat(nu_hat[:, None], f.size, 1)
    S_fin = S_fin / n; nu = np.mean(rates[-4:]); m = (f >= 1) & (f < 4)
    return nu, np.nanmean(S_fin[0][m]) / nu, f, S_fin[0]


def powerlaw_fit(f, y, lo=1, hi=20):
    """Fit y = 1 + A f^-alpha on lo-hi Hz (log least squares); also the log-log slope on 1-8 Hz."""
    m = (f >= lo) & (f <= hi)
    fn = lambda lf, lA, a: np.log(1 + np.exp(lA) * np.exp(lf) ** (-a))
    (lA, a), _ = curve_fit(fn, np.log(f[m]), np.log(np.clip(y[m], 1e-3, None)), p0=(0, 1),
                           bounds=([-10, 0], [5, 6]))
    s = m & (f <= 8)
    slope = np.polyfit(np.log10(f[s]), np.log10(y[s]), 1)[0]
    return np.exp(lA), a, slope


def shape_error(f, Sr, F, D, lo=1, hi=40):
    m = (F >= lo) & (F <= hi)
    return float(np.mean(np.log(np.interp(F[m], f, Sr) / D[m]) ** 2))


def data_medians():
    z = np.load(DATA / "visp_ca1_spectra_per_mouse.npz")
    return z["F"], {r: np.nanmedian(z[f"{r}__spont__all"], 0) for r in ("VISp", "CA1")}


def grid(ps, p, rates=(2.75, 4.90)):
    F, D = data_medians(); rows = []
    for g in (7.0, 10.0, 15.0):
        for ts in (0.1, 0.2, 0.5):
            for sig in (2, 3, 4, 5):
                for RI in (16, 18, 20, 22, 24):
                    nu, low, f, S = run_slow(ps, p, g, RI, sig, tau_slow=ts, n_trials=200, n_gen=10)
                    if not nu > 0:
                        continue
                    rows.append(dict(g=g, tau_slow=ts, sigma=sig, RI=RI, rate=nu, low_1_4=low,
                                     err_VISp=shape_error(f, S / nu, F, D["VISp"]) + ((nu - rates[0]) / rates[0]) ** 2,
                                     err_CA1=shape_error(f, S / nu, F, D["CA1"]) + ((nu - rates[1]) / rates[1]) ** 2))
    G = pd.DataFrame(rows); G.to_csv(DATA / "sc_shape_fit_grid.csv", index=False)
    for r in ("VISp", "CA1"):
        print(r); print(G.sort_values(f"err_{r}").head(4).round(3).to_string(index=False))


BEST = {"VISp": dict(g=10.0, RI=24, sig=4, ts=0.1), "CA1": dict(g=7.0, RI=22, sig=2, ts=0.1)}
SLOW5 = {"VISp": dict(g=7.0, RI=17, sig=5, ts=0.5), "CA1": dict(g=7.0, RI=20, sig=5, ts=0.5)}
NOSLOW = {"VISp": dict(g=7.0, RI=20, sig=0, ts=0.5), "CA1": dict(g=7.0, RI=22, sig=0, ts=0.5)}


def best(ps, p):
    out = {}
    for reg in ("VISp", "CA1"):
        for name, sets in (("no_slow", NOSLOW), ("slow_5mV_0p5s", SLOW5), ("shape_fit", BEST)):
            b = sets[reg]
            nu, low, f, S = run_slow(ps, p, b["g"], b["RI"], b["sig"], tau_slow=b["ts"], n_trials=800)
            k = f <= 200; out[f"{reg}__{name}_f"] = f[k]; out[f"{reg}__{name}"] = (S / nu)[k]; out[f"{reg}__{name}_rate"] = nu
            A, a, s = powerlaw_fit(f[f > 0], (S / nu)[f > 0])
            print(f"{reg} {name}: rate {nu:.2f} Hz, 1-4 Hz {low:.3f}, A {A:.3f}, alpha {a:.3f}, slope {s:.3f}")
    np.savez_compressed(DATA / "sc_model_spectra_rerun.npz", **out)


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("--scheme", required=True, help="folder with pena_scheme.py")
    ap.add_argument("--grid", action="store_true"); ap.add_argument("--best", action="store_true")
    a = ap.parse_args(); ps, p = load_scheme(a.scheme)
    if a.grid:
        grid(ps, p)
    if a.best:
        best(ps, p)
