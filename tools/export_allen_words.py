"""Export one Allen Brain Observatory Neuropixels session as compact binary words for the app.

  python tools/export_allen_words.py SESSION_ID [--units 16] [--minutes 25] [--cache ~/allen_cache/ecephys]

Run once, on a computer with the AllenSDK (the `allen` conda env); it downloads the session's NWB file (about
2-3 GB) the first time. App users download only the small export, never the raw data.

Writes app data to data/allen/:
  <SESSION>.words.bin    for each condition in turn, its 2 ms words as little-endian uint16 (unit 1 = highest bit)
  <SESSION>.json         session, units (id, depth, firing rate, quality), conditions with their word counts and
                         byte offsets, and the berkes_pipeline results computed here in Python for comparison

Units: the most active VISp units passing the Allen quality defaults (isi_violations < 0.5, amplitude_cutoff <
0.1, presence_ratio > 0.9), up to --units. Conditions: spontaneous (gray screen, not darkness), natural movie and
drifting gratings, each cut to the same number of words (at most --minutes of recording).
Size: 25 min of 16 units is 750,000 words, 1.5 MB per condition.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

import numpy as np

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT)); sys.path.insert(0, str(ROOT / "tools"))
from run_berkes_allen import GRATINGS, MOVIES, blocks  # noqa: E402

from hippsim.analysis import berkes_pipeline as bp  # noqa: E402


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("session", type=int)
    ap.add_argument("--units", type=int, default=16)
    ap.add_argument("--minutes", type=float, default=25)
    ap.add_argument("--cache", default=str(Path.home() / "allen_cache" / "ecephys"))
    ap.add_argument("--out", default=str(ROOT / "data" / "allen"))
    a = ap.parse_args()
    if a.units > 16:
        sys.exit("at most 16 units fit a uint16 word")
    from allensdk.brain_observatory.ecephys.ecephys_project_cache import EcephysProjectCache
    cache = EcephysProjectCache.from_warehouse(manifest=str(Path(a.cache) / "manifest.json"))
    session = cache.get_session_data(a.session)
    u = session.units
    u = u[(u["ecephys_structure_acronym"] == "VISp")]
    q = u[(u.get("isi_violations", 0) < 0.5) & (u.get("amplitude_cutoff", 0) < 0.1) & (u.get("presence_ratio", 1) > 0.9)]
    u = (q if len(q) >= a.units else u).sort_values("firing_rate", ascending=False).head(a.units)
    if len(u) < a.units:
        sys.exit(f"only {len(u)} VISp units in session {a.session}")
    st = [session.spike_times[i] for i in u.index]
    conds = {"spontaneous": blocks(session, ("spontaneous",))[1]}
    mv, conds["movie"] = blocks(session, MOVIES)
    gr, conds["gratings"] = blocks(session, GRATINGS)
    conds = {k: v for k, v in conds.items() if v}
    rasters = {c: bp.binarize(st, iv) for c, iv in conds.items()}
    n = int(min(min(len(r) for r in rasters.values()), a.minutes * 60 / bp.BIN_S))
    out = Path(a.out); out.mkdir(parents=True, exist_ok=True)
    meta = {"session": a.session, "bin_ms": bp.BIN_S * 1e3, "n_words": n, "n_units": int(len(u)),
            "spontaneous_is": "gray screen (Allen), not darkness",
            "stimuli": {"movie": mv, "gratings": gr},
            "units": [{"id": int(i), "depth_um": float(r.get("dorsal_ventral_ccf_coordinate", np.nan)) if "dorsal_ventral_ccf_coordinate" in r else None,
                       "firing_rate_hz": float(r["firing_rate"])} for i, r in u.iterrows()],
            "conditions": []}
    try:
        tab = cache.get_session_table().loc[a.session]
        meta.update(age_days=float(tab.get("age_in_days", np.nan)), session_type=str(tab.get("session_type", "")))
    except Exception:
        pass
    with open(out / f"{a.session}.words.bin", "wb") as f:
        for c, r in rasters.items():
            w = bp.words(r[:n]).astype("<u2")
            meta["conditions"].append({"name": c, "offset_bytes": f.tell(), "n_words": int(len(w))})
            f.write(w.tobytes())
    meta["python_results"] = bp.analyse(st, conds, n_words=n)
    (out / f"{a.session}.json").write_text(json.dumps(meta, indent=1, default=float))
    print(f"wrote {out / f'{a.session}.words.bin'} ({(out / f'{a.session}.words.bin').stat().st_size / 1e6:.1f} MB) and {a.session}.json")


if __name__ == "__main__":
    main()
