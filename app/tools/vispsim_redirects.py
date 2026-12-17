"""vispsim: the spontaneous-vs-evoked segment (Berkes 2011 explorer) lives in vispsim/ and is served at vispsim/.

The pages it replaced keep their old names as small redirect pages, so old links and bookmarks still work.
Used by tools/build_docs.py (site/) and tools/build_app.py (app/).
"""
from __future__ import annotations

import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
SRC = ROOT / "vispsim"

REDIRECTS = {
    "evoked-spontaneous.html": "vispsim/index.html",
    "evoked-lessons.html": "vispsim/lessons.html",
    "literature-figures.html": "vispsim/figures.html",
    "evoked-part-idea.html": "vispsim/part-1.html",
    "evoked-part-methods.html": "vispsim/part-2.html",
    "evoked-part-results.html": "vispsim/part-3.html",
    "evoked-part-mine.html": "vispsim/part-6.html",
    **{f"evoked-learn-{k}.html": f"vispsim/learn-{k}.html"
       for k in ("bridge", "debate", "dynamics", "estimator", "reanalysis", "temporal", "test")},
}


def stub(target: str) -> str:
    return ('<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Moved to vispsim</title>'
            f'<meta http-equiv="refresh" content="0; url={target}">'
            f'<script>location.replace("{target}" + location.hash)</script></head>'
            f'<body><p>This page moved to <a href="{target}">vispsim</a>.</p></body></html>\n')


def install(out: Path) -> None:
    """Copy the segment into out/vispsim/ and write the redirect pages into out/."""
    shutil.copytree(SRC, out / "vispsim", dirs_exist_ok=True, ignore=shutil.ignore_patterns("README.md"))
    for old, new in REDIRECTS.items():
        (out / old).write_text(stub(new))
