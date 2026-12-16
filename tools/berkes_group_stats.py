"""Across-animal statistics for results of tools/run_berkes_allen.py (or any berkes_pipeline.analyse output).

  python tools/berkes_group_stats.py results/berkes_*.json [--key movie.kl_aEA_SA] [--split-age 100] [--out stats.json]

For one value per recording (default: KL[movie-aEA || SA] in bits/s) it reports Spearman's rho with age, as in
Berkes et al. (2011) Fig. 2, and, with --split-age, the m-test between younger and older recordings
(Eqs. S16-S33). Each recording must hold `age_days`. Adult mouse data has a narrow age range, so the age trend
is a check of the pipeline, not a test of development.
"""
from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from hippsim.analysis import berkes_stats as bs  # noqa: E402


def get(d, key):
    for k in key.split("."):
        d = d[k]
    return float(d)


def main() -> None:
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--key", default="movie.kl_aEA_SA")
    ap.add_argument("--split-age", type=float)
    ap.add_argument("--out")
    a = ap.parse_args()
    rows = []
    for f in a.files:
        r = json.loads(Path(f).read_text())
        rows.append((r.get("session", f), float(r["age_days"]), get(r, a.key)))
    ages, vals = [x[1] for x in rows], [x[2] for x in rows]
    out = {"key": a.key, "recordings": [{"id": i, "age_days": g, "value": v} for i, g, v in rows]}
    if len(rows) >= 3:
        out["age_trend"] = bs.age_trend(ages, vals)
    if a.split_age is not None:
        young = [v for g, v in zip(ages, vals) if g < a.split_age]
        old = [v for g, v in zip(ages, vals) if g >= a.split_age]
        if min(len(young), len(old)) >= 2:
            out["m_test_young_vs_old"] = bs.m_test(young, old)
    print(json.dumps(out, indent=1))
    if a.out:
        Path(a.out).write_text(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
