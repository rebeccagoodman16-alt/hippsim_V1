/* Turns each part into a hub plus one page per section.
   No hash: the part's front page (title, key numbers, section cards).
   #section-id (or any id inside a section): that section alone, with
   previous / next links. Sections no longer fold. */
(() => {
  const secs = [...document.querySelectorAll('section.s')];
  if (!secs.length) return;
  const head = document.querySelector('.phead');
  const partName = (document.querySelector('.phead .pn')?.textContent || '').trim();
  const partTitle = (document.querySelector('.phead h1')?.textContent || '').trim();

  const css = document.createElement('style');
  css.textContent = `
details.sec>summary{cursor:default;pointer-events:none;min-height:0}
details.sec>summary::before{display:none!important}
details.sec>.closedot,.phead .secbtn{display:none!important}
html.secpage .phead>:not(.crumb){display:none}
html.secpage section.s{display:none;border-top:0}
html.secpage section.s.on{display:block}
html:not(.secpage) section.s{display:none}
.sectop{display:flex;flex-wrap:wrap;gap:6px 14px;align-items:baseline;margin:6px 0 2px;font-size:14px;color:var(--mute)}
.sectop a{color:var(--a)}
.secnav{display:grid;grid-template-columns:repeat(auto-fit,minmax(min(100%,240px),1fr));gap:12px;margin:34px 0 10px;padding-top:16px;border-top:1px solid var(--line)}
.secnav a{display:block;border:1px solid var(--line);border-radius:6px;padding:12px 14px;color:inherit;text-decoration:none}
.secnav a:hover{border-color:var(--a)}.secnav a:hover b{color:var(--a)}
.secnav small{display:block;color:var(--mute);font-size:12.5px}.secnav b{font-size:15.5px}
.secnav .nx{text-align:right}
.sidenav a.cur{background:var(--panel);color:var(--a)}`;
  document.head.appendChild(css);

  secs.forEach(s => {
    const d = s.querySelector('details.sec');
    if (d) {
      d.open = true;
      d.addEventListener('toggle', () => { if (!d.open) d.open = true; });
      d.querySelector('summary')?.addEventListener('click', e => e.preventDefault());
    }
  });

  const titleOf = s => (s.querySelector('h2')?.textContent || s.id).replace(/\s+/g, ' ').trim();
  const top = document.createElement('div'); top.className = 'sectop';
  const nav = document.createElement('nav'); nav.className = 'secnav'; nav.setAttribute('aria-label', 'Previous and next section');

  function show() {
    const id = decodeURIComponent(location.hash.slice(1));
    const target = id && document.getElementById(id);
    const sec = target && (target.matches('section.s') ? target : target.closest('section.s'));
    document.documentElement.classList.toggle('secpage', !!sec);
    secs.forEach(s => s.classList.toggle('on', s === sec));
    document.querySelectorAll('.sidenav a').forEach(a => a.classList.toggle('cur', !!sec && a.getAttribute('href') === '#' + sec.id));
    top.remove();
    if (!sec) { scrollTo(0, 0); return; }
    const i = secs.indexOf(sec), prev = secs[i - 1], next = secs[i + 1];
    top.innerHTML = '';
    const back = document.createElement('a'); back.href = location.pathname.split('/').pop(); back.textContent = '← ' + (partName ? partName.replace(/ of \d+$/i, '') + ': ' : '') + partTitle;
    const pos = document.createElement('span'); pos.textContent = `Section ${i + 1} of ${secs.length}`; pos.className = 'secpos';
    top.append(back, pos);
    sec.prepend(top);

    if (target === sec) scrollTo(0, 0); else target.scrollIntoView();
    dispatchEvent(new Event('resize'));        // let width-drawn figures redraw
  }
  addEventListener('hashchange', show);
  addEventListener('popstate', show);
  show();
})();
