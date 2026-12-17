# VISp L2/3 and CA1 in 24 adult mice: spectra, coupling and Berkes KL

Data: Allen Brain Observatory, Visual Coding – Neuropixels, functional-connectivity sessions (Siegle et al. 2021), 24 of 26 sessions (those with at least 16 good VISp and 16 good CA1 units), mice 108–142 days old. Units passed the Allen quality defaults (ISI violations < 0.5, amplitude cutoff < 0.1, presence ratio > 0.9). VISp: L2/3 by the fixed depth band (11–39 % of VISp along the probe), 2–42 units per mouse. CA1: all good units, 72–317 per mouse. Spontaneous = gray-screen blocks of 30 s or more (about 39 min); movie = natural movie 1, more repeats (30 min).

## Results

![Spike-train spectra](../figs/visp_ca1_spectra.png)

Spectra. With the movie, VISp L2/3 units gained slow power: median 1–4 Hz power/rate 1.49 spontaneous vs 1.69 movie (n = 24, Wilcoxon p = 0.0048), and lost a little 6–10 Hz power (theta index 0.911 vs 0.864, p = 0.0018). Restricted to still windows the slow-power rise holds (1.485 vs 1.634, p = 0.048, n = 23). CA1 units show a 6–10 Hz peak in both conditions (theta index 1.103 vs 1.116, p = 0.039; 1.050 vs 1.056 still, p = 0.23); their 1–4 Hz power did not change (1.465 vs 1.410, p = 0.51).

![VISp–CA1 coupling](../figs/visp_ca1_coupling.png)

Coupling. Coherence between summed VISp L2/3 and summed CA1 spike trains stayed under 0.012 at every frequency from 1 to 50 Hz (peak 0.0077 spontaneous, 0.0112 movie, both at 1 Hz), and 6–10 Hz coherence was 0.0006 in both conditions. Mean 50 ms pairwise correlations were 0.054 / 0.048 within VISp and 0.027 / 0.029 within CA1 (spontaneous / movie), but 0.0015 / 0.0056 between regions; the small between-region rise with the movie is consistent across mice (p = 1.2e-06).

![Berkes KL per region](../figs/visp_ca1_kl.png)

Berkes KL (8 most active units, 2 ms words). In VISp L2/3 the movie differs from spontaneous activity more than spontaneous activity differs from itself: median 13.38 vs 5.54 bits/s, movie above baseline in 16 of 21 mice (p = 0.011). In CA1 the opposite: the two halves of the spontaneous period differ more (15.35 bits/s) than the movie does from spontaneous (4.62 bits/s; movie above baseline in 5 of 24 mice, p = 0.002), so CA1 activity drifts over the session and barely reflects the movie.

All values per session, region and condition are in `../data/visp_ca1_sessions.csv`.

## Running vs still

![Running vs still](../figs/visp_ca1_running.png)

Splitting the same 2 s windows by wheel speed (still < 2 cm/s, running > 5 cm/s; 21 mice with at least 60 windows of each): running raised the CA1 theta index in every mouse (median 1.05 to 1.25, p = 9.5e-07). VISp–CA1 6–10 Hz coherence stayed near zero (0.0005 to 0.0008, p = 0.089), and between-region pairwise r fell (0.0035 to 0.0008, p = 0.009). Per-mouse values: `../data/visp_ca1_running.csv`.

## What this means for Part 7

In adult mice passively viewing a gray screen or a movie, V1 L2/3 and CA1 are each internally correlated but almost uncoupled at the spike level: no theta coherence, near-zero cross-region correlations. The adult V1–hippocampus link reported during navigation (Saleem 2018; Haggerty & Ji 2015) is therefore not visible in this passive-viewing protocol. Running alone does not bring it out either: CA1 theta switches on with running, but V1 does not follow. A developmental comparison needs a task where visual input predicts position.

## Limits

- Adults only; spontaneous is a gray screen, not darkness.
- VISp L2/3 samples are small (median 17 units per mouse); 3 mice have fewer than 8 L2/3 units and are left out of the VISp KL.
- L2/3 is a fixed depth band; Part 6 found it differs by 3 or more units from a CSD-based rule in most mice.
- CA1 is not split into pyramidal cells and interneurons.
- 11 of 24 mice are Cre/ChR2 lines; only epochs before optotagging are used.
- Coherence uses summed spike trains, not LFP.
- Still windows (mean wheel speed < 2 cm/s, chosen here) were too few in one mouse (786091066), which is left out of the still-only comparisons.
