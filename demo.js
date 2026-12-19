/* Local Demo Access Centre (/demo): the three accounts of Tasnim's story, nothing else. */
(() => {
  'use strict';
  const { $, esc, bn, api, resetDemo, PORTAL_ROLES } = Portal;

  // the three demo accounts (local demo db, see DEMO-RUNSHEET.md)
  const TASNIM = '01999000001', TEACHER = '01700000002', ADMIN = '01700000001';
  let lastResetInfo = null;

  function card(roleKey, name, lines, href, cta) {
    const role = (PORTAL_ROLES || []).find(r => r.key === roleKey) || { key: roleKey, en: roleKey, bn: '', icon: '' };
    return `<div class="panel demo-role-card pid-card--${esc(role.key)}">
        <div class="demo-role-head">
          <div class="pid-icon" aria-hidden="true"><svg viewBox="0 0 24 24" width="22" height="22" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${role.icon}</svg></div>
          <div>
            <span class="demo-role-pill"><i class="pid-live-dot" style="width:7px;height:7px;border-radius:50%;background:#86efac;display:inline-block;animation:pidPulse 1.6s ease-in-out infinite"></i>${esc(role.en)}</span>
            <div style="font-size:14px;font-weight:700;color:var(--u-ink-2);margin-top:2px">${esc(role.bn)}</div>
          </div>
        </div>
        <h3 class="tight" style="margin-top:4px">${esc(name)}</h3>
        <div style="margin-top:6px;line-height:1.65">${lines.map(l => `<small>${l}</small><br>`).join('')}</div>
        <a class="demo-cta" target="_blank" href="${href}">${esc(cta)} ↗</a>
      </div>`;
  }

  async function init() {
    const root = $('demoRoot');
    let d;
    try {
      d = await api('/api/demo/accounts');
    } catch (e) {
      root.innerHTML = `<div class="panel"><h3>ডেমো সেন্টার লোড করা যায়নি</h3><p>${esc(e.message)}</p></div>`;
      return;
    }
    const stu = (d.featured_students || []).find(s => s.phone === TASNIM);
    const tch = (d.teachers || []).find(t => t.phone === TEACHER);
    const adm = (d.admins || []).find(a => a.phone === ADMIN) || (d.admins || [])[0];
    const school = d.school?.name || 'X School';
    const cards = [
      stu && card('student', stu.name, [`${esc(stu.classroom || '')}${stu.roll ? ' · রোল ' + esc(stu.roll) : ''}`, `লগইন: <span class="code-chip">${TASNIM}</span> / <span class="code-chip">2468</span>`],
        `/student?demo_uid=${stu.user_id}`, 'Student পোর্টালে খুলুন'),
      tch && card('teacher', tch.name, [`${esc(school)} · Class 10 Section A · পদার্থবিজ্ঞান ও গণিত`, `লগইন: <span class="code-chip">${TEACHER}</span> / <span class="code-chip">2222</span>`],
        `/college?demo_uid=${tch.user_id}`, 'Teacher হিসেবে খুলুন'),
      adm && card('admin', adm.name, [`${esc(adm.campus || school)} · প্রতিষ্ঠানের ড্যাশবোর্ড`, `লগইন: <span class="code-chip">${ADMIN}</span> / <span class="code-chip">1111</span>`],
        `/college?demo_uid=${adm.user_id}`, 'School Admin ড্যাশবোর্ড খুলুন'),
    ].filter(Boolean);
    const resetNote = lastResetInfo
      ? `<div class="demo-reset-note">✅ ডেমো রিসেট সম্পন্ন (${esc(lastResetInfo.built_at || '')}) — শুধু "${esc(lastResetInfo.live_exam_title || '')}" খোলা আছে, তাসনিমের জমা ${bn(lastResetInfo.tasnim_sittings ?? 0)}টি। খোলা ট্যাবগুলো একবার রিলোড করলেই নতুন শুরু দেখাবে।</div>`
      : '';
    root.innerHTML = `
      <div class="panel" style="margin-bottom:14px">
        <h2 class="tight">${esc(school)} ডেমো: তিনটি পোর্টাল (Student · Teacher · School Admin)</h2>
        <p class="tight" style="font-size:.875rem;color:#475569;margin-top:4px">প্রতিটি কার্ড নতুন ট্যাবে সেই অ্যাকাউন্টে সরাসরি লগইন করে খোলে। ডেমো শেষে ওপরের <strong>↻ ডেমো রিসেট করুন</strong> বাটন চাপলেই সব নতুন প্রশ্ন, উত্তর, পরামর্শ ও সতর্কতা মুছে শুরুর অবস্থায় ফিরে যাবে।</p>
        ${resetNote}
        <div class="demo-grid" style="margin-top:14px">${cards.join('') || '<p class="empty">ডেমো অ্যাকাউন্ট পাওয়া যায়নি: reset-demo.cmd চালান।</p>'}</div>
      </div>
      <div class="panel">
        <h3 class="tight">ডেমোর গল্প</h3>
        <ol style="margin:8px 0 0 18px;line-height:1.7">
          <li><strong>Student (তাসনিম)</strong> পরীক্ষা দেয় (চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ) এবং কিছু প্রশ্ন ভুল করে।</li>
          <li><strong>Teacher (রহমান স্যার)</strong> পেজ রিলোড করলেই তাসনিমের ভুল দেখেন: বেলে স্মার্ট সতর্কতা ও সারসংক্ষেপে "কার সাহায্য সবচেয়ে বেশি দরকার"।</li>
          <li><strong>Teacher</strong> চাইলে <strong>পরামর্শ সেশন</strong> চাপ দিয়ে তাসনিমের সাথে পরামর্শ নির্ধারণ করেন।</li>
          <li><strong>School Admin</strong> সারসংক্ষেপে তাসনিমের ভুল দেখেন, আর পরামর্শ নির্ধারিত হলে "পরামর্শ ও ফলো-আপ" অংশে সেটিও দেখেন।</li>
        </ol>
      </div>`;
  }

  const resetBtn = $('demoResetBtn');
  if (resetBtn) {
    resetBtn.onclick = () => resetDemo(resetBtn, {
      reload: false,
      onDone: async res => {
        lastResetInfo = res;
        await init();
      },
    });
  }

  init();
})();
