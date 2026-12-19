/* "আমার শিক্ষকবৃন্দ / My Teachers" module for /student portal. */
window.StudentTeachers = (() => {
  'use strict';
  const P = window.Portal;
  const { esc, bn, api, toast, safe, when, SUBJECT } = P;

  async function render(out) {
    const [tData, exData, hwData, consData, assignData, helpData] = await Promise.all([
      api('/student/teachers'),
      api('/student/teacher-exams'),
      api('/student/teacher-homework'),
      api('/student/teacher-consultations'),
      api('/student/teacher-assignments'),
      api('/student/teacher-help'),
    ]);

    const conns = tData.connections || [];
    const active = conns.filter(c => c.status === 'active');
    const pendingOut = conns.filter(c => c.status === 'pending_teacher');
    const pendingIn = conns.filter(c => c.status === 'pending_student');
    const instTeachers = tData.institutional_teachers || [];
    const exams = exData.exams || [];
    const hws = hwData.homework || [];
    const consults = consData.consultations || [];
    const assigns = assignData.assignments || [];
    const helps = helpData.requests || [];

    out.innerHTML = `
      <div class="panel">
        <h2>আমার শিক্ষকবৃন্দ ও টিউশন</h2>
        <div class="handle-grid">
          <div>
            <div data-my-id></div>
            <p class="handle-hint">শিক্ষককে এই আইডি দিলে তিনি তোমাকে আমন্ত্রণ পাঠাতে পারবেন।</p>
          </div>
          <div>
            <div data-find-teacher></div>
            <form id="requestTeacherForm" hidden>
              <label class="handle-consent"><input type="checkbox" name="guardian_consent" required> অভিভাবকের সম্মতি আছে</label>
              <button type="submit">অনুরোধ পাঠাও</button>
            </form>
          </div>
        </div>
      </div>

      ${pendingOut.length ? `<div class="panel">
        <h3>শিক্ষকের অনুমোদনের অপেক্ষায়</h3>
        ${pendingOut.map(c => `<div class="row between handle-contact">
          <div><strong>${esc(c.teacher_name)}</strong> <span dir="ltr">${esc(c.teacher_handle)}</span></div>
          <button type="button" class="ghost small" data-tdisc="${c.id}">অনুরোধ বাতিল</button>
        </div>`).join('')}
      </div>` : ''}

      ${pendingIn.length ? `
        <div class="panel" style="margin-top:14px;border-left:4px solid #2563eb">
          <h3>শিক্ষকের আমন্ত্রণ (${bn(pendingIn.length)})</h3>
          ${pendingIn.map(c => `
            <div class="row between" style="padding:8px 0;border-bottom:1px solid #edf2f1">
              <div><strong>${esc(c.teacher_name)}</strong> (${esc(c.teacher_handle)}) · <small>${c.subjects.map(s => esc(SUBJECT[s] || s)).join(', ')}</small></div>
              <div class="row" style="gap:6px">
                <label class="handle-consent"><input type="checkbox" data-consent="${c.id}"> অভিভাবকের সম্মতি আছে</label>
                <button type="button" class="small" data-tdec="${c.id}" data-ok="1">গ্রহণ করো</button>
                <button type="button" class="ghost small" data-tdec="${c.id}" data-ok="0">প্রত্যাখ্যান</button>
              </div>
            </div>`).join('')}
        </div>` : ''}

      <div class="panel" style="margin-top:14px">
        <h3>স্বাধীন ও প্রাইভেট শিক্ষক (${bn(active.length)})</h3>
        ${active.length ? active.map(c => {
          const sp = c.sharing_prefs || {};
          return `
            <div style="padding:10px 0;border-bottom:1px solid #edf2f1">
              <div class="row between">
                <div><strong>${esc(c.teacher_name)}</strong> <small>(${esc(c.teacher_handle)})</small><br><small>বিষয়: ${c.subjects.map(s => esc(SUBJECT[s] || s)).join(', ')}</small></div>
                <button type="button" class="ghost small" data-tdisc="${c.id}">সংযোগ বিচ্ছিন্ন</button>
              </div>
              <div class="row" style="gap:12px;margin-top:8px;font-size:.875rem;flex-wrap:wrap">
                <label><input type="checkbox" data-share="${c.id}" data-k="subject_perf" ${sp.subject_perf ? 'checked' : ''}> নির্ধারিত বিষয়ের অগ্রগতি</label>
                <label><input type="checkbox" data-share="${c.id}" data-k="personal_mock" ${sp.personal_mock ? 'checked' : ''}> ব্যক্তিগত মক টেস্ট</label>
                <label><input type="checkbox" data-share="${c.id}" data-k="personal_practice" ${sp.personal_practice ? 'checked' : ''}> ব্যক্তিগত অনুশীলন</label>
                <label><input type="checkbox" data-share="${c.id}" data-k="institutional_results" ${sp.institutional_results ? 'checked' : ''}> প্রতিষ্ঠানের ফলাফল</label>
              </div>
            </div>`;
        }).join('') : '<p>এখনো কোনো স্বাধীন শিক্ষকের সাথে যুক্ত নও।</p>'}
        ${instTeachers.length ? `<hr><h4>প্রতিষ্ঠানের শিক্ষকবৃন্দ</h4>${instTeachers.map(t => `<div style="padding:4px 0"><small><strong>${esc(t.teacher_name)}</strong> · ${esc(t.campus_name)} (${esc(SUBJECT[t.subject] || t.subject)})</small></div>`).join('')}` : ''}
      </div>

      <div class="panel" style="margin-top:14px">
        <h3>স্বাধীন শিক্ষকের পরীক্ষাসমূহ (${bn(exams.length)})</h3>
        ${exams.length ? exams.map(e => `
          <div class="row between" style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <div>
              <strong>${esc(e.title)}</strong> <span class="badge">স্বাধীন শিক্ষক: ${esc(e.teacher_name)}</span>
              <br><small>${esc(SUBJECT[e.subject] || e.subject)} · ${bn(e.question_count)}টি প্রশ্ন · ${bn(e.duration_minutes)} মিনিট</small>
            </div>
            <div class="row" style="gap:6px">
              ${e.sitting && e.sitting.submitted_at
                ? `<button type="button" class="small" data-tres="${e.sitting.id}">ফলাফল (${bn(e.sitting.score)}/${bn(e.sitting.max_score)})</button>`
                : `<button type="button" class="small" data-tstart="${e.id}">পরীক্ষা দাও</button>`}
            </div>
          </div>`).join('') : '<p>কোনো নির্ধারিত পরীক্ষা নেই।</p>'}
        <div id="tExamStage" style="margin-top:12px"></div>
      </div>

      <div class="panel" style="margin-top:14px">
        <h3>পুনর্মূল্যায়ন ও বাড়ির কাজ</h3>
        ${assigns.map(a => `
          <div style="padding:8px 0;border-bottom:1px solid #edf2f1">
            <div class="row between"><strong>${esc(a.title)}</strong> <span class="badge">${esc(a.teacher_name)} · ${esc(a.status)}</span></div>
            ${a.status === 'assigned' ? `<form class="tAssignForm" data-aid="${a.id}" style="margin-top:8px">${(a.questions || []).map((q, i) => `
              <div style="margin-bottom:8px"><strong>${bn(i + 1)}. ${esc(q.text)}</strong><br>${(q.options || []).map((o, oi) => `<label style="display:block;font-size:.875rem"><input type="radio" name="q_${i}" value="${oi}"> ${esc(o)}</label>`).join('')}</div>`).join('')}<button type="submit" class="small">জমা দাও</button></form>`
              : `<small>স্কোর: ${bn(a.score)}/${bn(a.total)}</small>`}
          </div>`).join('')}
        ${hws.map(h => `
          <div style="padding:8px 0;border-bottom:1px solid #edf2f1">
            <strong>বাড়ির কাজ: ${esc(h.title)}</strong> <small>(${esc(h.teacher_name)})</small>
            ${h.submission ? `<br><small>জমা দেওয়া হয়েছে · অবস্থা: ${esc(h.submission.status)}${h.submission.marks != null ? ' · নম্বর: ' + bn(h.submission.marks) : ''}</small>` : `
              <form class="tHwForm row" data-hid="${h.id}" style="gap:6px;margin-top:6px"><input name="content" required placeholder="তোমার উত্তর লিখো..." style="flex:1"><button type="submit" class="small">জমা</button></form>`}
          </div>`).join('')}
        ${!assigns.length && !hws.length ? '<p>কোনো কাজ বাকি নেই।</p>' : ''}
      </div>

      <div class="panel" style="margin-top:14px">
        <h3>পরামর্শ সেশন ও শিক্ষকের বার্তা</h3>
        ${consults.map(c => `
          <div class="row between" style="padding:8px 0;border-bottom:1px solid #edf2f1">
            <div><strong>${esc(c.topic || SUBJECT[c.subject] || c.subject)}</strong> · <small>${esc(c.teacher_name)} · ${when(c.starts_at)} · ${esc(c.location)}</small></div>
            ${c.student_ack === 'pending' ? `<button type="button" class="small" data-cack="${c.id}">নিশ্চিত করো</button>` : `<span class="badge">${esc(c.student_ack)}</span>`}
          </div>`).join('')}
        ${active.length ? `
          <form id="tHelpForm" style="margin-top:12px">
            <h4>শিক্ষকের সাহায্য চাই / ব্যক্তিগত নোট পাঠাও</h4>
            <div class="row" style="gap:8px;flex-wrap:wrap">
              <select name="teacher_id" required>${active.map(c => `<option value="${c.teacher_id}">${esc(c.teacher_name)}</option>`).join('')}</select>
              <input name="subject" placeholder="বিষয় (physics/chemistry/math)" style="width:170px">
              <input name="topic" placeholder="টপিক" style="width:170px">
            </div>
            <textarea name="note" rows="2" required placeholder="স্যার/ম্যাম, কোন জায়গায় সমস্যা হচ্ছে লিখো..." style="width:100%;margin-top:8px"></textarea>
            <button type="submit" class="small" style="margin-top:6px">শিক্ষককে পাঠাও</button>
          </form>` : ''}
        ${helps.map(r => `
          <div style="padding:8px 0;border-bottom:1px solid #edf2f1">
            <strong>${esc(r.teacher_name)}</strong> · <small>${esc(r.topic || r.subject)} · ${esc(r.status)}</small>
            ${(r.messages || []).map(m => `<div style="margin-top:4px;font-size:.875rem;padding:4px 8px;background:${m.role === 'teacher' ? '#e0f2fe' : '#f8fafc'};border-radius:6px"><strong>${m.role === 'teacher' ? esc(r.teacher_name) : 'তুমি'}:</strong> ${esc(m.body)}</div>`).join('')}
          </div>`).join('')}
      </div>`;

    const bind = (sel, fn) => out.querySelectorAll(sel).forEach(fn);
    P.identity(out.querySelector('[data-my-id]'), tData.student_handle, 'তোমার বন্ধু শিক্ষার্থী আইডি');
    const request = out.querySelector('#requestTeacherForm');
    const match = P.findAccount(out.querySelector('[data-find-teacher]'), 'teacher', request);
    request.onsubmit = safe(async () => {
      await api('/student/teachers/request', 'POST', {
        ...match(), guardian_consent: request.elements.guardian_consent.checked,
      });
      toast('অনুরোধ পাঠানো হয়েছে। শিক্ষক অনুমোদন করলে যুক্ত হবে।');
      await render(out);
    });
    bind('[data-tdec]', b => {
      b.onclick = safe(async () => {
        const consent = out.querySelector(`[data-consent="${b.dataset.tdec}"]`).checked;
        if (b.dataset.ok === '1' && !consent) return toast('আগে অভিভাবকের সম্মতি নিশ্চিত করো।', true);
        await api(`/student/teachers/connections/${b.dataset.tdec}/decide`, 'POST', {
          accept: b.dataset.ok === '1', guardian_consent: consent,
        });
        toast('সিদ্ধান্ত সংরক্ষিত হয়েছে');
        render(out);
      });
    });
    bind('[data-tdisc]', b => {
      b.onclick = safe(async () => {
        await api(`/student/teachers/connections/${b.dataset.tdisc}`, 'DELETE');
        toast(pendingOut.some(c => c.id === Number(b.dataset.tdisc)) ? 'অনুরোধ বাতিল হয়েছে' : 'সংযোগ বিচ্ছিন্ন হয়েছে');
        render(out);
      });
    });
    bind('[data-share]', chk => {
      chk.onchange = safe(async () => {
        await api(`/student/teachers/connections/${chk.dataset.share}/sharing`, 'PATCH', {
          sharing_prefs: { [chk.dataset.k]: chk.checked },
        });
        toast('শেয়ারিং অনুমতি আপডেট হয়েছে');
      });
    });
    bind('[data-tstart]', b => {
      b.onclick = safe(async () => {
        const st = await api(`/student/teacher-exams/${b.dataset.tstart}/start`, 'POST');
        const stage = out.querySelector('#tExamStage');
        if (st.submitted) { toast('আগেই জমা দিয়েছ'); render(out); return; }
        stage.innerHTML = `
          <form id="tTakeForm" class="panel" style="background:#f8fafc">
            <h4>${esc(st.exam_title)}</h4>
            ${(st.questions || []).map(q => `
              <div style="margin-bottom:10px">
                <strong>${bn(q.index + 1)}. ${esc(q.text)}</strong>
                ${q.kind === 'cq'
                  ? (q.parts || []).map(p => `<label style="display:block;margin-top:4px">${esc(p.label)} (${bn(p.marks)}): <textarea name="cq_${q.index}_${esc(p.label)}" rows="2"></textarea></label>`).join('')
                  : (q.options || []).map((o, oi) => `<label style="display:block;font-size:14px"><input type="radio" name="mcq_${q.index}" value="${oi}"> ${esc(o)}</label>`).join('')}
              </div>`).join('')}
            <button type="submit">পরীক্ষা জমা দাও</button>
          </form>`;
        stage.querySelector('#tTakeForm').onsubmit = safe(async ev => {
          const fd = new FormData(ev.target);
          const answers = {}, cq_texts = {};
          for (const q of st.questions || []) {
            if (q.kind === 'cq') {
              for (const p of q.parts || []) {
                const v = fd.get(`cq_${q.index}_${p.label}`);
                if (v) cq_texts[`${q.index}:${p.label}`] = String(v);
              }
            } else {
              const v = fd.get(`mcq_${q.index}`);
              if (v !== null) answers[String(q.index)] = Number(v);
            }
          }
          await api(`/student/teacher-sittings/${st.sitting_id}/answers`, 'PUT', { answers, cq_texts });
          const sub = await api(`/student/teacher-sittings/${st.sitting_id}/submit`, 'POST');
          toast(`পরীক্ষা জমা হয়েছে! স্কোর: ${bn(sub.score)}/${bn(sub.max_score)}`);
          render(out);
        });
      });
    });
    bind('[data-tres]', b => {
      b.onclick = safe(async () => {
        const res = await api(`/student/teacher-sittings/${b.dataset.tres}/result`);
        const stage = out.querySelector('#tExamStage');
        stage.innerHTML = `
          <div class="panel" style="background:#f8fafc">
            <h4>${esc(res.title)} — ${bn(res.score)}/${bn(res.max_score)} (${bn(res.percentage)}%)</h4>
            ${(res.questions || []).map(q => `<div style="padding:6px 0;border-bottom:1px solid #e2e8f0"><strong>${bn(q.index + 1)}. ${esc(q.text)}</strong> · <span class="badge">${esc(q.outcome)}</span>${q.solution ? `<br><small>${esc(q.solution)}</small>` : ''}</div>`).join('')}
          </div>`;
        if (res.released && res.questions.some(q=>q.correct!=null || q.parts?.some(p=>p.model_answer))) {
          const print=document.createElement('button');
          print.type='button';
          print.textContent='উত্তরসহ প্রিন্ট / PDF';
          print.onclick=()=>printBondhuQuestions(res.title,res.questions);
          stage.prepend(print);
        }
      });
    });
    bind('.tAssignForm', f => {
      f.onsubmit = safe(async ev => {
        const fd = new FormData(ev.target);
        const answers = {};
        for (const [k, v] of fd.entries()) if (k.startsWith('q_')) answers[k.slice(2)] = Number(v);
        const res = await api(`/student/teacher-assignments/${f.dataset.aid}/submit`, 'POST', { answers });
        toast(`সম্পন্ন! স্কোর: ${bn(res.score)}/${bn(res.total)}`);
        render(out);
      });
    });
    bind('.tHwForm', f => {
      f.onsubmit = safe(async ev => {
        const fd = new FormData(ev.target);
        await api(`/student/teacher-homework/${f.dataset.hid}/submit`, 'POST', { content: fd.get('content') });
        toast('বাড়ির কাজ জমা হয়েছে');
        render(out);
      });
    });
    bind('[data-cack]', b => {
      b.onclick = safe(async () => {
        await api(`/student/teacher-consultations/${b.dataset.cack}/ack`, 'POST', { ack: 'confirmed' });
        toast('পরামর্শ সেশন নিশ্চিত হয়েছে');
        render(out);
      });
    });
    const helpForm = out.querySelector('#tHelpForm');
    if (helpForm) {
      helpForm.onsubmit = safe(async ev => {
        const fd = new FormData(ev.target);
        await api('/student/teacher-help', 'POST', {
          teacher_id: Number(fd.get('teacher_id')),
          subject: fd.get('subject') || '',
          topic: fd.get('topic') || '',
          note: fd.get('note'),
        });
        toast('শিক্ষকের কাছে বার্তা পাঠানো হয়েছে');
        render(out);
      });
    }
  }

  return { render };
})();
