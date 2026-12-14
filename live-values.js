// "মান বদলে দেখো": the given values of a worked solution, which the student can change in place.
// Pure functions only (no DOM), so verify-live-values.cjs can test them in Node:
//   FIELDS       the values each built-in solver kind takes (app.js analyzeProblem), with unit and range
//   parse        one typed value -> number, checking the unit and the range
//   validate     all values of a local solution (plus rules between them, such as friction <= force)
//   validateGiven the values of a local-engine answer (POST /ask gives each value's place and range)
//   applyEdits   the question text with the changed values put back in their places
// The answers themselves always come from the same checked solvers: analyzeProblem in app.js, or the engine's
// POST /ask/recompute. Nothing here works out an answer.
(function () {
  'use strict';

  const BN = '০১২৩৪৫৬৭৮৯';
  const toAscii = (s) => String(s == null ? '' : s).replace(/[০-৯]/g, (d) => String(BN.indexOf(d)));
  const toBn = (s) => String(s).replace(/\d/g, (d) => BN[d]);

  const U = {
    m: ['m', 'মি', 'মি.', 'মিটার', 'meter', 'metre', 'meters', 'metres'],
    deg: ['°', 'deg', 'degree', 'degrees', 'ডিগ্রি'],
    kg: ['kg', 'কেজি', 'কিলোগ্রাম'],
    N: ['n', 'নিউটন', 'newton'],
    V: ['v', 'volt', 'volts', 'ভোল্ট'],
    ohm: ['Ω', 'ω', 'ohm', 'ohms', 'ওহম'],
    cm: ['cm', 'সেমি', 'সেমি.', 'সেন্টিমিটার'],
    ms: ['m/s', 'ms-1', 'মি/সে', 'মিটার/সেকেন্ড'],
    ms2: ['m/s²', 'm/s2', 'm/s^2', 'ms-2', 'মি/সে²', 'মি/সে2'],
    s: ['s', 'sec', 'secs', 'second', 'seconds', 'সে', 'সে.', 'সেকেন্ড'],
    tk: ['টাকা', 'tk', 'tk.', '৳', 'taka']
  };

  // min/max are inclusive unless minEx/maxEx; int: whole numbers only.
  const FIELDS = {
    trig: [
      { k: 'base', bn: 'ভূমি / ছায়া', en: 'Base / shadow', unit: 'm', units: U.m, min: 0, minEx: true, max: 100000 },
      { k: 'angle', bn: 'উন্নতি কোণ θ', en: 'Angle θ', unit: '°', units: U.deg, min: 0, minEx: true, max: 90, maxEx: true }
    ],
    force: [
      { k: 'm', bn: 'ভর m', en: 'Mass m', unit: 'kg', units: U.kg, min: 0, minEx: true, max: 1e6 },
      { k: 'F', bn: 'প্রযুক্ত বল F', en: 'Applied force F', unit: 'N', units: U.N, min: 0, max: 1e7 },
      { k: 'f', bn: 'ঘর্ষণ বল f', en: 'Friction f', unit: 'N', units: U.N, min: 0, max: 1e7 }
    ],
    ohm: [
      { k: 'V', bn: 'বিভব পার্থক্য V', en: 'Voltage V', unit: 'V', units: U.V, min: 0, max: 1e6 },
      { k: 'R', bn: 'রোধ R', en: 'Resistance R', unit: 'Ω', units: U.ohm, min: 0.1, max: 1e9 }
    ],
    optics: [
      { k: 'R', bn: 'বক্রতার ব্যাসার্ধ R', en: 'Radius of curvature R', unit: 'cm', units: U.cm, min: 0, minEx: true, max: 1e5 }
    ],
    motion: [
      { k: 'u', bn: 'আদিবেগ u', en: 'Initial velocity u', unit: 'm/s', units: U.ms, min: -1e5, max: 1e5 },
      { k: 'a', bn: 'ত্বরণ a', en: 'Acceleration a', unit: 'm/s²', units: U.ms2, min: -1e4, max: 1e4 },
      { k: 'tm', bn: 'সময় t', en: 'Time t', unit: 's', units: U.s, min: 0, max: 1e5 }
    ],
    algebra: [
      { k: 'k', bn: 'a + 1/a এর মান', en: 'Value of a + 1/a', unit: '', units: [], min: -1e4, max: 1e4 }
    ],
    accounting: [
      { k: 'A', bn: 'সম্পদ A', en: 'Assets A', profitBn: 'নিট বিক্রয়', profitEn: 'Net sales', unit: 'টাকা', units: U.tk, min: 0, max: 1e12 },
      { k: 'L', bn: 'দায় L', en: 'Liabilities L', profitBn: 'বিক্রীত পণ্যের ব্যয়', profitEn: 'Cost of goods sold', unit: 'টাকা', units: U.tk, min: 0, max: 1e12 }
    ],
    ict: [
      { k: 'nDec', bn: 'দশমিক সংখ্যা', en: 'Decimal number', unit: '', units: [], min: 1, max: 255, int: true }
    ]
  };

  function label(f, params, bn) {
    if (params && params.isProfit && f.profitBn) return bn ? f.profitBn : f.profitEn;
    return bn ? f.bn : f.en;
  }

  function fmtNum(n) {
    return Number.isInteger(n) ? String(n) : String(+n.toFixed(6));
  }

  function msg(bn, b, e) {
    return bn ? toBn(b) : e;
  }

  // one typed value: Bangla digits, thousand commas, a unicode minus and a matching unit are all fine
  function parse(raw, f, bn) {
    const s = toAscii(raw).replace(/[−–]/g, '-').replace(/(\d),(?=\d{2,3}\b)/g, '$1').trim();
    if (!s) return { ok: false, err: msg(bn, 'একটা মান লেখো', 'Enter a value') };
    const m = s.match(/^([-+]?(?:\d+(?:\.\d*)?|\.\d+))\s*(.*)$/);
    if (!m) return { ok: false, err: msg(bn, 'শুধু সংখ্যা লেখো', 'Numbers only') };
    const unit = m[2].trim();
    if (unit) {
      const okUnit = (f.units || []).some((u) => u.toLowerCase() === unit.toLowerCase());
      if (!okUnit) {
        return { ok: false, err: f.unit
          ? msg(bn, `${f.unit} এককে লেখো`, `Use ${f.unit}`)
          : msg(bn, 'এখানে কোনো একক লাগবে না', 'No unit here') };
      }
    }
    const v = Number(m[1]);
    if (!Number.isFinite(v)) return { ok: false, err: msg(bn, 'শুধু সংখ্যা লেখো', 'Numbers only') };
    const u = f.unit && f.unit !== '°' ? ` ${f.unit}` : (f.unit || '');
    if (f.int && !Number.isInteger(v)) return { ok: false, err: msg(bn, 'পূর্ণসংখ্যা লেখো', 'Whole numbers only') };
    if (f.min != null && (f.minEx ? v <= f.min : v < f.min)) {
      return { ok: false, err: f.minEx ? msg(bn, `${fmtNum(f.min)}${u}-এর চেয়ে বড় হতে হবে`, `Must be more than ${fmtNum(f.min)}${u}`)
        : msg(bn, `কমপক্ষে ${fmtNum(f.min)}${u} হতে হবে`, `Must be at least ${fmtNum(f.min)}${u}`) };
    }
    if (f.max != null && (f.maxEx ? v >= f.max : v > f.max)) {
      return { ok: false, err: f.maxEx ? msg(bn, `${fmtNum(f.max)}${u}-এর কম হতে হবে`, `Must be less than ${fmtNum(f.max)}${u}`)
        : msg(bn, `সর্বোচ্চ ${fmtNum(f.max)}${u} হতে পারে`, `Must be at most ${fmtNum(f.max)}${u}`) };
    }
    return { ok: true, value: v };
  }

  // the values of a built-in solution; raws: { key: typed text }; returns { ok, values, errs: { key: message } }
  function validate(kind, params, raws, bn) {
    const fields = FIELDS[kind] || [];
    const values = {};
    const errs = {};
    for (const f of fields) {
      const raw = raws && raws[f.k] != null ? raws[f.k] : fmtNum(params[f.k]);
      const r = parse(raw, f, bn);
      if (r.ok) values[f.k] = r.value; else errs[f.k] = r.err;
    }
    // rules between values, so the solver never clamps a value silently
    if (kind === 'force' && values.F != null && values.f != null && values.f > values.F) {
      errs.f = msg(bn, 'ঘর্ষণ বল প্রযুক্ত বলের চেয়ে বেশি হতে পারে না', 'Friction cannot be more than the applied force');
    }
    if (kind === 'accounting' && values.A != null && values.L != null && values.L > values.A) {
      errs.L = params.isProfit
        ? msg(bn, 'ব্যয় বিক্রয়ের চেয়ে বেশি হলে মুনাফা নয়, ক্ষতি হয়', 'Cost above sales is a loss, not a profit')
        : msg(bn, 'দায় সম্পদের চেয়ে বেশি হতে পারে না', 'Liabilities cannot be more than assets');
    }
    const ok = !Object.keys(errs).length;
    if (ok && kind === 'accounting') values.isProfit = !!params.isProfit;
    return { ok, values: ok ? values : null, errs };
  }

  // a local-engine answer: given = [{ value, unit, start, end, min, max }] from POST /ask; raws by index
  function validateGiven(given, raws, bn) {
    const values = {};
    const errs = {};
    (given || []).forEach((g, i) => {
      const unit = g.unit || '';
      const f = { unit, units: unit ? [unit, unit.replace('²', '2'), unit.replace('°', '')] : [], min: g.min, max: g.max,
        minEx: g.min === 0 && unit !== '' };
      if (unit === '°') { f.units = U.deg; f.minEx = true; f.maxEx = g.max === 90; }
      const raw = raws && raws[i] != null ? raws[i] : toAscii(g.value);
      const r = parse(raw, f, bn);
      if (r.ok) values[i] = r.value; else errs[i] = r.err;
    });
    return { ok: !Object.keys(errs).length, values, errs };
  }

  // the question with each changed number put back in its place (last place first, so earlier places stay put);
  // a number first written in Bangla digits stays in Bangla digits
  function applyEdits(text, given, values) {
    let t = String(text || '');
    const edits = (given || []).map((g, i) => ({ g, v: values[i] }))
      .filter((e) => e.v != null && e.g.start != null && Number(toAscii(e.g.value).replace(/,/g, '')) !== e.v)
      .sort((a, b) => b.g.start - a.g.start);
    for (const { g, v } of edits) {
      const s = /[০-৯]/.test(g.value) ? toBn(fmtNum(v)) : fmtNum(v);
      t = t.slice(0, g.start) + s + t.slice(g.end);
    }
    return t;
  }

  const api = { FIELDS, label, parse, validate, validateGiven, applyEdits, fmtNum, toAscii };
  if (typeof window !== 'undefined') window.BondhuLive = api;
  if (typeof module !== 'undefined') module.exports = api;
})();
