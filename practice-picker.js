// Topic-wise Practice and Mock test picker (two steps: subject, then NCTB chapters).
// Questions and per-chapter counts come only from practice-bank.js, which is generated from the backend data
// (backend/tools/build_practice_bank.py). Every MCQ is checked again here before it can be shown:
// 4 options, all different, exactly one of them the answer. A question that fails is never asked.
(function () {
  'use strict';
  const BANK = window.BONDHU_PRACTICE_BANK;
  if (!BANK || !Array.isArray(BANK.questions)) return;

  const PACE_PER_Q = 45; // seconds per question when the timer is on (4 questions = the old 3 minutes)
  const SEEN_KEY = 'bondhu_practice_seen';
  const hooks = () => window.BondhuMockHooks || null;
  const lang = () => (hooks() && hooks().lang() === 'en' ? 'en' : 'bn');
  const toBn = (s) => String(s).replace(/\d/g, (d) => '০১২৩৪৫৬৭৮৯'[d]);
  const D = (s, l) => (l === 'bn' ? toBn(s) : String(s));
  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (m) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[m]));
  const T = (o, l) => (o ? o[l] || o.en || o.bn || '' : '');
  const shuffle = (a) => { const b = a.slice(); for (let i = b.length - 1; i > 0; i--) { const j = Math.floor(Math.random() * (i + 1)); [b[i], b[j]] = [b[j], b[i]]; } return b; };

  // ------------------------------------------------------------------ validation (same rules as the builder)
  const norm = (s) => String(s).normalize('NFC').replace(/[০-৯]/g, (d) => '০১২৩৪৫৬৭৮৯'.indexOf(d)).replace(/\s+/g, ' ').trim().toLowerCase();
  const SUPS = '⁻⁰¹²³⁴⁵⁶⁷⁸⁹';
  function asNumber(s) {
    const t = norm(s).replace(/৳/g, '').replace(/,/g, '');
    let m = t.match(/^(-?\d+(?:\.\d+)?)\s*×\s*10([⁻⁰¹²³⁴⁵⁶⁷⁸⁹]+)(\s+\S+)?$/);
    if (m) return parseFloat(m[1]) * Math.pow(10, parseInt([...m[2]].map((c) => '-0123456789'[SUPS.indexOf(c)]).join(''), 10));
    m = t.match(/^(-?\d+(?:\.\d+)?)(°|\s+[a-zΩ/²μ]+)?$/);
    return m ? parseFloat(m[1]) : null;
  }
  const BROKEN = /[{}�]|undefined|\bnan\b|\bnull\b/i;
  function problems(q) {
    const errs = [];
    const opts = Array.isArray(q.opts) ? q.opts : [];
    if (opts.length !== 4) errs.push('needs 4 options');
    const n = opts.map(norm);
    if (n.some((o) => !o)) errs.push('empty option');
    if (new Set(n).size !== n.length) errs.push('duplicate options');
    const nums = opts.map(asNumber).filter((v) => v !== null);
    for (let i = 0; i < nums.length; i++) for (let j = i + 1; j < nums.length; j++) {
      if (Math.abs(nums[i] - nums[j]) <= 0.01 * Math.max(Math.abs(nums[i]), Math.abs(nums[j]), 1e-9)) errs.push('two options are the same number');
    }
    if (n.filter((o) => o === norm(q.correct || '')).length !== 1) errs.push('answer must appear exactly once');
    ['bn', 'en'].forEach((l) => { const s = T(q.stem, l); if (s.trim().length < 8 || BROKEN.test(s)) errs.push('broken stem ' + l); });
    if (opts.some((o) => BROKEN.test(String(o)))) errs.push('broken option');
    return errs;
  }

  const QUESTIONS = BANK.questions.filter((q) => {
    const e = problems(q);
    if (e.length) console.warn('[Bondhu practice] skipped invalid MCQ', q.id, e);
    return !e.length;
  });
  const byChapter = {};
  QUESTIONS.forEach((q) => { (byChapter[q.chapter] = byChapter[q.chapter] || []).push(q); });
  const chapterInfo = {};
  BANK.subjects.forEach((s) => s.chapters.forEach((c) => { chapterInfo[c.key] = { ...c, subject: s }; }));
  const countOf = (key) => (byChapter[key] || []).length;
  const subjectCount = (s) => s.chapters.reduce((a, c) => a + countOf(c.key), 0);

  // ------------------------------------------------------------------ "seen" (for the done / total counter)
  let seen;
  try { seen = new Set(JSON.parse(localStorage.getItem(SEEN_KEY) || '[]')); } catch (_) { seen = new Set(); }
  const markSeen = (id) => { seen.add(id); try { localStorage.setItem(SEEN_KEY, JSON.stringify([...seen])); } catch (_) { /* private mode */ } };
  const seenIn = (key) => (byChapter[key] || []).filter((q) => seen.has(q.id)).length;

  // ------------------------------------------------------------------ question objects the app's runners understand
  function chapterLabel(key, l) {
    const c = chapterInfo[key];
    if (!c) return key;
    const no = c.no ? (l === 'bn' ? `অ. ${toBn(c.no)}` : `Ch. ${c.no}`) : '';
    return `${T(c.subject.name, l)}${no ? ' ' + no : ''}, ${T(c.name, l)}`;
  }
  function figHtml(fig) {
    const h = hooks();
    if (!fig || !h) return '';
    if (fig.t === 'trig' && h.trigSvg) return h.trigSvg(fig.b, fig.a, null);
    if (fig.t === 'ohm' && h.ohmSvg) return h.ohmSvg(fig.V, fig.R);
    return '';
  }
  function toAppQ(q) {
    return {
      bank: true,
      bankId: q.id,
      group: q.group || null,
      chapterKey: q.chapter,
      chapterId: q.legacy || q.chapter,
      kind: q.legacy || 'bank',
      sourceKey: q.legacy || null,
      stem: { bn: q.stem.bn, en: q.stem.en, banglish: q.stem.en },
      hint: { bn: q.hint.bn, en: q.hint.en, banglish: q.hint.en },
      opts: shuffle(q.opts),
      correctLabel: q.correct,
      diagram: figHtml(q.fig),
      cite: q.cite || null,
      tag: { bn: chapterLabel(q.chapter, 'bn'), en: chapterLabel(q.chapter, 'en') },
      label: { bn: chapterLabel(q.chapter, 'bn'), en: chapterLabel(q.chapter, 'en') },
      boost: 14
    };
  }

  // Fair mix: round-robin over chapters, and inside a chapter over question families (a number template is one
  // family), unseen questions first. So 64 versions of one equation never crowd out the book questions.
  function pickQuestions(keys, n) {
    const perChapter = keys.map((key) => {
      const fam = {};
      (byChapter[key] || []).forEach((q) => { const g = q.group || q.id; (fam[g] = fam[g] || []).push(q); });
      const buckets = shuffle(Object.values(fam)).map((b) => {
        const s = shuffle(b);
        return s.filter((q) => !seen.has(q.id)).concat(s.filter((q) => seen.has(q.id)));
      });
      buckets.sort((a, b) => (seen.has(a[0].id) ? 1 : 0) - (seen.has(b[0].id) ? 1 : 0));
      const out = [];
      for (let i = 0; buckets.some((b) => b.length); i++) {
        const b = buckets[i % buckets.length];
        if (b.length) out.push(b.shift());
      }
      return out;
    });
    const out = [];
    for (let i = 0; out.length < n && perChapter.some((c) => c.length); i++) {
      const c = perChapter[i % perChapter.length];
      if (c.length) out.push(c.shift());
    }
    return out;
  }

  // ------------------------------------------------------------------ picker state + rendering
  const st = { mode: 'mock', step: 1, subject: null, picked: new Set(), n: 10 };
  const $ = (id) => document.getElementById(id);

  function available() { return [...st.picked].reduce((a, k) => a + countOf(k), 0); }
  function plannedN() { return Math.min(st.n, available()); }
  function paceOn() { const b = document.querySelector('[data-mock-pace].mini-pill--sub-active'); return !b || b.dataset.mockPace !== '0'; }
  function clock(sec, l) { const t = `${Math.floor(sec / 60)}:${String(sec % 60).padStart(2, '0')}`; return D(t, l); }

  function setTitle(l) {
    const t = $('mockModalTitle');
    const s = $('mockModalSub');
    if (!t || !s) return;
    if (st.mode === 'practice') {
      t.textContent = l === 'bn' ? '🎯 বন্ধু কুইক প্র্যাকটিস' : '🎯 Bondhu Quick Practice';
      s.textContent = l === 'bn' ? 'টাইমার নেই, প্রতিটা উত্তরের সাথে সাথে হিন্ট ও ফিডব্যাক' : 'No timer, a hint and feedback right after each answer';
    } else {
      t.textContent = l === 'bn' ? '⚡ বন্ধু মক টেস্ট' : '⚡ Bondhu Mock Test';
      s.textContent = l === 'bn' ? 'একটা একটা করে প্রশ্ন, উত্তর বদলানো যায়, ভুলে নতুন সংখ্যায় রি-টেস্ট' : 'One question at a time, change answers freely, retest mistakes with fresh numbers';
    }
  }

  function render() {
    const root = $('topicPicker');
    if (!root) return;
    const l = lang();
    const isBn = l === 'bn';
    setTitle(l);
    const pace = $('mockPaceBlock');
    if (pace) pace.classList.toggle('hidden', st.mode !== 'mock' || st.step !== 2);

    const toggle = `
      <div class="tp-toggle" role="tablist">
        <button type="button" role="tab" class="${st.mode === 'mock' ? 'is-on' : ''}" aria-selected="${st.mode === 'mock'}" data-tp-mode="mock">${isBn ? '⚡ মক টেস্ট' : '⚡ Mock test'}</button>
        <button type="button" role="tab" class="${st.mode === 'practice' ? 'is-on' : ''}" aria-selected="${st.mode === 'practice'}" data-tp-mode="practice">${isBn ? '🎯 কুইক প্র্যাকটিস' : '🎯 Quick practice'}</button>
      </div>
      <div class="tp-steps">
        <span>${st.step === 1 ? (isBn ? 'বিষয় বেছে নাও' : 'Pick a subject') : (isBn ? 'এক বা একাধিক অধ্যায় টিক দাও' : 'Tick one or more chapters')}</span>
        <span class="tp-steps-badge">${isBn ? `ধাপ ${toBn(st.step)}/২` : `Step ${st.step}/2`}</span>
      </div>
      <div class="tp-bar"><i class="is-on"></i><i class="${st.step === 2 ? 'is-on' : ''}"></i></div>`;

    let body = '';
    if (st.step === 1) {
      const weak = weakChapterKeys();
      const groups = [
        { id: 'general', name: { bn: 'সাধারণ', en: 'General' } },
        { id: 'science', name: { bn: 'বিজ্ঞান', en: 'Science' } },
        { id: 'business', name: { bn: 'ব্যবসায় শিক্ষা', en: 'Business Studies' } }
      ];
      body = (weak.length ? `
        <button type="button" class="tp-weak" data-tp-weak="1">
          <span class="tp-weak-ico">🎯</span>
          <span><strong>${isBn ? 'আমার দুর্বল অধ্যায়গুলো থেকে' : 'From my weak chapters'}</strong>
          <small>${weak.map((k) => esc(T(chapterInfo[k].name, l))).join(' · ')}</small></span>
          <span class="tp-arrow">→</span>
        </button>` : '') +
        groups.map((g) => {
          const subs = BANK.subjects.filter((s) => s.group === g.id && subjectCount(s) > 0);
          if (!subs.length) return '';
          return `<div class="tp-group">${esc(T(g.name, l))}</div><div class="tp-subjects">${subs.map((s) => {
            const withQ = s.chapters.filter((c) => countOf(c.key) > 0).length;
            return `<button type="button" class="tp-subject" data-tp-subject="${esc(s.id)}">
              <span class="tp-subject-ico" aria-hidden="true">${s.icon}</span>
              <span class="tp-subject-txt"><strong>${esc(T(s.name, l))}</strong>
              <small>${isBn ? `${toBn(subjectCount(s))}টি প্রশ্ন · ${toBn(withQ)}/${toBn(s.chapters.length)} অধ্যায়` : `${subjectCount(s)} questions · ${withQ}/${s.chapters.length} chapters`}</small></span>
            </button>`;
          }).join('')}</div>`;
        }).join('');
    } else {
      const s = BANK.subjects.find((x) => x.id === st.subject);
      const has = s.chapters.filter((c) => countOf(c.key) > 0);
      const none = s.chapters.filter((c) => countOf(c.key) === 0);
      const allOn = has.every((c) => st.picked.has(c.key));
      const row = (c) => {
        const cnt = countOf(c.key);
        const qs = byChapter[c.key] || [];
        const book = qs.filter((q) => q.src === 'book').length;
        const tpl = qs.filter((q) => q.src === 'template').length;
        const other = cnt - book - tpl;
        const parts = [];
        if (book) parts.push(isBn ? `বই থেকে ${toBn(book)}` : `${book} from the book`);
        if (tpl) parts.push(isBn ? `নতুন সংখ্যায় ${toBn(tpl)}` : `${tpl} number variations`);
        if (other) parts.push(isBn ? `অনুশীলন ${toBn(other)}` : `${other} practice`);
        const no = c.no ? (isBn ? `অ. ${toBn(c.no)}` : `Ch. ${c.no}`) : '';
        if (!cnt) {
          return `<div class="tp-ch is-empty" aria-disabled="true"><span class="tp-box"></span>
            <span class="tp-ch-txt"><strong>${no ? `<em>${no}</em> ` : ''}${esc(T(c.name, l))}</strong></span>
            <span class="tp-ch-count">${isBn ? 'এখনো প্রশ্ন নেই' : 'No questions yet'}</span></div>`;
        }
        const on = st.picked.has(c.key);
        return `<label class="tp-ch ${on ? 'is-on' : ''}">
          <input type="checkbox" data-tp-ch="${esc(c.key)}" ${on ? 'checked' : ''} />
          <span class="tp-box" aria-hidden="true"></span>
          <span class="tp-ch-txt"><strong>${no ? `<em>${no}</em> ` : ''}${esc(T(c.name, l))}</strong><small>${parts.join(' · ')}</small></span>
          <span class="tp-ch-count" title="${isBn ? 'করা হয়েছে / মোট প্রশ্ন' : 'done / total questions'}">${isBn ? `${toBn(seenIn(c.key))} / ${toBn(cnt)}` : `${seenIn(c.key)} / ${cnt}`}<small>${isBn ? 'প্রশ্ন' : 'questions'}</small></span>
        </label>`;
      };
      const avail = available();
      const sizes = [5, 10, 20].filter((x) => x < avail).concat(avail ? [avail] : []);
      body = `
        <div class="tp-sub-head">
          <button type="button" class="scene-chip" data-tp-back="1">← ${isBn ? 'বিষয় বদলাও' : 'Change subject'}</button>
          <strong>${s.icon} ${esc(T(s.name, l))}</strong>
          ${has.length > 1 ? `<button type="button" class="scene-chip" data-tp-all="1">${allOn ? (isBn ? 'সব বাদ দাও' : 'Clear all') : (isBn ? 'সব বেছে নাও' : 'Select all')}</button>` : '<span></span>'}
        </div>
        <div class="tp-chapters">${has.map(row).join('')}</div>
        ${none.length ? `<details class="tp-none"><summary>${isBn ? `আরও ${toBn(none.length)}টি অধ্যায়, এখনো প্রশ্ন নেই` : `${none.length} more chapters with no questions yet`}</summary><div class="tp-chapters">${none.map(row).join('')}</div></details>` : ''}
        ${avail ? `<div class="modal-step-lbl tp-n-lbl">${isBn ? 'কয়টি প্রশ্ন?' : 'How many questions?'}</div>
        <div class="tp-n">${sizes.map((x) => `<button type="button" class="mini-pill mini-pill--btn ${plannedN() === x ? 'mini-pill--active' : ''}" data-tp-n="${x}">${x === avail && x > 20 ? (isBn ? `সব (${toBn(x)})` : `All (${x})`) : D(x, l)}</button>`).join('')}</div>` : ''}`;
    }
    root.innerHTML = toggle + body;
    updateStartBtn();
  }

  function updateStartBtn() {
    const b = $('btnStartMockExam');
    if (!b) return;
    const l = lang();
    const isBn = l === 'bn';
    b.classList.toggle('hidden', st.step !== 2);
    const n = plannedN();
    b.disabled = n === 0;
    if (!n) { b.textContent = isBn ? 'অন্তত একটি অধ্যায় টিক দাও' : 'Tick at least one chapter'; return; }
    if (st.mode === 'practice') {
      b.textContent = isBn ? `প্র্যাকটিস শুরু করো (${toBn(n)}টি প্রশ্ন) →` : `Start practice (${n} questions) →`;
    } else {
      const t = paceOn() ? ` · ⏱ ${clock(PACE_PER_Q * n, l)}` : '';
      b.textContent = isBn ? `মক টেস্ট শুরু করো (${toBn(n)}টি প্রশ্ন${t}) →` : `Start the mock test (${n} questions${t}) →`;
    }
  }

  function weakChapterKeys() {
    const h = hooks();
    if (!h) return [];
    const legacyToKey = {};
    QUESTIONS.forEach((q) => { if (q.legacy && !legacyToKey[q.legacy]) legacyToKey[q.legacy] = q.chapter; });
    return [...h.chapters()].sort((a, b) => a.mastery - b.mastery)
      .map((c) => legacyToKey[c.kind] || legacyToKey[c.id]).filter(Boolean)
      .filter((k, i, a) => a.indexOf(k) === i).slice(0, 3);
  }

  function launch(keys, n) {
    const h = hooks();
    const qs = pickQuestions(keys, n).map(toAppQ);
    if (!qs.length || !h) return;
    if (st.mode === 'practice') { runPractice(qs, keys); return; }
    qs.forEach((q) => markSeen(q.bankId));
    h.launchMock(qs, paceOn() ? PACE_PER_Q * qs.length : 0);
  }

  function start() {
    if (st.step !== 2 || !plannedN()) return;
    launch([...st.picked], plannedN());
  }

  function onClick(e) {
    const t = e.target.closest('[data-tp-mode],[data-tp-subject],[data-tp-back],[data-tp-all],[data-tp-n],[data-tp-weak]');
    if (!t) return;
    if (t.dataset.tpMode) { st.mode = t.dataset.tpMode; render(); return; }
    if (t.dataset.tpWeak) { const k = weakChapterKeys(); launch(k, Math.min(st.mode === 'mock' ? 4 : 6, k.reduce((a, x) => a + countOf(x), 0))); return; }
    if (t.dataset.tpSubject) {
      st.subject = t.dataset.tpSubject;
      st.step = 2;
      st.picked = new Set();
      render();
      return;
    }
    if (t.dataset.tpBack) { st.step = 1; render(); return; }
    if (t.dataset.tpAll) {
      const s = BANK.subjects.find((x) => x.id === st.subject);
      const has = s.chapters.filter((c) => countOf(c.key) > 0).map((c) => c.key);
      const allOn = has.every((k) => st.picked.has(k));
      st.picked = new Set(allOn ? [] : has);
      render();
      return;
    }
    if (t.dataset.tpN) { st.n = parseInt(t.dataset.tpN, 10); render(); }
  }
  function onChange(e) {
    const c = e.target.closest('[data-tp-ch]');
    if (!c) return;
    if (c.checked) st.picked.add(c.dataset.tpCh); else st.picked.delete(c.dataset.tpCh);
    render();
  }

  // ------------------------------------------------------------------ quick practice runner (instant feedback, no timer)
  const pr = { qs: [], cur: 0, tries: {}, done: {}, keys: [] };
  function runPractice(qs, keys) {
    pr.qs = qs; pr.cur = 0; pr.tries = {}; pr.done = {}; pr.keys = keys;
    hooks().showStage('practice');
    renderPractice();
  }
  function renderPractice() {
    const box = $('mockStagePractice');
    if (!box) return;
    const l = lang();
    const isBn = l === 'bn';
    const n = pr.qs.length;
    if (pr.cur >= n) { renderPracticeEnd(); return; }
    const q = pr.qs[pr.cur];
    const tr = pr.tries[pr.cur] || { wrong: [], idk: 0, state: 'open' };
    const finished = tr.state !== 'open';
    const opts = q.opts.map((o) => {
      let cls = '';
      if (tr.wrong.includes(o)) cls = 'wrong';
      if (finished && o === q.correctLabel) cls = 'correct';
      return `<button type="button" class="choice-btn ${cls}" data-pr-opt="${esc(o)}" ${finished || tr.wrong.includes(o) ? 'disabled' : ''}>
        <span>${esc(D(o, l))}</span><span>${cls === 'correct' ? '✓' : cls === 'wrong' ? '✗' : ''}</span></button>`;
    }).join('');
    let fb = '';
    if (tr.state === 'right') fb = `<div class="eval-verdict eval-verdict--ok"><strong>✓ ${isBn ? 'ঠিক হয়েছে!' : 'Correct!'}</strong> ${tr.wrong.length || tr.idk ? (isBn ? 'হিন্ট দেখে পেরেছ, দারুণ।' : 'You got there with the hint.') : ''}</div>`;
    else if (tr.state === 'shown') fb = `<div class="tp-fb tp-fb--show"><strong>${isBn ? 'সঠিক উত্তর:' : 'Answer:'} ${esc(D(q.correctLabel, l))}</strong><br/>💡 ${esc(T(q.hint, l))}<div class="tp-fb-note">${isBn ? '🔁 এটা “ভুল থেকে শিখি” তালিকায় রাখা হলো, পরে নতুন প্রশ্নে আবার আসবে।' : '🔁 Saved to “Learn from Mistakes” to retry later.'}</div></div>`;
    else if (tr.wrong.length || tr.idk) fb = `<div class="tp-fb">${tr.idk && !tr.wrong.length ? (isBn ? 'ঠিক আছে, অনুমান না করে বলেছ। এই হিন্টটা দেখো:' : 'Good, no guessing. Here is a hint:') : (isBn ? '✗ এটা না। একটা হিন্ট নাও, আরেকবার চেষ্টা করো:' : '✗ Not that one. Take a hint and try once more:')}<br/>💡 ${esc(T(q.hint, l))}</div>`;
    const right = Object.values(pr.done).filter((v) => v === 'right').length;
    box.innerHTML = `
      <div class="tp-run-head">
        <span class="mini-pill mini-pill--sub-active">${isBn ? `${toBn(pr.cur + 1)} / ${toBn(n)}` : `${pr.cur + 1} / ${n}`}</span>
        <span class="tp-run-score">${isBn ? `✓ ${toBn(right)} ঠিক` : `✓ ${right} right`}</span>
        <button type="button" class="scene-chip" data-pr-exit="1">${isBn ? '↺ বের হও' : '↺ Exit'}</button>
      </div>
      <div class="tp-progress"><i style="width:${Math.round((pr.cur / n) * 100)}%"></i></div>
      <div class="mock-q-card">
        <div class="mock-q-tag">${esc(T(q.tag, l))}</div>
        ${q.diagram ? `<div class="mock-q-fig">${q.diagram}</div>` : ''}
        <div class="mock-q-stem">${esc(D(T(q.stem, l), l))}</div>
        <div class="mock-opt-grid">${opts}</div>
        ${finished ? '' : `<button type="button" class="choice-btn choice-btn--idk" style="margin-top:6px;width:100%;" data-pr-opt="__IDK__"><span>${tr.idk || tr.wrong.length ? (isBn ? '🤷 এখনো জানি না, উত্তর দেখাও' : '🤷 Still don’t know, show the answer') : (isBn ? '🤷 জানি না, হিন্ট দাও' : '🤷 I don’t know, give a hint')}</span><span></span></button>`}
        ${fb}
        ${q.cite ? `<div class="tp-cite">📖 ${esc(T(q.cite, l))}</div>` : ''}
      </div>
      ${finished ? `<button type="button" class="btn-primary" data-pr-next="1" style="padding:11px 16px;font-size:.875rem;margin-top:10px;">${pr.cur < n - 1 ? (isBn ? 'পরের প্রশ্ন →' : 'Next question →') : (isBn ? 'ফলাফল দেখো →' : 'See results →')}</button>` : ''}`;
  }
  function answerPractice(opt) {
    const q = pr.qs[pr.cur];
    const tr = pr.tries[pr.cur] || (pr.tries[pr.cur] = { wrong: [], idk: 0, state: 'open' });
    if (tr.state !== 'open') return;
    const h = hooks();
    if (opt === q.correctLabel) {
      tr.state = 'right';
      pr.done[pr.cur] = (tr.wrong.length || tr.idk) ? 'hint' : 'right';
      if (h) h.practiceResult(q, true, false);
    } else {
      const second = tr.wrong.length + tr.idk >= 1;
      if (opt === '__IDK__') tr.idk++; else tr.wrong.push(opt);
      if (second) {
        tr.state = 'shown';
        pr.done[pr.cur] = 'missed';
        if (h) h.practiceResult(q, false, tr.idk > 0);
      }
    }
    markSeen(q.bankId);
    renderPractice();
  }
  function renderPracticeEnd() {
    const box = $('mockStagePractice');
    const l = lang();
    const isBn = l === 'bn';
    const n = pr.qs.length;
    const vals = Object.values(pr.done);
    const right = vals.filter((v) => v === 'right').length;
    const hint = vals.filter((v) => v === 'hint').length;
    const missed = vals.filter((v) => v === 'missed').length;
    const h = hooks();
    if (h) h.refresh();
    box.innerHTML = `
      <div class="mock-result-banner">
        <div>
          <div style="font-size:.875rem;font-weight:700;color:#FCD34D;letter-spacing:0;">${isBn ? 'প্র্যাকটিস শেষ' : 'PRACTICE DONE'}</div>
          <strong style="font-size:20px;display:block;margin-top:2px;">${isBn ? `${toBn(right)} / ${toBn(n)} প্রথমবারেই ঠিক` : `${right} / ${n} right first time`}</strong>
          <span style="font-size:.875rem;color:#D6ECEF;">${isBn ? `হিন্ট দেখে ঠিক ${toBn(hint)} · উত্তর দেখেছ ${toBn(missed)}` : `${hint} right after a hint · ${missed} answer shown`}</span>
        </div>
        <span style="font-size:28px;">🎯</span>
      </div>
      <div class="tp-end-chapters">${pr.keys.map((k) => `<span class="mini-pill">${esc(chapterLabel(k, l))} · ${isBn ? `${toBn(seenIn(k))}/${toBn(countOf(k))}` : `${seenIn(k)}/${countOf(k)}`}</span>`).join('')}</div>
      <div class="rec-btn-row" style="margin-top:10px;">
        <button type="button" class="btn-primary" data-pr-again="1" style="flex:1;padding:11px 14px;font-size:.875rem;">${isBn ? '🔁 একই অধ্যায়ে নতুন প্রশ্ন' : '🔁 New questions, same chapters'}</button>
        <button type="button" class="btn-ghost" data-pr-setup="1">${isBn ? '⚙️ অন্য অধ্যায়' : '⚙️ Other chapters'}</button>
      </div>`;
  }
  function onPracticeClick(e) {
    const t = e.target.closest('[data-pr-opt],[data-pr-next],[data-pr-exit],[data-pr-again],[data-pr-setup]');
    if (!t || t.disabled) return;
    if (t.dataset.prOpt) answerPractice(t.dataset.prOpt);
    else if (t.dataset.prNext) { pr.cur++; renderPractice(); }
    else if (t.dataset.prAgain) { launch(pr.keys, pr.qs.length); }
    else if (t.dataset.prExit || t.dataset.prSetup) { if (hooks()) hooks().refresh(); hooks().showStage('setup'); render(); }
  }

  // ------------------------------------------------------------------ public API for app.js
  window.BondhuTopicPractice = {
    // Called when the modal opens.
    reset() { st.step = st.subject && st.step === 2 ? 2 : 1; render(); },
    start,
    // Mock retest: new number set from the same family when there is one, otherwise the same question reshuffled.
    fresh(missed) {
      return missed.map((m) => {
        const base = QUESTIONS.find((q) => q.id === m.bankId);
        if (!base) return null;
        const fam = base.group ? QUESTIONS.filter((q) => q.group === base.group && q.id !== base.id) : [];
        const pick = fam.length ? fam[Math.floor(Math.random() * fam.length)] : base;
        markSeen(pick.id);
        return toAppQ(pick);
      }).filter(Boolean);
    },
    // "Learn from mistakes" retry for a chapter.
    freshFor(key) {
      const list = byChapter[key] || [];
      if (!list.length) return null;
      const pool = list.filter((q) => !seen.has(q.id));
      const q = (pool.length ? pool : list)[Math.floor(Math.random() * (pool.length ? pool.length : list.length))];
      markSeen(q.id);
      return toAppQ(q);
    },
    markSeen,
    validate: problems
  };

  function wire() {
    const root = $('topicPicker');
    const pbox = $('mockStagePractice');
    if (!root || !pbox) return;
    root.addEventListener('click', onClick);
    root.addEventListener('change', onChange);
    pbox.addEventListener('click', onPracticeClick);
    document.querySelectorAll('[data-mock-pace]').forEach((b) => b.addEventListener('click', () => setTimeout(updateStartBtn, 0)));
    render();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', wire); else wire();
})();
