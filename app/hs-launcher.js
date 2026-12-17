/* hs-launcher.js: the hippsim start screen. Shown on the home page when the app is opened fresh
   (a new tab or a cold start of the installed app), or at index.html#segments. Picking a segment
   either closes the screen (hippsim) or opens that segment. Copied to app/ by tools/build_app.py. */
(() => {
  const KEY = 'hsLaunched';
  const SEGMENTS = [
    { id: 'hippsim', name: 'hippsim', sub: 'Neurons and circuits',
      text: 'Real reconstructed neurons in 3D, spike propagation, published models, baselines, perturbations and saved runs.',
      href: null,
      icon: '<path d="M12 40c6-2 9-7 11-13M23 27c3-6 10-9 17-8M23 27c-1-7 1-14 6-19M23 27c-5 1-11-1-15-5" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"/><circle cx="23" cy="27" r="4.5" fill="currentColor"/>' },
    { id: 'vispsim', name: 'vispsim', sub: 'Visual cortex: spontaneous vs evoked',
      text: 'Berkes et al. 2011 in seven parts, the mouse Neuropixels re-analysis, spike-train spectra for the self-consistent model, and V1 with the hippocampus across development.',
      href: 'vispsim/index.html',
      icon: '<path d="M4 24c6-9 13-13 20-13s14 4 20 13c-6 9-13 13-20 13S10 33 4 24z" fill="none" stroke="currentColor" stroke-width="2"/><circle cx="24" cy="24" r="6" fill="currentColor"/>' }
  ];
  const LINKS = [['Runs', 'runs.html'], ['Models', 'models.html'], ['Docs', 'docs.html']];

  let seen = false;
  try { seen = sessionStorage.getItem(KEY) === '1'; } catch (_) {}
  const forced = location.hash === '#segments';
  let open = forced || !seen;
  if (!forced && (location.hash || location.search)) { open = false; mark(); }   // deep links go straight to their page

  function mark() { try { sessionStorage.setItem(KEY, '1'); } catch (_) {} }

  const css = document.createElement('style');
  css.textContent = `
#hsl{position:fixed;inset:0;z-index:1000;overflow:auto;background:var(--bg,#fff);color:var(--ink,#1b1616);
 padding:max(28px,env(safe-area-inset-top)) max(20px,env(safe-area-inset-right)) max(28px,env(safe-area-inset-bottom)) max(20px,env(safe-area-inset-left));
 display:flex;flex-direction:column;justify-content:center;transition:opacity .25s}
#hsl.out{opacity:0;pointer-events:none}
#hsl .in{width:100%;max-width:980px;margin:0 auto}
#hsl h1{font:800 clamp(44px,9vw,84px)/1 var(--f-display,Georgia,serif);letter-spacing:-.02em;margin:0;border-bottom:2px solid var(--ink,#1b1616);padding-bottom:14px}
#hsl .lede{margin:12px 0 30px;color:var(--muted,#75665f);font-size:16px;max-width:60ch}
#hsl .grid{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,300px),1fr));gap:16px}
#hsl button.seg{all:unset;box-sizing:border-box;cursor:pointer;display:grid;grid-template-columns:52px minmax(0,1fr);gap:16px;align-items:start;
 border:1px solid var(--line,#cdb8ad);border-top:4px solid var(--accent,#a62961);background:var(--surface,var(--bg,#fff));padding:20px 20px 22px;min-height:150px}
#hsl button.seg:hover{border-color:var(--accent,#a62961)}
#hsl button.seg:focus-visible{outline:3px solid var(--accent,#a62961);outline-offset:3px}
#hsl .seg svg{width:48px;height:48px;color:var(--accent,#a62961)}
#hsl .seg b{display:block;font:700 26px/1.1 var(--f-display,Georgia,serif)}
#hsl .seg i{display:block;font-style:normal;font-weight:600;margin:4px 0 8px}
#hsl .seg span{display:block;color:var(--muted,#75665f);font-size:14.5px;line-height:1.45}
#hsl .seg em{display:block;font-style:normal;margin-top:12px;color:var(--accent,#a62961);font-weight:600;font-size:14px}
#hsl .foot{display:flex;flex-wrap:wrap;gap:8px 22px;margin-top:30px;padding-top:12px;border-top:1px solid var(--line,#cdb8ad);font-size:14px}
#hsl .foot a{color:var(--ink,#1b1616)}#hsl .foot span{color:var(--muted,#75665f);margin-left:auto}
@media (prefers-reduced-motion:reduce){#hsl{transition:none}}`;

  function show() {
    if (document.getElementById('hsl')) return;
    if (!css.isConnected) document.head.appendChild(css);
    const ver = (window.HS_APP && HS_APP.version) ? 'version ' + HS_APP.version : '';
    const el = document.createElement('div');
    el.id = 'hsl'; el.setAttribute('role', 'dialog'); el.setAttribute('aria-modal', 'true'); el.setAttribute('aria-labelledby', 'hslt');
    el.innerHTML = `<div class="in"><h1 id="hslt">hippsim</h1>
<p class="lede">A lab simulator for cellular and systems neuroscience. Choose where to start.</p>
<div class="grid">${SEGMENTS.map(s => `<button class="seg" type="button" data-id="${s.id}"><svg viewBox="0 0 48 48" aria-hidden="true">${s.icon}</svg>
<div><b>${s.name}</b><i>${s.sub}</i><span>${s.text}</span><em>Open ${s.name} →</em></div></button>`).join('')}</div>
<nav class="foot" aria-label="More">${LINKS.map(([t, h]) => `<a href="${h}">${t}</a>`).join('')}<span>${ver}</span></nav></div>`;
    document.body.appendChild(el);
    document.documentElement.style.overflow = 'hidden';
    const close = () => {
      mark(); el.classList.add('out'); document.documentElement.style.overflow = '';
      if (location.hash === '#segments') history.replaceState(null, '', location.pathname);
      setTimeout(() => el.remove(), 260);
    };
    el.querySelectorAll('button.seg').forEach(b => b.addEventListener('click', () => {
      const s = SEGMENTS.find(x => x.id === b.dataset.id);
      if (s.href) { mark(); location.href = s.href; } else close();
    }));
    el.querySelectorAll('.foot a').forEach(a => a.addEventListener('click', mark));
    addEventListener('keydown', e => { if (e.key === 'Escape' && document.getElementById('hsl')) close(); });
    el.querySelector('button.seg').focus({ preventScroll: true });
  }
  if (open) { if (document.body) show(); else addEventListener('DOMContentLoaded', show); }
  addEventListener('hashchange', () => { if (location.hash === '#segments') show(); });
})();
