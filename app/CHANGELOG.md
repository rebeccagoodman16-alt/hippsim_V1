# Release notes

## 0.19 · 17 Dec 2026
- Start screen and segment homes (tools/hs_launcher.js). Opening hippsim fresh (new tab or a cold start of the installed app) shows "hippsim" and a block per segment: hippsim, vispsim, Lessons. hippsim opens its own home (Explore: Neurons, Cells & data; Model tools: the five workspaces), Lessons gathers the explainers and mini lessons from every segment, and every screen links back to All segments. The "hippsim" name in every top bar opens hippsim home; Back works between screens. New segments or blocks are one entry in the file's SCREENS list.
- hippsim is now an umbrella for segments. The original simulator stays at the site root; the spontaneous-vs-evoked work becomes its own segment, **vispsim**, kept once in `vispsim/` and served at `vispsim/`.
- vispsim: the seven-part Berkes 2011 explorer (idea and experiment, analysis, results, Neuropixels, data access, spike-train statistics and models, and the new Part 7 on visual cortex, hippocampus and navigation across development), with the live notebook, age alignment, sources log, limitations, next step, lessons and figures. Part files are numbered to match their titles (part-1 … part-7).
- Part 7 (new): animated V1–hippocampus circuit, development lined up by milestone across ferret, mouse and rat with the three comparison groups, predicted spike-train spectra, adult and developmental literature, a data checklist and the plan.
- The old explorer pages (evoked-spontaneous.html, evoked-part-*, evoked-learn-*, evoked-lessons.html, literature-figures.html) now redirect to their vispsim pages, so old links still work (tools/vispsim_redirects.py). Their templates are removed from tools/.
- hippsim home simplified to five blocks: Cells (the 3D atlas, with Library and Morphology tools as links on the same card), CA1 neuron, Lab research models, Hippocampal circuit, Other systems.
- vispsim front page: the fifteen cards became three groups of parts (The paper, The mouse data, My research) and three short lists of tools and resources (Learn, Work with the data, Project status).
- vispsim Part 7.9 (new): first result of the V1–hippocampus direction, VISp L2/3 and CA1 in 24 adult mice (Allen Neuropixels functional-connectivity sessions): spike-train spectra, VISp–CA1 coherence and correlations, and Berkes KL per region. Figures in vispsim/figs/visp_ca1_*.png, per-session table vispsim/data/visp_ca1_sessions.csv, report vispsim/results/visp_ca1_adult.md, code vispsim/code/visp_ca1_adult.py. Running vs still (21 mice): running raises CA1 theta in every mouse, but VISp–CA1 coherence stays near zero (figs/visp_ca1_running.png, data/visp_ca1_running.csv).
- vispsim Part 7.10 (new): power-law fits of the VISp and CA1 spike spectra per mouse (the movie steepens the VISp log–log slope, CA1 unchanged), every comparison drawn several ways, and data against the self-consistent model with slow input. Full 13-page report with LaTeX source in vispsim/results/report/; figure code vispsim/code/visp_ca1_views.py; model code vispsim/code/sc_slow_input.py (needs pena_scheme.py from sc_cortex); per-mouse spectra vispsim/data/visp_ca1_spectra_per_mouse.npz, power-law table data/visp_ca1_powerlaw.csv, model curves data/sc_model_spectra.npz and the fit grid data/sc_shape_fit_grid.csv.
- vispsim Part 7.11 (new): who the 24 mice were (age, sex, Cre line), their stimulus history (the movie was familiar from habituation; no task), every movie repeat over the session, equal-length KL comparisons against time-matched baselines, natural vs shuffled movie, and age, sex and genotype tests. Report sections 10–13; code vispsim/code/visp_ca1_time_meta.py; tables in vispsim/data/.
- vispsim Part 7.12 (new): familiar vs novel images in the Allen Visual Behavior Neuropixels dataset, 24 mice with both days (code/vbn_familiar_novel.py, data/vbn_*.csv). Part 7.13 (new): CA1 spontaneous spiking in 93 P4–P12 pups with units (111 recorded) (Pochinok et al. 2024, G-Node GIN) against adult CA1 (code/dev_ca1_p4_p12.py, data/dev_ca1_*). Report sections 14–15.
- vispsim Part 7.14 (new): Berkes KL between spontaneous and evoked tectal activity in 40 larval zebrafish at 4–15 dpf (Avitan et al. 2021, FigShare); code/zebrafish_avitan_kl.py, data/zebrafish_avitan_kl.csv, report section 16.

