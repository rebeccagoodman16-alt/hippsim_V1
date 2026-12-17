# vispsim

Spontaneous vs evoked activity in primary visual cortex (VISp), a segment of hippsim.

Open `index.html` (served at `vispsim/` on the hippsim site). Everything is static: no build step.

| Path | Contents |
|---|---|
| `index.html` | Overview and contents |
| `part-1.html` … `part-7.html` | 1 The idea and the experiment · 2 Analysis · 3 Results and how they held up · 4 Neuropixels · 5 Data access · 6 Spike-train statistics and models · 7 Next direction: V1 and hippocampus |
| `learn-*.html` | "Learn more" pages opened from the parts |
| `code-*.html`, `code/` | Code views and the figure scripts behind Part 6 |
| `notebook.html`, `data/` | Live notebook and the one exported session it runs on (732592105, L2/3 units) |
| `age-alignment.html`, `sources.html`, `limitations.html`, `nextstep.html`, `lessons.html`, `figures.html` | Tools and resources |
| `figs/` | Figures used by the pages |
| `book.js`, `sections.js`, `trail.js` | Reading order, section pages, recent-places trail |

Python analysis: `hippsim/analysis/` (`berkes_pipeline.py`, `berkes_stats.py`, `neuro_kl.py`), `tools/run_berkes_allen.py`, `tools/berkes_group_stats.py`, `tools/export_allen_words.py`.
