/* Dedicated Teacher Dashboard & Registration/Login for Bondhu. */
(() => {
  'use strict';
  const P = window.Portal;
  const { $, esc, bn, api, toast, safe, when } = P;

  let ME = null;
  let LANG = localStorage.getItem('bondhu_teacher_lang') || 'bn';
  let WORKSPACE = 'private';
  let TAB = 'overview';
  let SELECTED_STUDENT = null;

  const T = (bnText, enText) => (LANG === 'en' ? enText : bnText);
  const num = v => (LANG === 'en' ? String(v) : bn(v));

  const SUBJECTS = [
    ['physics', 'পদার্থবিজ্ঞান', 'Physics'],
    ['chemistry', 'রসায়ন', 'Chemistry'],
    ['math', 'সাধারণ গণিত', 'General Math'],
    ['higher_math', 'উচ্চতর গণিত', 'Higher Math'],
  ];
  const TTYPE_LABEL = {
    individual: ['স্বাধীন / প্রাইভেট টিউটর', 'Individual / Private Tutor'],
    institutional: ['প্রতিষ্ঠানের শিক্ষক', 'Institutional Teacher'],
    both: ['উভয় (প্রতিষ্ঠান ও প্রাইভেট)', 'Both (Institution & Private)'],
  };
  const subjLabel = k => {
    const f = SUBJECTS.find(s => s[0] === k);
    return f ? T(f[1], f[2]) : k || '-';
  };

  const NAV = [
    ['overview', 'সারসংক্ষেপ', 'Overview'],
    ['students', 'আমার শিক্ষার্থী', 'My Students'],
    ['batches', 'ব্যাচসমূহ', 'My Batches'],
    ['institutions', 'প্রতিষ্ঠানসমূহ', 'My Institutions'],
    ['routine', 'ক্লাস রুটিন', 'Classes & Routine'],
    ['attendance', 'উপস্থিতি', 'Attendance'],
    ['exams', 'পরীক্ষাসমূহ', 'Examinations'],
    ['questions', 'প্রশ্ন তৈরি ও ব্যাংক', 'Questions & Bank'],
    ['evaluation', 'খাতা মূল্যায়ন', 'Answer Evaluation'],
    ['homework', 'বাড়ির কাজ', 'Homework'],
    ['analytics', 'লার্নিং অ্যানালিটিক্স', 'Learning Analytics'],
    ['attention', 'মনোযোগ প্রয়োজন', 'Needing Attention'],
    ['inbox', 'শিক্ষার্থীর বার্তা', 'Student Messages'],
    ['consultations', 'পরামর্শ সেশন', 'Consultations'],
    ['reassessment', 'পুনর্মূল্যায়ন', 'Reassessment'],
    ['notifications', 'নোটিফিকেশন', 'Notifications'],
    ['profile', 'প্রোফাইল ও সেটিংস', 'Profile & Settings'],
  ];
  // The 17 screens above, grouped into the seven places a teacher thinks in, in story order: who needs attention,
  // who asked for help, assessment, then the class lists and day-to-day teaching. Every screen stays one click away
  // as a sub-tab of its group; the sidebar only lists the groups.
  const NAV_GROUPS = [
    ['g-overview', 'সারসংক্ষেপ', 'Overview', ['overview', 'notifications'], '<path d="M4 10.5 12 4l8 6.5v9a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-9Z"/>'],
    ['g-analytics', 'লার্নিং অ্যানালিটিক্স', 'Learning Analytics', ['attention', 'analytics'], '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>'],
    ['g-support', 'শিক্ষার্থী সহায়তা', 'Student Support', ['inbox', 'consultations', 'reassessment'], '<path d="M5 17.5v-10A2.5 2.5 0 0 1 7.5 5h9A2.5 2.5 0 0 1 19 7.5v7a2.5 2.5 0 0 1-2.5 2.5H9l-4 2.5Z"/>'],
    ['g-assess', 'মূল্যায়ন', 'Assessments', ['exams', 'questions', 'evaluation'], '<path d="M7 3h10v18H7zM10 8h4M10 12h4M10 16h2"/>'],
    ['g-students', 'আমার শিক্ষার্থী', 'My Students', ['students', 'batches', 'institutions'], '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.8c1.8.7 3 2.4 3.5 5.2"/>'],
    ['g-teaching', 'পাঠদান', 'Teaching', ['routine', 'attendance', 'homework'], '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>'],
    ['g-settings', 'সেটিংস', 'Settings', ['profile'], '<circle cx="12" cy="12" r="3"/><path d="M12 2v3M12 19v3M4.2 4.2l2.1 2.1M17.7 17.7l2.1 2.1M2 12h3M19 12h3M4.2 19.8l2.1-2.1M17.7 6.3l2.1-2.1"/>'],
  ];
  const groupOf = tab => NAV_GROUPS.find(g => g[3].includes(tab)) || NAV_GROUPS[0];

  const STATUS_LABEL = {
    strong: ['দক্ষ (Strong)', 'Strong'],
    practice: ['অনুশীলন দরকার (Needs Practice)', 'Needs Practice'],
    intervention: ['সহায়তা প্রয়োজন (Needs Intervention)', 'Needs Intervention'],
    insufficient: ['তথ্য অপর্যাপ্ত (Insufficient Evidence)', 'Insufficient Evidence'],
  };

  const REQ_STATUS = {
    new: ['নতুন', 'New'],
    viewed: ['দেখা হয়েছে', 'Viewed'],
    in_progress: ['চলমান', 'In Progress'],
    awaiting_student: ['শিক্ষার্থীর উত্তরের অপেক্ষায়', 'Awaiting Student'],
    consultation_scheduled: ['পরামর্শ নির্ধারিত', 'Consultation Scheduled'],
    reassessment_required: ['পুনর্মূল্যায়ন প্রয়োজন', 'Reassessment Required'],
    resolved: ['সমাধান হয়েছে', 'Resolved'],
  };

  function hmBadge(status, mastery) {
    const cls = status === 'strong' ? 'hm-strong' : status === 'practice' ? 'hm-practice' : status === 'intervention' ? 'hm-intervention' : 'hm-insufficient';
    const lbl = STATUS_LABEL[status] ? T(...STATUS_LABEL[status]) : status;
    return `<span class="hm-cell ${cls}">${mastery == null ? '—' : num(mastery) + '%'} · ${esc(lbl)}</span>`;
  }

  // ---------------------------------------------------------------- Auth UI
  function showAuth(initialMode = 'login') {
    $('app').hidden = true;
    const box = $('auth');
    box.hidden = false;
    const isReg = initialMode === 'register' || location.pathname === '/teacher-register';
    box.innerHTML = `
      <div class="auth-wrap" style="max-width:560px;margin:32px auto;padding:20px">
        <div class="panel">
          <div class="row between" style="margin-bottom:12px">
            <a class="brand" href="/"><img src="bondhu-logo.png" alt=""><div><strong>বন্ধু · শিক্ষক পোর্টাল</strong><small>বন্ধু বোঝে তোমাকে</small></div></a>
            <a href="/demo" class="ghost small">ডেমো কেন্দ্র</a>
          </div>
          <div class="row" style="gap:8px;margin-bottom:14px">
            <button type="button" id="tabLogin" class="${isReg ? 'ghost' : ''}">শিক্ষক সাইন ইন</button>
            <button type="button" id="tabReg" class="${isReg ? '' : 'ghost'}">শিক্ষক নিবন্ধন</button>
            <button type="button" id="tabAct" class="ghost">আগের অ্যাকাউন্ট</button>
          </div>
          <form id="teacherAuthForm"></form>
          <p class="tight" style="margin-top:12px;font-size:.875rem;color:#475569">শিক্ষার্থী? <a href="/student">শিক্ষার্থী পোর্টালে যান</a> · প্রতিষ্ঠান? <a href="/college">প্রতিষ্ঠান পোর্টাল</a></p>
        </div>
      </div>`;

    const form = $('teacherAuthForm');
    function renderForm(mode) {
      $('tabLogin').className = mode === 'login' ? '' : 'ghost';
      $('tabReg').className = mode === 'register' ? '' : 'ghost';
      $('tabAct').className = mode === 'activate' ? '' : 'ghost';
      const subjChecks = `<div class="row" style="gap:10px;flex-wrap:wrap;margin:4px 0">${SUBJECTS.map(([k, b], i) => `<label class="row" style="gap:4px;font-size:.875rem"><input type="checkbox" name="subj_chk" value="${k}" > ${b}</label>`).join('')}</div>`;
      const typeSelect = `<label>শিক্ষকের ধরন<select name="teacher_type"><option value="individual">স্বাধীন / প্রাইভেট টিউটর (Individual)</option><option value="institutional">প্রতিষ্ঠানের শিক্ষক (Institutional)</option><option value="both">উভয় — প্রতিষ্ঠান ও প্রাইভেট (Both)</option></select></label>`;
      if (mode === 'login') {
        form.innerHTML = `
          <label>মোবাইল নম্বর<input name="phone" required placeholder="01712345678"></label>
          <label>PIN (৪-৬ সংখ্যা)<input name="pin" type="password" required pattern="\\d{4,6}" placeholder="1234"></label>
          <button type="submit">সাইন ইন করুন</button>`;
      } else if (mode === 'activate') {
        form.innerHTML = `
          <p class="tight" style="font-size:.875rem;margin-bottom:8px">আগে থেকেই বন্ধু অ্যাকাউন্ট থাকলে সেই নম্বর ও PIN দিয়ে শিক্ষক প্রোফাইল চালু করুন (ডুপ্লিকেট অ্যাকাউন্ট হবে না)।</p>
          <div class="two-col">
            <label>মোবাইল নম্বর<input name="phone" required placeholder="01712345678"></label>
            <label>PIN<input name="pin" type="password" required pattern="\\d{4,6}"></label>
            <label>পছন্দের ইউনিক শিক্ষক আইডি (ঐচ্ছিক)<input name="handle" maxlength="48" autocomplete="off" autocapitalize="none" spellcheck="false" dir="ltr" placeholder="@rahman.sir"><small class="handle-status" id="tchRegHandleStatus" aria-live="polite"></small></label>
            ${typeSelect}
            <label>যোগ্যতা<input name="qualifications" placeholder="B.Sc. in Physics, DU"></label>
          </div>
          <div><strong style="font-size:.875rem">পাঠদানের বিষয়সমূহ:</strong>${subjChecks}</div>
          <button type="submit">শিক্ষক প্রোফাইল সক্রিয় করুন</button>`;
      } else {
        form.innerHTML = `
          <div class="two-col">
            <label>পূর্ণ নাম<input name="name" required placeholder="রহমান স্যার"></label>
            <label>মোবাইল নম্বর<input name="phone" required placeholder="01712345678"></label>
            <label>PIN (৪-৬ সংখ্যা)<input name="pin" type="password" required pattern="\\d{4,6}" placeholder="1234"></label>
            <label>পছন্দের ইউনিক শিক্ষক আইডি (ঐচ্ছিক)<input name="handle" maxlength="48" autocomplete="off" autocapitalize="none" spellcheck="false" dir="ltr" placeholder="@rahman.sir"><small class="handle-status" id="tchRegHandleStatus" aria-live="polite"></small></label>
            ${typeSelect}
            <label>ইমেইল (ঐচ্ছিক)<input name="email" type="email" placeholder="teacher@example.com"></label>
            <label>যোগ্যতা<input name="qualifications" placeholder="M.Sc. in Mathematics"></label>
            <label>অভিজ্ঞতা (বছর)<input name="experience_years" type="number" min="0" value="3"></label>
            <label>মাধ্যম<select name="medium"><option value="bn">বাংলা</option><option value="en">English</option><option value="both">উভয়</option></select></label>
          </div>
          <div style="margin:6px 0"><strong style="font-size:.875rem">পাঠদানের বিষয় (Physics / Chemistry / Math):</strong>${subjChecks}</div>
          <label>সংক্ষিপ্ত পরিচিতি<textarea name="bio" rows="2" placeholder="এসএসসি ও এইচএসসি শিক্ষার্থীদের জন্য সহজভাবে গণিত ও পদার্থবিজ্ঞান পড়াই।"></textarea></label>
          <button type="submit">শিক্ষক হিসেবে নিবন্ধন করুন</button>`;
      }
      if(mode !== 'login'){
        P.attachHandleCheck(form.elements.handle, form.querySelector('#tchRegHandleStatus'), false);
        const type = form.elements.teacher_type;
        type.closest('label').insertAdjacentHTML('afterend',`
          <fieldset class="join-school" hidden disabled>
            <legend>প্রতিষ্ঠানের আমন্ত্রণ</legend>
            <label>প্রতিষ্ঠানের নাম<input name="institution_name" maxlength="120" required placeholder="যেমন X School"></label>
            <label>শিক্ষকের আমন্ত্রণ কোড<input name="institution_code" required maxlength="32" autocomplete="off" placeholder="INST-…"></label>
            <small>অ্যাডমিনের দেওয়া কোড ব্যবহার করুন। নিচে আপনার নির্ধারিত বিষয় বেছে নিন।</small>
          </fieldset>`);
        const fields=form.querySelector('.join-school');
        const grid=form.querySelector('.two-col');
        const subjectBox=form.querySelector('[name=subj_chk]').parentElement.parentElement.parentElement;
        grid.before(type.closest('label'),fields,subjectBox);
        subjectBox.classList.add('signup-subjects');
        type.onchange=()=>{fields.hidden=fields.disabled=type.value==='individual'};
        type.onchange();
      }
      form.onsubmit = safe(async ev => {
        const fd = new FormData(ev.target);
        const subs = fd.getAll('subj_chk').filter(Boolean);
        if (mode !== 'login' && !subs.length) throw new Error('অন্তত একটি বিষয় বেছে নিন।');
        if(mode!=='login'){
          const ready=await fetch('/teacher/signup-options').then(r=>r.ok);
          if(!ready)throw new Error('নতুন নিবন্ধনের জন্য বন্ধু সার্ভারটি পুনরায় চালু করুন।');
        }
        const affiliation = {institution_name: fd.get('institution_name')||'', institution_code:fd.get('institution_code')||''};
        if (mode === 'login') {
          const r = await api('/teacher/login', 'POST', { phone: fd.get('phone'), pin: fd.get('pin') });
          P.setToken(r.token, false);
        } else if (mode === 'activate') {
          const l = await api('/auth/login', 'POST', { phone: fd.get('phone'), pin: fd.get('pin') });
          P.setToken(l.token, false);
          await api('/teacher/activate', 'POST', {
            handle: String(fd.get('handle') || '').trim(),
            teacher_type: fd.get('teacher_type') || 'individual',
            subjects: subs, ...affiliation,
            qualifications: String(fd.get('qualifications') || ''),
          });
        } else {
          const r = await api('/teacher/register', 'POST', {
            name: fd.get('name'),
            phone: fd.get('phone'),
            pin: fd.get('pin'),
            handle: String(fd.get('handle') || '').trim(),
            teacher_type: fd.get('teacher_type') || 'individual',
            email: fd.get('email') || '',
            subjects: subs, ...affiliation,
            qualifications: fd.get('qualifications') || '',
            experience_years: Number(fd.get('experience_years') || 0),
            medium: fd.get('medium') || 'bn',
            bio: fd.get('bio') || '',
          });
          P.setToken(r.token, false);
        }
        box.hidden = true;
        await boot();
      });
    }
    $('tabLogin').onclick = () => renderForm('login');
    $('tabReg').onclick = () => renderForm('register');
    $('tabAct').onclick = () => renderForm('activate');
    renderForm(isReg ? 'register' : 'login');
  }

  // ---------------------------------------------------------------- Navigation & Shell
  function renderNav() {
    const activeWs = ME.workspaces.find(w => w.id === WORKSPACE);
    P.portalBanner('teacher', {
      name: ME.name,
      handle: ME.teacher_handle,
      context: activeWs ? (LANG === 'en' ? activeWs.label_en : activeWs.label) : T('শিক্ষক ড্যাশবোর্ড', 'Teacher Dashboard'),
    });
    $('brandSub').textContent = T('Teacher · শিক্ষক', 'Teacher Portal');
    const affiliated=ME.workspaces.some(w=>w.kind==='institution');
    const type=affiliated?(ME.teacher_type==='institutional'?'institutional':'both'):'individual';
    $('wsLabel').textContent = T(...TTYPE_LABEL[type])+' · '+T('ওয়ার্কস্পেস', 'Workspace');
    $('langToggle').textContent = LANG === 'en' ? 'বাংলা' : 'English';
    const badge = $('teacherIdBadge');
    badge.textContent = `${ME.teacher_handle} · ${ME.name} ✎`;
    badge.title = T('শিক্ষক ইউনিক আইডি কাস্টমাইজ করুন', 'Customize your teacher unique ID');
    badge.style.cursor = 'pointer';
    badge.onclick = () => { TAB = 'profile'; renderNav(); loadTab(); };

    const group = groupOf(TAB);
    const groupBtn = ([gid, bnL, enL, tabs, icon]) =>
      `<button type="button" class="nav-item" data-tab="${tabs[0]}" ${gid === group[0] ? 'aria-current="page"' : ''}><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${icon}</svg><span>${esc(T(bnL, enL))}</span></button>`;
    $('sideNav').innerHTML = NAV_GROUPS.map(groupBtn).join('');
    $('bottomNav').innerHTML = NAV_GROUPS.map(groupBtn).join('');
    // sub-tabs of the open group, above the page
    let sub = $('subNav');
    if (!sub) { sub = document.createElement('div'); sub.id = 'subNav'; sub.className = 'subtabs ux-subnav'; sub.setAttribute('role', 'tablist'); $('view').before(sub); }
    sub.hidden = group[3].length < 2;
    sub.innerHTML = group[3].map(id => {
      const n = NAV.find(x => x[0] === id);
      return `<button type="button" role="tab" data-tab="${id}" aria-selected="${TAB === id}">${esc(T(n[1], n[2]))}</button>`;
    }).join('');
    document.querySelectorAll('[data-tab]').forEach(b => {
      b.onclick = () => { TAB = b.dataset.tab; SELECTED_STUDENT = null; renderNav(); loadTab(); };
    });

    $('pageTitle').textContent = T(group[1], group[2]);

    $('wsSelect').innerHTML = ME.workspaces.map(w =>
      `<option value="${esc(w.id)}" ${WORKSPACE === w.id ? 'selected' : ''}>${esc(LANG === 'en' ? w.label_en : w.label)}</option>`
    ).join('');
    $('wsSelect').onchange = () => {
      WORKSPACE = $('wsSelect').value;
      const wsNow = ME.workspaces.find(w => w.id === WORKSPACE);
      P.portalBanner('teacher', {
        name: ME.name,
        handle: ME.teacher_handle,
        context: wsNow ? (LANG === 'en' ? wsNow.label_en : wsNow.label) : T('শিক্ষক ড্যাশবোর্ড', 'Teacher Dashboard'),
      });
      updateWorkspaceBanner();
      loadTab();
    };
    updateWorkspaceBanner();
  }

  function updateWorkspaceBanner() {
    const ws = ME.workspaces.find(w => w.id === WORKSPACE);
    const banner = $('wsBanner');
    if (!ws || ws.kind === 'private') {
      banner.hidden = true;
      return;
    }
    banner.hidden = false;
    const secs = (ws.sections || []).map(s => `${s.label} (${subjLabel(s.subject)})`).join(', ') || T('কোনো শাখা নির্ধারিত নয়', 'No sections assigned');
    banner.innerHTML = `
      <div><strong>${esc(ws.label)}</strong> · <small>${esc(secs)}</small></div>
      <a href="/college" class="ghost small">${T('প্রতিষ্ঠান পোর্টালে খুলুন ↗', 'Open Institution Portal ↗')}</a>`;
  }

  async function loadTab() {
    const view = $('view');
    view.innerHTML = '';
    view.append(P.skeleton());
    try {
      if (WORKSPACE.startsWith('campus:') && (TAB === 'overview' || TAB === 'exams' || TAB === 'students')) {
        await renderInstitutionWorkspace(view, Number(WORKSPACE.split(':')[1]), TAB);
        return;
      }
      const handlers = {
        overview: renderOverview,
        students: renderStudents,
        batches: renderBatches,
        institutions: renderInstitutions,
        routine: renderRoutine,
        attendance: renderAttendance,
        exams: renderExams,
        questions: renderQuestions,
        evaluation: renderEvaluation,
        homework: renderHomework,
        analytics: renderAnalytics,
        attention: renderAttention,
        inbox: renderInbox,
        consultations: renderConsultations,
        reassessment: renderReassessment,
        notifications: renderNotifications,
        profile: renderProfile,
      };
      await (handlers[TAB] || renderOverview)(view);
    } catch (e) {
      view.replaceChildren(P.errorState(e, loadTab));
    }
  }

  // ---------------------------------------------------------------- Institution Workspace View
  async function renderInstitutionWorkspace(view, campusId, tab = 'overview') {
    const [ov, stu, ex] = await Promise.all([
      api(`/campus/${campusId}/overview`),
      api(`/campus/${campusId}/students`),
      api(`/campus/${campusId}/exams`),
    ]);
    const exams = Array.isArray(ex) ? ex : (ex.exams || []);
    const stuList = Array.isArray(stu) ? stu : (stu.students || []);
    const students = stuList.filter(s => s.status === 'active');
    if (tab === 'students') {
      view.innerHTML = `
        <div class="panel">
          <h3>${T('প্রতিষ্ঠানের নির্ধারিত শাখার শিক্ষার্থী', 'Assigned Institution Students')} (${num(students.length)})</h3>
          ${students.length ? students.map(s => `<div class="row between" style="padding:8px 0;border-bottom:1px solid #edf2f1"><div><strong>${esc(s.name)}</strong> <small>${esc(s.roll || '')} · ${esc(s.classroom)}</small></div><span class="badge">${esc(s.status)}</span></div>`).join('') : `<p>${T('কোনো শিক্ষার্থী নেই।', 'No students found.')}</p>`}
        </div>`;
      return;
    }
    view.innerHTML = `
      ${tab === 'overview' ? `<div data-teacher-id style="margin-bottom:14px"></div>
        <div class="teacher-stats">
          <div class="teacher-stat"><strong>${num(ov.students ?? students.length)}</strong><span>${T('প্রতিষ্ঠানের শিক্ষার্থী', 'Institution Students')}</span></div>
          <div class="teacher-stat"><strong>${num(exams.length)}</strong><span>${T('প্রতিষ্ঠানের পরীক্ষা', 'Institution Exams')}</span></div>
        </div>` : ''}
      <div class="panel">
        <h3>${T('প্রতিষ্ঠানের পরীক্ষাসমূহ (নির্ধারিত শাখা)', 'Institution Exams (Assigned Sections)')} (${num(exams.length)})</h3>
        ${exams.length ? exams.map(e => `
          <details style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <summary class="row between" style="cursor:pointer">
              <div><strong>${esc(e.title)}</strong> <small>· ${esc(e.classroom)} · ${num(e.questions || 0)} ${T('প্রশ্ন', 'Qs')} · ${num(e.duration_minutes || 0)} ${T('মিনিট', 'min')}</small></div>
              <span class="badge">${num(e.submitted || 0)} ${T('জন জমা দিয়েছে', 'submitted')}</span>
            </summary>
            <div style="margin-top:8px;font-size:.875rem">
              ${(e.results || []).length ? e.results.map(r => `<div class="row between" style="padding:4px 0"><span>${esc(r.roll || '')} ${esc(r.name)}</span><span>${num(r.correct)}/${num(r.total)}</span></div>`).join('') : `<small>${T('এখনো কেউ জমা দেয়নি।', 'No submissions yet.')}</small>`}
            </div>
          </details>`).join('') : `<p>${T('কোনো পরীক্ষা নেই।', 'No exams yet.')}</p>`}
      </div>`;
    if (tab === 'overview') teacherIdentity(view);
  }

  // ---------------------------------------------------------------- 1. Overview
  async function renderOverview(view) {
    const [d, att] = await Promise.all([api('/teacher/overview'), api('/teacher/attention').catch(() => ({ items: [] }))]);
    const c = d.counts;
    const items = (att.items || []).slice(0, 3);
    // attendance is part of the evidence: a student can come to every class and still be lost
    const profiles = await Promise.all(items.map(a => api(`/teacher/students/${a.student_id}/profile`).catch(() => null)));
    const MK = { concept: ['ধারণাগত ভুল', 'concept mistakes'], calculation: ['হিসাবের ভুল', 'calculation slips'], careless: ['অসাবধানতা', 'careless slips'], reading: ['প্রশ্ন বোঝার ভুল', 'misread questions'] };
    const ACTION = { individual_consultation: ['একক পরামর্শ সেশন দিন', 'Schedule a one-to-one consultation'], group_consultation: ['দলীয় পরামর্শ দিন', 'Hold a group session'], targeted_practice: ['লক্ষ্যভিত্তিক অনুশীলন দিন', 'Assign targeted practice'] };
    const card = (a, i) => {
      const p = profiles[i];
      const attPct = p?.attendance?.percentage;
      const kinds = Object.entries(a.mistake_kinds || {}).map(([k, n]) => `${num(n)} ${esc(MK[k] ? T(...MK[k]) : k)}`).join(', ');
      const act = ACTION[a.recommended_action] ? T(...ACTION[a.recommended_action]) : T('পরামর্শ সেশন দিন', 'Schedule a consultation');
      const tone = a.status === 'intervention' ? 'bad' : 'warn';
      return `
        <article class="ux-attn ux-attn--${tone}">
          <div class="ux-attn-head">
            <div><strong class="ux-attn-name">${esc(a.student_name)}</strong>
              <span class="ux-attn-topic">${esc(subjLabel(a.subject))} · ${esc(a.topic || a.chapter)}</span></div>
            <div class="ux-mastery"><b>${num(a.accuracy)}%</b><small>${T('টপিক দক্ষতা', 'topic mastery')}</small></div>
          </div>
          <dl class="ux-evidence">
            <div><dt>${T('উপস্থিতি', 'Attendance')}</dt><dd>${attPct == null ? '—' : num(attPct) + '%'}</dd></div>
            <div><dt>${T('প্রশ্ন চেষ্টা', 'Attempted')}</dt><dd>${num(a.total_attempts)}</dd></div>
            <div><dt>${T('সঠিক', 'Correct')}</dt><dd class="ok">${num(a.correct)}</dd></div>
            <div><dt>${T('ভুল', 'Incorrect')}</dt><dd class="bad">${num(a.incorrect)}</dd></div>
          </dl>
          <p class="ux-attn-why">${attPct != null && attPct >= 80
            ? T(`নিয়মিত ক্লাসে আসে (${num(attPct)}%), তবু ${num(a.total_attempts)}টির মধ্যে মাত্র ${num(a.correct)}টি সঠিক। সাহায্য না চাইলেও বন্ধু তাকে চিহ্নিত করেছে।`, `Attends regularly (${num(attPct)}%), yet only ${num(a.correct)} of ${num(a.total_attempts)} answers were correct. Flagged even though no help was requested.`)
            : T(`${num(a.total_attempts)}টির মধ্যে ${num(a.correct)}টি সঠিক।`, `${num(a.correct)} of ${num(a.total_attempts)} answers correct.`)}${kinds ? ` ${T('ভুলের ধরন', 'Mistakes')}: ${kinds}.` : ''}</p>
          <p class="ux-attn-rec"><span>${T('প্রস্তাবিত পদক্ষেপ', 'Recommended')}</span> ${esc(act)}</p>
          <div class="ux-attn-actions">
            <button type="button" class="small" data-cons="${a.student_id}" data-subj="${esc(a.subject)}" data-top="${esc(a.topic)}">${T('পরামর্শ সময় দিন', 'Schedule Consultation')}</button>
            <button type="button" class="ghost small" data-prac="${a.student_id}" data-subj="${esc(a.subject)}" data-top="${esc(a.topic)}">${T('অনুশীলন দিন', 'Assign Practice')}</button>
            <button type="button" class="ghost small" data-open-stu="${a.student_id}">${T('প্রমাণ দেখুন', 'View Evidence')}</button>
          </div>
        </article>`;
    };
    view.innerHTML = `
      <div data-teacher-id style="margin-bottom:14px"></div>
      <section class="ux-attn-wrap">
        <div class="ux-section-head">
          <div><h2 class="tight">${T('যাদের এখন আপনার মনোযোগ দরকার', 'Students who need your attention')}</h2>
            <p class="tight">${T('পরীক্ষার প্রকৃত উত্তর থেকে স্বয়ংক্রিয়ভাবে শনাক্ত, শিক্ষার্থী সাহায্য না চাইলেও।', 'Detected from real answers, even when the student never asked for help.')}</p></div>
          ${(att.items || []).length > items.length ? `<button type="button" class="ghost small" data-go="attention">${T('সবাইকে দেখুন', 'See all')} (${num(att.items.length)})</button>` : ''}
        </div>
        ${items.length ? `<div class="ux-attn-list">${items.map(card).join('')}</div>`
          : `<div class="ux-empty-ok">${T('এই মুহূর্তে কারও জরুরি সহায়তা দরকার নেই। নতুন পরীক্ষার ফল এলে এখানে দেখাবে।', 'Nobody needs urgent help right now. New exam results will show up here.')}</div>`}
      </section>
      <div class="teacher-stats ux-stats4">
        <div class="teacher-stat"><strong>${num(c.connected_students)}</strong><span>${T('যুক্ত শিক্ষার্থী', 'Connected students')}</span></div>
        <div class="teacher-stat"><strong>${num(c.students_needing_attention)}</strong><span>${T('মনোযোগ প্রয়োজন', 'Need attention')}</span></div>
        <div class="teacher-stat"><strong>${num(c.open_requests)}</strong><span>${T('খোলা সাহায্যের অনুরোধ', 'Open help requests')}</span></div>
        <div class="teacher-stat"><strong>${num(c.pending_evaluations)}</strong><span>${T('মূল্যায়ন বাকি', 'Pending evaluations')}</span></div>
      </div>
      <div class="two-col">
        <div class="panel">
          <h3>${T('আসন্ন পরামর্শ ও পরীক্ষা', 'Upcoming consultations and exams')}</h3>
          ${d.scheduled_consultations.map(sc => `<div class="ux-line"><strong>${esc(sc.topic || subjLabel(sc.subject))}</strong> <small>${when(sc.starts_at)}</small></div>`).join('')}
          ${d.upcoming_exams.map(ex => `<div class="ux-line"><strong>${esc(ex.title)}</strong> <small>${esc(subjLabel(ex.subject))}</small></div>`).join('')}
          ${!d.scheduled_consultations.length && !d.upcoming_exams.length ? `<p>${T('কোনো আসন্ন কার্যক্রম নেই।', 'Nothing scheduled yet.')}</p>` : ''}
        </div>
        <div class="panel">
          <h3>${T('দ্রুত কাজ', 'Quick actions')}</h3>
          <div class="quick-actions">
            <button type="button" data-go="exams">+ ${T('পরীক্ষা তৈরি', 'Create exam')}</button>
            <button type="button" class="ghost" data-go="students">+ ${T('শিক্ষার্থী যুক্ত করুন', 'Add student')}</button>
            <button type="button" class="ghost" data-go="homework">+ ${T('বাড়ির কাজ', 'Assign homework')}</button>
            <button type="button" class="ghost" data-go="inbox">${T('শিক্ষার্থীর বার্তা', 'Student messages')}</button>
          </div>
        </div>
      </div>`;
    teacherIdentity(view);
    view.querySelectorAll('[data-go]').forEach(b => { b.onclick = () => { TAB = b.dataset.go; renderNav(); loadTab(); }; });
    view.querySelectorAll('[data-open-stu]').forEach(b => { b.onclick = () => { SELECTED_STUDENT = Number(b.dataset.openStu); TAB = 'students'; renderNav(); loadTab(); }; });
    view.querySelectorAll('[data-cons]').forEach(b => {
      b.onclick = safe(async () => {
        await api('/teacher/consultations', 'POST', {
          student_ids: [Number(b.dataset.cons)], subject: b.dataset.subj, topic: b.dataset.top,
          starts_at: Math.floor(Date.now() / 1000) + 86400, proactive: true,
          instructions: T('তোমার সাম্প্রতিক পরীক্ষার ওপর ভিত্তি করে আমরা একসাথে অনুশীলন করব।', 'Let us review this topic together.'),
        });
        b.disabled = true; b.textContent = T('আগামীকাল নির্ধারিত ✓', 'Booked for tomorrow ✓');
        toast(T('পরামর্শ সেশন নির্ধারিত হয়েছে (আগামীকাল)', 'Consultation scheduled for tomorrow'));
      });
    });
    view.querySelectorAll('[data-prac]').forEach(b => {
      b.onclick = safe(async () => {
        await api('/teacher/reassessments', 'POST', {
          student_id: Number(b.dataset.prac), kind: 'practice', subject: b.dataset.subj, topic: b.dataset.top,
          title: T(`${b.dataset.top}: লক্ষ্যভিত্তিক অনুশীলন`, `${b.dataset.top}: targeted practice`),
        });
        b.disabled = true; b.textContent = T('অনুশীলন পাঠানো হয়েছে ✓', 'Practice assigned ✓');
        toast(T('লক্ষ্যভিত্তিক অনুশীলন পাঠানো হয়েছে', 'Targeted practice assigned'));
      });
    });
  }

  // ---------------------------------------------------------------- 2. Students & Academic Profile
  function teacherIdentity(view) {
    const slot = view.querySelector('[data-teacher-id]');
    if (!slot) return;
    P.identity(slot, ME.teacher_handle,
      T('আপনার বন্ধু শিক্ষক ইউনিক আইডি', 'Your Bondhu Teacher Unique ID'), handle => {
        ME.teacher_handle = handle;
        $('teacherIdBadge').textContent = `${handle} · ${ME.name} ✎`;
        const wsNow = ME.workspaces.find(w => w.id === WORKSPACE);
        P.portalBanner('teacher', {
          name: ME.name,
          handle: ME.teacher_handle,
          context: wsNow ? (LANG === 'en' ? wsNow.label_en : wsNow.label) : T('শিক্ষক ড্যাশবোর্ড', 'Teacher Dashboard'),
        });
      }, LANG === 'en');
  }

  async function renderStudents(view) {
    if (SELECTED_STUDENT) {
      await renderStudentProfile(view, SELECTED_STUDENT);
      return;
    }
    const [data, batchesData] = await Promise.all([api('/teacher/connections'), api('/teacher/batches')]);
    const conns = data.connections || [];
    const active = conns.filter(c => c.status === 'active');
    const pendingIn = conns.filter(c => c.status === 'pending_teacher');
    const pendingOut = conns.filter(c => c.status === 'pending_student');

    view.innerHTML = `
      <div class="two-col">
        <div class="panel">
          <div data-teacher-id></div>
          <p class="handle-hint">${T('আপনার আইডি শিক্ষার্থীদের দিন অথবা তাদের আইডি দিয়ে আমন্ত্রণ পাঠান।', 'Share your ID or find a student to invite them.')}</p>
          <div data-find-student></div>
          <form id="invStuForm" hidden>
            <label>${T('বিষয়সমূহ (কমা দিয়ে)', 'Subjects (comma-separated)')}<input name="subjects" required value="${esc((ME.subjects || ['math']).join(', '))}"></label>
            <label>${T('ব্যাচ (ঐচ্ছিক)', 'Batch (optional)')}<select name="batch_id"><option value="">${T('একক শিক্ষার্থী', 'Individual')}</option>${(batchesData.batches || []).map(b => `<option value="${b.id}">${esc(b.name)}</option>`).join('')}</select></label>
            <button type="submit">${T('আমন্ত্রণ পাঠান', 'Send Invitation')}</button>
          </form>
        </div>
        <div class="panel">
          <h3>${T('অপেক্ষমাণ অনুরোধ', 'Pending Requests')}</h3>
          ${pendingIn.length ? pendingIn.map(c => `
            <div class="row between" style="padding:8px 0;border-bottom:1px solid #edf2f1">
              <div><strong>${esc(c.student_name)}</strong> <span class="handle-tag">${esc(c.student_handle)}</span><br><small>${c.subjects.map(s => esc(subjLabel(s))).join(', ')}</small></div>
              <div class="row" style="gap:6px">
                ${batchesData.batches.length ? `<select class="handle-batch" aria-label="${T('ব্যাচ', 'Batch')}" data-batch-for="${c.id}">
                  <option value="">${T('একক শিক্ষার্থী', 'Individual')}</option>
                  ${batchesData.batches.map(b => `<option value="${b.id}" ${c.pending_batch_id === b.id ? 'selected' : ''}>${esc(b.name)}</option>`).join('')}
                </select>` : ''}
                <button type="button" class="small" data-dec="${c.id}" data-ok="1">${T('অনুমোদন', 'Approve')}</button>
                <button type="button" class="ghost small" data-dec="${c.id}" data-ok="0">${T('বাতিল', 'Reject')}</button>
              </div>
            </div>`).join('') : `<p>${T('কোনো নতুন অনুরোধ নেই।', 'No pending student requests.')}</p>`}
          ${pendingOut.length ? `<hr><small>${T('শিক্ষার্থীর অনুমোদনের অপেক্ষায়:', 'Awaiting student acceptance:')} ${pendingOut.map(c => `<div class="row between handle-contact">
            <span>${esc(c.student_name)} · ${esc(c.student_handle)}</span>
            <button type="button" class="ghost small" data-withdraw="${c.id}">${T('ফিরিয়ে নিন', 'Withdraw')}</button>
          </div>`).join('')}</small>` : ''}
        </div>
      </div>
      <div class="panel" style="margin-top:14px">
        <div class="row between" style="margin-bottom:10px">
          <h3 class="tight">${T('সক্রিয় শিক্ষার্থী', 'Active Students')} (${num(active.length)})</h3>
          <input id="stuSearch" placeholder="${T('নাম বা @আইডি খুঁজুন…', 'Search name or @username…')}" style="max-width:240px">
        </div>
        <div id="stuList"></div>
      </div>`;

    teacherIdentity(view);
    const match = P.findAccount(view.querySelector('[data-find-student]'), 'student', $('invStuForm'), LANG === 'en');
    view.querySelectorAll('[data-withdraw]').forEach(b => {
      b.onclick = safe(async () => {
        await api(`/teacher/connections/${b.dataset.withdraw}`, 'DELETE');
        toast(T('আমন্ত্রণ ফিরিয়ে নেওয়া হয়েছে', 'Invitation withdrawn'));
        await loadTab();
      });
    });
    $('invStuForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      await api('/teacher/invite-student', 'POST', {
        ...match(),
        subjects: String(fd.get('subjects')).split(',').map(s => s.trim()).filter(Boolean),
        batch_id: fd.get('batch_id') ? Number(fd.get('batch_id')) : null,
      });
      toast(T('আমন্ত্রণ পাঠানো হয়েছে', 'Invitation sent'));
      loadTab();
    });
    view.querySelectorAll('[data-dec]').forEach(b => {
      b.onclick = safe(async () => {
        const batch = view.querySelector(`[data-batch-for="${b.dataset.dec}"]`);
        await api(`/teacher/connections/${b.dataset.dec}/decide`, 'POST', {
          accept: b.dataset.ok === '1', batch_id: Number(batch?.value) || null,
        });
        toast(T('সিদ্ধান্ত সংরক্ষিত হয়েছে', 'Updated'));
        loadTab();
      });
    });

    function drawList(q = '') {
      const needle = q.trim().toLowerCase();
      const list = active.filter(c => !needle || (c.student_name + ' ' + c.student_handle).toLowerCase().includes(needle));
      $('stuList').innerHTML = list.length ? list.map(c => `
        <div class="row between" style="padding:10px 0;border-bottom:1px solid #edf2f1">
          <div>
            <strong>${esc(c.student_name)}</strong> <span class="handle-tag">${esc(c.student_handle)}</span>
            <br><small>${T('শ্রেণি', 'Class')} ${num(c.klass)} · ${c.subjects.map(s => esc(subjLabel(s))).join(', ')}${c.batches.length ? ' · ' + c.batches.map(b => esc(b.name)).join(', ') : ''}</small>
          </div>
          <div class="row" style="gap:6px">
            <button type="button" class="small" data-prof="${c.student_id}">${T('একাডেমিক প্রোফাইল', 'Academic Profile')}</button>
            <button type="button" class="ghost small" data-disc="${c.id}">${T('সংযোগ বিচ্ছিন্ন', 'Disconnect')}</button>
          </div>
        </div>`).join('') : `<p>${T('কোনো শিক্ষার্থী পাওয়া যায়নি।', 'No students found.')}</p>`;
      $('stuList').querySelectorAll('[data-prof]').forEach(b => {
        b.onclick = () => { SELECTED_STUDENT = Number(b.dataset.prof); loadTab(); };
      });
      $('stuList').querySelectorAll('[data-disc]').forEach(b => {
        b.onclick = safe(async () => {
          await api(`/teacher/connections/${b.dataset.disc}`, 'DELETE');
          toast(T('সংযোগ বিচ্ছিন্ন হয়েছে', 'Disconnected'));
          loadTab();
        });
      });
    }
    drawList();
    $('stuSearch').oninput = () => drawList($('stuSearch').value);
  }

  // Connected learning (Learning Passport): the student's school / coaching results next to this teacher's own,
  // shown only if the student allowed it for this teacher, and only in the subjects this teacher teaches them.
  async function connectedGapsPanel(studentId) {
    const box = document.createElement('div');
    box.className = 'panel';
    box.style.marginTop = '14px';
    let g;
    try { g = await api(`/teacher/students/${studentId}/connected-gaps`); } catch { return box; }
    const consent = g.consent.institutional_results;
    const srcs = g.sources.filter(s => s.evidence);
    const rows = g.concepts.filter(r => r.environments).slice(0, 8).map(r => `<tr${r.recurring ? ' class="pp-recurring"' : ''}><th scope="row">${esc(r.label)}${r.recurring ? `<small><b>${T('একাধিক জায়গায় দুর্বল', 'Weak in several places')}</b></small>` : ''}</th>` +
      srcs.map(s => { const c = r.cells[s.key]; return c && c.mastery !== undefined ? `<td class="pp-${({intervention: 'red', practice: 'amber', strong: 'green'})[c.status] || 'grey'}"><b>${num(c.mastery)}%</b><small>${num(c.correct)}/${num(c.evidence)}</small></td>` : '<td class="pp-none">—</td>'; }).join('') + '</tr>').join('');
    box.innerHTML = `<h3 class="tight">${T('সংযুক্ত শিক্ষা: অন্য জায়গার ফল', 'Connected learning: results from other places')}</h3>
      <p class="tight">${consent ? T('শিক্ষার্থী অনুমতি দিয়েছে, তাই তার স্কুল/কোচিংয়ের ফলও দেখা যাচ্ছে (শুধু আপনার বিষয়ে)।', 'The student allowed it, so school / coaching results are shown too (your subjects only).')
        : T('শিক্ষার্থী এখনো স্কুল/কোচিংয়ের ফল দেখার অনুমতি দেয়নি। শুধু আপনার নিজের পরীক্ষার ফল দেখানো হচ্ছে।', 'The student has not shared school / coaching results with you. Only your own exams are shown.')}</p>
      ${rows ? `<div class="passport-scroll"><table class="passport"><thead><tr><th scope="col">Topic</th>${srcs.map(s => `<th scope="col">${esc(s.label)}<small>${esc(s.kind_label)}</small></th>`).join('')}</tr></thead><tbody>${rows}</tbody></table></div>` : `<p class="muted">${T('এখনো কোনো ফল নেই।', 'No results yet.')}</p>`}
      <p class="tight muted">${T('ব্যক্তিগত AI চ্যাট ও অন্য শিক্ষকের নোট কখনো দেখানো হয় না।', 'Personal AI chats and other teachers\' notes are never shown.')}</p>`;
    return box;
  }

  async function renderStudentProfile(view, studentId) {
    const p = await api(`/teacher/students/${studentId}/profile`);
    const s = p.student;
    view.innerHTML = `
      <div class="row between" style="margin-bottom:12px">
        <button type="button" class="ghost small" id="backStu">← ${T('তালিকায় ফিরুন', 'Back to Students')}</button>
        <div class="row" style="gap:8px">
          <button type="button" class="small" id="btnQuickCons">${T('পরামর্শ সময় দিন', 'Schedule Consultation')}</button>
          <button type="button" class="ghost small" id="btnQuickRe">${T('পুনর্মূল্যায়ন দিন', 'Assign Reassessment')}</button>
        </div>
      </div>
      <div class="panel">
        <h2 class="tight">${esc(s.name)} <span class="handle-tag">${esc(s.student_handle)}</span></h2>
        <p class="tight">${T('শ্রেণি', 'Class')} ${num(s.klass)} · ${T('বিষয়', 'Subjects')}: ${s.connected_subjects.map(subjLabel).join(', ')} · ${T('উপস্থিতি', 'Attendance')}: ${p.attendance.percentage == null ? '—' : num(p.attendance.percentage) + '%'}</p>
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('টপিকভিত্তিক দক্ষতা হিটম্যাপ', 'Topic Mastery Heatmap')}</h3>
        ${p.topics.length ? p.topics.map(t => `
          <details style="padding:8px 0;border-bottom:1px solid #edf2f1">
            <summary class="row between" style="cursor:pointer">
              <span><strong>${esc(subjLabel(t.subject))}</strong> — ${esc(t.topic || t.chapter)} (${num(t.evidence)} ${T('টি প্রমাণ', 'attempts')})</span>
              ${hmBadge(t.status, t.mastery)}
            </summary>
            <div style="margin-top:8px;font-size:.875rem">
              ${T('সঠিক', 'Correct')}: ${num(t.correct)} · ${T('ভুল', 'Incorrect')}: ${num(t.incorrect)} · ${T('উত্তর দেয়নি', 'Unanswered')}: ${num(t.unanswered)}
              ${t.trend.length ? `<br>${T('পরীক্ষার ধারা', 'Trend')}: ${t.trend.map(tr => `${esc(tr.title)}: ${num(tr.mastery)}%`).join(' → ')}` : ''}
            </div>
          </details>`).join('') : `<p>${T('এখনো কোনো পরীক্ষার প্রমাণ নেই।', 'No assessment evidence yet.')}</p>`}
      </div>
      <div class="two-col" style="margin-top:14px">
        <div class="panel">
          <h3>${T('পরামর্শ ও প্রভাব', 'Consultations & Impact')}</h3>
          ${p.consultations.length ? p.consultations.map(c => `
            <div style="padding:8px 0;border-bottom:1px solid #edf2f1">
              <strong>${esc(c.topic || subjLabel(c.subject))}</strong> · <small>${when(c.starts_at)} (${esc(c.status)})</small>
              ${c.before_after ? `<br><small>${T('আগে', 'Before')}: ${num(c.before_after.before)}% → ${T('পরে', 'After')}: ${num(c.before_after.after)}% (${c.before_after.change >= 0 ? '+' : ''}${num(c.before_after.change)})</small>` : ''}
            </div>`).join('') : `<p>${T('কোনো পরামর্শ সেশন নেই।', 'No consultations yet.')}</p>`}
        </div>
        <div class="panel">
          <h3>${T('পুনর্মূল্যায়ন ও উন্নতি', 'Reassessments & Improvement')}</h3>
          ${p.assignments.length ? p.assignments.map(a => `
            <div style="padding:8px 0;border-bottom:1px solid #edf2f1">
              <strong>${esc(a.title)}</strong> <span class="badge">${esc(a.status)}</span>
              ${a.status === 'submitted' ? `<br><small>${T('আগে', 'Before')}: ${a.before_mastery == null ? '—' : num(a.before_mastery) + '%'} → ${T('পরে', 'After')}: ${num(a.after_mastery)}%</small>` : ''}
            </div>`).join('') : `<p>${T('কোনো পুনর্মূল্যায়ন নেই।', 'No reassessments assigned.')}</p>`}
        </div>
      </div>`;
    view.append(await connectedGapsPanel(studentId));
    $('backStu').onclick = () => { SELECTED_STUDENT = null; loadTab(); };
    $('btnQuickCons').onclick = () => { TAB = 'consultations'; renderNav(); loadTab(); };
    $('btnQuickRe').onclick = () => { TAB = 'reassessment'; renderNav(); loadTab(); };
  }

  // ---------------------------------------------------------------- 3. Batches
  async function renderBatches(view) {
    const [bData, cData] = await Promise.all([api('/teacher/batches'), api('/teacher/connections')]);
    const batches = bData.batches || [];
    const students = cData.connections.filter(c => c.status === 'active');
    view.innerHTML = `
      <div class="two-col">
        <div class="panel">
          <h3>${T('নতুন প্রাইভেট ব্যাচ তৈরি', 'Create Private Batch')}</h3>
          <form id="batchForm">
            <label>${T('ব্যাচের নাম', 'Batch Name')}<input name="name" required placeholder="SSC Physics 2027"></label>
            <label>${T('বিষয়', 'Subject')}<select name="subject">${SUBJECTS.map(([k, b, e]) => `<option value="${k}">${T(b, e)}</option>`).join('')}</select></label>
            <label>${T('স্তর', 'Level')}<select name="level"><option value="SSC">SSC</option><option value="HSC">HSC</option></select></label>
            <label>${T('সময়সূচি', 'Schedule')}<input name="schedule" placeholder="শনি-সোম-বুধ বিকাল ৫:০০"></label>
            <button type="submit">${T('ব্যাচ তৈরি করুন', 'Create Batch')}</button>
          </form>
        </div>
        <div class="panel">
          <div data-teacher-id></div>
          <p class="handle-hint">${T('শিক্ষার্থীরা আপনার আইডি দিয়ে অনুরোধ পাঠাতে পারবে। অনুমোদনের সময় ব্যাচ বেছে নিন।', 'Students can request to join using your ID. Choose a batch when you approve a request.')}</p>
          <button class="ghost small" type="button" data-invite>${T('আমার শিক্ষার্থী', 'My students')} →</button>
        </div>
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('সক্রিয় ব্যাচসমূহ', 'Active Batches')}</h3>
        ${batches.length ? batches.map(b => `
          <div style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <div class="row between">
              <div><strong>${esc(b.name)}</strong> · <small>${esc(subjLabel(b.subject))} (${esc(b.level)}) · ${esc(b.schedule)}</small></div>
              <span class="badge">${num(b.student_count)} ${T('জন শিক্ষার্থী', 'students')}</span>
            </div>
            ${students.some(c => !c.batches.some(v => v.id === b.id)) ? `
              <form class="row handle-member" data-member="${b.id}">
                <select name="student" required aria-label="${T('শিক্ষার্থী', 'Student')}">
                  <option value="">${T('যুক্ত শিক্ষার্থী বেছে নিন', 'Choose a connected student')}</option>
                  ${students.filter(c => !c.batches.some(v => v.id === b.id)).map(c => `<option value="${c.student_id}">${esc(c.student_name)} · ${esc(c.student_handle)}</option>`).join('')}
                </select>
                <button type="submit" class="small ghost">${T('ব্যাচে যোগ করুন', 'Add to batch')}</button>
              </form>` : ''}
          </div>`).join('') : `<p>${T('এখনো কোনো ব্যাচ তৈরি হয়নি।', 'No batches yet.')}</p>`}
      </div>`;
    $('batchForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      await api('/teacher/batches', 'POST', Object.fromEntries(fd.entries()));
      toast(T('ব্যাচ তৈরি হয়েছে', 'Batch created'));
      await loadTab();
    });
    teacherIdentity(view);
    view.querySelector('[data-invite]').onclick = () => {
      WORKSPACE = 'private'; TAB = 'students'; SELECTED_STUDENT = null; renderNav(); loadTab();
    };
    view.querySelectorAll('[data-member]').forEach(form => {
      form.onsubmit = safe(async () => {
        await api(`/teacher/batches/${form.dataset.member}/members`, 'POST', {
          student_id: Number(form.elements.student.value),
        });
        toast(T('শিক্ষার্থীকে ব্যাচে যোগ করা হয়েছে', 'Student added to batch'));
        await loadTab();
      });
    });
  }

  // ---------------------------------------------------------------- 4. Institutions
  async function renderInstitutions(view) {
    const data = await api('/teacher/institution-invites');
    const insts = ME.workspaces.filter(w => w.kind === 'institution');
    view.innerHTML = `
      <div class="panel">
        <h3>${T('যুক্ত প্রতিষ্ঠানসমূহ', 'Connected Institutions')}</h3>
        ${insts.length ? insts.map(w => `
          <div style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <strong>${esc(w.label)}</strong> (${esc(w.institution_kind || 'school')})
            <br><small>${(w.sections || []).map(s => `${esc(s.label)} — ${esc(subjLabel(s.subject))}`).join(' | ') || T('শাখা নির্ধারিত নয়', 'No sections')}</small>
          </div>`).join('') : `<p>${T('কোনো প্রতিষ্ঠানে যুক্ত নন। আপনি আপনার স্বাধীন ওয়ার্কস্পেস সম্পূর্ণ ফ্রিতে ব্যবহার করতে পারেন।', 'No institution affiliations yet.')}</p>`}
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('প্রতিষ্ঠানের আমন্ত্রণ', 'Institution Invitations')}</h3>
        ${(data.invites || []).length ? data.invites.map(i => `
          <div class="row between" style="padding:8px 0;border-bottom:1px solid #edf2f1">
            <div><strong>${esc(i.campus_name)}</strong> · <small>${esc(i.status)}</small></div>
            ${i.status === 'pending' ? `<div class="row" style="gap:6px"><button type="button" class="small" data-iacc="${i.id}" data-v="1">${T('গ্রহণ করুন', 'Accept')}</button><button type="button" class="ghost small" data-iacc="${i.id}" data-v="0">${T('প্রত্যাখ্যান', 'Reject')}</button></div>` : ''}
          </div>`).join('') : `<p>${T('কোনো প্রতিষ্ঠানের আমন্ত্রণ নেই।', 'No institution invitations.')}</p>`}
      </div>`;
    view.querySelectorAll('[data-iacc]').forEach(b => {
      b.onclick = safe(async () => {
        const r = await api(`/teacher/institution-invites/${b.dataset.iacc}/decide`, 'POST', { accept: b.dataset.v === '1' });
        ME.workspaces = r.workspaces;
        renderNav();
        loadTab();
      });
    });
  }

  // ---------------------------------------------------------------- 5. Routine & 6. Attendance
  async function renderRoutine(view) {
    const [rData, bData] = await Promise.all([api('/teacher/routine'), api('/teacher/batches')]);
    view.innerHTML = `
      <div class="panel">
        <h3>${T('ক্লাস সময়সূচি যোগ করুন', 'Schedule a Class')}</h3>
        <form id="routineForm" class="two-col">
          <label>${T('শিরোনাম', 'Title')}<input name="title" required placeholder="চল বিদ্যুৎ — রোধের সমবায়"></label>
          <label>${T('বিষয়', 'Subject')}<select name="subject">${SUBJECTS.map(([k, b, e]) => `<option value="${k}">${T(b, e)}</option>`).join('')}</select></label>
          <label>${T('ব্যাচ', 'Batch')}<select name="batch_id"><option value="">${T('সাধারণ', 'General')}</option>${(bData.batches || []).map(b => `<option value="${b.id}">${esc(b.name)}</option>`).join('')}</select></label>
          <label>${T('বার / তারিখ', 'Day / Date')}<input name="day_of_week" placeholder="শনিবার / 2026-12-16"></label>
          <label>${T('শুরুর সময়', 'Start Time')}<input name="start_time" value="17:00"></label>
          <label>${T('স্থান / লিংক', 'Location / Link')}<input name="location" placeholder="Zoom / বাসায়"></label>
          <button type="submit">${T('সংরক্ষণ করুন', 'Save Class')}</button>
        </form>
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('নির্ধারিত ক্লাসসমূহ', 'Scheduled Classes')}</h3>
        ${(rData.sessions || []).map(s => `
          <div class="row between" style="padding:8px 0;border-bottom:1px solid #edf2f1">
            <div><strong>${esc(s.title)}</strong> · <small>${esc(s.day_of_week || s.date_str)} ${esc(s.start_time)} · ${esc(s.location)}</small></div>
            <span class="badge">${esc(s.status)}</span>
          </div>`).join('') || `<p>${T('কোনো ক্লাস নেই।', 'No classes scheduled.')}</p>`}
      </div>`;
    $('routineForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      await api('/teacher/routine', 'POST', {
        title: fd.get('title'), subject: fd.get('subject'),
        batch_id: fd.get('batch_id') ? Number(fd.get('batch_id')) : null,
        day_of_week: fd.get('day_of_week'), start_time: fd.get('start_time'), location: fd.get('location'),
      });
      toast(T('ক্লাস যোগ হয়েছে', 'Class scheduled'));
      loadTab();
    });
  }

  async function renderAttendance(view) {
    const [cData, aData] = await Promise.all([api('/teacher/connections'), api('/teacher/attendance')]);
    const active = (cData.connections || []).filter(c => c.status === 'active');
    view.innerHTML = `
      <div class="panel">
        <h3>${T('আজকের উপস্থিতি নিন', 'Record Attendance')}</h3>
        <form id="attForm">
          <label>${T('তারিখ', 'Date')}<input name="day" type="date" value="${P.today()}" required></label>
          ${active.map(c => `
            <div class="row between" style="padding:6px 0;border-bottom:1px solid #edf2f1">
              <span>${esc(c.student_name)}</span>
              <select name="st_${c.student_id}" style="width:140px"><option value="present">${T('উপস্থিত', 'Present')}</option><option value="absent">${T('অনুপস্থিত', 'Absent')}</option><option value="late">${T('বিলম্বে', 'Late')}</option></select>
            </div>`).join('')}
          ${active.length ? `<button type="submit" style="margin-top:10px">${T('উপস্থিতি সংরক্ষণ', 'Save Attendance')}</button>` : `<p>${T('কোনো সক্রিয় শিক্ষার্থী নেই।', 'No active students.')}</p>`}
        </form>
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('উপস্থিতির ইতিহাস', 'Attendance History')}</h3>
        ${(aData.records || []).slice(0, 25).map(r => `<div class="row between" style="padding:6px 0;border-bottom:1px solid #edf2f1"><span>${esc(r.student_name)} · <small>${esc(r.day)}</small></span><span class="badge">${esc(r.status)}</span></div>`).join('') || `<p>${T('কোনো তথ্য নেই।', 'No records yet.')}</p>`}
      </div>`;
    if (active.length) {
      $('attForm').onsubmit = safe(async ev => {
        const fd = new FormData(ev.target);
        const records = active.map(c => ({ student_id: c.student_id, status: fd.get(`st_${c.student_id}`) }));
        await api('/teacher/attendance', 'POST', { day: fd.get('day'), batch_id: 0, records });
        toast(T('উপস্থিতি সংরক্ষিত হয়েছে', 'Attendance saved'));
        loadTab();
      });
    }
  }

  // ---------------------------------------------------------------- 7. Exams & 8. Questions & 9. Evaluation
  async function renderQuestions(view) {
    const [qData, bankData] = await Promise.all([api('/teacher/questions'), api('/teacher/questions/bondhu-bank')]);
    view.innerHTML = `
      <div class="panel">
        <h3>${T('নতুন প্রশ্ন তৈরি করুন', 'Create Question')}</h3>
        <form id="qForm" class="two-col">
          <label>${T('ধরন', 'Type')}<select name="kind"><option value="mcq">MCQ</option><option value="cq">সৃজনশীল (CQ)</option><option value="numeric">গাণিতিক (Numeric)</option><option value="short">সংক্ষিপ্ত (Short)</option></select></label>
          <label>${T('বিষয়', 'Subject')}<select name="subject">${SUBJECTS.map(([k, b, e]) => `<option value="${k}">${T(b, e)}</option>`).join('')}</select></label>
          <label>${T('অধ্যায়', 'Chapter')}<input name="chapter" placeholder="চল বিদ্যুৎ"></label>
          <label>${T('টপিক', 'Topic')}<input name="topic" placeholder="সমান্তরাল সমবায়"></label>
          <label>${T('প্রশ্ন / উদ্দীপক', 'Question Stem')}<textarea name="text" rows="2" required></textarea></label>
          <label>${T('অপশন (প্রতি লাইনে ১টি, MCQ-এর জন্য)', 'Options (one per line)')}<textarea name="options" rows="3" placeholder="২ Ω\n৯ Ω\n৩ Ω\n০.৫ Ω"></textarea></label>
          <label>${T('সঠিক অপশন নম্বর (০ থেকে)', 'Correct Index (0-based)')}<input name="correct" type="number" min="0" max="5" value="0"></label>
          <label>${T('ব্যাখ্যা / সমাধান', 'Solution')}<textarea name="solution" rows="2"></textarea></label>
          <button type="submit">${T('প্রশ্ন ব্যাংকে সংরক্ষণ', 'Save to Bank')}</button>
        </form>
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('আমার প্রশ্ন ব্যাংক', 'My Question Bank')} (${num((qData.questions || []).length)})</h3>
        <a href="/questions?mode=teacher">${T('প্রশ্নপত্র তৈরি ও প্রিন্ট','Build and print a paper')}</a>
        ${qData.questions.length ? `<button type="button" id="printBank" class="small">${T('সব প্রশ্ন উত্তরসহ প্রিন্ট','Print all with answers')}</button>` : ''}
        ${(qData.questions || []).map((q,i) => `<div style="padding:8px 0;border-bottom:1px solid #edf2f1"><strong>[${esc(q.kind.toUpperCase())}] ${esc(q.text.slice(0, 120))}</strong><br><small>${esc(subjLabel(q.subject))} · ${esc(q.topic)} · v${num(q.version)}</small> <button class="small ghost" type="button" data-print-q="${i}">${T('উত্তরসহ প্রিন্ট','Print with answers')}</button></div>`).join('') || `<p>${T('এখনো কোনো প্রশ্ন নেই।', 'No questions yet.')}</p>`}
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('বন্ধু প্রশ্ন ব্যাংক থেকে দেখুন', 'Bondhu Curated Bank')} (${num((bankData.items || []).length)})</h3>
        ${(bankData.items || []).slice(0, 8).map(b => `<div style="padding:6px 0;border-bottom:1px solid #edf2f1"><small>${esc(subjLabel(b.subject))} · ${esc(b.topic)}:</small> ${esc(b.text)}</div>`).join('')}
      </div>`;
    const printBank = rows => printBondhuQuestions(T('আমার প্রশ্ন ব্যাংক','My Question Bank'), rows, LANG==='en');
    if ($('printBank')) $('printBank').onclick = () => printBank(qData.questions);
    view.querySelectorAll('[data-print-q]').forEach(b=>b.onclick=()=>printBank([qData.questions[b.dataset.printQ]]));
    $('qForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      const opts = String(fd.get('options') || '').split('\n').map(s => s.trim()).filter(Boolean);
      const kind = fd.get('kind');
      const parts = kind === 'cq' ? [
        { label: 'ক', text: 'জ্ঞানমূলক প্রশ্ন', marks: 1 },
        { label: 'খ', text: 'অনুধাবনমূলক প্রশ্ন', marks: 2 },
        { label: 'গ', text: 'প্রয়োগমূলক প্রশ্ন', marks: 3 },
        { label: 'ঘ', text: 'উচ্চতর দক্ষতা প্রশ্ন', marks: 4 },
      ] : [];
      await api('/teacher/questions', 'POST', {
        kind, subject: fd.get('subject'), chapter: fd.get('chapter'), topic: fd.get('topic'),
        text: fd.get('text'), options: opts, correct: Number(fd.get('correct') || 0),
        parts, solution: fd.get('solution') || '', marks: kind === 'cq' ? 10 : 1,
      });
      toast(T('প্রশ্ন সংরক্ষিত হয়েছে', 'Question saved'));
      loadTab();
    });
  }

  async function renderExams(view) {
    const [eData, cData, bData, qData] = await Promise.all([
      api('/teacher/exams'), api('/teacher/connections'), api('/teacher/batches'), api('/teacher/questions'),
    ]);
    const activeStu = (cData.connections || []).filter(c => c.status === 'active');
    const batches = bData.batches || [];
    const myQs = qData.questions || [];
    view.innerHTML = `
      <div class="panel">
        <h3>${T('নতুন পরীক্ষা / কুইজ তৈরি ও প্রকাশ করুন', 'Create & Publish Exam')}</h3>
        <form id="exForm" class="two-col">
          <label>${T('পরীক্ষার শিরোনাম', 'Exam Title')}<input name="title" required placeholder="চল বিদ্যুৎ কুইজ ১"></label>
          <label>${T('ধরন', 'Exam Type')}<select name="exam_type"><option value="mcq">MCQ</option><option value="quiz">Timed Quiz</option><option value="cq">CQ</option><option value="mixed">Mixed</option><option value="reassessment">Reassessment</option></select></label>
          <label>${T('বিষয়', 'Subject')}<select name="subject">${SUBJECTS.map(([k, b, e]) => `<option value="${k}">${T(b, e)}</option>`).join('')}</select></label>
          <label>${T('টপিক', 'Topic')}<input name="topic" placeholder="রোধের সমবায়"></label>
          <label>${T('সময় (মিনিট)', 'Duration (min)')}<input name="duration_minutes" type="number" value="20" min="1"></label>
          <label>${T('ফলাফল প্রকাশ', 'Release Results')}<select name="release_after"><option value="submit">${T('জমা দেওয়ার সাথে সাথে', 'Right after submit')}</option><option value="close">${T('পরীক্ষা শেষে', 'After closing')}</option></select></label>
          <label>${T('ব্যাচে বরাদ্দ (ঐচ্ছিক)', 'Assign to Batch')}<select name="batch_id"><option value="">${T('সব সক্রিয় শিক্ষার্থী', 'All active students')}</option>${batches.map(b => `<option value="${b.id}">${esc(b.name)}</option>`).join('')}</select></label>
          <label>${T('প্রশ্ন ব্যাংক থেকে নিন (ঐচ্ছিক)', 'Pick from My Questions')}<select name="qid"><option value="">${T('নতুন নমুনা প্রশ্ন তৈরি', 'Quick inline MCQ')}</option>${myQs.map(q => `<option value="${q.id}">${esc(q.text.slice(0, 60))}</option>`).join('')}</select></label>
          <label>${T('প্রশ্ন (যদি নতুন লেখেন)', 'Inline Question')}<input name="q_text" placeholder="৬ Ω ও ৩ Ω সমান্তরালে যুক্ত করলে তুল্যরোধ কত?"></label>
          <label>${T('অপশন (কমা দিয়ে) ও সঠিক নম্বর', 'Options (comma) + Correct idx')}<div class="row" style="gap:6px"><input name="q_opts" placeholder="২ Ω, ৯ Ω, ৩ Ω, ০.৫ Ω"><input name="q_ok" type="number" value="0" min="0" max="5" style="width:70px"></div></label>
          <button type="submit">${T('পরীক্ষা প্রকাশ করুন', 'Publish Exam')}</button>
        </form>
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('আমার পরীক্ষাসমূহ', 'My Examinations')}</h3>
        ${(eData.exams || []).map(e => `
          <div class="row between" style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <div><strong>${esc(e.title)}</strong> <span class="badge">${esc(e.status)}</span><br><small>${esc(subjLabel(e.subject))} · ${num(e.question_count)} ${T('প্রশ্ন', 'Qs')} · ${num(e.submitted_count)}/${num(e.assigned_count)} ${T('জমা', 'submitted')}</small></div>
            <button type="button" class="ghost small" data-ev="${e.id}">${T('খাতা দেখুন', 'Submissions')}</button>
          </div>`).join('') || `<p>${T('কোনো পরীক্ষা নেই।', 'No exams yet.')}</p>`}
      </div>`;
    $('exForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      const qid = fd.get('qid') ? Number(fd.get('qid')) : null;
      let questions = [];
      if (qid) {
        const q = myQs.find(x => x.id === qid);
        if (q) questions = [q];
      } else {
        const opts = String(fd.get('q_opts') || '২ Ω, ৯ Ω, ৩ Ω, ০.৫ Ω').split(',').map(s => s.trim()).filter(Boolean);
        questions = [{
          kind: 'mcq', subject: fd.get('subject'), topic: fd.get('topic') || 'General',
          text: String(fd.get('q_text') || '৬ Ω ও ৩ Ω রোধ সমান্তরালে যুক্ত করলে তুল্যরোধ কত?'),
          options: opts, correct: Number(fd.get('q_ok') || 0), marks: 1,
        }];
      }
      const batchId = fd.get('batch_id') ? [Number(fd.get('batch_id'))] : [];
      const studentIds = batchId.length ? [] : activeStu.map(s => s.student_id);
      if (!batchId.length && !studentIds.length) throw new Error(T('আগে অন্তত একজন শিক্ষার্থী বা ব্যাচ যুক্ত করুন।', 'Connect at least one student or batch first.'));
      await api('/teacher/exams', 'POST', {
        title: fd.get('title'), exam_type: fd.get('exam_type'), subject: fd.get('subject'),
        topic: fd.get('topic'), duration_minutes: Number(fd.get('duration_minutes') || 20),
        release_after: fd.get('release_after'), questions, batch_ids: batchId, student_ids: studentIds,
      });
      toast(T('পরীক্ষা প্রকাশিত হয়েছে', 'Exam published'));
      loadTab();
    });
    view.querySelectorAll('[data-ev]').forEach(b => {
      b.onclick = () => { TAB = 'evaluation'; renderNav(); loadEvaluationFor(view, Number(b.dataset.ev)); };
    });
  }

  async function renderEvaluation(view) {
    const eData = await api('/teacher/exams');
    const exams = eData.exams || [];
    if (!exams.length) {
      view.innerHTML = `<div class="panel"><p>${T('কোনো পরীক্ষা নেই।', 'No exams yet.')}</p></div>`;
      return;
    }
    await loadEvaluationFor(view, exams[0].id, exams);
  }

  async function loadEvaluationFor(view, examId, allExams = null) {
    const sub = await api(`/teacher/exams/${examId}/submissions`);
    view.innerHTML = `
      <div class="panel">
        <div class="row between">
          <h3 class="tight">${esc(sub.exam.title)} — ${T('জমা দেওয়া খাতা', 'Submissions')}</h3>
          <button type="button" class="small" id="printExam">${T('উত্তরসহ প্রিন্ট / PDF','Print with answers / PDF')}</button>
          ${allExams ? `<select id="evalPick">${allExams.map(e => `<option value="${e.id}" ${e.id === examId ? 'selected' : ''}>${esc(e.title)}</option>`).join('')}</select>` : ''}
        </div>
        ${(sub.sittings || []).map(s => `
          <div style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <div class="row between"><strong>${esc(s.student_name)}</strong><span>${num(s.score)}/${num(s.max_score)} · <span class="badge">${esc(s.status)}</span></span></div>
            ${(s.cq_answers || []).map(a => `
              <form class="cqMarkForm row" data-sit="${s.sitting_id}" data-qi="${a.question_index}" data-part="${esc(a.part)}" data-ans="${esc(a.text || '')}" style="gap:8px;margin-top:6px">
                <div style="flex:1"><strong>${esc(a.part)}:</strong> ${esc(a.text || '(উত্তর নেই)')}</div>
                <input name="marks" type="number" step="0.5" min="0" max="10" value="${a.teacher_marks ?? ''}" placeholder="নম্বর" style="width:80px">
                <input name="feedback" value="${esc(a.feedback || '')}" placeholder="মন্তব্য" style="width:160px">
                <button type="button" class="ghost small cqAutoSuggest">${T('রুব্রিক যাচাই', 'Auto-Check')}</button>
                <button type="submit" class="small">${T('নম্বর দিন', 'Grade')}</button>
              </form>`).join('')}
          </div>`).join('') || `<p>${T('এখনো কেউ জমা দেয়নি।', 'No submissions yet.')}</p>`}
      </div>`;
    $('printExam').onclick = () => printBondhuQuestions(sub.exam.title,sub.exam.questions,LANG==='en');
    if ($('evalPick')) $('evalPick').onchange = () => loadEvaluationFor(view, Number($('evalPick').value), allExams);
    view.querySelectorAll('.cqMarkForm').forEach(f => {
      const btn = f.querySelector('.cqAutoSuggest');
      if (btn) {
        btn.onclick = safe(async () => {
          const qi = Number(f.dataset.qi);
          const qObj = (sub.exam && sub.exam.questions || [])[qi] || {};
          const res = await api('/teacher/cq/auto-suggest', 'POST', {
            answer_text: f.dataset.ans || '',
            model_answer: qObj.model_answer || qObj.solution || qObj.concept || '',
            rubric: qObj.rubric || null,
            max_marks: 2.0,
          });
          f.querySelector('input[name="marks"]').value = res.suggested_marks;
          f.querySelector('input[name="feedback"]').value = T(res.feedback_bn, res.feedback_en);
          toast(T(`প্রস্তাবিত নম্বর: ${res.suggested_marks}/${res.max_marks}`, `Suggested: ${res.suggested_marks}/${res.max_marks}`));
        });
      }
      f.onsubmit = safe(async ev => {
        const fd = new FormData(ev.target);
        await api(`/teacher/sittings/${f.dataset.sit}/mark-cq`, 'POST', {
          question_index: Number(f.dataset.qi), part: f.dataset.part,
          marks: Number(fd.get('marks')), feedback: fd.get('feedback') || '',
        });
        toast(T('নম্বর সংরক্ষিত হয়েছে', 'Marks saved'));
        loadEvaluationFor(view, examId, allExams);
      });
    });
  }

  // ---------------------------------------------------------------- 10. Homework
  async function renderHomework(view) {
    const [hData, bData, cData] = await Promise.all([api('/teacher/homework'), api('/teacher/batches'), api('/teacher/connections')]);
    const active = (cData.connections || []).filter(c => c.status === 'active');
    view.innerHTML = `
      <div class="panel">
        <h3>${T('নতুন বাড়ির কাজ দিন', 'Assign Homework')}</h3>
        <form id="hwForm" class="two-col">
          <label>${T('শিরোনাম', 'Title')}<input name="title" required placeholder="অধ্যায় ১১ অনুশীলনী সমাধান"></label>
          <label>${T('বিষয়', 'Subject')}<select name="subject">${SUBJECTS.map(([k, b, e]) => `<option value="${k}">${T(b, e)}</option>`).join('')}</select></label>
          <label>${T('ব্যাচ', 'Batch')}<select name="batch_id"><option value="">—</option>${(bData.batches || []).map(b => `<option value="${b.id}">${esc(b.name)}</option>`).join('')}</select></label>
          <label>${T('একক শিক্ষার্থী', 'Student')}<select name="student_id"><option value="">—</option>${active.map(s => `<option value="${s.student_id}">${esc(s.student_name)}</option>`).join('')}</select></label>
          <label>${T('নির্দেশনা', 'Instructions')}<textarea name="instructions" rows="2"></textarea></label>
          <button type="submit">${T('বাড়ির কাজ পাঠান', 'Assign Homework')}</button>
        </form>
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('দেওয়া বাড়ির কাজ ও জমাদান', 'Homework & Submissions')}</h3>
        ${(hData.homework || []).map(h => `
          <div style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <strong>${esc(h.title)}</strong> <small>${esc(subjLabel(h.subject))}</small>
            ${(h.submissions || []).map(s => `<div class="row between" style="margin-top:6px;padding-left:12px"><span>${esc(s.student_name)}: ${esc(s.content.slice(0, 80))}</span><span class="badge">${esc(s.status)}${s.marks != null ? ' · ' + num(s.marks) : ''}</span></div>`).join('')}
          </div>`).join('') || `<p>${T('কোনো বাড়ির কাজ নেই।', 'No homework yet.')}</p>`}
      </div>`;
    $('hwForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      await api('/teacher/homework', 'POST', {
        title: fd.get('title'), subject: fd.get('subject'), instructions: fd.get('instructions'),
        batch_id: fd.get('batch_id') ? Number(fd.get('batch_id')) : null,
        student_id: fd.get('student_id') ? Number(fd.get('student_id')) : null,
      });
      toast(T('বাড়ির কাজ দেওয়া হয়েছে', 'Homework assigned'));
      loadTab();
    });
  }

  // ---------------------------------------------------------------- 11. Analytics & 12. Attention
  async function renderAnalytics(view) {
    const [d, ca] = await Promise.all([
      api('/teacher/analytics'),
      api('/teacher/class-analysis').catch(() => ({ topics: [], overall_summary_bn: '', overall_summary_en: '' })),
    ]);
    const topics = d.topics || [];
    const rows = d.rows || [];
    const caTopics = ca.topics || [];
    view.innerHTML = `
      <div class="panel">
        <h3>${T('টপিকভিত্তিক দক্ষতা হিটম্যাপ (শিক্ষার্থী × টপিক)', 'Topic Mastery Heatmap')}</h3>
        ${rows.length && topics.length ? `
          <div class="heatmap-wrap">
            <table class="heatmap-table">
              <thead><tr><th>${T('শিক্ষার্থী', 'Student')}</th>${topics.map(t => `<th>${esc(subjLabel(t.subject))}<br><small>${esc(t.topic)}</small></th>`).join('')}</tr></thead>
              <tbody>${rows.map(r => `<tr><td><button type="button" class="ghost small" data-open="${r.student_id}">${esc(r.student_name)}</button></td>${topics.map(t => {
                const c = r.cells[t.key];
                return `<td>${c ? hmBadge(c.status, c.mastery) : '—'}</td>`;
              }).join('')}</tr>`).join('')}</tbody>
            </table>
          </div>` : `<p>${T('হিটম্যাপ দেখানোর মতো পরীক্ষার তথ্য এখনো নেই।', 'No assessment data for heatmap yet.')}</p>`}
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('পুরো ক্লাসের বিশ্লেষণ ও পাঠদান পরামর্শ', 'Whole-Class Analysis & Teaching Advice')}</h3>
        <p class="tight" style="margin-bottom:10px">${esc(T(ca.overall_summary_bn || '', ca.overall_summary_en || ''))}</p>
        ${caTopics.length ? caTopics.map(t => `
          <div style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <div class="row between">
              <div><strong>${esc(t.topic)}</strong> · <small>${esc(subjLabel(t.subject))}</small></div>
              <span class="badge">${num(t.struggling_pct)}% ${T('দুর্বল', 'struggling')} · ${T('গড়', 'avg')} ${num(t.avg_mastery)}%</span>
            </div>
            <p class="tight" style="margin-top:6px;font-size:.875rem">${esc(T(t.teaching_adjustment_bn, t.teaching_adjustment_en))}</p>
          </div>`).join('') : `<p>${T('এখনো পর্যাপ্ত ক্লাস ডেটা নেই।', 'Not enough class data yet.')}</p>`}
      </div>`;
    view.querySelectorAll('[data-open]').forEach(b => {
      b.onclick = () => { SELECTED_STUDENT = Number(b.dataset.open); TAB = 'students'; renderNav(); loadTab(); };
    });
  }

  async function renderAttention(view) {
    const [d, recData] = await Promise.all([
      api('/teacher/attention'),
      api('/teacher/recommendations').catch(() => ({ recommendations: [] })),
    ]);
    const items = d.items || [];
    const recs = recData.recommendations || [];
    const stars = P.priorityStars(recs, r => [r.priority, r.board_priority].join('|'), LANG === 'en');
    view.innerHTML = `
      <div class="panel">
        <h3>${T('যাদের মনোযোগ প্রয়োজন (নীরব দুর্বলতা শনাক্তকরণ)', 'Students Who Need Your Attention')}</h3>
        <p class="tight" style="margin-bottom:12px">${T('শিক্ষার্থী সাহায্য না চাইলেও প্রকৃত পরীক্ষার ফলাফল থেকে দুর্বল টপিক স্বয়ংক্রিয়ভাবে শনাক্ত করা হয়েছে।', 'Automatically detected from real assessment evidence even when students never asked for help.')}</p>
        ${items.length ? items.map(a => `
          <div class="panel" style="margin-bottom:10px;border-left:4px solid ${a.status === 'intervention' ? '#dc2626' : '#ca8a04'}">
            <div class="row between">
              <div><strong>${esc(a.student_name)}</strong> · ${esc(subjLabel(a.subject))} · <strong>${esc(a.topic || a.chapter)}</strong></div>
              ${hmBadge(a.status, a.accuracy)}
            </div>
            <p class="tight" style="margin-top:6px;font-size:.875rem">${T('মোট চেষ্টা', 'Attempts')}: ${num(a.total_attempts)} · ${T('সঠিক', 'Correct')}: ${num(a.correct)} · ${T('ভুল', 'Incorrect')}: ${num(a.incorrect)} · ${T('উত্তর দেয়নি', 'Unanswered')}: ${num(a.unanswered)}</p>
            <div class="row" style="gap:8px;margin-top:8px">
              <button type="button" class="small" data-prof="${a.student_id}">${T('প্রোফাইল দেখুন', 'Open Profile')}</button>
              <button type="button" class="ghost small" data-cons="${a.student_id}" data-subj="${esc(a.subject)}" data-top="${esc(a.topic)}">${T('পরামর্শ সময় দিন', 'Schedule Consultation')}</button>
            </div>
          </div>`).join('') : `<p>${T('সব শিক্ষার্থী ভালো করছে বা পর্যাপ্ত পরীক্ষার তথ্য নেই।', 'No struggling students flagged yet.')}</p>`}
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('দক্ষতা ও আগের বোর্ড প্রশ্ন অনুযায়ী অগ্রাধিকার', 'Mastery and past board paper priorities')}</h3>
        ${recs.length ? `<small>${T('এই তালিকায় সবচেয়ে জরুরি সহায়তা পায় ৫ স্টার।', 'Five stars mark the highest priority in this list.')}</small>` : ''}
        ${recs.length ? recs.slice(0, 12).map(r => `
          <div style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <div class="row between">
              <div>${stars(r)} <strong>${esc(r.student_name)}</strong> · ${esc(r.topic)}</div>
              <span class="badge">${esc(T(r.action_bn, r.action_en))}</span>
            </div>
            <p class="tight" style="margin-top:4px;font-size:.875rem">${esc(T(r.reason_bn, r.reason_en))}</p>
            <p class="tight"><small>${r.board ? esc(T(r.board.sentence_bn, r.board.sentence_en)) : T('বোর্ডে আসার হার জানা নেই: গোনা হয়েছে শুধু SSC ২০২৫ পদার্থবিজ্ঞান ও রসায়ন প্রশ্নপত্র থেকে। তাই শিক্ষার্থীর ফল অনুযায়ী সাজানো।', 'No board frequency for this topic: only SSC 2025 physics and chemistry papers were counted. Ranked by learning evidence.')}</small></p>
            ${r.suggested_questions && r.suggested_questions.length ? `<small style="color:#475569">${T('প্রস্তাবিত প্রশ্ন', 'Suggested')}: ${r.suggested_questions.map(q => esc(q.text)).join(' · ')}</small>` : ''}
          </div>`).join('') : `<p>${T('এখনো কোনো বাড়তি সুপারিশ নেই।', 'No additional recommendations right now.')}</p>`}
      </div>`;
    view.querySelectorAll('[data-prof]').forEach(b => { b.onclick = () => { SELECTED_STUDENT = Number(b.dataset.prof); TAB = 'students'; renderNav(); loadTab(); }; });
    view.querySelectorAll('[data-cons]').forEach(b => {
      b.onclick = safe(async () => {
        await api('/teacher/consultations', 'POST', {
          student_ids: [Number(b.dataset.cons)], subject: b.dataset.subj, topic: b.dataset.top,
          starts_at: Math.floor(Date.now() / 1000) + 86400, proactive: true,
          instructions: T('তোমার সাম্প্রতিক পরীক্ষার ওপর ভিত্তি করে আমরা একসাথে অনুশীলন করব।', 'Let us review this topic together.'),
        });
        toast(T('প্রোঅ্যাক্টিভ পরামর্শ সেশন নির্ধারিত হয়েছে', 'Proactive consultation scheduled'));
      });
    });
  }

  // ---------------------------------------------------------------- 13. Inbox
  async function renderInbox(view) {
    const d = await api('/teacher/inbox');
    const reqs = d.requests || [];
    view.innerHTML = `
      <div class="panel">
        <h3>${T('শিক্ষার্থীর সাহায্য অনুরোধ ও ব্যক্তিগত নোট', 'Student Messages & Support Requests')}</h3>
        ${reqs.length ? reqs.map(r => {
          const stLbl = REQ_STATUS[r.status] ? T(...REQ_STATUS[r.status]) : r.status;
          return `
            <div class="panel" style="margin-bottom:12px">
              <div class="row between">
                <div><strong>${esc(r.student_name)}</strong> · ${esc(subjLabel(r.subject))} ${r.topic ? '· ' + esc(r.topic) : ''}</div>
                <span class="badge">${esc(stLbl)}</span>
              </div>
              <div class="msg-thread">
                ${(r.messages || []).map(m => `<div class="msg-bubble ${m.private ? 'msg-private' : m.role === 'teacher' ? 'msg-teacher' : 'msg-student'}"><small>${m.private ? T('ব্যক্তিগত নোট (শুধু শিক্ষকের)', 'Private Teacher Note') : m.role === 'teacher' ? T('আপনি', 'You') : esc(r.student_name)}</small><br>${esc(m.body)}</div>`).join('')}
              </div>
              <form class="replyForm row" data-id="${r.id}" style="gap:8px;flex-wrap:wrap">
                <input name="body" required placeholder="${T('উত্তর বা ব্যাখ্যা লিখুন...', 'Write reply...')}" style="flex:1;min-width:200px">
                <select name="status">${Object.entries(REQ_STATUS).map(([k, v]) => `<option value="${k}" ${r.status === k ? 'selected' : ''}>${esc(T(...v))}</option>`).join('')}</select>
                <label class="row" style="gap:4px;font-size:.875rem"><input type="checkbox" name="private"> ${T('গোপন নোট', 'Private')}</label>
                <button type="submit" class="small">${T('পাঠান', 'Send')}</button>
              </form>
            </div>`;
        }).join('') : `<p>${T('ইনবক্সে কোনো বার্তা নেই।', 'No messages in inbox.')}</p>`}
      </div>`;
    view.querySelectorAll('.replyForm').forEach(f => {
      f.onsubmit = safe(async ev => {
        const fd = new FormData(ev.target);
        await api(`/teacher/inbox/${f.dataset.id}/reply`, 'POST', {
          body: fd.get('body'), status: fd.get('status'), private: fd.get('private') === 'on',
        });
        toast(T('বার্তা পাঠানো হয়েছে', 'Reply sent'));
        loadTab();
      });
    });
  }

  // ---------------------------------------------------------------- 14. Consultations & 15. Reassessment
  async function renderConsultations(view) {
    const [cData, sData] = await Promise.all([api('/teacher/consultations'), api('/teacher/connections')]);
    const active = (sData.connections || []).filter(c => c.status === 'active');
    view.innerHTML = `
      <div class="panel">
        <h3>${T('নতুন পরামর্শ সেশন নির্ধারণ', 'Schedule Consultation')}</h3>
        <form id="consForm" class="two-col">
          <label>${T('শিক্ষার্থী', 'Student')}<select name="student_id" required>${active.map(s => `<option value="${s.student_id}">${esc(s.student_name)}</option>`).join('')}</select></label>
          <label>${T('ধরন ও মাধ্যম', 'Kind & Mode')}<div class="row" style="gap:6px"><select name="kind"><option value="individual">${T('একক', 'Individual')}</option><option value="group">${T('দলীয়', 'Group')}</option></select><select name="mode"><option value="online">${T('অনলাইন', 'Online')}</option><option value="physical">${T('সরাসরি', 'Physical')}</option></select></div></label>
          <label>${T('বিষয়', 'Subject')}<select name="subject">${SUBJECTS.map(([k, b, e]) => `<option value="${k}">${T(b, e)}</option>`).join('')}</select></label>
          <label>${T('টপিক', 'Topic')}<input name="topic" required placeholder="সমান্তরাল রোধ / জারণ-বিজারণ"></label>
          <label>${T('তারিখ ও সময়', 'Date & Time')}<input name="starts_at" type="datetime-local" value="${P.toLocalInput(Date.now() / 1000 + 86400)}" required></label>
          <label>${T('স্থান / মিটিং লিংক', 'Location / Link')}<input name="location" placeholder="Google Meet / কক্ষ ২০২"></label>
          <label>${T('শিক্ষার্থীর জন্য নির্দেশনা', 'Instructions')}<input name="instructions"></label>
          <label>${T('গোপন শিক্ষক নোট', 'Private Note')}<input name="private_note"></label>
          <button type="submit">${T('সেশন নির্ধারণ করুন', 'Schedule')}</button>
        </form>
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('পরামর্শ সেশন তালিকা', 'Consultations')}</h3>
        ${(cData.consultations || []).map(c => `
          <div class="row between" style="padding:10px 0;border-bottom:1px solid #edf2f1">
            <div><strong>${esc(c.topic || subjLabel(c.subject))}</strong> · <small>${when(c.starts_at)} · ${c.students.map(s => esc(s.student_name)).join(', ')}</small><br><small>${esc(c.location)} · ${esc(c.status)}</small></div>
            ${c.status === 'scheduled' ? `<button type="button" class="small" data-done="${c.id}">${T('সম্পন্ন', 'Complete')}</button>` : ''}
          </div>`).join('') || `<p>${T('কোনো পরামর্শ সেশন নেই।', 'No consultations yet.')}</p>`}
      </div>`;
    $('consForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      await api('/teacher/consultations', 'POST', {
        student_ids: [Number(fd.get('student_id'))], kind: fd.get('kind'), mode: fd.get('mode'),
        subject: fd.get('subject'), topic: fd.get('topic'), starts_at: P.fromLocalInput(fd.get('starts_at')),
        location: fd.get('location'), instructions: fd.get('instructions'), private_note: fd.get('private_note'),
      });
      toast(T('পরামর্শ সেশন নির্ধারিত হয়েছে', 'Consultation scheduled'));
      loadTab();
    });
    view.querySelectorAll('[data-done]').forEach(b => {
      b.onclick = safe(async () => {
        await api(`/teacher/consultations/${b.dataset.done}`, 'PATCH', { status: 'completed', outcome: 'Session completed' });
        loadTab();
      });
    });
  }

  async function renderReassessment(view) {
    const [rData, sData] = await Promise.all([api('/teacher/reassessments'), api('/teacher/connections')]);
    const active = (sData.connections || []).filter(c => c.status === 'active');
    view.innerHTML = `
      <div class="panel">
        <h3>${T('পুনর্মূল্যায়ন ও মাপা উন্নতি', 'Reassessments and measured improvement')}</h3>
        ${(rData.assignments || []).map(a => {
          const done = a.status === 'submitted' && a.after_mastery != null;
          const delta = done && a.before_mastery != null ? a.after_mastery - a.before_mastery : null;
          return `
          <div class="ux-line" style="align-items:center">
            <div><strong>${esc(a.student_name)}</strong> — ${esc(a.title)}<br><small>${esc(subjLabel(a.subject))} · ${esc(a.topic)}</small></div>
            ${done ? `<div class="ux-improve"><span>${T('আগে', 'Before')} <b class="bad">${a.before_mastery == null ? '—' : num(a.before_mastery) + '%'}</b></span><span aria-hidden="true">→</span><span>${T('পরে', 'After')} <b class="ok">${num(a.after_mastery)}%</b></span>${delta != null ? `<em>${delta >= 0 ? '+' : ''}${num(delta)} ${T('পয়েন্ট', 'pts')}</em>` : ''}</div>`
              : `<span class="badge">${T('অপেক্ষমাণ', 'Assigned')}${a.before_mastery != null ? ` · ${T('আগে', 'before')} ${num(a.before_mastery)}%` : ''}</span>`}
          </div>`;
        }).join('') || `<p>${T('কোনো পুনর্মূল্যায়ন নেই।', 'No reassessments yet.')}</p>`}
      </div>
      <div class="panel" style="margin-top:14px">
        <h3>${T('লক্ষ্যভিত্তিক অনুশীলন ও পুনর্মূল্যায়ন দিন', 'Assign Targeted Practice / Reassessment')}</h3>
        <form id="reForm" class="two-col">
          <label>${T('শিক্ষার্থী', 'Student')}<select name="student_id" required>${active.map(s => `<option value="${s.student_id}">${esc(s.student_name)}</option>`).join('')}</select></label>
          <label>${T('ধরন', 'Kind')}<select name="kind"><option value="reassessment">${T('পুনর্মূল্যায়ন', 'Reassessment')}</option><option value="practice">${T('অনুশীলন', 'Targeted Practice')}</option></select></label>
          <label>${T('বিষয়', 'Subject')}<select name="subject">${SUBJECTS.map(([k, b, e]) => `<option value="${k}">${T(b, e)}</option>`).join('')}</select></label>
          <label>${T('টপিক', 'Topic')}<input name="topic" required placeholder="সমান্তরাল সমবায়"></label>
          <label>${T('শিরোনাম', 'Title')}<input name="title" required placeholder="সমান্তরাল রোধ পুনর্মূল্যায়ন"></label>
          <button type="submit">${T('বরাদ্দ করুন', 'Assign')}</button>
        </form>
      </div>`;
    $('reForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      await api('/teacher/reassessments', 'POST', {
        student_id: Number(fd.get('student_id')), kind: fd.get('kind'),
        subject: fd.get('subject'), topic: fd.get('topic'), title: fd.get('title'),
      });
      toast(T('পুনর্মূল্যায়ন পাঠানো হয়েছে', 'Reassessment assigned'));
      loadTab();
    });
  }

  // ---------------------------------------------------------------- 16. Notifications & 17. Profile
  async function renderNotifications(view) {
    const d = await api('/notifications');
    view.innerHTML = `
      <div class="panel">
        <div class="row between"><h3>${T('নোটিফিকেশন', 'Notifications')}</h3><button type="button" class="ghost small" id="readAll">${T('সব পঠিত করুন', 'Mark all read')}</button></div>
        ${(d.items || d.notifications || []).map(n => `<div style="padding:8px 0;border-bottom:1px solid #edf2f1;opacity:${n.read ? '.65' : '1'}"><strong>${esc(n.title)}</strong><br><small>${esc(n.body)} · ${when(n.created_at)}</small></div>`).join('') || `<p>${T('কোনো নোটিফিকেশন নেই।', 'No notifications.')}</p>`}
      </div>`;
    $('readAll').onclick = safe(async () => { await api('/notifications/read-all', 'POST'); loadTab(); });
  }

  async function renderProfile(view) {
    const ent = ME.entitlements;
    view.innerHTML = `
      <div class="two-col">
        <div class="panel">
          <h3>${T('শিক্ষক প্রোফাইল', 'Teacher Profile')}</h3>
          <div data-teacher-id></div>
          <p><strong>${T('শিক্ষকের ধরন', 'Teacher Type')}:</strong> <span class="badge">${esc(TTYPE_LABEL[ME.teacher_type] ? T(...TTYPE_LABEL[ME.teacher_type]) : ME.teacher_type)}</span> · <strong>${T('যাচাইকরণ', 'Verification')}:</strong> <span class="badge">${esc(ME.verification_status)}</span></p>
          <form id="profForm">
            <label>${T('নাম', 'Name')}<input name="name" value="${esc(ME.name)}"></label>
            <label>${T('শিক্ষকের ধরন', 'Teacher Type')}<select name="teacher_type">${Object.entries(TTYPE_LABEL).map(([k, v]) => `<option value="${k}" ${ME.teacher_type === k ? 'selected' : ''}>${esc(T(...v))}</option>`).join('')}</select></label>
            <label>${T('যোগ্যতা', 'Qualifications')}<input name="qualifications" value="${esc(ME.qualifications)}"></label>
            <label>${T('পরিচিতি', 'Bio')}<textarea name="bio" rows="3">${esc(ME.bio)}</textarea></label>
            <button type="submit">${T('আপডেট করুন', 'Save Profile')}</button>
          </form>
        </div>
        <div class="panel">
          <a href="/#plans">মূল্য ও ব্যাচের সীমা →</a><h3>${T('প্ল্যান ও সীমা', 'Plan & Entitlements')}</h3>
          <p><strong>${esc(LANG === 'en' ? ent.label_en : ent.label_bn)}</strong></p>
          <p>${T('স্বাধীন শিক্ষার্থী:', 'Independent Students:')} ${num(ME.active_independent_students)} / ${num(ent.max_independent_students)}</p>
          <small>${T('প্রতিষ্ঠানের শিক্ষার্থীরা এই সীমার মধ্যে গণনা হয় না।', 'Institutional students never count toward your private student limit.')}</small>
        </div>
      </div>`;
    teacherIdentity(view);
    $('profForm').onsubmit = safe(async ev => {
      const fd = new FormData(ev.target);
      ME = await api('/teacher/me', 'PATCH', { name: fd.get('name'), teacher_type: fd.get('teacher_type'), qualifications: fd.get('qualifications'), bio: fd.get('bio') });
      toast(T('প্রোফাইল আপডেট হয়েছে', 'Profile updated'));
      renderNav();
    });
  }

  // ---------------------------------------------------------------- Boot
  async function boot() {
    const params = new URLSearchParams(location.search);
    const wantTab = location.hash.slice(1);   // /teacher#inbox opens that screen (used by /showcase)
    if (NAV.some(n => n[0] === wantTab)) TAB = wantTab;
    if (params.get('demo_uid')) {
      try {
        const res = await api('/api/demo/token', 'POST', { user_id: Number(params.get('demo_uid')) });
        P.setToken(res.token, true);
        history.replaceState(null, '', location.pathname);
      } catch (e) { toast(e.message, true); }
    }
    if (!P.token()) { showAuth(); return; }
    try {
      ME = await api('/teacher/me');
    } catch (e) {
      showAuth();
      return;
    }
    if (ME.teacher_type === 'institutional' && params.get('workspace') !== 'private') {
      const instWs = (ME.workspaces || []).find(w => w.kind === 'institution');
      if (instWs) WORKSPACE = instWs.id;
    }
    $('auth').hidden = true;
    $('app').hidden = false;
    $('signOut').onclick = e => { e.preventDefault(); P.signOut(); };
    $('langToggle').onclick = () => {
      LANG = LANG === 'en' ? 'bn' : 'en';
      localStorage.setItem('bondhu_teacher_lang', LANG);
      renderNav();
      loadTab();
    };
    renderNav();
    await loadTab();
  }

  boot();
})();