## 0.18 · 15 Dec 2026
- New look across the app: plain, print-like design for every colour scheme (thin header rule, serif headings, squared corners instead of pills, text labels instead of coloured badges, journal-style tables, list rules instead of cards; the validation table stacks on phones). New Academic colour scheme (white and navy) is the default; Rose, Slate, Sage and High contrast stay under Display, Colours.
- Neurons page: group list and research questions fold away under toggles.
- Spontaneous vs evoked: Learn more opens in a side panel (laptop), a sheet (phone), a pop-up or a full page (setting under the title); results shown as short cards with details on demand; sections fade when closed; speed control on the stimulus animation. Lessons: speed, pause and more controls on every animation.
- tools/export_allen_words.py: exports one Allen Neuropixels session as compact 2 ms words (about 1.5 MB per condition) so the app can analyse it without users downloading raw data. Not yet run on real data.
- Neurons home page search finds cells by area names and abbreviations (visual cortex, V1, VISp, striate, hippocampus, dentate, interneuron, layer 4 and more) and lists every match. Visual cortex cells have their own section (Primary visual cortex, by layer), and an Arrange by menu sorts all neurons by brain area, cell type, layer or region, species, source archive or name; the choice is remembered.
- New page evoked-lessons.html: six mini lessons on the Berkes 2011 methods (array, voltage to spikes, screen, gratings, block noise, binary words), each a picture, then an animated or interactive segment (threshold detection with hits and misses, drifting grating set, noise at 75 Hz, screen geometry, words per channel count), then a note for the re-analysis. Realistic method snippets added to the figures page.
- Closing a section with its dot now brings that section's title to the top of the screen.
- Spontaneous vs evoked page: long sections (estimator, m-test, temporal correlations, stochastic dynamics, Berkes vs self-consistent theory, how the result has held up, re-analysis) show a short version with a Learn more button to a page of their own; closing a section keeps it centred on screen.
- Berkes analysis backend: transitions between words (Fig. 3C-D) with the temporal surrogate (Eq. S3), lifetime, population and activity sparseness (Eqs. S34-S37), the m-test (Eqs. S16-S33) and Spearman age trends in hippsim/analysis/berkes_stats.py, and tools/berkes_group_stats.py to combine recordings. The Allen runner now saves each session's age.
- Population-rate surrogate fixed: swaps now start from two spikes, so they move about three quarters of the spikes (before, under 1 %, which left the surrogate close to the data); vectorized, 750,000 bins x 16 units in under a second.
- Eleven more V1 reconstructions from ModelDB (catalog now 99): a rhesus monkey V1 layer 3 pyramidal cell (Amatrudo et al. 2012, ModelDB 144553) and ten mouse VISp cells from the Allen Cell Types models (layer 2/3 pyramidal ×3, layer 2/3 PV interneuron, layer 4 ×2, layer 5 pyramidal ×2, layer 5 SST interneuron, layer 6a). The NEURON passive check now guards against zero-length sections; this corrected the input resistance of CA1 cell n129 (94 → 173 MΩ) and two Allen cells. The importer reads SWC as well as hoc and can add a subset (--only).
- Spontaneous vs evoked page: a dot at the bottom of each section closes it; sticky section strip on phones; spacing and equation layout tidied; repeated m-test text removed.
- Spontaneous vs evoked page rebuilt as a website: sections grouped by part (theory, experiment, analysis, results, context, your research) with a sticky section list, equations (MathJax, served offline from the app), and new explanatory figures (Bayes prior as average posterior, time scales, binary words, KL terms, Dirichlet prior and posterior, extrapolation, chain rule, MDS, sparseness, m-test models, white vs coloured noise, Fokker–Planck density, mean- vs fluctuation-driven firing). New sections: stochastic neural dynamics and Berkes vs self-consistent theory.
- New page literature-figures.html: every figure of Berkes et al. 2011 and its supplement with reported statistics, links to the originals and the redrawn methods figures, plus the main result of related papers.
- **Spontaneous vs evoked activity** (new page, `evoked-spontaneous.html`, linked from Models): the Berkes et al. 2011
  ferret V1 experiment end to end. An animated screen for each condition (darkness, natural-movie stand-in with a
  link to the trailer used, 5° block noise at 75 Hz, full-field drifting gratings at 9 orientations × 5 periods,
  2 s each) with the display geometry and the interleaved 100 s trials; a 16-channel raster read out as 16-bit
  words in 2 ms bins; how SA and aEA word distributions are compared by KL divergence, with Table S1's animals per
  age and condition; and the m-test (SOM Eqs. S16–S33) with live group sizes, effect, spread ratio, priors,
  marginal likelihoods and a simulated null distribution with its P-value. Spikes, KL values and trial order on the
  page are simulated for illustration.
  Later additions: a timeline of how the result has held up (Fiser 2004 to Trägenap 2025), two exact toy
  demos of Fig. 3 (spatial correlations, 8 channels; temporal transitions and mutual information vs lag,
  4 channels) with factorized and time-shuffled surrogates, and a sources list with checked DOIs.
