/* Student app: one Bondhu account, any number of schools / coaching centres, each joined with a section code. */
(() => {
  'use strict';
  const {$, esc, bn, api, toast, safe, when, day, badge, SUBJECT, KIND, STATUS} = Portal;
  const ICON = {
    home: '<path d="M4 10.5 12 4l8 6.5v9a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-9Z"/>',
    inst: '<path d="M3 20h18M5 20V9l7-5 7 5v11M9 20v-6h6v6"/>',
    teachers: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5M17 11v6M14 14h6"/>',
    exams: '<path d="M7 3h10v18H7zM10 8h4M10 12h4M10 16h2"/>',
    report: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    learn: '<path d="M2 8l10-5 10 5-10 5L2 8Zm4 2v5c0 1.7 2.7 3 6 3s6-1.3 6-3v-5"/>',
    passport: '<path d="M6 3h11a1 1 0 0 1 1 1v16a1 1 0 0 1-1 1H6zM9 3v18M12 8h3M12 12h3"/>',
    profile: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4.5-6 8-6s7 2 8 6"/>'};
  const DEMO = [{label: '🎓 তাসনিম (ডেমো)', phone: '01999000001', pin: '2468'}];   // seeded local demo accounts
  // story order: school first, then the student's exams and progress, then private teachers. Phones show the first four
  // in the bottom bar; the rest are under "আরও"
  const VIEWS = [['home', 'হোম'], ['inst', 'আমার প্রতিষ্ঠান'], ['exams', 'পরীক্ষা'], ['report', 'আমার রিপোর্ট'], ['teachers', 'আমার শিক্ষকবৃন্দ'], ['passport', 'লার্নিং পাসপোর্ট'], ['learn', 'শেখো'], ['profile', 'প্রোফাইল']];
  let mine = null, current = null, view = 'home', instTab = 'attendance';
  let sitting = null, timer = null, offset = 0, saveQueue = Promise.resolve(), saveError = false;
  const recoveryCache = {};
  const SUP = window.StudentSupport({campus: () => current, openSupport: async () => { instTab = 'support'; await go('inst'); }});
  // Self practice is open to everyone (see self-practice.js and /practice); here it shares this account's history.
  const {card: practiceCard, history: mockHistory} = window.SelfPractice({
    user: () => mine.user.id ?? mine.user.phone,
    share: r => current ? SUP.shareButton(r) : null});
  // One account, every place the student learns: home overview and the Learning Passport (connected-hub.js).
  const HUB = window.ConnectedHub({user: () => mine.user.id ?? mine.user.phone, mine: () => mine, go: name => go(name),
    openPractice: () => { location.href = '/practice'; },
    openCampusExams: async id => { current = activeRows().find(i => i.id === id) || current; localStorage.setItem('bondhu_student_campus', current.id); $('switcher').value = current.id; await go('exams'); }});

  // ------------------------------------------------------------ navigation
  function buildNav() {
    const item = ([key, name]) => `<button class="nav-item" data-go="${key}" type="button"><svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${ICON[key]}</svg><span>${name}</span></button>`;
    $('sideNav').innerHTML = VIEWS.map(item).join('');
    $('bottomNav').innerHTML = VIEWS.map(item).join('');
    document.querySelectorAll('[data-go]').forEach(b => b.onclick = safe(() => go(b.dataset.go)));
  }
  async function go(name, opts = {}) {
    view = name;
    document.querySelectorAll('[data-view]').forEach(s => s.hidden = s.id !== 'v-' + name);
    document.querySelectorAll('[data-go]').forEach(b => { if (b.dataset.go === name) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); });
    const title = $('pageTitle');
    title.textContent = (VIEWS.find(v => v[0] === name) || [0, 'পরীক্ষা'])[1];
    title.style.animation = 'none'; void title.offsetWidth; title.style.animation = '';
    $('switcherBox').hidden = name === 'sitting' || activeRows().length < 2;   // no switching institution in the middle of an exam
    if (!opts.keepScroll) window.scrollTo({top: 0});
    const section = $('v-' + name);
    if (name === 'sitting') { section.className = 'view-enter'; return; }
    const ticket = ++renderTicket;
    section.className = '';
    section.replaceChildren(Portal.skeleton(name === 'report' || name === 'profile' ? 'list' : 'cards'));
    const out = document.createElement('div');
    try {
      await ({home: renderHome, inst: renderInst, teachers: window.StudentTeachers.render, passport: HUB.passport, exams: renderExams, report: renderReport, learn: renderLearn, profile: renderProfile})[name](out);
    } catch (e) {
      if (ticket !== renderTicket) return;
      if (e.session) throw e;
      section.replaceChildren(Portal.errorState(e, () => go(name)));
      return;
    }
    if (ticket !== renderTicket) return;
    // Tuition handlers refresh this container after requests and decisions.
    // Keep it mounted so those updates reach the visible page.
    if (name === 'teachers') section.replaceChildren(out);
    else section.replaceChildren(...out.childNodes);
    section.className = 'view-enter';
    Portal.reveal(section);
  }
  let renderTicket = 0;

  // ------------------------------------------------------------ data
  const studentRows = () => (mine?.institutions || []).filter(i => i.role === 'student');
  const activeRows = () => studentRows().filter(i => i.status === 'active');
  function syncPortalBanner() {
    Portal.portalBanner('student', {
      name: mine?.user?.name || 'শিক্ষার্থী',
      handle: mine?.user?.handle || '',
      context: current ? `${current.name}${current.classroom ? ' · ' + current.classroom : ''}` : 'ব্যক্তিগত পোর্টাল',
    });
  }
  async function load() {
    mine = await api('/campus/mine');
    $('app').hidden = false;
    const act = activeRows();
    const saved = Number(localStorage.getItem('bondhu_student_campus'));
    current = act.find(i => i.id === saved) || act[0] || null;
    const sw = $('switcher');
    sw.replaceChildren(...act.map(i => new Option(`${i.name} · ${KIND[i.kind] || ''}`, i.id)));
    if (current) sw.value = current.id;
    $('switcherBox').hidden = act.length < 2 || view === 'sitting';
    syncPortalBanner();
  }
  $('switcher').onchange = safe(async () => {
    current = activeRows().find(i => i.id === Number($('switcher').value));
    localStorage.setItem('bondhu_student_campus', current.id);
    syncPortalBanner();
    document.querySelector('main').animate?.([{opacity: .4}, {opacity: 1}], {duration: 220});
    await go(view === 'sitting' ? 'exams' : view);
  });
  const campusApi = path => api('/campus/' + current.id + path);

  // ------------------------------------------------------------ join card
  function joinCard(compact = false) {
    const wrap = document.createElement('div');
    wrap.className = 'panel join-card';
    wrap.innerHTML = `<h2>Secret code দিয়ে যোগ দাও</h2>
      <p>${compact ? 'আরেকটি স্কুল বা কোচিংয়ে যোগ দিতে তাদের দেওয়া code লেখো।' : 'তোমার স্কুল, কলেজ বা কোচিং যে code দিয়েছে সেটি লেখো। Code থেকেই class, group ও section ঠিক হয়ে যাবে।'}</p>
      <form class="code-form"><label>Secret code<input name="code" required autocomplete="off" placeholder="যেমন ABCD-2345" maxlength="30" style="text-transform:uppercase;letter-spacing:2px"></label>
      <button class="ghost">Code যাচাই করো</button></form>
      <form class="roll-form" hidden><div class="preview"></div>
      <label>তোমার Roll / Student ID<input name="roll" required maxlength="30" autocomplete="off"></label>
      <p class="tight">কর্তৃপক্ষ তোমার নাম ও roll মিলিয়ে অনুমোদন দেবেন। তার আগে প্রতিষ্ঠানের কোনো তথ্য খুলবে না।</p>
      <div class="row"><button class="ghost">Join request পাঠাও</button><button type="button" class="ghost cancel">অন্য code</button></div></form>`;
    const codeForm = wrap.querySelector('.code-form'), rollForm = wrap.querySelector('.roll-form');
    let code = '';
    codeForm.onsubmit = safe(async e => {
      code = new FormData(e.target).get('code');
      const p = await api('/campus/join/preview', 'POST', {code});
      if (p.already === 'active') throw new Error('তুমি ইতিমধ্যে এই প্রতিষ্ঠানে enrolled।');
      if (p.already === 'pending') throw new Error('এই প্রতিষ্ঠানে তোমার request অনুমোদনের অপেক্ষায় আছে।');
      if (p.already === 'staff') throw new Error('তুমি এই প্রতিষ্ঠানের staff। Staff account দিয়ে শিক্ষার্থী হিসেবে যোগ দেওয়া যায় না।');
      wrap.querySelector('.preview').innerHTML = `<strong style="font-size:18px">${esc(p.institution)}</strong> <span class="badge">${esc(KIND[p.kind] || p.kind)}</span><br>
        Class ${esc(bn(p.klass))}${p.group ? ' · ' + esc(p.group) : ''} · Section ${esc(p.section)}`;
      codeForm.hidden = true; rollForm.hidden = false; rollForm.roll.focus();
    });
    rollForm.onsubmit = safe(async e => {
      const r = await api('/campus/join', 'POST', {code, roll: new FormData(e.target).get('roll')});
      toast(`${r.institution}-এ request পাঠানো হয়েছে। অনুমোদনের অপেক্ষায়।`);
      await load(); await go(view);
    });
    wrap.querySelector('.cancel').onclick = () => { rollForm.hidden = true; codeForm.hidden = false; codeForm.reset(); };
    return wrap;
  }

  function requestCards() {
    const frag = document.createDocumentFragment();
    for (const r of studentRows().filter(i => i.status !== 'active')) {
      const card = document.createElement('div');
      card.className = 'panel';
      card.innerHTML = `<div class="row between"><div><h3 class="tight">${esc(r.name)}</h3><p class="tight">${esc(r.classroom)} · Roll ${esc(bn(r.roll))}</p></div>${badge(r.status)}</div>
        <p>${r.status === 'pending' ? `Request পাঠানো হয়েছে ${esc(when(r.requested_at))}। কর্তৃপক্ষ অনুমোদন দিলে পরীক্ষা, attendance ও report এখানে দেখাবে। এর মধ্যে Learn থেকে পড়াশোনা চালিয়ে যাও।`
          : `কর্তৃপক্ষ অনুমোদন দেননি${r.decision_note ? ': “' + esc(r.decision_note) + '”' : '।'} ঠিক code ও roll দিয়ে আবার চেষ্টা করতে পারো।`}</p>`;
      const b = document.createElement('button');
      b.className = 'ghost small'; b.type = 'button';
      b.textContent = r.status === 'pending' ? 'Request বাতিল করো' : 'সরিয়ে দাও';
      b.onclick = safe(async () => { await api('/campus/' + r.id + '/my-request', 'DELETE'); toast('সরানো হয়েছে।'); await load(); await go(view); });
      card.append(b);
      frag.append(card);
    }
    return frag;
  }

  // ------------------------------------------------------------ Home
  async function renderHome(box) {
    const hello = document.createElement('p'); hello.className = 'greeting';
    hello.innerHTML = `হ্যালো <strong>${esc(mine.user.name || 'বন্ধু')}</strong>! 👋 ` + (current ? `${esc(current.name)} · ${esc(current.classroom)}` : 'চলো শুরু করি।');
    box.append(hello);
    await HUB.hub(box);
    box.append(practiceCard());
    box.append(requestCards());
    if (!current) {
      const learn = document.createElement('div');
      learn.className = 'panel';
      learn.innerHTML = `<h2>এর মধ্যে নিজে শেখো</h2><p>প্রতিষ্ঠানে যোগ না দিয়েও Bondhu-র AI help, concept, ভিডিও, simulation ও practice ব্যবহার করতে পারো।</p>`;
      const b = document.createElement('button'); b.textContent = 'Learn খোলো'; b.onclick = safe(() => go('learn'));
      learn.append(b); box.append(learn);
      return;
    }
    const [exams, rep, support, extra] = await Promise.all([campusApi('/exams'), campusApi('/my-report'), campusApi('/my-support'), SUP.todayTasks()]);
    const ongoing = exams.filter(e => e.phase === 'ongoing' && !e.submitted);
    const next = ongoing[0] || exams.filter(e => e.phase === 'upcoming').sort((a, b) => a.opens_at - b.opens_at)[0];
    const grid = document.createElement('div'); grid.className = 'grid';
    const nextCard = document.createElement('div'); nextCard.className = 'card';
    nextCard.innerHTML = next ? `<span class="badge ${next.phase}">${STATUS[next.phase]}</span><h3 style="margin-top:8px">পরবর্তী পরীক্ষা: ${esc(next.title)}</h3>
      <p>${next.phase === 'ongoing' ? 'এখন খোলা · বন্ধ হবে ' + esc(when(next.closes_at)) : esc(when(next.opens_at)) + ' থেকে'} · ${bn(next.count)}টি প্রশ্ন · ${bn(next.duration_minutes)} মিনিট</p>`
      : '<h3>পরবর্তী পরীক্ষা</h3><p>এখন কোনো পরীক্ষা নির্ধারিত নেই।</p>';
    if (next?.phase === 'ongoing') { const b = document.createElement('button'); b.textContent = next.sitting_id ? 'চালিয়ে যাও' : 'শুরু করো'; b.onclick = safe(() => startExam(next)); nextCard.append(b); }
    grid.append(nextCard);
    const tasks = [];
    for (const e of ongoing) tasks.push(`পরীক্ষা দাও: ${esc(e.title)}`);
    for (const s of support.filter(s => s.status === 'scheduled')) tasks.push(`শিক্ষকের সাথে consultation: ${esc(s.topic)} · ${esc(when(s.scheduled_at))}`);
    tasks.push(...extra);
    const ready = rep.mistakes.filter(m => m.explain_ready).length;
    if (ready) tasks.push(`${bn(ready)}টি ভুল প্রশ্নের ব্যাখ্যা দেখো`);
    const taskCard = document.createElement('div'); taskCard.className = 'card';
    taskCard.innerHTML = `<h3>আজকের কাজ</h3>${tasks.length ? '<ul style="margin:0;padding-left:18px">' + tasks.map(t => `<li>${t}</li>`).join('') + '</ul>' : '<p>আজকের জন্য কোনো কাজ বাকি নেই। Learn থেকে practice করতে পারো।</p>'}`;
    grid.append(taskCard);
    const fb = rep.students.filter(r => r.signal !== 'on_track').sort((a, b) => a.accuracy - b.accuracy).slice(0, 3);
    const fbCard = document.createElement('div'); fbCard.className = 'card';
    fbCard.innerHTML = `<h3>সাম্প্রতিক feedback</h3>${fb.length ? fb.map(r => `<p class="tight">${badge(r.signal)} <strong>${esc(r.topic)}</strong> — ${esc(r.question_type)}</p>`).join('') : '<p>পরীক্ষা দেওয়ার পর এখানে topic অনুযায়ী feedback দেখাবে।</p>'}`;
    if (fb.length) { const b = document.createElement('button'); b.className = 'ghost small'; b.textContent = 'আমার রিপোর্ট দেখো'; b.onclick = safe(() => go('report')); fbCard.append(b); }
    grid.append(fbCard);
    box.append(grid);
    const more = document.createElement('details'); more.className = 'panel expand';
    more.innerHTML = '<summary>+ আরেকটি প্রতিষ্ঠানে যোগ দাও (স্কুল / কোচিং)</summary>';
    more.append(joinCard(true)); box.append(more);
  }

  // ------------------------------------------------------------ My Institution
  async function renderInst(box) {
    if (current) {
      const head = document.createElement('div'); head.className = 'panel';
      head.innerHTML = `<div class="row between"><div><h2 class="tight">${esc(current.name)}</h2><p class="tight">${esc(current.classroom)} · Roll ${esc(bn(current.roll))}</p></div>${badge('active')}</div>
        <div class="subtabs" role="tablist">${[['attendance', 'উপস্থিতি'], ['exams', 'পরীক্ষা'], ['reports', 'রিপোর্ট'], ['support', 'শিক্ষকের সহায়তা']].map(([k, n]) => `<button type="button" role="tab" data-sub="${k}" aria-selected="${k === instTab}">${n}</button>`).join('')}</div><div id="instBody"></div>`;
      box.append(head);
      const instBody = head.querySelector('#instBody');
      head.querySelectorAll('[data-sub]').forEach(b => b.onclick = safe(async () => { instTab = b.dataset.sub; head.querySelectorAll('[data-sub]').forEach(x => x.setAttribute('aria-selected', x === b)); await renderInstTab(instBody); }));
      await renderInstTab(instBody);
    }
    box.append(requestCards());
    const list = studentRows();
    if (list.length) {
      const all = document.createElement('div'); all.className = 'panel';
      all.innerHTML = '<h3>আমার সব প্রতিষ্ঠান</h3>' + list.map(i => `<div class="row between" style="padding:8px 0;border-bottom:1px solid var(--line)"><span><strong>${esc(i.name)}</strong> <span class="muted">${esc(KIND[i.kind] || '')} · ${esc(i.classroom)}</span></span>${badge(i.status)}</div>`).join('');
      box.append(all);
    }
    box.append(joinCard(!!current));
  }
  async function renderInstTab(body) {
    const ticket = ++tabTicket;
    body.replaceChildren(Portal.skeleton('list'));
    const out = document.createElement('div');
    try { await fillInstTab(out); }
    catch (e) { if (ticket === tabTicket) body.replaceChildren(Portal.errorState(e, () => renderInstTab(body))); return; }
    if (ticket !== tabTicket) return;
    body.replaceChildren(...out.childNodes);
    body.classList.remove('view-enter'); void body.offsetWidth; body.classList.add('view-enter');
    Portal.reveal(body);
  }
  let tabTicket = 0;
  async function fillInstTab(body) {
    if (instTab === 'attendance') {
      const a = await campusApi('/my-attendance?days=30');
      const rate = a.marked ? Math.round((a.present + a.late) / a.marked * 100) : null;
      body.innerHTML = `<div class="grid"><div class="card"><div class="stat">${rate === null ? '—' : bn(rate) + '%'}<small>গত ৩০ দিনে উপস্থিতি</small></div></div>
        <div class="card"><div class="stat">${bn(a.present)}<small>উপস্থিত</small></div></div><div class="card"><div class="stat">${bn(a.absent)}<small>অনুপস্থিত</small></div></div><div class="card"><div class="stat">${bn(a.late)}<small>দেরিতে</small></div></div></div>
        <h3 style="margin-top:16px">সাম্প্রতিক দিন</h3>${a.recent.length ? a.recent.map(r => `<p class="tight">${esc(bn(r.day))} ${badge(r.status)}</p>`).join('') : '<p class="empty">এখনো attendance নেওয়া হয়নি।</p>'}`;
    } else if (instTab === 'exams') {
      body.append(await examList());
    } else if (instTab === 'reports') {
      body.append(await reportBody(true));
    } else {
      body.append(await supportList());
    }
  }
  async function supportList() {
    const [panel, rows] = await Promise.all([SUP.supportPanel(), campusApi('/my-support')]);
    const wrap = document.createElement('div');
    wrap.innerHTML = (rows.length ? '<h3>আগের topic follow-up</h3>' : '') + (rows.length ? rows.map(s => `<div class="card" style="margin-bottom:10px"><div class="row between"><strong>${esc(s.topic)}</strong>${badge(s.status)}</div>
      <p class="tight">${esc(s.question_type)}</p>${s.scheduled_at ? `<p class="tight">🗓 ${esc(when(s.scheduled_at))}</p>` : ''}${s.message ? `<p class="tight">শিক্ষক: “${esc(s.message)}”</p>` : ''}</div>`).join('') : '');
    wrap.prepend(panel);
    return wrap;
  }

  // ------------------------------------------------------------ Exams
  async function examList() {
    const exams = await campusApi('/exams');
    const wrap = document.createElement('div');
    for (const [key, title] of [['ongoing', 'চলমান'], ['upcoming', 'Upcoming'], ['completed', 'শেষ হয়েছে']]) {
      const rows = exams.filter(e => e.phase === key);
      const h = document.createElement('h3'); h.textContent = `${title} (${bn(rows.length)})`; h.style.marginTop = '14px'; wrap.append(h);
      if (!rows.length) { const p = document.createElement('p'); p.className = 'muted'; p.textContent = 'কিছু নেই।'; wrap.append(p); continue; }
      const grid = document.createElement('div'); grid.className = 'grid';
      for (const e of rows) {
        const card = document.createElement('div'); card.className = 'card';
        card.innerHTML = `${badge(e.phase)} ${e.submitted ? badge('completed', 'জমা দেওয়া') : ''}<h3 style="margin-top:8px">${esc(e.title)}</h3>
          <p class="tight">${esc(e.subjects.map(s => SUBJECT[s] || s).join(', '))} · ${bn(e.count)}টি প্রশ্ন · ${bn(e.duration_minutes)} মিনিট</p>
          <p class="tight">${esc(when(e.opens_at))} – ${esc(when(e.closes_at))}</p>${e.score !== null && e.score !== undefined ? `<p class="stat" style="font-size:22px">${bn(e.score)} / ${bn(e.count)}</p>` : ''}`;
        if (e.phase === 'ongoing' && !e.submitted) { const b = document.createElement('button'); b.textContent = e.sitting_id ? 'চালিয়ে যাও' : 'শুরু করো'; b.onclick = safe(() => startExam(e)); card.append(b); }
        if (e.submitted) { const b = document.createElement('button'); b.className = 'ghost small'; b.textContent = 'ফলাফল ও বিশ্লেষণ'; b.onclick = safe(() => SUP.resultView(e.sitting_id)); card.append(b); }
        grid.append(card);
      }
      wrap.append(grid);
    }
    return wrap;
  }
  async function renderExams(box) {
    await HUB.examsStrip(box);
    box.append(practiceCard());
    if (!current) return;
    const panel = document.createElement('div'); panel.className = 'panel';
    panel.append(await examList()); box.append(panel);
  }
  async function startExam(e) {
    if (sitting && !sitting.submitted && sitting.exam.id !== e.id) throw new Error('আগের পরীক্ষাটি আগে জমা দাও।');
    sitting = await api('/campus/exams/' + e.id + '/start', 'POST');
    sitting.exam = e; offset = sitting.server_time * 1000 - Date.now(); saveError = false;
    await SUP.loadCq(sitting);
    await go('sitting');
    $('submitReview')?.remove(); $('submitExam').textContent = 'জমা দাও';
    $('pageTitle').textContent = 'পরীক্ষা';
    $('sittingTitle').textContent = e.title;
    $('result').replaceChildren();
    $('sittingQuestions').replaceChildren();
    sitting.questions.forEach((q, i) => {
      if (q.kind === 'cq') { $('sittingQuestions').append(SUP.cqFieldset(q, i, sitting, () => { $('saveState').textContent = 'লিখছ…'; progress(); })); return; }
      const f = document.createElement('fieldset'); f.disabled = sitting.submitted;
      const l = document.createElement('legend'); l.textContent = bn(i + 1) + '. ' + q.text; f.append(l);
      q.options.forEach((option, j) => {
        const label = document.createElement('label'); label.className = 'option';
        const radio = document.createElement('input'); radio.type = 'radio'; radio.name = 'q' + i; radio.value = j;
        radio.checked = sitting.answers[String(i)] === j;
        radio.onchange = () => { sitting.answers[String(i)] = j; f.classList.add('answered'); progress(); queueSave(); };
        label.append(radio, document.createTextNode(option)); f.append(label);
      });
      if (sitting.answers[String(i)] !== undefined) f.classList.add('answered');
      $('sittingQuestions').append(f);
    });
    progress();
    $('submitExam').hidden = sitting.submitted;
    clearInterval(timer);
    if (sitting.submitted) showResult(sitting.result); else { timer = setInterval(tick, 500); tick(); }
  }
  function progress() {
    if ($('submitReview')) { $('submitReview').remove(); $('submitExam').textContent = 'জমা দাও'; }   // an answer changed: review again
    const n = sitting.questions.length;
    const done = sitting.questions.filter((q, i) => q.kind === 'cq' ? q.parts.some(p => (sitting.cqText?.[i + '|' + p.label] || '').trim()) : sitting.answers[String(i)] !== undefined).length;
    $('answeredCount').textContent = `উত্তর দিয়েছ ${bn(done)} / ${bn(n)}`;
    $('answeredBar').style.width = (n ? done / n * 100 : 0) + '%';
  }
  function queueSave() {
    const snapshot = {...sitting.answers}, id = sitting.sitting_id;
    $('saveState').textContent = 'Save হচ্ছে…';
    saveQueue = saveQueue.then(async () => {
      try { await api('/campus/sittings/' + id + '/answers', 'PUT', {answers: snapshot}); saveError = false; $('saveState').textContent = 'উত্তর save হয়েছে।'; }
      catch (error) { saveError = true; $('saveState').textContent = 'Save হয়নি: ' + error.message; }
    });
    return saveQueue;
  }
  function tick() {
    const left = Math.max(0, Math.ceil((sitting.deadline * 1000 - Date.now() - offset) / 1000));
    $('timer').textContent = bn(Math.floor(left / 60) + ':' + String(left % 60).padStart(2, '0'));
    $('timer').className = 'timer' + (left <= 60 ? ' danger' : left <= 300 ? ' warn' : '');
    if (left === 0) { clearInterval(timer); safe(() => submit(true))(); }
  }
  // Review before the irreversible step: answered count, unanswered numbers (tap to jump), then a second, explicit tap.
  let submitting = false;
  function reviewBox() {
    let box = $('submitReview');
    if (!box) { box = document.createElement('div'); box.id = 'submitReview'; box.className = 'submit-review'; box.setAttribute('role', 'region'); box.setAttribute('aria-label', 'জমা দেওয়ার আগে দেখে নাও'); $('submitExam').before(box); }
    return box;
  }
  function showReview() {
    const n = sitting.questions.length;
    const missing = sitting.questions.map((q, i) => (q.kind === 'cq' ? !q.parts.some(p => (sitting.cqText?.[i + '|' + p.label] || '').trim()) : sitting.answers[String(i)] === undefined) ? i : -1).filter(i => i >= 0);
    const box = reviewBox();
    box.innerHTML = `<h3 class="tight" tabindex="-1">জমা দেওয়ার আগে দেখে নাও</h3><p class="tight">উত্তর দিয়েছ ${bn(n - missing.length)} / ${bn(n)}।${missing.length ? ' বাকি প্রশ্ন:' : ' সব প্রশ্নের উত্তর দিয়েছ।'}</p>`;
    if (missing.length) {
      const row = document.createElement('div'); row.className = 'row jump-row';
      for (const i of missing) {
        const b = document.createElement('button'); b.type = 'button'; b.className = 'ghost small'; b.textContent = bn(i + 1);
        b.setAttribute('aria-label', `প্রশ্ন ${bn(i + 1)}-এ যাও`);
        b.onclick = () => { const f = $('sittingQuestions').children[i]; f?.scrollIntoView({block: 'center'}); f?.querySelector('input,textarea')?.focus({preventScroll: true}); };
        row.append(b);
      }
      box.append(row);
    }
    box.append(Object.assign(document.createElement('p'), {className: 'tight muted', textContent: 'জমা দিলে আর উত্তর বদলানো যাবে না। জমা হয়েছে কি না সার্ভার নিশ্চিত করলে তবেই দেখাবে।'}));
    const row = document.createElement('div'); row.className = 'row';
    const back = document.createElement('button'); back.type = 'button'; back.className = 'ghost'; back.textContent = 'ফিরে দেখো';
    back.onclick = () => { box.remove(); $('submitExam').textContent = 'জমা দাও'; $('submitExam').focus(); };
    row.append(back); box.append(row);
    $('submitExam').textContent = 'নিশ্চিত, জমা দাও';
    box.querySelector('h3').focus();
  }
  async function submit(expired = false) {
    if (sitting.submitted || submitting) return;
    if (!expired && !$('submitReview')) return showReview();
    submitting = true;
    $('submitExam').disabled = true;
    try {
      await saveQueue;
      await SUP.flushCq(sitting).catch(() => { if (!expired) throw new Error('সৃজনশীলের উত্তর save হয়নি। Internet ঠিক করে আবার জমা দাও।'); });
      if (saveError && !expired) { await queueSave(); if (saveError) throw new Error('উত্তর save হয়নি। Internet ঠিক করে আবার জমা দাও।'); }
      const data = await api('/campus/sittings/' + sitting.sitting_id + '/submit', 'POST');
      sitting.submitted = true; clearInterval(timer); $('submitReview')?.remove(); showResult(data.result);
    } finally { submitting = false; $('submitExam').disabled = false; }
  }
  function showResult(result) {
    $('submitExam').hidden = true; $('timer').textContent = 'জমা হয়েছে'; $('timer').className = 'timer'; $('saveState').textContent = 'তোমার উত্তর জমা হয়েছে।';
    $('sittingQuestions').querySelectorAll('fieldset').forEach(f => f.disabled = true);
    const mcq = result.filter(r => sitting.questions[r.question]?.kind !== 'cq');
    const right = mcq.filter(r => r.outcome === 'correct').length;
    const pct = mcq.length ? Math.round(right / mcq.length * 100) : 0;
    const cqCount = sitting.questions.filter(q => q.kind === 'cq').length;
    $('result').innerHTML = `<div class="result-hero"><div style="font-size:30px" aria-hidden="true">${pct >= 80 ? '🎉' : pct >= 50 ? '👏' : '💪'}</div><div class="score stat">${bn(right)} / ${bn(mcq.length)}<small>MCQ সঠিক · ${bn(pct)}%${cqCount ? ` · সৃজনশীল ${bn(cqCount)}টির নম্বর শিক্ষক দেবেন` : ''}</small></div>
      <div class="meter" style="margin:12px auto 0;max-width:320px"><span style="width:${pct}%"></span></div></div><p>তোমার শিক্ষক topic ও প্রশ্নের ধরন অনুযায়ী ফল দেখতে পাবেন। পরীক্ষার সময় শেষ হলে ভুল প্রশ্নের পাশে “বুঝিয়ে দাও” খুলবে।</p><div class="result-list">` +
      result.map(r => `<p class="tight">${bn(r.question + 1)}. ${esc(r.topic)} / ${esc(r.question_type)} — ${Support.outChip(r.outcome)}</p>`).join('') + '</div>';
    const open = document.createElement('button'); open.type = 'button'; open.textContent = 'ফলাফল ও বিশ্লেষণ দেখো';
    open.onclick = safe(() => SUP.resultView(sitting.sitting_id));
    $('result').querySelector('.result-hero').append(open);
    Portal.reveal($('result'));
    $('result').scrollIntoView({behavior: Portal.reduced() ? 'auto' : 'smooth', block: 'start'});
  }
  $('sittingForm').onsubmit = safe(() => submit());
  $('backFromSitting').onclick = safe(() => go('exams'));

  // ------------------------------------------------------------ My Report
  function topicSentence(r) {
    const parts = [`${bn(r.evidence_count)}টির মধ্যে ${bn(r.incorrect)}টি প্রশ্নে ভুল`];
    if (r.unanswered) parts.push(`${bn(r.unanswered)}টি unanswered`);
    return parts.join(', ') + '।';
  }
  async function reportBody(compact = false) {
    const rep = await campusApi('/my-report');
    const wrap = document.createElement('div');
    if (!rep.students.length) { wrap.innerHTML = '<p class="empty">পরীক্ষা জমা দেওয়ার পর এখানে topic ও প্রশ্নের ধরন অনুযায়ী report দেখাবে।</p>'; return wrap; }
    const total = rep.students.reduce((a, r) => a + r.evidence_count, 0), right = rep.students.reduce((a, r) => a + r.correct, 0);
    if (!compact) wrap.innerHTML = `<div class="grid" style="margin-bottom:14px"><div class="card"><div class="stat">${bn(right)} / ${bn(total)}<small>সব পরীক্ষায় সঠিক</small></div></div>
      <div class="card"><div class="stat">${bn(rep.mistakes.filter(m => m.outcome === 'incorrect').length)}<small>ভুল প্রশ্ন</small></div></div>
      <div class="card"><div class="stat">${bn(rep.students.filter(r => r.signal === 'needs_support').length)}<small>বেশি সাহায্য দরকার এমন topic</small></div></div></div>`;
    const rows = [...rep.students].sort((a, b) => a.accuracy - b.accuracy);
    for (const r of rows) {
      const d = document.createElement('details'); d.className = 'card expand topic-card ' + r.signal; d.style.marginBottom = '10px';
      d.innerHTML = `<summary><div class="row between"><strong style="font-size:17px">${esc(r.topic)}</strong>${badge(r.signal)}</div>
        <p class="tight">${topicSentence(r)}</p>${r.signal !== 'on_track' ? `<p class="tight"><strong>${r.signal === 'needs_support' ? 'বেশি সাহায্য দরকার' : 'নজর রাখো'}—${esc(r.question_type)}</strong></p>` : ''}</summary>
        <div class="body"><div class="meter" style="margin:10px 0"><span style="width:${r.accuracy}%"></span></div>
        <p class="tight">${esc(SUBJECT[r.subject] || r.subject)} · সঠিক ${bn(r.correct)} · ভুল ${bn(r.incorrect)} · উত্তর দেওয়া হয়নি ${bn(r.unanswered)} · ${bn(r.accuracy)}%</p>
        ${r.support.status !== 'open' || r.support.student_message ? `<p class="tight">Teacher support: ${badge(r.support.status)} ${r.support.scheduled_at ? esc(when(r.support.scheduled_at)) : ''} ${r.support.student_message ? '— “' + esc(r.support.student_message) + '”' : ''}</p>` : ''}
        ${r.evidence_count < 3 ? '<p class="tight muted">৩টির কম প্রশ্ন: এটি প্রাথমিক সংকেত, চূড়ান্ত মূল্যায়ন নয়।</p>' : ''}</div>`;
      wrap.append(d);
    }
    if (!compact) {
      const h = document.createElement('h2'); h.textContent = 'ভুল ও উত্তর না দেওয়া প্রশ্ন'; h.style.marginTop = '20px'; wrap.append(h);
      wrap.append(await creditLine());
      for (const m of rep.mistakes) wrap.append(mistakeCard(m));
      if (!rep.mistakes.length) { const p = document.createElement('p'); p.className = 'empty'; p.textContent = 'সব উত্তর সঠিক!'; wrap.append(p); }
    }
    return wrap;
  }
  async function creditLine() {
    const c = await api('/campus/help-credits');
    const p = document.createElement('div'); p.className = 'card credit-line'; p.style.marginBottom = '12px';
    p.innerHTML = c.paid ? '<p class="tight"><strong>Personal plan active</strong>: সব প্রশ্নের ব্যাখ্যা খোলা।</p>'
      : `<div class="row between"><strong>ফ্রি ব্যাখ্যা বাকি: ${bn(c.remaining)} / ${bn(c.free_total)}</strong><span class="muted" style="font-size:.875rem">${c.reset === 'lifetime' ? 'Account-এর মোট' : c.reset === 'monthly' ? 'প্রতি মাসে নতুন' : 'প্রতিদিন নতুন'}</span></div>
         <div class="meter" style="margin-top:8px"><span style="width:${c.free_total ? c.remaining / c.free_total * 100 : 0}%"></span></div>
         <p class="tight" style="font-size:.875rem;margin-top:6px">একই প্রশ্ন আবার দেখা বা তার follow-up করলে নতুন credit কাটবে না।</p>`;
    return p;
  }
  function mistakeCard(m) {
    const card = document.createElement('div'); card.className = 'card'; card.style.marginBottom = '10px';
    card.innerHTML = `<div class="row between"><span class="muted" style="font-size:.875rem">${esc(m.exam)} · ${esc(m.topic)}</span>${badge(m.outcome === 'incorrect' ? 'needs_support' : 'early_signal', STATUS[m.outcome])}</div>
      <p style="color:var(--ink);margin:6px 0">${esc(m.text)}</p>`;
    const b = document.createElement('button'); b.className = 'small'; b.type = 'button';
    b.textContent = m.explain_ready ? 'বুঝিয়ে দাও' : 'পরীক্ষার সময় শেষ হলে খুলবে';
    b.disabled = !m.explain_ready;
    const area = document.createElement('div');
    b.onclick = safe(() => explain(m, area, b));
    card.append(b, area);
    return card;
  }
  async function recoveryFor(sid, fresh = false) {
    if (fresh || !recoveryCache[sid]) recoveryCache[sid] = await api('/campus/sittings/' + sid + '/recovery');
    return recoveryCache[sid];
  }
  async function explain(m, area, button) {
    const rec = await recoveryFor(m.sitting_id);
    const item = rec.items.find(i => i.index === m.index);
    if (item.unlocked) { button.hidden = true; return showExplain(item, area); }
    area.replaceChildren();
    const box = document.createElement('div'); box.className = 'explain';
    if (!rec.remaining) {
      box.innerHTML = `<strong>ফ্রি ${bn(rec.free_total)}টি প্রশ্নের ব্যাখ্যা ব্যবহার হয়ে গেছে।</strong><p>নতুন প্রশ্নের বিস্তারিত ব্যাখ্যার জন্য Bondhu personal plan নাও। নিজের ফলাফল, ভুলের report, attendance ও শিক্ষকের consultation সবসময় ফ্রি।</p>
        <a class="btn" href="/">Subscription দেখো</a>`;
    } else {
      box.innerHTML = `<p class="tight">এটি নতুন প্রশ্ন। খুললে <strong>১টি ফ্রি credit</strong> লাগবে। এখন বাকি আছে <strong>${bn(rec.remaining)}টি</strong>।</p>`;
      const yes = document.createElement('button'); yes.textContent = 'হ্যাঁ, বুঝিয়ে দাও'; yes.className = 'small';
      const no = document.createElement('button'); no.textContent = 'এখন না'; no.className = 'ghost small'; no.type = 'button';
      yes.onclick = safe(async () => {
        yes.disabled = true;
        const opened = await api('/campus/sittings/' + m.sitting_id + '/recovery/' + m.index, 'POST');
        await recoveryFor(m.sitting_id, true);
        Object.keys(recoveryCache).forEach(k => { if (Number(k) !== m.sitting_id) delete recoveryCache[k]; });
        button.hidden = true; showExplain(opened, area);
        for (const old of document.querySelectorAll('.credit-line')) old.replaceWith(await creditLine());
        toast(`ব্যাখ্যা খোলা হয়েছে। ফ্রি বাকি ${bn(opened.remaining)}টি।`);
      });
      no.onclick = () => area.replaceChildren();
      box.append(yes, no);
    }
    area.append(box);
  }
  function showExplain(item, area) {
    area.replaceChildren();
    const box = document.createElement('div'); box.className = 'explain';
    box.innerHTML = `<p class="tight"><strong>সঠিক উত্তর:</strong> ${esc(item.answer)}</p>
      <h3 style="margin-top:10px">মূল ধারণা</h3><p>${esc(item.concept || 'শিক্ষক এখনো concept ব্যাখ্যা যোগ করেননি।')}</p>
      ${item.steps?.length ? '<h3>ধাপে ধাপে সমাধান</h3><ol class="guided-steps"></ol>' : ''}`;
    if (item.steps?.length) {
      let shown = 0;
      const next = document.createElement('button');
      next.type = 'button';
      next.className = 'ghost small';
      next.textContent = 'প্রথম ধাপ দেখাও';
      next.onclick = () => {
        const step = document.createElement('li');
        step.textContent = item.steps[shown++];
        box.querySelector('.guided-steps').append(step);
        next.textContent = shown === item.steps.length ? 'সব ধাপ দেখানো হয়েছে' : 'পরের ধাপ দেখাও';
        next.disabled = shown === item.steps.length;
      };
      box.append(next);
    }
    const links = document.createElement('div'); links.className = 'row';
    if (item.video_id) { const a = document.createElement('a'); a.className = 'btn ghost small'; a.href = 'https://www.youtube.com/watch?v=' + encodeURIComponent(item.video_id) + '&t=' + item.video_start + 's'; a.target = '_blank'; a.rel = 'noopener'; a.textContent = '▶ মিলিয়ে বাছাই করা ভিডিও'; links.append(a); }
    else { const p = document.createElement('span'); p.className = 'muted'; p.style.fontSize = '13px'; p.textContent = 'এই ধরনের প্রশ্নের জন্য যাচাই করা ভিডিও এখনো নেই।'; links.append(p); }
    if (item.simulation_id) { const a = document.createElement('a'); a.className = 'btn ghost small'; a.href = 'sims.html?sim=' + encodeURIComponent(item.simulation_id); a.target = '_blank'; a.rel = 'noopener'; a.textContent = '🔬 Simulation খোলো'; links.append(a); }
    const ai = document.createElement('button'); ai.className = 'ghost small'; ai.type = 'button'; ai.textContent = 'Bondhu AI-কে আরও জিজ্ঞেস করো';
    ai.onclick = safe(async () => {
      ai.disabled = true;
      try {
        const answer = await api('/ask', 'POST', {text: ('Explain the concept for ' + item.topic + '; question type ' + item.question_type + '. ' + item.question).slice(0, 1000)});
        const pre = document.createElement('div'); pre.style.whiteSpace = 'pre-wrap'; pre.style.marginTop = '10px';
        pre.textContent = typeof answer.answer === 'string' ? answer.answer : JSON.stringify(answer, null, 2); box.append(pre);
      } finally { ai.disabled = false; }
    });
    links.append(ai);
    box.append(links);
    area.append(box);
  }
  async function renderReport(box) {
    if (window.BondhuProgress) box.append(window.BondhuProgress.panel({user: () => mine.user.id ?? mine.user.phone}));
    box.append(mockHistory(), practiceCard());
    if (!current) return;
    const p = document.createElement('p'); p.textContent = `${current.name} · ${current.classroom}। শুধু তুমি ও তোমার শিক্ষক এই report দেখতে পান।`;
    box.append(p, await SUP.historyPanel(), await reportBody());
  }

  // ------------------------------------------------------------ Learn
  async function renderLearn(box) {
    const items = [['🤖', 'AI help', 'প্রশ্ন লেখো বা ছবি দাও, Bondhu ধাপে ধাপে বোঝাবে।', '/#chat'],
      ['💡', 'Concept', 'NCTB বই অনুযায়ী অধ্যায়ের মূল ধারণা।', '/#chat'],
      ['▶', 'Video', 'প্রতিটি প্রশ্নের ধরনের জন্য বাছাই করা ভিডিও।', '/lessons.html'],
      ['🔬', 'Simulation', 'উচ্চতা ও কোণ, Ohm-এর সূত্র, গতি আর আরও অনেক কিছু হাতে-কলমে।', 'sims.html'],
      ['✍', 'Practice', 'দুর্বল অধ্যায়ে নতুন সংখ্যার প্রশ্নে অনুশীলন।', '/questions?mode=student'],
      ['📝', 'নিজের অনুশীলন', 'মক পরীক্ষা, নিজে প্রশ্ন তৈরি, বোর্ড ও কলেজের প্রশ্নপত্র। লগইন বা কোড ছাড়াই সবার জন্য।', '/practice'],
      ['📚', 'প্রশ্ন ব্যাংক', 'প্রতিটি অধ্যায়ে রেডিমেড ৩০ MCQ + ৫ সৃজনশীল প্রশ্ন, আর নিজে প্রশ্ন বানিয়ে অনুশীলন।', 'questions.html?mode=student']];
    box.innerHTML = `<p>এগুলো সবার জন্য খোলা, প্রতিষ্ঠানে যোগ দেওয়ার আগেও।</p><div class="grid">${items.map(([i, t, d, h]) => `<a class="card" href="${h}" style="text-decoration:none"><div style="font-size:26px">${i}</div><h3>${t}</h3><p class="tight">${d}</p></a>`).join('')}</div>`;
    const c = await creditLine(); c.style.marginTop = '16px'; box.append(c);
  }

  // ------------------------------------------------------------ Profile
  async function renderProfile(box) {
    mine = await api('/campus/mine');
    const u = mine.user, h = mine.help;
    box.innerHTML = `<div class="panel"><h2>${esc(u.name || 'শিক্ষার্থী')}</h2><p class="tight">মোবাইল: ${esc(bn(u.phone))}</p><div data-student-id></div></div>
      <div class="panel"><h3>ব্যক্তিগত প্ল্যান</h3><p>অনলাইন AI · ${h.ai?.period === 'trial' ? 'একবারের ট্রায়াল' : 'এই মাস'} · অবশিষ্ট ${bn(h.ai?.remaining ?? 0)} / ${bn(h.ai?.limit ?? 0)}। <a href="/#plans">মূল্য দেখো</a></p><p>${h.paid ? 'Bondhu personal plan active।' : 'Free account। নিজের exam result, ভুলের report, attendance ও শিক্ষকের consultation সবসময় ফ্রি।'}</p>
      ${h.paid ? '' : `<p>নতুন প্রশ্নের বিস্তারিত ব্যাখ্যা: <strong>${bn(h.remaining)} / ${bn(h.free_total)} বাকি</strong> (${h.reset === 'lifetime' ? 'account-এর মোট, reset হয় না' : h.reset === 'monthly' ? 'প্রতি মাসে reset' : 'প্রতিদিন reset'})।</p><a class="btn ghost" href="/">Plan দেখো</a>`}</div>
      <div class="panel"><h3>Enrollment status</h3>${studentRows().length ? studentRows().map(i => `<div class="row between" style="padding:8px 0;border-bottom:1px solid var(--line)"><span><strong>${esc(i.name)}</strong><br><span class="muted">${esc(i.classroom)} · Roll ${esc(bn(i.roll))}</span></span>${badge(i.status)}</div>`).join('') : '<p>এখনো কোনো প্রতিষ্ঠানে যোগ দাওনি।</p>'}</div>`;
    Portal.identity(box.querySelector('[data-student-id]'), u.handle, 'তোমার বন্ধু শিক্ষার্থী ইউনিক আইডি', value => { u.handle = value; syncPortalBanner(); });
    const out = document.createElement('button'); out.className = 'danger'; out.textContent = 'Sign out'; out.onclick = Portal.signOut;
    box.append(out);
  }

  // ------------------------------------------------------------ start
  buildNav();
  async function boot() {
    if (new URLSearchParams(location.search).get('next')==='home' && !location.hash) {
      location.replace('/#home');
      return;
    }
    try { await load(); }
    catch (error) {
      if (error.status !== 401) {
        $('app').hidden = false;
        document.querySelectorAll('[data-view]').forEach(s => s.hidden = s.id !== 'v-home');
        $('v-home').replaceChildren(Portal.errorState(error, boot));
        return;
      }
      Portal.authForm(boot, 'আবার সাইন ইন করো', DEMO);
      return;
    }
    Support.bell(n => SUP.onNotification(n));
    const mock = location.hash === '#mock';
    await go(mock ? 'exams' : location.hash === '#teachers' ? 'teachers' : 'home');
    if (mock) {
      history.replaceState(null, '', location.pathname + location.search);
      $('v-exams').querySelector('button').click();
    }
  }
  (async () => {
    const uid = new URLSearchParams(location.search).get('demo_uid');
    if (uid) {
      try {
        const res = await api('/api/demo/token', 'POST', {user_id: Number(uid)});
        Portal.setToken(res.token, true);
        history.replaceState(null, '', location.pathname + location.hash);
      } catch (e) { toast(e.message, true); }
    }
    if (Portal.token()) safe(boot)(); else Portal.authForm(boot, 'শিক্ষার্থী হিসেবে লগইন', DEMO);
  })();
})();
