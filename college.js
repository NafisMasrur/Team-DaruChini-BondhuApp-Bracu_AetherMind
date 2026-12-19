/* /college: institution authority and teacher portal. Teachers see only their assigned sections; the API enforces this. */
(() => {
  'use strict';
  const {$, esc, bn, api, toast, safe, when, day, badge, SUBJECT, KIND, STATUS, today, fromLocalInput, toLocalInput, icon, avatar, ring, masteryTone} = Portal;
  // seeded local demo accounts (demo organization "X School", demo data kept for Demo Day)
  const DEMO = [{label: 'Teacher (Demo)', phone: '01700000002', pin: '2222'}, {label: 'School Admin (Demo)', phone: '01700000001', pin: '1111'}];
  const VIEWS = [['overview', 'সারসংক্ষেপ'], ['inbox', 'সাহায্যের অনুরোধ'], ['academic', 'দুর্বলতা বিশ্লেষণ'], ['sections', 'ক্লাস ও সেকশন'], ['students', 'শিক্ষার্থী'], ['attendance', 'উপস্থিতি'],
    ['exams', 'পরীক্ষা'], ['marking', 'সৃজনশীল মূল্যায়ন'], ['reports', 'শেখার রিপোর্ট'], ['consultations', 'পরামর্শ ও পুনঃমূল্যায়ন'], ['settings', 'সেটিংস', true]];
  const NAV_ICON = {
    overview: '<path d="M4 10.5 12 4l8 6.5v9a1 1 0 0 1-1 1H5a1 1 0 0 1-1-1v-9Z"/>',
    inbox: '<path d="M3 13h5l1.5 3h5L16 13h5M5 5h14l2 8v6H3v-6l2-8Z"/>',
    academic: '<rect x="3" y="3" width="5" height="5" rx="1"/><rect x="10" y="3" width="5" height="5" rx="1"/><rect x="17" y="3" width="4" height="5" rx="1"/><rect x="3" y="10" width="5" height="5" rx="1"/><rect x="10" y="10" width="5" height="5" rx="1"/><rect x="3" y="17" width="5" height="4" rx="1"/>',
    marking: '<path d="M4 20h4L19 9l-4-4L4 16v4ZM14 6l4 4"/>',
    sections: '<rect x="3" y="4" width="7" height="7" rx="1.5"/><rect x="14" y="4" width="7" height="7" rx="1.5"/><rect x="3" y="14" width="7" height="7" rx="1.5"/><rect x="14" y="14" width="7" height="7" rx="1.5"/>',
    students: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.8c1.8.7 3 2.4 3.5 5.2"/>',
    attendance: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M9 15.5l2 2 4-4"/>',
    exams: '<path d="M7 3h10v18H7zM10 8h4M10 12h4M10 16h2"/>',
    reports: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    consultations: '<path d="M5 17.5v-10A2.5 2.5 0 0 1 7.5 5h9A2.5 2.5 0 0 1 19 7.5v7a2.5 2.5 0 0 1-2.5 2.5H9l-4 2.5Z"/>',
    settings: '<circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1Z"/>'};
  // The sidebar lists eight places; screens that belong together open as sub-tabs of one place.
  // Story order: what the school sees first (gaps, then who asked for help), then exams, then day-to-day admin.
  const GROUPS = [['overview', 'সারসংক্ষেপ', ['overview']], ['academic', 'একাডেমিক বিশ্লেষণ', ['academic', 'reports']], ['inbox', 'শিক্ষার্থী সহায়তা', ['inbox', 'consultations']],
    ['exams', 'পরীক্ষা', ['exams', 'marking']], ['students', 'শিক্ষার্থী ও শিক্ষক', ['students']], ['sections', 'ক্লাস ও সেকশন', ['sections']],
    ['attendance', 'উপস্থিতি', ['attendance']], ['settings', 'প্রশাসন', ['settings'], true]];
  const groupOf = name => GROUPS.find(g => g[2].includes(name)) || GROUPS[0];
  let navCounts = {};
  let list = [], current = null, meUser = null, view = VIEWS.some(v => v[0] === location.hash.slice(1)) ? location.hash.slice(1) : 'overview', sections = [];
  const C = path => '/campus/' + current.id + path;
  const isAdmin = () => current?.role === 'admin';
  const el = (tag, attrs = {}, html = '') => { const n = document.createElement(tag); Object.assign(n, attrs); if (html) n.innerHTML = html; return n; };
  const button = (text, fn, cls = '') => { const b = el('button', {type: 'button', className: cls, textContent: text}); b.onclick = safe(fn); return b; };
  const sectionOptions = (sel, withAll = true) => { sel.replaceChildren(...(withAll ? [new Option('সব section', '')] : []), ...sections.map(s => new Option(s.label, s.id))); return sel; };

  // ------------------------------------------------------------ shell
  async function load() {
    const mine = await api('/campus/mine');
    meUser = mine.user || null;
    list = mine.institutions.filter(i => i.role === 'admin' || i.role === 'teacher');
    if (!list.length) return showSetup(true);
    $('setup').hidden = true; $('app').hidden = false;
    const saved = Number(localStorage.getItem('bondhu_college_campus'));
    current = list.find(i => i.id === saved) || list[0];
    $('switcher').replaceChildren(...list.map(i => new Option(i.name + ' · ' + (i.role === 'admin' ? 'School Admin' : 'Teacher'), i.id)));
    $('switcher').value = current.id;
    $('switcherBox').hidden = list.length < 2;
    navCounts = {inbox: await EXT.openCount()};
    buildNav();
    Support.bell(n => EXT.onNotification(n));
    await go(view);
  }
  function buildNav(pending) {
    $('sideNav').replaceChildren(...GROUPS.filter(g => !g[3] || isAdmin()).map(([k, n]) => {
      const b = el('button', {type: 'button', className: 'nav-item'}, `<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true">${NAV_ICON[k] || ''}</svg><span>${esc(n)}</span>${k === 'students' && pending ? `<span class="count">${bn(pending)}</span>` : ''}${navCounts[k] ? `<span class="count">${bn(navCounts[k])}</span>` : ''}`);
      b.dataset.go = k; b.onclick = safe(() => go(k, {push: true}));
      if (k === groupOf(view)[0]) b.setAttribute('aria-current', 'page');
      return b;
    }));
    $('roleLine').textContent = (isAdmin() ? 'School Admin' : 'Teacher (assigned sections)') + ' · ' + current.name + (meUser?.handle ? ' · ' + meUser.handle : '');
    Portal.portalBanner(isAdmin() ? 'admin' : 'teacher', {
      name: current.name,
      handle: meUser?.handle || '',
      context: meUser?.name || (isAdmin() ? 'প্রতিষ্ঠানের ড্যাশবোর্ড' : 'নির্ধারিত সেকশন'),
    });
  }
  function makeIdentityCard() {
    if (!meUser?.handle) return null;
    const card = el('div', {style: 'margin-bottom:14px'});
    Portal.identity(
      card,
      meUser.handle,
      isAdmin() ? 'আপনার স্কুল অ্যাডমিন ইউনিক আইডি' : 'আপনার বন্ধু শিক্ষক ইউনিক আইডি',
      value => {
        meUser.handle = value;
        buildNav();
      },
      false
    );
    return card;
  }
  async function go(name, {push = false} = {}) {
    if (name === 'settings' && !isAdmin()) name = 'overview';
    view = name;
    const group = groupOf(name);
    document.querySelectorAll('#sideNav [data-go]').forEach(b => b.dataset.go === group[0] ? b.setAttribute('aria-current', 'page') : b.removeAttribute('aria-current'));
    let sub = $('subNav');
    if (!sub) { sub = el('div', {id: 'subNav', className: 'subtabs ux-subnav'}); sub.setAttribute('role', 'tablist'); $('view').before(sub); }
    sub.hidden = group[2].length < 2;
    sub.replaceChildren(...group[2].map(k => { const b = el('button', {type: 'button', textContent: VIEWS.find(v => v[0] === k)[1]}); b.setAttribute('role', 'tab'); b.setAttribute('aria-selected', String(k === name)); b.onclick = safe(() => go(k, {push: true})); return b; }));
    document.querySelector('#sideNav [aria-current=page]')?.scrollIntoView?.({inline: 'center', block: 'nearest', behavior: Portal.reduced() ? 'auto' : 'smooth'});
    const title = $('pageTitle');
    title.textContent = group[1];
    title.style.animation = 'none'; void title.offsetWidth; title.style.animation = '';
    // each place is a history entry, so the phone's Back button returns to the previous place
    if (location.hash.slice(1) !== name) history[push ? 'pushState' : 'replaceState'](null, '', '#' + name);
    const box = $('view');
    const ticket = ++renderTicket;
    box.className = '';
    box.replaceChildren(Portal.skeleton(['students', 'reports', 'consultations', 'settings', 'attendance', 'inbox', 'marking'].includes(name) ? 'list' : 'cards'));
    const out = document.createElement('div');
    try {
      sections = await api(C('/sections'));
      await RENDER[name](out);
    } catch (e) {
      if (ticket !== renderTicket) return;
      if (e.session) throw e;
      box.replaceChildren(Portal.errorState(e, () => go(name)));
      return;
    }
    if (ticket !== renderTicket) return;   // the user already moved to another page
    box.replaceChildren(...out.childNodes);
    box.className = 'view-enter';
    Portal.reveal(box);
  }
  let renderTicket = 0;
  addEventListener('popstate', () => { const h = location.hash.slice(1); if (current && VIEWS.some(v => v[0] === h) && h !== view) go(h); });
  $('switcher').onchange = safe(async () => {
    current = list.find(i => i.id === Number($('switcher').value));
    localStorage.setItem('bondhu_college_campus', current.id);
    EXT.resetFilters();
    buildNav(); await go(view);
  });
  $('signOut').onclick = e => { e.preventDefault(); Portal.signOut(); };
  $('newInst').onclick = () => showSetup(false);

  function showSetup(first) {
    $('app').hidden = !first ? false : true;
    const box = $('setup');
    box.hidden = false;
    box.innerHTML = `<div class="panel auth"><h1>${first ? 'প্রতিষ্ঠান তৈরি করো' : 'নতুন প্রতিষ্ঠান'}</h1>
      <p>${first ? 'এই account কোনো প্রতিষ্ঠানের admin বা teacher নয়। নতুন প্রতিষ্ঠান তৈরি করো, অথবা আপনার admin-কে বলুন এই নম্বরটি staff হিসেবে যোগ করতে।' : ''}</p>
      <form id="createForm"><label>স্কুল / কলেজ / কোচিংয়ের নাম<input name="name" required minlength="2" maxlength="120"></label>
      <label>ধরন<select name="kind"><option value="school">স্কুল</option><option value="college">কলেজ</option><option value="coaching">কোচিং</option></select></label>
      <p class="muted" style="font-size:.875rem">৭ দিনের local pilot। কোনো payment নেওয়া হয় না।</p>
      <div class="row"><button>তৈরি করো</button>${first ? '' : '<button type="button" class="ghost" id="cancelSetup">বাতিল</button>'}</div></form></div>`;
    if (!first) { $('app').hidden = true; $('cancelSetup').onclick = () => { box.hidden = true; $('app').hidden = false; }; }
    $('createForm').onsubmit = safe(async e => {
      const f = new FormData(e.target);
      const r = await api('/campus', 'POST', {name: f.get('name'), kind: f.get('kind')});
      localStorage.setItem('bondhu_college_campus', r.id);
      view = 'sections';
      toast('প্রতিষ্ঠান তৈরি হয়েছে। এখন class ও section যোগ করুন।');
      await load();
    });
  }

  // ------------------------------------------------------------ views
  const RENDER = {};

  // Institution overview: which topic needs help, in which section, and who. One data model (section-summary.js)
  // feeds a phone list (default below 768px) and the desktop table (optional on phones). Every learner stays reachable.
  const heatState = {klass: '', section: '', view: sessionStorage.getItem('bondhu_heat_view') || '', campus: null};
  function sectionHeatmap(acad, available) {
    const SS = window.SectionSummary;
    if (heatState.campus !== current.id) Object.assign(heatState, {klass: '', section: '', campus: current.id});   // a new campus never inherits old filters
    const subj = t => SUBJECT[t.subject] || t.subject;
    const narrow = () => matchMedia('(max-width: 767px)').matches;
    const view = () => heatState.view || (narrow() ? 'list' : 'table');
    const panel = el('section', {className: 'panel section-heat', ariaLabelledby: 'heatTitle'});
    panel.setAttribute('aria-labelledby', 'heatTitle');
    panel.innerHTML = `<div class="sh-head"><h2 id="heatTitle" class="tight">কোন টপিকে সাহায্য দরকার?</h2>
        <div class="sh-filters"><label>ক্লাস<select name="heatClass"></select></label><label>সেকশন<select name="heatSection"></select></label></div>
        <div class="sh-view" role="group" aria-label="দেখার ধরন"><button type="button" class="ghost small" data-view="list">তালিকা</button><button type="button" class="ghost small" data-view="table">টেবিল</button></div>
      </div>`;
    const [klass, section] = panel.querySelectorAll('select');
    const body = el('div', {className: 'sh-body'});
    body.setAttribute('aria-live', 'polite');
    panel.append(body);
    const classes = [...new Set(available.map(s => s.klass))].sort((a, b) => a.localeCompare(b, 'bn', {numeric: true}));
    klass.add(new Option('সব ক্লাস', ''));
    classes.forEach(k => klass.add(new Option('Class ' + bn(k), k)));
    if (!classes.includes(heatState.klass)) heatState.klass = '';
    klass.value = heatState.klass;
    const fillSections = () => {
      const list = available.filter(s => !klass.value || s.klass === klass.value);
      section.replaceChildren(new Option('সব সেকশন', ''), ...list.map(s => new Option(s.label, s.id)));
      // a section from another class is never kept, and none is picked automatically
      if (!list.some(s => String(s.id) === String(heatState.section))) heatState.section = '';
      section.value = heatState.section;
    };
    fillSections();
    const viewButtons = panel.querySelectorAll('[data-view]');
    const markView = () => viewButtons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.view === view())));
    viewButtons.forEach(b => b.onclick = () => { heatState.view = b.dataset.view; sessionStorage.setItem('bondhu_heat_view', b.dataset.view); markView(); draw(); });
    markView();
    let back = null;   // where to return: scroll position and the button that opened a detail
    const remember = opener => { back = {y: scrollY, id: opener?.dataset.ret || ''}; };
    const restore = () => {
      draw();
      if (!back) return;
      scrollTo({top: back.y, behavior: 'instant'});
      const target = back.id && body.querySelector(`[data-ret="${CSS.escape(back.id)}"]`);
      (target || section).focus({preventScroll: true});
      back = null;
    };
    const backButton = label => { const b = button('← ' + label, restore, 'ghost small sh-back'); return b; };
    const stateWord = {intervention: 'সহায়তা দরকার', practice: 'অনুশীলন দরকার', strong: 'ঠিক আছে', insufficient: 'তথ্য কম', none: 'উত্তর নেই'};

    function topicItem(g, t, i) {
      const s = t.stats;
      const li = el('li', {className: 'sum-item sum-' + s.tone});
      const pct = s.assessed ? Math.round(s.need / s.assessed * 100) : 0;
      li.innerHTML = `<p class="sum-meta">${esc(subj(t))} · ${esc(t.chapter)}</p>
        <p class="sum-topic">${esc(t.topic)}</p>
        <p class="sum-count"><strong>${esc(SS.countLine(s))}</strong></p>
        ${s.assessed ? `<div class="sum-bar" role="img" aria-label="${bn(s.assessed)} জন মূল্যায়িতের মধ্যে ${bn(s.need)} জনের সহায়তা দরকার"><span style="width:${pct}%"></span></div>` : ''}`;
      const who = button('কারা আটকে আছে? →', () => { remember(who); showTopic(g, t); }, 'ghost small');
      who.dataset.ret = g.section.id + '|' + t.id;
      who.setAttribute('aria-label', `${g.section.label}, ${t.topic}: কারা আটকে আছে?`);
      li.append(who);
      return li;
    }

    function sectionCard(g) {
      const card = el('article', {className: 'sum-card'});
      const h = `${bn(g.enrolled)} জন শিক্ষার্থী · মূল্যায়িত ${bn(g.assessedAny)} জন${g.missing ? ' · তথ্য বাকি ' + bn(g.missing) + ' জন' : ''}`;
      card.innerHTML = `<h3 class="tight">${esc(g.section.label)}</h3><p class="sum-cover">${h}</p>`;
      if (!g.enrolled) { card.append(el('p', {className: 'muted', textContent: 'এই সেকশনে এখনো কেউ ভর্তি নেই।'})); return card; }
      if (!g.topics.length) card.append(el('p', {className: 'sum-note', textContent: 'এখনো কোনো পরীক্ষার উত্তর নেই, তাই কোনো সিদ্ধান্ত দেওয়া হয়নি।'}));
      else if (!g.lead.length) card.append(el('p', {className: 'sum-note', textContent: g.topics.some(t => t.stats.assessed) ? 'মূল্যায়িত উত্তরে কোনো টপিকে সহায়তা দরকার ধরা পড়েনি।' : 'সিদ্ধান্তের মতো যথেষ্ট উত্তর এখনো নেই।'}));
      else {
        const top = g.lead[0].stats.need, ties = g.topics.filter(t => t.stats.need === top).length;
        if (ties > 1) card.append(el('p', {className: 'sum-note', textContent: `${bn(ties)}টি টপিকে সমান ${bn(top)} জন করে সহায়তা দরকার। ক্রম শুধু তালিকার জন্য, অগ্রাধিকার সমান।`}));
        const ol = el('ol', {className: 'sum-topics'});
        g.lead.forEach((t, i) => ol.append(topicItem(g, t, i)));
        card.append(ol);
        if (g.tiedBeyond) card.append(el('p', {className: 'sum-note', textContent: `আরও ${bn(g.tiedBeyond)}টি টপিকে তৃতীয়টির সমান সংখ্যা। “সব টপিক দেখুন”-এ আছে।`}));
      }
      if (g.topics.length > g.lead.length) {
        const all = el('details', {className: 'sum-all'}, `<summary>সব টপিক দেখুন (${bn(g.topics.length)}টি)</summary>`);
        const ol = el('ol', {className: 'sum-topics'});
        g.topics.forEach((t, i) => ol.append(topicItem(g, t, i)));
        all.append(ol);
        card.append(all);
      }
      const actions = el('div', {className: 'row sum-actions'});
      const allBtn = button('সব শিক্ষার্থী দেখুন →', () => { remember(allBtn); showStudents(g); });
      allBtn.dataset.ret = 'all|' + g.section.id;
      allBtn.setAttribute('aria-label', g.section.label + ': সব শিক্ষার্থী দেখুন');
      actions.append(allBtn, button('বিষয়ভিত্তিক তুলনা ও প্রমাণ', () => EXT.sectionReport(g.section), 'ghost small'));
      card.append(actions);
      return card;
    }

    function table(model) {
      // the matrix: rows are sections, columns are topics; count first, then the assessed denominator
      const topics = [];
      const seen = new Set();
      for (const g of model.groups) for (const t of g.topics) if (!seen.has(t.id)) { seen.add(t.id); topics.push(t); }
      const wrap = el('div', {className: 'ux-heat', tabIndex: 0});
      wrap.dataset.optionalScroll = '';
      wrap.setAttribute('role', 'region'); wrap.setAttribute('aria-label', 'সেকশন ও টপিকের টেবিল, পাশে সরিয়ে দেখুন');
      wrap.innerHTML = `<table><caption class="sr-only">প্রতিটি ঘরে: সহায়তা দরকার / মূল্যায়িত শিক্ষার্থী</caption><thead><tr><th class="name" scope="col">সেকশন</th>${topics.map(t => `<th scope="col">${esc(t.topic)}<small>${esc(subj(t))} · ${esc(t.chapter)}</small></th>`).join('')}</tr></thead><tbody></tbody></table>`;
      const tb = wrap.querySelector('tbody');
      for (const g of model.groups) {
        const tr = el('tr');
        const th = el('th', {className: 'name', scope: 'row'}, `${esc(g.section.label)}<small>${bn(g.enrolled)} জন · মূল্যায়িত ${bn(g.assessedAny)}</small>`);
        const all = button('সব শিক্ষার্থী →', () => { remember(all); showStudents(g); }, 'ghost small');
        all.dataset.ret = 'all|' + g.section.id; all.disabled = !g.enrolled;
        all.setAttribute('aria-label', g.section.label + ': সব শিক্ষার্থী দেখুন');
        th.append(all); tr.append(th);
        for (const t of topics) {
          const mine = g.topics.find(x => x.id === t.id);
          const td = el('td');
          if (!mine) { td.className = 'ux-h-insufficient'; td.innerHTML = '—<small>উত্তর নেই</small>'; tr.append(td); continue; }
          const s = mine.stats;
          td.className = 'ux-h-' + s.tone;
          const shown = s.assessed ? [`${bn(s.need)} / ${bn(s.assessed)}`, stateWord[s.tone]] : ['—', 'তথ্য কম'];
          const b = el('button', {type: 'button', className: 'cellbtn'}, `${shown[0]} <small>${shown[1]}</small>`);
          b.dataset.ret = g.section.id + '|' + t.id;
          b.setAttribute('aria-label', `${shown.join(' ')}: ${g.section.label}, ${t.topic}, ${SS.countLine(s)}`);
          b.onclick = function () { remember(this); showTopic(g, mine); };
          td.append(b); tr.append(td);
        }
        tb.append(tr);
      }
      return wrap;
    }

    function legend() {
      return el('details', {className: 'sh-how'}, `<summary>কীভাবে হিসাব হয়েছে?</summary>
        <p>প্রতিটি টপিকে একজন শিক্ষার্থীর অন্তত ${bn(3)}টি উত্তর থাকলে তবেই সিদ্ধান্ত দেওয়া হয়; এর কম হলে “তথ্য কম”, কোনো উত্তর না থাকলে “উত্তর নেই”। এরা মূল্যায়িতের হিসাবে আসে না।</p>
        <ul class="sh-legend"><li><i class="ux-h-intervention"></i><strong>সহায়তা দরকার</strong>: টপিকে দক্ষতা ${esc(acad.legend?.intervention || '< ৫০%')}</li>
        <li><i class="ux-h-practice"></i><strong>অনুশীলন দরকার</strong>: ${esc(acad.legend?.practice || '৫০–৭৪%')}</li>
        <li><i class="ux-h-strong"></i><strong>ঠিক আছে</strong>: ${esc(acad.legend?.strong || '≥ ৭৫%')}</li>
        <li><i class="ux-h-insufficient"></i><strong>তথ্য কম / উত্তর নেই</strong>: সিদ্ধান্ত নেই, কখনো সবুজ দেখানো হয় না</li></ul>
        <p>টেবিলের ঘরে প্রথম সংখ্যা সহায়তা দরকার এমন শিক্ষার্থী, দ্বিতীয়টি মূল্যায়িত শিক্ষার্থী। সমান সংখ্যার টপিক সমান গুরুত্বের।</p>`);
    }

    function draw() {
      heatState.klass = klass.value; heatState.section = section.value;
      const model = SS.build(acad, available, {klass: klass.value, section: section.value});
      body.replaceChildren();
      if (!model.groups.length) { body.append(el('p', {className: 'empty', textContent: 'দেখানোর মতো সেকশন নেই।'})); return; }
      const best = model.best;
      body.append(el('p', {className: 'sh-best', textContent: best.length
        ? 'সবচেয়ে বেশি সহায়তা দরকার: ' + best.map(t => subj(t) + ' · ' + t.topic).join(' / ') + ` (${bn(best[0].need)} জন${best.length > 1 ? ' করে' : ''}, মূল্যায়িত ${best.length > 1 ? best.map(t => bn(t.assessed)).join(' / ') : bn(best[0].assessed)} জন)`
        : model.anyAssessed ? 'মূল্যায়িত ফলাফলে কোনো টপিকে সহায়তা দরকার ধরা পড়েনি।' : 'সিদ্ধান্তের মতো যথেষ্ট উত্তর এখনো নেই।'}));
      if (view() === 'list') {
        const list = el('div', {className: 'sum-list'});
        model.groups.forEach(g => list.append(sectionCard(g)));
        body.append(list);
      } else body.append(table(model));
      body.append(legend());
    }

    function showTopic(g, t) {
      const B = SS.learners(acad, g, t);
      body.replaceChildren(backButton('সব সেকশনের সারাংশ'));
      const head = el('div', {className: 'sh-detail-head'}, `<p class="sum-meta">${esc(g.section.label)} · ${esc(subj(t))} · ${esc(t.chapter)}</p><h3 class="tight" tabindex="-1">${esc(t.topic)}</h3><p class="sum-count"><strong>${esc(SS.countLine(t.stats))}</strong></p>`);
      body.append(head);
      const groups = [['intervention', 'সহায়তা দরকার'], ['practice', 'অনুশীলন দরকার'], ['strong', 'ঠিক আছে'], ['insufficient', 'তথ্য কম (৩টির কম উত্তর)'], ['none', 'এই টপিকে কোনো উত্তর নেই']];
      const picks = [];
      for (const [k, label] of groups) {
        if (!B[k].length) continue;
        const box = el('section', {className: 'sh-group sh-group-' + k}, `<h4>${label} · ${bn(B[k].length)} জন</h4>`);
        const ul = el('ul', {className: 'sh-people'});
        for (const r of B[k]) {
          const li = el('li');
          const facts = r.cell ? (r.cell.mastery != null && k !== 'insufficient' ? `${bn(r.cell.evidence)}টি উত্তর` : `${bn(r.cell.evidence)}টি উত্তর`) : 'উত্তর নেই';
          const pctBadge = r.cell && r.cell.mastery != null && k !== 'insufficient'
            ? `<span class="pick-pct ${masteryTone(r.cell.mastery)}">${bn(r.cell.mastery)}%</span>` : '';
          const infoHtml = `${avatar(r.name, 'sm')}<span class="sh-info"><span class="sh-name">${esc(r.name)}</span><small>রোল ${bn(r.roll || '—')} · ${facts}</small></span>${pctBadge}`;
          if (k === 'intervention') {
            const l = el('label', {className: 'check'}, `<input type="checkbox" checked>${infoHtml}`);
            picks.push([l.querySelector('input'), r]);
            li.append(l);
          } else li.append(el('div', {className: 'sh-person'}, infoHtml));
          const p = button('প্রোফাইল', () => EXT.profile(r.user_id), 'ghost small');
          p.setAttribute('aria-label', r.name + ': প্রোফাইল দেখুন');
          li.append(p);
          ul.append(li);
        }
        box.append(ul);
        body.append(box);
      }
      if (picks.length) {
        const act = el('div', {className: 'sh-assign'}, '<p class="tight"><strong>বাছাই করা শিক্ষার্থীদের জন্য পরের ধাপ</strong> · তালিকা বদলাতে টিক তুলুন বা দিন</p>');
        const row = el('div', {className: 'row'});
        const chosen = () => { const s = picks.filter(([i]) => i.checked).map(([, r]) => ({id: r.user_id, name: r.name, roll: r.roll})); if (!s.length) throw new Error('অন্তত একজন শিক্ষার্থী বাছুন।'); return s; };
        row.append(button('অনুশীলন দিন', () => EXT.assignForm({students: chosen(), topic: t.topic, subject: t.subject, kind: 'practice'})),
          button('পরামর্শের সময় দিন', () => EXT.scheduleForm({students: chosen(), topic: t.topic, subject: t.subject}), 'ghost'),
          button('পুনঃমূল্যায়ন', () => EXT.assignForm({students: chosen(), topic: t.topic, subject: t.subject, kind: 'reassessment'}), 'ghost'));
        act.append(row);
        body.append(act);
      }
      body.append(backButton('সব সেকশনের সারাংশ'));
      head.querySelector('h3').focus({preventScroll: true});
      panel.scrollIntoView({block: 'start'});
    }

    function showStudents(g) {
      body.replaceChildren(backButton('সব সেকশনের সারাংশ'));
      body.append(el('div', {className: 'sh-detail-head'}, `<h3 class="tight" tabindex="-1">${esc(g.section.label)} · ${bn(g.enrolled)} জন শিক্ষার্থী</h3><p class="sum-cover">মূল্যায়িত ${bn(g.assessedAny)} জন${g.missing ? ' · তথ্য বাকি ' + bn(g.missing) + ' জন' : ''}</p>`));
      const topics = g.topics;
      const H = acad.heatmap;
      const ul = el('ul', {className: 'sh-people sh-roster'});
      for (const r of g.rows) {
        const cells = topics.map(t => [t, H.cells[[r.user_id, t.subject, t.chapter, t.topic].join('|')]]);
        const need = cells.filter(([, c]) => c?.status === 'intervention');
        const li = el('li');
        const summary = `রোল ${bn(r.roll || '—')} · ` + (need.length ? `${bn(need.length)}টি টপিকে সহায়তা দরকার: ${need.slice(0, 3).map(([t]) => t.topic).join(', ')}${need.length > 3 ? ' …' : ''}` : cells.some(([, c]) => c && c.status !== 'insufficient') ? 'কোনো টপিকে সহায়তা দরকার নেই' : 'সিদ্ধান্তের মতো উত্তর নেই');
        li.append(el('div', {className: 'sh-person'}, `${avatar(r.name, 'sm')}<span class="sh-info"><span class="sh-name">${esc(r.name)}</span><small>${esc(summary)}</small></span>`));
        const p = button('প্রোফাইল', () => EXT.profile(r.user_id), 'ghost small');
        p.setAttribute('aria-label', r.name + ': প্রোফাইল দেখুন');
        li.append(p);
        ul.append(li);
      }
      if (!g.rows.length) body.append(el('p', {className: 'empty', textContent: 'এই সেকশনে কেউ ভর্তি নেই।'}));
      body.append(ul, button('পূর্ণ বিশ্লেষণ, টেবিল ও উত্তরের প্রমাণ →', () => EXT.sectionReport(g.section), 'ghost small'), backButton('সব সেকশনের সারাংশ'));
      body.querySelector('h3').focus({preventScroll: true});
      panel.scrollIntoView({block: 'start'});
    }

    klass.onchange = () => { heatState.klass = klass.value; heatState.section = ''; fillSections(); back = null; draw(); };
    section.onchange = () => { heatState.section = section.value; back = null; draw(); };
    draw();
    return panel;
  }

  RENDER.overview = async box => {
    const [o, acad] = await Promise.all([api(C('/overview')), api(C('/academic')).catch(() => null)]);
    buildNav(o.pending);
    const a = o.attendance, k = acad?.kpi || {};
    const expired = o.access_until * 1000 < Date.now(), soon = !expired && o.access_until * 1000 - Date.now() < 2 * 86400e3;
    const pct = (x, n) => n ? Math.round(x / n * 100) : null;
    const attPct = pct(a.present + a.late, a.marked);
    const kpi = (value, label, note, tone = '', ic = 'users') => `<div class="ux-kpi ${tone}"><span class="kpi-ic">${icon(ic, 18)}</span><b>${value}</b><span>${esc(label)}</span>${note ? `<small>${note}</small>` : ''}</div>`;
    box.innerHTML = `<p class="greeting"><strong>${esc(o.name)}</strong> · ${esc(KIND[o.kind] || o.kind)} · ${expired ? '<span class="badge expired">Trial শেষ হয়েছে</span>' : 'Trial শেষ ' + esc(day(o.access_until)) + (soon ? ' <span class="badge pending">শীঘ্রই শেষ</span>' : '')}</p>
      ${expired ? '<p class="empty" style="margin-bottom:14px">Trial শেষ হয়েছে: নতুন পরীক্ষা, attendance ও নতুন enrollment বন্ধ। পুরোনো report দেখা যাবে।</p>' : ''}
      <div data-own-id></div>
      <div class="ux-kpis">
        ${kpi(bn(o.students), 'ভর্তি শিক্ষার্থী', `${bn(o.sections)}টি সেকশন${o.pending ? ` · ${bn(o.pending)} জন অনুমোদনের অপেক্ষায়` : ''}`, '', 'users')}
        ${kpi(attPct == null ? '—' : bn(attPct) + '%', 'আজকের উপস্থিতি', a.marked ? `${bn(a.marked)} জনের হাজিরা নেওয়া হয়েছে` : 'আজ এখনো হাজিরা নেওয়া হয়নি', '', 'calendarCheck')}
        ${kpi(bn(o.upcoming.length), 'চলমান ও আসন্ন পরীক্ষা', o.upcoming.length ? esc(o.upcoming[0].title.replace(/ \(ডেমো\)$/, '')) : 'কোনো পরীক্ষা নির্ধারিত নেই', '', 'file')}
        ${kpi(acad ? bn(k.attention) : '—', 'সহায়তা দরকার এমন শিক্ষার্থী', 'পরীক্ষার উত্তর থেকে শনাক্ত', k.attention ? 'ux-kpi--alert' : '', 'flag')}
        ${kpi(acad ? bn(k.pending_requests) : '—', 'খোলা সাহায্যের অনুরোধ', 'শিক্ষকের উত্তরের অপেক্ষায়', '', 'inbox')}
        ${kpi(acad ? bn(k.completed_consultations) : '—', 'সম্পন্ন ফলো-আপ', acad ? `${bn(k.improved)} জনের দক্ষতা বেড়েছে` : '', k.completed_consultations ? 'ux-kpi--good' : '', 'trend')}
      </div>`;
    const idCard = makeIdentityCard();
    if (idCard) box.querySelector('[data-own-id]')?.replaceWith(idCard);
    box.append(await EXT.smartAlerts());
    if (acad) box.append(sectionHeatmap(acad, sections));
    else box.append(el('p', {className:'empty', textContent:'সেকশনের রিপোর্ট লোড হয়নি। আবার চেষ্টা করুন।'}));
    const next = el('div', {className: 'panel'}, '<h3>আসন্ন পরীক্ষা</h3>' + (o.upcoming.length ? '<ul class="event-list">' + o.upcoming.map(e => `<li><span class="event-ic">${icon('file', 18)}</span><span class="event-main"><strong>${esc(e.title)}</strong><small>${esc(e.classroom)} · ${esc(when(e.opens_at))}</small></span>${badge(e.phase)}</li>`).join('') + '</ul>' : '<p class="empty">কোনো পরীক্ষা নির্ধারিত নেই।</p>'));
    const quick = el('div', {className: 'row'});
    if (o.pending) quick.append(button('Pending enrollment দেখুন', () => go('students')));
    quick.append(button('Attendance নিন', () => go('attendance'), 'ghost'), button('Learning reports', () => go('reports'), 'ghost'));
    if (!sections.length && isAdmin()) quick.prepend(button('প্রথম section তৈরি করুন', () => go('sections')));
    box.append(followUps(acad), next, quick);
  };

  // overview: consultations teachers have booked (the school sees each one as soon as it is scheduled)
  function followUps(acad) {
    const list = acad?.upcoming || [];
    const p = el('section', {className: 'panel'});
    p.innerHTML = `<div class="row between"><h3 class="tight">পরামর্শ ও ফলো-আপ</h3>${list.length ? `<span class="badge">${bn(list.length)}টি পরামর্শ নির্ধারিত</span>` : ''}</div>` +
      (list.length ? '<ul class="event-list">' + list.map(k => `<li><span class="event-ic">${icon('chat', 18)}</span><span class="event-main"><strong>${esc((k.students || []).map(s => s.name).join(', '))}</strong>
        <small>${esc(k.topic || 'পরামর্শ')} · ${esc(k.teacher)} · ${esc(when(k.starts_at))}${k.location ? ' · ' + esc(k.location) : ''}</small></span><span class="badge pending">পরামর্শ নির্ধারিত</span></li>`).join('') + '</ul>'
        : '<p class="empty">এখনো কোনো পরামর্শ নির্ধারিত হয়নি। শিক্ষক পরামর্শ নির্ধারণ করলে এখানে সাথে সাথে দেখা যাবে।</p>');
    if (list.length) p.append(button('সব পরামর্শ দেখুন', () => go('consultations'), 'ghost small'));
    return p;
  }

  RENDER.sections = async box => {
    if (isAdmin()) {
      const form = el('form', {className: 'panel'}, `<h3>নতুন class / section</h3><div class="filters">
        <label>Class<input name="klass" required maxlength="20" placeholder="10"></label>
        <label>Group<select name="group"><option value="Science">Science</option><option value="Business Studies">Business Studies</option><option value="Humanities">Humanities</option><option value="">নেই</option></select></label>
        <label>Section<input name="section" required maxlength="20" placeholder="A"></label>
        <label>Code-এর মেয়াদ (ঐচ্ছিক)<input name="expires" type="datetime-local"></label></div><button>Section ও secret code তৈরি করুন</button>`);
      form.onsubmit = safe(async e => {
        const f = new FormData(e.target);
        await api(C('/sections'), 'POST', {klass: f.get('klass'), group: f.get('group'), section: f.get('section'), code_expires_at: fromLocalInput(f.get('expires'))});
        toast('Section তৈরি হয়েছে। Code শিক্ষার্থীদের দিন।'); await go('sections');
      });
      box.append(form);
    }
    if (!sections.length) { box.append(el('p', {className: 'empty', textContent: isAdmin() ? 'এখনো কোনো section নেই।' : 'আপনাকে এখনো কোনো section assign করা হয়নি।'})); return; }
    const grid = el('div', {className: 'grid'});
    for (const s of sections) {
      const card = el('div', {className: 'card'}, `<div class="row between"><h3 class="tight">${esc(s.label)}</h3>${s.code_state ? badge(s.code_state === 'open' ? 'open-code' : s.code_state, s.code_state === 'open' ? 'Code চালু' : s.code_state === 'disabled' ? 'Code বন্ধ' : 'মেয়াদ শেষ') : ''}</div>
        <p class="tight">${bn(s.active)} জন enrolled${s.pending ? ' · ' + bn(s.pending) + ' জন অপেক্ষায়' : ''}</p>
        <p class="tight">Teacher: ${s.teachers.length ? s.teachers.map(t => esc(t.name) + (t.subject ? ' (' + esc(t.subject) + ')' : '')).join(', ') : '<span class="muted">কেউ নেই</span>'}</p>`);
      if (s.code) {
        const codeRow = el('div', {className: 'row'}, `<span class="code">${esc(s.code)}</span>`);
        codeRow.style.margin = '10px 0';
        codeRow.append(button('Copy', async () => {
          try { await navigator.clipboard.writeText(s.code); }
          catch { const r = document.createRange(); r.selectNodeContents(codeRow.firstChild); getSelection().removeAllRanges(); getSelection().addRange(r); throw new Error('Copy করা যায়নি। Code select করা আছে, Ctrl+C চাপুন।'); }
          codeRow.firstChild.classList.remove('flash'); void codeRow.offsetWidth; codeRow.firstChild.classList.add('flash');
          toast('Code copy হয়েছে।');
        }, 'ghost small'));
        card.append(codeRow);
        card.append(el('p', {className: 'tight muted', textContent: s.code_expires_at ? 'মেয়াদ: ' + when(s.code_expires_at) : 'মেয়াদ নির্ধারিত নেই'}));
        const ctl = el('details', {className: 'expand'}, '<summary style="margin-top:8px">Code ও teacher পরিচালনা</summary>');
        const body = el('div', {className: 'body'});
        const exp = el('input', {type: 'datetime-local', value: toLocalInput(s.code_expires_at)});
        const row = el('div', {className: 'row'});
        row.append(button(s.code_active ? 'Code বন্ধ করুন' : 'Code চালু করুন', async () => { await api(C(`/sections/${s.id}/code`), 'PATCH', {active: !s.code_active}); toast(s.code_active ? 'Code বন্ধ হয়েছে। এই code দিয়ে আর কেউ যোগ দিতে পারবে না।' : 'Code আবার চালু হয়েছে।'); await go('sections'); }, 'ghost small'),
          button('নতুন code তৈরি করুন', async () => { if (!confirm('নতুন code তৈরি করলে পুরোনো code ' + s.code + ' আর কাজ করবে না। চালিয়ে যাবেন?')) return; await api(C(`/sections/${s.id}/code`), 'PATCH', {regenerate: true}); toast('নতুন code তৈরি হয়েছে। পুরোনো code আর কাজ করবে না।'); await go('sections'); }, 'ghost small'));
        const expRow = el('div', {className: 'row'});
        expRow.append(button('মেয়াদ রাখুন', async () => { if (!exp.value) throw new Error('তারিখ ও সময় দিন।'); await api(C(`/sections/${s.id}/code`), 'PATCH', {expires_at: fromLocalInput(exp.value)}); toast('Code-এর মেয়াদ রাখা হয়েছে।'); await go('sections'); }, 'ghost small'),
          button('মেয়াদ তুলে দিন', async () => { await api(C(`/sections/${s.id}/code`), 'PATCH', {clear_expiry: true}); toast('মেয়াদ তুলে দেওয়া হয়েছে।'); await go('sections'); }, 'ghost small'));
        const lab = el('label', {textContent: 'Code-এর মেয়াদ'}); lab.append(exp);
        const tForm = el('form', {}, `<div class="filters"><label>Teacher-এর Bondhu নম্বর<input name="phone" required placeholder="01712345678"></label><label>Subject<input name="subject" maxlength="40" placeholder="গণিত"></label></div><button class="ghost small">Teacher assign করুন</button>`);
        tForm.onsubmit = safe(async e => { const f = new FormData(e.target); await api(C(`/sections/${s.id}/teachers`), 'POST', {phone: f.get('phone'), subject: f.get('subject')}); toast('Teacher assign হয়েছে।'); await go('sections'); });
        const tList = el('div');
        for (const t of s.teachers) { const r = el('div', {className: 'row'}, `<span>${esc(t.name)} ${t.subject ? '· ' + esc(t.subject) : ''}</span>`); r.append(button('সরান', async () => { if (!confirm(t.name + '-কে এই section থেকে সরাবেন?')) return; await api(C(`/sections/${s.id}/teachers/${t.user_id}`), 'DELETE'); toast('Teacher সরানো হয়েছে।'); await go('sections'); }, 'danger small')); tList.append(r); }
        body.append(row, lab, expRow, el('hr'), tList, tForm);
        ctl.append(body); card.append(ctl);
      }
      grid.append(card);
    }
    box.append(grid);
  };

  RENDER.students = async box => {
    let status = isAdmin() ? 'pending' : 'active';
    const tabs = el('div', {className: 'subtabs'});
    const filters = el('div', {className: 'filters'});
    const search = el('input', {type: 'search', placeholder: 'নাম বা রোল খুঁজুন'}); search.setAttribute('aria-label', 'নাম বা রোল খুঁজুন');
    const secSel = sectionOptions(el('select'));
    filters.append(search, secSel);
    const table = el('div', {className: 'table-wrap'});
    const panel = el('div', {className: 'panel'});
    if (isAdmin()) panel.append(tabs);
    panel.append(filters, table);
    box.append(panel);
    let rows = [], acad = null;
    // teachers see the roster as cards with each learner's mastery from the same answers as the academic page
    const cards = !isAdmin();
    if (cards) acad = await api(C('/academic')).catch(() => null);
    const standing = uid => {
      if (!acad) return null;
      const row = acad.heatmap.rows.find(r => r.user_id === uid);
      if (!row) return null;
      const cells = acad.heatmap.topics.map(x => acad.heatmap.cells[[uid, x.subject, x.chapter, x.topic].join('|')]).filter(Boolean);
      const weak = cells.filter(c => c.status === 'intervention').length;
      const st = weak ? 'help' : cells.some(c => c.status === 'practice') ? 'practice' : cells.some(c => c.status === 'strong') ? 'ok' : 'none';
      return {mastery: row.mastery, weak, st, topics: cells.length};
    };
    const ST = {help: ['সাহায্য দরকার', 'bad'], practice: ['অনুশীলন দরকার', 'warn'], ok: ['ঠিক পথে', 'good'], none: ['তথ্য কম', 'none']};
    const drawTabs = () => { tabs.replaceChildren(...[['pending', 'অনুমোদনের অপেক্ষায়'], ['active', 'Enrolled'], ['rejected', 'Rejected']].map(([k, n]) => { const b = button(n, async () => { status = k; await refresh(); }); b.setAttribute('aria-selected', k === status); return b; })); };
    async function refresh() {
      drawTabs();
      rows = await api(C('/students?status=' + status + (secSel.value ? '&section_id=' + secSel.value : '')));
      draw();
    }
    function draw() {
      const q = search.value.trim().toLowerCase();
      const shown = rows.filter(r => !q || (r.name + ' ' + r.roll).toLowerCase().includes(q));
      if (status !== 'pending') shown.sort((a, b) => a.classroom.localeCompare(b.classroom) || a.roll.localeCompare(b.roll, undefined, {numeric: true}));
      if (!shown.length) { table.innerHTML = `<p class="empty">${status === 'pending' ? 'কোনো request অপেক্ষায় নেই।' : 'কেউ নেই।'}</p>`; return; }
      if (cards) {
        const grid = el('ul', {className: 'student-grid'});
        for (const r of shown) {
          const s = standing(r.user_id), [stText, stTone] = ST[s?.st || 'none'];
          const li = el('li');
          const b = el('button', {type: 'button', className: 'student-card'}, `${avatar(r.name, 'lg')}
            <span class="sc-main"><span class="sc-name">${esc(r.name)}</span><span class="sc-meta" title="${esc(r.classroom)}">রোল ${esc(bn(r.roll))} · ${esc(r.classroom.replace(/^Class (\S+)/, (m, n) => 'ক্লাস ' + bn(n)))}</span>
            <span class="sc-bar" aria-hidden="true"><span class="${masteryTone(s?.mastery)}" style="width:${s?.mastery == null ? 0 : Math.max(3, s.mastery)}%"></span></span>
            <span class="sc-foot"><span class="pill ${stTone}">${stText}</span>${s?.weak ? `<span class="sc-weak">${bn(s.weak)}টি দুর্বল টপিক</span>` : ''}</span></span>
            ${ring(s?.mastery ?? null, {size: 52, stroke: 5, tone: masteryTone(s?.mastery), label: 'দক্ষতা ' + (s?.mastery == null ? 'নেই' : s.mastery + '%')})}`);
          b.setAttribute('aria-label', `${r.name}, রোল ${r.roll}, ${stText}${s?.mastery != null ? ', দক্ষতা ' + s.mastery + '%' : ''}। প্রোফাইল খুলুন`);
          b.onclick = safe(() => EXT.profile(r.user_id));
          li.append(b); grid.append(li);
        }
        const count = el('p', {className: 'tight muted sc-count', textContent: `মোট ${bn(shown.length)} জন${q ? ' (খোঁজ অনুযায়ী)' : ''} · কার্ডে চাপ দিলে প্রোফাইল খুলবে`});
        table.replaceChildren(count, grid);
        return;
      }
      const t = el('table', {}, `<thead><tr><th>নাম</th><th>Roll</th><th>Section</th><th>মোবাইল</th><th>${status === 'pending' ? 'Request' : 'Status'}</th>${isAdmin() ? '<th>Action</th>' : ''}</tr></thead>`);
      const tb = el('tbody');
      for (const r of shown) {
        const tr = el('tr', {}, `<td><strong>${esc(r.name)}</strong></td><td>${esc(r.roll)}${r.roll_taken ? '<br><span class="badge needs_support">এই roll আগেই আছে</span>' : ''}</td><td>${esc(r.classroom)}</td><td>${esc(r.phone)}</td><td>${status === 'pending' ? esc(when(r.requested_at)) : badge(r.status)}</td>`);
        if (isAdmin()) {
          const td = el('td'); const act = el('div', {className: 'row'});
          if (r.status === 'pending') {
            act.append(button('Approve', async () => { await api(C(`/students/${r.enrollment_id}/decision`), 'POST', {action: 'approve'}); toast(r.name + ' enrolled।'); await refresh(); }, 'small'),
              el('input', {className: 'reject-note', placeholder: 'Reject-এর কারণ (ঐচ্ছিক)', maxLength: 300}),
              button('Reject', async () => { const note = tr.querySelector('.reject-note').value; await api(C(`/students/${r.enrollment_id}/decision`), 'POST', {action: 'reject', note}); toast('Reject করা হয়েছে।'); await refresh(); }, 'danger small'));
          } else if (r.status === 'active') {
            const move = sectionOptions(el('select'), false); move.value = r.section_id; move.style.minWidth = '160px'; move.setAttribute('aria-label', 'Section transfer');
            const roll = el('input', {value: r.roll, maxLength: 30, size: 6}); roll.setAttribute('aria-label', 'Roll'); roll.style.width = '80px';
            act.append(move, roll, button('Save', async () => { await api(C(`/students/${r.enrollment_id}`), 'PATCH', {section_id: Number(move.value), roll: roll.value}); toast('হালনাগাদ হয়েছে।'); await refresh(); }, 'ghost small'));
          }
          td.append(act); tr.append(td);
        }
        tb.append(tr);
      }
      t.append(tb);
      const count = el('p', {className: 'tight muted', textContent: `মোট ${bn(shown.length)} জন${q ? ' (খোঁজ অনুযায়ী)' : ''}`}); count.style.margin = '0 0 8px';
      table.replaceChildren(count, t);
    }
    search.oninput = draw; secSel.onchange = safe(refresh);
    await refresh();
  };

  // phones: each row of a .stack table becomes a small card; the column name is shown beside each value
  function stackLabels(t) {
    const heads = [...t.querySelectorAll('thead th')].map(th => th.textContent.trim());
    t.querySelectorAll('tbody tr').forEach(tr => [...tr.children].forEach((td, i) => { if (heads[i]) td.dataset.label = heads[i]; }));
  }

  RENDER.attendance = async box => {
    if (!sections.length) { box.append(el('p', {className: 'empty', textContent: 'আগে section তৈরি বা assign করুন।'})); return; }
    const panel = el('div', {className: 'panel'});
    const filters = el('div', {className: 'filters'});
    const secSel = sectionOptions(el('select'), false);
    const date = el('input', {type: 'date', value: today()});
    secSel.setAttribute('aria-label', 'সেকশন'); date.setAttribute('aria-label', 'তারিখ');
    filters.append(secSel, date);
    const reg = el('div', {className: 'table-wrap'});
    const allPresent = button('সবাইকে উপস্থিত করুন (যাদের নেওয়া হয়নি)', async () => {
      const left = rows.filter(r => !r.status);
      if (!left.length) { toast('সবার attendance আগেই নেওয়া হয়েছে।'); return; }
      for (const r of left) await api(C(`/attendance/${date.value}/${r.user_id}`), 'PUT', {status: 'present'});
      toast(`${bn(left.length)} জনকে উপস্থিত করা হয়েছে।`);
      await refresh();
    }, 'ghost small');
    panel.append(el('h3', {textContent: 'Attendance নিন'}), filters, allPresent, reg);
    const rep = el('div', {className: 'panel'}, '<h3>গত ৩০ দিনের report</h3>');
    const repBody = el('div', {className: 'table-wrap'}); rep.append(repBody);
    box.append(panel, rep);
    let rows = [];
    async function refresh() {
      rows = await api(C(`/attendance/${date.value}?section_id=${secSel.value}`));
      if (!rows.length) { reg.innerHTML = '<p class="empty">এই section-এ কোনো enrolled শিক্ষার্থী নেই।</p>'; }
      else {
        const t = el('table', {className: 'stack'}, '<thead><tr><th>Roll</th><th>নাম</th><th>অবস্থা</th></tr></thead>');
        const tb = el('tbody');
        for (const r of rows) {
          const tr = el('tr', {}, `<td>${esc(r.roll)}</td><td>${esc(r.name)}</td>`);
          const td = el('td'); const g = el('div', {className: 'row'});
          for (const s of ['present', 'absent', 'late', 'excused']) {
            const b = button(STATUS[s], async () => { await api(C(`/attendance/${date.value}/${r.user_id}`), 'PUT', {status: s}); r.status = s; [...g.children].forEach(x => x.className = 'small ' + (x === b ? '' : 'ghost')); }, 'small ' + (r.status === s ? '' : 'ghost'));
            b.setAttribute('aria-pressed', r.status === s); g.append(b);
          }
          td.append(g); tr.append(td); tb.append(tr);
        }
        t.append(tb); stackLabels(t); reg.replaceChildren(t);
      }
      const summary = await api(C(`/attendance-report?section_id=${secSel.value}&days=30`));
      repBody.innerHTML = summary.length ? `<table class="stack"><thead><tr><th>Roll</th><th>নাম</th><th>উপস্থিত</th><th>অনুপস্থিত</th><th>দেরি</th><th>ছুটি</th><th>হার</th></tr></thead><tbody>${summary.map(r => `<tr><td>${esc(r.roll)}</td><td>${esc(r.name)}</td><td>${bn(r.present)}</td><td>${bn(r.absent)}</td><td>${bn(r.late)}</td><td>${bn(r.excused)}</td><td>${r.rate === null ? '—' : bn(r.rate) + '%'}</td></tr>`).join('')}</tbody></table>` : '<p class="empty">কোনো তথ্য নেই।</p>';
      const rt = repBody.querySelector('table'); if (rt) stackLabels(rt);
    }
    secSel.onchange = safe(refresh); date.onchange = safe(refresh);
    await refresh();
  };

  RENDER.exams = async box => {
    const exams = await api(C('/exams'));
    const panel = el('div', {className: 'panel'}, '<h3>পরীক্ষা</h3>');
    if (!exams.length) panel.append(el('p', {className: 'empty', textContent: 'এখনো কোনো পরীক্ষা নেই।'}));
    for (const e of exams) {
      const d = el('details', {className: 'card expand'}, `<summary><div class="row between"><span><strong>${esc(e.title)}</strong> · ${esc(e.classroom)}</span>${badge(e.phase)}</div>
        <p class="tight">${bn(e.count)}টি প্রশ্ন · ${bn(e.duration_minutes)} মিনিট · ${esc(when(e.opens_at))} – ${esc(when(e.closes_at))} · ${bn(e.submitted)} জন জমা দিয়েছে</p></summary><div class="body">লোড হচ্ছে…</div>`);
      d.style.marginBottom = '10px';
      d.ontoggle = safe(async () => {
        if (!d.open || d.dataset.loaded) return;
        d.dataset.loaded = '1';
        const r = await api(C(`/exams/${e.id}/results`));
        d.querySelector('.body').innerHTML = r.rows.length ? `<table><thead><tr><th>Roll</th><th>নাম</th><th>নম্বর</th><th>উত্তর দেয়নি</th></tr></thead><tbody>${r.rows.sort((a, b) => a.roll.localeCompare(b.roll, undefined, {numeric: true})).map(x => `<tr><td>${esc(x.roll)}</td><td>${esc(x.name)}</td><td>${x.submitted ? bn(x.score) + ' / ' + bn(r.total) : 'চলছে'}</td><td>${x.submitted ? bn(x.unanswered) : ''}</td></tr>`).join('')}</tbody></table>` : '<p class="muted">কেউ এখনো পরীক্ষা শুরু করেনি।</p>';
        if (e.offline_mcq && e.phase === 'completed') {
          const roster = await api(C('/students?status=active&section_id=' + e.section_id));
          const pending = roster.filter(s => !r.rows.some(x => x.user_id === s.user_id));
          if (!pending.length) return;
          // Paper answers: one letter per question in question order. Online questions may have up to six options,
          // so A-F and ক-চ are accepted; the server still checks each letter against that question's options.
          const paper = el('form', {className: 'paper-entry'}, `<h4>কাগজের খাতা থেকে উত্তর দিন</h4>
            <label>শিক্ষার্থী<select name="student">${pending.map(s => `<option value="${s.user_id}">${esc(s.roll)} · ${esc(s.name)}</option>`).join('')}</select></label>
            <label>প্রশ্নের ক্রমে ${bn(e.count)}টি উত্তর<input name="sheet" placeholder="ক খ - ঘ অথবা A B - D" required autocomplete="off" autocapitalize="characters" spellcheck="false" inputmode="text"></label>
            <p class="tight muted">ক/A = ১ম অপশন, খ/B = ২য়, গ/C = ৩য়, ঘ/D = ৪র্থ। কোনো প্রশ্নে ৫–৬টি অপশন থাকলে ঙ/E ও চ/F লিখুন। উত্তর না থাকলে হাইফেন (-)।</p>
            <div class="paper-review" hidden></div>
            <div class="row"><button type="submit" name="check">যাচাই করুন</button></div>`);
          const review = paper.querySelector('.paper-review');
          const KEYS = {A: 0, B: 1, C: 2, D: 3, E: 4, F: 5, 'ক': 0, 'খ': 1, 'গ': 2, 'ঘ': 3, 'ঙ': 4, 'চ': 5, '-': null, '–': null};
          const LETTER = ['ক', 'খ', 'গ', 'ঘ', 'ঙ', 'চ'];
          let parsed = null;
          paper.sheet.oninput = paper.student.onchange = () => { parsed = null; review.hidden = true; review.replaceChildren(); };
          paper.onsubmit = safe(async ev => {
            ev.preventDefault();
            if (!parsed) {
              const raw = [...paper.sheet.value.toUpperCase().replace(/[\s,।]/g, '')];
              const bad = raw.filter(k => !(k in KEYS));
              if (bad.length) throw new Error(`এই অক্ষর চেনা যায়নি: ${[...new Set(bad)].join(' ')}। শুধু ক–চ, A–F বা - লিখুন।`);
              if (raw.length !== e.count) throw new Error(`${bn(e.count)}টি প্রশ্ন, কিন্তু ${bn(raw.length)}টি উত্তর লেখা হয়েছে। প্রতিটি প্রশ্নের জন্য একটি অক্ষর বা - দিন।`);
              if (raw.every(k => KEYS[k] === null)) throw new Error('অন্তত একটি উত্তর দিন।');
              parsed = raw.map(k => KEYS[k]);
              // review before the irreversible step: every question number with the letter that will be saved
              review.innerHTML = `<p class="tight"><strong>${esc(paper.student.selectedOptions[0].text)}</strong> · জমা দিলে আর বদলানো যাবে না। মিলিয়ে নিন:</p>
                <ol class="paper-grid">${parsed.map((v, i) => `<li><span>${bn(i + 1)}</span><b>${v === null ? '–' : LETTER[v]}</b></li>`).join('')}</ol>`;
              const row = el('div', {className: 'row'});
              row.append(button('ঠিক করুন', () => { parsed = null; review.hidden = true; paper.sheet.focus(); }, 'ghost'));
              const go2 = el('button', {type: 'submit', textContent: 'নিশ্চিত করে জমা দিন'});
              row.append(go2);
              review.append(row);
              review.hidden = false;
              paper.querySelector('[name=check]').hidden = true;
              go2.focus();
              return;
            }
            const answers = {};
            parsed.forEach((v, i) => { if (v !== null) answers[i] = v; });
            try {
              const result = await api(C(`/exams/${e.id}/offline/${paper.student.value}`), 'POST', {answers});
              toast(paper.student.selectedOptions[0].text + ' · নম্বর ' + bn(result.score) + ' / ' + bn(e.count));
              await go('exams');
            } catch (err) {
              parsed = null; review.hidden = true; paper.querySelector('[name=check]').hidden = false;
              if (/আগে থেকেই আছে|409/.test(err.message)) throw new Error('এই শিক্ষার্থীর উত্তর আগেই জমা আছে। দুবার জমা হয়নি।');
              if (/option|answer numbers/i.test(err.message)) throw new Error('কোনো প্রশ্নে এতগুলো অপশন নেই। খাতার অক্ষরগুলো প্রশ্নপত্রের সাথে মিলিয়ে আবার যাচাই করুন।');
              throw err;
            }
          });
          d.querySelector('.body').append(paper);
        }
      });
      panel.append(d);
    }
    const qb = el('div', {className: 'panel'}, `<div class="row between"><div><h3 class="tight">📚 অধ্যায়ভিত্তিক প্রশ্ন ব্যাংক</h3>
      <p class="tight">গণিত, পদার্থবিজ্ঞান ও রসায়নের প্রতিটি অধ্যায়ে রেডিমেড ৩০ MCQ + ৫ সৃজনশীল প্রশ্ন, আর নিজের মতো প্রশ্ন তৈরি। প্রশ্নপত্র প্রিন্ট করুন বা MCQ সরাসরি পরীক্ষায় নিন।</p></div>
      <a class="btn" href="questions.html?mode=teacher">প্রশ্ন তৈরি করুন</a></div>`);
    box.append(qb, panel, examBuilder());
  };

  function examBuilder() {
    const wrap = el('details', {className: 'panel expand'}, '<summary><h3 class="tight">+ নতুন পরীক্ষা তৈরি করুন</h3></summary>');
    if (!sections.length) { wrap.append(el('p', {textContent: 'আগে section দরকার।'})); return wrap; }
    const form = el('form', {className: 'body'}, `<p>MCQ · প্রতিটি প্রশ্নে topic ও প্রশ্নের ধরন দিন, যাতে report-এ কোন জায়গায় সাহায্য দরকার বোঝা যায়। শিক্ষকের তৈরি প্রশ্ন board প্রশ্ন হিসেবে দেখানো হয় না।</p>
      <div class="filters"><label>শিরোনাম<input name="title" required minlength="2" maxlength="120"></label><label>Section<select name="section"></select></label>
      <label>সময় (মিনিট)<input name="duration" type="number" min="1" max="240" value="20" required></label>
      <label>খুলবে<input name="opens" type="datetime-local" required></label><label>বন্ধ হবে<input name="closes" type="datetime-local" required></label></div><label class="check"><input type="checkbox" name="paper"> কাগজে নেওয়া MCQ পরীক্ষা · শুরুর ও শেষের সময় অতীতে দিন। এরপর পরীক্ষা খুলে খাতার উত্তর যোগ করুন।</label>
      <div class="qs"></div><div class="row"><button type="button" class="ghost add">+ প্রশ্ন যোগ করুন</button><button>Publish করুন</button></div>`);
    sectionOptions(form.section, false);
    const now = new Date(); form.opens.value = toLocalInput(now.getTime() / 1000); form.closes.value = toLocalInput(now.getTime() / 1000 + 86400);
    const qs = form.querySelector('.qs');
    const SIMS = [['', 'নেই'], ['trig_height', 'উচ্চতা ও কোণ'], ['mole_mass', 'ভর ও মোল'], ['ohm', 'Ohm-এর সূত্র'], ['motion', 'গতি'], ['freefall', 'মুক্তভাবে পড়া'], ['incline', 'আনত তলে বল'], ['quadratic', 'দ্বিঘাত লেখচিত্র']];
    function addQ(pre) {
      const f = el('fieldset', {}, `<legend>প্রশ্ন ${bn(qs.children.length + 1)}${pre ? (pre.verified ? ' · NCTB সেট (যাচাইকৃত)' : ' · NCTB সেট (AI-তৈরি, দেখে নিন)') : ''}</legend><label>প্রশ্ন<textarea data-k="text" required maxlength="3000"></textarea></label>
        <div class="filters"><label>Subject<select data-k="subject">${Object.entries(SUBJECT).map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select></label>
        <label>Topic<input data-k="topic" required maxlength="100" placeholder="উচ্চতা ও দূরত্ব"></label><label>প্রশ্নের ধরন<input data-k="question_type" required maxlength="100" placeholder="একটি কোণ দিয়ে উচ্চতা নির্ণয়"></label></div>
        <div class="filters"><label>অধ্যায় (ঐচ্ছিক)<input data-k="chapter" maxlength="120" placeholder="ত্রিকোণমিতি"></label><label>অধ্যায় নম্বর (ঐচ্ছিক)<input type="number" min="1" max="20" data-k="chapter_no"></label><label>উপ-টপিক (ঐচ্ছিক)<input data-k="subtopic" maxlength="120"></label>
        <label>কঠিনতা<select data-k="difficulty"><option value="">—</option><option value="easy">সহজ</option><option value="medium">মাঝারি</option><option value="hard">কঠিন</option></select></label></div>
        <label>Options (প্রতি লাইনে একটি)<textarea data-k="options" required></textarea></label><label>সঠিক option নম্বর<input data-k="correct" type="number" min="1" max="6" value="1" required></label>
        <details><summary>“বুঝিয়ে দাও”-এর জন্য concept, সমাধান, ভিডিও ও simulation (ঐচ্ছিক)</summary>
        <label>Concept<textarea data-k="concept" maxlength="3000"></textarea></label><label>ধাপে ধাপে সমাধান (প্রতি লাইনে একটি ধাপ)<textarea data-k="solution" maxlength="3000"></textarea></label>
        <div class="filters"><label>YouTube video ID<input data-k="video_id" pattern="[A-Za-z0-9_\\-]{11}" placeholder="১১ অক্ষরের ID"></label><label>শুরু (সেকেন্ড)<input data-k="video_start" type="number" min="0" value="0"></label>
        <label>Simulation<select data-k="simulation_id">${SIMS.map(([k, v]) => `<option value="${k}">${v}</option>`).join('')}</select></label></div></details>`);
      f.append(button('প্রশ্ন সরান', () => f.remove(), 'danger small'));
      if (pre) {
        const set = (k, v) => { const i = f.querySelector(`[data-k="${k}"]`); if (i) i.value = v ?? ''; };
        set('chapter', pre.chapter); set('chapter_no', pre.chapter_no); set('text', pre.text); set('subject', pre.subject); set('topic', pre.topic); set('question_type', pre.question_type);
        set('options', pre.options.join('\n')); set('correct', pre.correct + 1); set('concept', pre.concept); set('solution', pre.solution);
      }
      qs.append(f);
    }
    // NCTB topic-wise sets (topic-sets.js, loaded only when needed): premade 30 MCQ per chapter or a random mix
    function addMany(items, title) {
      const blank = [...qs.children].filter(f => !f.querySelector('[data-k="text"]').value.trim());
      blank.forEach(f => f.remove());
      const room = 100 - qs.children.length;
      if (!items.length) { if (!qs.children.length) addQ(); throw new Error('এই নির্বাচনে কোনো প্রশ্ন পাওয়া যায়নি।'); }
      items.slice(0, room).forEach(addQ);
      const tIn = form.querySelector('[name=title]'); if (title && !tIn.value.trim()) tIn.value = title.slice(0, 120);
      wrap.open = true;
      toast(`${bn(Math.min(items.length, room))}টি প্রশ্ন যোগ হয়েছে। Publish করার আগে দেখে নিন।${items.length > room ? ' (পরীক্ষায় সর্বোচ্চ ১০০টি)' : ''}`);
    }
    const bank = el('details', {className: 'card expand nctb-bank'}, `<summary><strong>📚 NCTB অধ্যায়ভিত্তিক প্রশ্ন সেট থেকে যোগ করুন</strong>
      <p class="tight">প্রতিটি অধ্যায়ে রেডিমেড ৩০ MCQ, অথবা নির্দিষ্ট সংখ্যক এলোমেলো প্রশ্ন। সৃজনশীল প্রশ্ন (CQ) প্রিন্ট করতে <a href="questions.html?mode=teacher" target="_blank">প্রশ্ন ব্যাংক</a> খুলুন।</p></summary>
      <div class="body"><div class="filters"><label>Subject<select data-b="subject"></select></label><label>অধ্যায়<select data-b="chapter"></select></label>
      <label>এলোমেলো কয়টি<input data-b="n" type="number" min="1" max="100" value="20"></label></div>
      <label style="display:flex;gap:8px;align-items:center;font-weight:600"><input data-b="v" type="checkbox" style="width:auto;margin:0"> শুধু যাচাইকৃত প্রশ্ন</label>
      <p class="tight muted" data-b="info"></p><div class="row" style="margin-top:8px"></div></div>`);
    bank.style.margin = '12px 0';
    const B = k => bank.querySelector(`[data-b="${k}"]`);
    function loadSets() {
      if (window.BONDHU_TOPIC_SETS) return Promise.resolve(window.BONDHU_TOPIC_SETS);
      return new Promise((ok, fail) => { const sc = document.createElement('script'); sc.src = 'topic-sets.js'; sc.onload = () => ok(window.BONDHU_TOPIC_SETS); sc.onerror = () => fail(new Error('topic-sets.js লোড হয়নি')); document.head.append(sc); });
    }
    const usable = q => q && q.stem?.bn && Array.isArray(q.opts) && q.opts.length >= 2 && q.opts.length <= 6 && new Set(q.opts).size === q.opts.length && q.opts.includes(q.correct);
    const toItem = (q, chName) => ({text: q.stem.bn, chapter: chName, chapter_no: Number(q.chapter.split('-')[1]) || null, subject: q.chapter.split('-')[0], topic: chName.slice(0, 100), question_type: (q.qtype || 'প্রশ্ন').slice(0, 100), options: q.opts,
      correct: q.opts.indexOf(q.correct), concept: (q.hint?.bn || '').slice(0, 3000), solution: (q.steps || []).join('\n').slice(0, 3000), verified: !!q.verified});
    bank.ontoggle = safe(async () => {
      if (!bank.open || bank.dataset.ready) return;
      const D = await loadSets();
      bank.dataset.ready = '1';
      const byId = Object.fromEntries(D.mcq.map(q => [q.id, q]));
      const fillCh = () => { const s = D.subjects.find(x => x.id === B('subject').value); B('chapter').replaceChildren(...s.chapters.map(c => new Option(`অধ্যায় ${bn(c.no)}: ${c.name.bn}`, c.key))); info(); };
      const ch = () => D.subjects.flatMap(s => s.chapters).find(c => c.key === B('chapter').value);
      const info = () => { const c = ch(); B('info').textContent = `রেডিমেড সেট: ${bn(c.mcq_set.length)} MCQ (যাচাইকৃত ${bn(c.set_verified)}, AI-তৈরি ${bn(c.set_generated)}) · মোট পুল ${bn(D.mcq.filter(q => q.chapter === c.key).length)} MCQ`; };
      B('subject').replaceChildren(...D.subjects.map(s => new Option(s.name.bn, s.id)));
      B('subject').onchange = fillCh; B('chapter').onchange = info; fillCh();
      const row = bank.querySelector('.body > .row');
      row.append(button('রেডিমেড সেট যোগ করুন', () => {
        const c = ch(); const items = c.mcq_set.map(id => byId[id]).filter(q => usable(q) && (!B('v').checked || q.verified)).map(q => toItem(q, c.name.bn));
        addMany(items, `${c.name.bn} · অধ্যায়ভিত্তিক পরীক্ষা`);
      }), button('এলোমেলো প্রশ্ন যোগ করুন', () => {
        const c = ch(); const n = Math.max(1, Math.min(100, Number(B('n').value) || 20));
        const pool = D.mcq.filter(q => q.chapter === c.key && usable(q) && (!B('v').checked || q.verified));
        const groups = {}; pool.forEach(q => (groups[q.qtype] = groups[q.qtype] || []).push(q));
        const lists = Object.values(groups).map(l => l.sort(() => Math.random() - 0.5)).sort(() => Math.random() - 0.5), out = [];
        for (let i = 0; out.length < n && lists.some(l => i < l.length); i++) lists.forEach(l => { if (out.length < n && i < l.length) out.push(l[i]); });
        addMany(out.map(q => toItem(q, c.name.bn)), `${c.name.bn} · অনুশীলন পরীক্ষা`);
      }, 'ghost'));
    });
    form.querySelector('.qs').before(bank);
    form.querySelector('.add').onclick = () => addQ(); addQ();
    // questions sent from questions.html ("MCQ গুলো Exam-এ পাঠাও")
    try {
      const imp = JSON.parse(localStorage.getItem('bondhu_exam_import') || 'null');
      if (imp && Array.isArray(imp.items) && Date.now() - imp.at < 6 * 3600e3) { localStorage.removeItem('bondhu_exam_import'); setTimeout(safe(() => addMany(imp.items, imp.title)), 0); }
    } catch { localStorage.removeItem('bondhu_exam_import'); }
    form.onsubmit = safe(async e => {
      const fd = new FormData(form);
      const questions = [...qs.children].map(f => {
        const q = Object.fromEntries([...f.querySelectorAll('[data-k]')].map(i => [i.dataset.k, i.value]));
        q.chapter_no = Number(q.chapter_no) || null;
        q.options = q.options.split('\n').map(v => v.trim()).filter(Boolean); q.correct = Number(q.correct) - 1; q.video_start = Number(q.video_start) || 0;
        q.video_id = q.video_id.trim() || null; q.simulation_id = q.simulation_id || null; return q;
      });
      if (!questions.length) throw new Error('অন্তত একটি প্রশ্ন দিন।');
      await api(C('/exams'), 'POST', {paper: fd.has('paper'), title: fd.get('title'), section_id: Number(fd.get('section')), duration_minutes: Number(fd.get('duration')),
        opens_at: fromLocalInput(fd.get('opens')), closes_at: fromLocalInput(fd.get('closes')), questions});
      toast('পরীক্ষা publish হয়েছে।'); await go('exams');
    });
    wrap.append(form);
    return wrap;
  }

  function consultForm(r, after) {
    const f = el('form', {className: 'explain'}, `<div class="filters"><label>অবস্থা<select name="status"><option value="open">Follow-up বাকি</option><option value="scheduled">Scheduled</option><option value="resolved">সমাধান হয়েছে</option></select></label>
      <label>তারিখ ও সময়<input name="when" type="datetime-local"></label></div>
      <label>শিক্ষার্থীর জন্য বার্তা (শিক্ষার্থী দেখবে)<input name="message" maxlength="500" placeholder="মঙ্গলবার ক্লাসের পর, রুম ৩"></label>
      <label>Teacher-এর private note (শিক্ষার্থী দেখবে না)<textarea name="note" maxlength="1000"></textarea></label><button class="small">Save</button>`);
    const s = r.support || r;
    f.status.value = s.status || 'scheduled'; if (f.status.value === 'open') f.status.value = 'scheduled';
    f.when.value = toLocalInput(s.scheduled_at); f.message.value = s.student_message || ''; f.note.value = s.note || '';
    f.onsubmit = safe(async () => {
      await api(C('/support'), 'PUT', {user_id: r.user_id, topic: r.topic, question_type: r.question_type, status: f.status.value,
        scheduled_at: fromLocalInput(f.when.value), student_message: f.message.value, note: f.note.value});
      toast('Consultation save হয়েছে। শিক্ষার্থী Teacher Support-এ দেখবে।'); await after();
    });
    return f;
  }

  RENDER.reports = async box => {
    const panel = el('div', {className: 'panel'}, '<p>Student, topic ও প্রশ্নের ধরন অনুযায়ী evidence। উত্তর না দেওয়া প্রশ্ন আলাদা গোনা হয়। ৩টির কম প্রশ্ন হলে সেটি প্রাথমিক সংকেত, চূড়ান্ত মূল্যায়ন নয়।</p>');
    const filters = el('div', {className: 'filters'});
    const search = el('input', {type: 'search', placeholder: 'নাম, roll, topic বা ধরন'});
    const secSel = sectionOptions(el('select'));
    const sig = el('select'); sig.append(new Option('সব signal', ''), ...['needs_support', 'early_signal', 'on_track'].map(k => new Option(STATUS[k], k)));
    filters.append(search, secSel, sig);
    const exportBtn = button('CSV export', () => {
      const cols = ['name', 'roll', 'classroom', 'subject', 'topic', 'question_type', 'correct', 'incorrect', 'unanswered', 'accuracy', 'signal'];
      const cell = v => '"' + String(v ?? '').replace(/^[=+@-]/, "'$&").replaceAll('"', '""') + '"';
      const csv = [cols, ...rows.map(r => cols.map(k => r[k]))].map(x => x.map(cell).join(',')).join('\r\n');
      const url = URL.createObjectURL(new Blob(['﻿' + csv], {type: 'text/csv;charset=utf-8'}));
      const a = el('a', {href: url, download: 'bondhu-learning-report.csv'}); a.click(); setTimeout(() => URL.revokeObjectURL(url), 1000);
    }, 'ghost small');
    const out = el('div');
    panel.append(filters, exportBtn, out); box.append(panel);
    let rows = [];
    const difficult = el('div', {className: 'panel'});
    box.append(difficult);
    async function refresh() {
      const filter = secSel.value ? '?section_id=' + secSel.value : '';
      const [report, questions] = await Promise.all([api(C('/report' + filter)), api(C('/difficult-questions' + filter))]);
      rows = report.students;
      draw();
      difficult.replaceChildren(el('h3', {textContent: 'যে প্রশ্নে পুরো class-এর সাহায্য দরকার'}),
        el('p', {className: 'tight muted', textContent: 'জমা দেওয়া পরীক্ষায় যে প্রশ্নে সবচেয়ে বেশি ভুল বা উত্তর দেওয়া হয়নি, সেগুলো আগে।'}));
      if (!questions.length) difficult.append(el('p', {className: 'empty', textContent: 'জমা দেওয়া পরীক্ষায় এখনো কোনো ভুল বা উত্তর না দেওয়া প্রশ্ন নেই।'}));
      const QPAGE = 10;
      let qShown = 0;
      const qMore = button('', () => qPage(), 'ghost');
      const qPage = () => {
        for (const question of questions.slice(qShown, qShown + QPAGE)) addQuestion(question);
        qShown = Math.min(questions.length, qShown + QPAGE);
        qMore.textContent = `আরও প্রশ্ন দেখাও (বাকি ${bn(questions.length - qShown)})`;
        qMore.hidden = qShown >= questions.length;
        difficult.append(qMore);
        Portal.reveal(difficult);
      };
      function addQuestion(question) {
        const detail = el('details', {className: 'card expand'});
        detail.style.marginTop = '10px';
        const sum = el('summary', {}, `<div class="row between"><span><strong>${esc(question.exam)}</strong> · প্রশ্ন ${bn(question.index + 1)}${question.classroom ? ' · <span class="muted">' + esc(question.classroom) + '</span>' : ''}</span>${badge(question.support_rate >= 60 ? 'needs_support' : 'early_signal', bn(question.support_rate) + '% সাহায্য দরকার')}</div>
          <div class="meter" style="margin-top:8px"><span style="width:${question.support_rate}%"></span></div>`);
        const body = el('div', {className: 'body'});
        body.append(el('p', {className: 'tight', textContent: question.question}));
        body.append(el('p', {className: 'tight muted', textContent: question.topic + ' / ' + question.question_type}));
        body.append(el('p', {className: 'tight', textContent: `${bn(question.responses)}টি উত্তর · ${bn(question.incorrect)}টি ভুল · ${bn(question.unanswered)}টি উত্তর দেওয়া হয়নি`}));
        const who = el('ul', {className: 'tight'});
        for (const learner of question.learners) who.append(el('li', {textContent: learner.name + ' — ' + (STATUS[learner.outcome] || learner.outcome) + (learner.answer ? ' · বেছে নিয়েছে: ' + learner.answer : '')}));
        body.append(who);
        detail.append(sum, body);
        difficult.append(detail);
      }
      if (questions.length) qPage();
    }
    function draw() {
      const q = search.value.trim().toLowerCase();
      const shown = rows.filter(r => (!sig.value || r.signal === sig.value) && (!q || [r.name, r.roll, r.topic, r.question_type].join(' ').toLowerCase().includes(q)))
        .sort((a, b) => ({needs_support: 0, early_signal: 1, on_track: 2}[a.signal] - {needs_support: 0, early_signal: 1, on_track: 2}[b.signal]) || a.accuracy - b.accuracy);
      out.replaceChildren();
      if (!shown.length) { out.append(el('p', {className: 'empty', textContent: rows.length ? 'Filter-এ কিছু মেলেনি।' : 'শিক্ষার্থীরা পরীক্ষা জমা দিলে এখানে evidence দেখাবে। কোনো বানানো ফল দেখানো হয় না।'})); return; }
      // 40+ students give hundreds of student-topic rows: show them a page at a time
      const PAGE = 30;
      out.append(el('p', {className: 'tight muted', textContent: `${bn(shown.length)}টি student-topic সারি · বেশি সাহায্য দরকার ${bn(shown.filter(r => r.signal === 'needs_support').length)} · নজর রাখো ${bn(shown.filter(r => r.signal === 'early_signal').length)}`}));
      out.lastChild.style.margin = '4px 0 10px';
      const list = el('div');
      out.append(list);
      let drawn = 0;
      const more = button('', () => page(), 'ghost');
      const page = () => {
        const next = shown.slice(drawn, drawn + PAGE);
        next.forEach((r, i) => { const c = topicCard(r); c.style.setProperty('--i', Math.min(i, 10)); list.append(c); });
        drawn += next.length;
        more.textContent = `আরও ${bn(Math.min(PAGE, shown.length - drawn))}টি দেখাও (বাকি ${bn(shown.length - drawn)})`;
        more.hidden = drawn >= shown.length;
      };
      out.append(more);
      page();
    }
    function topicCard(r) {
      {
        const card = el('details', {className: 'card expand topic-card ' + r.signal}, `<summary><div class="row between"><span><strong>${esc(r.name)}</strong> · Roll ${esc(r.roll)} · <span class="muted">${esc(r.classroom)}</span></span>${badge(r.signal)}</div>
          <p class="tight"><strong>${esc(r.topic)}</strong> — ${esc(r.question_type)} · ${esc(SUBJECT[r.subject] || r.subject)}</p>
          <p class="tight">${bn(r.evidence_count)}টির মধ্যে ${bn(r.incorrect)}টি ভুল, ${bn(r.unanswered)}টি unanswered · ${bn(r.accuracy)}% · Consultation: ${badge(r.support.status)}</p></summary>`);
        card.style.marginBottom = '10px';
        const body = el('div', {className: 'body'});
        card.append(body);
        card.addEventListener('toggle', () => {   // the form is built only when a teacher opens the card
          if (card.open && !body.childElementCount) body.append(el('p', {className: 'tight', innerHTML: '<strong>Consultation schedule করুন</strong>'}), consultForm(r, refresh));
        });
        return card;
      }
    }
    search.oninput = draw; sig.onchange = draw; secSel.onchange = safe(refresh);
    await refresh();
  };

  RENDER.consultations = async box => {
    const rows = await api(C('/consultations'));
    const panel = el('div', {className: 'panel'}, '<p>Learning Reports থেকে schedule করা consultation। Private note শুধু staff দেখতে পান; বার্তা ও সময় শিক্ষার্থীর Teacher Support-এ যায়।</p>');
    if (!rows.length) panel.append(el('p', {className: 'empty', textContent: 'এখনো কোনো consultation নেই। Learning Reports-এ “Consultation schedule করুন” ব্যবহার করুন।'}));
    for (const r of rows) {
      const d = el('details', {className: 'card expand'}, `<summary><div class="row between"><span><strong>${esc(r.name)}</strong> · Roll ${esc(r.roll)} · <span class="muted">${esc(r.classroom)}</span></span>${badge(r.status)}</div>
        <p class="tight">${esc(r.topic)} — ${esc(r.question_type)}${r.scheduled_at ? ' · 🗓 ' + esc(when(r.scheduled_at)) : ''}</p>${r.note ? `<p class="tight muted">Private note: ${esc(r.note)}</p>` : ''}</summary>`);
      d.style.marginBottom = '10px';
      const body = el('div', {className: 'body'}); body.append(consultForm(r, () => go('consultations'))); d.append(body);
      panel.append(d);
    }
    box.append(panel);
  };

  RENDER.settings = async box => {
    const [s, help] = await Promise.all([api(C('/staff')), api('/campus/help-credits')]);
    const staff = el('div', {className: 'panel'}, `<h3>Staff ও permissions</h3><p>Admin: পুরো প্রতিষ্ঠান, code, enrollment approval ও settings। Teacher: শুধু assigned section-এর attendance, পরীক্ষা, report ও consultation।</p>
      <div class="table-wrap"><table><thead><tr><th>নাম</th><th>মোবাইল</th><th>ভূমিকা</th><th></th></tr></thead><tbody></tbody></table></div>`);
    const tb = staff.querySelector('tbody');
    for (const r of s.staff) {
      const tr = el('tr', {}, `<td>${esc(r.name)}${r.owner ? ' <span class="badge">Owner</span>' : ''}</td><td>${esc(r.phone)}</td><td>${r.role === 'admin' ? 'Admin' : 'Teacher'}</td>`);
      const td = el('td'); if (!r.owner) td.append(button('সরান', async () => { if (!confirm(r.name + '-কে staff থেকে সরাবেন? তাঁর সব section assignment-ও মুছে যাবে।')) return; await api(C('/staff/' + r.user_id), 'DELETE'); toast('Staff থেকে সরানো হয়েছে।'); await go('settings'); }, 'danger small'));
      tr.append(td); tb.append(tr);
    }
    const add = el('form', {}, `<div class="filters"><label>Bondhu account-এর মোবাইল<input name="phone" required placeholder="01712345678"></label><label>ভূমিকা<select name="role"><option value="teacher">Teacher</option><option value="admin">Admin</option></select></label></div><button class="ghost">Staff যোগ করুন</button>`);
    add.onsubmit = safe(async e => { const f = new FormData(e.target); await api(C('/staff'), 'POST', {phone: f.get('phone'), role: f.get('role')}); toast('যোগ হয়েছে। Section assign করুন Classes & Sections থেকে।'); await go('settings'); });
    const invForm = el('form', {style: 'margin-top:12px'}, `<h4>শিক্ষককে আমন্ত্রণ পাঠান (Bondhu Teacher ID বা মোবাইল)</h4><div class="filters"><label>শিক্ষকের আইডি<input name="teacher_code" placeholder="@rahman.sir" autocapitalize="none"></label><label>অথবা মোবাইল<input name="phone" placeholder="017..."></label></div><button class="ghost small">প্রতিষ্ঠানে আমন্ত্রণ পাঠান</button>`);
    invForm.onsubmit = safe(async e => {
      const f = new FormData(e.target);
      const r = await api(C('/invite-teacher'), 'POST', {teacher_code: f.get('teacher_code') || '', phone: f.get('phone') || '', assignments: []});
      toast('আমন্ত্রণ পাঠানো হয়েছে · কোড: ' + r.invite_code);
    });
    const signup = el('form',{className:'join-school'},`
      <h4>নতুন শিক্ষকের নিবন্ধন কোড</h4>
      <p>একজন শিক্ষকের জন্য একটি কোড। শুধু সংশ্লিষ্ট শিক্ষককে দিন।</p>
      <div class="filters"><label>সেকশন<select name="sec" required></select></label>
      <label>বিষয়<select name="sub" required>${Object.entries(SUBJECT).map(([id,title])=>`<option value="${esc(id)}">${esc(title)}</option>`).join('')}</select></label></div>
      <button type="submit">শিক্ষক কোড তৈরি করুন</button>
      <output aria-live="polite"></output>`);
    sectionOptions(signup.elements.sec,false);
    signup.onsubmit=safe(async e=>{
      const f=new FormData(e.target);
      const result=await api(C('/invite-teacher'),'POST',{assignments:[{section_id:Number(f.get('sec')),subject:f.get('sub')}]});
      signup.querySelector('output').textContent=[s.name,signup.elements.sec.selectedOptions[0].textContent,SUBJECT[f.get('sub')],result.invite_code,'মেয়াদ নেই · একবার ব্যবহারযোগ্য'].join(' · ');
    });
    staff.append(add, invForm, signup);
    const sub = el('div', {className: 'panel'}, `<h3>Institution subscription</h3><p>${esc(s.name)} · ${esc(KIND[s.kind] || s.kind)} · ৭ দিনের local pilot, শেষ হবে ${esc(day(s.access_until))}।</p>
      <p><a href="/#plans">প্রতিষ্ঠানের বাজেট হিসাব করুন →</a> এখন কোনো টাকা নেওয়া হয় না। Institution access-এ পরীক্ষা, attendance, report ও consultation থাকে। শিক্ষার্থীর নিজের ফল, ভুলের report ও consultation দেখা সবসময় ফ্রি; নতুন প্রশ্নের বিস্তারিত ব্যাখ্যা প্রতি account-এ ${bn(help.free_total)}টি ফ্রি${help.reset === 'lifetime' ? ' (মোট, reset হয় না)' : ''}, এরপর personal plan।</p>`);
    const idCard = makeIdentityCard();
    if (idCard) box.append(idCard);
    box.append(staff, sub);
  };

  // teacher support: inbox, weakness dashboard, CQ marking, consultations v2 (college-support.js)
  const EXT = window.CollegeSupport({C, el, button, go: name => go(name), isAdmin});
  RENDER.inbox = EXT.inbox;
  RENDER.academic = EXT.academic;
  RENDER.marking = EXT.marking;
  const legacyConsult = RENDER.consultations;
  RENDER.consultations = box => EXT.consultations(box, legacyConsult);

  // ------------------------------------------------------------ start
  async function start() {
    try { await load(); }
    catch (e) {
      if (e.status === 401) { Portal.authForm(load, 'প্রতিষ্ঠানের পোর্টাল', DEMO); return; }
      const box = $('setup'); box.hidden = false; $('app').hidden = true;
      const wrap = document.createElement('div'); wrap.style.cssText = 'max-width:480px;margin:10vh auto'; wrap.append(Portal.errorState(e, async () => { box.hidden = true; await start(); }));
      box.replaceChildren(wrap);
    }
  }
  (async () => {
    const uid = new URLSearchParams(location.search).get('demo_uid');
    if (uid) {
      try {
        const res = await api('/api/demo/token', 'POST', {user_id: Number(uid)});
        Portal.setToken(res.token, true);
        history.replaceState(null, '', location.pathname);
      } catch (e) { toast(e.message, true); }
    }
    if (Portal.token()) start(); else Portal.authForm(load, 'প্রতিষ্ঠানের পোর্টাল', DEMO);
  })();
})();