- **Berkes's estimator in hippsim** (`hippsim/analysis/neuro_kl.py`): a Python 3 port of neuro-kl (Berkes &
  Lisitsyn 2011, GPL v3; original kept unmodified in `vendor/neuro-kl/`) for the entropy and KL divergence of
  binary-word distributions: Dirichlet posterior means and the N, N/2, N/4 extrapolation, factorized and
  time-shuffled surrogates. Tests in `tools/test_neuro_kl.py` (the original tests, seeded, plus a bias check).
  The evoked-spontaneous page runs the same estimator live against exact and plug-in values, and has a
  re-analysis plan for the Allen Neuropixels sessions.
  Also added: `raster_marginals_shuffle` and `spikes2poprate_dict`, the population-rate surrogate of Okun et al.
  (2012), which keeps each unit's rate and the population count in every bin; the page's correlation demo
  compares it with the factorized surrogate. Later page changes: illustrated experiment section, a generated
  natural film with a live spatial power spectrum, and collapsible sections.
- **Berkes pipeline** (`hippsim/analysis/berkes_pipeline.py`): spike times and condition intervals to 2 ms words,
  KL[aEA || SA] and entropy in bits/s, factorized and population-rate surrogates and the movie-vs-itself
  baseline. `tools/run_berkes_allen.py` runs it on an Allen Neuropixels session (AllenSDK). Tests on synthetic
  spikes (`tools/test_berkes_pipeline.py`) record that 16 units need long recordings: about 212 bits/s of bias
  from 2 min per condition and 19 from 10 min, for two samples of one process.
- **A V1 layer 2/3 pyramidal cell** (`v1-l23-park`, Neocortex): the cell type of Berkes et al.'s recordings, from
  mouse V1 (Park et al. 2019, ModelDB 231185; doi:10.1038/s41467-019-13029-0), imported with
  `tools/import_modeldb_morphologies.py` (now handles neocortical cells) with its NEURON passive check
  (R_in 250 MΩ, λ₀ 230 µm). 88 neurons in all; the evoked-spontaneous page links to it.

## 0.17 · 14 Nov 2026
- **Saving runs works everywhere**: on the GitHub Pages site and the installed app (no online store), runs are now
  saved on the device, with every parameter and plot for tool runs (IndexedDB), and appear in Runs where they open
  and download like online runs. Neuron-page runs save their full settings and reopen by rerunning them. Before,
  the Neurons page said “Not saved” and tool pages downloaded a .zip.
- **Compartments page, Watch it**: the voltage of every compartment painted on the same CA1 cell for 1, 2 and
  ~800 compartments, played back in slow motion with a scrubber, a one-θ-cycle view, axes and spike markers;
  live sliders for the 2-compartment coupling g_ac and dendritic g_h; the soma and dendrite traces together.
