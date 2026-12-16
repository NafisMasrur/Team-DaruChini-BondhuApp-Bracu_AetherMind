/* Study progress for every student: overall syllabus bar, today's goal, streak, chapter mastery and
   "what to study next". Built only from the student's own mock-exam results in this browser (self-practice.js
   saves them), so it needs no sign-in or school code. Chapter importance comes from board-importance.js, which is
   counted from real SSC board papers. "Study next" asks the local engine (POST /tutor/next) and falls back to the
   same rule here when the engine is off.
   Use: BondhuProgress.panel({user: () => 'guest'})  ->  an element to append. */
(function () {
  'use strict';
  const BN = '০১২৩৪৫৬৭৮৯';
  const bn = v => String(v ?? '').replace(/\d/g, d => BN[d]);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const GOAL_KEY = 'bondhu.goal.v1';
  const MASTERED = 0.8, PRACTISED = 0.6;
  const dayKey = t => { const d = new Date(t); return d.getFullYear() + '-' + (d.getMonth() + 1) + '-' + d.getDate(); };

  function results(user) {
    try {
      const rows = JSON.parse(localStorage.getItem('bondhu.mock.history.v1.' + user) || '[]');
      return Array.isArray(rows) ? rows.filter(r => r && Number.isFinite(r.at)) : [];
    } catch { return []; }
  }

  function importanceOf(key) {
    const [sub, no] = String(key).split('-');
    return window.BONDHU_BOARD_IMPORTANCE?.subjects?.[sub]?.chapters.find(c => c.no === Number(no)) || null;
  }

  /* Everything the panel shows, as plain numbers (also used by tests in the browser console). */
  function stats(rows, now = Date.now()) {
    const perChapter = {};
    for (const r of rows) for (const it of r.items || []) {
      if (!it.chapter) continue;
      const c = perChapter[it.chapter] ||= {correct: 0, total: 0};
      c.total++; if (it.ok) c.correct++;
    }
    const days = new Set(rows.map(r => dayKey(r.at)));
    let streak = 0;
    const d = new Date(now);
    if (!days.has(dayKey(d))) d.setDate(d.getDate() - 1);          // today not done yet: the streak still counts to yesterday
    while (days.has(dayKey(d))) { streak++; d.setDate(d.getDate() - 1); }
    const today = rows.filter(r => dayKey(r.at) === dayKey(now));
    const todayQs = today.reduce((n, r) => n + (r.cq ? (r.cq.length || 0) : (r.total || 0)), 0);
    const syllabus = window.BONDHU_BOARD_IMPORTANCE?.syllabus || [];
    const subjects = syllabus.map(s => {
      const chapters = s.chapters.map(c => {
        const p = perChapter[c.key];
        const mastery = p && p.total ? (p.correct + 1) / (p.total + 2) : null;   // one lucky answer can't make a chapter strong
        return {...c, ...(p || {correct: 0, total: 0}), mastery, importance: importanceOf(c.key)};
      });
      const done = chapters.filter(c => c.mastery !== null && c.mastery >= PRACTISED).length;
      return {...s, chapters, done, percent: chapters.length ? Math.round(100 * done / chapters.length) : 0};
    });
    const all = subjects.flatMap(s => s.chapters);
    const done = all.filter(c => c.mastery !== null && c.mastery >= PRACTISED).length;
    return {subjects, perChapter, streak, todayQs, tests: rows.length, activeDays: days.size,
            overall: all.length ? Math.round(100 * done / all.length) : 0, done, chapters: all.length,
            mastered: all.filter(c => c.mastery !== null && c.mastery >= MASTERED).length};
  }

  // Same rule as backend/app/tutor.py recommend(), used only when the local engine is off.
  function localNext(st, k = 3) {
    const W = {high: 1.5, medium: 1.2, low: 1.0, none: 0.9};
    const picks = [];
    for (const s of st.subjects) for (const c of s.chapters) {
      const imp = c.importance, w = imp ? W[imp.level] : 1;
      if (c.total) {
        if (c.mastery >= MASTERED && c.total >= 5) continue;
        picks.push({...c, name_bn: c.bn, score: (1 - c.mastery) * w, why: `তোমার অনুশীলনে ${bn(c.total)}টির মধ্যে ${bn(c.correct)}টি ঠিক।`});
      } else if (imp?.level === 'high') {
        picks.push({...c, name_bn: c.bn, score: 0.45 * w, why: 'এখনো অনুশীলন করোনি।'});
      }
    }
    return picks.sort((a, b) => b.score - a.score).slice(0, k);
  }

  async function nextSteps(st) {
    const history = Object.entries(st.perChapter).map(([chapter, v]) => ({chapter, ...v}));
    try {
      const r = await fetch('/tutor/next', {method: 'POST', headers: {'Content-Type': 'application/json'},
        body: JSON.stringify({history, k: 3, language: 'bn'})});
      if (r.ok) return (await r.json()).items.map(i => ({...i, key: i.chapter}));
    } catch { /* engine off: use the same rule locally */ }
    return localNext(st);
  }

  const bar = (pct, cls = '', name = 'অগ্রগতি') => `<div class="bp-bar ${cls}" role="progressbar" aria-label="${name}" aria-valuemin="0" aria-valuemax="100" aria-valuenow="${pct}"><span style="width:${Math.max(0, Math.min(100, pct))}%"></span></div>`;
  const badge = imp => !imp || !imp.cq ? '' :
    `<span class="bp-badge bp-${imp.level}" title="SSC ২০২৫: ${bn(imp.board_count)}টি বোর্ডে ${bn(imp.cq)}টি সৃজনশীল প্রশ্ন">${imp.level === 'high' ? '🔥 বোর্ডে বেশি' : imp.level === 'medium' ? 'বোর্ডে মাঝে মাঝে' : 'কম এসেছে'}</span>`;

  function css() {
    if (document.getElementById('bp-css')) return;
    const st = document.createElement('style');
    st.id = 'bp-css';
    st.textContent = `.bp{display:grid;gap:12px}.bp h2,.bp h3{margin:0}.bp-top{display:grid;grid-template-columns:repeat(auto-fit,minmax(150px,1fr));gap:10px}
.bp-tile{background:#f6faf8;border:1px solid #dbe9e3;border-radius:12px;padding:10px 12px;display:grid;gap:6px}.bp-tile b{font-size:20px;color:#0f3b35}
.bp-tile small{color:#557069}.bp-bar{height:10px;border-radius:99px;background:#e3ece8;overflow:hidden}.bp-bar span{display:block;height:100%;border-radius:99px;background:linear-gradient(90deg,#1f6b66,#22c55e);transition:width .6s}
.bp-bar.goal span{background:linear-gradient(90deg,#f59e0b,#16a34a)}.bp-sub{display:grid;gap:4px}.bp-sub header{display:flex;justify-content:space-between;font-weight:700;font-size:.875rem}
.bp-ch{display:grid;grid-template-columns:minmax(120px,1.4fr) 2fr 54px;gap:8px;align-items:center;font-size:.875rem;padding:3px 0}.bp-ch em{font-style:normal;color:#557069;text-align:right}
.bp-ch .bp-bar{height:7px}.bp-ch.weak .bp-bar span{background:#ef4444}.bp-ch.mid .bp-bar span{background:#f59e0b}
.bp-badge{display:inline-block;margin-left:6px;font-size:.875rem;font-weight:700;border-radius:99px;padding:1px 7px;background:#eef2f7;color:#334155;white-space:nowrap}
.bp-high{background:#fff1e6;color:#b45309}.bp-medium{background:#ecfdf5;color:#047857}.bp-next ol{margin:6px 0 0;padding-left:20px;display:grid;gap:6px}.bp-next li small{display:block;color:#557069}
.bp details summary{cursor:pointer;font-weight:700;font-size:.875rem}.bp-goal{display:flex;gap:6px;align-items:center;font-size:.875rem}.bp-goal input{width:56px}`;
    document.head.append(st);
  }

  function panel(cfg = {}) {
    css();
    const user = cfg.user || (() => 'guest');
    const box = document.createElement('section');
    box.className = 'panel bp';
    box.dataset.studyProgress = '';
    function render() {
      const st = stats(results(user()));
      const goal = Math.max(5, Number(localStorage.getItem(GOAL_KEY)) || 20);
      const goalPct = Math.round(100 * Math.min(st.todayQs, goal) / goal);
      box.innerHTML = `<h2>আমার অগ্রগতি <small class="muted en" lang="en" style="font-size:max(.875rem,.6em)">My progress</small></h2>
        <div class="bp-top">
          <div class="bp-tile"><small>সিলেবাস অগ্রগতি</small><b>${bn(st.overall)}%</b>${bar(st.overall, '', 'সিলেবাস অগ্রগতি')}<small>${bn(st.chapters)}টির মধ্যে ${bn(st.done)}টি অধ্যায়ে ৬০%+ ঠিক</small></div>
          <div class="bp-tile"><small>আজকের লক্ষ্য</small><b>${bn(Math.min(st.todayQs, goal))}/${bn(goal)}</b>${bar(goalPct, 'goal', 'আজকের লক্ষ্য')}
            <label class="bp-goal">দৈনিক লক্ষ্য <input type="number" min="5" max="200" step="5" value="${goal}"> প্রশ্ন</label></div>
          <div class="bp-tile"><small>ধারাবাহিকতা</small><b>🔥 ${bn(st.streak)} দিন</b><small>${st.streak ? 'টানা পড়ছ, আজও একটা পরীক্ষা দিয়ে ধরে রাখো।' : 'আজ একটা মক পরীক্ষা দিয়ে শুরু করো।'}</small></div>
          <div class="bp-tile"><small>আয়ত্ত হয়েছে</small><b>${bn(st.mastered)}টি অধ্যায়</b><small>${bn(st.tests)}টি পরীক্ষা · ${bn(st.activeDays)} দিন</small></div>
        </div>
        <div class="bp-next"><h3>এরপর কী পড়বে</h3><small class="muted">দুর্বলতা × বোর্ডে আসার হার মিলিয়ে বাছাই</small><ol><li>হিসাব হচ্ছে…</li></ol></div>
        ${st.subjects.map(s => `<details class="bp-sub"><summary><header><span>${esc(s.name_bn)}</span><span>${bn(s.percent)}%</span></header>${bar(s.percent, '', esc(s.name_bn) + ' অগ্রগতি')}</summary>
          ${s.chapters.some(c => c.importance) ? '' : `<small class="muted">বোর্ডে আসার হার জানা নেই: গোনা হয়েছে শুধু SSC ২০২৫ পদার্থবিজ্ঞান ও রসায়ন প্রশ্নপত্র থেকে। এই বিষয়ের অধ্যায়ে তাই কোনো বোর্ড চিহ্ন নেই।</small>`}
          ${s.chapters.map(c => {
            const pct = c.mastery === null ? 0 : Math.round(100 * c.mastery);
            const cls = c.mastery === null ? '' : c.mastery < 0.55 ? 'weak' : c.mastery < MASTERED ? 'mid' : '';
            return `<div class="bp-ch ${cls}"><span>${bn(c.no)}. ${esc(c.bn)}${badge(c.importance)}</span>${bar(pct, '', esc(c.bn))}<em>${c.mastery === null ? 'শুরু হয়নি' : bn(pct) + '%'}</em></div>`;
          }).join('')}</details>`).join('')}
        <small class="muted">শুধু তোমার নিজের মক পরীক্ষা থেকে হিসাব, এই ব্রাউজারেই থাকে। “বোর্ডে বেশি” = SSC ২০২৫-এর ৯টি বোর্ডের পদার্থবিজ্ঞান ও রসায়ন সৃজনশীল প্রশ্নের অধ্যায়-ট্যাগ গুনে; গণিতের প্রশ্নপত্রে অধ্যায় লেখা নেই, তাই গণিতে এই চিহ্ন নেই।</small>`;
      box.querySelector('.bp-goal input').onchange = e => { localStorage.setItem(GOAL_KEY, String(Math.max(5, Number(e.target.value) || 20))); render(); };
      nextSteps(st).then(items => {
        const ol = box.querySelector('.bp-next ol');
        if (!ol) return;
        ol.innerHTML = items.length ? items.map(i => `<li><strong>${esc(i.name_bn || i.bn)}</strong>${badge(importanceOf(i.key || i.chapter))}
            <small>${esc(i.why)}</small></li>`).join('') : '<li>দারুণ! কোনো দুর্বল অধ্যায় পাওয়া যায়নি। নতুন অধ্যায়ে মক পরীক্ষা দাও।</li>';
      });
    }
    render();
    addEventListener('storage', e => { if (!e.key || e.key.startsWith('bondhu.mock.history') || e.key === GOAL_KEY) render(); });
    box.refresh = render;
    return box;
  }

  // The same user key /practice uses, so the main app and the practice page show one history.
  async function resolveUser() {
    const token = sessionStorage.getItem('bondhu_token') || localStorage.getItem('bondhu_token');
    if (!token) return 'guest';
    try {
      const r = await fetch('/campus/mine', {headers: {Authorization: 'Bearer ' + token}});
      if (r.ok) { const u = (await r.json()).user; return u.id ?? u.phone ?? 'guest'; }
    } catch { /* offline */ }
    return 'guest';
  }

  window.BondhuProgress = {panel, stats, localNext, resolveUser};
})();
