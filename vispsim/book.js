/* Book order: every page and section of the explorer in reading order.
   Each page ends with Previous / Next, so flipping forward reaches every page. */
(() => {
  const ORDER = [["index.html", "Overview: Berkes et al. 2011"], ["part-1.html", "Part 1: The idea and the experiment"], ["part-1.html#theory", "1.1 Bayesian framework: spontaneous activity as the prior"], ["part-1.html#animals", "1.2 Animals and ages"], ["part-1.html#setup", "1.3 Set-up: a head-fixed ferret, a screen and 16 electrodes"], ["part-1.html#stim", "1.4 Stimuli: four conditions in interleaved 100 s trials"], ["part-1.html#signal", "1.5 Signal processing: from voltage to spikes"], ["part-1.html#binwords", "1.6 Binary words: one 16-bit pattern every 2 ms"], ["part-2.html", "Part 2: Analysis: comparing the distributions"], ["part-2.html#kl", "2.1 KL divergence and entropy"], ["part-2.html#estimator", "2.2 Estimating from samples: Dirichlet prior and extrapolation"], ["part-2.html#spatial", "2.3 Spatial correlations: the factorized surrogate"], ["part-2.html#temporal", "2.4 Temporal correlations: transitions between words"], ["part-2.html#mds", "2.5 Multidimensional scaling (Fig. 4B)"], ["part-2.html#sparse", "2.6 Sparseness"], ["part-2.html#test", "2.7 Group test: the m-test"], ["part-3.html", "Part 3: Results and how they held up"], ["part-3.html#results", "3.1 Results figure by figure"], ["part-3.html#debate", "3.2 How the result has held up"], ["part-3.html#refs", "3.3 Sources"], ["part-4.html", "Part 4: Neuropixels: the probe behind the mouse data"], ["part-4.html#np-probe", "4.1 What a Neuropixels probe is"], ["part-4.html#np-allen", "4.2 How the Allen Institute used it"], ["part-4.html#np-stim", "4.3 Session types and stimuli"], ["part-4.html#np-sort", "4.4 From voltage to units"], ["part-4.html#np-depth", "4.5 Depth, area and layer"], ["part-4.html#np-berkes", "4.6 Neuropixels vs the Berkes array"], ["part-4.html#np-use", "4.7 How we use it"], ["part-5.html", "Part 5: Data access: where the spikes are and how to get them"], ["part-5.html#dx-where", "5.1 Where the spike recordings live"], ["part-5.html#dx-2p", "5.2 Allen Visual Coding – 2P: calcium imaging, not spikes"], ["part-5.html#dx-how", "5.3 Three ways to get the spikes"], ["part-5.html#dx-nb", "5.4 Standalone notebook: extract and analyze"], ["part-5.html#dx-run", "5.5 First run of the notebook: 4 mice"], ["part-5.html#dx-dandi", "5.6 DANDI: what's there and how to use it"], ["part-5.html#dx-next", "5.7 Next steps"], ["part-6.html", "Part 6: My research: spike-train statistics and models"], ["part-6.html#guide", "6.0 How to read the results: mouse vs ferret"], ["part-6.html#sp-data", "6.1 Data and provenance: 42 adult mice, 650 L2/3 V1 units"], ["part-6.html#sp-methods", "6.2 Methods: from spike times to spectra"], ["part-6.html#sp-results", "6.3 Spontaneous vs evoked spectra"], ["part-6.html#sp-running", "6.4 Control: running vs still"], ["part-6.html#sp-sc", "6.5 Self-consistent statistics: spectra, autocorrelation, Fano factor, τc"], ["part-6.html#reanalysis", "6.6 Next steps: the Berkes pipeline on mouse data, then the self-consistent model"], ["part-6.html#dynamics", "6.7 Stochastic neural dynamics"], ["part-6.html#layercheck", "6.8 Layer check: LFP, CSD and which units are L2/3"], ["part-7.html", "Part 7: Next direction: V1 and hippocampus"], ["part-7.html#vh-q", "7.1 The question: does V1 learn where the animal is?"], ["part-7.html#vh-dev", "7.2 Development, lined up by milestone"], ["part-7.html#vh-spec", "7.3 What the spike spectra should show"], ["part-7.html#vh-adult", "7.4 Adult evidence: V1 and hippocampus together"], ["part-7.html#vh-devlit", "7.5 Developmental evidence, one region at a time"], ["part-7.html#vh-data", "7.6 Data checklist"], ["part-7.html#vh-plan", "7.7 Questions and plan"], ["part-7.html#vh-read", "7.8 Reading list: method and data"], ["part-7.html#vh-adult-result", "7.9 First result: VISp L2/3 and CA1 in 24 adult mice"], ["part-7.html#vh-powerlaw", "7.10 Power laws, every view, and the self-consistent model"], ["part-7.html#vh-drift", "7.11 The mice, stimulus history and drift over the session"], ["part-7.html#vh-vbn", "7.12 Familiar vs novel images (Visual Behavior Neuropixels)"], ["part-7.html#vh-dev-ca1", "7.13 Young rodents: CA1 from P4 to P12"], ["part-7.html#vh-fish", "7.14 Development with both conditions: zebrafish tectum, 4–15 dpf"], ["age-alignment.html", "Methods: Aligning ages across species"], ["age-alignment.html#a-why", "M.1 Why milestones, not days"], ["age-alignment.html#a-timeline", "M.2 Cross-species developmental timeline"], ["age-alignment.html#a-groups", "M.3 Matching the Berkes age groups"], ["age-alignment.html#a-evidence", "M.4 Evidence for each milestone"], ["age-alignment.html#a-search", "M.5 What this means for the dataset search"], ["age-alignment.html#a-refs", "M.6 Literature"], ["notebook.html", "Live notebook"], ["sources.html", "Literature and data checked"], ["limitations.html", "Current limitations"], ["nextstep.html", "Next step: adult endpoint now, one stage next"], ["lessons.html", "Methods in six mini lessons"], ["figures.html", "Figures from the literature"]];
  let embedded = false;
  try { embedded = window.parent !== window && !!window.parent.document.querySelector('.layout'); } catch (_) {}
  if (embedded) return;
  const css = document.createElement('style');
  css.textContent = `
.pnav{display:none!important}
.booknav{display:grid;grid-template-columns:minmax(0,1fr) auto minmax(0,1fr);gap:12px;align-items:stretch;margin:40px 0 24px;padding-top:16px;border-top:2px solid var(--ink,#111);font-size:14px}
.booknav a.pg{display:block;border:1px solid var(--line,#ddd);border-radius:6px;padding:12px 14px;color:inherit;text-decoration:none;min-height:64px}
.booknav a.pg:hover{border-color:var(--a,#D63C8A)}.booknav a.pg:hover b{color:var(--a,#D63C8A)}
.booknav small{display:block;color:var(--mute,#666);font-size:12.5px;margin-bottom:2px}.booknav b{font-size:15px;line-height:1.25}
.booknav .nx{text-align:right}
.booknav .mid{display:flex;flex-direction:column;align-items:center;justify-content:center;gap:4px;color:var(--mute,#666);font-size:12.5px;white-space:nowrap}
.booknav .mid a{color:var(--a,#D63C8A)}
.booknav .bar{width:120px;height:4px;border-radius:2px;background:var(--line,#ddd);overflow:hidden}.booknav .bar i{display:block;height:100%;background:#D63C8A}
@media(max-width:640px){.booknav{grid-template-columns:1fr 1fr}.booknav .mid{grid-column:1/-1;order:-1}}`;
  document.head.appendChild(css);
  const page = () => location.pathname.split('/').pop() || 'index.html';
  function cur() {
    const p = page(), h = location.hash;
    let i = ORDER.findIndex(([k]) => k === p + h);
    if (i < 0) i = ORDER.findIndex(([k]) => k === p);
    return i;
  }
  const nav = document.createElement('nav'); nav.className = 'booknav'; nav.setAttribute('aria-label', 'Previous and next page');
  function render() {
    const i = cur(); nav.remove(); if (i < 0) return;
    nav.replaceChildren();
    const mk = (j, cls, lab) => {
      if (j < 0 || j >= ORDER.length) return document.createElement('span');
      const a = document.createElement('a'); a.className = 'pg ' + cls; a.href = ORDER[j][0];
      const sm = document.createElement('small'); sm.textContent = lab; const b = document.createElement('b'); b.textContent = ORDER[j][1];
      a.append(sm, b); return a;
    };
    const mid = document.createElement('div'); mid.className = 'mid';
    const t = document.createElement('span'); t.textContent = `Page ${i + 1} of ${ORDER.length}`;
    const bar = document.createElement('div'); bar.className = 'bar'; const fill = document.createElement('i'); fill.style.width = ((i + 1) / ORDER.length * 100) + '%'; bar.append(fill);
    const c = document.createElement('a'); c.href = 'index.html#contents'; c.textContent = 'Contents'; c.addEventListener('click', e => { const tb = document.querySelector('.sitehead .tocbtn'); if (tb) { e.preventDefault(); e.stopPropagation(); tb.click(); scrollTo(0, 0); } });
    mid.append(t, bar, c);
    nav.append(mk(i - 1, '', '← Previous'), mid, mk(i + 1, 'nx', 'Next →'));
    const host = document.querySelector('section.s.on') || document.querySelector('.content') || document.querySelector('main') || document.body;
    const pn = host.querySelector(':scope > nav.pnav'); 
    host.append(nav);
    const sp = document.querySelector('section.s.on .secpos'); if (sp) sp.textContent += ` · page ${i + 1} of ${ORDER.length}`;
  }

  /* ---------- site header and footer ---------- */
  const groups = []; let g = null;
  ORDER.forEach(([k, t], j) => {
    if (!k.includes('#') && (k.startsWith('part-') || k.startsWith('neuropixels') || k.startsWith('results-guide') || k.startsWith('age-alignment'))) { g = { k, t, j, subs: [] }; groups.push(g); }
    else if (k.includes('#')) g.subs.push({ k, t, j });
    else { groups.push({ k, t, j, subs: [] }); g = null; }
  });
  const hcss = document.createElement('style');
  hcss.textContent = `
.sitehead{position:sticky;top:0;z-index:40;display:flex;align-items:center;gap:12px;height:52px;padding:0 max(3vw,16px);background:var(--bg,#fff);border-bottom:1px solid var(--line,#ddd);font-size:14px}
.sitehead .shhome{font-weight:700;color:var(--ink,#111);text-decoration:none;white-space:nowrap}
.sitehead .crumbs{flex:1;min-width:0;color:var(--mute,#666);white-space:nowrap;overflow:hidden;text-overflow:ellipsis}
.sitehead .crumbs a{color:inherit;text-decoration:none}.sitehead .crumbs a:hover{color:var(--a,#D63C8A)}
.sitehead button,.sitehead .arr{font:inherit;font-size:14px;height:36px;min-width:36px;padding:0 12px;border:1px solid var(--line,#ddd);border-radius:6px;background:var(--bg,#fff);color:var(--ink,#111);cursor:pointer;display:inline-flex;align-items:center;justify-content:center;text-decoration:none}
.sitehead .arr{padding:0}.sitehead .arr[aria-disabled=true]{opacity:.35;pointer-events:none}
.sitehead button[aria-expanded=true],.sitehead button:hover,.sitehead .arr:hover{border-color:var(--a,#D63C8A);color:var(--a,#D63C8A)}
.tocpanel{position:fixed;top:56px;right:max(3vw,16px);z-index:41;width:min(460px,calc(100vw - 24px));max-height:calc(100vh - 72px);overflow:auto;background:var(--bg,#fff);border:1px solid var(--line,#ddd);border-radius:10px;box-shadow:0 14px 36px rgba(0,0,0,.18);padding:14px 16px}
.tocpanel[hidden]{display:none}
.tocpanel ol,.sitefoot ol{list-style:none;margin:0;padding:0}
.tocpanel>ol>li{margin:0 0 10px}.tocpanel a{color:inherit;text-decoration:none}.tocpanel a:hover{color:var(--a,#D63C8A)}
.tocpanel>ol>li>a{font-weight:700}.tocpanel li ol{padding-left:14px;margin-top:3px;font-size:13.5px}.tocpanel li ol li{margin:2px 0}
.tocpanel a.here{color:var(--a,#D63C8A);font-weight:700}.tocpanel a.here::before{content:"▸ "}
.sitefoot{margin-top:40px;padding:28px max(3vw,16px) 36px;border-top:2px solid var(--ink,#111);background:var(--panel,rgba(0,0,0,.03));font-size:13.5px}
.sitefoot .cols{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,200px),1fr));gap:18px 28px;max-width:1340px;margin:0 auto}
.sitefoot h4{margin:0 0 6px;font-size:14px}.sitefoot h4 a{color:inherit;text-decoration:none}.sitefoot li{margin:2px 0}
.sitefoot li a{color:var(--mute,#555);text-decoration:none}.sitefoot a:hover{color:var(--a,#D63C8A)}
.sitefoot .fparts{max-width:1340px;margin:0 auto 10px}.sitefoot .fparts ol{display:flex;flex-wrap:wrap;gap:6px 18px}.sitefoot .fparts li{margin:0}.sitefoot .fparts b{color:var(--ink,#111)}
.sitefoot .fine{max-width:1340px;margin:22px auto 0;padding-top:12px;border-top:1px solid var(--line,#ddd);color:var(--mute,#666)}
.sitefoot .fine a{color:var(--a,#D63C8A)}
html{scroll-padding-top:70px}
.sidenav{top:60px!important;max-height:calc(100vh - 70px)!important}
.homebar{display:none!important}
.phead>.crumb{display:none}
@media(max-width:640px){.sitehead .shhome{display:none}}`;
  document.head.appendChild(hcss);
  const esc = s => s.replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
  const head = document.createElement('header'); head.className = 'sitehead';
  head.innerHTML = `<a class="shhome" href="../index.html#segments">hippsim</a> <span aria-hidden="true">/</span> <a class="shhome" href="index.html">vispsim</a><span class="crumbs"></span>
<a class="arr prev" href="#" aria-label="Previous page">‹</a><a class="arr next" href="#" aria-label="Next page">›</a>
<button type="button" class="tocbtn" aria-expanded="false" aria-controls="tocpanel">Contents</button>`;
  const panel = document.createElement('div'); panel.className = 'tocpanel'; panel.id = 'tocpanel'; panel.hidden = true;
  panel.innerHTML = '<ol>' + groups.map(x => `<li><a data-j="${x.j}" href="${x.k}">${esc(x.t)}</a>` +
    (x.subs.length ? '<ol>' + x.subs.map(s => `<li><a data-j="${s.j}" href="${s.k}">${esc(s.t)}</a></li>`).join('') + '</ol>' : '') + '</li>').join('') + '</ol>';
  document.body.prepend(head, panel);
  const foot = document.createElement('footer'); foot.className = 'sitefoot';
  const short = t => t.replace(/^(Part \d+|Methods): /, '').replace(/:.*$/, '');
  foot.innerHTML = '<div class="fparts"><h4>Chapters</h4><ol>' + groups.filter(x => x.subs.length).map(x => `<li><a href="${x.k}"><b>${esc((x.t.match(/^(Part \d+|Methods)/) || [''])[0])}</b> ${esc(short(x.t))}</a></li>`).join('') + '</ol></div>' +
    '<div class="fparts"><h4>Resources</h4><ol>' + groups.filter(x => !x.subs.length).map(x => `<li><a href="${x.k}">${esc(x.t.replace(/:.*$/, ''))}</a></li>`).join('') + '</ol></div>' +
    `<p class="fine">Replication notes for <a href="https://doi.org/10.1126/science.1195870" target="_blank" rel="noopener">Berkes, Orbán, Lengyel &amp; Fiser (2011) <i>Science</i> 331:83–87</a>. Mouse data: Allen Brain Observatory, Visual Coding – Neuropixels (<a href="https://doi.org/10.1038/s41586-020-03171-x" target="_blank" rel="noopener">Siegle et al. 2021</a>). Spike-train statistics after <a href="https://doi.org/10.3389/fncom.2018.00009" target="_blank" rel="noopener">Pena et al. 2018</a>. Full reference list: <a href="sources.html#refs">Sources log</a>. vispsim is a segment of <a href="../index.html#segments">hippsim</a> · <a href="../docs.html#citing">How to cite</a> · <a href="../CHANGELOG.md">Release notes</a>.</p>`;
  document.body.append(foot);
  const btn = head.querySelector('.tocbtn');
  const setOpen = o => { panel.hidden = !o; btn.setAttribute('aria-expanded', String(o)); if (o) { const h = panel.querySelector('a.here'); if (h) panel.scrollTop = h.offsetTop - panel.clientHeight / 2; } };
  btn.addEventListener('click', e => { e.stopPropagation(); setOpen(panel.hidden); });
  document.addEventListener('click', e => { if (!panel.hidden && !panel.contains(e.target) && e.target !== btn) setOpen(false); });
  panel.addEventListener('click', e => { if (e.target.closest('a')) setOpen(false); });
  addEventListener('keydown', e => { if (e.key === 'Escape') setOpen(false); });
  function header() {
    const i = cur(), cr = head.querySelector('.crumbs'); cr.replaceChildren();
    if (i >= 0) {
      const [k, t] = ORDER[i]; const parts = [];
      if (k.includes('#')) { const hub = ORDER.findIndex(([kk]) => kk === k.split('#')[0]); if (hub >= 0) parts.push(hub); }
      parts.push(i);
      parts.forEach((j, n) => { if (n) cr.append(' › '); const a = document.createElement('a'); a.href = ORDER[j][0]; a.textContent = ORDER[j][1]; cr.append(a); });
    }
    const p = head.querySelector('.prev'), nx = head.querySelector('.next');
    [[p, i - 1], [nx, i + 1]].forEach(([el, j]) => { const ok = i >= 0 && j >= 0 && j < ORDER.length; el.setAttribute('aria-disabled', String(!ok)); el.href = ok ? ORDER[j][0] : '#'; el.title = ok ? ORDER[j][1] : ''; });
    panel.querySelectorAll('a').forEach(a => a.classList.toggle('here', +a.dataset.j === i));
  }
  addEventListener('hashchange', header); addEventListener('popstate', header); header();

  addEventListener('hashchange', render); addEventListener('popstate', render);
  if (document.readyState === 'loading') addEventListener('DOMContentLoaded', render); else render();
})();
