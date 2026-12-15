// Bondhu interactive simulations: slider-driven drawings that redraw live, shown under a solver's answer.
// Plain JS + inline SVG, no libraries, works offline. Every number uses the same formula as the backend solver,
// and a sim opened from an answer starts with that question's own values, so it shows the verified answer first.
//
//   BondhuSims.slot(answerData, isBn)  -> HTML placeholder (empty string when the answer has no sim)
//   BondhuSims.demoSlot(demoProblem, isBn, key)  -> the same for the app's built-in demo problems
//   BondhuSims.mount(element, id, values, lang)  -> draws a sim into an element (used by sims.html too)
//   Placeholders (.bsim-slot) are mounted automatically when they appear on the page.
(function () {
  'use strict';
  const G = 9.8;
  const SIMS = {};
  const saved = new Map();   // keeps slider values when the chat re-renders the same answer
  const BN = '০১২৩৪৫৬৭৮৯';

  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const rad = (d) => d * Math.PI / 180;
  function fmt(x, d = 2) {
    if (x === null || x === undefined || !isFinite(x)) return '—';
    const r = Math.round(x * 10 ** d) / 10 ** d;
    let s = (Object.is(r, -0) ? 0 : r).toFixed(d);
    if (s.includes('.')) s = s.replace(/0+$/, '').replace(/\.$/, '');
    return s;
  }
  const digits = (s, bn) => (bn ? String(s).replace(/[0-9]/g, (c) => BN[c]) : String(s));
  const esc = (s) => String(s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));

  // ---------- small SVG helpers
  function arrow(x1, y1, x2, y2, color, label, opts = {}) {
    const len = Math.hypot(x2 - x1, y2 - y1);
    if (len < 3) return '';
    const ux = (x2 - x1) / len, uy = (y2 - y1) / len, h = Math.min(9, len * 0.45);
    const bx = x2 - ux * h, by = y2 - uy * h;
    const p1 = `${bx - uy * h * 0.5},${by + ux * h * 0.5}`, p2 = `${bx + uy * h * 0.5},${by - ux * h * 0.5}`;
    const lx = clamp(x2 + ux * (opts.off || 12) + (opts.dx || 0), 28, 332), ly = y2 + uy * (opts.off || 12) + 4 + (opts.dy || 0);
    return `<line x1="${x1}" y1="${y1}" x2="${bx}" y2="${by}" stroke="${color}" stroke-width="${opts.w || 2.6}" stroke-linecap="round"/>
      <polygon points="${x2},${y2} ${p1} ${p2}" fill="${color}"/>
      ${label ? `<text x="${lx}" y="${ly}" font-size="12" font-weight="700" fill="${color}" text-anchor="middle" paint-order="stroke" stroke="#fff" stroke-width="3">${label}</text>` : ''}`;
  }
  function axes(x0, y0, w, h, xl, yl) {
    return `<line x1="${x0}" y1="${y0}" x2="${x0 + w}" y2="${y0}" stroke="#4b5b5b" stroke-width="1.3"/>
      <line x1="${x0}" y1="${y0}" x2="${x0}" y2="${y0 - h}" stroke="#4b5b5b" stroke-width="1.3"/>
      <text x="${x0 + w}" y="${y0 + 14}" font-size="11" fill="#4b5b5b" text-anchor="end">${xl}</text>
      <text x="${x0 + 4}" y="${y0 - h + 2}" font-size="11" fill="#4b5b5b">${yl}</text>`;
  }

  // ======================================================================== 1. inclined plane and forces
  // Along the slope: F − f − mg sinθ = ma  (with θ = 0 this is the solver's F − f = ma)
  SIMS.incline = {
    icon: '⛰️',
    title: { bn: 'আনত তলে বল ও ত্বরণ', en: 'Forces and acceleration on a slope' },
    controls: [
      { key: 'theta', label: { bn: 'ঢালের কোণ θ', en: 'Slope angle θ' }, min: 0, max: 60, step: 1, unit: { bn: 'ডিগ্রি', en: '°' } },
      { key: 'm', label: { bn: 'ভর m', en: 'Mass m' }, min: 0.5, max: 20, step: 0.5, unit: { bn: 'কেজি', en: 'kg' } },
      { key: 'F', label: { bn: 'ঢাল বরাবর ওপরে টান F', en: 'Pull up the slope F' }, min: 0, max: 100, step: 1, unit: { bn: 'নিউটন', en: 'N' } },
      { key: 'f', label: { bn: 'ঘর্ষণ বল f', en: 'Friction f' }, min: 0, max: 50, step: 0.5, unit: { bn: 'নিউটন', en: 'N' } },
    ],
    defaults: { theta: 20, m: 2, F: 0, f: 0 },
    fromSolver(v) {
      if (v.m === undefined && v.W !== undefined) v.m = v.W / G;
      return { theta: 0, m: v.m, F: v.F, f: v.f || 0 };
    },
    calc(s) {
      const W = s.m * G, along = W * Math.sin(rad(s.theta)), N = W * Math.cos(rad(s.theta));
      const D = s.F - along;            // driving force along the slope (+ = up the slope)
      let a, fr;
      if (Math.abs(D) <= s.f) { a = 0; fr = Math.abs(D); } else { a = (D - Math.sign(D) * s.f) / s.m; fr = s.f; }
      return { W, along, N, D, a, fr, net: s.m * a };
    },
    duration: () => 2.6,
    render(s, c, T, bn) {
      const L = bn ? 'মি/সে²' : 'm/s²', Nn = bn ? 'নিউটন' : 'N';
      const th = rad(s.theta), x0 = 34;
      const Lp = Math.min(290, s.theta > 0 ? 180 / Math.sin(th) : 290);
      const y0 = clamp(128 + Lp * Math.sin(th) / 2, 140, 214);   // keep the drawing in the middle of the box
      const x1 = x0 + Lp * Math.cos(th), y1 = y0 - Lp * Math.sin(th);
      // the block starts in the middle; Play shows it moving about 30% of the slope in the direction of a
      const prog = clamp(T / 2.6, 0, 1), pos = Math.abs(c.a) < 1e-9 ? 0.5 : 0.5 + Math.sign(c.a) * 0.3 * prog * prog;
      const bx = x0 + Lp * pos * Math.cos(th), by = y0 - Lp * pos * Math.sin(th);
      const nx = -Math.sin(th), ny = -Math.cos(th);            // outward normal (up-left of the surface)
      const cx = bx + nx * 14, cy = by + ny * 14;               // block centre
      const big = Math.max(c.W, s.F, c.fr, 1), sc = (v) => 62 * v / big;
      const ux = Math.cos(th), uy = -Math.sin(th);              // unit vector up the slope
      let out = `<rect x="0" y="0" width="360" height="240" fill="#fff"/>
        <polygon points="${x0},${y0} ${x1},${y0} ${x1},${y1}" fill="#e6f2f1" stroke="#174f50" stroke-width="2"/>
        <rect x="6" y="${y0}" width="348" height="${240 - y0}" fill="#f6eedb"/>
        <line x1="6" y1="${y0}" x2="354" y2="${y0}" stroke="#9fb5b3" stroke-width="2"/>`;
      if (s.theta > 0) {
        out += `<path d="M ${x0 + 34} ${y0} A 34 34 0 0 0 ${x0 + 34 * Math.cos(th)} ${y0 - 34 * Math.sin(th)}" fill="none" stroke="#b45309" stroke-width="1.6"/>
          <text x="${x0 + 30}" y="${y0 + 16}" font-size="12" font-weight="700" fill="#b45309">θ = ${digits(fmt(s.theta, 0), bn)}°</text>`;
      }
      out += `<g transform="translate(${cx} ${cy}) rotate(${-s.theta})"><rect x="-17" y="-14" width="34" height="28" rx="4" fill="#f59e0b" stroke="#b45309" stroke-width="1.6"/>
          <text x="0" y="4" font-size="10.5" font-weight="700" fill="#3b2300" text-anchor="middle">${digits(fmt(s.m, 1), bn)} ${bn ? 'কেজি' : 'kg'}</text></g>`;
      out += arrow(cx, cy, cx, cy + sc(c.W), '#c2410c', 'mg', { off: 12 });
      if (c.N > 0.01) out += arrow(cx, cy, cx + nx * sc(c.N), cy + ny * sc(c.N), '#1d6fa5', 'N');
      if (s.theta > 0) out += arrow(cx, cy, cx - ux * sc(c.along), cy - uy * sc(c.along), '#be185d', 'mg sinθ', { off: 16, dy: 10 });
      if (s.F > 0) out += arrow(cx, cy, cx + ux * sc(s.F), cy + uy * sc(s.F), '#0f766e', 'F', { off: 10 });
      if (c.fr > 0.01) {
        const dir = c.D > 0 ? -1 : 1;   // friction acts against the way the block tends to move
        const fx = cx + nx * -13, fy = cy + ny * -13;
        out += arrow(fx, fy, fx + dir * ux * sc(c.fr), fy + dir * uy * sc(c.fr), '#9a3412', 'f', { off: 9, dy: 8 });
      }
      const move = Math.abs(c.a) < 1e-9 ? (bn ? 'স্থির (বল সাম্যাবস্থায়)' : 'at rest (forces balance)') : c.a > 0 ? (bn ? 'ঢাল বেয়ে ওপরে ত্বরণ' : 'accelerates up the slope') : (bn ? 'ঢাল বেয়ে নিচে নামছে' : 'slides down the slope');
      out += `<text x="352" y="18" font-size="12" font-weight="700" fill="#174f50" text-anchor="end">${move}</text>`;
      return {
        svg: `<svg viewBox="0 0 360 240" role="img" aria-label="${esc(move)}">${out}</svg>`,
        reads: [
          { k: bn ? 'ত্বরণ a' : 'Acceleration a', v: fmt(c.a), u: L, big: true },
          { k: bn ? 'লব্ধি বল ma' : 'Net force ma', v: fmt(c.net), u: Nn },
          { k: 'mg sinθ', v: fmt(c.along), u: Nn },
          { k: bn ? 'অভিলম্ব বল N = mg cosθ' : 'Normal force N = mg cosθ', v: fmt(c.N), u: Nn },
          { k: bn ? 'ওজন mg' : 'Weight mg', v: fmt(c.W), u: Nn },
        ],
        formula: Math.abs(c.a) < 1e-9
          ? `|F − mg sinθ| = ${fmt(Math.abs(c.D))} ≤ f = ${fmt(s.f)}  ⇒  a = 0`
          : `F ${c.D > 0 ? '−' : '+'} f − mg sinθ = ma  ⇒  a = (${fmt(s.F)} ${c.D > 0 ? '−' : '+'} ${fmt(c.fr)} − ${fmt(c.along)}) ÷ ${fmt(s.m)} = ${fmt(c.a)} ${L}`,
        note: bn ? 'θ = ০ হলে এটা বইয়ের F − f = ma। কোণ বাড়াও, দেখো mg sinθ বড় হয় আর N ছোট হয়।'
          : 'At θ = 0 this is the book\'s F − f = ma. Raise the angle: mg sinθ grows and N shrinks.',
      };
    },
  };

  // ======================================================================== 2. uniformly accelerated motion with a v–t graph
  SIMS.motion = {
    icon: '🚗',
    title: { bn: 'সমত্বরণ গতি: বেগ-সময় লেখচিত্র', en: 'Uniform acceleration: velocity–time graph' },
    controls: [
      { key: 'u', label: { bn: 'আদিবেগ u', en: 'Initial velocity u' }, min: 0, max: 40, step: 0.5, unit: { bn: 'মি/সে', en: 'm/s' } },
      { key: 'a', label: { bn: 'ত্বরণ a', en: 'Acceleration a' }, min: -5, max: 5, step: 0.1, unit: { bn: 'মি/সে²', en: 'm/s²' } },
      { key: 't', label: { bn: 'সময় t', en: 'Time t' }, min: 1, max: 30, step: 0.5, unit: { bn: 'সে', en: 's' } },
    ],
    defaults: { u: 0, a: 2, t: 10 },
    fromSolver(v) {
      const o = { u: v.u, a: v.a, t: v.t };
      if (o.u === undefined && v.v !== undefined && v.a === undefined) { o.u = v.v; o.a = 0; }   // speed = distance ÷ time
      if (o.a === undefined && v.v !== undefined && o.u !== undefined && o.t) o.a = (v.v - o.u) / o.t;
      if (o.t === undefined && v.s !== undefined && o.u !== undefined && o.a !== undefined) {
        o.t = Math.abs(o.a) < 1e-9 ? v.s / o.u : (-o.u + Math.sqrt(Math.max(o.u * o.u + 2 * o.a * v.s, 0))) / o.a;
      }
      return o;
    },
    calc(s) {
      const v = s.u + s.a * s.t, d = s.u * s.t + 0.5 * s.a * s.t * s.t;
      return { v, d, avg: d / s.t };
    },
    duration: (s) => clamp(s.t / 3, 2, 4),
    render(s, c, T, bn) {
      const tau = s.t * clamp(T / this.duration(s), 0, 1);
      const pos = (q) => s.u * q + 0.5 * s.a * q * q;
      let lo = 0, hi = 0;
      for (let i = 0; i <= 40; i++) { const p = pos(s.t * i / 40); lo = Math.min(lo, p); hi = Math.max(hi, p); }
      const span = Math.max(hi - lo, 1), carX = 24 + 300 * (pos(tau) - lo) / span;
      let out = `<rect width="360" height="262" fill="#fff"/>
        <rect x="8" y="30" width="344" height="34" rx="6" fill="#3d4b4b"/>
        <line x1="14" y1="47" x2="346" y2="47" stroke="#fde68a" stroke-width="2" stroke-dasharray="10 8"/>`;
      for (let i = 0; i <= 4; i++) {
        const xm = 24 + 300 * i / 4;
        out += `<line x1="${xm}" y1="64" x2="${xm}" y2="70" stroke="#5b6b6b"/><text x="${xm}" y="81" font-size="9.5" fill="#5b6b6b" text-anchor="middle">${digits(fmt(lo + span * i / 4, 0), bn)}${bn ? ' মি' : ' m'}</text>`;
      }
      out += `<g transform="translate(${carX} 37)"><rect x="-17" y="0" width="34" height="14" rx="4" fill="#f59e0b" stroke="#b45309"/>
        <rect x="-9" y="-6" width="16" height="8" rx="2" fill="#fcd34d" stroke="#b45309"/>
        <circle cx="-9" cy="15" r="4" fill="#1f2a2e"/><circle cx="9" cy="15" r="4" fill="#1f2a2e"/></g>
        <text x="8" y="20" font-size="11.5" font-weight="700" fill="#174f50">t = ${digits(fmt(tau, 1), bn)} ${bn ? 'সে' : 's'},  v = ${digits(fmt(s.u + s.a * tau, 1), bn)} ${bn ? 'মি/সে' : 'm/s'}</text>`;
      // v–t graph
      const gx = 40, gy = 236, gw = 300, gh = 132;
      const vmax = Math.max(Math.abs(s.u), Math.abs(c.v), 1), vmin = Math.min(0, s.u, c.v);
      const vtop = Math.max(0, s.u, c.v, 1);
      const Y = (v) => gy - gh * (v - vmin) / (vtop - vmin || vmax), X = (q) => gx + gw * q / s.t;
      out += `<polygon points="${X(0)},${Y(0)} ${X(0)},${Y(s.u)} ${X(s.t)},${Y(c.v)} ${X(s.t)},${Y(0)}" fill="#fef3c7" opacity=".6"/>
        <polygon points="${X(0)},${Y(0)} ${X(0)},${Y(s.u)} ${X(tau)},${Y(s.u + s.a * tau)} ${X(tau)},${Y(0)}" fill="#fde68a" opacity=".85"/>
        <line x1="${gx}" y1="${Y(0)}" x2="${gx + gw}" y2="${Y(0)}" stroke="#4b5b5b" stroke-width="1.3"/>
        <line x1="${gx}" y1="${gy}" x2="${gx}" y2="${gy - gh}" stroke="#4b5b5b" stroke-width="1.3"/>
        <text x="${gx + gw}" y="${Y(0) + 13}" font-size="11" fill="#4b5b5b" text-anchor="end">${bn ? 'সময় t (সে)' : 'time t (s)'}</text>
        <text x="${gx + 4}" y="${gy - gh + 2}" font-size="11" fill="#4b5b5b">${bn ? 'বেগ v (মি/সে)' : 'v (m/s)'}</text>
        <line x1="${X(0)}" y1="${Y(s.u)}" x2="${X(s.t)}" y2="${Y(c.v)}" stroke="#174f50" stroke-width="3"/>
        <circle cx="${X(tau)}" cy="${Y(s.u + s.a * tau)}" r="5" fill="#f59e0b" stroke="#fff" stroke-width="2"/>
        <text x="${gx - 5}" y="${Y(s.u) + 4}" font-size="10" fill="#174f50" text-anchor="end">${digits(fmt(s.u, 1), bn)}</text>
        <text x="${X(s.t) - 2}" y="${Y(c.v) - 7}" font-size="10.5" font-weight="700" fill="#174f50" text-anchor="end">${digits(fmt(c.v, 1), bn)}</text>
        <text x="${X(s.t / 2)}" y="${(Y(0) + Y(s.u + s.a * s.t / 2)) / 2 + 4}" font-size="10.5" font-weight="700" fill="#92400e" text-anchor="middle">${bn ? 'ক্ষেত্রফল = সরণ' : 'area = distance'}</text>`;
      return {
        svg: `<svg viewBox="0 0 360 262" role="img" aria-label="v-t graph">${out}</svg>`,
        reads: [
          { k: bn ? 'অতিক্রান্ত দূরত্ব s' : 'Distance s', v: fmt(c.d), u: bn ? 'মিটার' : 'm', big: true },
          { k: bn ? 'শেষবেগ v' : 'Final velocity v', v: fmt(c.v), u: bn ? 'মি/সে' : 'm/s' },
          { k: bn ? 'গড় বেগ' : 'Average velocity', v: fmt(c.avg), u: bn ? 'মি/সে' : 'm/s' },
        ],
        formula: `v = u + at = ${fmt(s.u)} + ${fmt(s.a)} × ${fmt(s.t)} = ${fmt(c.v)}<br>s = ut + ½at² = ${fmt(c.d)}`,
        note: bn ? 'লেখচিত্রের ঢাল = ত্বরণ, আর রেখার নিচের হলুদ ক্ষেত্রফল = অতিক্রান্ত দূরত্ব।' : 'The slope of the line is the acceleration; the yellow area under it is the distance.',
      };
    },
  };

  // ======================================================================== 3. free fall / thrown straight up
  SIMS.freefall = {
    icon: '🪨',
    title: { bn: 'মুক্তভাবে পড়ন্ত বস্তু', en: 'Free fall' },
    controls: [
      { key: 'mode', type: 'choice', label: { bn: 'কী হচ্ছে', en: 'Situation' }, options: [
        { v: 'drop', bn: 'ওপর থেকে পড়ছে', en: 'Falling down' }, { v: 'up', bn: 'খাড়া ওপরে ছোড়া', en: 'Thrown straight up' }] },
      { key: 'h', label: { bn: 'উচ্চতা h', en: 'Height h' }, min: 1, max: 200, step: 0.5, unit: { bn: 'মিটার', en: 'm' }, show: (s) => s.mode === 'drop' },
      { key: 'u', label: { bn: 'আদিবেগ u', en: 'Initial velocity u' }, min: 0, max: 50, step: 0.5, unit: { bn: 'মি/সে', en: 'm/s' } },
    ],
    defaults: { mode: 'drop', h: 19.6, u: 0 },
    fromSolver(v) {
      if (v.g !== undefined && v.g < 0) {             // the solver uses g = −9.8 for a body thrown upward
        let u = v.u;
        if (u === undefined && v.h !== undefined) u = Math.sqrt(2 * G * Math.abs(v.h));
        if (u === undefined && v.t !== undefined) u = G * v.t;
        return { mode: 'up', u, h: 19.6 };
      }
      let h = v.h, u = v.u || 0;
      if (h === undefined && v.t !== undefined) h = u * v.t + 0.5 * G * v.t * v.t;
      if (h === undefined && v.v !== undefined) h = (v.v * v.v - u * u) / (2 * G);
      return { mode: 'drop', h, u };
    },
    calc(s) {
      if (s.mode === 'up') return { hmax: s.u * s.u / (2 * G), tup: s.u / G, ttot: 2 * s.u / G, vhit: s.u };
      const v = Math.sqrt(s.u * s.u + 2 * G * s.h), t = (-s.u + v) / G;
      return { t, v };
    },
    duration: (s, c) => clamp(s.mode === 'up' ? c.ttot : c.t, 1.2, 4),
    render(s, c, T, bn) {
      const total = s.mode === 'up' ? c.ttot : c.t;
      const tau = total * clamp(T / this.duration(s, c), 0, 1);
      const H = s.mode === 'up' ? Math.max(c.hmax, 0.5) : s.h;
      const y = (q) => (s.mode === 'up' ? s.u * q - 0.5 * G * q * q : s.h - (s.u * q + 0.5 * G * q * q));   // height above the ground
      const top = 26, ground = 226, Yh = (h) => ground - (ground - top) * clamp(h / H, 0, 1);
      let out = `<rect width="360" height="246" fill="#fff"/><rect x="0" y="${ground}" width="360" height="20" fill="#d9ead3"/>`;
      if (s.mode === 'drop') out += `<rect x="20" y="${top + 8}" width="34" height="${ground - top - 8}" fill="#e6f2f1" stroke="#174f50"/>`;
      // height scale
      for (let i = 0; i <= 4; i++) {
        const hh = H * i / 4;
        out += `<line x1="96" y1="${Yh(hh)}" x2="102" y2="${Yh(hh)}" stroke="#5b6b6b"/><text x="93" y="${Yh(hh) + 3.5}" font-size="9.5" fill="#5b6b6b" text-anchor="end">${digits(fmt(hh, 1), bn)}</text>`;
      }
      out += `<line x1="102" y1="${top}" x2="102" y2="${ground}" stroke="#5b6b6b"/>`;
      // strobe dots every 1/8 of the flight, then the ball
      for (let i = 0; i <= 8; i++) { const q = total * i / 8; if (q <= tau) out += `<circle cx="125" cy="${Yh(y(q))}" r="3" fill="#f59e0b" opacity=".45"/>`; }
      out += `<circle cx="125" cy="${Yh(y(tau)) - 7}" r="8" fill="#f59e0b" stroke="#b45309" stroke-width="1.6"/>`;
      // height–time graph
      const gx = 172, gy = ground, gw = 174, gh = ground - top;
      let path = '';
      for (let i = 0; i <= 40; i++) { const q = total * i / 40; path += `${i ? 'L' : 'M'} ${gx + gw * i / 40} ${Yh(y(q))} `; }
      out += axes(gx, gy, gw, gh, bn ? 'সময় (সে)' : 'time (s)', bn ? 'উচ্চতা' : 'height');
      out += `<path d="${path}" fill="none" stroke="#174f50" stroke-width="2.6"/>
        <circle cx="${gx + gw * tau / (total || 1)}" cy="${Yh(y(tau))}" r="4.5" fill="#f59e0b" stroke="#fff" stroke-width="1.5"/>
        <text x="${gx + gw}" y="${top + 4}" font-size="11.5" font-weight="700" fill="#174f50" text-anchor="end">t = ${digits(fmt(tau, 2), bn)} ${bn ? 'সে' : 's'}</text>`;
      const ms = bn ? 'মি/সে' : 'm/s', sec = bn ? 'সেকেন্ড' : 's', m = bn ? 'মিটার' : 'm';
      if (s.mode === 'up') {
        return {
          svg: `<svg viewBox="0 0 360 246" role="img" aria-label="thrown up">${out}</svg>`,
          reads: [
            { k: bn ? 'সর্বোচ্চ উচ্চতা' : 'Maximum height', v: fmt(c.hmax), u: m, big: true },
            { k: bn ? 'সর্বোচ্চ উচ্চতায় উঠতে সময়' : 'Time to the top', v: fmt(c.tup), u: sec },
            { k: bn ? 'ফিরে আসতে মোট সময়' : 'Time to come back', v: fmt(c.ttot), u: sec },
          ],
          formula: `v² = u² − 2gh ⇒ h = u² ÷ 2g = ${fmt(s.u)}² ÷ (2 × 9.8) = ${fmt(c.hmax)}<br>v = u − gt ⇒ t = u ÷ g = ${fmt(c.tup)}`,
          note: bn ? 'সর্বোচ্চ বিন্দুতে বেগ শূন্য। ওঠা আর নামার সময় সমান।' : 'At the top the velocity is zero. Going up and coming down take the same time.',
        };
      }
      return {
        svg: `<svg viewBox="0 0 360 246" role="img" aria-label="free fall">${out}</svg>`,
        reads: [
          { k: bn ? 'মাটিতে পড়তে সময় t' : 'Time to reach the ground t', v: fmt(c.t), u: sec, big: true },
          { k: bn ? 'মাটিতে পড়ার মুহূর্তে বেগ v' : 'Speed on hitting the ground v', v: fmt(c.v), u: ms },
          { k: bn ? 'অভিকর্ষজ ত্বরণ g' : 'Gravity g', v: '9.8', u: bn ? 'মি/সে²' : 'm/s²' },
        ],
        formula: `h = ut + ½gt²,  v² = u² + 2gh ⇒ v = √(${fmt(s.u)}² + 2 × 9.8 × ${fmt(s.h)}) = ${fmt(c.v)}`,
        note: bn ? 'বিন্দুগুলো সমান সময় পরপর বলের অবস্থান। নিচে নামতে নামতে ফাঁক বাড়ছে, কারণ বেগ বাড়ছে।' : 'The dots are the ball at equal time steps. The gaps grow because the ball speeds up.',
      };
    },
  };

  // ======================================================================== 4. Ohm's law, series and parallel
  SIMS.ohm = {
    icon: '💡',
    title: { bn: 'ওহমের সূত্র: সিরিজ ও প্যারালাল বর্তনী', en: "Ohm's law: series and parallel circuits" },
    controls: [
      { key: 'mode', type: 'choice', label: { bn: 'বর্তনী', en: 'Circuit' }, options: [
        { v: 'one', bn: 'একটি রোধ', en: 'One resistor' }, { v: 'series', bn: 'সিরিজ', en: 'Series' }, { v: 'parallel', bn: 'প্যারালাল', en: 'Parallel' }] },
      { key: 'V', label: { bn: 'বিভব পার্থক্য V', en: 'Voltage V' }, min: 1, max: 240, step: 1, unit: { bn: 'ভোল্ট', en: 'V' } },
      { key: 'R1', label: { bn: 'রোধ R₁', en: 'Resistance R₁' }, min: 1, max: 500, step: 1, unit: { bn: 'ওহম', en: 'Ω' } },
      { key: 'R2', label: { bn: 'রোধ R₂', en: 'Resistance R₂' }, min: 1, max: 500, step: 1, unit: { bn: 'ওহম', en: 'Ω' }, show: (s) => s.mode !== 'one' },
    ],
    defaults: { mode: 'one', V: 12, R1: 6, R2: 12 },
    fromSolver(v) {
      let { V, I, R, P } = v;
      if (R === undefined && V !== undefined && I) R = V / I;
      if (R === undefined && V !== undefined && P) R = V * V / P;
      if (R === undefined && I && P) R = P / (I * I);
      if (V === undefined && I !== undefined && R !== undefined) V = I * R;
      if (V === undefined && P !== undefined && R !== undefined) V = Math.sqrt(P * R);
      return { mode: 'one', V, R1: R, R2: 12 };
    },
    calc(s) {
      const Req = s.mode === 'one' ? s.R1 : s.mode === 'series' ? s.R1 + s.R2 : (s.R1 * s.R2) / (s.R1 + s.R2);
      const I = s.V / Req, P = s.V * I;
      const I1 = s.mode === 'parallel' ? s.V / s.R1 : I, I2 = s.mode === 'parallel' ? s.V / s.R2 : I;
      return { Req, I, P, I1, I2, V1: I1 * s.R1, V2: I2 * s.R2 };
    },
    duration: () => Infinity,   // electrons keep flowing while it plays
    render(s, c, T, bn) {
      const speed = (i) => 18 + 38 * Math.log10(1 + 9 * clamp(i, 0, 10) / 10) * 2;   // px per second, grows with current
      const glow = (p) => clamp(Math.log10(1 + p) / 3.2, 0.06, 1);
      // loop path: battery on the left, resistors on the top (series) or two branches (parallel)
      const L = 40, R = 300, Tp = 34, B = 140;
      const res = (x, y, label, p, vert) => {
        const g = glow(p), fill = `rgba(245,158,11,${0.25 + 0.75 * g})`;
        return vert
          ? `<rect x="${x - 9}" y="${y - 22}" width="18" height="44" rx="4" fill="${fill}" stroke="#b45309" stroke-width="1.6"/><text x="${x + 14}" y="${y + 4}" font-size="11.5" font-weight="700" fill="#92400e">${label}</text>`
          : `<rect x="${x - 24}" y="${y - 9}" width="48" height="18" rx="4" fill="${fill}" stroke="#b45309" stroke-width="1.6"/><text x="${x}" y="${y - 14}" font-size="11.5" font-weight="700" fill="#92400e" text-anchor="middle">${label}</text>`;
      };
      const dotsOn = (pts, cur) => {
        let len = 0; const seg = [];
        for (let i = 1; i < pts.length; i++) { const d = Math.hypot(pts[i][0] - pts[i - 1][0], pts[i][1] - pts[i - 1][1]); seg.push(d); len += d; }
        let o = ''; const gap = 26, shift = (T * speed(cur)) % gap;
        for (let d = shift; d < len; d += gap) {
          let k = 0, r = d; while (k < seg.length - 1 && r > seg[k]) { r -= seg[k]; k++; }
          const f = seg[k] ? r / seg[k] : 0, x = pts[k][0] + (pts[k + 1][0] - pts[k][0]) * f, y = pts[k][1] + (pts[k + 1][1] - pts[k][1]) * f;
          o += `<circle cx="${x}" cy="${y}" r="3" fill="#1d6fa5"/>`;
        }
        return o;
      };
      let out = `<rect width="360" height="282" fill="#fff"/>`;
      const wire = (d) => `<path d="${d}" fill="none" stroke="#174f50" stroke-width="3" stroke-linejoin="round"/>`;
      // conventional current: from + (top of the battery) clockwise
      if (s.mode === 'parallel') {
        out += wire(`M ${L} ${B} L ${L} ${Tp} L ${R} ${Tp} L ${R} ${B} L ${L} ${B}`) + wire(`M ${(L + R) / 2 + 20} ${Tp} L ${(L + R) / 2 + 20} ${B}`);
        out += res((L + R) / 2 + 20, (Tp + B) / 2, 'R₁', c.I1 * c.I1 * s.R1, true) + res(R, (Tp + B) / 2, 'R₂', c.I2 * c.I2 * s.R2, true);
        out += dotsOn([[L, (Tp + B) / 2], [L, Tp], [(L + R) / 2 + 20, Tp]], c.I);
        out += dotsOn([[(L + R) / 2 + 20, Tp], [(L + R) / 2 + 20, B]], c.I1) + dotsOn([[(L + R) / 2 + 20, Tp], [R, Tp], [R, B], [(L + R) / 2 + 20, B]], c.I2);
        out += dotsOn([[(L + R) / 2 + 20, B], [L, B], [L, (Tp + B) / 2]], c.I);
      } else {
        out += wire(`M ${L} ${B} L ${L} ${Tp} L ${R} ${Tp} L ${R} ${B} L ${L} ${B}`);
        if (s.mode === 'series') out += res(130, Tp, 'R₁', c.I * c.I * s.R1) + res(230, Tp, 'R₂', c.I * c.I * s.R2);
        else out += res(180, Tp, 'R', c.P);
        out += dotsOn([[L, (Tp + B) / 2], [L, Tp], [R, Tp], [R, B], [L, B], [L, (Tp + B) / 2]], c.I);
      }
      // battery (long plate = +), ammeter
      out += `<rect x="${L - 16}" y="${(Tp + B) / 2 - 12}" width="32" height="24" fill="#fff"/>
        <line x1="${L - 14}" y1="${(Tp + B) / 2 - 6}" x2="${L + 14}" y2="${(Tp + B) / 2 - 6}" stroke="#1f2a2e" stroke-width="3"/>
        <line x1="${L - 8}" y1="${(Tp + B) / 2 + 4}" x2="${L + 8}" y2="${(Tp + B) / 2 + 4}" stroke="#1f2a2e" stroke-width="5"/>
        <text x="${L + 20}" y="${(Tp + B) / 2 + 2}" font-size="12" font-weight="700" fill="#174f50">${digits(fmt(s.V, 0), bn)} ${bn ? 'ভো' : 'V'}</text>
        <circle cx="${(L + 110) / 2 + 20}" cy="${B}" r="13" fill="#fff" stroke="#174f50" stroke-width="2"/><text x="${(L + 110) / 2 + 20}" y="${B + 4.5}" font-size="12" font-weight="800" fill="#174f50" text-anchor="middle">A</text>
        <text x="${(L + 110) / 2 + 38}" y="${B + 20}" font-size="11.5" font-weight="700" fill="#1d6fa5">I = ${digits(fmt(c.I, 3), bn)} ${bn ? 'অ্যা' : 'A'}</text>`;
      // I–V graph for the whole circuit
      const gx = 44, gy = 258, gw = 290, gh = 78, Vmax = Math.max(240, s.V), Imax = Vmax / c.Req;
      out += axes(gx, gy, gw, gh, bn ? 'V (ভোল্ট)' : 'V (volt)', bn ? 'I (অ্যাম্পিয়ার)' : 'I (A)');
      out += `<line x1="${gx}" y1="${gy}" x2="${gx + gw}" y2="${gy - gh}" stroke="#174f50" stroke-width="2.4"/>
        <circle cx="${gx + gw * s.V / Vmax}" cy="${gy - gh * c.I / Imax}" r="5" fill="#f59e0b" stroke="#fff" stroke-width="2"/>
        <text x="${gx + gw * 0.55}" y="${gy - gh * 0.55 + 18}" font-size="10.5" fill="#174f50">${bn ? 'ঢাল = ১/R' : 'slope = 1/R'}</text>`;
      const A = bn ? 'অ্যাম্পিয়ার' : 'A', W = bn ? 'ওয়াট' : 'W', O = bn ? 'ওহম' : 'Ω', Vu = bn ? 'ভোল্ট' : 'V';
      const reads = [{ k: bn ? 'প্রবাহ I' : 'Current I', v: fmt(c.I, 3), u: A, big: true }, { k: bn ? 'ক্ষমতা P = VI' : 'Power P = VI', v: fmt(c.P), u: W }];
      let formula = `I = V ÷ R = ${fmt(s.V)} ÷ ${fmt(c.Req)} = ${fmt(c.I, 3)} ${bn ? 'অ্যা' : 'A'}`;
      if (s.mode === 'series') {
        reads.push({ k: bn ? 'তুল্য রোধ' : 'Equivalent R', v: fmt(c.Req), u: O }, { k: bn ? 'R₁ ও R₂ এর বিভব' : 'V across R₁, R₂', v: `${fmt(c.V1, 1)}, ${fmt(c.V2, 1)}`, u: Vu });
        formula = `R = R₁ + R₂ = ${fmt(c.Req)} ${O}<br>` + formula;
      } else if (s.mode === 'parallel') {
        reads.push({ k: bn ? 'তুল্য রোধ' : 'Equivalent R', v: fmt(c.Req), u: O }, { k: bn ? 'I₁ ও I₂' : 'I₁ and I₂', v: `${fmt(c.I1, 2)}, ${fmt(c.I2, 2)}`, u: A });
        formula = `1/R = 1/R₁ + 1/R₂ ⇒ R = ${fmt(c.Req)} ${O}<br>` + formula;
      } else reads.push({ k: bn ? 'রোধ R' : 'Resistance R', v: fmt(s.R1), u: O });
      return {
        svg: `<svg viewBox="0 0 360 282" role="img" aria-label="circuit">${out}</svg>`, reads, formula,
        note: bn ? 'নীল বিন্দুগুলো প্রবাহ, যত দ্রুত তত বেশি প্রবাহ। রোধ যত উজ্জ্বল, তাতে তত বেশি ক্ষমতা খরচ হচ্ছে।'
          : 'The blue dots are the current: faster means more current. A brighter resistor uses more power.',
      };
    },
  };

  // ======================================================================== 5. quadratic graph y = ax² + bx + c
  SIMS.quadratic = {
    icon: '📈',
    title: { bn: 'দ্বিঘাত লেখচিত্র: y = ax² + bx + c', en: 'Quadratic graph: y = ax² + bx + c' },
    controls: [
      { key: 'a', label: { bn: 'a', en: 'a' }, min: -3, max: 3, step: 0.1 },
      { key: 'b', label: { bn: 'b', en: 'b' }, min: -10, max: 10, step: 0.5 },
      { key: 'c', label: { bn: 'c', en: 'c' }, min: -12, max: 12, step: 0.5 },
    ],
    defaults: { a: 1, b: -5, c: 6 },
    fromSolver: (v) => ({ a: v.a, b: v.b, c: v.c }),
    view(s) {       // the window is fixed at the start (and on reset) so the curve moves on a still grid
      const a = Math.abs(s.a) < 1e-9 ? 0 : s.a, h = a ? -s.b / (2 * a) : 0, k = a ? s.c - s.b * s.b / (4 * a) : s.c;
      const cx = Math.abs(h) > 6 ? Math.round(h) : 0, cy = Math.abs(k) > 8 ? Math.round(k) : 0;
      return { x0: cx - 8, x1: cx + 8, y0: cy - 11, y1: cy + 11 };
    },
    calc(s) {
      const a = Math.abs(s.a) < 1e-9 ? 0 : s.a, D = s.b * s.b - 4 * a * s.c;
      if (!a) return { line: true, D, roots: s.b ? [-s.c / s.b] : [] };
      const h = -s.b / (2 * a), k = s.c - s.b * s.b / (4 * a);
      const roots = D > 1e-9 ? [(-s.b - Math.sqrt(D)) / (2 * a), (-s.b + Math.sqrt(D)) / (2 * a)].sort((p, q) => p - q) : Math.abs(D) <= 1e-9 ? [h] : [];
      return { D, h, k, roots };
    },
    duration: () => 0,
    render(s, c, T, bn, st) {
      const v = st.view || (st.view = this.view(s));
      const W = 360, H = 270, X = (x) => 14 + (W - 28) * (x - v.x0) / (v.x1 - v.x0), Y = (y) => H - 14 - (H - 28) * (y - v.y0) / (v.y1 - v.y0);
      let out = `<rect width="${W}" height="${H}" fill="#fff"/>`;
      for (let x = Math.ceil(v.x0); x <= v.x1; x++) out += `<line x1="${X(x)}" y1="14" x2="${X(x)}" y2="${H - 14}" stroke="${x === 0 ? '#4b5b5b' : '#edf2f1'}" stroke-width="${x === 0 ? 1.4 : 1}"/>`;
      for (let y = Math.ceil(v.y0); y <= v.y1; y++) out += `<line x1="14" y1="${Y(y)}" x2="${W - 14}" y2="${Y(y)}" stroke="${y === 0 ? '#4b5b5b' : '#edf2f1'}" stroke-width="${y === 0 ? 1.4 : 1}"/>`;
      for (let x = Math.ceil(v.x0 / 2) * 2; x <= v.x1; x += 2) if (x) out += `<text x="${X(x)}" y="${clamp(Y(0) + 12, 24, H - 4)}" font-size="9.5" fill="#5b6b6b" text-anchor="middle">${digits(x, bn)}</text>`;
      for (let y = Math.ceil(v.y0 / 2) * 2; y <= v.y1; y += 2) if (y) out += `<text x="${clamp(X(0) - 4, 24, W - 4)}" y="${Y(y) + 3}" font-size="9.5" fill="#5b6b6b" text-anchor="end">${digits(y, bn)}</text>`;
      out += `<text x="${W - 16}" y="${clamp(Y(0) - 5, 22, H - 18)}" font-size="11" font-weight="700" fill="#4b5b5b" text-anchor="end">x</text><text x="${clamp(X(0) + 5, 18, W - 20)}" y="24" font-size="11" font-weight="700" fill="#4b5b5b">y</text>`;
      let path = '', on = false;
      for (let i = 0; i <= 240; i++) {
        const x = v.x0 + (v.x1 - v.x0) * i / 240, y = s.a * x * x + s.b * x + s.c, py = Y(y);
        if (py < -400 || py > H + 400) { on = false; continue; }
        path += `${on ? 'L' : 'M'} ${X(x).toFixed(1)} ${py.toFixed(1)} `; on = true;
      }
      out += `<clipPath id="bsq"><rect x="14" y="14" width="${W - 28}" height="${H - 28}"/></clipPath><g clip-path="url(#bsq)">`;
      if (!c.line) out += `<line x1="${X(c.h)}" y1="14" x2="${X(c.h)}" y2="${H - 14}" stroke="#b45309" stroke-width="1.3" stroke-dasharray="5 5"/>`;
      out += `<path d="${path}" fill="none" stroke="#174f50" stroke-width="3"/>`;
      if (!c.line) out += `<circle cx="${X(c.h)}" cy="${Y(c.k)}" r="5" fill="#1d6fa5" stroke="#fff" stroke-width="2"/>`;
      c.roots.forEach((r) => { out += `<circle cx="${X(r)}" cy="${Y(0)}" r="6" fill="#f59e0b" stroke="#fff" stroke-width="2"/>`; });
      out += `</g>`;
      c.roots.forEach((r, i) => { out += `<text x="${clamp(X(r), 30, W - 30)}" y="${clamp(Y(0) + (i ? -10 : 24), 28, H - 6)}" font-size="11" font-weight="700" fill="#92400e" text-anchor="middle">x = ${digits(fmt(r), bn)}</text>`; });
      const term = (k, v, first) => {
        if (Math.abs(k) < 1e-9) return '';
        const n = Math.abs(k), body = v && Math.abs(n - 1) < 1e-9 ? v : fmt(n) + v;
        return first ? (k < 0 ? '−' : '') + body : ` ${k < 0 ? '−' : '+'} ${body}`;
      };
      const eq = 'y = ' + ((term(s.a, 'x²', true) + term(s.b, 'x', !s.a) + term(s.c, '', !s.a && !s.b)).trim() || '0');
      out += `<text x="20" y="${H - 20}" font-size="12" font-weight="700" fill="#174f50" paint-order="stroke" stroke="#fff" stroke-width="3">${digits(eq, bn)}</text>`;
      const kind = c.line ? (bn ? 'a = ০, তাই এটা সরলরেখা' : 'a = 0, so it is a straight line')
        : c.D > 1e-9 ? (bn ? 'D > ০: দুটি ভিন্ন বাস্তব মূল (x-অক্ষকে দুই বিন্দুতে ছেদ)' : 'D > 0: two real roots (cuts the x-axis twice)')
          : Math.abs(c.D) <= 1e-9 ? (bn ? 'D = ০: দুটি সমান মূল (x-অক্ষকে স্পর্শ করে)' : 'D = 0: equal roots (touches the x-axis)')
            : (bn ? 'D < ০: কোনো বাস্তব মূল নেই (x-অক্ষকে ছেদ করে না)' : 'D < 0: no real roots (never meets the x-axis)');
      return {
        svg: `<svg viewBox="0 0 ${W} ${H}" role="img" aria-label="${esc(eq)}">${out}</svg>`,
        reads: [
          { k: bn ? 'মূল (x-অক্ষ ছেদবিন্দু)' : 'Roots (x-intercepts)', v: c.roots.length ? c.roots.map((r) => fmt(r)).join(', ') : (bn ? 'বাস্তব মূল নেই' : 'none'), u: '', big: true },
          { k: bn ? 'নিশ্চায়ক D = b² − 4ac' : 'Discriminant D = b² − 4ac', v: fmt(c.D), u: '' },
          { k: bn ? 'শীর্ষবিন্দু' : 'Vertex', v: c.line ? '—' : `(${fmt(c.h)}, ${fmt(c.k)})`, u: '' },
        ],
        formula: `x = (−b ± √D) ÷ 2a`,
        note: `<b>${kind}</b>. ${bn ? 'a ধনাত্মক হলে বক্ররেখা ওপরে খোলে, ঋণাত্মক হলে নিচে।' : 'If a is positive the curve opens up; if negative, down.'}`,
      };
    },
  };

  // Type-specific concept labs; these are explorations, not full exam simulators.
  SIMS.trig_height = {
    icon: '△', title: {bn:'ছায়া ও উন্নতি কোণ থেকে উচ্চতা',en:'Height from shadow and angle'},
    controls:[{key:'distance',label:{bn:'ছায়ার দৈর্ঘ্য (m)',en:'Shadow length (m)'},min:1,max:50,step:1},{key:'angle',label:{bn:'উন্নতি কোণ (°)',en:'Elevation angle (°)'},min:5,max:80,step:1}],
    defaults:{distance:12,angle:45},fromSolver:v=>({distance:v.distance,angle:v.angle}),
    calc:s=>({height:s.distance*Math.tan(rad(s.angle))}),duration:()=>0,
    render(s,c,T,bn){const scale=Math.min(260/s.distance,190/c.height),x=40+s.distance*scale,y=230-c.height*scale;return {
      svg:`<svg viewBox="0 0 360 270" role="img" aria-label="Right triangle showing height and shadow"><path d="M40 230 L${x} 230 L${x} ${y} Z" fill="#e6f1e8" stroke="#226d54" stroke-width="3"/><path d="M${x-12} 230 v-12 h12" fill="none" stroke="#226d54"/><text x="40" y="252" font-size="13">${fmt(s.distance)} m shadow</text><text x="${x+6}" y="${(y+230)/2}" font-size="12">h</text><text x="65" y="217" font-size="12">${s.angle}°</text></svg>`,
      reads:[{k:bn?'উচ্চতা':'Height',v:fmt(c.height),u:'m',big:true}],formula:'h = d × tan(θ)',note:bn?'একই ছায়ার দৈর্ঘ্যে কোণ বাড়লে উচ্চতা বাড়ে। সমতল ভূমি ও উল্লম্ব বস্তু ধরা হয়েছে।':'At the same shadow length, increasing the angle increases height. Assumes level ground and a vertical object.'};}
  };
  SIMS.mole_mass = {
    icon:'⚗',title:{bn:'ভর, মোল ও কণার সংখ্যা',en:'Mass, moles and particle count'},
    controls:[{key:'mass',label:{bn:'ভর (g)',en:'Mass (g)'},min:1,max:100,step:1},{key:'molar',label:{bn:'মোলার ভর (g/mol)',en:'Molar mass (g/mol)'},min:1,max:100,step:1}],
    defaults:{mass:18,molar:18},fromSolver:v=>({mass:v.mass,molar:v.molar}),
    calc:s=>({moles:s.mass/s.molar,particles:s.mass/s.molar*6.02214076}),duration:()=>0,
    render(s,c,T,bn){const fill=Math.min(170,c.moles*40);return {
      svg:`<svg viewBox="0 0 360 270" role="img" aria-label="Conceptual mole quantity indicator, not a volume scale"><path d="M110 40 V220 H250 V40" fill="#f0f6fa" stroke="#3b6684" stroke-width="3"/><rect x="113" y="${218-fill}" width="134" height="${fill}" fill="#7fc3bd"/><text x="180" y="245" text-anchor="middle" font-size="12">Conceptual quantity · not volume</text><text x="180" y="100" text-anchor="middle" font-size="20">${fmt(c.moles)} mol</text></svg>`,
      reads:[{k:bn?'মোল সংখ্যা':'Amount',v:fmt(c.moles),u:'mol',big:true},{k:bn?'কণার সংখ্যা':'Particles',v:fmt(c.particles)+' × 10²³',u:''}],formula:'n = m / M; N = n × Nₐ',note:bn?'পদার্থ বদলালে মোলার ভরও বদলায়। এটি কণার হিসাব, তরলের আয়তনের মডেল নয়।':'Changing the substance changes molar mass. This models particle counts, not liquid volume.'};}
  };

  // ======================================================================== the shared component
  // Coordinates identify the same atoms at both ends. Lines show connectivity only.
  function matchReaction(text){return window.ReactionLab?.match(text)||null}
  SIMS.reaction={icon:'⚗',title:{bn:'রাসায়নিক বিক্রিয়া',en:'Chemical reactions'}};
  // Find continuous dark strokes in a downsampled, upright textbook crop.
  function inspectFigure(img,raw){
    const scale=200/Math.max(img.naturalWidth,img.naturalHeight);
    const canvas=document.createElement('canvas'),w=canvas.width=Math.max(1,Math.round(scale*img.naturalWidth)),h=canvas.height=Math.max(1,Math.round(scale*img.naturalHeight));
    const ctx=canvas.getContext('2d');
    ctx.fillStyle='white';ctx.fillRect(0,0,w,h);ctx.drawImage(img,0,0,w,h);
    const rgb=ctx.getImageData(0,0,w,h).data;
    const gray=Uint8Array.from({length:w*h},(_,i)=>(rgb[4*i]+rgb[4*i+1]+rgb[4*i+2])/3);
    const threshold=gray.reduce((a,b)=>a+b,0)/gray.length-29;
    const ink=(x,y)=>x>=0&&x<w&&y>=0&&y<h&&gray[y*w+x]<threshold;
    let best=0,angle=0;
    const horizontals=[],verticals=[];
    for(let deg=-60;deg<=60;deg+=2){
      if(deg && Math.abs(deg)<10)continue;
      const slope=Math.tan(rad(deg));
      for(let b=Math.min(0,-Math.ceil(w*slope));b<h+Math.max(0,-Math.floor(w*slope));b++){
        let first=-1,last=-10,count=0;
        for(let x=0;x<w;x++){
          const y=Math.round(b+slope*x);
          if(!ink(x,y)&&!ink(x,y+1))continue;
          if(x-last>3){first=x;count=0}
          last=x;count++;
          if(count<0.82*(x-first+1))continue;
          if(!deg && count>0.32*w && horizontals.at(-1)!==b)horizontals.push(b);
          if(deg && count>best && count>0.28*w){best=count;angle=Math.abs(deg)}
        }
      }
    }
    for(let x=0;x<w;x++){
      let run=0;
      for(let y=0;y<h;y++){
        run=ink(x,y)?run+1:0;
        if(run>h*.3){verticals.push(x);break}
      }
    }
    const text=String(raw).normalize('NFKC').replace(/[০-৯]/g,c=>BN.indexOf(c));
    function unique(unit){
      const all=[...text.matchAll(new RegExp('(?<![\\d.,+−-])(\\d+(?:\\.\\d+)?)\\s*(?:'+unit+')(?![a-z])','gi'))];
      return all.length===1?Number(all[0][1]):null;
    }
    const mass=unique('kg|কেজি'),theta=unique('°|degrees?|ডিগ্রি'),V=unique('V|volts?|ভোল্ট'),R=unique('Ω|ohms?|ওহম');
    const rectangle=horizontals.at(-1)-horizontals[0]>h*.2 && verticals.at(-1)-verticals[0]>w*.25;
    const slopeText=/incline|slope|ঢালু|নততল|হেলানো/i.test(text);
    const circuitText=/circuit|resist(or|ance)|বর্তনী|রোধ/i.test(text);
    const slope=angle && horizontals.length && !rectangle;
    if((slope||slopeText)&&!(circuitText||V||R)){
      const values={};
      if(mass>0 && mass<=20)values.m=mass;
      if(theta!==null && theta<=60)values.theta=theta;
      return {id:'incline',values,angle:slope?angle:0};
    }
    if((rectangle&&(V||R||circuitText)) || (circuitText && (V||R)) || (V && R)){
      const values={};
      if(V>0&&V<=240)values.V=V;
      if(R>0&&R<=500)values.R1=R;
      return {id:'ohm',values,rectangle};
    }
    return null;
  }
  function readFigure(img){
    const panel=img.closest('.figure-lab');
    if(!panel||panel.dataset.read)return;
    panel.dataset.read='1';
    const bn=panel.dataset.lang==='bn',select=panel.querySelector('select'),note=panel.querySelector('p');
    let guess;
    try{guess=inspectFigure(img,panel.dataset.text)}catch{}
    if(!guess){
      note.textContent=bn?'চিত্রটি নিশ্চিতভাবে চেনা যায়নি। শুধু চিত্রটি কেটে আবার চেষ্টা করো অথবা মডেল বেছে নাও।':'No clear match. Crop to one diagram or select a model manually.';
      return;
    }
    if(select.value)return;
    panel.open=true;
    const evidence=guess.angle?(bn?'তির্যক রেখা ও ভূমি':'Diagonal and baseline'):guess.rectangle?(bn?'আয়তাকার রেখা':'Rectangular lines'):(bn?'প্রশ্নের লেখা':'Question text');
    const labels=Object.entries(guess.values).map(([key,value])=>({theta:value+'°',m:value+' kg',V:value+' V',R1:value+' Ω'})[key]);
    note.textContent=[evidence,...labels].join(' · ')+(bn?'। মডেলটি মিলিয়ে দেখো। অন্য মানগুলো উদাহরণ।':' — Check the suggested model. Other values are examples.');
    select.value=guess.id;
    const el=select.nextElementSibling;
    const instance=mount(el,guess.id,null,el.dataset.language);
    for(const [k,v] of Object.entries(guess.values)){
      instance.set(k,v);
    }
    for(const input of el.querySelectorAll('input[type=range]')){
      const value=guess.values[input.dataset.key];
      if(value===undefined)continue;
      input.min=Math.min(Number(input.min),value);
      input.step='any';
      input.value=value;
    }
  }
  document.addEventListener('load',e=>{
    if(e.target.matches?.('img.lab-reference'))readFigure(e.target);
  },true);

  function figurePanel(bn,photo,text=""){
    const options=['incline','ohm','motion','freefall','reaction'].map(id=>`<option value="${id}">${SIMS[id].title[bn?'bn':'en']}</option>`).join('');
    return `<details class="figure-lab" data-lang="${bn?'bn':'en'}" data-text="${esc(text)}"><summary>${bn?'চিত্রের সঙ্গে মডেল মিলিয়ে দেখো':'Compare figure with a model'}</summary>
    <p>${bn?'ছবির লেবেল দেখে মডেল বেছে নাও। স্লাইডারে নিজে মান বসাও।':'Choose a model and manually match the sliders to the labels in your photo.'}</p>
    <img class="lab-reference" src="${esc(photo)}" alt="Question figure"><select aria-label="Model"><option value="">${bn?'মডেল বেছে নাও':'Choose model'}</option>${options}</select><div data-language="${bn?'bn':'en'}"></div></details>`;
  }
  document.addEventListener('change',e=>{
    if(!e.target.matches('.figure-lab select'))return;
    const panel=e.target.closest('.figure-lab');
    panel.querySelector('p').textContent=panel.dataset.lang==='bn'?'ছবির সঙ্গে মানগুলো মিলিয়ে নাও।':'Check all example values against your figure.';
    const el=e.target.nextElementSibling;
    el.replaceChildren();
    if(e.target.value)mount(el,e.target.value,null,el.dataset.language);
  });

  function mount(el, id, values, lang, key) {
    if(id==='reaction')return window.ReactionLab.mount(el,values,lang);
    const sim = SIMS[id];
    if (!sim || !el) return null;
    if (typeof sim.mount === 'function') return sim.mount(el, values, lang); // a lab with its own layout (reaction-types.js)
    const bn = lang !== 'en';
    const L = (o) => (o && typeof o === 'object' ? (bn ? o.bn : o.en) : o || '');
    const fromAnswer = values && typeof values === 'object' && Object.keys(values).length > 0;
    let start = { ...sim.defaults };
    if (fromAnswer) {
      const got = sim.fromSolver({ ...values }) || {};
      Object.keys(got).forEach((k) => { if (got[k] !== undefined && got[k] !== null && (typeof got[k] === 'string' || isFinite(got[k]))) start[k] = got[k]; });
    }
    // widen a slider when the question's number is outside its usual range
    const ranges = {};
    sim.controls.forEach((ct) => {
      if (ct.type === 'choice' || ct.type === 'text') return;
      const v = start[ct.key];
      let { min, max } = ct;
      if (typeof v === 'number') {
        if (v > max) max = Math.ceil(v * 1.5 / ct.step) * ct.step;
        if (v < min) min = Math.floor((v < 0 ? v * 1.5 : v) / ct.step) * ct.step;
      }
      ranges[ct.key] = { min, max };
    });
    const st = { s: { ...start }, playing: false, T: 0, t0: 0, raf: 0 };
    if (key && saved.has(key)) Object.assign(st.s, saved.get(key));
    // when not playing, show the finished motion (the answer's moment); Play runs it from the start
    const endT = () => { const d = sim.duration(st.s, sim.calc(st.s)); return isFinite(d) ? d : 0; };
    st.T = endT();

    el.innerHTML = `
      <div class="bsim" data-sim="${id}">
        <div class="bsim-head"><span class="bsim-ico" aria-hidden="true">${sim.icon}</span>
          <span class="bsim-title">${esc(L(sim.title))}</span>
          <button type="button" class="bsim-btn" data-act="reset">↺ ${bn ? 'রিসেট' : 'Reset'}</button></div>
        <div class="bsim-body">
          <div class="bsim-stage" aria-live="off"></div>
          <div class="bsim-side">
            ${fromAnswer && id !== 'reaction' ? `<div class="bsim-match">✓ ${bn ? 'শুরুতে তোমার প্রশ্নের মানগুলোই বসানো আছে' : 'Starts with the numbers from your question'}</div>` : ''}
            <div class="bsim-reads"></div>
            <div class="bsim-ctls"></div>
            <div class="bsim-formula"></div>
            <div class="bsim-note"></div>
          </div>
        </div>
        ${sim.duration(st.s, sim.calc(st.s)) ? `<div class="bsim-foot"><button type="button" class="bsim-play" data-act="play">▶ ${bn ? 'চালাও' : 'Play'}</button>
          <span class="bsim-note">${bn ? 'স্লাইডার টানো, ছবি আর মান সাথে সাথে বদলাবে।' : 'Drag a slider: the drawing and numbers change at once.'}</span></div>`
          : `<div class="bsim-foot"><span class="bsim-note">${bn ? 'স্লাইডার টানো, লেখচিত্র সাথে সাথে বদলাবে।' : 'Drag a slider: the graph changes at once.'}</span></div>`}
      </div>`;
    const root = el.querySelector('.bsim');
    const $ = (q) => root.querySelector(q);
    const ctlBox = $('.bsim-ctls');

    function buildControls() {
      ctlBox.innerHTML = sim.controls.map((ct) => {
        if (ct.show && !ct.show(st.s)) return '';
        if (ct.type === 'choice') {
          return `<div class="bsim-chips" role="group" aria-label="${esc(L(ct.label))}">${ct.options.map((o) =>
            `<button type="button" class="bsim-chip" data-key="${ct.key}" data-v="${o.v}" aria-pressed="${st.s[ct.key] === o.v}">${esc(bn ? o.bn : o.en)}</button>`).join('')}</div>`;
        }
        if (ct.type === 'text') {
          return `<div class="bsim-ctl"><span class="bsim-ctl-top"><span>${esc(L(ct.label))}</span></span>
            <span style="display:flex;gap:6px;"><input type="text" data-text-key="${ct.key}" value="${esc(st.s[ct.key] || '')}"
              placeholder="${esc(ct.placeholder || '')}" style="flex:1;min-width:0;padding:8px 10px;border-radius:10px;border:1px solid #B9CBD8;font-size:14px;">
            <button type="button" class="bsim-btn" data-text-apply="${ct.key}">${bn ? 'দেখাও' : 'Show'}</button></span></div>`;
        }
        const r = ranges[ct.key];
        return `<label class="bsim-ctl"><span class="bsim-ctl-top"><span>${esc(L(ct.label))}</span><b data-out="${ct.key}"></b></span>
          <input type="range" data-key="${ct.key}" min="${r.min}" max="${r.max}" step="${ct.step}" value="${st.s[ct.key]}" aria-label="${esc(L(ct.label))}"></label>`;
      }).join('');
    }

    function draw() {
      const c = sim.calc(st.s);
      const r = sim.render(st.s, c, st.T, bn, st);
      $('.bsim-stage').innerHTML = r.svg;
      $('.bsim-reads').innerHTML = r.reads.map((x) => `<div class="bsim-read${x.big ? ' big' : ''}"><div class="k">${esc(x.k)}</div><div class="v">${esc(digits(x.v, bn))}<span class="u">${esc(x.u || '')}</span></div></div>`).join('');
      $('.bsim-formula').innerHTML = digits(r.formula, bn);
      $('.bsim-note').innerHTML = r.note;
      ctlBox.querySelectorAll('input[type=range]').forEach((inp) => {
        const ct = sim.controls.find((q) => q.key === inp.dataset.key);
        const p = ((+inp.value - +inp.min) / (+inp.max - +inp.min)) * 100;
        inp.style.setProperty('--p', `${p}%`);
        const out = ctlBox.querySelector(`[data-out="${ct.key}"]`);
        if (out) out.textContent = digits(fmt(st.s[ct.key], 2), bn) + (ct.unit ? ' ' + L(ct.unit) : '');
      });
      if (key) saved.set(key, { ...st.s });
    }

    function stop() { st.playing = false; cancelAnimationFrame(st.raf); const b = $('[data-act=play]'); if (b) b.textContent = `▶ ${bn ? 'চালাও' : 'Play'}`; }
    function play() {
      const dur = sim.duration(st.s, sim.calc(st.s));
      if (!dur) return;
      if (st.playing) { stop(); return; }
      st.playing = true; const b = $('[data-act=play]'); if (b) b.textContent = `⏸ ${bn ? 'থামাও' : 'Pause'}`;
      if (isFinite(dur) && st.T >= dur) st.T = 0;
      st.t0 = performance.now() - st.T * 1000;
      const tick = (now) => {
        if (!st.playing || !root.isConnected) return;
        st.T = (now - st.t0) / 1000;
        const d = sim.duration(st.s, sim.calc(st.s));
        if (isFinite(d) && st.T >= d) { st.T = d; draw(); stop(); return; }
        draw();
        st.raf = requestAnimationFrame(tick);
      };
      st.raf = requestAnimationFrame(tick);
    }

    root.addEventListener('keydown', (e) => {
      if (e.key === 'Enter' && e.target.dataset && e.target.dataset.textKey) {
        const btn = root.querySelector(`[data-text-apply="${e.target.dataset.textKey}"]`);
        if (btn) btn.click();
      }
    });
    root.addEventListener('input', (e) => {
      const k = e.target.dataset && e.target.dataset.key;
      if (!k) return;
      st.s[k] = parseFloat(e.target.value);
      if (!st.playing) st.T = endT();
      draw();
    });
    root.addEventListener('click', (e) => {
      const chip = e.target.closest('.bsim-chip');
      if (chip) { stop(); st.s[chip.dataset.key] = chip.dataset.v; st.T = endT(); buildControls(); draw(); return; }
      const apply = e.target.closest('[data-text-apply]');
      if (apply) {
        const inp = root.querySelector(`[data-text-key="${apply.dataset.textApply}"]`);
        stop(); st.s[apply.dataset.textApply] = inp ? inp.value.trim() : ''; st.T = 0; buildControls(); draw(); play(); return;
      }
      const act = e.target.closest('[data-act]');
      if (!act) return;
      if (act.dataset.act === 'reset') { stop(); st.s = { ...start }; st.view = null; st.T = endT(); buildControls(); draw(); }
      if (act.dataset.act === 'play') play();
    });
    buildControls();
    draw();
    return { root, set(k, v) { st.s[k] = v; buildControls(); draw(); } };
  }

  // ---------- placeholders in chat answers
  function slot(d, isBn) {
    if (!d || !d.sim || !SIMS[d.sim.id]) return '';
    const data = JSON.stringify({ id: d.sim.id, values: d.sim.values || {}, key: String(d.doubt_id || '') });
    return `<div class="bsim-slot" data-lang="${isBn ? 'bn' : 'en'}" data-simdata="${esc(data)}"></div>`;
  }
  // the app's built-in demo problems (no server): same numbers as the demo's own worked answer
  function demoSlot(p, isBn, key) {
    if (!p || !p.params) return '';
    const q = p.params;
    const sim = p.kind === 'ohm' ? { id: 'ohm', values: { V: q.V, R: q.R } }
      : p.kind === 'force' ? { id: 'incline', values: { m: q.m, F: q.F, f: q.f } }
        : p.kind === 'motion' ? { id: 'motion', values: { u: q.u, a: q.a, t: q.tm } } : null;
    return sim ? slot({ sim, doubt_id: `demo-${key}-${JSON.stringify(sim.values)}` }, isBn) : '';
  }
  function mountSlots(scope) {
    (scope || document).querySelectorAll('.bsim-slot:not([data-ready])').forEach((el) => {
      el.setAttribute('data-ready', '1');
      try {
        const d = JSON.parse(el.getAttribute('data-simdata'));
        mount(el, d.id, d.values, el.getAttribute('data-lang'), d.key ? `${d.id}:${d.key}` : `${d.id}:${JSON.stringify(d.values)}`);
      } catch (err) { console.warn('[Bondhu sims]', err); }
    });
  }
  function watch() {
    mountSlots(document);
    new MutationObserver((list) => { if (list.some((m) => m.addedNodes.length)) mountSlots(document); })
      .observe(document.body, { childList: true, subtree: true });
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', watch); else watch();

  // other files add their own sims (hybrid-lab.js: hybridization); a slot already on the page is mounted again
  function register(id, def) { SIMS[id] = def; if (document.body) mountSlots(document); }
  window.BondhuSims = { matchReaction, figurePanel, slot, demoSlot, mount, mountSlots, register, list: () => Object.keys(SIMS).map((id) => ({ id, title: SIMS[id].title, icon: SIMS[id].icon })) };
})();
