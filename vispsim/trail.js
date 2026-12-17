/* Recent-places trail: remembers the last 10 places (page + section) visited in this
   explorer, in this browser tab, and offers a back button with the list. */
(() => {
  let embedded = false;
  try { embedded = window.parent !== window && !!window.parent.document.querySelector('.layout'); } catch (_) {}
  if (embedded) return;                       // inside a Learn-more / code side panel

  const KEY = 'explorerTrail', MAX = 10;
  const load = () => { try { return JSON.parse(sessionStorage.getItem(KEY)) || []; } catch (_) { return []; } };
  const save = t => { try { sessionStorage.setItem(KEY, JSON.stringify(t)); } catch (_) {} };
  const page = () => (location.pathname.split('/').pop() || 'index.html');
  const here = () => page() + location.hash;

  function label() {
    const p = page(), h1 = document.querySelector('.phead h1, h1')?.textContent.replace(/\s+/g, ' ').trim() || '';
    const pn = document.querySelector('.phead .pn')?.textContent.trim() || '';
    const pt = p === 'index.html' ? 'Overview' : p.startsWith('code-') ? 'Code: ' + (h1 || document.title.split('—')[0].trim())
             : (pn && h1 ? pn + ' · ' + h1 : h1 || document.title.split('—')[0].trim());
    const h = location.hash && document.getElementById(location.hash.slice(1));
    const head = h && (h.matches('h1,h2,h3') ? h : h.querySelector('h2,h3,figcaption b,summary'));
    const sec = head ? head.textContent.replace(/\s+/g, ' ').trim().slice(0, 70) : '';
    return { page: pt.slice(0, 80), sec };
  }
  function record() {
    const t = load(), url = here();
    if (t.length && t[t.length - 1].url === url) return;
    const l = label();
    t.push({ url, page: l.page, sec: l.sec });
    save(t.slice(-MAX - 1));
    render();
  }

  const css = document.createElement('style');
  css.textContent = `
#trailbtn{position:fixed;left:0;top:calc(50% - 82px);z-index:31;width:20px;height:64px;padding:0;display:flex;align-items:center;justify-content:center;border:1px solid var(--line,#ccc);border-left:0;border-radius:0 8px 8px 0;background:var(--bg,#fff);color:var(--mute,#666);font:15px/1 system-ui,sans-serif;cursor:pointer;opacity:.75}
#trailbtn:hover,#trailbtn:focus-visible,#trailbtn[aria-expanded=true]{opacity:1;color:var(--ink,#111);width:24px}
#trailbtn:focus-visible{outline:2px solid #3C82CF;outline-offset:2px}
#trailbtn:disabled{opacity:.3;cursor:default}
#trailpop{position:fixed;left:30px;top:calc(50% - 150px);z-index:32;width:min(340px,calc(100vw - 44px));max-height:min(440px,80vh);overflow:auto;background:var(--bg,#fff);color:var(--ink,#111);border:1px solid var(--line,#ccc);border-radius:10px;box-shadow:0 10px 30px rgba(0,0,0,.18);padding:8px;font-size:14px}
#trailpop[hidden]{display:none}
#trailpop h4{margin:4px 8px 8px;font-size:12.5px;font-weight:600;color:var(--mute,#666)}
#trailpop a{display:block;padding:7px 9px;border-radius:6px;color:inherit;text-decoration:none;line-height:1.3}
#trailpop a:hover,#trailpop a:focus-visible{background:rgba(31,63,143,.08);outline:none}
#trailpop a b{display:block;font-weight:600}
#trailpop a span{color:var(--mute,#666);font-size:12.5px}
#trailpop a.first{border-left:3px solid #D63C8A}
#trailpop p{margin:6px 9px;color:var(--mute,#666)}
@media(max-width:1000px){#trailbtn{top:auto;bottom:14px;left:auto;right:14px;width:44px;height:44px;border:1px solid var(--line,#ccc);border-radius:50%;box-shadow:0 2px 10px rgba(0,0,0,.15)}#trailpop{left:auto;right:14px;top:auto;bottom:66px}}`;
  document.head.appendChild(css);

  const btn = document.createElement('button');
  btn.id = 'trailbtn'; btn.type = 'button'; btn.textContent = '↩';
  btn.setAttribute('aria-haspopup', 'true'); btn.setAttribute('aria-expanded', 'false');
  btn.title = 'Recent places (last 10)'; btn.setAttribute('aria-label', 'Recent places');
  const pop = document.createElement('div');
  pop.id = 'trailpop'; pop.hidden = true; pop.setAttribute('role', 'menu');
  document.body.append(btn, pop);

  function render() {
    const t = load(), cur = here();
    const past = t.filter(e => e.url !== cur).reverse();
    const seen = new Set(), list = past.filter(e => !seen.has(e.url) && seen.add(e.url)).slice(0, MAX);
    btn.disabled = !list.length;
    pop.replaceChildren();
    const h = document.createElement('h4'); h.textContent = 'Go back to'; pop.append(h);
    if (!list.length) { const p = document.createElement('p'); p.textContent = 'No earlier places yet.'; pop.append(p); return; }
    list.forEach((e, i) => {
      const a = document.createElement('a'); a.href = e.url; a.setAttribute('role', 'menuitem');
      if (!i) a.className = 'first';
      const b = document.createElement('b'); b.textContent = e.sec || e.page;
      const s = document.createElement('span'); s.textContent = e.sec ? e.page : 'top of page';
      a.append(b, s); pop.append(a);
    });
  }
  const open = o => { pop.hidden = !o; btn.setAttribute('aria-expanded', String(o)); if (o) pop.querySelector('a')?.focus(); };
  btn.addEventListener('click', e => { e.stopPropagation(); open(pop.hidden); });
  document.addEventListener('click', e => { if (!pop.hidden && !pop.contains(e.target)) open(false); });
  document.addEventListener('keydown', e => {
    if (e.key === 'Escape' && !pop.hidden) { open(false); btn.focus(); }
    if (e.key === '[' && !/INPUT|TEXTAREA|SELECT/.test(document.activeElement.tagName)) { e.preventDefault(); open(pop.hidden); }
  });
  addEventListener('hashchange', record);
  // record section jumps made by in-page links that scroll without changing the hash
  record();
})();
