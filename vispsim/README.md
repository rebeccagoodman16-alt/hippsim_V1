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
| `results/report/` | Full report (LaTeX source, PDF, figures 0–14) for Part 7.9–7.14 |

Part 7 analyses (each script writes its tables to `data/` and figures to `results/report/`):

| Script | Data | Part |
|---|---|---|
| `code/visp_ca1_adult.py` | Allen Visual Coding Neuropixels, functional-connectivity sessions (24 mice) | 7.9 |
| `code/visp_ca1_views.py`, `code/sc_slow_input.py` | the 7.9 tables; self-consistent model (needs `pena_scheme.py` from sc_cortex) | 7.10 |
| `code/visp_ca1_time_meta.py` | the 7.9 session files; Allen session table | 7.11 |
| `code/vbn_familiar_novel.py` | Allen Visual Behavior Neuropixels (24 mice, familiar and novel days) | 7.12 |
| `code/dev_ca1_p4_p12.py` | Pochinok et al. 2024, CA1 of 111 P4–P12 mice (G-Node GIN) | 7.13 |
| `code/zebrafish_avitan_kl.py` | Avitan et al. 2021, larval zebrafish tectum 4–15 dpf (FigShare) | 7.14 |
| `age-alignment.html`, `sources.html`, `limitations.html`, `nextstep.html`, `lessons.html`, `figures.html` | Tools and resources |
| `figs/` | Figures used by the pages |
| `book.js`, `sections.js`, `trail.js` | Reading order, section pages, recent-places trail |

Python analysis: `hippsim/analysis/` (`berkes_pipeline.py`, `berkes_stats.py`, `neuro_kl.py`), `tools/run_berkes_allen.py`, `tools/berkes_group_stats.py`, `tools/export_allen_words.py`.
