/* hs-compartments.js: compartments.html. Draws one CA1 pyramidal reconstruction (ca1-n123) three ways:
   1 compartment (Golomb 2006), 2 compartments (Lowet 2023 / Ceballos 2025) and the full compartmental model that
   hippsim's Neurons page simulates (HSCable, compartments of at most 20 µm). Counts come from the actual file. */
(function () {
  'use strict';
  const $ = id => document.getElementById(id);
  const FILE = 'morphologies/hippocampal_formation/ca1/ca1-n123.swc';
  const css = n => getComputedStyle(document.documentElement).getPropertyValue(n).trim();
  let P = null, M = null, view = 'full';
  async function load() {
    const txt = await (await fetch(FILE)).text(), idx = {}; P = [];
    txt.split('\n').forEach(l => { if (!l.trim() || l[0] === '#') return; const a = l.trim().split(/\s+/).map(Number); if (a.length < 7) return; idx[a[0]] = P.length; P.push([a[2], a[3], a[4], a[5], a[1], a[6]]); });
    P.forEach(p => p[5] = p[5] in idx ? idx[p[5]] : -1);
    const so = P.filter(p => p[4] === 1), c = [0, 1, 2].map(j => so.reduce((s, p) => s + p[j], 0) / so.length);
    P.forEach(p => { for (let j = 0; j < 3; j++) p[j] -= c[j]; });
    const ap = P.filter(p => p[4] === 4);
    if (ap.length) { const mx = ap.reduce((s, p) => s + p[0], 0) / ap.length, my = ap.reduce((s, p) => s + p[1], 0) / ap.length, th = Math.PI / 2 - Math.atan2(my, mx), c = Math.cos(th), s = Math.sin(th);
      P.forEach(p => { const x = p[0], y = p[1]; p[0] = c * x - s * y; p[1] = s * x + c * y; }); }   // rotate so the apical tree points up
    M = window.HSCable ? HSCable.build(P, {Lmax: 20}) : null;
    const nAx = M ? [...M.type].filter(t => t === 2).length : 0;
    document.querySelectorAll('[data-ncomp]').forEach(e => e.textContent = M ? M.N.toLocaleString() : '≈ 1 500');
    document.querySelectorAll('[data-npts]').forEach(e => e.textContent = P.length.toLocaleString());
    draw(); runAll();
  }
  function draw() {
    const cv = $('cmpcv'); if (!cv || !P) return;
    const d = devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight; cv.width = W * d; cv.height = H * d;
    const g = cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H);
    let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity;
    P.forEach(p => { if (p[4] === 2) return; x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); });
    const s = Math.min((W - 30) / (x1 - x0), (H - 30) / (y1 - y0)), X = x => W / 2 + (x - (x0 + x1) / 2) * s, Y = y => H / 2 - (y - (y0 + y1) / 2) * s;
    const ink = css('--hs-ink') || '#1d140d', muted = css('--hs-muted') || '#8a7a70', acc = css('--hs-accent') || '#a62962';
    const PAL = ['#2f6f9f', '#a62962', '#2f7d5b', '#b9771e', '#6b4fa0', '#c0504d'];
    const line = (i, col, w) => { const p = P[i], q = P[p[5]]; g.strokeStyle = col; g.lineWidth = w; g.beginPath(); g.moveTo(X(q[0]), Y(q[1])); g.lineTo(X(p[0]), Y(p[1])); g.stroke(); };
    const somaR = Math.max(...P.filter(p => p[4] === 1).map(p => p[3]));
    for (let i = 0; i < P.length; i++) {
      const p = P[i]; if (p[5] < 0 || p[4] === 2 || p[4] === 1) continue;
      if (view === 'one') line(i, 'rgba(140,120,110,.25)', 1);
      else if (view === 'two') line(i, p[4] === 4 || p[4] === 3 ? 'rgba(166,41,98,.35)' : 'rgba(140,120,110,.25)', 1);
      else { const nd = M ? M.nodeOf[i] : i; line(i, PAL[nd % PAL.length], 1.6); }
    }
    g.fillStyle = view === 'one' ? acc : '#2f6f9f';
    if (view === 'one') { g.globalAlpha = .9; g.beginPath(); g.arc(X(0), Y(0), Math.max(18, somaR * s * 3), 0, 7); g.fill(); g.globalAlpha = 1;
    }
    else if (view === 'two') {
      const r = Math.max(14, somaR * s * 2.2), top = Y((y1) * 0.55);
      g.strokeStyle = ink; g.lineWidth = 2; g.setLineDash([4, 3]); g.beginPath(); g.moveTo(X(0), Y(0) - r); g.lineTo(X(0), top + 26); g.stroke(); g.setLineDash([]);
      g.fillStyle = '#2f6f9f'; g.beginPath(); g.arc(X(0), Y(0), r, 0, 7); g.fill();
      g.fillStyle = acc; g.beginPath(); g.roundRect ? g.roundRect(X(0) - 30, top - 26, 60, 52, 10) : g.rect(X(0) - 30, top - 26, 60, 52); g.fill();
      g.fillStyle = ink; g.font = '600 12px system-ui'; g.textAlign = 'left';
      if (W > 520) { g.fillText('soma', X(0) + r + 8, Y(0) + 4); g.fillText('dendrite box', X(0) + 38, top + 4); g.fillStyle = muted; g.fillText('g_c', X(0) + 8, (Y(0) - r + top + 26) / 2); }
    } else { g.beginPath(); g.arc(X(0), Y(0), Math.max(4, somaR * s), 0, 7); g.fill();
    }
    const cap = $('cmpcap'); if (cap) cap.innerHTML = view === 'one' ? '<b>1 compartment:</b> the tree is ignored; the whole cell is one sphere with one voltage.'
      : view === 'two' ? '<b>2 compartments:</b> the soma (blue) and one dendrite “box” (pink) joined by a coupling conductance. The box stands for all the dendrites at once.'
      : `<b>Reconstruction:</b> ${M ? M.N.toLocaleString() : '≈ 1 000'} compartments of ≤ 20 µm. Each colour change along a branch is a new compartment with its own voltage.`;
  }
  document.addEventListener('click', e => { const b = e.target.closest('[data-view]'); if (!b) return; view = b.dataset.view;
    document.querySelectorAll('[data-view]').forEach(x => x.setAttribute('aria-checked', String(x === b))); draw(); });

  /* ---------- Watch it: the same θ + γ input in 1, 2 and ~800 compartments, voltage painted on the same cell ---------- */
  const TT = 1000, FDT = 1;                                  // 1 s, one frame per ms
  let site = 'soma', busy = false, D3 = null, playT = 0, playing = false, speed = 0.1, lastNow = 0, zoom = 'all';
  const opt2 = {gac: 0.2, gh: 8.46};
  const cacheR = {};
  // perceptual voltage colour map (−80 → +30 mV): deep blue, teal, pale yellow, orange, red
  const STOPS = [[-80, [38, 52, 120]], [-65, [43, 120, 160]], [-55, [120, 190, 170]], [-45, [240, 225, 140]], [-25, [245, 150, 60]], [10, [200, 40, 60]], [30, [120, 10, 40]]];
  function vcol(v) {
    if (!(v > -1e9)) return 'rgba(140,130,120,.35)';
    if (v <= STOPS[0][0]) return `rgb(${STOPS[0][1]})`;
    for (let i = 1; i < STOPS.length; i++) if (v <= STOPS[i][0]) { const [a, ca] = STOPS[i - 1], [b, cb] = STOPS[i], f = (v - a) / (b - a);
      return `rgb(${ca.map((x, j) => Math.round(x + f * (cb[j] - x))).join(',')})`; }
    return `rgb(${STOPS[STOPS.length - 1][1]})`;
  }
  const grid = (t, v) => { const out = new Float32Array(TT / FDT + 1); let j = 0; for (let k = 0; k < out.length; k++) { const tk = k * FDT; while (j < t.length - 1 && t[j + 1] <= tk) j++; out[k] = v[j]; } return out; };
  const events = sp => { const ev = []; sp.filter(x => x <= TT).forEach((x, i, a) => (i && x - a[i - 1] < 14) ? ev[ev.length - 1].push(x) : ev.push([x])); return ev; };
  const spikesOf = (t, v) => { const s = []; let up = false; v.forEach((x, i) => { if (x > -20 && !up) { s.push(t[i]); up = true; } else if (x < -40) up = false; }); return s; };
  let SEG = null, tuftPt = -1;
  function segs() {                                          // drawable segments of the reconstruction (axon thin), and the most distal apical point
    if (SEG) return SEG; SEG = [];
    let far = -1, fd = -1;
    P.forEach((p, i) => { if (p[5] < 0) return; SEG.push(i); if (p[4] === 4) { const d = Math.hypot(p[0], p[1], p[2]); if (d > fd) { fd = d; far = i; } } });
    tuftPt = far; return SEG;
  }
  function frame3(R) { return {t: null, n: R.frames.length, at: k => R.frames[Math.min(k, R.frames.length - 1)], nodeOf: R.nodeOf}; }
  async function compute() {
    const S = {Iapp: 1, Ath: 1, fth: 10, Aga: 2, fga: 40, site, D: 0, seed: 1};
    const out = {};
    if (site !== 'dend') { const r = irRun('hh', Object.assign({}, IR_HH, IR_GATE.hybrid[1], {dend: 0}), Object.assign({}, S), TT); out.one = {vs: grid(r.t, r.Vs), ev: events(r.spikes)}; }
    else out.one = null;
    await new Promise(r => setTimeout(r, 0));
    const r2 = irRun('hh', Object.assign({}, IR_HH, IR_GATE.hybrid[1], opt2), Object.assign({}, S), TT);
    out.two = {vs: grid(r2.t, r2.Vs), vd: grid(r2.t, r2.Vd), ev: events(r2.spikes)};
    await new Promise(r => setTimeout(r, 0));
    const T = HSModels.EXPERIMENTS.thetagamma, Mo = HSModels.MODELS.research;
    const p = Object.fromEntries([...T.params, ...Mo.params].map(q => [q.k, q.base])); p.where = site === 'dend' ? 'tuft' : 'soma';
    const R = await HSModels.runTest(P, cacheR, 'research', 'thetagamma', p, [], () => {});
    segs();
    const nt = R.nodeOf[tuftPt], vt = new Float32Array(R.frames.length); R.frames.forEach((f, k) => { vt[k] = nt >= 0 ? f[nt] : NaN; });
    out.full = {vs: grid(R.t, R.vSoma), vt, ev: events(spikesOf(R.t, R.vSoma)), R, ncomp: R.ncomp || (R.frames[0] && R.frames[0].length)};
    return out;
  }
  function shape(id, colorOf, somaV) {                       // the reconstruction, each segment coloured by its voltage
    const cv = $(id); if (!cv || !P) return;
    const d = devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
    if (cv.width !== W * d || cv.height !== H * d) { cv.width = W * d; cv.height = H * d; }
    const g = cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H);
    const b = bounds(), s = Math.min((W - 16) / (b.x1 - b.x0), (H - 16) / (b.y1 - b.y0)), X = x => W / 2 + (x - (b.x0 + b.x1) / 2) * s, Y = y => H / 2 - (y - (b.y0 + b.y1) / 2) * s;
    g.lineCap = 'round';
    for (const i of segs()) { const p = P[i], q = P[p[5]]; if (p[4] === 1) continue;
      g.strokeStyle = colorOf(i); g.lineWidth = p[4] === 2 ? 0.8 : Math.max(1.1, Math.min(3.2, p[3] * s * 2.2)); g.beginPath(); g.moveTo(X(q[0]), Y(q[1])); g.lineTo(X(p[0]), Y(p[1])); g.stroke(); }
    g.fillStyle = vcol(somaV); g.beginPath(); g.arc(X(0), Y(0), Math.max(4.5, b.rs * s), 0, 7); g.fill();
  }
  let BB = null;
  function bounds() { if (BB) return BB; let x0 = Infinity, x1 = -Infinity, y0 = Infinity, y1 = -Infinity, rs = 0;
    P.forEach(p => { if (p[4] === 1) rs = Math.max(rs, p[3]); if (p[4] === 2) return; x0 = Math.min(x0, p[0]); x1 = Math.max(x1, p[0]); y0 = Math.min(y0, p[1]); y1 = Math.max(y1, p[1]); });
    return (BB = {x0, x1, y0, y1, rs}); }
  function trace(id, lines, ev, k) {                         // voltage trace(s) with axes, θ cycles, spikes and the playhead
    const cv = $(id); if (!cv) return; const d = devicePixelRatio || 1, W = cv.clientWidth, H = cv.clientHeight;
    if (cv.width !== W * d || cv.height !== H * d) { cv.width = W * d; cv.height = H * d; }
    const g = cv.getContext('2d'); g.setTransform(d, 0, 0, d, 0, 0); g.clearRect(0, 0, W, H);
    const [t0, t1] = zoom === 'cycle' ? [Math.max(0, Math.floor(k / 100) * 100), Math.max(0, Math.floor(k / 100) * 100) + 100] : [0, TT];
    const L = 30, Rr = 6, Tp = 12, B = 18, X = t => L + (t - t0) / (t1 - t0) * (W - L - Rr), Y = v => Tp + (40 - v) / 130 * (H - Tp - B);
    const muted = css('--hs-muted') || '#8a7a70', ink = css('--hs-ink') || '#222';
    for (let c = Math.ceil(t0 / 100) * 100; c < t1; c += 100) { g.fillStyle = 'rgba(166,41,98,.05)'; g.fillRect(X(c), Tp, X(Math.min(t1, c + 50)) - X(c), H - Tp - B); }   // θ peaks half-cycles
    g.strokeStyle = 'rgba(0,0,0,.08)'; g.lineWidth = 1; [-80, -40, 0].forEach(v => { g.beginPath(); g.moveTo(L, Y(v)); g.lineTo(W - Rr, Y(v)); g.stroke(); });
    g.fillStyle = muted; g.font = '10px ui-monospace,Menlo,monospace'; g.textAlign = 'right'; [-80, -40, 0].forEach(v => g.fillText(String(v), L - 4, Y(v) + 3));
    g.textAlign = 'center'; [t0, (t0 + t1) / 2, t1].forEach(t => g.fillText(`${Math.round(t)} ms`, Math.min(W - 22, Math.max(L + 14, X(t))), H - 4));
    lines.forEach(([v, col, dash]) => { if (!v) return; g.strokeStyle = col; g.lineWidth = 1.2; g.setLineDash(dash || []); g.beginPath();
      for (let j = Math.floor(t0 / FDT); j <= Math.min(v.length - 1, t1 / FDT); j++) { const x = X(j * FDT), y = Y(Math.max(-90, Math.min(40, v[j]))); j === Math.floor(t0 / FDT) ? g.moveTo(x, y) : g.lineTo(x, y); }
      g.stroke(); g.setLineDash([]); });
    (ev || []).forEach(e => { if (e[0] < t0 || e[0] > t1) return; g.fillStyle = e.length > 1 ? '#a62962' : '#2f6f9f'; g.beginPath(); g.arc(X(e[0]), 6, e.length > 1 ? 3.6 : 2.8, 0, 7); g.fill(); });
    g.strokeStyle = ink; g.lineWidth = 1; g.beginPath(); g.moveTo(X(k * FDT), Tp - 4); g.lineTo(X(k * FDT), H - B); g.stroke();
  }
  function render() {
    if (!D3) return; const k = Math.round(playT / FDT);
    $('pt').value = String(playT); $('ptl').textContent = `${playT.toFixed(0)} ms`;
    const mv = v => v == null || isNaN(v) ? '–' : `${v.toFixed(0)} mV`;
    $('lv1').textContent = D3.one ? `whole cell ${mv(D3.one.vs[k])}` : 'no dendrite to inject into';
    $('lv2').textContent = `soma ${mv(D3.two.vs[k])} · dendrite box ${mv(D3.two.vd[k])}`;
    $('lv3').textContent = `soma ${mv(D3.full.vs[k])} · far tuft ${mv(D3.full.vt[k])}`;
    if (D3.one) { const v = D3.one.vs[k]; shape('sh1', () => vcol(v), v); trace('tr1', [[D3.one.vs, css('--hs-ink') || '#222']], D3.one.ev, k); }
    else { const cv = $('sh1'); if (cv) { const g = cv.getContext('2d'); g.clearRect(0, 0, cv.width, cv.height); } trace('tr1', [], [], k); }
    const s2 = D3.two.vs[k], d2 = D3.two.vd[k];
    shape('sh2', i => P[i][4] === 2 ? vcol(s2) : vcol(d2), s2); trace('tr2', [[D3.two.vs, css('--hs-ink') || '#222'], [D3.two.vd, '#a62962', [4, 3]]], D3.two.ev, k);
    const R = D3.full.R, f = R.frames[Math.min(k, R.frames.length - 1)], nodeOf = R.nodeOf;
    shape('sh3', i => { const n = nodeOf[i]; return n >= 0 ? vcol(f[n]) : 'rgba(140,130,120,.3)'; }, D3.full.vs[k]);
    trace('tr3', [[D3.full.vs, css('--hs-ink') || '#222'], [D3.full.vt, '#a62962', [4, 3]]], D3.full.ev, k);
  }
  function loop(now) { if (!playing) return; const dt = Math.min(100, now - (lastNow || now)); lastNow = now; playT += dt * speed; if (playT >= TT) playT = 0; render(); requestAnimationFrame(loop); }
  function play(on) { playing = on; $('pp').textContent = on ? '❚❚ Pause' : '▶ Play'; if (on) { lastNow = 0; requestAnimationFrame(loop); } }
  async function runAll() {
    if (busy || !P || !window.irMake || !window.HSModels) return; busy = true; play(false);
    $('tstat').textContent = 'Simulating 1, 2 and ~800 compartments…';
    try { D3 = await compute(); summary(); playT = 0; render(); play(true); $('tstat').textContent = ''; }
    catch (e) { console.error(e); $('tstat').textContent = 'Could not run: ' + e.message; }
    busy = false;
  }
  function summary() {
    const n = ev => ev ? `<b style="color:#2f6f9f">${ev.filter(e => e.length === 1).length} single</b> · <b style="color:#a62962">${ev.filter(e => e.length > 1).length} bursts</b>` : '';
    $('tx1').innerHTML = D3.one ? `${n(D3.one.ev)} · one voltage for the whole cell` : 'No dendrite: there is nowhere else to put the input.';
    $('tx2').innerHTML = `${n(D3.two.ev)} · soma (solid) and the one dendrite box (dashed, painted on every branch)`;
    $('tx3').innerHTML = `${n(D3.full.ev)} · ${D3.full.ncomp} compartments; soma (solid) and the most distal tuft point (dashed)`;
  }
  document.addEventListener('click', e => {
    const b = e.target.closest('[data-site]'); if (b) { site = b.dataset.site; document.querySelectorAll('[data-site]').forEach(x => x.setAttribute('aria-checked', String(x === b))); runAll(); }
    const z = e.target.closest('[data-zoom]'); if (z) { zoom = z.dataset.zoom; document.querySelectorAll('[data-zoom]').forEach(x => x.setAttribute('aria-checked', String(x === z))); render(); }
    if (e.target.id === 'pp') play(!playing);
    const sp = e.target.closest('[data-speed]'); if (sp) { speed = +sp.dataset.speed; document.querySelectorAll('[data-speed]').forEach(x => x.setAttribute('aria-checked', String(x === sp))); }
    const pn = e.target.closest('[data-pane]'); if (pn) pane(pn.dataset.pane);
    if (e.target.id === 'kreset') { $('gac').value = '0.2'; $('ghd').value = '8.46'; opt2.gac = 0.2; opt2.gh = 8.46; $('gacl').textContent = '0.20'; $('ghdl').textContent = '8.5'; runAll(); }
  });
  document.addEventListener('input', e => {
    if (e.target.id === 'pt') { play(false); playT = +e.target.value; render(); }
    if (e.target.id === 'psp') { speed = +e.target.value; $('pspl').textContent = speed >= 1 ? 'real time' : `${Math.round(1 / speed)}× slower`; }
    if (e.target.id === 'gac' || e.target.id === 'ghd') { opt2.gac = +$('gac').value; opt2.gh = +$('ghd').value; $('gacl').textContent = opt2.gac.toFixed(2); $('ghdl').textContent = opt2.gh.toFixed(1); }
  });
  function pane(n) { document.querySelectorAll('[data-pane]').forEach(x => x.setAttribute('aria-selected', String(x.dataset.pane === String(n))));
    document.querySelectorAll('.trio>[data-p]').forEach(x => x.classList.toggle('on', x.dataset.p === String(n))); render(); }
  pane(2);
  document.addEventListener('change', e => { if (e.target.id === 'gac' || e.target.id === 'ghd') runAll(); });
  addEventListener('resize', draw);
  load().catch(() => { const c = $('cmpcv'); if (c) c.replaceWith(Object.assign(document.createElement('p'), {textContent: 'Could not load the reconstruction.'})); });
})();
