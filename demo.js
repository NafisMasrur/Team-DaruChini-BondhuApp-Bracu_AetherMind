/* Clean, hierarchical Local Demo Access Centre (/demo). */
(() => {
  'use strict';
  const { $, esc, bn, api } = Portal;

  let DATA = null;
  let ACTIVE_TAB = 'quick';
  let TEACHER_FILTER = 'all';
  let SELECTED_CLASS = '10';
  let SELECTED_SECTION_ID = null;

  const TYPE_BADGE = {
    institutional: ['প্রতিষ্ঠানের শিক্ষক', 'role-inst'],
    individual: ['স্বাধীন প্রাইভেট টিউটর', 'role-ind'],
    both: ['উভয় (স্কুল + প্রাইভেট)', 'role-both'],
  };
  const SUBJ_BN = { physics: 'পদার্থবিজ্ঞান', chemistry: 'রসায়ন', math: 'সাধারণ গণিত', higher_math: 'উচ্চতর গণিত' };

  // Normalize API payload so even an un-restarted Python server never crashes the UI
  function normalizeData(raw) {
    const d = raw || {};
    const students = Array.isArray(d.students) ? d.students : [];
    const teachers = (Array.isArray(d.teachers) ? d.teachers : []).map(t => ({
      ...t,
      teacher_type: t.teacher_type || (t.institutions && t.institutions.length ? (t.private_students > 0 ? 'both' : 'institutional') : 'individual'),
      invite_codes: Array.isArray(t.invite_codes) ? t.invite_codes : [],
      institutions: Array.isArray(t.institutions) ? t.institutions : [],
    }));

    let school = d.school;
    let legacyServer = false;
    if (!school || !Array.isArray(school.classes)) {
      legacyServer = true;
      const byClass = {};
      for (const s of students) {
        const k = String(s.klass || '10').replace(/^Class\s*/i, '').trim() || '10';
        const secName = String(s.section || 'A').trim() || 'A';
        byClass[k] = byClass[k] || {};
        byClass[k][secName] = byClass[k][secName] || [];
        byClass[k][secName].push(s);
      }
      const classKeys = Object.keys(byClass).sort((a, b) => Number(a) - Number(b));
      let sidCounter = 1;
      const classes = classKeys.map(k => {
        const secs = Object.keys(byClass[k]).sort().map(sec => ({
          section_id: sidCounter++,
          klass: k,
          section: sec,
          code: `XS${k}S${sec}`,
          student_count: byClass[k][sec].length,
          teachers: [],
          _localStudents: byClass[k][sec],
        }));
        return {
          klass: k,
          label: `Class ${k}` + (k === '10' ? ' (SSC)' : k === '12' ? ' (HSC)' : ''),
          total_students: secs.reduce((n, x) => n + x.student_count, 0),
          sections: secs,
        };
      });
      school = {
        id: 1,
        name: 'X School',
        total_students: students.length,
        classes,
      };
    }

    const featured_students = Array.isArray(d.featured_students) && d.featured_students.length
      ? d.featured_students
      : students.slice(0, 4).map((s, i) => ({
          ...s,
          tag: i === 0 ? 'লাইভ ডেমো শিক্ষার্থী' : 'ফিচার্ড ডেমো শিক্ষার্থী',
        }));

    return {
      admins: Array.isArray(d.admins) ? d.admins : [],
      teachers,
      featured_students,
      school,
      students,
      legacyServer,
    };
  }

  function setMainTab(tab) {
    ACTIVE_TAB = tab;
    document.querySelectorAll('[data-dtab]').forEach(b => {
      b.className = b.dataset.dtab === tab ? '' : 'ghost';
    });
    render();
  }

  function render() {
    const root = $('demoRoot');
    if (!DATA) return;
    if (ACTIVE_TAB === 'quick') renderQuick(root);
    else if (ACTIVE_TAB === 'teachers') renderTeachers(root);
    else renderSchool(root);
  }

  function restartNotice() {
    return DATA.legacyServer
      ? `<div class="panel" style="margin-bottom:12px;background:#fffbeb;border-color:#fde68a;font-size:13px">
          <strong>নোট:</strong> আপনার চালু থাকা লোকাল সার্ভারটি পুরোনো কোডে চলছে। নতুন ১,০০০ শিক্ষার্থীর সেকশন ও নতুন API দেখতে টার্মিনালে <code>Ctrl+C</code> দিয়ে আবার <code>start-bondhu.ps1</code> (বা <code>python run_local.py</code>) চালু করুন।
         </div>`
      : '';
  }

  function renderQuick(root) {
    const adm = (DATA.admins || [])[0];
    const tList = DATA.teachers || [];
    const fStu = DATA.featured_students || [];
    const totalStu = DATA.school?.total_students ?? 0;
    root.innerHTML = `
      ${restartNotice()}
      <div class="panel" style="margin-bottom:14px">
        <h2 class="tight">১-ক্লিক ডেমো সিনারিও (বিচারক ও শিক্ষকদের দ্রুত দেখানোর জন্য)</h2>
        <p class="tight" style="font-size:13px;color:#475569;margin-top:4px">যেকোনো কার্ডে ক্লিক করলে নতুন ট্যাবে সেই অ্যাকাউন্টে সরাসরি লগইন হয়ে খুলবে।</p>
        <div class="demo-grid" style="margin-top:12px">
          ${adm ? `
            <div class="panel">
              <span class="role-tag role-inst">স্কুল অ্যাডমিন</span>
              <h3 class="tight" style="margin-top:6px">${esc(adm.name)}</h3>
              <small>${esc(adm.campus)} · মোট ${bn(totalStu)} জন শিক্ষার্থী</small><br>
              <a class="small" style="display:inline-block;margin-top:10px" target="_blank" href="/college?demo_uid=${adm.user_id}">প্রতিষ্ঠান পোর্টালে খুলুন ↗</a>
            </div>` : ''}
          ${tList.slice(0, 6).map(t => {
            const [lbl, cls] = TYPE_BADGE[t.teacher_type] || TYPE_BADGE.individual;
            return `
              <div class="panel">
                <span class="role-tag ${cls}">${esc(lbl)}</span>
                <h3 class="tight" style="margin-top:6px">${esc(t.name)}</h3>
                <small>বিষয়: ${(t.subjects || []).map(s => SUBJ_BN[s] || s).join(', ')} · ID: <span class="code-chip">${esc(t.teacher_code)}</span></small><br>
                ${t.institutions.length ? `<small>স্কুল: ${esc(t.institutions.join(', '))}</small><br>` : ''}
                ${t.invite_codes.length ? `<small>ব্যাচ সিক্রেট কোড: <span class="code-chip">${esc(t.invite_codes[0])}</span></small><br>` : ''}
                <a class="small" style="display:inline-block;margin-top:10px" target="_blank" href="/teacher?demo_uid=${t.user_id}">টিচার পোর্টালে খুলুন ↗</a>
              </div>`;
          }).join('')}
        </div>
      </div>

      <div class="panel">
        <h3 class="tight">ফিচার্ড ডেমো শিক্ষার্থী (স্কুল + প্রাইভেট টিউটর সংযোগ)</h3>
        <div class="demo-grid" style="margin-top:10px">
          ${fStu.map(s => `
            <div class="panel">
              <span class="badge">${esc(s.tag || 'ডেমো শিক্ষার্থী')}</span>
              <h4 class="tight" style="margin-top:6px">${esc(s.name)}</h4>
              <small>${esc(s.classroom || '')} ${s.roll ? '· রোল ' + bn(s.roll) : ''}</small><br>
              <small>Student ID: <span class="code-chip">${esc(s.student_code || '')}</span></small><br>
              <a class="small" style="display:inline-block;margin-top:8px" target="_blank" href="/student?demo_uid=${s.user_id}">শিক্ষার্থী পোর্টালে খুলুন ↗</a>
            </div>`).join('')}
        </div>
      </div>`;
  }

  function renderTeachers(root) {
    const all = DATA.teachers || [];
    const list = all.filter(t => TEACHER_FILTER === 'all' || t.teacher_type === TEACHER_FILTER);
    root.innerHTML = `
      ${restartNotice()}
      <div class="panel">
        <div class="row between" style="flex-wrap:wrap;gap:8px;margin-bottom:12px">
          <div>
            <h2 class="tight">শিক্ষক ডিরেক্টরি (${bn(list.length)} জন)</h2>
            <small>প্রাইভেট টিউটর ও প্রতিষ্ঠানের শিক্ষক সবাই একই <code>/teacher</code> পোর্টাল ব্যবহার করেন।</small>
          </div>
          <div class="row" style="gap:6px;flex-wrap:wrap">
            ${[['all', 'সবাই'], ['institutional', 'প্রতিষ্ঠানের শিক্ষক'], ['individual', 'প্রাইভেট টিউটর'], ['both', 'উভয়']].map(([k, l]) =>
              `<button type="button" class="small ${TEACHER_FILTER === k ? '' : 'ghost'}" data-tf="${k}">${l}</button>`
            ).join('')}
          </div>
        </div>
        <div class="demo-grid">
          ${list.map(t => {
            const [lbl, cls] = TYPE_BADGE[t.teacher_type] || TYPE_BADGE.individual;
            return `
              <div class="panel">
                <div class="row between"><span class="role-tag ${cls}">${esc(lbl)}</span><span class="code-chip">${esc(t.teacher_code)}</span></div>
                <h3 class="tight" style="margin-top:8px">${esc(t.name)}</h3>
                <p class="tight" style="font-size:13px;margin-top:4px">
                  বিষয়: <strong>${(t.subjects || []).map(s => SUBJ_BN[s] || s).join(', ')}</strong><br>
                  ${t.institutions.length ? `প্রতিষ্ঠান: ${esc(t.institutions.join(', '))} (সকল সেকশন)<br>` : ''}
                  প্রাইভেট শিক্ষার্থী: ${bn(t.private_students)} জন
                  ${t.invite_codes.length ? `<br>সিক্রেট কোড: <span class="code-chip">${esc(t.invite_codes.join(', '))}</span>` : ''}
                </p>
                <a class="small" style="display:inline-block;margin-top:10px" target="_blank" href="/teacher?demo_uid=${t.user_id}">টিচার ড্যাশবোর্ডে খুলুন ↗</a>
              </div>`;
          }).join('')}
        </div>
      </div>`;
    root.querySelectorAll('[data-tf]').forEach(b => {
      b.onclick = () => { TEACHER_FILTER = b.dataset.tf; renderTeachers(root); };
    });
  }

  async function renderSchool(root) {
    const school = DATA.school || { name: 'X School', total_students: 0, classes: [] };
    const classes = school.classes || [];
    const curClass = classes.find(c => c.klass === SELECTED_CLASS) || classes[0];
    if (!curClass) { root.innerHTML = `${restartNotice()}<div class="panel">কোনো শ্রেণি নেই।</div>`; return; }
    if (!SELECTED_SECTION_ID || !curClass.sections.some(s => s.section_id === SELECTED_SECTION_ID)) {
      SELECTED_SECTION_ID = curClass.sections[0]?.section_id || null;
    }
    const curSec = curClass.sections.find(s => s.section_id === SELECTED_SECTION_ID) || curClass.sections[0];

    root.innerHTML = `
      ${restartNotice()}
      <div class="panel">
        <div class="row between" style="flex-wrap:wrap;gap:10px">
          <div>
            <h2 class="tight">${esc(school.name)} — মোট ${bn(school.total_students)} জন শিক্ষার্থী (বিজ্ঞান বিভাগ)</h2>
            <small>প্রতি সেকশনে সর্বোচ্চ ৫০ জন শিক্ষার্থী · বিষয়: পদার্থবিজ্ঞান, রসায়ন ও গণিত/উচ্চতর গণিত</small>
          </div>
          <input id="stuGlobalSearch" placeholder="নাম, রোল বা Student ID খুঁজুন..." style="max-width:260px">
        </div>

        <div class="class-bar">
          ${classes.map(c => `
            <button type="button" class="small ${c.klass === curClass.klass ? '' : 'ghost'}" data-cls="${esc(c.klass)}">
              ${esc(c.label)} · ${bn(c.total_students)} জন
            </button>`).join('')}
        </div>

        <div class="sec-bar">
          ${curClass.sections.map(s => `
            <button type="button" class="small ${s.section_id === curSec.section_id ? '' : 'ghost'}" data-sec="${s.section_id}">
              Section ${esc(s.section)} (${bn(s.student_count)} জন)
            </button>`).join('')}
        </div>

        ${curSec ? `
          <div style="background:#f8fafc;border:1px solid #e2e8f0;border-radius:10px;padding:10px 12px;margin-bottom:12px;font-size:13px">
            <strong>Class ${esc(curClass.klass)} · Section ${esc(curSec.section)}</strong> (সেকশন জয়েন কোড: <span class="code-chip">${esc(curSec.code)}</span> · শিক্ষার্থী: <strong>${bn(curSec.student_count)}/৫০</strong>)<br>
            ${(curSec.teachers || []).length ? `<span>নির্ধারিত শিক্ষকবৃন্দ: ${curSec.teachers.map(t => `<strong>${esc(t.subject)}:</strong> ${esc(t.name)}`).join(' · ')}</span>` : ''}
          </div>` : ''}

        <div style="overflow-x:auto">
          <table class="stu-table">
            <thead><tr><th>রোল</th><th>নাম</th><th>Bondhu Student ID</th><th>প্রাইভেট টিউটর</th><th>পোর্টাল</th></tr></thead>
            <tbody id="stuRows"><tr><td colspan="5">লোড হচ্ছে...</td></tr></tbody>
          </table>
        </div>
      </div>`;

    root.querySelectorAll('[data-cls]').forEach(b => {
      b.onclick = () => { SELECTED_CLASS = b.dataset.cls; SELECTED_SECTION_ID = null; renderSchool(root); };
    });
    root.querySelectorAll('[data-sec]').forEach(b => {
      b.onclick = () => { SELECTED_SECTION_ID = Number(b.dataset.sec); renderSchool(root); };
    });

    function drawRows(rows, q = '') {
      $('stuRows').innerHTML = rows.length ? rows.map(s => `
        <tr>
          <td><strong>${bn(s.roll || '-')}</strong></td>
          <td>${esc(s.name)} ${q.trim() ? `<small style="color:#64748b">(${esc(s.classroom || '')})</small>` : ''}</td>
          <td><span class="code-chip">${esc(s.student_code || '')}</span></td>
          <td>${s.private_teachers ? bn(s.private_teachers) + ' জন' : '—'}</td>
          <td><a class="small" target="_blank" href="/student?demo_uid=${s.user_id}">খুলুন ↗</a></td>
        </tr>`).join('') : '<tr><td colspan="5">কোনো শিক্ষার্থী পাওয়া যায়নি।</td></tr>';
    }

    async function loadStudents(q = '') {
      if (DATA.legacyServer) {
        const needle = q.trim().toLowerCase();
        const pool = needle ? DATA.students : (curSec?._localStudents || []);
        const filtered = needle
          ? pool.filter(s => `${s.name} ${s.roll} ${s.student_code} ${s.classroom}`.toLowerCase().includes(needle)).slice(0, 50)
          : pool;
        drawRows(filtered, q);
        return;
      }
      const url = q.trim()
        ? `/api/demo/students?q=${encodeURIComponent(q.trim())}&limit=50`
        : `/api/demo/students?section_id=${curSec.section_id}&limit=50`;
      const res = await api(url);
      drawRows(res.students || [], q);
    }

    let timer;
    $('stuGlobalSearch').oninput = () => {
      clearTimeout(timer);
      timer = setTimeout(() => loadStudents($('stuGlobalSearch').value), 200);
    };
    await loadStudents();
  }

  async function init() {
    document.querySelectorAll('[data-dtab]').forEach(b => {
      b.onclick = () => setMainTab(b.dataset.dtab);
    });
    try {
      const raw = await api('/api/demo/accounts');
      DATA = normalizeData(raw);
      render();
    } catch (e) {
      $('demoRoot').innerHTML = `<div class="panel"><h3>ডেমো সেন্টার লোড করা যায়নি</h3><p>${esc(e.message)}</p></div>`;
    }
  }

  init();
})();