- **Easier to use**: a three-card summary at the top, a fold-out glossary (θ, γ, burst, compartment, coupling, Iₕ,
  I_NaP / I_M), a section bar that stays on screen, a 3-step “how to use” for the player, speed buttons, live voltage
  read-outs, plain-language slider names with a reset, one model at a time on phones, captions under the figure,
  and each paper as a one-line takeaway with its details folded.
- **The equations behind each picture**: 1-compartment current balance, the Ceballos two-compartment equations and
  the discretized cable equation.

## 0.16 · 13 Nov 2026
- **One, two, or thousands of compartments** (new page): what a compartment is, the same CA1 cell drawn as
  1 compartment (Golomb 2006), 2 compartments (Lowet 2023, Ceballos 2025) and as the reconstruction the Neurons
  page simulates; what each can and cannot show; the three papers in order (question, model and data, findings,
  meaning for place fields, and what hippsim reproduces); the research ladder; which to use.
- **Try it** on the same page: θ + γ input to the soma or the dendrites of a 1-compartment cell, the Ceballos
  2-compartment cell and the research model on a reconstructed CA1 cell, side by side.
- **Place fields**: the cell menu now follows the three papers (Golomb 2006 one-compartment cell, Lowet 2023,
  Ceballos 2025 with and without its Iₕ dendrite, and the reduced AdEx), and a new section runs the same session
  on every cell (`tools/placefield_compare.js`): rates in and out of the field, bursts vs single spikes, spatial
  information of each, and whether Lowet 2023's observations hold in each model.

## 0.15 · 13 Nov 2026
- **hippsim vs NEURON, explained**: the remaining differences come from two geometry conventions that only matter
  together: NEURON's pipeline drops points that repeat their parent (many reconstructions repeat a soma point as
  the first point of every dendrite), and starts soma-attached dendrites at their first point. With both, hippsim
  matches NEURON's input resistance and, in most cells, its spike count; each cell's comparison now includes this
  combined run and R_in for each diagnostic. hippsim's defaults are unchanged.
- Four more questions: recording temperature, NMDA dependence, Aβ-like A-type loss during θ input, and weakened
  inhibition in a network (12 in all).
- **Geometry option** (Hodgkin–Huxley): read the reconstruction as hippsim does (default) or as NEURON does; also a
  *NEURON geometry* preset.
- First-time visitors start Simulate from a question; the choice (question / choose myself) is remembered.

## 0.14 · 5 Nov 2026
- **Start from a question**: eight biological questions (excitability, Iₕ, resonance, back-propagation, distal input,
  Aβ-like A-type loss, bursting, feedforward inhibition). Each picks the neuron and the model, says why, gives the
  wet-lab equivalent and what to expect (with its sources), runs it, explains the result in plain terms, and applies
  the drug in one click to compare. On the Neurons page, in Simulate, and as a Docs page.
- **App menu inside a neuron**: a Menu handle on the bottom bar pulls up Neurons · Runs · Tools · Models · Docs
  (or hover the bottom edge, or press M).
- **How hippsim works**: an intro page, shown once on the first visit and linked from the Neurons page and footer.
- **Docs ↔ app links**: every model and test in the docs opens in the app; the app links back to the model's docs.
- Repository files (YAML, JSON, Markdown, CSV) open inside the app with Back; the installed app offers a Reload when
  a new version is ready (Display → Check for updates).

## 0.13 · 5 Nov 2026
- **Where this comes from**: five rows under every simulation separate what is measured from what is modelled:
  experimental morphology (identity, archive, reconstruction ID, papers, how it was traced, and what hippsim
  estimated or changed), the published model (each mechanism with its original reference, passive values with
  sources, channel distribution across soma, AIS, axon, basal, trunk, obliques and tuft), what was adapted for
  this cell, what is being tested (every value and assumption) and what has been validated. Unknown sources
  are labelled *unspecified*.
