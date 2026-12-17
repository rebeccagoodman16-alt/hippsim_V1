/* hs-launcher.js: hippsim's start screen and segment homes. Copied to app/ by tools/build_app.py.

   Screens (all on index.html):
     #segments  start screen: one block per segment (shown on a fresh open: new tab or cold start of the app)
     #home      hippsim home: Neurons, Cells & data and the tool workspaces
     #lessons   lessons and explainers from every segment
   The "hippsim" name in every page's top bar opens #home.

   To add a segment or a block, add an entry to SCREENS below: a block either opens a page (href)
   or another screen (screen). Nothing else needs to change. */
(() => {
  const KEY = 'hsLaunched';
  const I = {   // small line icons, 48 x 48
    neuron: '<path d="M12 40c6-2 9-7 11-13M23 27c3-6 10-9 17-8M23 27c-1-7 1-14 6-19M23 27c-5 1-11-1-15-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="23" cy="27" r="4.5" fill="currentColor"/>',
    eye: '<path d="M4 24c6-9 13-13 20-13s14 4 20 13c-6 9-13 13-20 13S10 33 4 24z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="24" cy="24" r="6" fill="currentColor"/>',
    book: '<path d="M6 10c7-2 13-1 18 3 5-4 11-5 18-3v28c-7-2-13-1-18 3-5-4-11-5-18-3z M24 13v28" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
    atlas: '<circle cx="24" cy="24" r="17" fill="none" stroke="currentColor" stroke-width="2"/><path d="M7 24h34M24 7c-6 6-6 28 0 34M24 7c6 6 6 28 0 34" fill="none" stroke="currentColor" stroke-width="1.6"/>',
    data: '<ellipse cx="24" cy="11" rx="15" ry="5" fill="none" stroke="currentColor" stroke-width="2"/><path d="M9 11v26c0 2.8 6.7 5 15 5s15-2.2 15-5V11M9 24c0 2.8 6.7 5 15 5s15-2.2 15-5" fill="none" stroke="currentColor" stroke-width="2"/>',
    morph: '<path d="M24 42V26M24 26l-10-12M24 26l11-10M14 14l-5-6M14 14l2-8M35 16l6-4M35 16l1-9M24 34l-8 4M24 34l9 3" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="24" cy="26" r="3.5" fill="currentColor"/>',
    trace: '<path d="M4 30h8l3-18 4 30 4-24 3 12h18" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
    ladder: '<path d="M14 6v36M34 6v36M14 13h20M14 22h20M14 31h20M14 40h20" fill="none" stroke="currentColor" stroke-width="2"/>',
    circuit: '<circle cx="9" cy="24" r="4" fill="currentColor"/><circle cx="24" cy="12" r="4" fill="currentColor"/><circle cx="24" cy="36" r="4" fill="currentColor"/><circle cx="39" cy="24" r="4" fill="currentColor"/><path d="M12 22l9-8M12 26l9 8M27 14l9 8M27 34l9-8" fill="none" stroke="currentColor" stroke-width="2"/>',
    other: '<path d="M6 34c5 0 6-18 11-18s5 18 11 18 6-18 11-18M6 40h36" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/>',
    layers: '<path d="M24 6l18 9-18 9-18-9z M6 24l18 9 18-9 M6 33l18 9 18-9" fill="none" stroke="currentColor" stroke-width="2" stroke-linejoin="round"/>',
    words: '<rect x="6" y="10" width="36" height="28" fill="none" stroke="currentColor" stroke-width="2"/><path d="M12 18h4M20 18h4M28 18h2M12 25h2M18 25h4M26 25h4M12 32h6M22 32h2" stroke="currentColor" stroke-width="3"/>'
  };

  const SCREENS = {
    segments: {
      title: 'hippsim', lede: 'A lab simulator for cellular and systems neuroscience. Choose where to start.',
      blocks: [
        { icon: 'neuron', name: 'hippsim', sub: 'Neurons and circuits', screen: 'home',
          text: 'Real reconstructed neurons in 3D, spike propagation, published and lab models, baselines, perturbations and saved runs.' },
        { icon: 'eye', name: 'vispsim', sub: 'Visual cortex: spontaneous vs evoked', href: 'vispsim/index.html',
          text: 'Berkes et al. 2011 in seven parts, the mouse Neuropixels re-analysis, spike-train spectra for the self-consistent model, and V1 with the hippocampus across development.' },
        { icon: 'book', name: 'Lessons', sub: 'Explainers and mini lessons', screen: 'lessons',
          text: 'Short, illustrated lessons from every segment: how hippsim works, compartments, and the Berkes methods.' }
      ],
      links: [['Runs', 'runs.html'], ['Models', 'models.html'], ['Docs', 'docs.html']]
    },
    home: {
      title: 'hippsim', lede: 'Neurons and circuits. Start from a cell, or from a model.', back: true,
      blocks: [
        { icon: 'atlas', name: 'Cells', sub: 'Atlas, library and morphology tools', close: true,
          text: 'Every reconstructed cell in 3D, searchable by area, type and layer, with its sources, measurements, signals and channels.',
          more: [['Library', 'library.html'], ['Morphology tools', 'sim-studio.html']] },
        { icon: 'trace', name: 'CA1 neuron', sub: 'Published models', href: 'sim-ca1-neuron.html',
          text: 'Published CA1 models: dendritic resonance, back-propagating spikes, AIS inhibition, bursting.' },
        { icon: 'ladder', name: 'Lab research models', sub: 'Our models', href: 'sim-lab-models.html',
          text: 'The model ladder, resonance and spiking analyses, full morphology, the PYR / PV / OLM circuit and place fields.' },
        { icon: 'circuit', name: 'Hippocampal circuit', sub: 'Networks', href: 'sim-circuit.html',
          text: 'Signal flow EC → DG → CA3 → CA1, in a reduced network and with real cells connected.' },
        { icon: 'other', name: 'Other systems', sub: 'Beyond the hippocampus', href: 'sim-other-systems.html',
          text: 'The action potential, a reflex arc, muscle and the fly escape circuit.' }
      ],
      links: [['All tools', 'simulator.html'], ['Runs', 'runs.html'], ['Models', 'models.html'], ['Docs', 'docs.html'], ['About', 'about.html']]
    },
    lessons: {
      title: 'Lessons', lede: 'Explainers and mini lessons from every segment.', back: true,
      blocks: [
        { icon: 'neuron', name: 'How hippsim works', sub: 'hippsim', href: 'welcome.html',
          text: 'Pick a neuron, run a baseline, change anything and compare; where every number comes from.' },
        { icon: 'layers', name: '1, 2 or thousands of compartments?', sub: 'hippsim', href: 'compartments.html',
          text: 'Golomb, Lowet and Ceballos reduced models against full reconstructions: what each level of detail buys.' },
        { icon: 'words', name: 'Berkes methods in six mini lessons', sub: 'vispsim', href: 'vispsim/lessons.html',
          text: 'The array, voltage to spikes, the screen, gratings, block noise and binary words.' }
      ],
      links: [['hippsim home', '#home'], ['vispsim', 'vispsim/index.html']]
    }
  };

  const mark = () => { try { sessionStorage.setItem(KEY, '1'); } catch (_) {} };
  let seen = false;
  try { seen = sessionStorage.getItem(KEY) === '1'; } catch (_) {}
  const hashScreen = () => { const h = location.hash.slice(1); return SCREENS[h] ? h : null; };
  let first = hashScreen() || (!seen && !location.hash && !location.search ? 'segments' : null);
  if (!first) mark();                                   // deep links and later visits go straight to the page

  const css = document.createElement('style');
  css.textContent = `
#hsl{position:fixed;inset:0;z-index:1000;overflow:auto;background:var(--bg,#fff);color:var(--ink,#1b1616);
 padding:max(28px,env(safe-area-inset-top)) max(20px,env(safe-area-inset-right)) max(28px,env(safe-area-inset-bottom)) max(20px,env(safe-area-inset-left));
 display:flex;flex-direction:column;transition:opacity .25s}
#hsl.out{opacity:0;pointer-events:none}
#hsl .in{width:100%;max-width:1080px;margin:auto}
#hsl .bk{display:inline-block;margin-bottom:14px;font-size:14px;color:var(--muted,#75665f);text-decoration:none}
#hsl .bk:hover{color:var(--accent,#a62961)}
#hsl h1{font:800 clamp(44px,9vw,84px)/1 var(--f-display,Georgia,serif);letter-spacing:-.02em;margin:0;border-bottom:2px solid var(--ink,#1b1616);padding-bottom:14px}
#hsl .lede{margin:12px 0 28px;color:var(--muted,#75665f);font-size:16px;max-width:62ch}
#hsl .gh{font:700 13px/1.2 var(--f-body,system-ui,sans-serif);text-transform:none;color:var(--muted,#75665f);margin:26px 0 10px;padding-bottom:6px;border-bottom:1px solid var(--line,#cdb8ad)}
#hsl .lede+.gh{margin-top:4px}
#hsl .grid{display:grid;grid-template-columns:repeat(auto-fill,minmax(min(100%,300px),1fr));gap:16px}
#hsl .seg{box-sizing:border-box;cursor:pointer;display:grid;grid-template-columns:52px minmax(0,1fr);gap:16px;align-items:start;text-align:left;font:inherit;color:inherit;text-decoration:none;
 border:1px solid var(--line,#cdb8ad);border-top:4px solid var(--accent,#a62961);background:var(--surface,var(--bg,#fff));padding:20px 20px 22px;min-height:150px;width:100%}
#hsl .seg:hover{border-color:var(--accent,#a62961)}
#hsl .seg:focus-visible{outline:3px solid var(--accent,#a62961);outline-offset:3px}
#hsl .seg svg{width:48px;height:48px;color:var(--accent,#a62961)}
#hsl .seg b{display:block;font:700 24px/1.1 var(--f-display,Georgia,serif)}
#hsl .seg i{display:block;font-style:normal;font-weight:600;margin:4px 0 8px;font-size:14px;color:var(--muted,#75665f)}
#hsl .seg span{display:block;color:var(--muted,#75665f);font-size:14.5px;line-height:1.45}
#hsl .seg em{display:block;font-style:normal;margin-top:12px;color:var(--accent,#a62961);font-weight:600;font-size:14px}
#hsl .seg.card{cursor:default}
#hsl .more{display:flex;flex-wrap:wrap;gap:6px 16px;margin:12px 0 0;font-size:14px}
#hsl .more a,#hsl .more button{white-space:nowrap;font:600 14px var(--f-body,system-ui,sans-serif);color:var(--accent,#a62961);background:none;border:0;padding:0;cursor:pointer;text-decoration:none}
#hsl .more a:not(.go){color:var(--ink,#1b1616);text-decoration:underline;text-underline-offset:2px;font-weight:400}
#hsl .foot{display:flex;flex-wrap:wrap;gap:8px 22px;margin-top:30px;padding-top:12px;border-top:1px solid var(--line,#cdb8ad);font-size:14px}
#hsl .foot a{color:var(--ink,#1b1616)}#hsl .foot span{color:var(--muted,#75665f);margin-left:auto}
@media (prefers-reduced-motion:reduce){#hsl{transition:none}}`;

  let el = null;
  const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));

  function groups(blocks, block) {                     // consecutive blocks under one optional group heading
    let html = '', open = false;
    blocks.forEach((b, k) => {
      if (b.group || !open) { if (open) html += '</div>'; html += (b.group ? `<h2 class="gh">${esc(b.group)}</h2>` : '') + '<div class="grid">'; open = true; }
      html += block(b, k);
    });
    return html + (open ? '</div>' : '');
  }

  function render(id) {
    const S = SCREENS[id];
    const ver = (window.HS_APP && HS_APP.version) ? 'version ' + HS_APP.version : '';
    const block = (b, k) => {
      const inner = `<svg viewBox="0 0 48 48" aria-hidden="true">${I[b.icon] || ''}</svg><div><b>${esc(b.name)}</b><i>${esc(b.sub)}</i><span>${esc(b.text)}</span><em>Open ${esc(b.name)} →</em></div>`;
      if (b.more) {                                     // a card with one main action and extra links
        const main = b.href ? `<a class="go" href="${b.href}">Open ${esc(b.name)} →</a>` : `<button class="go" type="button" data-k="${k}">Open ${esc(b.name)} →</button>`;
        return `<div class="seg card"><svg viewBox="0 0 48 48" aria-hidden="true">${I[b.icon] || ''}</svg><div><b>${esc(b.name)}</b><i>${esc(b.sub)}</i><span>${esc(b.text)}</span>`
          + `<p class="more">${main}${b.more.map(([t, h]) => `<a href="${h}">${esc(t)}</a>`).join('')}</p></div></div>`;
      }
      return b.href ? `<a class="seg" href="${b.href}">${inner}</a>` : `<button class="seg" type="button" data-k="${k}">${inner}</button>`;
    };
    el.innerHTML = `<div class="in">${S.back ? '<a class="bk" href="#segments">← All segments</a>' : ''}<h1 id="hslt">${esc(S.title)}</h1>
<p class="lede">${esc(S.lede)}</p>${groups(S.blocks, block)}
<nav class="foot" aria-label="More">${S.links.map(([t, h]) => `<a href="${h}">${esc(t)}</a>`).join('')}<span>${ver}</span></nav></div>`;
    el.querySelectorAll('button.seg, button.go').forEach(btn => btn.addEventListener('click', () => {
      const b = S.blocks[+btn.dataset.k];
      if (b.screen) go(b.screen); else if (b.close) close();
    }));
    el.querySelectorAll('a').forEach(a => a.addEventListener('click', mark));
    el.scrollTop = 0;
    (el.querySelector('a.seg, button.seg, .go') || el).focus({ preventScroll: true });
  }

  function go(id) {                                     // open a screen (and keep it in the address, so Back works)
    if (location.hash !== '#' + id) history.pushState(null, '', '#' + id);
    show(id);
  }
  function show(id) {
    if (!css.isConnected) document.head.appendChild(css);
    if (!el) {
      el = document.createElement('div');
      el.id = 'hsl'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-labelledby', 'hslt');
      document.body.appendChild(el);
    }
    el.classList.remove('out');
    document.documentElement.style.overflow = 'hidden';
    render(id);
  }
  function close() {
    mark();
    if (!el) return;
    const old = el; el = null;
    old.classList.add('out'); document.documentElement.style.overflow = '';
    if (hashScreen()) history.replaceState(null, '', location.pathname);
    setTimeout(() => old.remove(), 260);
  }

  addEventListener('hashchange', () => { const h = hashScreen(); if (h) show(h); else if (el) close(); });
  addEventListener('popstate', () => { const h = hashScreen(); if (h) show(h); else if (el) close(); });
  addEventListener('keydown', e => { if (e.key === 'Escape' && el) close(); });
  if (first) {
    if (!hashScreen()) history.replaceState(null, '', '#' + first);   // so Back from a deeper screen returns here
    if (document.body) show(first); else addEventListener('DOMContentLoaded', () => show(first));
  }
})();
