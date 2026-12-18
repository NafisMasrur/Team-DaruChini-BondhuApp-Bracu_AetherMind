/* /college: teacher inbox, academic weakness dashboard with the student x topic heatmap, student profile,
   CQ marking per subpart, consultations (individual / group) and practice / reassessment.
   Every figure is computed by the API from real answers; nothing here is made up. */
window.CollegeSupport = (ctx) => {
  'use strict';
  const {esc, bn, api, toast, safe, when, day, toLocalInput, fromLocalInput, icon, avatar, ring, masteryTone} = Portal;
  const S = window.Support;
  const {C, el, button} = ctx;
  const tone = s => ({strong: 'g', practice: 'y', intervention: 'r'}[s] || '');
  const SHORT = {strong: 'ভালো', practice: 'অনুশীলন', intervention: 'সাহায্য', insufficient: 'তথ্য কম'};
  const trendBars = rows => rows.length ? `<div class="trend" role="img" aria-label="পরীক্ষাভিত্তিক নম্বরের ধারা">${rows.map(t => `<span class="${tone(t.mastery >= 75 ? 'strong' : t.mastery >= 50 ? 'practice' : 'intervention')}" style="height:${Math.max(6, t.mastery || 0)}%" title="${esc(t.title)} · ${t.mastery}%"><small>${bn(t.mastery)}</small></span>`).join('')}</div>
    <p class="tight muted" style="font-size:.875rem">${rows.map(t => esc(t.title.replace(/ \(ডেমো\)$/, ''))).join(' → ')}</p>` : '<p class="muted">এখনো কোনো নম্বর নেই।</p>';

  // ------------------------------------------------------------ inbox
  let inboxFilter = 'open';
  async function inbox(box) {
    const data = await api(C('/inbox' + (inboxFilter ? '?status=' + inboxFilter : '')));
    const open = Object.entries(data.counts).filter(([k]) => k !== 'resolved').reduce((a, [, v]) => a + v, 0);
    const panel = el('div', {className: 'panel support-inbox'}, `<p class="inbox-intro">${data.role === 'admin' ? 'প্রতিষ্ঠানের সব সেকশনের অনুরোধ এখানে দেখুন। প্রয়োজনে সংশ্লিষ্ট শিক্ষককে দায়িত্ব দিন।' : 'আপনার সেকশনের যেসব অনুরোধ আপনার কাছে পাঠানো হয়েছে, সেগুলো এখানে দেখুন।'}</p>`);
    const filters = el('div', {className: 'inbox-filters'});
    const opts = [['open', `খোলা (${bn(open)})`], ['', 'সব'], ...Object.keys(S.REQ).map(k => [k, `${S.REQ[k]} (${bn(data.counts[k] || 0)})`])];
    for (const [k, n] of opts) {
      const b = button(n, async () => { inboxFilter = k; await ctx.go('inbox'); }, 'ghost small');
      b.setAttribute('aria-pressed', k === inboxFilter); filters.append(b);
    }
    panel.append(filters);
    if (!data.items.length) panel.append(el('p', {className: 'empty', textContent: 'এই তালিকায় কোনো অনুরোধ নেই।'}));
    for (const r of data.items) {
      const row = el('button', {type: 'button', className: 'inbox-row' + (r.status === 'new' ? ' fresh' : '')},
        `<div class="inbox-student"><strong>${esc(r.student.name)}</strong> <span class="meta">রোল ${esc(bn(r.roll))} · ${esc(r.classroom)}</span><br>
        <span class="inbox-topic">${esc(r.topic || r.chapter || S.subj(r.subject) || r.exam || '—')}</span> <span class="meta">· ${esc(S.SCOPE[r.scope] || r.scope)}${r.part ? ' (' + esc(r.part) + ')' : ''}${data.role === 'admin' ? ' · ' + esc(r.assigned_to) + (r.assigned_role === 'admin' ? ' (admin)' : '') : ''}</span></div>
        <div class="inbox-state">${S.reqChip(r.status)}<br><span class="meta">${esc(when(r.updated_at))}</span></div>
        ${r.last ? `<div class="last">${r.last.role === 'student' ? 'শিক্ষার্থী' : 'শিক্ষক'}: ${esc(r.last.body)}</div>` : ''}`);
      row.onclick = safe(() => openRequest(r.id));
      panel.append(row);
    }
    box.append(panel);
  }

  async function openRequest(rid) {
    const d = S.dialog('সাহায্যের অনুরোধ', true);
    async function draw(r) {
      r ??= await api('/campus/help-requests/' + rid);
      d.title(`${r.student.name} · ${r.topic || r.chapter || S.subj(r.subject) || r.exam}`);
      const q = r.question;
      const main = el('div', {}, `<p class="tight">${S.reqChip(r.status)} <span class="muted">Roll ${esc(bn(r.roll))} · ${esc(r.classroom)} · ${esc(S.SCOPE[r.scope])}${r.exam ? ' · ' + esc(r.exam) : ''} · ${esc(when(r.created_at))}</span></p>
        ${r.reasons.length ? `<p class="tight">${r.reasons.map(x => S.chip('grey', S.REASON[x] || x)).join(' ')}</p>` : ''}
        ${r.wants.length ? `<p class="tight">চায়: <strong>${r.wants.map(x => esc(S.WANT[x] || x)).join(', ')}</strong></p>` : ''}
        ${q ? `<div class="ctx"><small>প্রশ্ন ${q.part ? '(অংশ ' + esc(q.part) + ')' : ''} · ${esc(q.topic)} · ${esc(q.question_type)}</small><p>${esc(q.text)}</p>${q.part_text ? `<p><strong>${esc(q.part)})</strong> ${esc(q.part_text)}</p>` : ''}
          <p class="tight" style="color:var(--u-bad)">শিক্ষার্থীর উত্তর: ${esc(q.your_answer || 'উত্তর দেয়নি')}${q.teacher_marks !== undefined && q.teacher_marks !== null ? ` · নম্বর ${bn(q.teacher_marks)}/${bn(q.marks)}` : ''}</p>
          <p class="tight" style="color:var(--u-ok)">সঠিক উত্তর: ${esc(q.correct_answer)}</p>${q.mistake ? `<p class="tight">${S.chip('gold', S.MISTAKE[q.mistake] || q.mistake)} <span class="muted">বেছে নেওয়া option-টি এই ভুল ধরার জন্য রাখা</span></p>` : ''}</div>` : ''}
        <h3>কথোপকথন</h3>${S.thread(r.messages, 'staff')}`);
      const f = el('form', {className: 'reply'}, `<div class="filters"><label>ধরন<select name="kind"><option value="message">বার্তা</option><option value="explanation">লিখিত ব্যাখ্যা</option><option value="material">উপকরণ / লিংক</option></select></label>
        <label>লিংক (ঐচ্ছিক)<input name="link" maxlength="300" placeholder="sims.html?sim=ohm বা https://…"></label></div>
        <label>উত্তর<textarea name="body" rows="3" maxlength="4000" required placeholder="শিক্ষার্থীকে বাংলায় বা English-এ লিখুন"></textarea></label>
        <label class="check"><input type="checkbox" name="private"> শুধু শিক্ষকদের জন্য নোট (শিক্ষার্থী দেখবে না)</label><div class="row"><button class="small">পাঠান</button></div>`);
      f.onsubmit = safe(async e => { e.preventDefault(); const nr = await api(`/campus/help-requests/${rid}/messages`, 'POST', {body: f.body.value, kind: f.kind.value, link: f.link.value.trim(), private: f.private.checked}); toast(f.private.checked ? 'Private নোট রাখা হয়েছে।' : 'শিক্ষার্থীর কাছে পাঠানো হয়েছে।'); await draw(nr); });
      main.append(f);
      const side = el('div', {className: 'side-box'});
      const ts = r.topic_summary;
      side.append(el('div', {className: 'card'}, `<h3 class="tight">${esc(r.topic || S.subj(r.subject) || 'এই বিষয়')}: প্রমাণ</h3>
        ${ts ? `<p class="tight">${S.weakChip(ts.status, ts.mastery, ts.evidence)} ${S.chip('grey', S.CONF[ts.confidence])}</p>
        <p class="tight muted">সঠিক ${bn(ts.correct)} · ভুল ${bn(ts.incorrect)}${ts.partial ? ' · আংশিক ' + bn(ts.partial) : ''} · উত্তর দেয়নি ${bn(ts.unanswered)} · ${bn(ts.exams)}টি পরীক্ষা</p>
        ${Object.keys(ts.mistake_kinds).length ? `<p class="tight">${Object.entries(ts.mistake_kinds).map(([k, v]) => S.chip('gold', `${S.MISTAKE[k] || k} ×${bn(v)}`)).join(' ')}</p>` : ''}
        ${ts.repeated.length ? `<p class="tight">বারবার ভুল: ${esc(ts.repeated.join(', '))}</p>` : ''}${trendBars(ts.trend)}` : '<p class="muted">এই বিষয়ে এখনো উত্তর নেই।</p>'}`));
      if (r.weak_topics.length) side.append(el('div', {className: 'card'}, '<h3 class="tight">অন্যান্য দুর্বল টপিক</h3>' + r.weak_topics.map(t => `<p class="tight">${esc(t.topic)} ${S.weakChip(t.status, t.mastery, t.evidence)}</p>`).join('')));
      const act = el('div', {className: 'card'}, '<h3 class="tight">পদক্ষেপ</h3>');
      const st = el('select'); st.append(...Object.entries(S.REQ).map(([k, v]) => new Option(v, k))); st.value = r.status;
      const stRow = el('div', {className: 'row'}); stRow.append(st, button('অবস্থা রাখুন', async () => { await draw(await api('/campus/help-requests/' + rid, 'PATCH', {status: st.value})); toast('অবস্থা বদলানো হয়েছে।'); }, 'ghost small'));
      const acts = el('div', {className: 'actions'});
      acts.append(button('পরামর্শ সেশন নির্ধারণ', () => scheduleForm({students: [r.student], request_id: rid, start: r.requested_start, topic: r.topic || r.chapter, subject: r.subject, after: () => draw()}), 'small'),
        button('অনুশীলন দিন', () => assignForm({students: [r.student], topic: r.topic, request_id: rid, kind: 'practice', after: () => draw()}), 'ghost small'),
        button('পুনঃমূল্যায়ন দিন', () => assignForm({students: [r.student], topic: r.topic, request_id: rid, kind: 'reassessment', after: () => draw()}), 'ghost small'),
        button('শিক্ষার্থীর প্রোফাইল', () => profile(r.student.id), 'ghost small'));
      act.append(stRow, acts);
      if (r.can_reassign) {
        const sel = el('select'); sel.append(...r.teachers.map(t => new Option(t.name, t.id))); sel.value = r.assigned_to.id;
        const rr = el('div', {className: 'row'}); rr.style.marginTop = '8px';
        rr.append(el('span', {className: 'muted', textContent: 'দায়িত্ব:'}), sel, button('দিন', async () => { await draw(await api('/campus/help-requests/' + rid, 'PATCH', {assigned_to: Number(sel.value)})); toast('অনুরোধটি দেওয়া হয়েছে।'); }, 'ghost small'));
        act.append(rr);
      }
      if (r.consultations.length || r.assignments.length) act.append(el('div', {}, r.consultations.map(k => `<p class="tight">🗓 ${esc(when(k.starts_at))} · ${esc(k.location)} ${k.status === 'completed' ? S.chip('green', 'হয়ে গেছে') : S.chip('blue', 'নির্ধারিত')}</p>`).join('') +
        r.assignments.map(a => `<p class="tight">✍ ${esc(a.title)}: ${a.status === 'submitted' ? `${bn(a.score)}/${bn(a.total)}${a.change !== null && a.change !== undefined ? ` (${a.change >= 0 ? '+' : ''}${bn(a.change)}%)` : ''}` : 'বাকি'}</p>`).join('')));
      side.prepend(act);
      const grid = el('div', {className: 'req-grid'}); grid.append(main, side);
      d.body.replaceChildren(grid);
    }
    d.body.append(Portal.skeleton('list'));
    await draw();
  }

  // ------------------------------------------------------------ schedule a consultation / assign practice
  let roster = null;
  async function students() { roster ??= await api(C('/students?status=active')); return roster; }

  async function scheduleForm({start, students: pre = [], request_id = null, topic = '', subject = '', after}) {
    const d = S.dialog('পরামর্শ সেশন নির্ধারণ');
    const all = await students();
    const f = el('form', {}, `<div class="filters"><label>ধরন<select name="kind"><option value="individual">একক</option><option value="group">গ্রুপ</option></select></label>
      <label>মাধ্যম<select name="mode"><option value="physical">সামনাসামনি</option><option value="online">অনলাইন</option></select></label>
      <label>তারিখ ও সময়<input name="when" type="datetime-local" required></label><label>সময়কাল (মিনিট)<input name="minutes" type="number" min="5" max="240" value="30" required></label></div>
      <div class="filters"><label>টপিক<input name="topic" maxlength="120"></label><label>বিষয়<select name="subject"><option value="">—</option>${Object.entries(Portal.SUBJECT).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select></label>
      <label class="loc">স্থান<input name="location" maxlength="300" placeholder="রুম ২০৪"></label></div>
      <label>শিক্ষার্থীদের জন্য নির্দেশনা<textarea name="instructions" rows="2" maxlength="1000" placeholder="খাতা ও ক্যালকুলেটর নিয়ে এসো"></textarea></label>
      <label>Private নোট (শিক্ষার্থী দেখবে না)<textarea name="private_note" rows="2" maxlength="1000"></textarea></label>
      <fieldset><legend>শিক্ষার্থী</legend><input type="search" class="find" placeholder="নাম বা roll খুঁজুন"><div class="pick-students"></div></fieldset>
      <button>নির্ধারণ করুন ও জানান</button>`);
    const t = new Date(Date.now() + 86400e3); t.setHours(14, 0, 0, 0);
    f.when.value = toLocalInput(start || t.getTime() / 1000); f.topic.value = topic || ''; f.subject.value = subject && Portal.SUBJECT[subject] ? subject : '';
    const chosen = new Set(pre.map(s => s.id));
    if (chosen.size > 1) f.kind.value = 'group';
    const pick = f.querySelector('.pick-students');
    const drawPick = () => {
      const q = f.querySelector('.find').value.trim().toLowerCase();
      pick.replaceChildren(...all.filter(s => chosen.has(s.user_id) || !q || (s.name + ' ' + s.roll).toLowerCase().includes(q)).slice(0, 80).map(s => {
        const lab = el('label', {className: 'check'}); const cb = el('input', {type: 'checkbox', checked: chosen.has(s.user_id)});
        cb.onchange = () => { cb.checked ? chosen.add(s.user_id) : chosen.delete(s.user_id); if (chosen.size > 1) f.kind.value = 'group'; };
        lab.append(cb, document.createTextNode(` ${s.name} · Roll ${bn(s.roll)} · ${s.classroom}`)); return lab;
      }));
    };
    f.querySelector('.find').oninput = drawPick; drawPick();
    f.mode.onchange = () => { f.querySelector('.loc').firstChild.textContent = f.mode.value === 'online' ? 'অনলাইন লিংক' : 'স্থান'; };
    f.onsubmit = safe(async e => {
      e.preventDefault();
      if (!chosen.size) throw new Error('অন্তত একজন শিক্ষার্থী বেছে নিন।');
      if (f.kind.value === 'individual' && chosen.size > 1) throw new Error('একক সেশনে একজন শিক্ষার্থী। বেশি হলে গ্রুপ বেছে নিন।');
      await api(C('/meetings'), 'POST', {student_ids: [...chosen], kind: f.kind.value, mode: f.mode.value, subject: f.subject.value, topic: f.topic.value,
        starts_at: fromLocalInput(f.when.value), duration_minutes: Number(f.minutes.value), location: f.location.value, instructions: f.instructions.value,
        private_note: f.private_note.value, request_id});
      d.close(); toast('সেশন নির্ধারিত হয়েছে। শিক্ষার্থীরা নোটিফিকেশন পাবে।');
      await after?.();
    });
    d.body.append(f);
  }

  async function assignForm({students: pre = [], topic = '', request_id = null, consultation_id = null, kind = 'practice', after}) {
    const d = S.dialog(kind === 'reassessment' ? 'পুনঃমূল্যায়ন দিন' : 'অনুশীলন দিন');
    const f = el('form', {}, `<p class="tight">${pre.map(s => esc(s.name)).join(', ')}</p>
      <div class="filters"><label>ধরন<select name="kind"><option value="practice">অনুশীলন</option><option value="reassessment">পুনঃমূল্যায়ন</option></select></label>
      <label>টপিক<input name="topic" required maxlength="120"></label><label>প্রশ্ন সংখ্যা<input name="count" type="number" min="2" max="10" value="4"></label></div>
      <p class="tight muted bankinfo"></p><label>শিক্ষার্থীর জন্য নোট<input name="note" maxlength="600"></label><button>দিন</button>`);
    f.kind.value = kind; f.topic.value = topic || '';
    const info = async () => { if (!f.topic.value.trim()) return; const b = await api(C('/topic-bank?topic=' + encodeURIComponent(f.topic.value.trim()))); f.querySelector('.bankinfo').textContent = b.available ? `এই টপিকে ${bn(b.available)}টি প্রশ্ন আছে${b.subtopics.length ? ' (' + b.subtopics.join(', ') + ')' : ''}।` : 'এই টপিকে এখনো প্রশ্ন নেই। অন্য টপিকের নাম লিখুন।'; };
    f.topic.onchange = safe(info); safe(info)();
    f.onsubmit = safe(async e => {
      e.preventDefault();
      const made = await api(C('/assignments'), 'POST', {student_ids: pre.map(s => s.id), kind: f.kind.value, topic: f.topic.value.trim(), count: Number(f.count.value), note: f.note.value, request_id, consultation_id});
      d.close(); toast(`${bn(made.length)} জনকে দেওয়া হয়েছে। আগের নম্বর ${made[0].before_mastery ?? '—'}% রাখা হলো, পরে তুলনা দেখাবে।`);
      await after?.();
    });
    d.body.append(f);
  }

  // ------------------------------------------------------------ academic dashboard + heatmap
  const filt = {};
  // Class snapshot: average mastery (rings) per subject and where each student stands, all from the same /academic answers.
  function classSnapshot(a) {
    const subs = a.subjects.filter(s => s.evidence);
    const total = subs.reduce((n, s) => n + s.evidence, 0);
    const avg = total ? Math.round(subs.reduce((n, s) => n + s.mastery * s.evidence, 0) / total) : null;
    // a student is "needs help" with any red topic, "practice" with any amber one, "on track" when every topic is green
    const tally = {intervention: 0, practice: 0, strong: 0, insufficient: 0};
    for (const r of a.heatmap.rows) {
      const st = a.heatmap.topics.map(x => a.heatmap.cells[[r.user_id, x.subject, x.chapter, x.topic].join('|')]?.status).filter(Boolean);
      tally[st.includes('intervention') ? 'intervention' : st.includes('practice') ? 'practice' : st.includes('strong') ? 'strong' : 'insufficient']++;
    }
    const n = a.heatmap.rows.length || 1;
    const LBL = {intervention: 'সাহায্য দরকার', practice: 'অনুশীলন দরকার', strong: 'ঠিক পথে', insufficient: 'তথ্য কম'};
    const p = el('section', {className: 'panel snapshot'});
    p.innerHTML = `<div class="snap-main">${ring(avg, {size: 112, stroke: 10, tone: masteryTone(avg), label: 'গড় দক্ষতা ' + (avg == null ? '—' : avg + '%')})}
        <div><h3 class="tight">ক্লাসের গড় দক্ষতা</h3><p class="tight muted">${bn(total)}টি উত্তর থেকে · ${bn(a.heatmap.rows.length)} জন শিক্ষার্থী</p></div></div>
      <div class="snap-subjects">${subs.map(s => `<div class="snap-sub">${ring(s.mastery, {size: 64, stroke: 6, tone: masteryTone(s.mastery), label: S.subj(s.subject) + ' ' + s.mastery + '%'})}<span>${esc(S.subj(s.subject))}</span><small>${bn(s.evidence)}টি উত্তর</small></div>`).join('')}</div>
      <div class="snap-dist"><h4>শিক্ষার্থীরা কোথায়</h4>
        <div class="dist-bar" role="img" aria-label="${Object.keys(LBL).map(k => LBL[k] + ' ' + tally[k] + ' জন').join(', ')}">${Object.keys(LBL).map(k => tally[k] ? `<span class="d-${k}" style="width:${tally[k] / n * 100}%"></span>` : '').join('')}</div>
        <ul class="dist-legend">${Object.keys(LBL).map(k => `<li><i class="d-${k}"></i>${LBL[k]}<b>${bn(tally[k])}</b></li>`).join('')}</ul></div>`;
    return p;
  }
  async function academic(box) {
    const qs = new URLSearchParams(Object.entries(filt).filter(([, v]) => v !== '' && v !== null && v !== undefined)).toString();
    const a = await api(C('/academic' + (qs ? '?' + qs : '')));
    const k = a.kpi;
    box.append(el('div', {className: 'kpis kpi-grid'}, [[k.students, 'শিক্ষার্থী', 'users', ''], [k.attention, 'সাহায্য দরকার', 'flag', 'bad', 'অন্তত একটি টপিকে, বা খোলা অনুরোধ'], [k.pending_requests, 'খোলা অনুরোধ', 'inbox', ''],
      [k.upcoming_consultations, 'আসন্ন পরামর্শ', 'calendar', ''], [k.completed_consultations, 'সম্পন্ন পরামর্শ', 'calendarCheck', ''], [k.improved, 'পুনঃমূল্যায়নে উন্নতি', 'trend', 'good']]
      .map(([v, n, ic, t, note]) => `<div class="kpi-tile ${t && v ? 'kpi-' + t : ''}"><span class="kpi-ic">${icon(ic, 18)}</span><b class="stat">${bn(v)}</b><span class="kpi-label">${n}</span>${note ? `<small>${note}</small>` : ''}</div>`).join('')));
    box.append(classSnapshot(a));
    // filters
    const fp = el('details', {className: 'panel expand'}, '<summary><strong>ফিল্টার</strong> <span class="muted">' + (qs ? 'চালু আছে' : 'সব') + '</span></summary>');
    const ff = el('form', {className: 'body'});
    const opt = (name, label, items, val) => `<label>${label}<select name="${name}"><option value="">সব</option>${items.map(([v, t]) => `<option value="${esc(v)}" ${String(val ?? '') === String(v) ? 'selected' : ''}>${esc(t)}</option>`).join('')}</select></label>`;
    ff.innerHTML = `<div class="filters">${opt('klass', 'Class', a.filters.classes.map(c => [c, 'Class ' + c]), filt.klass)}${opt('section_id', 'Section', a.filters.sections.map(s => [s.id, s.label]), filt.section_id)}
      ${opt('subject', 'বিষয়', a.filters.subjects.map(s => [s, S.subj(s)]), filt.subject)}${opt('chapter', 'অধ্যায়', a.filters.chapters.map(s => [s, s]), filt.chapter)}
      ${opt('topicKey', 'টপিক', a.heatmap.topics.map(t => [[t.subject, t.chapter, t.topic].join('|'), t.topic + ' · ' + S.subj(t.subject) + ' · ' + t.chapter]), filt.topic ? [filt.subject, filt.chapter, filt.topic].join('|') : '')}${opt('exam_id', 'পরীক্ষা', a.filters.exams.map(e => [e.id, e.title]), filt.exam_id)}
      <label>শুরু<input type="date" name="from" value="${filt.date_from ? new Date(filt.date_from * 1000).toISOString().slice(0, 10) : ''}"></label><label>শেষ<input type="date" name="to" value="${filt.date_to ? new Date(filt.date_to * 1000 - 1).toISOString().slice(0, 10) : ''}"></label></div>
      <div class="row"><button class="small">প্রয়োগ করুন</button><button type="button" class="ghost small clear">সব মুছুন</button></div>`;
    ff.onsubmit = safe(async e => {
      e.preventDefault();
      for (const n of ['klass', 'section_id', 'subject', 'chapter', 'exam_id']) filt[n] = ff[n].value;
      filt.topic = '';
      if (ff.topicKey.value) [filt.subject, filt.chapter, filt.topic] = ff.topicKey.value.split('|');
      filt.date_from = ff.from.value ? new Date(ff.from.value + 'T00:00').getTime() / 1000 : '';
      filt.date_to = ff.to.value ? new Date(ff.to.value + 'T00:00').getTime() / 1000 + 86400 : '';
      await ctx.go('academic');
    });
    // choosing a class keeps only that class's sections; an incompatible section is cleared, none is picked for you
    const syncSections = () => {
      const k = ff.klass.value, keep = ff.section_id.value;
      ff.section_id.replaceChildren(new Option('সব', ''), ...a.filters.sections.filter(x => !k || x.klass === k).map(x => new Option(x.label, x.id)));
      ff.section_id.value = [...ff.section_id.options].some(o => o.value === keep) ? keep : '';
    };
    ff.klass.onchange = syncSections; syncSections();
    ff.querySelector('.clear').onclick = safe(async () => { Object.keys(filt).forEach(k => delete filt[k]); await ctx.go('academic'); });
    fp.append(ff); box.append(fp);

    const priorities = a.heatmap.topics.map(x => {
      const group = a.heatmap.rows.map(r => ({id:r.user_id, name:r.name, roll:r.roll,
        cell:a.heatmap.cells[[r.user_id,x.subject,x.chapter,x.topic].join('|')]}))
        .filter(r => r.cell?.status === 'intervention')
        .sort((l,r) => l.cell.mastery - r.cell.mastery || r.cell.evidence - l.cell.evidence);
      return {...x, group};
    }).filter(x => x.group.length).sort((l,r) => r.priority_score - l.priority_score || r.group.length - l.group.length);
    if (priorities.length) {
      const level = Portal.priorityLevel(priorities, x => x.priority_score);
      const LEVEL_BN = {5: 'সবচেয়ে জরুরি', 4: 'জরুরি', 3: 'মাঝারি', 2: 'কম জরুরি', 1: 'পরে দেখুন'};
      const plan = el('section', {className:'panel prio-panel'}, `<div class="panel-head"><div><h3 class="tight">আগে কাকে সাহায্য করবেন?</h3>
        <p class="tight muted">দক্ষতার ঘাটতি ও আগের বোর্ড প্রশ্ন মিলিয়ে টপিকগুলো জরুরি থেকে কম জরুরি ক্রমে সাজানো। নাম বেছে দল বদলাতে পারেন।</p></div>
        <a class="panel-link" href="/papers" target="_blank" rel="noopener">${icon('file', 16)}পুরোনো প্রশ্নপত্র</a></div>`);
      const list = el('div', {className:'prio-list'});
      priorities.forEach((item, idx) => {
        const {topic,subject,chapter,group,board} = item;
        const lv = level(item);
        const avg = Math.round(group.reduce((n, r) => n + r.cell.mastery, 0) / group.length);
        const block = el('details', {className:'prio-item'}, `<summary><span class="prio-rank">${bn(idx + 1)}</span>
          <span class="prio-main"><strong>${esc(topic)}</strong><small>${esc(S.subj(subject))} · ${esc(chapter)}</small></span>
          <span class="prio-meta"><span class="prio-level lv-${lv}" role="img" aria-label="অগ্রাধিকার: ${LEVEL_BN[lv]} (৫-এর মধ্যে ${bn(lv)})"><i></i><i></i><i></i><i></i><i></i></span><span class="prio-lv-text">${LEVEL_BN[lv]}</span></span>
          <span class="prio-count">${icon('users', 16)}${bn(group.length)} জন</span><span class="prio-avg">গড় দক্ষতা <b>${bn(avg)}%</b></span>${icon('chevron', 18).replace('class="i"', 'class="i prio-chev"')}</summary>`);
        const reason = board ? board.sentence_bn : 'বোর্ডে আসার হার জানা নেই: গোনা হয়েছে শুধু SSC ২০২৫ পদার্থবিজ্ঞান ও রসায়ন প্রশ্নপত্র থেকে। তাই শুধু দক্ষতার ঘাটতি ধরে সাজানো।';
        const body = el('div', {className:'prio-body'});
        body.append(el('p', {className:'prio-reason'}, `${esc(reason)} <span class="muted">${group.length > 1 ? 'পরামর্শ: দলে বুঝিয়ে দিন।' : 'পরামর্শ: একক পরামর্শ দিন।'}</span>`));
        block.open = idx === 0;
        const grid = el('div', {className:'pick-grid'});
        const picks = group.map(r => {
          const label = el('label', {className:'check pick'}, `<input type="checkbox" checked>${avatar(r.name, 'sm')}<span class="pick-text"><span class="pick-name">${esc(r.name)}</span><small>রোল ${esc(bn(r.roll))} · ${bn(r.cell.evidence)}টি উত্তর</small></span><span class="pick-pct ${masteryTone(r.cell.mastery)}">${bn(r.cell.mastery)}%</span>`);
          label.title = `${r.name} · দক্ষতা ${r.cell.mastery}% (${r.cell.evidence}টি উত্তর)`;
          grid.append(label);
          return label.querySelector('input');
        });
        const tools = el('div', {className:'pick-tools'});
        const count = el('span', {className:'muted'});
        const sync = () => { count.textContent = `${bn(picks.filter(x => x.checked).length)} / ${bn(picks.length)} জন বাছাই করা`; };
        picks.forEach(x => x.addEventListener('change', sync)); sync();
        const all = el('button', {type:'button', className:'linkish', textContent:'সবাই'}); all.onclick = () => { picks.forEach(x => { x.checked = true; }); sync(); };
        const none = el('button', {type:'button', className:'linkish', textContent:'কেউ না'}); none.onclick = () => { picks.forEach(x => { x.checked = false; }); sync(); };
        tools.append(count, all, none);
        body.append(tools, grid);
        const actions = el('div', {className:'row prio-actions'});
        for (const [kind,title,ic] of [['meet','পরামর্শ','chat'],['practice','অনুশীলন','pencil'],['reassessment','পুনঃমূল্যায়ন','repeat']]) {
          actions.append(button(title, () => {
            const selected = group.filter((_,i) => picks[i].checked);
            if (!selected.length) return toast('শিক্ষার্থী বাছুন।');
            const opts = {students:selected, topic, subject, kind, after:() => ctx.go('academic')};
            return kind === 'meet' ? scheduleForm(opts) : assignForm(opts);
          }, kind === 'meet' ? 'small' : 'ghost small'));
          actions.lastChild.insertAdjacentHTML('afterbegin', icon(ic, 16));
        }
        body.append(actions);
        block.append(body);
        list.append(block);
      });
      plan.append(list);
      box.append(plan);
    }
    // heatmap
    const hp = el('div', {className: 'panel heat-panel'}, `<div class="panel-head"><div><h3 class="tight">শিক্ষার্থী × টপিক</h3><p class="tight muted">প্রতিটি ঘরে দক্ষতা %, ঘরে চাপ দিলে কোন উত্তর থেকে হিসাব তা দেখাবে।</p></div></div>
      <div class="legend"><span><i class="cell strong"></i>ভালো ${esc(a.legend.strong)}</span><span><i class="cell practice"></i>অনুশীলন ${esc(a.legend.practice)}</span><span><i class="cell intervention"></i>সাহায্য দরকার ${esc(a.legend.intervention)}</span><span><i class="cell insufficient"></i>তথ্য কম (${esc(a.legend.insufficient)})</span></div>`);
    if (!a.heatmap.topics.length) hp.append(el('p', {className: 'empty', textContent: 'এই ফিল্টারে কোনো জমা দেওয়া উত্তর নেই।'}));
    else {
      const wrap = el('div', {className: 'heat-wrap', tabIndex: 0});
      wrap.dataset.optionalScroll = ''; wrap.setAttribute('role', 'region'); wrap.setAttribute('aria-label', 'শিক্ষার্থী × টপিক টেবিল, পাশে সরিয়ে দেখুন');
      const t = el('table', {className: 'heat'});
      t.innerHTML = `<thead><tr><th class="name">শিক্ষার্থী</th>${a.heatmap.topics.map(x => `<th scope="col" title="${esc(x.chapter)}">${esc(x.topic)}<small>${esc(S.subj(x.subject))}</small></th>`).join('')}</tr></thead>`;
      const tb = el('tbody');
      for (const r of a.heatmap.rows) {
        const tr = el('tr');
        const th = el('th', {className: 'name', scope: 'row'});
        const nb = el('button', {type: 'button', className: 'linkish'}, `${esc(r.name)}<small>Roll ${esc(bn(r.roll))} · ${esc(r.classroom)}${r.mastery !== null ? ' · ' + bn(r.mastery) + '%' : ''}</small>`);
        nb.style.cssText = 'all:unset;cursor:pointer;display:block'; nb.onclick = safe(() => profile(r.user_id));
        th.append(nb); tr.append(th);
        for (const x of a.heatmap.topics) {
          const c = a.heatmap.cells[[r.user_id,x.subject,x.chapter,x.topic].join('|')];
          const td = el('td');
          const b = el('button', {type: 'button', className: 'cell ' + (c ? c.status : 'none')});
          if (c) {
            const shown = c.status === 'insufficient' ? ['তথ্য কম', `${bn(c.evidence)}টি`] : [`${bn(c.mastery)}%`, SHORT[c.status]];
            b.innerHTML = shown.join('<br>');
            b.setAttribute('aria-label', `${shown.join(' ')}: ${r.name}, ${x.topic}, ${S.WEAK[c.status]}, ${c.evidence}টি উত্তর`);
            b.onclick = safe(() => cell(r.user_id, x.topic, x.subject, x.chapter));
          } else { b.textContent = '—'; b.disabled = true; b.setAttribute('aria-label', `— ${r.name}, ${x.topic}: কোনো উত্তর নেই`); }
          td.append(b); tr.append(td);
        }
        tb.append(tr);
      }
      t.append(tb); wrap.append(t); hp.append(wrap);
    }
    if (a.heatmap.rows.length && a.heatmap.topics.length) {
      hp.append(button('Excel-এর জন্য CSV', () => {
        const quote = v => {
          let value = String(v ?? '');
          if (/^\s*[=+@-]/.test(value)) value = "'" + value;
          return '"' + value.replaceAll('"', '""') + '"';
        };
        const rows = [['সেকশন','রোল','নাম','বিষয়','অধ্যায়','টপিক','উত্তর','দক্ষতা %','অবস্থা']];
        for (const r of a.heatmap.rows) for (const x of a.heatmap.topics) {
          const c = a.heatmap.cells[[r.user_id,x.subject,x.chapter,x.topic].join('|')];
          if (c) rows.push([r.classroom,r.roll,r.name,S.subj(x.subject),x.chapter,x.topic,c.evidence,c.mastery,SHORT[c.status]]);
        }
        const file = new Blob(['\uFEFF',rows.map(row=>row.map(quote).join(',')).join('\r\n')],{type:'text/csv;charset=utf-8'});
        const link = document.createElement('a');
        link.href = URL.createObjectURL(file);
        link.download = 'bondhu-progress.csv';
        link.click();
        setTimeout(() => URL.revokeObjectURL(link.href), 2000);
      }, 'ghost small'), button('প্রিন্ট / PDF', () => window.print(), 'ghost small'));
      hp.lastChild.insertAdjacentHTML('afterbegin', icon('printer', 16)); hp.lastChild.previousSibling.insertAdjacentHTML('afterbegin', icon('download', 16));
      const bar = el('div', {className: 'row heat-actions'}); bar.append(hp.lastChild.previousSibling, hp.lastChild); hp.append(bar);
    }
    box.append(hp);

    const grid = el('div', {className: 'grid two'});
    const hbar = (title, sub, v) => `<div class="hbar"><div class="hbar-text"><strong>${esc(title)}</strong><small>${sub}</small></div><div class="hbar-track" role="img" aria-label="${esc(title)}: ${v == null ? '—' : bn(v) + '%'}"><span class="${masteryTone(v)}" style="width:${Math.max(2, Math.min(100, v || 0))}%"></span><i style="left:50%"></i><i style="left:75%"></i></div><b class="hbar-val ${masteryTone(v)}">${S.pct(v)}</b></div>`;
    grid.append(el('div', {className: 'panel'}, '<div class="panel-head"><div><h3 class="tight">কঠিন টপিক</h3><p class="tight muted">সবচেয়ে কম গড় দক্ষতা আগে। দাগ দুটি ৫০% ও ৭৫%।</p></div></div>' + (a.difficult_topics.length ? '<div class="hbars">' + a.difficult_topics.map(t => hbar(t.topic, `${esc(S.subj(t.subject))} · ${bn(t.students)} জন${t.intervention ? ' · সাহায্য দরকার ' + bn(t.intervention) + ' জন' : ''}`, t.mastery)).join('') + '</div>' : '<p class="muted">তথ্য নেই।</p>')));
    grid.append(el('div', {className: 'panel'}, '<div class="panel-head"><div><h3 class="tight">বিষয় ও সেকশন তুলনা</h3><p class="tight muted">সব উত্তরের গড় দক্ষতা।</p></div></div><div class="hbars">' + a.subjects.map(s => hbar(S.subj(s.subject), `${bn(s.evidence)}টি উত্তর`, s.mastery)).join('') + '</div>' +
      (a.sections.length > 1 ? '<h4 style="margin-top:16px">সেকশন</h4><div class="hbars">' + a.sections.map(s => hbar(s.label, Object.entries(s.by_subject).map(([k, v]) => esc(S.subj(k)) + ' ' + bn(v) + '%').join(' · '), s.mastery)).join('') + '</div>' : '')));
    box.append(grid);
    const fw = el('div', {className: 'panel wrong-panel'}, '<div class="panel-head"><div><h3 class="tight">যে প্রশ্নে সবচেয়ে বেশি ভুল</h3><p class="tight muted">অন্তত ৩টি উত্তর আছে এমন প্রশ্ন, ভুল বা উত্তর না দেওয়ার হার অনুযায়ী।</p></div></div>');
    if (!a.frequent_wrong.length) fw.append(el('p', {className: 'muted', textContent: 'অন্তত ৩টি উত্তর আছে এমন কোনো ভুল প্রশ্ন নেই।'}));
    for (const w of a.frequent_wrong) fw.append(el('div', {className: 'ev-row wrong-row'}, `<div class="wrong-rate ${w.rate >= 60 ? 'bad' : 'warn'}"><b>${bn(w.rate)}%</b><small>ভুল / ফাঁকা</small></div>
      <div class="wrong-text"><p class="wrong-meta">${esc(w.exam)} · প্রশ্ন ${bn(w.index + 1)}${w.part ? ' (' + esc(w.part) + ')' : ''} · ${esc(w.topic)}</p><p class="tight">${esc(w.text)}</p>
      <div class="wrong-split" role="img" aria-label="${bn(w.responses)}টি উত্তর: ভুল ${bn(w.wrong)}, উত্তর দেয়নি ${bn(w.unanswered)}"><span class="bad" style="width:${w.responses ? w.wrong / w.responses * 100 : 0}%"></span><span class="none" style="width:${w.responses ? w.unanswered / w.responses * 100 : 0}%"></span></div>
      <p class="tight wrong-meta">${bn(w.responses)}টি উত্তর · ভুল ${bn(w.wrong)} · উত্তর দেয়নি ${bn(w.unanswered)}</p></div>`));
    box.append(fw);
    if (a.upcoming.length) box.append(el('div', {className: 'panel'}, '<h3>আসন্ন পরামর্শ সেশন</h3>' + a.upcoming.map(k => `<p class="tight icon-line">${icon('calendar', 16)} ${esc(when(k.starts_at))} · <strong>${esc(k.topic)}</strong> · ${esc(k.teacher)} · ${k.kind === 'group' ? 'গ্রুপ, ' + bn(k.size) + ' জন' : esc(k.students.map(s => s.name).join(', '))}</p>`).join('')));
  }

  async function cell(uid, topic, subject, chapter) {
    const d = S.dialog('প্রমাণ');
    const c = await api(C(`/academic/cell?student_id=${uid}&topic=${encodeURIComponent(topic)}${subject == null ? "" : "&subject="+encodeURIComponent(subject)+"&chapter="+encodeURIComponent(chapter)}`));
    d.title(`${c.student.name} · ${topic}`);
    const s = c.summary;
    d.body.innerHTML = `${s ? `<p>${S.weakChip(s.status, s.mastery, s.evidence)} ${S.chip('grey', S.CONF[s.confidence])}</p>
      <p class="tight muted">সঠিক ${bn(s.correct)} · ভুল ${bn(s.incorrect)}${s.partial ? ' · আংশিক ' + bn(s.partial) : ''} · উত্তর দেয়নি ${bn(s.unanswered)}${s.pending ? ' · নম্বর বাকি ' + bn(s.pending) : ''} · ${bn(s.exams)}টি পরীক্ষা</p>
      ${s.status === 'insufficient' ? '<p class="note">৩টির কম উত্তর, তাই কোনো সিদ্ধান্ত দেওয়া হয়নি।</p>' : ''}
      ${Object.keys(s.mistake_kinds).length ? `<p class="tight">${Object.entries(s.mistake_kinds).map(([k, v]) => S.chip('gold', `${S.MISTAKE[k] || k} ×${bn(v)}`)).join(' ')}</p>` : ''}
      ${s.repeated.length ? `<p class="tight">একই ধরনের প্রশ্নে একাধিক পরীক্ষায় ভুল: <strong>${esc(s.repeated.join(', '))}</strong></p>` : ''}` : ''}
      ${trendBars(c.trend)}<h3>প্রতিটি উত্তর</h3>` +
      c.evidence.map(x => `<div class="ev-row"><div class="row between"><span class="muted" style="font-size:.875rem">${esc(x.exam)}${x.part ? ' · অংশ ' + esc(x.part) : ''} · ${esc(day(x.at))}</span>${S.outChip(x.outcome)}</div>
        <p class="tight">${esc(x.text)}</p>${x.answer !== undefined && x.answer !== null ? `<p class="tight" style="font-size:14px">উত্তর: ${esc(x.answer)}${x.correct_answer && x.outcome !== 'correct' ? ` · সঠিক: ${esc(x.correct_answer)}` : ''}</p>` : ''}
        ${x.max_marks > 1 ? `<p class="tight muted" style="font-size:.875rem">নম্বর ${x.marks === null ? '—' : bn(x.marks)} / ${bn(x.max_marks)}</p>` : ''}${x.mistake ? S.chip('gold', S.MISTAKE[x.mistake] || x.mistake) : ''}</div>`).join('');
    const row = el('div', {className: 'row'}); row.style.marginTop = '12px';
    row.append(button('পূর্ণ প্রোফাইল', () => { d.close(); return profile(uid); }, 'small'),
      button('পরামর্শ সেশন', () => scheduleForm({students: [c.student], topic}), 'ghost small'),
      button('অনুশীলন দিন', () => assignForm({students: [c.student], topic}), 'ghost small'));
    d.body.append(row);
  }

  // ------------------------------------------------------------ student profile
  async function profile(uid) {
    const d = S.dialog('শিক্ষার্থীর প্রোফাইল', true);
    d.body.append(Portal.skeleton('list'));
    const p = await api(C(`/students/${uid}/profile`));
    const st = p.student, o = p.overall, at = p.attendance;
    d.title(st.name);
    const box = el('div');
    const head = el('div', {className: 'profile-head'}, `<div><p class="tight"><strong>${esc(st.name)}</strong> · Roll ${esc(bn(st.roll))} · ${esc(st.classroom)}</p>
      <p class="tight muted">${o ? `সামগ্রিক ${S.pct(o.mastery)} · ${bn(o.evidence)}টি উত্তর · ${bn(o.exams)}টি পরীক্ষা` : 'এখনো কোনো উত্তর নেই'} · উপস্থিতি ${at.rate === null ? '—' : bn(at.rate) + '%'} (${bn(at.marked)} দিন)</p></div>`);
    const acts = el('div', {className: 'actions'});
    acts.append(button('পরামর্শ সেশন নির্ধারণ', () => scheduleForm({students: [st], after: () => { d.close(); return profile(uid); }}), 'small'),
      button('অনুশীলন / পুনঃমূল্যায়ন দিন', () => assignForm({students: [st], topic: p.topics.find(t => t.status === 'intervention')?.topic || '', after: () => { d.close(); return profile(uid); }}), 'ghost small'));
    head.append(acts); box.append(head);
    box.append(el('h3', {textContent: 'পরীক্ষার ধারা'}), el('div', {}, trendBars(p.exams.map(e => ({title: e.title, mastery: e.mastery})).filter(e => e.mastery !== null))));
    const g = el('div', {className: 'grid two'});
    g.append(el('div', {className: 'card'}, '<h3 class="tight">বিষয় অনুযায়ী</h3>' + p.subjects.map(s => `<p class="tight"><strong>${esc(S.subj(s.subject))}</strong> ${S.weakChip(s.status, s.mastery, s.evidence)}<br><span class="muted" style="font-size:.875rem">ভালো: ${esc(s.strongest.join(', ') || '—')}<br>দুর্বল: ${esc(s.weakest.join(', ') || '—')}</span></p>`).join('')));
    g.append(el('div', {className: 'card'}, '<h3 class="tight">টপিক দক্ষতা</h3>' + p.topics.map(t => `<p class="tight">${esc(t.topic)} ${S.weakChip(t.status, t.mastery, t.evidence)}</p>`).join('') +
      (p.repeated.length ? `<p class="tight"><strong>বারবার ভুল:</strong> ${p.repeated.map(r => esc(r.question_type) + ' (' + esc(r.topic) + ')').join(', ')}</p>` : '')));
    box.append(g);
    const k = el('div', {className: 'card'}, `<h3 class="tight">পরামর্শ ও উন্নতি</h3>` + (p.consultations.length ? p.consultations.map(c => `<div class="ev-row"><div class="row between"><strong>${esc(c.topic)}</strong>${c.status === 'completed' ? S.chip('green', 'সম্পন্ন') : c.status === 'cancelled' ? S.chip('grey', 'বাতিল') : S.chip('blue', 'নির্ধারিত')}</div>
      <p class="tight muted" style="font-size:.875rem">${esc(when(c.starts_at))} · ${esc(c.teacher)} · ${c.kind === 'group' ? 'গ্রুপ' : 'একক'}${c.proactive ? ' · শিক্ষক নিজে ডেকেছেন' : ''}</p>${c.outcome ? `<p class="tight">ফল: ${esc(c.outcome)}</p>` : ''}
      ${c.improvement ? `<p class="tight">এই টপিকে আগে ${bn(c.improvement.before)}% (${bn(c.improvement.before_evidence)}টি উত্তর) → পরে ${bn(c.improvement.after)}% (${bn(c.improvement.after_evidence)}টি) ${S.chip(c.improvement.change > 0 ? 'green' : 'gold', (c.improvement.change > 0 ? '+' : '') + bn(c.improvement.change) + '%')}</p>` : c.status === 'completed' ? '<p class="tight muted" style="font-size:.875rem">তুলনার জন্য সেশনের পরে অন্তত ২টি উত্তর দরকার।</p>' : ''}</div>`).join('') : '<p class="muted">কোনো সেশন নেই।</p>') +
      (p.assignments.length ? '<h4>অনুশীলন ও পুনঃমূল্যায়ন</h4>' + p.assignments.map(a => `<p class="tight">${esc(a.title)}: ${a.status === 'submitted' ? `${bn(a.score)}/${bn(a.total)}${a.before_mastery !== null ? ` · আগে ${bn(a.before_mastery)}% → ${bn(a.after_mastery)}%` : ''}` : 'বাকি'}</p>`).join('') : ''));
    const r = el('div', {className: 'card'}, '<h3 class="tight">অনুরোধ ও শিক্ষকের মন্তব্য</h3>' + (p.requests.length ? p.requests.map(x => `<p class="tight">${S.reqChip(x.status)} ${esc(x.topic || S.subj(x.subject))} <span class="muted" style="font-size:.875rem">${esc(day(x.created_at))}</span></p>`).join('') : '<p class="muted">কোনো অনুরোধ নেই।</p>') +
      (p.feedback.length ? '<h4>সৃজনশীলে মন্তব্য</h4>' + p.feedback.map(f => `<p class="tight" style="font-size:14px">${esc(f.exam)} (${esc(f.part)}): ${esc(f.feedback)}</p>`).join('') : '') +
      (p.shared_practice.length ? '<h4>শিক্ষার্থীর শেয়ার করা অনুশীলন</h4>' + p.shared_practice.map(s => `<p class="tight">${esc(s.title)} · ${bn(s.score)}/${bn(s.total)}</p>`).join('') : ''));
    const g2 = el('div', {className: 'grid two'}); g2.append(k, r); box.append(g2);
    box.append(el('div', {className: 'card'}, '<h3 class="tight">পরীক্ষা</h3>' + (p.exams.length ? p.exams.map(e => `<p class="tight">${esc(e.title)} · ${bn(e.marks)}/${bn(e.max_marks)} ${e.pending ? S.chip('blue', 'নম্বর বাকি') : ''} <span class="muted" style="font-size:.875rem">${esc(day(e.at))}</span></p>`).join('') : '<p class="muted">—</p>') +
      `<h4>সাম্প্রতিক উপস্থিতি</h4><p class="tight">${at.recent.slice(0, 14).map(x => S.chip({present: 'green', late: 'gold', absent: 'red', excused: 'grey'}[x.status], bn(x.day.slice(5)))).join(' ') || '—'}</p>`));
    d.body.replaceChildren(box);
  }

  // ------------------------------------------------------------ CQ marking, subpart by subpart
  let markShow = 'pending';
  async function marking(box) {
    const rows = await api(C('/cq-marking?show=' + markShow));
    const head = el('div', {className: 'panel'}, '<p class="tight">সৃজনশীল প্রশ্নের প্রতিটি অংশে (ক/খ/গ/ঘ) রুব্রিক দেখে নম্বর দিন। নম্বর দিলেই শিক্ষার্থীর ফলাফল আর টপিক বিশ্লেষণে যোগ হয়। কোনো AI নম্বর দেয় না।</p>');
    const tabs = el('div', {className: 'inbox-filters'});
    for (const [k, n] of [['pending', 'নম্বর বাকি'], ['all', 'সব']]) { const b = button(n, async () => { markShow = k; await ctx.go('marking'); }, 'ghost small'); b.setAttribute('aria-pressed', k === markShow); tabs.append(b); }
    head.append(tabs);
    if (!rows.length) head.append(el('p', {className: 'empty', textContent: markShow === 'pending' ? 'নম্বর দেওয়া বাকি কোনো উত্তর নেই।' : 'কোনো সৃজনশীল উত্তর নেই।'}));
    box.append(head);
    for (const r of rows) {
      const c = el('details', {className: 'card expand'}, `<summary><div class="row between"><span><strong>${esc(r.name)}</strong> · Roll ${esc(bn(r.roll))} · <span class="muted">${esc(r.classroom)}</span></span>${r.pending ? S.chip('blue', 'নম্বর বাকি') : S.chip('green', 'নম্বর দেওয়া')}</div>
        <p class="tight muted">${esc(r.exam)} · প্রশ্ন ${bn(r.index + 1)} · ${esc(S.subj(r.subject))} · ${esc(r.topic)}</p></summary>`);
      c.style.marginBottom = '10px';
      const body = el('div', {className: 'body'}, `<p>${esc(r.question)}</p>`);
      for (const p of r.parts) {
        const m = el('form', {className: 'mark-part' + (p.teacher_marks !== null ? ' done' : '')}, `<strong>${esc(p.label)}) ${esc(p.text)}</strong> <span class="muted">· ${bn(p.marks)} নম্বর</span>
          <div class="answer">${esc(p.answer || 'উত্তর দেয়নি')}</div>
          ${p.rubric.length ? `<div class="rub">রুব্রিক: ${p.rubric.map(s => esc(s.step) + ' (' + bn(s.marks) + ')').join(' · ')}</div>` : ''}${p.model_answer ? `<div class="rub">নমুনা উত্তর: ${esc(p.model_answer)}</div>` : ''}
          ${p.self_marks !== null ? `<div class="rub">শিক্ষার্থীর নিজের হিসাব: ${bn(p.self_marks)}</div>` : ''}
          <div class="row" style="margin-top:6px"><label>নম্বর<input name="marks" type="number" min="0" max="${p.marks}" step="0.5" value="${p.teacher_marks ?? ''}" required></label>
          <label style="flex:1">মন্তব্য (শিক্ষার্থী দেখবে)<input name="feedback" maxlength="1000" value="${esc(p.feedback || '')}"></label><button class="small">রাখুন</button></div>`);
        if (!p.answer.trim()) { m.querySelector('[name=marks]').value = p.teacher_marks ?? 0; }
        m.onsubmit = safe(async e => {
          e.preventDefault();
          const res = await api(C(`/sittings/${r.sitting_id}/cq/${r.index}/${encodeURIComponent(p.label)}/marks`), 'PUT', {marks: Number(m.marks.value), feedback: m.feedback.value});
          m.classList.add('done'); toast(`${p.label} অংশে নম্বর রাখা হয়েছে${res.outcome === 'pending' ? '' : '। প্রশ্নটির মূল্যায়ন শেষ।'}`);
        });
        body.append(m);
      }
      c.append(body); box.append(c);
    }
  }

  // ------------------------------------------------------------ consultations and assignments
  async function consultations(box, legacy) {
    const [meets, tasks] = await Promise.all([api(C('/meetings')), api(C('/assignments'))]);
    const top = el('div', {className: 'panel'});
    const row = el('div', {className: 'row between'}, '<p class="tight">একক বা গ্রুপ পরামর্শ, অনলাইন বা সামনাসামনি। শেষ হলে পুনঃমূল্যায়ন দিন; আগে-পরের তুলনা আসল উত্তর থেকে হিসাব হয়।</p>');
    row.append(button('+ নতুন সেশন', () => scheduleForm({after: () => ctx.go('consultations')}), 'small'));
    top.append(row); box.append(top);
    const hours = await api(C('/hours?mine=true'));
    const offer = el('form', {className:'filters'}, `<label>সেকশনের শিক্ষার্থীদের জন্য ৩০ মিনিটের সময়
      <input required type="datetime-local" name="start" step="1800"></label><button>সময় প্রকাশ করুন</button>`);
    offer.onsubmit = safe(async e => {
      e.preventDefault();
      await api(C('/hours'), 'POST', {starts_at: fromLocalInput(offer.start.value)});
      await ctx.go('consultations');
    });
    top.append(offer);
    for (const h of hours) {
      const item = el('div', {className:'row'}, esc(when(h.starts_at)));
      item.append(h.requested ? 'অনুরোধ এসেছে' : button('সরান', async () => {
        await api(C('/hours/' + h.id + '/withdraw'), 'POST', {});
        await ctx.go('consultations');
      }, 'ghost small'));
      top.append(item);
    }
    const now = Date.now() / 1000;
    const up = meets.filter(k => k.status === 'scheduled'), done = meets.filter(k => k.status !== 'scheduled').reverse();
    for (const [title, list] of [['নির্ধারিত', up], ['সম্পন্ন ও বাতিল', done]]) {
      const p = el('div', {className: 'panel'}, `<h3>${title} (${bn(list.length)})</h3>`);
      if (!list.length) p.append(el('p', {className: 'muted', textContent: 'নেই।'}));
      for (const k of list) p.append(meetingCard(k, now));
      box.append(p);
    }
    const tp = el('div', {className: 'panel'}, `<h3>অনুশীলন ও পুনঃমূল্যায়ন (${bn(tasks.length)})</h3>`);
    if (!tasks.length) tp.append(el('p', {className: 'muted', textContent: 'এখনো কিছু দেওয়া হয়নি।'}));
    for (const a of tasks) tp.append(el('div', {className: 'ev-row'}, `<div class="row between"><span><strong>${esc(a.student.name)}</strong> · ${esc(a.title)}</span>${a.status === 'submitted' ? S.chip('green', `${bn(a.score)}/${bn(a.total)}`) : S.chip('gold', 'বাকি')}</div>
      <p class="tight muted" style="font-size:.875rem">${esc(when(a.created_at))}${a.before_mastery !== null ? ` · আগে ${bn(a.before_mastery)}%` : ''}${a.status === 'submitted' ? ` → এখন ${bn(a.after_mastery)}%` : ''} ${a.change > 0 ? S.chip('green', '+' + bn(a.change) + '%') : ''}</p>`));
    box.append(tp);
    const old = el('details', {className: 'panel expand'}, '<summary><strong>আগের topic follow-up (পুরোনো ব্যবস্থা)</strong></summary>');
    old.ontoggle = safe(async () => { if (!old.open || old.dataset.loaded) return; old.dataset.loaded = '1'; const b = el('div'); await legacy(b); old.append(...b.childNodes); });
    box.append(old);
  }

  function meetingCard(k, now) {
    const c = el('details', {className: 'card expand'}, `<summary><div class="row between"><span><strong>${esc(k.topic || S.subj(k.subject) || 'পরামর্শ')}</strong> · ${k.kind === 'group' ? `গ্রুপ (${bn(k.size)} জন)` : esc(k.students.map(s => s.name).join(', '))}</span>${k.status === 'scheduled' ? (k.starts_at < now ? S.chip('gold', 'সময় পেরিয়েছে') : S.chip('blue', 'নির্ধারিত')) : k.status === 'completed' ? S.chip('green', 'সম্পন্ন') : S.chip('grey', 'বাতিল')}</div>
      <p class="tight muted icon-line">${icon('calendar', 16)} ${esc(when(k.starts_at))} · ${bn(k.duration_minutes)} মিনিট · ${k.mode === 'online' ? 'অনলাইন' : 'সামনাসামনি'} · ${esc(k.teacher)}${k.proactive ? ' · নিজে থেকে ডাকা' : ''}${k.rescheduled ? ' · সময় বদলেছে' : ''}</p></summary>`);
    c.style.marginBottom = '10px';
    const b = el('div', {className: 'body'}, `${k.location ? `<p class="tight">${/^https?:/.test(k.location) ? `<a href="${esc(k.location)}" target="_blank" rel="noopener">${esc(k.location)}</a>` : icon('pin', 16) + ' ' + esc(k.location)}</p>` : ''}
      ${k.instructions ? `<p class="tight">নির্দেশনা: ${esc(k.instructions)}</p>` : ''}${k.private_note ? `<p class="tight note">Private: ${esc(k.private_note)}</p>` : ''}${k.outcome ? `<p class="tight">ফল: ${esc(k.outcome)}</p>` : ''}
      ${k.kind === 'group' ? `<p class="tight muted">${k.students.map(s => esc(s.name) + (s.attended === true ? ' (উপস্থিত)' : s.attended === false ? ' (অনুপস্থিত)' : '')).join(', ')}</p>` : ''}
      ${(k.improvement || []).map(x => `<p class="tight">${esc(x.name)}: আগে ${bn(x.before)}% → পরে ${bn(x.after)}% ${S.chip(x.change > 0 ? 'green' : 'gold', (x.change > 0 ? '+' : '') + bn(x.change) + '%')}</p>`).join('')}`);
    if (k.mine || ctx.isAdmin()) {
      const acts = el('div', {className: 'actions'});
      if (k.status === 'scheduled') {
        const when2 = el('input', {type: 'datetime-local', value: toLocalInput(k.starts_at)});
        acts.append(when2, button('সময় বদলান', async () => { await api('/campus/meetings/' + k.id, 'PATCH', {starts_at: fromLocalInput(when2.value)}); toast('সময় বদলানো হয়েছে, শিক্ষার্থীরা জানবে।'); await ctx.go('consultations'); }, 'ghost small'),
          button('সম্পন্ন হিসেবে চিহ্নিত', async () => {
            const outcome = prompt('সেশনে কী হলো? (ঐচ্ছিক, শুধু শিক্ষকরা দেখবেন)') ?? '';
            await api('/campus/meetings/' + k.id, 'PATCH', {status: 'completed', outcome, attended: k.students.map(s => s.id)});
            toast('সম্পন্ন। এবার পুনঃমূল্যায়ন দিতে পারেন।'); await ctx.go('consultations');
          }, 'small'),
          button('বাতিল', async () => { if (!confirm('সেশনটি বাতিল করবেন? শিক্ষার্থীরা জানবে।')) return; await api('/campus/meetings/' + k.id, 'PATCH', {status: 'cancelled'}); await ctx.go('consultations'); }, 'danger small'));
      }
      if (k.status === 'completed' && k.topic) acts.append(button('পুনঃমূল্যায়ন দিন', () => assignForm({students: k.students.map(s => ({id: s.id, name: s.name})), topic: k.topic, consultation_id: k.id, request_id: k.request_id, kind: 'reassessment', after: () => ctx.go('consultations')}), 'ghost small'));
      b.append(acts);
    }
    for (const s of k.students) { const pb = button(s.name + ': প্রোফাইল', () => profile(s.id), 'ghost small'); pb.style.marginTop = '6px'; b.append(pb, ' '); }
    c.append(b);
    return c;
  }

  // ------------------------------------------------------------ স্মার্ট সতর্কতা (engine alerts, not AI-written)
  const LEVEL_TONE = {urgent: 'red', high: 'gold', watch: 'blue'};
  const ENGINE_NOTE = 'স্বয়ংক্রিয় · Bondhu ইঞ্জিনের হিসাব, AI-এর লেখা নয়';
  const evRow = x => `<div class="ev-row"><div class="row between"><span class="muted" style="font-size:.875rem">${esc(x.exam)} · ${esc(x.label)}</span>${S.outChip(x.outcome)}</div>
    <p class="tight">${esc(x.text)}</p>${x.answer ? `<p class="tight" style="font-size:14px">উত্তর: ${esc(x.answer)}${x.correct_answer ? ` · সঠিক: ${esc(x.correct_answer)}` : ''}</p>` : ''}${x.mistake && x.mistake !== 'unanswered' ? S.chip('gold', S.MISTAKE[x.mistake] || x.mistake) : ''}</div>`;
  const actions = (st, t, close) => {
    const row = el('div', {className: 'row sa-actions'});
    row.append(button('দুর্বল টপিক দেখুন', () => { close?.(); return cell(st.id, t.topic, t.subject, t.chapter); }, 'small'),
      button('পরামর্শ সেশন', () => scheduleForm({students: [st], topic: t.topic, subject: t.subject}), 'ghost small'),
      button('অনুশীলন দিন', () => assignForm({students: [st], topic: t.topic}), 'ghost small'),
      button('প্রোফাইল', () => { close?.(); return profile(st.id); }, 'ghost small'));
    return row;
  };
  async function openAlert(aid) {
    const d = S.dialog('স্মার্ট সতর্কতা');
    const a = await api('/campus/help-alerts/' + aid);
    d.title(a.title);
    d.body.innerHTML = `<p class="tight">${S.chip(LEVEL_TONE[a.level] || 'gold', a.level_bn)} ${S.chip('grey', S.subj(a.subject) + ' · ' + a.chapter)} ${a.status === 'done' ? S.chip('green', 'দেখা হয়েছে') : ''}</p>
      <p class="sa-engine">${esc(ENGINE_NOTE)}</p>
      <h3>কেন</h3><ul class="sa-reasons">${a.reasons.map(r => `<li>${esc(r.text)}</li>`).join('')}</ul>
      ${a.other_topics.length ? `<p class="tight muted">আরও দুর্বল টপিক: ${esc(a.other_topics.map(o => o.topic + (o.mastery != null ? ' ' + bn(o.mastery) + '%' : '')).join(', '))}</p>` : ''}
      <h3>যে উত্তরগুলো থেকে</h3>${a.evidence.map(evRow).join('') || '<p class="muted">—</p>'}`;
    d.body.append(actions(a.student, a, d.close));
    if (a.status !== 'done') d.body.append(button('সমাধান হয়েছে বলে চিহ্নিত করুন', async () => { await api(`/campus/help-alerts/${aid}/done`, 'POST'); toast('চিহ্নিত হয়েছে।'); d.close(); }, 'ghost small'));
  }
  // overview panel: who needs help most right now, in which topic, and why
  async function smartAlerts() {
    const p = el('section', {className: 'panel smart-alerts'});
    p.setAttribute('aria-labelledby', 'saTitle');
    let r;
    try { r = await api(C('/help-alerts?limit=6')); } catch { return p; }
    p.innerHTML = `<div class="row between"><h3 id="saTitle" class="tight">কার সাহায্য সবচেয়ে বেশি দরকার</h3><span class="sa-engine">${esc(ENGINE_NOTE)}</span></div>
      <p class="tight muted" style="font-size:.875rem">পরীক্ষার উত্তর, বারবার ভুল, নম্বর কমা ও পরীক্ষা না দেওয়া থেকে হিসাব। ${r.role === 'admin' ? 'সব সেকশন ও বিষয়।' : 'শুধু আপনার সেকশন ও আপনার বিষয়।'} নতুন পরীক্ষা জমা হলেই বেলে সতর্কতা আসে।</p>`;
    if (!r.students.length) { p.append(el('p', {className: 'empty', textContent: 'এখন কারো জন্য সতর্কতা নেই।'})); return p; }
    // the server puts a fresh alert (an exam submitted in the last 3 days) first, then the rest by need
    const rows = r.students;
    const ol = el('ol', {className: 'sa-list'});
    for (const x of rows) {
      const t = x.top || {}, st = x.student;
      const li = el('li', {className: 'sa-item sa-' + x.level});
      const why = [...(t.reasons || []), ...x.student_reasons].slice(0, 3).map(q => q.text).join(' · ');
      li.innerHTML = `<div class="sa-top">${avatar(st.name)}<div class="sa-who"><p class="tight sa-name"><strong>${esc(st.name)}</strong></p><p class="tight sa-meta">রোল ${esc(bn(st.roll || '—'))} · ${esc(st.classroom)}</p></div>
        <span class="sa-tags">${x.alert?.fresh ? S.chip('blue', 'নতুন সতর্কতা') + ' ' : ''}${S.chip(LEVEL_TONE[x.level], x.level_bn)}</span></div>
        <div class="sa-topic">${t.mastery != null ? ring(t.mastery, {size: 48, stroke: 5, tone: masteryTone(t.mastery), label: 'দক্ষতা ' + t.mastery + '%'}) : ''}<div><p class="tight sa-head">${t.topic ? `${esc(t.topic)} <span class="muted">· ${esc(S.subj(t.subject))}</span>` : 'পরীক্ষায় অনুপস্থিত'}</p>
        <p class="tight muted sa-why">${esc(why)}</p></div></div>`;
      if (t.topic) li.append(actions(st, t));
      else li.append(button('প্রোফাইল', () => profile(st.id), 'ghost small'));
      ol.append(li);
    }
    p.append(ol);
    if (r.total > r.students.length) p.append(el('p', {className: 'tight muted', textContent: `আরও ${bn(r.total - r.students.length)} জন তালিকায় আছে। একাডেমিক বিশ্লেষণে সবাইকে দেখুন।`}));
    return p;
  }

  function onNotification(n) {
    if (n.ref_type === 'help_alert' && n.ref_id) return openAlert(n.ref_id);
    if (n.ref_type === 'request' && n.ref_id) return openRequest(n.ref_id);
    if (n.ref_type === 'consultation' || n.ref_type === 'assignment') return ctx.go('consultations');
    return ctx.go('inbox');
  }
  async function openCount() { try { const c = (await api(C('/inbox?status=open'))).items.filter(r => r.mine).length; return c; } catch { return 0; } }

  function sectionReport(s) {
    Object.keys(filt).forEach(key => delete filt[key]);
    Object.assign(filt, {klass:s.klass, section_id:s.id});
    return ctx.go('academic');
  }
  // a campus switch must never carry filters, roster or selection from another campus
  function resetFilters() { Object.keys(filt).forEach(key => delete filt[key]); roster = null; }
  return {sectionReport, inbox, academic, marking, consultations, profile, openRequest, openAlert, smartAlerts, onNotification, openCount, scheduleForm, assignForm, resetFilters};
};
