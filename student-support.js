/* /student: exam result dashboard, CQ answers and the marks-wise self-check, "শিক্ষকের সাহায্য চাই",
   my requests and replies, consultations, practice and reassessment from teachers. Every number comes from the API. */
window.StudentSupport = (ctx) => {
  'use strict';
  const {esc, bn, api, toast, safe, when} = Portal;
  const S = window.Support;
  const cid = () => ctx.campus().id;
  const el = (tag, cls = '', html = '') => { const n = document.createElement(tag); if (cls) n.className = cls; if (html) n.innerHTML = html; return n; };
  const btn = (text, fn, cls = 'ghost small') => { const b = el('button', cls); b.type = 'button'; b.textContent = text; b.onclick = safe(fn); return b; };

  // ------------------------------------------------------------ CQ answers while sitting an exam
  function cqFieldset(q, i, sitting, onChange) {
    const f = el('fieldset', 'cq-write');
    f.disabled = sitting.submitted;
    const lg = el('legend'); lg.textContent = `${bn(i + 1)}. সৃজনশীল · পূর্ণমান ${bn(q.marks || q.parts.reduce((a, p) => a + p.marks, 0))}`; f.append(lg);
    f.append(el('p', 'stem', esc(q.text)));
    sitting.cqText ??= {};
    for (const p of q.parts) {
      const key = i + '|' + p.label;
      const lab = el('label', '', `${esc(p.label)}) ${esc(p.text)} <span class="muted">· ${bn(p.marks)} নম্বর</span>`);
      const ta = el('textarea'); ta.rows = p.marks >= 3 ? 5 : 3; ta.maxLength = 6000; ta.placeholder = 'এখানে উত্তর লেখো। লেখা থামালেই save হয়।';
      ta.value = sitting.cqText[key] || '';
      let t;
      ta.oninput = () => {
        sitting.cqText[key] = ta.value; onChange();
        clearTimeout(t);
        t = setTimeout(() => saveCq(sitting, i, p.label, ta.value), 700);
        sitting.cqFlush ??= {};
        sitting.cqFlush[key] = () => { clearTimeout(t); return saveCq(sitting, i, p.label, ta.value); };
      };
      lab.append(ta); f.append(lab);
    }
    return f;
  }
  async function saveCq(sitting, i, part, text) {
    const state = document.getElementById('saveState');
    try {
      await api(`/campus/sittings/${sitting.sitting_id}/cq/${i}/${encodeURIComponent(part)}`, 'PUT', {text});
      delete sitting.cqFlush?.[i + '|' + part];
      if (state) state.textContent = 'উত্তর save হয়েছে।';
    } catch (e) { if (state) state.textContent = 'Save হয়নি: ' + e.message; throw e; }
  }
  async function loadCq(sitting) {
    sitting.cqText = {};
    if (!sitting.questions.some(q => q.kind === 'cq')) return;
    for (const a of await api(`/campus/sittings/${sitting.sitting_id}/cq`)) sitting.cqText[a.index + '|' + a.part] = a.text;
  }
  async function flushCq(sitting) { for (const f of Object.values(sitting.cqFlush || {})) await f(); }

  // ------------------------------------------------------------ result dashboard
  async function resultView(sid) {
    const d = S.dialog('ফলাফল ও বিশ্লেষণ', true);
    d.body.replaceChildren(Portal.skeleton('list'));
    const r = await api(`/campus/sittings/${sid}/dashboard`);
    d.title(r.exam.title);
    const t = r.total, box = el('div');
    box.append(el('div', 'grid res-kpi', `<div class="card"><div class="stat">${bn(t.marks)} / ${bn(t.max_marks)}<small>প্রাপ্ত নম্বর${t.pending ? ' (শিক্ষকের নম্বর বাকি অংশ বাদে)' : ''}</small></div></div>
      <div class="card"><div class="stat">${S.pct(t.mastery)}<small>সঠিকতার হার</small></div></div>
      <div class="card"><p class="tight">সঠিক ${bn(t.correct)} · ভুল ${bn(t.incorrect)}${t.partial ? ' · আংশিক ' + bn(t.partial) : ''} · উত্তর দেওয়া হয়নি ${bn(t.unanswered)}${t.pending ? ' · নম্বর বাকি ' + bn(t.pending) : ''}</p></div>`));
    if (!r.released) box.append(el('p', 'note', 'সঠিক উত্তর, সমাধান ও রুব্রিক খুলবে পরীক্ষার সময় শেষ হলে। এখন শুধু তোমার উত্তর দেখা যাচ্ছে।'));
    const helpAll = btn('শিক্ষকের সাহায্য চাই: পুরো পরীক্ষা', () => helpDialog({scope: 'exam', sitting_id: sid, label: r.exam.title}), 'small');
    box.append(el('div', 'row', '')); box.lastChild.append(helpAll);
    if (r.requests.length) box.lastChild.append(el('span', 'muted', `এই পরীক্ষা নিয়ে ${bn(r.requests.length)}টি অনুরোধ পাঠিয়েছ।`));

    const table = (title, rows, keys) => {
      if (!rows.length) return '';
      return `<h3>${title}</h3><div class="table-wrap"><table class="bd"><thead><tr>${keys.map(k => `<th>${k[1]}</th>`).join('')}<th>নম্বর</th><th>অবস্থা</th></tr></thead><tbody>` +
        rows.map(x => `<tr>${keys.map(k => `<td>${esc(k[0] === 'subject' ? S.subj(x.subject) : x[k[0]])}</td>`).join('')}<td>${bn(x.marks)} / ${bn(x.max_marks)}</td><td>${S.weakChip(x.status, x.mastery, x.evidence)}</td></tr>`).join('') + '</tbody></table></div>';
    };
    const bd = el('details', 'card expand', '<summary><strong>বিষয়, অধ্যায় ও টপিক অনুযায়ী</strong></summary>');
    bd.open = true;
    bd.append(el('div', 'body', table('বিষয়', r.subjects, [['subject', 'বিষয়']]) + table('অধ্যায়', r.chapters, [['subject', 'বিষয়'], ['chapter', 'অধ্যায়']]) +
      table('টপিক', r.topics, [['chapter', 'অধ্যায়'], ['topic', 'টপিক']]) +
      `<p class="tight muted">${bn(3)}টির কম উত্তর থাকলে কোনো সিদ্ধান্ত দেখানো হয় না (“তথ্য কম”)।</p>`));
    box.append(bd);

    if (r.recommend.length) {
      const rec = el('div', 'card', '<h3>যেসব টপিকে আরও কাজ দরকার (তোমার সব পরীক্ষা মিলিয়ে)</h3>');
      for (const x of r.recommend) {
        const row = el('div', 'row between rec-row', `<span><strong>${esc(x.topic)}</strong> <span class="muted">${esc(S.subj(x.subject))} · ${esc(x.chapter)}</span></span>${S.weakChip(x.status, x.mastery, x.evidence)}`);
        row.append(btn('এই টপিকে সাহায্য চাই', () => helpDialog({scope: 'topic', subject: x.subject, chapter: x.chapter, topic: x.topic, label: x.topic})));
        rec.append(row);
      }
      box.append(rec);
    }

    box.append(el('h3', '', 'প্রতিটি প্রশ্ন'));
    if (r.released) box.append(btn('উত্তরসহ প্রিন্ট / PDF', () => printBondhuQuestions(r.exam.title,r.questions)));
    for (const q of r.questions) box.append(questionCard(q, r, sid));
    d.body.replaceChildren(box);
    Portal.reveal(d.body);
  }

  function questionCard(q, r, sid) {
    const c = el('details', 'card expand qcard ' + q.outcome);
    c.open = q.outcome !== 'correct';
    c.innerHTML = `<summary><div class="row between"><span class="muted">প্রশ্ন ${bn(q.index + 1)} · ${esc(S.subj(q.subject))} · ${esc(q.topic)}${q.subtopic ? ' / ' + esc(q.subtopic) : ''}</span>${S.outChip(q.outcome)}</div>
      <p class="qtext">${esc(q.text)}</p></summary>`;
    const b = el('div', 'body');
    if (q.kind === 'cq') {
      b.append(el('p', 'tight', `শিক্ষকের দেওয়া নম্বর: <strong>${bn(q.got)} / ${bn(q.marks)}</strong>${q.outcome === 'pending' ? ' (কিছু অংশে নম্বর বাকি)' : ''}`));
      for (const p of q.parts) b.append(cqPart(q, p, r, sid));
    } else {
      b.innerHTML = `<div class="miss">তোমার উত্তর — ${esc(q.your_answer ?? 'উত্তর দাওনি')}</div>
        ${r.released ? `<div class="key">সঠিক উত্তর — ${esc(q.correct_answer)}</div>` : ''}
        ${q.mistake ? `<p class="tight">${S.chip('gold', S.MISTAKE[q.mistake] || q.mistake)} <span class="muted">তুমি যে option বেছেছ সেটি এই ধরনের ভুল ধরার জন্য রাখা।</span></p>` : ''}
        ${r.released && q.concept ? `<h4>মূল ধারণা</h4><p>${esc(q.concept)}</p>` : ''}
        ${r.released && q.steps?.length ? `<h4>ধাপে ধাপে সমাধান</h4><ol>${q.steps.map(s => `<li>${esc(s)}</li>`).join('')}</ol>` : ''}`;
    }
    if (r.released) {
      const links = el('div', 'row links');
      if (q.book_ref) links.append(el('span', 'muted', '📖 ' + esc(q.book_ref)));
      if (q.video_id) { const a = el('a', 'btn ghost small'); a.href = `https://www.youtube.com/watch?v=${encodeURIComponent(q.video_id)}&t=${q.video_start || 0}s`; a.target = '_blank'; a.rel = 'noopener'; a.textContent = '▶ ভিডিও' + (q.video_start ? ` (${bn(Math.floor(q.video_start / 60))}:${bn(String(q.video_start % 60).padStart(2, '0'))} থেকে)` : ''); links.append(a); }
      if (q.simulation_id) { const a = el('a', 'btn ghost small'); a.href = 'sims.html?sim=' + encodeURIComponent(q.simulation_id); a.target = '_blank'; a.rel = 'noopener'; a.textContent = 'সিমুলেশন খোলো'; links.append(a); }
      b.append(links);
      if (!q.video_id && q.chapter_no && window.BondhuVideos?.answerLessons) {
        const v = el('div', 'videos');
        const html = window.BondhuVideos.answerLessons({subject: q.subject, lesson_chapter: q.chapter_no}, q.topic + ' ' + q.text, 10, true, 'res-' + sid + '-' + q.index) || '';
        if (html) { v.innerHTML = html; b.append(v); }
      }
    }
    if (q.similar?.length) {
      const sim = el('details', 'similar', `<summary>একই ধরনের ${bn(q.similar.length)}টি প্রশ্নে অনুশীলন</summary>`);
      sim.append(el('ol', '', q.similar.map(s => `<li>${esc(s.text)}${s.options?.length ? `<div class="muted">${s.options.map((o, j) => `${'কখগঘ'[j] || j + 1}) ${esc(o)}`).join(' · ')}</div>` : ''}</li>`).join('')));
      b.append(sim);
    }
    if (q.kind !== 'cq') b.append(btn('এই প্রশ্নে শিক্ষকের সাহায্য চাই', () => helpDialog({scope: 'question', sitting_id: sid, question_index: q.index, label: `প্রশ্ন ${bn(q.index + 1)}: ${q.text}`})));
    c.append(b);
    return c;
  }

  function cqPart(q, p, r, sid) {
    const box = el('div', 'cq-part');
    box.innerHTML = `<h4>${esc(p.label)}) ${esc(p.text)} <span class="muted">· ${bn(p.marks)} নম্বর${p.level ? ' · ' + esc(p.level) : ''}</span> ${S.outChip(p.outcome)}</h4>
      <small>তোমার উত্তর</small><p class="answer">${esc(p.answer || 'উত্তর দাওনি')}</p>
      ${p.teacher_marks !== null && p.teacher_marks !== undefined ? `<p class="tight">শিক্ষকের নম্বর: <strong>${bn(p.teacher_marks)} / ${bn(p.marks)}</strong>${p.feedback ? ` · “${esc(p.feedback)}”` : ''}</p>` : p.answer ? '<p class="tight muted">শিক্ষক এখনো এই অংশে নম্বর দেননি।</p>' : ''}`;
    if (r.released && p.rubric?.length) {
      // option B: tick the steps you really wrote and see your own marks step by step; it never changes the teacher's marks
      const rub = el('div', 'rubric', `<strong>নিজে মিলিয়ে দেখো: ধাপ অনুযায়ী নম্বর</strong>`);
      const sel = new Set(p.self_checks || []);
      const total = el('p', 'tight self-total');
      const draw = m => { total.innerHTML = `তোমার নিজের হিসাব: <strong>${bn(m)} / ${bn(p.marks)}</strong> <span class="muted">(শিক্ষকের নম্বর বদলায় না)</span>`; };
      p.rubric.forEach((s, j) => {
        const lab = el('label', 'check');
        const cb = el('input'); cb.type = 'checkbox'; cb.checked = sel.has(j);
        cb.onchange = safe(async () => {
          cb.checked ? sel.add(j) : sel.delete(j);
          const res = await api(`/campus/sittings/${sid}/cq/${q.index}/${encodeURIComponent(p.label)}/self-check`, 'PUT', {checks: [...sel]});
          draw(res.self_marks);
        });
        lab.append(cb, document.createTextNode(` ${s.step} `), el('span', 'muted', `(${bn(s.marks)})`));
        rub.append(lab);
      });
      draw(p.self_marks ?? 0);
      rub.append(total);
      if (p.model_answer) rub.append(el('p', 'model', `<small>নমুনা উত্তর</small><br>${esc(p.model_answer)}`));
      box.append(rub);
    }
    box.append(btn(`“${p.label}” অংশে শিক্ষকের সাহায্য চাই`, () => helpDialog({scope: 'cq_part', sitting_id: sid, question_index: q.index, part: p.label, label: `সৃজনশীল ${bn(q.index + 1)} (${p.label}): ${p.text}`})));
    return box;
  }

  // ------------------------------------------------------------ "শিক্ষকের সাহায্য চাই"
  let topicCache = null;
  async function myTopics() { topicCache ??= (await api(`/campus/${cid()}/my-history`)).topics; return topicCache; }

  async function helpDialog(pre = {}) {
    const d = S.dialog('শিক্ষকের সাহায্য চাই');
    const general = !pre.scope || ['subject', 'chapter', 'topic'].includes(pre.scope) && !pre.sitting_id;
    const topics = general ? await myTopics() : [];
    const f = el('form', 'help-form');
    f.innerHTML = `${pre.label ? `<p class="about"><small>${esc(S.SCOPE[pre.scope] || '')}</small><br>${esc(pre.label)}</p>` : ''}
      ${general ? `<div class="filters"><label>কী নিয়ে<select name="scope"><option value="topic">একটি টপিক</option><option value="chapter">একটি অধ্যায়</option><option value="subject">পুরো বিষয়</option></select></label>
        <label>বিষয়<select name="subject">${Object.entries(Portal.SUBJECT).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select></label>
        <label class="ch">অধ্যায়<input name="chapter" maxlength="120" list="supChapters"></label><label class="tp">টপিক<input name="topic" maxlength="120" list="supTopics"></label></div>
        <datalist id="supTopics">${[...new Set(topics.map(t => t.topic))].map(t => `<option value="${esc(t)}">`).join('')}</datalist>
        <datalist id="supChapters">${[...new Set(topics.map(t => t.chapter))].map(t => `<option value="${esc(t)}">`).join('')}</datalist>` : ''}
      <fieldset><legend>কেন সাহায্য দরকার? (এক বা একাধিক)</legend><div class="checks">${Object.entries(S.REASON).map(([k, v]) => `<label class="check"><input type="checkbox" name="reasons" value="${k}"> ${v}</label>`).join('')}</div></fieldset>
      <fieldset><legend>কীভাবে সাহায্য চাও?</legend><div class="checks">${Object.entries(S.WANT).map(([k, v]) => `<label class="check"><input type="checkbox" name="wants" value="${k}"> ${v}</label>`).join('')}</div></fieldset>
      <label>শিক্ষকের জন্য নোট (বাংলা বা English)<textarea name="note" rows="4" maxlength="2000" placeholder="যেমন: সূত্রটা বুঝি, কিন্তু কোন অঙ্কে কোনটা লাগবে বুঝতে পারি না।"></textarea></label>
      <p class="tight muted">অনুরোধটি যাবে তোমার section-এর এই বিষয়ের শিক্ষকের কাছে। শিক্ষক না থাকলে প্রতিষ্ঠানের admin দেখবেন। অন্য শিক্ষার্থীরা দেখতে পায় না।</p>
      <div class="row"><button>অনুরোধ পাঠাও</button></div>`;
    if (general) {
      const sync = () => { f.querySelector('.ch').hidden = f.scope.value === 'subject'; f.querySelector('.tp').hidden = f.scope.value !== 'topic'; };
      f.scope.onchange = sync;
      f.topic.onchange = () => { const t = topics.find(x => x.topic === f.topic.value); if (t) { f.subject.value = t.subject; f.chapter.value = t.chapter; } };
      if (pre.scope) f.scope.value = pre.scope;
      if (pre.subject) f.subject.value = pre.subject;
      if (pre.chapter) f.chapter.value = pre.chapter;
      if (pre.topic) f.topic.value = pre.topic;
      sync();
    }
    f.onsubmit = safe(async e => {
      e.preventDefault();
      const fd = new FormData(f);
      const body = {scope: general ? fd.get('scope') : pre.scope, sitting_id: pre.sitting_id ?? null, question_index: pre.question_index ?? null, part: pre.part || '',
        subject: general ? fd.get('subject') : (pre.subject || ''), chapter: general && fd.get('scope') !== 'subject' ? fd.get('chapter') : (pre.chapter || ''),
        topic: general && fd.get('scope') === 'topic' ? fd.get('topic') : (pre.topic || ''), reasons: fd.getAll('reasons'), wants: fd.getAll('wants'), note: fd.get('note')};
      if (general && body.scope === 'topic' && !body.topic.trim()) throw new Error('টপিকের নাম লেখো।');
      if (general && body.scope === 'chapter' && !body.chapter.trim()) throw new Error('অধ্যায়ের নাম লেখো।');
      const r = await api(`/campus/${cid()}/help-requests`, 'POST', body);
      d.close();
      toast(`অনুরোধ পাঠানো হয়েছে: ${r.assigned_to?.name || 'শিক্ষক'} দেখবেন।`);
      ctx.changed?.();
    });
    d.body.append(f);
  }

  // ------------------------------------------------------------ my requests, consultations, practice
  async function supportPanel() {
    const [reqs, meets, tasks] = await Promise.all([api(`/campus/${cid()}/my-help`), api(`/campus/${cid()}/my-meetings`), api(`/campus/${cid()}/my-assignments`)]);
    const wrap = el('div', 'support-panel');
    const head = el('div', 'row between', '<p class="tight">শিক্ষকের কাছে প্রশ্ন, পরামর্শ সেশন আর শিক্ষকের দেওয়া অনুশীলন সব এক জায়গায়।</p>');
    head.append(btn('+ নতুন অনুরোধ', () => helpDialog({}), 'small'));
    wrap.append(head);
    const hours = await api(`/campus/${cid()}/hours`);
    if (hours.length) {
      const form = el('form','card',`<h3>শিক্ষকের সঙ্গে ৩০ মিনিট</h3>
        <label>শিক্ষক ও সময়<select name="hour">${hours.map(h => `<option value="${h.id}">${esc(h.teacher)} · ${esc(when(h.starts_at))}</option>`).join('')}</select></label>
        <label>বিষয়<select name="subject"></select></label><label>কোন টপিকে সাহায্য চাও?<input name="topic" required maxlength="120"></label>
        <p>শিক্ষক সময় নিশ্চিত করলে বা বদলালে এখানে জানতে পারবে।</p><button>অনুরোধ পাঠাও</button>`);
      form.hour.onchange = () => {
        const subs = hours.find(h => h.id === Number(form.hour.value)).subjects;
        form.subject.replaceChildren(...(subs.includes('') ? Object.keys(Portal.SUBJECT) : subs).map(s => new Option(S.subj(s), s)));
      };
      form.hour.onchange();
      form.onsubmit = safe(async e => {
        e.preventDefault();
        const topic = form.topic.value.trim();
        if (!topic) return toast('টপিক লিখো।');
        await api(`/campus/${cid()}/help-requests`, 'POST', {hour_id:Number(form.hour.value),
          subject:form.subject.value, scope:'topic', topic, reasons:['consultation'], wants:['individual']});
        toast('শিক্ষকের কাছে সময় চেয়েছ।');
        wrap.replaceWith(await supportPanel());
      });
      wrap.append(form);
    }

    const todo = tasks.filter(a => a.status !== 'submitted');
    wrap.append(el('h3', '', `শিক্ষকের দেওয়া অনুশীলন ও পুনঃমূল্যায়ন (${bn(tasks.length)})`));
    if (!tasks.length) wrap.append(el('p', 'empty', 'এখনো কিছু দেওয়া হয়নি।'));
    for (const a of [...todo, ...tasks.filter(a => a.status === 'submitted')]) {
      const c = el('div', 'card task', `<div class="row between"><strong>${esc(a.title)}</strong>${a.status === 'submitted' ? S.chip('green', 'জমা দেওয়া') : S.chip('gold', 'বাকি')}</div>
        ${a.note ? `<p class="tight">শিক্ষক: “${esc(a.note)}”</p>` : ''}<p class="tight muted">${bn(a.total)}টি প্রশ্ন · ${esc(when(a.created_at))}</p>
        ${a.status === 'submitted' ? `<p class="tight">ফল: <strong>${bn(a.score)} / ${bn(a.total)}</strong>${a.before_mastery !== null && a.before_mastery !== undefined ? ` · আগে এই টপিকে ${bn(a.before_mastery)}%, এখন ${bn(a.after_mastery)}% ${a.change > 0 ? S.chip('green', '+' + bn(a.change) + '%') : ''}` : ''}</p>` : ''}`);
      c.append(btn(a.status === 'submitted' ? 'উত্তর দেখো' : 'শুরু করো', () => takeAssignment(a.id), a.status === 'submitted' ? 'ghost small' : 'small'));
      wrap.append(c);
    }

    const now = Date.now() / 1000;
    const up = meets.filter(k => k.status === 'scheduled' && k.starts_at + k.duration_minutes * 60 >= now).sort((a, b) => a.starts_at - b.starts_at);
    const past = meets.filter(k => !up.includes(k));
    wrap.append(el('h3', '', `পরামর্শ সেশন (${bn(meets.length)})`));
    if (!meets.length) wrap.append(el('p', 'empty', 'এখনো কোনো পরামর্শ সেশন নেই।'));
    for (const k of [...up, ...past]) wrap.append(meetingCard(k));

    wrap.append(el('h3', '', `আমার অনুরোধ (${bn(reqs.length)})`));
    if (!reqs.length) wrap.append(el('p', 'empty', 'এখনো কোনো অনুরোধ পাঠাওনি। পরীক্ষার ফলাফল থেকে বা উপরের বোতাম দিয়ে পাঠাতে পারো।'));
    for (const r of reqs) wrap.append(requestCard(r));
    return wrap;
  }

  function meetingCard(k) {
    const isLink = /^https?:\/\//.test(k.location);
    return el('div', 'card meet', `<div class="row between"><strong>${esc(k.topic || S.subj(k.subject) || 'পরামর্শ')}</strong>${k.status === 'scheduled' ? S.chip('blue', 'নির্ধারিত') : k.status === 'completed' ? S.chip('green', 'হয়ে গেছে') : S.chip('grey', 'বাতিল')}</div>
      <p class="tight">${esc(k.teacher)} · ${k.kind === 'group' ? `গ্রুপ সেশন (${bn(k.size)} জন)` : 'একক সেশন'} · ${k.mode === 'online' ? 'অনলাইন' : 'সামনাসামনি'}</p>
      <p class="tight">🗓 ${esc(when(k.starts_at))} · ${bn(k.duration_minutes)} মিনিট${k.rescheduled ? ' · ' + S.chip('gold', 'সময় বদলেছে') : ''}</p>
      ${k.location ? `<p class="tight">${isLink ? `<a href="${esc(k.location)}" target="_blank" rel="noopener">অনলাইন লিংক খোলো</a>` : '📍 ' + esc(k.location)}</p>` : ''}
      ${k.instructions ? `<p class="tight">নির্দেশনা: ${esc(k.instructions)}</p>` : ''}`);
  }

  function requestCard(r) {
    const c = el('details', 'card expand req');
    c.innerHTML = `<summary><div class="row between"><strong>${esc(r.topic || r.chapter || S.subj(r.subject) || r.exam || 'অনুরোধ')}</strong>${S.reqChip(r.status)}</div>
      <p class="tight muted">${esc(S.SCOPE[r.scope] || r.scope)}${r.exam ? ' · ' + esc(r.exam) : ''}${r.part ? ' · অংশ ' + esc(r.part) : ''} · ${esc(r.assigned_to?.name || '')} · শেষ আপডেট ${esc(when(r.updated_at))}</p></summary>`;
    const b = el('div', 'body');
    const draw = r => {
      b.innerHTML = `${r.reasons.length ? `<p class="tight">${r.reasons.map(x => S.chip('grey', S.REASON[x] || x)).join(' ')}</p>` : ''}
        ${r.wants.length ? `<p class="tight muted">চেয়েছ: ${r.wants.map(x => esc(S.WANT[x] || x)).join(', ')}</p>` : ''}
        ${r.question ? `<div class="ctx"><small>প্রশ্ন</small><p>${esc(r.question.text)}${r.question.part_text ? '<br>' + esc(r.question.part + ') ' + r.question.part_text) : ''}</p></div>` : ''}
        ${S.thread(r.messages, 'student')}
        ${r.consultations.map(k => `<p class="tight">🗓 পরামর্শ: ${esc(when(k.starts_at))} · ${esc(k.location || '')} ${k.status === 'completed' ? S.chip('green', 'হয়ে গেছে') : ''}</p>`).join('')}
        ${r.assignments.map(a => `<p class="tight">✍ ${esc(a.title)} · ${a.status === 'submitted' ? bn(a.score) + '/' + bn(a.total) : 'বাকি'}</p>`).join('')}`;
      const f = el('form', 'reply', '<label>উত্তর লেখো<textarea name="body" rows="2" maxlength="4000" required></textarea></label><button class="small">পাঠাও</button>');
      f.onsubmit = safe(async e => { e.preventDefault(); const nr = await api(`/campus/help-requests/${r.id}/messages`, 'POST', {body: f.body.value}); toast('পাঠানো হয়েছে।'); draw(nr); c.querySelector('summary .chip').outerHTML = S.reqChip(nr.status); });
      b.append(f);
    };
    draw(r);
    c.append(b);
    c.dataset.rid = r.id;
    return c;
  }

  async function openRequest(rid) {
    const r = await api(`/campus/help-requests/${rid}`);
    const d = S.dialog('আমার অনুরোধ');
    const card = requestCard(r); card.open = true;
    d.body.append(card);
  }

  // ------------------------------------------------------------ take practice / reassessment
  async function takeAssignment(aid) {
    const a = await api(`/campus/assignments/${aid}`);
    const d = S.dialog(a.title);
    const draw = a => {
      d.body.replaceChildren();
      if (a.note) d.body.append(el('p', 'note', 'শিক্ষক: ' + esc(a.note)));
      const f = el('form');
      a.questions.forEach((q, i) => {
        const fs = el('fieldset', a.status === 'submitted' ? 'done ' + q.outcome : '');
        fs.innerHTML = `<legend>${bn(i + 1)}. ${esc(q.text)}</legend>` + q.options.map((o, j) => `<label class="option"><input type="radio" name="q${i}" value="${j}" ${a.answers?.[i] === j ? 'checked' : ''} ${a.status === 'submitted' ? 'disabled' : ''}> ${esc(o)}${a.status === 'submitted' && j === q.correct ? ' ✓' : ''}</label>`).join('') +
          (a.status === 'submitted' ? `${S.outChip(q.outcome)}${q.solution ? `<p class="tight muted">${esc(q.solution).replace(/\n/g, '<br>')}</p>` : ''}` : '');
        f.append(fs);
      });
      if (a.status === 'submitted') {
        d.body.append(el('div', 'result-hero', `<div class="score stat">${bn(a.score)} / ${bn(a.total)}<small>${a.before_mastery !== null && a.before_mastery !== undefined ? `আগে এই টপিকে ${bn(a.before_mastery)}% · এখন ${bn(a.after_mastery)}%` : 'জমা দেওয়া হয়েছে'}</small></div>`));
      } else {
        f.append(el('button', '', 'জমা দাও'));
        f.onsubmit = safe(async e => {
          e.preventDefault();
          const answers = {};
          a.questions.forEach((_, i) => { const v = f.querySelector(`[name=q${i}]:checked`); if (v) answers[i] = Number(v.value); });
          if (Object.keys(answers).length < a.questions.length && !confirm('সব প্রশ্নের উত্তর দাওনি। তবুও জমা দেবে?')) return;
          draw(await api(`/campus/assignments/${aid}/submit`, 'POST', {answers}));
          toast('জমা হয়েছে। শিক্ষক ফল দেখতে পাবেন।');
          ctx.changed?.();
        });
      }
      d.body.append(f);
    };
    draw(a);
  }

  // ------------------------------------------------------------ exam history with results and help
  async function historyPanel() {
    const h = await api(`/campus/${cid()}/my-history`);
    topicCache = h.topics;
    const wrap = el('div', 'panel');
    wrap.append(el('h2', '', 'আমার পরীক্ষার ফলাফল'));
    if (!h.exams.length) { wrap.append(el('p', 'empty', 'এই প্রতিষ্ঠানে জমা দেওয়া কোনো পরীক্ষা নেই।')); return wrap; }
    const list = el('div', 'hist');
    for (const x of h.exams) {
      const row = el('div', 'hist-row', `<div><strong>${esc(x.title)}</strong><br><span class="muted">${esc(when(x.submitted_at))} · ${esc(x.subjects.map(S.subj).join(', '))}</span></div>
        <div class="score-cell">${bn(x.marks)} / ${bn(x.max_marks)}${x.pending ? `<br>${S.chip('blue', 'নম্বর বাকি')}` : ''}</div>`);
      const act = el('div', 'row');
      act.append(btn('ফলাফল ও বিশ্লেষণ', () => resultView(x.sitting_id), 'small'), btn('সাহায্য চাই', () => helpDialog({scope: 'exam', sitting_id: x.sitting_id, label: x.title})));
      row.append(act); list.append(row);
    }
    wrap.append(list);
    const strong = h.topics.filter(t => t.status === 'strong'), weak = h.topics.filter(t => t.status === 'intervention' || t.status === 'practice');
    const few = h.topics.filter(t => t.status === 'insufficient');
    const tp = el('div', 'grid two');
    tp.append(el('div', 'card', `<h3>শক্তির জায়গা</h3>${strong.length ? strong.map(t => `<p class="tight">${esc(t.topic)} ${S.weakChip(t.status, t.mastery, t.evidence)}</p>`).join('') : '<p class="muted">এখনো যথেষ্ট তথ্য নেই।</p>'}`));
    tp.append(el('div', 'card', `<h3>যেখানে আরও কাজ দরকার</h3>${weak.length ? weak.map(t => `<p class="tight">${esc(t.topic)} ${S.weakChip(t.status, t.mastery, t.evidence)}${t.repeated.length ? `<br><span class="muted">বারবার ভুল: ${esc(t.repeated.join(', '))}</span>` : ''}</p>`).join('') : '<p class="muted">কোনো দুর্বল টপিক পাওয়া যায়নি।</p>'}
      ${few.length ? `<p class="tight muted">${bn(few.length)}টি টপিকে এখনো ৩টির কম উত্তর, তাই কোনো সিদ্ধান্ত দেখানো হয়নি।</p>` : ''}`));
    wrap.append(tp);
    return wrap;
  }

  // ------------------------------------------------------------ opt-in: share one personal mock result with the institution
  function shareButton(result) {
    const b = btn('প্রতিষ্ঠানের সাথে শেয়ার করো', async () => {
      if (!confirm('এই মক পরীক্ষার ফল (শিরোনাম ও নম্বর) ' + ctx.campus().name + '-এর শিক্ষকরা দেখতে পাবেন। শেয়ার করবে?')) return;
      await api(`/campus/${cid()}/share-practice`, 'POST', {title: String(result.topic).slice(0, 160), topic: String(result.topic).slice(0, 120), score: result.score, total: Math.max(1, result.total), taken_at: result.at / 1000});
      b.disabled = true; b.textContent = 'শেয়ার করা হয়েছে';
      toast('শেয়ার করা হয়েছে। বাকি মক পরীক্ষা আগের মতোই শুধু তোমার।');
    });
    return b;
  }

  async function todayTasks() {
    const [tasks, meets] = await Promise.all([api(`/campus/${cid()}/my-assignments`), api(`/campus/${cid()}/my-meetings`)]);
    const now = Date.now() / 1000;
    return [...tasks.filter(a => a.status !== 'submitted').map(a => `শিক্ষকের দেওয়া ${a.kind === 'reassessment' ? 'পুনঃমূল্যায়ন' : 'অনুশীলন'}: ${esc(a.topic)}`),
      ...meets.filter(k => k.status === 'scheduled' && k.starts_at >= now - 3600).map(k => `পরামর্শ সেশন: ${esc(k.topic)} · ${esc(when(k.starts_at))}`)];
  }

  function onNotification(n) {
    if (n.ref_type === 'request' && n.ref_id) return openRequest(n.ref_id);
    if (n.ref_type === 'assignment' && n.ref_id) return takeAssignment(n.ref_id);
    return ctx.openSupport?.();
  }

  return {cqFieldset, loadCq, flushCq, resultView, helpDialog, supportPanel, historyPanel, shareButton, todayTasks, takeAssignment, onNotification};
};
