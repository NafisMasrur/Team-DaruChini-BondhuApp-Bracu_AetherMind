/* Local Demo Access Centre (/demo): the three accounts of Tasnim's story, nothing else. */
(() => {
  'use strict';
  const { $, esc, api } = Portal;

  // the three demo accounts (local demo db, see DEMO-RUNSHEET.md)
  const TASNIM = '01999000001', TEACHER = '01700000002', ADMIN = '01700000001';

  function card(tag, tagClass, name, lines, href, cta) {
    return `<div class="panel">
        <span class="role-tag ${tagClass}">${esc(tag)}</span>
        <h3 class="tight" style="margin-top:6px">${esc(name)}</h3>
        ${lines.map(l => `<small>${l}</small><br>`).join('')}
        <a class="small" style="display:inline-block;margin-top:10px" target="_blank" href="${href}">${esc(cta)} ↗</a>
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
      stu && card('শিক্ষার্থী', 'role-ind', stu.name, [`${esc(stu.classroom || '')}${stu.roll ? ' · রোল ' + esc(stu.roll) : ''}`, `লগইন: <span class="code-chip">${TASNIM}</span> / <span class="code-chip">2468</span>`],
        `/student?demo_uid=${stu.user_id}`, 'শিক্ষার্থী পোর্টালে খুলুন'),
      tch && card('শিক্ষক', 'role-inst', tch.name, [`${esc(school)} · Class 10 Section A · পদার্থবিজ্ঞান ও গণিত`, `লগইন: <span class="code-chip">${TEACHER}</span> / <span class="code-chip">2222</span>`],
        `/college?demo_uid=${tch.user_id}`, 'শিক্ষক হিসেবে খুলুন'),
      adm && card('স্কুল অ্যাডমিন', 'role-both', adm.name, [`${esc(adm.campus || school)} · প্রতিষ্ঠানের ড্যাশবোর্ড`, `লগইন: <span class="code-chip">${ADMIN}</span> / <span class="code-chip">1111</span>`],
        `/college?demo_uid=${adm.user_id}`, 'অ্যাডমিন ড্যাশবোর্ড খুলুন'),
    ].filter(Boolean);
    root.innerHTML = `
      <div class="panel" style="margin-bottom:14px">
        <h2 class="tight">${esc(school)} ডেমো: তিনটি অ্যাকাউন্ট</h2>
        <p class="tight" style="font-size:.875rem;color:#475569;margin-top:4px">প্রতিটি কার্ড নতুন ট্যাবে সেই অ্যাকাউন্টে সরাসরি লগইন করে খোলে। তিনটি ট্যাব পাশাপাশি খোলা রাখা যায়।</p>
        <div class="demo-grid" style="margin-top:12px">${cards.join('') || '<p class="empty">ডেমো অ্যাকাউন্ট পাওয়া যায়নি: reset-demo.cmd চালান।</p>'}</div>
      </div>
      <div class="panel">
        <h3 class="tight">ডেমোর গল্প</h3>
        <ol style="margin:8px 0 0 18px;line-height:1.7">
          <li><strong>তাসনিম</strong> পরীক্ষা দেয় (চল বিদ্যুৎ সাপ্তাহিক পরীক্ষা: লাইভ) এবং কিছু প্রশ্ন ভুল করে।</li>
          <li><strong>শিক্ষক</strong> পেজ রিলোড করলেই তাসনিমের ভুল দেখেন: বেলে স্মার্ট সতর্কতা ও সারসংক্ষেপে "কার সাহায্য সবচেয়ে বেশি দরকার"।</li>
          <li>শিক্ষক চাইলে <strong>পরামর্শ সেশন</strong> চাপ দিয়ে তাসনিমের সাথে পরামর্শ নির্ধারণ করেন।</li>
          <li><strong>স্কুল অ্যাডমিন</strong> সারসংক্ষেপে তাসনিমের ভুল দেখেন, আর পরামর্শ নির্ধারিত হলে "পরামর্শ ও ফলো-আপ" অংশে সেটিও দেখেন।</li>
        </ol>
      </div>`;
  }

  init();
})();
