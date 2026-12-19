/* Connected learning for the student portal: one account, every place the student learns.
   - hub(box): the "আমার শেখার জগৎ" overview on Home (school, coaching, private teachers, exams from all of them,
     homework, consultations, learning gaps, Ask Bondhu)
   - passport(box): the Learning Passport page (one concept across environments, and who may see what)
   Every number comes from the API (GET /student/learning-passport and the existing student endpoints). Personal
   mock exams live only on this device (localStorage) and are added on screen, never sent anywhere. */
window.ConnectedHub = cfg => {
  'use strict';
  const {esc, bn, api, toast, safe, when, SUBJECT, KIND} = Portal;
  const pct = v => v === null || v === undefined ? '—' : bn(v) + '%';
  const STATUS_CLS = {intervention: 'red', practice: 'amber', strong: 'green', insufficient: 'grey'};
  const SOURCE_ICON = {school: '🏫', college: '🏫', coaching: '📚', private: '🧑‍🏫', mock: '📝'};
  const el = (tag, cls, html) => { const n = document.createElement(tag); if (cls) n.className = cls; if (html !== undefined) n.innerHTML = html; return n; };
  const quiet = p => p.catch(() => null);   // one missing source must not hide the others

  function mocks() {
    try { return JSON.parse(localStorage.getItem('bondhu.mock.history.v1.' + cfg.user()) || '[]'); } catch { return []; }
  }
  // Personal mocks are saved per subject and chapter, so they match a concept only at chapter level.
  function mockFor(concept) {
    const subj = SUBJECT[concept.subject] || '';
    const rows = mocks().filter(m => m.total && !String(m.topic).startsWith('CQ') && concept.chapter && String(m.topic).includes(concept.chapter)
      && (!subj || String(m.topic).includes(subj)));
    if (!rows.length) return null;
    const s = rows.reduce((a, m) => a + m.score, 0), t = rows.reduce((a, m) => a + m.total, 0);
    return {mastery: Math.round(s / t * 100), evidence: t, mocks: rows.length};
  }

  async function load() {
    const inst = (cfg.mine().institutions || []).filter(i => i.role === 'student' && i.status === 'active');
    const per = await Promise.all(inst.map(async i => ({
      inst: i,
      exams: (await quiet(api('/campus/' + i.id + '/exams'))) || [],
      support: (await quiet(api('/campus/' + i.id + '/my-support'))) || []})));
    const [teachers, texams, thw, tcons, pass] = await Promise.all([
      quiet(api('/student/teachers')), quiet(api('/student/teacher-exams')), quiet(api('/student/teacher-homework')),
      quiet(api('/student/teacher-consultations')), quiet(api('/student/learning-passport'))]);
    return {inst, per, teachers: (teachers?.connections || []).filter(c => c.status === 'active'),
            pending: (teachers?.connections || []).filter(c => ['pending_teacher', 'pending_student'].includes(c.status)),
            texams: texams?.exams || [], thw: thw?.homework || [], tcons: tcons?.consultations || [], pass};
  }

  function allExams(d) {
    const now = Date.now() / 1000, out = [];
    for (const {inst, exams} of d.per)
      for (const e of exams) if (e.phase !== 'completed' && !e.submitted)
        out.push({title: e.title, source: inst.name, kind: inst.kind, at: e.phase === 'ongoing' ? now : e.opens_at, open: e.phase === 'ongoing',
                  closes: e.closes_at, go: () => cfg.openCampusExams(inst.id)});
    for (const e of d.texams) if (!e.sitting && e.status === 'active' && e.closes_at > now)
      out.push({title: e.title, source: e.teacher_name, kind: 'private', at: Math.max(e.opens_at, now), open: e.opens_at <= now,
                closes: e.closes_at, go: () => cfg.go('teachers')});
    return out.sort((a, b) => a.at - b.at);
  }
  function allConsults(d) {
    const out = [];
    for (const {inst, support} of d.per) for (const s of support) if (s.status === 'scheduled' && s.scheduled_at)
      out.push({topic: s.topic, who: inst.name, at: s.scheduled_at, where: ''});
    for (const c of d.tcons) if (c.status === 'scheduled')
      out.push({topic: c.topic, who: c.teacher_name, at: c.starts_at, where: c.location, ack: c.student_ack});
    return out.sort((a, b) => a.at - b.at);
  }

  function relCard(title, icon, rows, empty) {
    const c = el('div', 'card hub-rel');
    c.innerHTML = `<h3>${icon} ${title}</h3>` + (rows.length ? '<ul class="hub-list">' + rows.join('') + '</ul>' : `<p class="muted tight">${empty}</p>`);
    return c;
  }

  async function hub(box) {
    const d = await load();
    const wrap = el('section', 'panel hub');
    wrap.innerHTML = `<div class="row between"><div><h2 class="tight">আমার শেখার জগৎ</h2>
      <p class="tight muted">এক Bondhu অ্যাকাউন্ট · স্কুল, কোচিং আর প্রাইভেট শিক্ষক সবাই এক জায়গায়</p></div></div>`;
    const school = d.inst.filter(i => i.kind !== 'coaching'), coaching = d.inst.filter(i => i.kind === 'coaching');
    const rel = el('div', 'grid hub-grid');
    rel.append(
      relCard('আমার স্কুল / কলেজ', '🏫', school.map(i => `<li><strong>${esc(i.name)}</strong><span>${esc(i.classroom)}</span></li>`),
        'এখনো কোনো স্কুলে যুক্ত নও। স্কুলের secret code দিয়ে যোগ দাও।'),
      relCard('আমার কোচিং', '📚', coaching.map(i => `<li><strong>${esc(i.name)}</strong><span>${esc(i.classroom)}</span></li>`),
        'কোনো কোচিং যুক্ত নেই।'),
      relCard('আমার প্রাইভেট শিক্ষক', '🧑‍🏫', d.teachers.map(c => `<li><strong>${esc(c.teacher_name)}</strong><span>${esc((c.subjects || []).map(s => SUBJECT[s] || s).join(', '))}</span></li>`),
        '“আমার শিক্ষকবৃন্দ” থেকে শিক্ষকের @আইডি দিয়ে অনুরোধ পাঠাও।'));
    wrap.append(rel);

    const exams = allExams(d).slice(0, 5), cons = allConsults(d).slice(0, 4);
    const hw = d.thw.filter(h => !h.submission).slice(0, 4);
    const row2 = el('div', 'grid hub-grid');
    const ex = el('div', 'card');
    ex.innerHTML = `<h3>আসন্ন পরীক্ষা</h3>` + (exams.length ? '' : '<p class="muted tight">কোনো পরীক্ষা নির্ধারিত নেই।</p>');
    const ul = el('ul', 'hub-list');
    for (const e of exams) {
      const li = el('li', '', `<strong>${esc(e.title)}</strong><span>${SOURCE_ICON[e.kind] || ''} ${esc(e.source)} · ${e.open ? '<b class="hub-live">এখন খোলা</b>' : esc(when(e.at))}</span>`);
      li.tabIndex = 0; li.className = 'hub-link'; li.onclick = safe(e.go); li.onkeydown = ev => { if (ev.key === 'Enter') li.click(); };
      ul.append(li);
    }
    ex.append(ul);
    row2.append(ex,
      relCard('পরামর্শ সেশন', '🗓️', cons.map(c => `<li><strong>${esc(c.topic || 'সেশন')}</strong><span>${esc(c.who)} · ${esc(when(c.at))}${c.where ? ' · ' + esc(c.where) : ''}${c.ack === 'pending' ? ' · <b>নিশ্চিত করো</b>' : ''}</span></li>`),
        'কোনো সেশন নির্ধারিত নেই।'),
      relCard('বাড়ির কাজ', '✍️', hw.map(h => `<li><strong>${esc(h.title)}</strong><span>${esc(h.teacher_name || '')}${h.due_at ? ' · জমা ' + esc(when(h.due_at)) : ''}</span></li>`),
        'কোনো বাড়ির কাজ বাকি নেই।'));
    wrap.append(row2);

    const gaps = el('div', 'card hub-gaps');
    const rec = d.pass?.recurring || [];
    const weak = (d.pass?.concepts || []).filter(r => r.weak_in.length && !r.recurring).slice(0, 2);
    const srcName = k => (d.pass.sources.find(s => s.key === k) || {}).label || k;
    gaps.innerHTML = `<div class="row between"><h3 class="tight">আমার শেখার ঘাটতি</h3><span class="badge">লার্নিং পাসপোর্ট</span></div>` +
      (rec.length ? rec.map(r => `<p class="tight hub-rec"><strong>${esc(r.label)}</strong> · ${bn(r.weak_in.length)}টি জায়গাতেই কম: ` +
        r.weak_in.map(k => `${esc(srcName(k))} ${pct(r.cells[k].mastery)}`).join(' · ') + '</p>').join('')
        : '<p class="tight muted">একাধিক জায়গায় একই দুর্বলতা এখনো পাওয়া যায়নি।</p>') +
      weak.map(r => `<p class="tight">${esc(r.label)} · ${esc(srcName(r.weak_in[0]))} ${pct(r.cells[r.weak_in[0]].mastery)}</p>`).join('');
    const b = el('button', 'small'); b.type = 'button'; b.textContent = 'পুরো লার্নিং পাসপোর্ট দেখো'; b.onclick = safe(() => cfg.go('passport'));
    const ask = el('a', 'ghost small button-link'); ask.href = '/#chat'; ask.textContent = '💬 Ask Bondhu';
    const act = el('div', 'row'); act.append(b, ask); gaps.append(act);
    wrap.append(gaps);
    box.append(wrap);
  }

  function examsStrip(box) {
    return load().then(d => {
      const exams = allExams(d);
      const p = el('div', 'panel');
      p.innerHTML = `<h3 class="tight">সব জায়গার আসন্ন পরীক্ষা (${bn(exams.length)})</h3><p class="tight muted">স্কুল, কোচিং ও প্রাইভেট শিক্ষকের পরীক্ষা একসাথে</p>`;
      const ul = el('ul', 'hub-list');
      for (const e of exams) {
        const li = el('li', 'hub-link', `<strong>${esc(e.title)}</strong><span>${SOURCE_ICON[e.kind] || ''} ${esc(e.source)} · ${e.open ? '<b class="hub-live">এখন খোলা</b>' : esc(when(e.at))}</span>`);
        li.tabIndex = 0; li.onclick = safe(e.go); ul.append(li);
      }
      p.append(ul); box.append(p);
    });
  }

  // ------------------------------------------------------------------ Learning Passport page
  const RESOURCES = {
    'physics:parallel_resistance': [['🧪 সার্কিট সিমুলেশন', 'sims.html?sim=ohm'], ['🎬 বাংলা ভিডিও (সময়সহ)', 'lessons.html?chapter=physics-11']],
    'physics:series_resistance': [['🧪 সার্কিট সিমুলেশন', 'sims.html?sim=ohm']],
    'physics:ohms_law': [['🧪 ওহমের সূত্র সিমুলেশন', 'sims.html?sim=ohm']],
    'physics:motion': [['🧪 গতির সিমুলেশন', 'sims.html?sim=motion']],
  };

  async function passport(box) {
    const p = await api('/student/learning-passport');
    const intro = el('div', 'panel');
    intro.innerHTML = `<h2 class="tight">আমার লার্নিং পাসপোর্ট</h2>
      <p class="tight">তোমার স্কুল, কোচিং আর প্রাইভেট শিক্ষকের পরীক্ষার ফল একই topic ধরে পাশাপাশি। কে কী দেখতে পাবে, সেটা তুমি ঠিক করো।</p>
      <p class="tight muted">${esc(p.rules.note)}</p>`;
    box.append(intro);
    const sources = p.sources.filter(s => s.evidence);
    const anyMock = p.concepts.some(mockFor);
    const tbl = el('div', 'panel passport-wrap');
    const head = sources.map(s => `<th scope="col">${SOURCE_ICON[s.kind] || ''} ${esc(s.label)}<small>${esc(s.kind_label)}</small></th>`).join('')
      + (anyMock ? '<th scope="col">📝 নিজের মক<small>এই ডিভাইসে · অধ্যায়ভিত্তিক</small></th>' : '');
    const rows = p.concepts.filter(r => r.environments).map(r => {
      const cells = sources.map(s => {
        const c = r.cells[s.key];
        if (!c || c.mastery === undefined) return '<td class="pp-none">—</td>';
        const after = c.after_support ? `<em>সাহায্যের পর ${pct(c.after_support.mastery)}</em>` : '';
        return `<td class="pp-${STATUS_CLS[c.status] || 'grey'}"><b>${pct(c.mastery)}</b><small>${bn(c.correct)}/${bn(c.evidence)} সঠিক</small>${after}</td>`;
      }).join('');
      const m = anyMock ? mockFor(r) : null;
      const mock = anyMock ? (m ? `<td class="pp-${m.mastery < 50 ? 'red' : m.mastery < 75 ? 'amber' : 'green'}"><b>${pct(m.mastery)}</b><small>${bn(m.mocks)}টি মক</small></td>` : '<td class="pp-none">—</td>') : '';
      return `<tr class="${r.recurring ? 'pp-recurring' : ''}"><th scope="row">${esc(r.label)}<small>${esc(SUBJECT[r.subject] || r.subject)}${r.recurring ? ' · <b>বারবার দুর্বল</b>' : ''}</small></th>${cells}${mock}</tr>`;
    }).join('');
    tbl.innerHTML = `<h3 class="tight">topic অনুযায়ী সব জায়গার ফল</h3><div class="passport-scroll"><table class="passport"><thead><tr><th scope="col">Topic</th>${head}</tr></thead><tbody>${rows}</tbody></table></div>
      <p class="tight muted">সবুজ ≥ ৭৫% · হলুদ ৫০–৭৪% · লাল &lt; ৫০% · ধূসর: ৩টির কম উত্তর, এখনো রায় নয়। "সাহায্যের পর" = পুনঃমূল্যায়ন বা অনুশীলনের ফল, আলাদা দেখানো।</p>`;
    box.append(tbl);

    for (const r of p.recurring) {
      const card = el('div', 'panel pp-plan');
      card.innerHTML = `<h3 class="tight">${esc(r.label)}: তোমার জন্য পরিকল্পনা</h3>
        <p class="tight">${bn(r.weak_in.length)}টি আলাদা জায়গার পরীক্ষাতেই এই topic-এ নম্বর কম এসেছে। একই ভুল বারবার হচ্ছে, তাই এখানে আগে সময় দাও।</p>`;
      const row = el('div', 'row');
      const ask = el('a', 'button-link small'); ask.href = '/#chat'; ask.textContent = '💡 ধাপে ধাপে ব্যাখ্যা (Ask Bondhu)';
      row.append(ask);
      for (const [label, href] of RESOURCES[r.key] || []) { const a = el('a', 'ghost small button-link'); a.href = href; a.textContent = label; row.append(a); }
      const pr = el('button', 'ghost small'); pr.type = 'button'; pr.textContent = '📝 নিজে অনুশীলন'; pr.onclick = safe(() => cfg.openPractice());
      const tc = el('button', 'ghost small'); tc.type = 'button'; tc.textContent = '🧑‍🏫 শিক্ষকের সাথে কথা বলো'; tc.onclick = safe(() => cfg.go('teachers'));
      row.append(pr, tc); card.append(row); box.append(card);
    }

    const share = el('div', 'panel');
    const priv = p.sources.filter(s => s.kind === 'private');
    share.innerHTML = `<h3 class="tight">কে কী দেখতে পায়</h3>
      <p class="tight">তোমার স্কুল ও কোচিং শুধু নিজেদের পরীক্ষার ফল দেখে। প্রাইভেট শিক্ষক সবসময় নিজের দেওয়া পরীক্ষার ফল দেখেন; স্কুল-কোচিংয়ের ফল দেখেন শুধু তুমি অনুমতি দিলে, আর শুধু যে বিষয় তিনি পড়ান।</p>
      <p class="tight muted">কখনো শেয়ার হয় না: ${p.never_shared.map(esc).join(', ')}। নিজের মক পরীক্ষা শুধু এই ডিভাইসে থাকে।</p>`;
    for (const s of priv) {
      const lab = el('label', 'pp-share');
      lab.innerHTML = `<input type="checkbox" ${s.sharing?.institutional_results ? 'checked' : ''}> <span><strong>${esc(s.label)}</strong> আমার স্কুল ও কোচিংয়ের ফল দেখতে পারবেন (${esc(s.detail.split(', ').map(x => SUBJECT[x] || x).join(', '))})</span>`;
      const chk = lab.querySelector('input');
      chk.onchange = safe(async () => {
        await api(`/student/teachers/connections/${s.connection_id}/sharing`, 'PATCH', {sharing_prefs: {institutional_results: chk.checked}});
        toast(chk.checked ? 'অনুমতি দেওয়া হলো। যেকোনো সময় বন্ধ করতে পারো।' : 'অনুমতি বন্ধ করা হলো।');
      });
      share.append(lab);
    }
    if (!priv.length) share.append(el('p', 'muted tight', 'কোনো প্রাইভেট শিক্ষক যুক্ত নেই।'));
    box.append(share);
  }

  return {hub, passport, examsStrip};
};