- The Migliore option is now **Migliore-derived CA1 channel model**; on any cell other than a CA1 pyramidal
  cell it is flagged as a CA1-derived parameterization that is not validated for that cell type.
- **Show explanations on hover** (Display): models, tests, channels, sliders, branch tools and cell parts
  explain themselves on hover or tap. Cards are short either way; Details holds the full text.
- **hippsim vs NEURON, in detail**: for every cell, the same Hodgkin–Huxley model in both simulators with
  traces at the soma, AIS and two dendritic sites, rest / peak / spikes / latency / threshold / max dV/dt,
  Na⁺ and K⁺ currents, set-up equivalence, membrane area and compartments, passive R_in and τ, where the
  traces diverge, and one-change-at-a-time diagnostics (`tools/compare_engines.py`). Nothing is tuned.
  Finding for CA3 l24b (hippsim 0 spikes, NEURON 1): the soma–dendrite junction convention, not the
  channel equations; documented on the Validation page. hippsim's default is unchanged.

## 0.12 · 5 Nov 2026
- **Tests**: choose the experiment before running. Current step, F–I curve, Iₕ sag and input resistance,
  back-propagating spike (peak vs distance, cell coloured by peak voltage), clustered tuft input, scattered input,
  theta-burst, resonance (ZAP impedance), and θ + γ drive for the research model. Each has its own baseline,
  plot and readout table; manipulated runs are shown next to the baseline values.
- **Everything is manipulable again**, grouped: every channel, where channels are (soma, basal, apical, axon),
  distance gradients, passive properties (R_m, R_a, C_m, rest, spines), temperature, and the test's stimulus.
  All the Neuron lab's presets are back (incl. Aβ-like A-type × 0.5, uniform densities, Na⁺ + K_dr only).
- **Branch tools**: electrode, probe, synapse, local TTX, block A-type, block Iₕ, make passive, cut, applied by
  tapping the cell; listed and removable.
- Saved runs keep the test and the branch marks, and reopen with them.

## 0.11 · 5 Nov 2026
- **Docs** in the menu and the tab bar: overview, quick start, the Simulate panel, models, equations and numerics,
  validation, cells and data, saved runs and scripts, tools, sharing and accounts, developers, citing, limitations,
  release notes. Searchable; equations render offline in the installed app.
- The Models page of the docs is generated from the code the Simulate panel runs (`site/hs-models.js`): every
  parameter's baseline and range, every manipulation and its source.
- Simulate panel: *How this model works* links to that model's documentation.

## 0.10 · 5 Nov 2026
- **Simulate is one panel**, beside the 3D cell: choose the scale, the model and the simulator, run the baseline, then
  manipulate it. Nothing opens another page.
  - *Single cell*: Hodgkin–Huxley (runs in hippsim, NEURON or Brian2), Migliore 2005 CA1 channels (the Neuron lab's
    model), and your research model (Golomb I_M + I_NaP on the Migliore dendrites, θ + γ input; CA1 pyramidal cells).
  - *Circuit*: this cell with θ-modulated excitatory synapses on its dendrites and feedforward inhibition at the soma.
  - *Population*: Brunel (2000) E–I network of 5 000 integrate-and-fire neurons, with its four parameter sets.
  - Every model shows its baseline values and sources, offers drug and model manipulations, and draws each run over
    its baseline. The 3D cell shows the voltage of every compartment.
- NEURON and Brian2: every neuron's HH baseline was run in both (`tools/engine_check.py`); choosing NEURON or Brian2
  shows that trace next to hippsim's. Scripts carry your settings (current, channels, electrode site; g and ν for the
  network). NEURON and Brian2 scripts drop zero-length points and 0-diameter radii, so every cell runs.
- The Migliore and research models run on the Little Neural Guide engine (`site/hs-ngc.js`, copied at build time).

## 0.9.1 · 5 Nov 2026
- **Simulate starts with the baseline.** Simulate runs the cell's baseline at once and lists its values and sources
  (stimulus, electrode, channel densities, passive properties, references). **Manipulate the baseline** opens the
  controls: TTX, TEA, passive or active dendrites, current, electrode site, channel sliders. Changed values turn red,
  and each run is drawn over the baseline trace with the baseline spike count beside it.
