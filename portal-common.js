/* Shared helpers for the /student and /college portals. Every access decision is made by the API. */
window.Portal = (() => {
  'use strict';
  const base = window.BONDHU_API || (location.protocol === 'file:' ? 'http://127.0.0.1:8000' : '');
  const $ = id => document.getElementById(id);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const BN = '০১২৩৪৫৬৭৮৯';
  const bn = v => String(v ?? '').replace(/\d/g, d => BN[d]);
  const institution = document.body.classList.contains('college');
  const teacherPortal = document.body.classList.contains('teacher');
  const sessionKey = institution ? 'bondhu_institution_token' : teacherPortal ? 'bondhu_teacher_token' : 'bondhu_token';
  const token = () => sessionStorage.getItem(sessionKey) || localStorage.getItem(sessionKey) || '';
  const setToken = (tok, perTab = false) => {
    if (perTab) sessionStorage.setItem(sessionKey, tok);
    else { sessionStorage.removeItem(sessionKey); localStorage.setItem(sessionKey, tok); }
  };
  const reduced = () => matchMedia('(prefers-reduced-motion: reduce)').matches;

  // The API speaks English; the portals speak Bangla. Known messages are shown in Bangla, others as they are.
  const MESSAGES = [
    [/^Invalid username/, '৩–২৪ অক্ষরের আইডি লিখুন। বাংলা বা ইংরেজি বর্ণ, সংখ্যা, ডট ও আন্ডারস্কোর ব্যবহার করা যায়।'],
    [/^Username already taken/, 'এই আইডিটি অন্য কেউ ব্যবহার করছেন। অন্য আইডি বেছে নিন।'],
    [/^Username not found/, 'এই আইডির কোনো অ্যাকাউন্ট পাওয়া যায়নি। পুরো আইডি মিলিয়ে নিন।'],
    [/^Teacher username not found/, 'এই আইডিতে শিক্ষক প্রোফাইল নেই।'],
    [/^Username has changed/, 'আইডি বদলে গেছে। আবার খুঁজুন।'],
    [/^Cannot connect to your own/, 'নিজের আইডিতে অনুরোধ পাঠানো যায় না।'],
    [/^A connection .*already pending/, 'একটি অনুরোধ এখনো অনুমোদনের অপেক্ষায় আছে।'],
    [/already connected/i, 'আগেই যুক্ত আছেন।'],
    [/^Too many username/, 'এক মিনিট পরে আবার খুঁজুন।'],
    [/^Guardian consent/, 'অভিভাবকের সম্মতি প্রয়োজন।'],
    [/^Wrong number or PIN/, 'মোবাইল নম্বর বা PIN ভুল।'],
    [/already has an account/, 'এই নম্বরে আগেই account আছে। Sign in করো।'],
    [/Bangladeshi mobile number/, 'সঠিক মোবাইল নম্বর লেখো, যেমন 01712345678।'],
    [/PIN must be 4 to 6 digits/, 'PIN ৪ থেকে ৬ সংখ্যার হতে হবে।'],
    [/^(Sign in first|Session expired|Account not found)/, 'আবার sign in করো।'],
    [/code is not valid/, 'এই code সঠিক নয় বা বন্ধ করা আছে। প্রতিষ্ঠানের কাছ থেকে code মিলিয়ে নাও।'],
    [/code has expired/, 'এই code-এর মেয়াদ শেষ। প্রতিষ্ঠানের কাছে নতুন code চাও।'],
    [/Staff accounts cannot join/, 'তুমি এই প্রতিষ্ঠানের staff। Staff account দিয়ে শিক্ষার্থী হিসেবে যোগ দেওয়া যায় না।'],
    [/already have a request/, 'এই প্রতিষ্ঠানে তোমার request বা enrollment আগেই আছে।'],
    [/No pending request/, 'বাতিল করার মতো কোনো request নেই।'],
    [/class, group and section already exists/, 'এই class, group ও section আগেই তৈরি করা আছে।'],
    [/No Bondhu account uses this number/, 'এই নম্বরে কোনো Bondhu account নেই। আগে তাঁকে account খুলতে বলুন।'],
    [/enrolled here as a student/, 'এই account এখানে শিক্ষার্থী হিসেবে enrolled, তাই staff করা যাবে না।'],
    [/^Already assigned/, 'এই teacher এই section-এ আগেই assign করা আছে।'],
    [/already decided/, 'এই request-এর সিদ্ধান্ত আগেই নেওয়া হয়েছে।'],
    [/already has this roll/, 'এই section-এ এই roll আগেই আরেকজন enrolled শিক্ষার্থীর আছে।'],
    [/Institution trial expired/, 'প্রতিষ্ঠানের trial শেষ হয়ে গেছে। Subscription এখনো যুক্ত হয়নি।'],
    [/Institution access denied|Institution not found/, 'এই প্রতিষ্ঠানে তোমার প্রবেশাধিকার নেই।'],
    [/waiting for approval/, 'তোমার enrollment এখনো অনুমোদনের অপেক্ষায়।'],
    [/Enrollment not approved/, 'তোমার enrollment অনুমোদন পায়নি।'],
    [/not assigned to you|Choose one of your sections/, 'এই section আপনাকে assign করা নেই।'],
    [/Exam is not open/, 'পরীক্ষাটি এখন খোলা নেই।'],
    [/Exam already closed/, 'বন্ধ হওয়ার সময় পেরিয়ে গেছে। ভবিষ্যতের সময় দিন।'],
    [/Closing time must follow/, 'বন্ধ হওয়ার সময় খোলার সময়ের পরে হতে হবে।'],
    [/Provide distinct nonempty options/, 'প্রতিটি প্রশ্নে আলাদা আলাদা option আর সঠিক option নম্বর দিন।'],
    [/Time expired/, 'সময় শেষ। Save করা উত্তর জমা হয়ে গেছে।'],
    [/Already submitted/, 'পরীক্ষা আগেই জমা হয়েছে।'],
    [/Solutions release after/, 'পরীক্ষার সময় শেষ হলে সমাধান খুলবে।'],
    [/Submit the exam first/, 'আগে পরীক্ষা জমা দাও।'],
    [/free questions used/, 'ফ্রি ব্যাখ্যা শেষ। নতুন প্রশ্নের ব্যাখ্যার জন্য personal plan দরকার।'],
    [/Choose a date and time/, 'Scheduled করতে তারিখ ও সময় দিন।'],
    [/Student is not enrolled|Student not enrolled/, 'এই শিক্ষার্থী এখানে enrolled নয়।'],
    [/owner cannot be removed/, 'প্রতিষ্ঠানের owner-কে সরানো যায় না।'],
    [/Staff cannot take/, 'Staff account দিয়ে প্রতিষ্ঠানের পরীক্ষা দেওয়া যায় না।'],
    [/different section/, 'এই পরীক্ষা অন্য section-এর জন্য।'],
  ];
  const bangla = msg => (MESSAGES.find(([re]) => re.test(msg)) || [0, msg])[1];

  async function api(path, method = 'GET', body) {
    let r;
    try {
      r = await fetch(base + path, {method, headers: {'Content-Type': 'application/json', Authorization: 'Bearer ' + token()},
        body: body === undefined ? undefined : JSON.stringify(body)});
    } catch {
      const err = new Error('সার্ভারে পৌঁছানো যাচ্ছে না। ইন্টারনেট বা Bondhu সার্ভার চালু আছে কিনা দেখে আবার চেষ্টা করো।');
      err.status = 0; err.offline = true;
      throw err;
    }
    let data = null;
    try { data = await r.json(); } catch { data = {}; }
    if (!r.ok) {
      const raw = typeof data.detail === 'string' ? data.detail : Array.isArray(data.detail) ? data.detail.map(d => String(d.msg || '').replace(/^Value error, /, '')).join('; ') : '';
      const err = new Error(raw ? bangla(raw) : r.status >= 500 ? 'সার্ভারে সমস্যা হয়েছে। একটু পরে আবার চেষ্টা করো।' : 'অনুরোধটি সম্পন্ন হয়নি।');
      err.status = r.status;
      if (r.status === 401 && !path.startsWith('/auth/') && !path.startsWith('/teacher/login') && !path.startsWith('/teacher/register')) {
        sessionStorage.removeItem(sessionKey);
        localStorage.removeItem(sessionKey);
        err.session = true;
      }
      throw err;
    }
    return data;
  }

  // ------------------------------------------------------------ toast
  let toastTimer;
  function toast(text, error = false) {
    let el = $('toast');
    if (!el) { el = document.createElement('div'); el.id = 'toast'; el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite'); document.body.append(el); }
    el.className = 'notice' + (error ? ' error' : '');
    el.innerHTML = `<span class="notice-icon" aria-hidden="true">${icon(error ? 'alert' : 'check', 16)}</span><span></span>`;
    el.lastChild.textContent = text;
    el.hidden = false;
    void el.offsetWidth;            // restart the entrance animation for a new message
    el.classList.add('show');
    clearTimeout(toastTimer);
    toastTimer = setTimeout(() => { el.classList.remove('show'); setTimeout(() => { if (!el.classList.contains('show')) el.hidden = true; }, 260); }, error ? 6000 : 3500);
  }

  // Runs an event handler; the clicked button is busy (and cannot be pressed twice) until the work finishes.
  const safe = fn => async event => {
    event?.preventDefault?.();
    const btn = event?.submitter || (event?.currentTarget instanceof HTMLButtonElement ? event.currentTarget : null);
    if (btn?.getAttribute('aria-busy') === 'true') return;
    btn?.setAttribute('aria-busy', 'true');
    try { await fn(event); }
    catch (e) { toast(e.message, true); if (e.session) setTimeout(() => location.reload(), 1200); }
    finally { btn?.removeAttribute('aria-busy'); }
  };

  // ------------------------------------------------------------ loading, errors, entrance animations
  function skeleton(kind = 'cards') {
    const box = document.createElement('div');
    box.className = 'skeleton-wrap'; box.setAttribute('aria-busy', 'true'); box.setAttribute('aria-label', 'লোড হচ্ছে');
    box.innerHTML = kind === 'list'
      ? '<div class="sk sk-panel"><div class="sk-line w40"></div><div class="sk-line"></div><div class="sk-line w80"></div><div class="sk-line w60"></div></div>'
      : '<div class="grid"><div class="sk sk-card"></div><div class="sk sk-card"></div><div class="sk sk-card"></div></div><div class="sk sk-panel"><div class="sk-line w40"></div><div class="sk-line"></div><div class="sk-line w80"></div></div>';
    return box;
  }
  function errorState(e, retry) {
    const box = document.createElement('div');
    box.className = 'panel state-error';
    box.innerHTML = `<div class="state-icon" aria-hidden="true">${e.offline ? '📡' : '⚠️'}</div><h3>${e.offline ? 'সংযোগ পাওয়া যাচ্ছে না' : 'তথ্য আনা যায়নি'}</h3><p></p>`;
    box.querySelector('p').textContent = e.message;
    if (retry) { const b = document.createElement('button'); b.type = 'button'; b.textContent = 'আবার চেষ্টা করো'; b.onclick = safe(retry); box.append(b); }
    return box;
  }

  const DIGIT = c => BN.indexOf(c) >= 0 ? BN.indexOf(c) : Number(c);
  function countUp(el) {
    // Animates every number in the element's first text node, keeping Bangla digits Bangla.
    const node = [...el.childNodes].find(n => n.nodeType === 3 && /[0-9০-৯]/.test(n.textContent));
    if (!node) return;
    const text = node.textContent, nums = [...text.matchAll(/[0-9০-৯]+/g)];
    const bangla = /[০-৯]/.test(text), targets = nums.map(m => Number([...m[0]].map(DIGIT).join('')));
    if (targets.every(t => t === 0)) return;
    const t0 = performance.now(), dur = 700;
    const frame = now => {
      const k = Math.min(1, (now - t0) / dur), ease = 1 - Math.pow(1 - k, 3);
      let i = 0;
      node.textContent = text.replace(/[0-9০-৯]+/g, () => { const v = String(Math.round(targets[i++] * ease)); return bangla ? bn(v) : v; });
      if (k < 1) requestAnimationFrame(frame); else node.textContent = text;
    };
    requestAnimationFrame(frame);
  }
  function reveal(root) {
    if (!root) return;
    const cards = root.querySelectorAll('.card, .grid > *, .panel');
    cards.forEach((c, i) => c.style.setProperty('--i', Math.min(i, 10)));
    if (reduced()) return;
    root.querySelectorAll('.stat').forEach(countUp);
    root.querySelectorAll('.meter span').forEach(span => {
      const w = span.style.width; if (!w || span.dataset.grown) return;
      span.dataset.grown = '1'; span.style.width = '0';
      requestAnimationFrame(() => requestAnimationFrame(() => { span.style.width = w; }));
    });
  }

  const when = ts => ts ? new Date(ts * 1000).toLocaleString('bn-BD', {day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit'}) : '';
  const day = ts => ts ? new Date(ts * 1000).toLocaleDateString('bn-BD', {day: 'numeric', month: 'short', year: 'numeric'}) : '';
  const localISO = (d = new Date()) => new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString();
  const today = () => localISO().slice(0, 10);
  const fromLocalInput = v => v ? new Date(v).getTime() / 1000 : null;
  const toLocalInput = ts => ts ? localISO(new Date(ts * 1000)).slice(0, 16) : '';

  const STATUS = {pending: 'অনুমোদনের অপেক্ষায়', active: 'Enrolled', rejected: 'অনুমোদন হয়নি', upcoming: 'Upcoming', ongoing: 'চলছে', completed: 'শেষ',
    needs_support: 'বেশি সাহায্য দরকার', early_signal: 'নজর রাখো', on_track: 'ঠিক আছে', open: 'Follow-up বাকি', scheduled: 'Scheduled', resolved: 'সমাধান হয়েছে',
    present: 'উপস্থিত', absent: 'অনুপস্থিত', late: 'দেরিতে', excused: 'ছুটি', correct: 'সঠিক', incorrect: 'ভুল', unanswered: 'উত্তর দেওয়া হয়নি'};
  const badge = (key, text) => `<span class="badge ${esc(key)}">${esc(text || STATUS[key] || key)}</span>`;
  const SUBJECT = {math: 'গণিত', higher_math: 'উচ্চতর গণিত', physics: 'পদার্থবিজ্ঞান', chemistry: 'রসায়ন'};
  const KIND = {school: 'স্কুল', college: 'কলেজ', coaching: 'কোচিং'};

  // 1-tap demo logins (the seeded demo accounts), shown only when the app runs on this computer
  const LOCAL_HOST = /^(127\.0\.0\.1|localhost|\[::1\])$/.test(location.hostname);

  function authForm(onDone, title, demo) {
    const box = $('auth');
    const demos = LOCAL_HOST && Array.isArray(demo) ? demo : [];
    box.innerHTML = `<div class="auth-bg" aria-hidden="true"><span></span><span></span><span></span></div><div class="panel auth"><a class="brand" href="/"><img src="bondhu-logo.png" alt=""><div><strong>বন্ধু</strong><small>বন্ধু বোঝে তোমাকে</small></div></a>
      <h1>${esc(title)}</h1><p>${institution ? 'স্কুল, কলেজ ও কোচিং সেন্টারের শিক্ষক ও প্রশাসকদের জন্য।' : 'তোমার Bondhu account দিয়ে ঢোকো। নতুন হলে account তৈরি করো।'}</p>
      <form id="authForm"><label>মোবাইল নম্বর<input name="phone" type="tel" autocomplete="username" required placeholder="01712345678" inputmode="tel"></label>
      <label>PIN (৪–৬ সংখ্যা)<input name="pin" type="password" inputmode="numeric" autocomplete="current-password" pattern="[0-9]{4,6}" required minlength="4" maxlength="6"></label>
      <label>নাম (শুধু নতুন account-এর জন্য)<input name="name" maxlength="80" autocomplete="name"></label>
      <label class="handle-opt-field">পছন্দের ইউনিক আইডি (ঐচ্ছিক, নতুন account-এর জন্য)<input name="handle" maxlength="48" autocomplete="off" autocapitalize="none" spellcheck="false" dir="ltr" placeholder="@tasnim.10"></label>
      <small class="handle-status" id="authHandleStatus" aria-live="polite"></small>
      <div class="row"><button name="action" value="login">সাইন ইন</button><button class="ghost" name="action" value="register">নতুন account</button></div></form>
      ${demos.length ? `<div class="demo-login"><small>ডেমোর জন্য এক চাপে ঢোকো</small><div class="row">${demos.map((d, i) => `<button type="button" class="ghost small" data-demo="${i}">${esc(d.label)}</button>`).join('')}</div></div>` : ''}</div>`;
    const authHandleInput = $('authForm').elements.namedItem('handle');
    attachHandleCheck(authHandleInput, $('authHandleStatus'), false);
    if (institution) {
      const form = $('authForm');
      const name = form.elements.namedItem('name');
      const handleWrap = authHandleInput.closest('label');
      const login = form.querySelector('[value="login"]');
      const register = form.querySelector('[value="register"]');
      const help = document.createElement('p');
      form.before(help);
      function mode(join) {
        name.closest('label').hidden = !join;
        name.disabled = !join;
        name.required = join;
        handleWrap.hidden = !join;
        authHandleInput.disabled = !join;
        $('authHandleStatus').hidden = !join;
        form.elements.namedItem('pin').autocomplete = join ? 'new-password' : 'current-password';
        login.textContent = join ? 'অ্যাকাউন্ট তৈরি করে এগিয়ে যান' : 'সাইন ইন করুন';
        login.value = join ? 'register' : 'login';
        register.type = 'button';
        register.textContent = join ? 'সাইন ইনে ফিরুন' : 'নতুন প্রতিষ্ঠান নিবন্ধন';
        register.onclick = () => mode(!join);
        help.textContent = join ? 'প্রথমে প্রশাসকের অ্যাকাউন্ট তৈরি করুন। পরের ধাপে প্রতিষ্ঠানের নাম ও ধরন দিন।' : 'আগে থেকেই বন্ধু অ্যাকাউন্ট থাকলে সেই নম্বর ও PIN ব্যবহার করুন।';
      }
      mode(false);
    }
    box.querySelectorAll('[data-demo]').forEach(b => { b.onclick = safe(async () => {
      const d = demos[+b.dataset.demo];
      const r = await api('/auth/login', 'POST', {phone: d.phone, pin: d.pin});
      setToken(r.token);
      box.hidden = true;
      await onDone();
    }); });
    $('authForm').onsubmit = safe(async event => {
      const f = new FormData(event.target), action = event.submitter?.value || 'login';
      if (action === 'register' && !String(f.get('name') || '').trim()) throw new Error('নতুন account-এর জন্য নাম লেখো।');
      const payload = {phone: f.get('phone'), pin: f.get('pin'), name: f.get('name') || ''};
      if (action === 'register' && String(f.get('handle') || '').trim()) payload.handle = String(f.get('handle')).trim();
      const r = await api('/auth/' + action, 'POST', payload);
      setToken(r.token);
      box.hidden = true;
      await onDone();
    });
    box.hidden = false;
  }

  function signOut() { sessionStorage.removeItem(sessionKey); localStorage.removeItem(sessionKey); location.reload(); }

  // Phones: the sidebar becomes a compact header with one labelled "মেনু" button. Every place and the secondary
  // actions (sign out, new institution, ...) open in one sheet; Escape or choosing a place closes it and focus returns.
  // A bottom bar (student, teacher) keeps its first four places and gets an "আরও" button that opens the same sheet.
  function mobileShell() {
    const side = document.querySelector('.shell > .side');
    if (!side || side.querySelector('.menu-toggle')) return;
    const nav = side.querySelector('nav');
    if (nav && !nav.id) nav.id = 'sideNav';
    const toggle = document.createElement('button');
    toggle.type = 'button'; toggle.className = 'menu-toggle';
    toggle.setAttribute('aria-controls', nav ? nav.id : '');
    toggle.setAttribute('aria-expanded', 'false');
    const en = document.documentElement.lang === 'en';
    toggle.innerHTML = `<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><path d="M4 7h16M4 12h16M4 17h16"/></svg><span>${en ? 'Menu' : 'মেনু'}</span>`;
    side.querySelector('.brand')?.after(toggle);
    let opener = toggle;
    const set = (open, from) => {
      side.classList.toggle('open', open);
      toggle.setAttribute('aria-expanded', String(open));
      toggle.querySelector('span').textContent = open ? (en ? 'Close' : 'বন্ধ করুন') : (en ? 'Menu' : 'মেনু');
      if (open) { opener = from || toggle; (nav?.querySelector('[aria-current=page]') || nav?.querySelector('button,a'))?.focus({preventScroll: true}); }
    };
    toggle.onclick = () => set(!side.classList.contains('open'), toggle);
    side.addEventListener('click', e => { if (e.target.closest('nav button, nav a, .side-foot a') && side.classList.contains('open')) { set(false); opener.focus({preventScroll: true}); } });
    document.addEventListener('keydown', e => { if (e.key === 'Escape' && side.classList.contains('open')) { set(false); opener.focus(); } });
    document.addEventListener('click', e => { if (side.classList.contains('open') && !side.contains(e.target) && !e.target.closest('.bottom-nav .more')) set(false); });
    matchMedia('(min-width: 861px)').addEventListener?.('change', () => set(false));
    const bottom = document.querySelector('.shell .bottom-nav');
    if (bottom) {
      // WCAG 2.4.11: a control reached with Tab must not end up hidden under the fixed phone bar
      document.addEventListener('focusin', e => {
        const t = e.target;
        if (!t || bottom.contains(t) || getComputedStyle(bottom).position !== 'fixed') return;
        requestAnimationFrame(() => {   // after the browser's own focus scrolling
          const r = t.getBoundingClientRect(), barTop = bottom.getBoundingClientRect().top;
          if (r.bottom > barTop && r.top < innerHeight && r.height < barTop) scrollBy({top: r.bottom - barTop + 12, behavior: 'auto'});
          // and not under the sticky top bar either
          const cs = getComputedStyle(side), headBottom = ['sticky', 'fixed'].includes(cs.position) && !side.contains(t) ? side.getBoundingClientRect().bottom : 0;
          if (headBottom > 0 && headBottom < innerHeight / 3 && r.top < headBottom && r.bottom > 0) scrollBy({top: r.top - headBottom - 12, behavior: 'auto'});
        });
      });
      const sync = () => {
        let more = bottom.querySelector('.more');
        if (!bottom.querySelector('.nav-item:not(.more)')) return;
        if (!more) {
          more = document.createElement('button');
          more.type = 'button'; more.className = 'nav-item more';
          more.setAttribute('aria-controls', nav ? nav.id : '');
          more.innerHTML = `<svg viewBox="0 0 24 24" width="20" height="20" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" aria-hidden="true"><circle cx="5" cy="12" r="1.5"/><circle cx="12" cy="12" r="1.5"/><circle cx="19" cy="12" r="1.5"/></svg><span>${en ? 'More' : 'আরও'}</span>`;
          more.onclick = e => { e.stopPropagation(); set(true, more); window.scrollTo({top: 0}); };
          bottom.append(more);
        } else if (more !== bottom.lastElementChild) bottom.append(more);
        // the current place may be one of the hidden ones: then "আরও" shows where you are
        const current = [...bottom.querySelectorAll('.nav-item:not(.more)')].findIndex(b => b.getAttribute('aria-current') === 'page');
        const want = current >= 4;
        if (want !== more.hasAttribute('aria-current')) want ? more.setAttribute('aria-current', 'page') : more.removeAttribute('aria-current');
      };
      new MutationObserver(sync).observe(bottom, {childList: true, subtree: true, attributes: true, attributeFilter: ['aria-current']});
      sync();
    }
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', mobileShell); else mobileShell();


  // ------------------------------------------------------------ visual helpers (line icons, avatars, rings)
  // One icon family for the portals: 24px grid, 1.75px stroke, round caps (Lucide-like). Purely decorative: aria-hidden.
  const ICONS = {
    check: '<path d="M20 6 9 17l-5-5"/>',
    alert: '<path d="M12 8v5M12 16.5v.01"/><circle cx="12" cy="12" r="9"/>',
    users: '<circle cx="9" cy="8" r="3.5"/><path d="M2.5 20c.8-3.6 3.4-5.5 6.5-5.5s5.7 1.9 6.5 5.5M16 4.6a3.5 3.5 0 0 1 0 6.8M18 14.8c1.8.7 3 2.4 3.5 5.2"/>',
    user: '<circle cx="12" cy="8" r="4"/><path d="M4 21c1-4 4-6 8-6s7 2 8 6"/>',
    flag: '<path d="M5 21V4M5 4h11l-2 4 2 4H5"/>',
    inbox: '<path d="M3 13h5l1.5 3h5L16 13h5M5 5h14l2 8v6H3v-6l2-8Z"/>',
    calendar: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4"/>',
    calendarCheck: '<rect x="3" y="5" width="18" height="16" rx="2"/><path d="M3 10h18M8 3v4M16 3v4M9 15.5l2 2 4-4"/>',
    trend: '<path d="M3 17l6-6 4 4 8-8M15 7h6v6"/>',
    target: '<circle cx="12" cy="12" r="9"/><circle cx="12" cy="12" r="5"/><circle cx="12" cy="12" r="1"/>',
    book: '<path d="M4 5a2 2 0 0 1 2-2h13v16H6a2 2 0 0 0-2 2V5Z"/><path d="M4 19a2 2 0 0 1 2-2h13"/>',
    chat: '<path d="M5 17.5v-10A2.5 2.5 0 0 1 7.5 5h9A2.5 2.5 0 0 1 19 7.5v7a2.5 2.5 0 0 1-2.5 2.5H9l-4 2.5Z"/>',
    pencil: '<path d="M4 20h4L19 9l-4-4L4 16v4ZM14 6l4 4"/>',
    repeat: '<path d="M17 2l3 3-3 3"/><path d="M4 11V9a4 4 0 0 1 4-4h12M7 22l-3-3 3-3"/><path d="M20 13v2a4 4 0 0 1-4 4H4"/>',
    file: '<path d="M7 3h7l5 5v13H7z"/><path d="M14 3v5h5M10 13h6M10 17h4"/>',
    clock: '<circle cx="12" cy="12" r="9"/><path d="M12 7v5l3 2"/>',
    chevron: '<path d="m9 6 6 6-6 6"/>',
    download: '<path d="M12 4v11M7 10l5 5 5-5M5 20h14"/>',
    printer: '<path d="M7 9V3h10v6M7 17H4v-7h16v7h-3"/><rect x="7" y="14" width="10" height="7"/>',
    bars: '<path d="M4 20V10M10 20V4M16 20v-7M22 20H2"/>',
    search: '<circle cx="11" cy="11" r="7"/><path d="m20 20-4-4"/>',
    x: '<path d="M18 6 6 18M6 6l12 12"/>',
    pin: '<path d="M12 21s-7-6.2-7-11.5A7 7 0 0 1 19 9.5C19 14.8 12 21 12 21Z"/><circle cx="12" cy="9.5" r="2.5"/>'};
  const icon = (name, size = 18) => `<svg class="i" viewBox="0 0 24 24" width="${size}" height="${size}" fill="none" stroke="currentColor" stroke-width="1.75" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true" focusable="false">${ICONS[name] || ''}</svg>`;
  // Initials avatar: the first letter (grapheme) of the name, without the "(ডেমো)" tag.
  function avatar(name, size = '') {
    const clean = String(name || '?').replace(/\(.*?\)/g, '').trim() || '?';
    let first = clean[0];
    try { first = [...new Intl.Segmenter('bn', {granularity: 'grapheme'}).segment(clean)][0].segment; } catch { /* old browser: first code unit */ }
    let h = 0; for (const ch of clean) h = (h * 31 + ch.codePointAt(0)) % 997;
    return `<span class="avatar ${size} av-${h % 6}" aria-hidden="true">${esc(first)}</span>`;
  }
  // Progress ring for a 0..100 value. tone: '' (brand), 'good', 'warn', 'bad', 'none'.
  function ring(value, {size = 56, stroke = 6, tone = '', label = ''} = {}) {
    const r = (size - stroke) / 2, c = 2 * Math.PI * r, v = value == null ? 0 : Math.max(0, Math.min(100, value));
    const text = value == null ? '—' : bn(Math.round(value)) + '%';
    return `<span class="ring ${tone}" style="width:${size}px;height:${size}px" role="img" aria-label="${esc(label || text)}">
      <svg viewBox="0 0 ${size} ${size}" width="${size}" height="${size}" aria-hidden="true"><circle class="ring-track" cx="${size / 2}" cy="${size / 2}" r="${r}" stroke-width="${stroke}" fill="none"/>
      ${v > 0 ? `<circle class="ring-value" cx="${size / 2}" cy="${size / 2}" r="${r}" stroke-width="${stroke}" fill="none" stroke-linecap="round" stroke-dasharray="${(c * v / 100).toFixed(2)} ${c.toFixed(2)}" transform="rotate(-90 ${size / 2} ${size / 2})"/>` : ''}</svg>
      <b aria-hidden="true">${text}</b></span>`;
  }
  // mastery -> status tone, the same cut-offs the server uses for the heatmap legend
  const masteryTone = v => v == null ? 'none' : v >= 75 ? 'good' : v >= 50 ? 'warn' : 'bad';

  // Input is already sorted by urgency. Equal priorities share a rating.
  // Same ranking as priorityStars, as a number 1..5 (5 = most urgent), for a segmented meter instead of stars.
  function priorityLevel(rows, key) {
    const ranks = new Map();
    for (const row of rows) { const value = key(row); if (!ranks.has(value)) ranks.set(value, ranks.size); }
    return row => 5 - Math.floor(ranks.get(key(row)) * 5 / Math.max(5, ranks.size));
  }
  function priorityStars(rows, key, english = false) {
    const ranks = new Map();
    for (const row of rows) {
      const value = key(row);
      if (!ranks.has(value)) ranks.set(value, ranks.size);
    }
    return row => {
      const rank = ranks.get(key(row));
      const stars = 5 - Math.floor(rank * 5 / Math.max(5, ranks.size));
      const label = english ? `Priority: ${stars} out of 5 stars` : `অগ্রাধিকার: ৫-এর মধ্যে ${bn(stars)} স্টার`;
      return `<span class="priority-stars" role="img" aria-label="${label}" title="${label}"><span aria-hidden="true">${'★'.repeat(stars)}${'☆'.repeat(5-stars)}</span></span>`;
    };
  }

  function attachHandleCheck(input, statusEl, english = false) {
    if (!input || !statusEl) return;
    const tr = (b, e) => english ? e : b;
    let timer = null, seq = 0;
    const run = () => {
      const raw = input.value.trim();
      if (!raw) { statusEl.textContent = ''; statusEl.dataset.state = ''; return; }
      const id = ++seq;
      statusEl.textContent = tr('যাচাই করা হচ্ছে...', 'Checking...');
      statusEl.dataset.state = 'checking';
      const headers = token() ? {Authorization: 'Bearer ' + token()} : {};
      fetch(base + '/handles/check?handle=' + encodeURIComponent(raw), {headers})
        .then(r => (r.ok ? r.json() : null))
        .then(res => {
          if (id !== seq || !res) return;
          if (!res.valid) {
            statusEl.dataset.state = 'invalid';
            statusEl.textContent = tr('৩–২৪ অক্ষর (বর্ণ, সংখ্যা, ডট, আন্ডারস্কোর); শুরু বা শেষে ডট নয়।', 'Use 3–24 letters, digits, dots or underscores (no leading/trailing dot).');
          } else if (res.own) {
            statusEl.dataset.state = 'ok';
            statusEl.textContent = tr(`এটি আপনার বর্তমান আইডি (${res.handle})।`, `This is your current ID (${res.handle}).`);
          } else if (res.available) {
            statusEl.dataset.state = 'ok';
            statusEl.textContent = tr(`✓ ${res.handle} পাওয়া যাবে`, `✓ ${res.handle} is available`);
          } else {
            statusEl.dataset.state = 'taken';
            statusEl.textContent = tr(`✕ ${res.handle} আগেই নেওয়া হয়েছে, অন্য আইডি দিন`, `✕ ${res.handle} is already taken`);
          }
        })
        .catch(() => { if (id === seq) { statusEl.textContent = ''; statusEl.dataset.state = ''; } });
    };
    input.addEventListener('input', () => { clearTimeout(timer); timer = setTimeout(run, 220); });
  }

  // The same ID is used when one account has both a student and a teacher profile.
  function identity(box, handle, label, onChange, english = false) {
    const tr = (bn, en) => english ? en : bn;
    box.classList.add('handle-card');
    box.innerHTML = `<div class="handle-summary">
        <div><span class="handle-label">${esc(label)}</span><strong class="handle-text" dir="ltr">${esc(handle)}</strong></div>
        <div class="row">
          <button type="button" class="ghost small" data-copy>${tr('কপি', 'Copy')}</button>
          <button type="button" class="ghost small" data-edit>${tr('কাস্টমাইজ করুন', 'Customize ID')}</button>
        </div>
      </div>
      <form hidden class="handle-editor">
        <label>${tr('নতুন ইউনিক আইডি', 'New unique ID')}
          <input name="handle" autocomplete="off" autocapitalize="none" spellcheck="false" required maxlength="48" dir="ltr" placeholder="@rahman.sir">
        </label>
        <small class="handle-status" data-status aria-live="polite"></small>
        <small>${tr('৩–২৪ অক্ষর। বাংলা বা ইংরেজি বর্ণের সঙ্গে সংখ্যা, ডট ও আন্ডারস্কোর ব্যবহার করা যায়।', 'Use 3–24 characters with Bangla or English letters, digits, dots and underscores.')}</small>
        <div class="row"><button type="submit" class="small">${tr('সংরক্ষণ', 'Save')}</button>
          <button type="button" class="ghost small" data-cancel>${tr('বাতিল', 'Cancel')}</button></div>
      </form>`;
    const form = box.querySelector('form'), input = form.elements.handle;
    const statusEl = box.querySelector('[data-status]');
    attachHandleCheck(input, statusEl, english);
    const edit = box.querySelector('[data-edit]'), display = box.querySelector('.handle-text');
    box.querySelector('[data-copy]').onclick = safe(async () => {
      try { await navigator.clipboard.writeText(display.textContent); }
      catch {
        const range = document.createRange();
        range.selectNodeContents(display);
        const selection = window.getSelection();
        selection.removeAllRanges(); selection.addRange(range);
        toast(tr('আইডিটি সিলেক্ট করা হয়েছে। এখন কপি করুন।', 'ID selected. Copy it now.'));
        return;
      }
      toast(tr('আইডি কপি হয়েছে', 'Username copied'));
    });
    edit.onclick = () => {
      input.value = display.textContent;
      statusEl.textContent = ''; statusEl.dataset.state = '';
      form.hidden = false; edit.hidden = true; input.focus(); input.select();
    };
    const close = () => { form.hidden = true; edit.hidden = false; edit.focus(); };
    box.querySelector('[data-cancel]').onclick = close;
    form.onsubmit = safe(async () => {
      const result = await api('/me/handle', 'PATCH', {handle: input.value.trim()});
      display.textContent = result.handle;
      close();
      onChange?.(result.handle);
      toast(tr('আইডি পরিবর্তন হয়েছে', 'Username saved'));
    });
  }

  function findAccount(box, role, nextForm, english = false) {
    const tr = (bn, en) => english ? en : bn;
    const teacher = role === 'teacher';
    const label = teacher ? tr('শিক্ষকের আইডি', 'Teacher username') : tr('শিক্ষার্থীর আইডি', 'Student username');
    box.innerHTML = `<form class="handle-search">
        <label>${label}<input name="handle" placeholder="${teacher ? '@rahman.sir' : '@tasnim_10'}" required
          maxlength="48" autocapitalize="none" autocomplete="off" spellcheck="false" dir="ltr"></label>
        <button type="submit">${icon('search')}${tr('খুঁজুন', 'Find')}</button>
      </form>
      <div class="handle-result" role="status" aria-live="polite"></div>`;
    const search = box.querySelector('form'), input = search.elements.handle;
    const preview = box.querySelector('.handle-result');
    let match = null;
    const clear = () => {
      match = null;
      preview.replaceChildren();
      nextForm.hidden = true;
      nextForm.reset();
    };
    input.oninput = clear;
    clear();
    search.onsubmit = safe(async () => {
      clear();
      const handle = input.value.trim();
      try {
        const result = await api('/connections/lookup', 'POST', {role, handle});
        if (handle !== input.value.trim()) return;
        match = result;
        input.value = result.handle;
        const subjects = (result.subjects || []).map(s => esc(SUBJECT[s] || s)).join(', ');
        preview.innerHTML = `<div class="handle-person"><strong>${esc(result.name)}</strong>
          <span dir="ltr">${esc(result.handle)}</span>${subjects ? `<small>${subjects}</small>` : ''}</div>`;
        nextForm.hidden = false;
        const bar = $('bottomNav');
        const limit = bar && getComputedStyle(bar).position === 'fixed' ? bar.getBoundingClientRect().top : innerHeight;
        if (nextForm.getBoundingClientRect().bottom > limit - 12) {
          search.scrollIntoView({block: 'start', behavior: 'instant'});
        }
      } catch (err) {
        if (err.session) throw err;
        if (handle === input.value.trim()) preview.textContent = err.message;
      }
    });
    return () => {
      if (!match) throw new Error(tr('আগে আইডি দিয়ে খুঁজুন।', 'Find the account first.'));
      return { [role + '_handle']: match.handle, expected_user_id: match.user_id };
    };
  }

  // Animated 3-card portal identity strip at the top of <main> so anyone immediately knows
  // whether they are viewing Student, Teacher, or School Admin.
  const PORTAL_ROLES = [
    {
      key: 'student',
      en: 'Student',
      bn: 'শিক্ষার্থী পোর্টাল',
      shortBn: 'শিক্ষার্থী',
      icon: '<path d="M2 9l10-5 10 5-10 5L2 9Zm4 2.5V16c0 1.7 2.7 3 6 3s6-1.3 6-3v-4.5"/>',
    },
    {
      key: 'teacher',
      en: 'Teacher',
      bn: 'শিক্ষক পোর্টাল',
      shortBn: 'শিক্ষক',
      icon: '<rect x="3" y="4" width="18" height="12" rx="2"/><path d="M8 20h8M12 16v4M7 9h6M7 12h4"/>',
    },
    {
      key: 'admin',
      en: 'School Admin',
      bn: 'স্কুল অ্যাডমিন',
      shortBn: 'স্কুল অ্যাডমিন',
      icon: '<path d="M3 21h18M5 21V9l7-5 7 5v12M9 21v-6h6v6M9 11h.01M15 11h.01"/>',
    },
  ];

  let demoStatusPromise = null;
  function checkDemoMode() {
    if (!demoStatusPromise) {
      demoStatusPromise = fetch(base + '/api/demo/status')
        .then(r => (r.ok ? r.json() : {demo: false, can_reset: false}))
        .catch(() => ({demo: false, can_reset: false}));
    }
    return demoStatusPromise;
  }

  async function resetDemo(btn, {reload = true, onDone = null} = {}) {
    const ok = confirm(
      'ডেমো রিসেট করে আগের অবস্থায় ফিরিয়ে আনবেন?\n\n' +
      'টিচারের তৈরি নতুন প্রশ্ন ও পরীক্ষা, শিক্ষার্থীর দেওয়া উত্তর, পরামর্শ ও সতর্কতা মুছে শুরুর অবস্থায় ফিরবে। ' +
      'সব SSC ও HSC পাঠ্যবইয়ের ডেটা অক্ষুণ্ণ থাকবে।'
    );
    if (!ok) return null;
    const origHtml = btn ? btn.innerHTML : '';
    if (btn) {
      btn.disabled = true;
      btn.setAttribute('aria-busy', 'true');
      btn.innerHTML = '<i class="reset-spin" aria-hidden="true">↻</i> রিসেট হচ্ছে...';
    }
    try {
      const res = await api('/api/demo/reset', 'POST', {});
      localStorage.removeItem('bondhu_exam_import');
      toast('✅ ডেমো আগের অবস্থায় রিসেট হয়েছে! (নতুন প্রশ্ন/উত্তর মুছে গেছে)');
      if (typeof onDone === 'function') await onDone(res);
      if (reload) setTimeout(() => location.reload(), 650);
      return res;
    } catch (e) {
      toast(e.message || 'ডেমো রিসেট করা যায়নি।', true);
      return null;
    } finally {
      if (btn && !reload) {
        btn.disabled = false;
        btn.removeAttribute('aria-busy');
        btn.innerHTML = origHtml;
      }
    }
  }

  function ensureDemoResetBar(strip) {
    if (!strip || !strip.parentNode) return;
    checkDemoMode().then(st => {
      if (!st || !st.demo || !st.can_reset) return;
      if ($('portalDemoResetBar')) return;
      const bar = document.createElement('div');
      bar.id = 'portalDemoResetBar';
      bar.className = 'demo-reset-bar';
      bar.innerHTML = `<span><strong>ডেমো মোড:</strong> নতুন তৈরি প্রশ্ন, উত্তর, পরামর্শ ও সতর্কতা মুছে শুরুর অবস্থায় ফিরতে রিসেট চাপুন।</span>
        <button type="button" class="demo-reset-btn" id="portalDemoResetBtn"><i class="reset-spin" aria-hidden="true">↻</i> ডেমো রিসেট করুন</button>`;
      strip.insertAdjacentElement('afterend', bar);
      const btn = bar.querySelector('#portalDemoResetBtn');
      if (btn) btn.onclick = () => resetDemo(btn, {reload: true});
    });
  }

  function portalBanner(activeRole, {name = '', context = '', handle = ''} = {}) {
    const role = PORTAL_ROLES.find(r => r.key === activeRole) ? activeRole : 'student';
    document.body.dataset.portalRole = role;
    const active = PORTAL_ROLES.find(r => r.key === role);
    const meta = [name, handle, context].filter(Boolean).join(' · ');

    // Update sidebar brand subtitle to unmistakably show the active role
    const brandSub = document.querySelector('.side .brand small');
    if (brandSub) {
      brandSub.textContent = `${active.en} · ${active.shortBn}`;
      brandSub.classList.add('role-pill-sub');
    }

    // Update browser tab title so switching tabs on Demo Day is instant
    document.title = `Bondhu · ${active.en}${meta ? ' — ' + meta : ''}`;

    const main = document.querySelector('#app main');
    if (!main) return;
    let strip = $('portalBanner');
    if (!strip) {
      strip = document.createElement('div');
      strip.id = 'portalBanner';
      strip.className = 'portal-id-strip';
      strip.setAttribute('aria-label', 'Portal identity');
      main.prepend(strip);
    }
    strip.innerHTML = PORTAL_ROLES.map(r => {
      const on = r.key === role;
      return `<div class="pid-card pid-card--${r.key}${on ? ' is-active' : ''}"${on ? ' aria-current="true"' : ''}>
        <div class="pid-icon" aria-hidden="true"><svg viewBox="0 0 24 24" width="${on ? 23 : 20}" height="${on ? 23 : 20}" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round">${r.icon}</svg></div>
        <div class="pid-body">
          <div class="pid-title-row">
            <span class="pid-role-en">${esc(r.en)}</span>
            ${on ? `<span class="pid-live"><i></i>Active</span>` : ''}
            <span class="pid-role-bn">${esc(on ? r.bn : r.shortBn)}</span>
          </div>
          ${on && meta ? `<span class="pid-meta">${esc(meta)}</span>` : ''}
        </div>
      </div>`;
    }).join('');
    ensureDemoResetBar(strip);
  }

  return {identity, attachHandleCheck, findAccount, portalBanner, resetDemo, checkDemoMode, PORTAL_ROLES, priorityStars, priorityLevel, icon, avatar, ring, masteryTone, $, esc, bn, api, toast, safe, when, day, today, fromLocalInput, toLocalInput, STATUS, badge, SUBJECT, KIND, authForm, signOut, token, setToken, sessionKey,
    skeleton, errorState, reveal, countUp, reduced};
})();
