/* /showcase: judge mode. Six one-click scenarios in business order (the school and its teachers first, then the students they reach) that open the real Bondhu screens with the seeded local demo accounts.
   Nothing here fakes a result: every screen is the live app. Seeded numbers are labelled as illustrative demo data. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;'}[c]));
  const BN = '০১২৩৪৫৬৭৮৯';
  const bn = v => String(v).replace(/\d/g, d => BN[d]);

  // demo accounts are looked up by phone, so renamed or reseeded demo users still resolve
  const PHONES = {admin: '01700000001', physicsTeacher: '01811000002', mathTeacher: '01811000001', tasnim: '01999000001', demoStudent: '01700000003'};
  const UID = {};
  const ACCEL_Q = 'একটি গাড়ি স্থির অবস্থা থেকে যাত্রা শুরু করে ১ মিনিটে বেগ ৬০ কিমি/ঘণ্টা হয়। এর ত্বরণ কত?';
  const as = (who, path) => UID[who] ? path.replace('?', `?demo_uid=${UID[who]}&`).replace(/[?&]$/, '').replace('&#', '#') : path.replace(/\?$/, '');

  const SCENES = [
    {edge: true, short: 'শুরু', title: 'সমস্যাটা', promise: 'যে শিক্ষার্থী প্রতিদিন ক্লাসে আসে, তবু একটা ধারণায় আটকে থাকে, আর প্রশ্ন করতে লজ্জা পায়।',
      views: [['ল্যান্ডিং পেজ', () => '/']],
      points: ['প্রশ্নটা রাখুন, এক মুহূর্ত থামুন।', 'তিনটি প্রবেশপথ দেখান: প্রতিষ্ঠান, শিক্ষার্থী, শিক্ষক।', 'নিচে চারটি মূল সক্ষমতা।'],
      say: 'একজন শিক্ষার্থী প্রতিটি ক্লাসে আসে, পরীক্ষা দেয়, তবু একটা ধারণায় বারবার আটকে যায়। শিক্ষককে জিজ্ঞেস করতে লজ্জা পায়। শিক্ষক জানবেন কীভাবে? বন্ধু ঠিক এই সমস্যার জন্য।'},
    {title: 'শেখার ঘাটতি খোঁজা', en: 'Discover Learning Gaps', promise: 'প্রতিষ্ঠানের পরীক্ষা থেকে টপিকভিত্তিক দক্ষতা, আর পুরো প্রতিষ্ঠানের হিটম্যাপ।',
      views: [['প্রতিষ্ঠানের হিটম্যাপ', () => as('admin', '/college?#overview')], ['পূর্ণ দুর্বলতা বিশ্লেষণ', () => as('admin', '/college?#academic')], ['শিক্ষার্থীর পরীক্ষা ও ফল', () => as('demoStudent', '/student?')]],
      points: ['প্রথমে প্রতিষ্ঠানের হিটম্যাপ: একজনের সমস্যা নাকি পুরো সেকশনের, এক নজরে।', 'এরপর শিক্ষার্থীর পর্দা: "পরীক্ষা" খুলে লাইভ ডেমো পরীক্ষা (ওহমের সূত্র ও রোধ) দিন, ইচ্ছে করে একটি ভুল উত্তর দিয়ে জমা দিন।', 'ফলাফলে টপিক বিশ্লেষণ ও ব্যাখ্যা খুলুন। "শিক্ষকের সাহায্য চাই" দিয়ে নোট পাঠান।'],
      say: 'স্যার, সূত্রটা বুঝি, কিন্তু কখন সিরিজ আর কখন প্যারালাল রোধ ব্যবহার করব, গুলিয়ে যায়। আলাদা করে একটু বুঝিয়ে দেবেন?',
      honest: 'X School-এর ১,০০০ শিক্ষার্থী কৃত্রিম ডেমো ডেটা (synthetic)। হিটম্যাপের হিসাব আসল কোডে, আসল জমা দেওয়া উত্তর থেকে।'},
    {title: 'শিক্ষক এগিয়ে আসেন', en: 'Teacher Intervention', promise: 'সবচেয়ে গুরুত্বপূর্ণ মুহূর্ত: তাসনিম সাহায্য চায়নি, তবু বন্ধু তাকে চিহ্নিত করেছে।',
      views: [['যাদের মনোযোগ দরকার', () => as('physicsTeacher', '/teacher?#overview')], ['প্রমাণ ও প্রোফাইল', () => as('physicsTeacher', '/teacher?#attention')], ['শিক্ষার্থীর বার্তা', () => as('physicsTeacher', '/teacher?#inbox')], ['পরামর্শ সেশন', () => as('physicsTeacher', '/teacher?#consultations')]],
      points: ['তাসনিমের কার্ড: উপস্থিতি ১০০%, ৪টির মধ্যে ১টি সঠিক, দক্ষতা ২৫%।', '"প্রমাণ দেখুন": টপিক দক্ষতা ও প্রতিটি পরীক্ষার ধারা।', '"পরামর্শ সময় দিন" বা "অনুশীলন দিন", এক ক্লিকে।', 'ইনবক্সে শিক্ষার্থীর নোট, উত্তর দিন।'],
      say: 'তাসনিমের উপস্থিতি ১০০%, কিন্তু সমান্তরাল রোধের চারটি প্রশ্নের মধ্যে মাত্র একটি ঠিক করেছে। সে কখনো সাহায্য না চাইলেও বন্ধু বুঝতে পারে তার মনোযোগ দরকার।'},
    {title: 'উন্নতি মাপা', en: 'Measure Improvement', promise: 'সাহায্যটা কাজে এল কি না: পুনর্মূল্যায়নের আগে ও পরের দক্ষতা।',
      views: [['বীজগণিত পুনর্মূল্যায়ন', () => as('mathTeacher', '/teacher?#reassessment')]],
      points: ['আরিফের বীজগাণিতিক রাশি: আগে ৩০%, পরে ৮০%।', 'উন্নতি +৫০ শতাংশ পয়েন্ট।', 'শিক্ষক জানেন তাঁর হস্তক্ষেপ কাজ করেছে।'],
      say: 'বন্ধু শিক্ষককে মাপতে দেয়, তাঁর সাহায্য সত্যিই শিক্ষার্থীর কাজে লেগেছে কি না।',
      honest: '৩০% → ৮০% আগে থেকে বসানো উদাহরণ ডেটা (illustrative seeded demo)। আসল শিক্ষার্থীর ফল নয়।'},
    {title: 'বন্ধুর সঙ্গে পরিচয়', en: 'Meet Bondhu', promise: 'শিক্ষার্থীর নিজের শেখার জায়গা: আজকের পরিকল্পনা, অগ্রগতি, আর কোন টপিকে মনোযোগ দরকার।',
      views: [['হোম ও ডেইলি প্ল্যান', () => '/app#home'], ['আমার অগ্রগতি', () => '/app#mistakes']],
      points: ['বাঁ পাশে আটটি জায়গা: হোম থেকে আমার ক্লাসরুম।', 'আজকের পরিকল্পনা আর মনোযোগ দরকার এমন টপিক।', '"আমার অগ্রগতি" খুলে ভুলের তালিকা দেখান। নতুন ব্রাউজারে তালিকা খালি থাকে: তখন বলুন, শিক্ষার্থীর নিজের ভুল এখানে জমা হয়, নতুন সংখ্যায় আবার চেষ্টার জন্য।'],
      say: 'প্রতিটি শিক্ষার্থী নিজের জায়গায় শুরু করে। বন্ধু জানে সে কোথায় দুর্বল, তাই আজকের পড়া সেটা ঘিরেই।'},
    {title: 'জিজ্ঞেস করো, বুঝে নাও', en: 'Ask & Understand', promise: 'একটি পদার্থবিজ্ঞানের অঙ্ক: ধাপে ধাপে সমাধান, মূল ধারণা, আর সময়চিহ্নসহ বাংলা ভিডিও।',
      views: [['ত্বরণের অঙ্ক', () => '/app#chat', 'ask']],
      points: ['প্রশ্নটি আগে থেকেই পাঠানো হয়েছে: ৬০ কিমি/ঘণ্টা, ১ মিনিট।', '"ধাপে ধাপে সমাধান ও উত্তর দেখো" খুলুন: ৬০ কিমি/ঘণ্টা × ৫/১৮ = ১৬.৬৭ মি/সে, a ≈ ০.২৭৮ মি/সে² (SymPy দিয়ে যাচাই)।', 'স্লাইডার টেনে বেগ-সময় লেখচিত্র বদলান।', 'নিচের বাংলা ভিডিও সময়চিহ্ন থেকে শুরু হয় (গতি অধ্যায়)।'],
      say: 'বন্ধু শুধু উত্তর দেয় না। কোন ধারণা থেকে অঙ্কটা আসে, সেটা দেখায়, আর ঠিক সেই অংশের বাংলা ভিডিওতে নিয়ে যায়।',
      honest: 'হিসাবটা বন্ধুর নিজস্ব নিয়মভিত্তিক সমাধানকারী করে, AI নয়। এই লোকাল ডেমোতে কোনো AI কী চালু নেই।'},
    {title: 'চোখে দেখে শেখো', en: 'Explore Visually', promise: 'সিমুলেশন ল্যাব: মান বদলালে ফলাফল সঙ্গে সঙ্গে বদলায়।',
      views: [['জিংক + কপার সালফেট', () => '/sims.html?sim=reaction&eq=' + encodeURIComponent('Zn + CuSO4 -> ZnSO4 + Cu')], ['ওহমের সূত্র ও রোধ', () => '/sims.html?sim=ohm']],
      points: ['জিংক থেকে কপারে ইলেকট্রন স্থানান্তর: জারণ ও বিজারণ।', 'মৌলের বৈশিষ্ট্যগুলো দেখান।', 'সার্কিটে রোধ বা ভোল্টেজ বদলান, কারেন্ট সঙ্গে সঙ্গে বদলায়।'],
      say: 'যা বইয়ে স্থির ছবি, বন্ধুতে সেটা নড়ে। শিক্ষার্থী নিজে মান বদলে দেখে কী হয়।'},
    {edge: true, short: 'সমাপ্তি', title: 'এরপর কী', promise: 'পরিকল্পিত AI উন্নয়ন, আর শেষ কথা।', closing: true,
      points: ['পরিকল্পিত AI অংশগুলো স্পষ্টভাবে "পরিকল্পিত" বলুন।', 'শেষ লাইনটা ধীরে বলুন।'],
      say: 'প্রত্যেক শিক্ষার্থীর এমন একজন শিক্ষক প্রাপ্য, যিনি বোঝেন সে কোথায় আটকে আছে, সে মুখ ফুটে বলতে না পারলেও। বন্ধু সেটা সম্ভব করে।'},
  ];

  let cur = Number(sessionStorage.getItem('bondhu_showcase_step')) || 0;
  let viewIdx = 0, loads = 0;
  if (!(cur >= 0 && cur < SCENES.length)) cur = 0;

  function stepper() {
    let n = 0;
    $('steps').innerHTML = SCENES.map((s, i) => {
      const label = s.edge ? s.short : (n += 1, `<i>${bn(n)}</i><span class="t">${esc(s.title)}</span>`);
      return `<button type="button" class="step${s.edge ? ' edge' : ''}${i < cur ? ' done' : ''}" data-i="${i}" title="${esc(s.title)}" ${i === cur ? 'aria-current="step"' : ''}>${label}</button>`;
    }).join('');
    $('steps').querySelectorAll('[data-i]').forEach(b => { b.onclick = () => show(Number(b.dataset.i)); });
    $('steps').querySelector('[aria-current]')?.scrollIntoView({inline: 'center', block: 'nearest'});
  }

  function notes(s, i) {
    const num = s.edge ? '' : `সিনারিও ${bn(SCENES.slice(0, i + 1).filter(x => !x.edge).length)} / ${bn(SCENES.filter(x => !x.edge).length)}${s.en ? ' · ' + esc(s.en) : ''}`;
    $('notes').innerHTML = `
      ${num ? `<p class="num">${num}</p>` : ''}
      <h1>${esc(s.title)}</h1>
      <p class="promise">${esc(s.promise)}</p>
      ${(s.views || []).length > 1 ? `<div class="views" role="group" aria-label="এই সিনারিওর পর্দা">${s.views.map((v, k) => `<button type="button" data-v="${k}" aria-pressed="${k === viewIdx}">${esc(v[0])}</button>`).join('')}</div>` : ''}
      <h2>যা দেখাবেন</h2>
      <ol>${s.points.map(p => `<li>${esc(p)}</li>`).join('')}</ol>
      <h2>যা বলবেন</h2>
      <p class="say">${esc(s.say)}</p>
      ${s.honest ? `<p class="honest">${esc(s.honest)}</p>` : ''}
      <p class="keys"><kbd>←</kbd> <kbd>→</kbd> সিনারিও · <kbd>N</kbd> নোট · <kbd>F</kbd> ফুলস্ক্রিন</p>`;
    $('notes').querySelectorAll('[data-v]').forEach(b => { b.onclick = () => { viewIdx = Number(b.dataset.v); notes(s, i); load(s); }; });
  }

  function closingCard() {
    const box = $('closing');
    box.innerHTML = `<div class="closing">
      <span class="tag">সক্রিয় · Zero-LLM Deterministic & Classical CV</span>
      <h2>কোনো Pre-trained LLM ছাড়াই বন্ধু যা যা করে</h2>
      <p class="lead">বন্ধুর প্রতিটি বিশ্লেষণ, মূল্যায়ন ও দৃষ্টি-প্রক্রিয়াকরণ সম্পূর্ণ নিজস্ব নিয়মভিত্তিক কোড, Bayesian Knowledge Tracing (BKT), ও Classical OpenCV/OCR দিয়ে অফলাইনে চলে।</p>
      <div class="plan-grid">
        <div><b>হাতে লেখা প্রশ্ন চেনা</b><span>খাতার রুলড লাইন সরিয়ে Adaptive Thresholding ও local OCR দিয়ে প্রশ্ন-উত্তর পড়া।</span></div>
        <div><b>চিত্র বোঝা</b><span>OpenCV কনট্যুর ও কোণ বিশ্লেষণ করে জ্যামিতিক চিত্র চেনা ও SymPy-তে সমাধান।</span></div>
        <div><b>তাত্ত্বিক সৃজনশীল উত্তর</b><span>বাংলা-ইংরেজি সমার্থক শব্দ ও রুব্রিক ধাপ মিলিয়ে জ্ঞান-অনুধাবন নম্বরের প্রস্তাব।</span></div>
        <div><b>ব্যক্তিগত ব্যাখ্যা</b><span>শিক্ষার্থীর ভুলের ধরন (ধারণা, হিসাব, একক, পড়া) বুঝে আলাদা ব্যাখ্যা।</span></div>
        <div><b>শিক্ষকের জন্য পরামর্শ</b><span>BKT ও দুর্বলতার ধরন অনুযায়ী পরামর্শ ও লক্ষ্যভিত্তিক প্রশ্ন নির্বাচন।</span></div>
        <div><b>পুরো ক্লাসের বিশ্লেষণ</b><span>একই ভুল কত শতাংশ করছে এবং পরবর্তী ক্লাসে কী বদলানো দরকার তার পরামর্শ।</span></div>
      </div>
      <blockquote>প্রত্যেক শিক্ষার্থীর এমন একজন শিক্ষক প্রাপ্য, যিনি বোঝেন সে কোথায় আটকে আছে, সে মুখ ফুটে বলতে না পারলেও। বন্ধু সেটা সম্ভব করে।<strong>বন্ধু — বোঝে তোমাকে।</strong></blockquote>
    </div>`;
  }

  function load(s) {
    const frame = $('frame');
    if (s.closing) {
      closingCard(); $('closing').hidden = false; frame.hidden = true; frame.src = 'about:blank';
      return;
    }
    $('closing').hidden = true; frame.hidden = false;
    const [, url, action] = s.views[Math.min(viewIdx, s.views.length - 1)];
    frame.classList.add('loading');
    frame.onload = () => {
      frame.classList.remove('loading');
      if (action === 'ask') askAcceleration(frame);
    };
    // a fresh query each time, so a change of only the #hash (/app#home -> /app#chat) still reloads the app
    const u = new URL(url(), location.origin);
    u.searchParams.set('_s', String(++loads));
    frame.src = u.pathname + u.search + u.hash;
  }

  // Scenario 2 types the real question into the real chat and presses Send: the answer comes from the app itself
  function askAcceleration(frame) {
    let tries = 0;
    const t = setInterval(() => {
      tries += 1;
      try {
        const d = frame.contentDocument;
        const box = d?.getElementById('inpTextDoubt'), send = d?.getElementById('btnSendDoubt');
        if (box && send && box.offsetParent !== null) {
          clearInterval(t);
          box.value = ACCEL_Q;
          box.dispatchEvent(new Event('input', {bubbles: true}));
          setTimeout(() => send.click(), 500);
        }
      } catch (_) { clearInterval(t); }
      if (tries > 40) clearInterval(t);
    }, 150);
  }

  function show(i) {
    cur = Math.max(0, Math.min(SCENES.length - 1, i));
    viewIdx = 0;
    sessionStorage.setItem('bondhu_showcase_step', cur);
    stepper(); notes(SCENES[cur], cur); load(SCENES[cur]);
    $('prev').disabled = cur === 0;
    $('next').querySelector('.lbl').textContent = cur === SCENES.length - 1 ? 'শেষ' : 'পরের সিনারিও';
  }

  function reset() {
    // sign the demo accounts out of this tab and start again; the database is not touched
    for (const k of ['bondhu_token', 'bondhu_teacher_token', 'bondhu_institution_token', 'bondhu_showcase_step']) sessionStorage.removeItem(k);
    show(0);
  }

  $('prev').onclick = () => show(cur - 1);
  $('next').onclick = () => show(cur + 1);
  $('reset').onclick = reset;
  $('notesBtn').onclick = () => document.body.classList.toggle('notes-off');
  $('full').onclick = () => (document.fullscreenElement ? document.exitFullscreen() : document.documentElement.requestFullscreen()).catch(() => {});
  document.addEventListener('keydown', e => {
    if (e.target.closest?.('input,textarea,select') || e.ctrlKey || e.metaKey || e.altKey) return;
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); show(cur + 1); }
    else if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); show(cur - 1); }
    else if (e.key === 'f' || e.key === 'F') $('full').click();
    else if (e.key === 'n' || e.key === 'N') $('notesBtn').click();
  });

  (async () => {
    try {
      const r = await fetch('/api/demo/accounts');
      if (r.ok) {
        const d = await r.json();
        const all = [...(d.admins || []), ...(d.teachers || []), ...(d.featured_students || []), ...(d.students || [])];
        for (const [who, phone] of Object.entries(PHONES)) { const u = all.find(x => x.phone === phone); if (u) UID[who] = u.user_id; }
      }
    } catch (_) { /* demo centre off: screens open at their sign-in page */ }
    show(cur);
  })();
})();