- Everything from the 3D view still works while simulating: compartment toggles, colour by compartment, distance or
  **voltage** (with a scale), hover for the voltage at any branch, Details alongside on large screens, screenshot,
  and Video (it records the run playing while the cell turns).

## 0.9 · 5 Nov 2026
- **Neurons is the home page.** Pick a cell and it opens full screen in 3D.
- **Simulate in place**: press Simulate and a panel opens beside the cell. Set the current, press Run, and the voltage
  trace appears while the voltage plays across the dendrites. Tap a branch to move the electrode there. Channels,
  Save run and NEURON / Brian2 scripts are in the same panel. The in-browser engine is new (`hs-cable.js`); it gives
  the same spike counts as NEURON on the test cells.
- Saved atlas runs reopen from Runs into the same cell, current and electrode.
- Less on screen: the menu is now Neurons · Runs · Tools · Models; guided steps and step locks are removed;
  Web / Phone moved into Display.

## 0.8 · 5 Nov 2026
- **Guided steps** (on by default; Display → Guided steps). Every tool walks you through Baseline → Run → Change →
  Save with one specific instruction at a time, docked at the bottom of the screen. Later steps stay locked: the
  simulation is locked until you confirm the baseline, controls until you have run it once, Save until you have
  changed one thing and run again. The tool's own run button is named and highlighted. After saving: open Runs,
  reset and try another change, or go to the next tool.
- **Atlas** follows the same pattern: 1 choose a neuron → 2 look at it (rotate, name a branch, open Details) →
  3 what to simulate → 4 how to run it (browser, NEURON or Brian2). Each step unlocks the next.

## 0.7 · 5 Nov 2026
- **Neuron atlas** (`atlas.html`): only neurons, grouped by region, with type-ahead search. Pick one and it opens
  full screen in 3D: rotate, zoom, hover or tap a branch for its compartment, path distance, diameter and
  approximate layer; turn soma, basal, apical trunk, obliques, tuft and axon on and off; colour by distance.
- Details sidebar: lengths and diameters per compartment, branch density, Sholl profile, passive NEURON check.
- Screenshot (PNG, 1920×1080) and an 8-second rotation video, both labelled with the cell and its source.
- **Simulate my neuron**: single cell, dendritic signals, circuit or population, in the browser or as a ready
  NEURON / Brian2 script with the cell's SWC (scripts tested: NEURON and Brian2 agree, 16–23 spikes per 0.5 nA step).

## 0.6 · 5 Nov 2026
- **Cells & data** rebuilt as a cell explorer: tag filters with counts, a page per cell (measurements,
  passive NEURON check, citation, simulate / 3D / SWC), similar cells.
- Colour palettes: Rose, Slate, Sage and High contrast (colour-blind-safe cell colours); each works light or dark.
- Citations: all 80 DOIs checked against Crossref / OpenAlex. Fixed a wrong DOI (Eyal et al. 2016 cell) and three
  preprints now published (Winnubst 2019, Peng 2021, Takemura 2024); added DOIs for Hu 2002 and Wang 2020.
- Six Amaral-archive CA3 cells re-imported without the layer contour lines drawn in their files.
- About page (how to use, legend, citing, data sources); footer with version and how to cite on every page.
- Storage adapter so the app can run with Google sign-in on its own host (`docs/ACCOUNTS.md`).

## 0.5 · 4 Nov 2026
- 27 published hippocampal reconstructions from ModelDB (4 CA1, 16 CA3, 7 dentate granule cells), each with a
  passive NEURON check.
- Browser engine: distal apical K_dr now applied; spike counts match NEURON below depolarization block.
- Tool tabs have real addresses; equations render offline; one full-screen button per cell.
- New tests: end-to-end flows and a page audit at web and phone widths.

## Earlier
- Runs saved online with folders, move and delete; Web / Phone switch; installable phone app (offline);
  validation and provenance for every model and cell; RO-Crate run export; literature perturbation presets.
