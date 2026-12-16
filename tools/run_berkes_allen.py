"""Run the Berkes et al. (2011) analysis on one Allen Brain Observatory Neuropixels session.

  python tools/run_berkes_allen.py --list                       # sessions with V1 units, by type
  python tools/run_berkes_allen.py SESSION_ID [--units 16] [--out results/berkes_SESSION.json]

Needs the AllenSDK (the `allen` conda env) and network access to the Allen data; the first run of a session
downloads its NWB file (about 2-3 GB) into --cache. Picks the most active VISp units (default 16), builds the
spontaneous, natural-movie and drifting-grating conditions from the stimulus table, and runs
hippsim.analysis.berkes_pipeline.analyse: KL[aEA || SA] in bits/s with factorized and population-rate
surrogates and a movie-vs-itself baseline, transitions (Fig. 3C-D) and sparseness. Spontaneous here is the gray
screen, not darkness. Combine sessions with tools/berkes_group_stats.py (age trends, m-test).

Words per condition default to the shortest condition. The estimator needs long recordings with 16 units
(see berkes_pipeline): prefer the functional-connectivity sessions, whose spontaneous block is longer, or use
--units 8. Stimulus names differ between session types; --list shows each session's.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

MOVIES = ("natural_movie_one_more_repeats", "natural_movie_one", "natural_movie_three")
GRATINGS = ("drifting_gratings_75_repeats", "drifting_gratings", "drifting_gratings_contrast")


def blocks(session, names):
    """Contiguous [start, stop] intervals of the first stimulus name the session has, one per stimulus block."""
    for name in names:
        if name in session.stimulus_names:
            t = session.get_stimulus_table([name])
            g = t.groupby("stimulus_block")
            return name, [(float(a), float(b)) for a, b in zip(g["start_time"].min(), g["stop_time"].max())]
    return None, []


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("session", nargs="?", type=int)
    ap.add_argument("--list", action="store_true")
    ap.add_argument("--units", type=int, default=16)
    ap.add_argument("--cache", default=str(Path.home() / "allen_cache" / "ecephys"))
    ap.add_argument("--out")
    a = ap.parse_args()
    from allensdk.brain_observatory.ecephys.ecephys_project_cache import EcephysProjectCache
    cache = EcephysProjectCache.from_warehouse(manifest=str(Path(a.cache) / "manifest.json"))
    if a.list or a.session is None:
        s = cache.get_session_table()
        s = s[s["ecephys_structure_acronyms"].apply(lambda x: "VISp" in x)]
        print(s[["session_type", "specimen_id", "age_in_days", "unit_count"]].to_string())
        return
    from hippsim.analysis.berkes_pipeline import analyse
    session = cache.get_session_data(a.session)
    u = session.units
    u = u[u["ecephys_structure_acronym"] == "VISp"].sort_values("firing_rate", ascending=False).head(a.units)
    if len(u) < a.units:
        sys.exit(f"only {len(u)} VISp units in session {a.session}")
    st = [session.spike_times[i] for i in u.index]
    conds = {"spontaneous": blocks(session, ("spontaneous",))[1]}
    mv, conds["movie"] = blocks(session, MOVIES)
    gr, conds["gratings"] = blocks(session, GRATINGS)
    conds = {k: v for k, v in conds.items() if v}
    res = analyse(st, conds)
    meta = cache.get_session_table().loc[a.session]
    res.update(session=a.session, session_type=session.metadata.get("session_type", ""), age_days=float(meta.get("age_in_days", float("nan"))),
               units=[int(i) for i in u.index],
               stimuli={"movie": mv, "gratings": gr}, intervals=conds)
    out = Path(a.out or ROOT / f"results/berkes_{a.session}.json")
    out.parent.mkdir(parents=True, exist_ok=True)
    out.write_text(json.dumps(res, indent=1))
    print(json.dumps({k: res[k] for k in res if k in ("n_words", "seconds_per_condition", "movie", "gratings")}, indent=1))
    print("saved", out)


if __name__ == "__main__":
    main()
