/* Bondhu first-visit intro: an interactive 5-step walkthrough.
   - Web layout (wide screens): text on the left, a live demo card on the right.
   - Phone layout (narrow screens or the app's Phone preview): demo on top, a bottom sheet with the text.
   It advances by itself like a short film until the person taps, then they drive it:
   tap the demo / Next / a step bar, choose photo or voice, ← → keys, Esc or "এড়িয়ে যাও" to skip.
   Plays once automatically (localStorage); replay with window.BondhuIntro.play(). */
(function () {
  'use strict';

  const SEEN_KEY = 'bondhu_intro_seen_v1';
  // Both questions are answered by the real local solver (/ask, problem type phy_force) with exactly
  // the steps shown in step 3 below, so the intro shows what the app really does.
  const QUESTIONS = {
    voice: ['৫', 'কেজি', 'ভরের', 'বস্তুতে', '২০', 'নিউটন', 'বল', 'দিলে', 'ত্বরণ', 'কত', 'হবে?'],
    text: ['৫', 'কেজি', 'ভরের', 'বস্তুতে', '২০', 'নিউটন', 'বল', 'দিলে', 'ত্বরণ', 'কত', 'হবে?'],
    photo: ['৫', 'কেজি', 'ভরের', 'একটি', 'বস্তুর', 'উপর', '২০', 'নিউটন', 'বল', 'প্রয়োগ', 'করা', 'হলো।', 'বস্তুটির', 'ত্বরণ', 'নির্ণয়', 'করো।']
  };
  const NUMBERS = new Set(['৫', '২০']);
  const REVEALS = 7;
  const PHONE_MAX_WIDTH = 900;

  // Text for each step. Step 2 depends on whether the person chose photo or voice.
  const COPY = [
    { kicker: 'স্বাগতম', title: 'পড়ার পথে, পাশে বন্ধু।', text: 'কোনো অঙ্ক আটকে গেলে লিখে, ছবি দিয়ে বা মুখে বলে জিজ্ঞেস করো। বন্ধু আগে হিন্ট দেবে, তারপর ধাপে ধাপে সমাধান।', next: 'শুরু করি →', ms: 3800 },
    { kicker: 'ধাপ ১ · প্রশ্ন করো', title: 'আজ কোন প্রশ্নটা আটকে আছে?', text: 'চ্যাটের নিচের বার থেকে লিখে, 📷 ছবি দিয়ে বা 🎙 মুখে বলে। একটা বেছে নাও।', next: 'পরের ধাপ →', ms: 3600 },
    {
      voice: { kicker: 'ধাপ ২ · বন্ধু শুনছে', title: 'মুখে বলো, বন্ধু লিখে নেবে', text: 'Live বা 🎙 বাটন চেপে বাংলা বা ইংরেজিতে প্রশ্নটা বলো। (Chrome বা Edge ব্রাউজারে)' },
      photo: { kicker: 'ধাপ ২ · বন্ধু পড়ছে', title: 'ছবি দাও, বন্ধু পড়ে নেবে', text: 'বই বা খাতার ছবি তোলো বা পেস্ট করো। বন্ধু লেখাটা পড়ে দেখায়, তুমি মিলিয়ে নিয়ে পাঠাও।' },
      text: { kicker: 'ধাপ ২ · লিখে পাঠাও', title: 'যেভাবে মনে আসে, লিখে ফেলো', text: 'বাংলা বা ইংরেজিতে প্রশ্নটা লিখে পাঠাও। বইয়ের ভাষায় না লিখলেও চলবে।' },
      next: 'উত্তর দেখি →', ms: 0
    },
    { kicker: 'ধাপ ৩ · সমাধান', title: 'আগে হিন্ট, তারপর ধাপে ধাপে', text: 'সূত্রটা হলুদ বক্সে। উত্তর SymPy দিয়ে যাচাই করা, সাথে NCTB বইয়ের অধ্যায় আর পৃষ্ঠা। ভুল মনে হলে 🚩 রিপোর্ট করা যায়।', next: 'পরের ধাপ →', ms: 0 },
    { kicker: 'সব প্রস্তুত', title: 'বন্ধু বোঝে তোমাকে', text: 'অনুশীলন, সৃজনশীল প্রশ্ন আর প্রতিদিনের প্ল্যানও আছে। চলো শুরু করি।', next: 'বন্ধুর সাথে শুরু করো →', ms: 0 }
  ];
  const LAST = COPY.length - 1;

  let overlay = null;
  let step = 0;
  let choice = 'voice';
  let auto = true;
  let still = false;
  let stepTimers = [];
  let typed = 0;
  let revealed = 0;
  let lastFocus = null;
  let closing = false;

  function store(fn) { try { return fn(); } catch (e) { return null; } }
  function hasSeen() { return store(() => localStorage.getItem(SEEN_KEY) === '1') === true; }
  function markSeen() { store(() => localStorage.setItem(SEEN_KEY, '1')); }
  function reset() { store(() => localStorage.removeItem(SEEN_KEY)); }
  function reducedMotion() { return !!(window.matchMedia && window.matchMedia('(prefers-reduced-motion: reduce)').matches); }

  const $ = (sel) => overlay.querySelector(sel);
  const $$ = (sel) => [...overlay.querySelectorAll(sel)];
  function later(ms, fn) { stepTimers.push(setTimeout(fn, still ? 0 : ms)); }
  function clearStepTimers() { stepTimers.forEach(clearTimeout); stepTimers = []; }

  function markup() {
    return `
      <div class="bi-bg" aria-hidden="true"><i></i><i></i><i></i></div>
      <header class="bi-top">
        <div class="bi-brand"><img src="bondhu-logo.png" alt="" /><div><strong>বন্ধু</strong><small>বন্ধু বোঝে তোমাকে</small></div></div>
        <div class="bi-segs" role="tablist" aria-label="ইন্ট্রোর ধাপ">
          ${COPY.map((_, i) => `<button type="button" class="bi-seg" data-bi-go="${i}" aria-label="ধাপ ${i + 1}"><i><b></b></i></button>`).join('')}
        </div>
        <button type="button" class="bi-skip" data-bi-skip>এড়িয়ে যাও ✕</button>
      </header>

      <main class="bi-main">
        <section class="bi-copy">
          <div class="bi-copy-inner" aria-live="polite">
            <div class="bi-kicker" data-bi="kicker"></div>
            <h2 class="bi-title" data-bi="title"></h2>
            <p class="bi-text" data-bi="text"></p>
          </div>
          <div class="bi-nav">
            <button type="button" class="bi-back" data-bi-back aria-label="আগের ধাপ">←</button>
            <button type="button" class="bi-next" data-bi-next></button>
          </div>
          <div class="bi-keys"><kbd>→</kbd> পরের ধাপ &nbsp; <kbd>←</kbd> আগের &nbsp; <kbd>Esc</kbd> এড়িয়ে যাও</div>
        </section>

        <section class="bi-stage" data-bi-stage tabindex="0" aria-label="ডেমো: ট্যাপ করে এগিয়ে যাও">
          <div class="bi-view bi-v0" data-bi-view="0">
            <div class="bi-hero"><img src="bondhu-hero.jpg" alt="বন্ধু রোবট আর এক শিক্ষার্থী একসাথে বই পড়ছে" /></div>
            <span class="bi-chip c1">📷 ছবি তুলে প্রশ্ন</span>
            <span class="bi-chip c2">🎙️ মুখে বলে প্রশ্ন</span>
            <span class="bi-chip c3">📐 সূত্রসহ সমাধান</span>
            <span class="bi-chip c4">✓ SymPy দিয়ে যাচাই</span>
            <span class="bi-tapnote">ট্যাপ করো →</span>
          </div>

          <div class="bi-view bi-v1" data-bi-view="1">
            <div class="bi-hello">💬 Ask Bondhu</div>
            <div class="bi-q">আজ কোন প্রশ্নটা আটকে আছে?</div>
            <div class="bi-opts">
              <button type="button" class="bi-opt" data-bi-choice="text"><span class="bi-ico">⌨️</span><span><b>টাইপ করে লেখো</b><small>বাংলা বা ইংরেজিতে</small></span></button>
              <button type="button" class="bi-opt" data-bi-choice="photo"><span class="bi-ico">📷</span><span><b>প্রশ্নের ছবি দাও</b><small>ছবি তোলো বা পেস্ট করো, লেখাটা মিলিয়ে পাঠাও</small></span></button>
              <button type="button" class="bi-opt" data-bi-choice="voice"><span class="bi-ico">🎙️</span><span><b>মুখে বলে জিজ্ঞেস করো</b><small>Live বা 🎙 বাটন, বাংলা বা ইংরেজিতে</small></span></button>
            </div>
            <div class="bi-inputbar"><span class="bi-cam">📷</span><span>যেকোনো প্রশ্ন লেখো, ছবি দাও…</span><span class="bi-cam">🎙</span><span class="bi-live">Live</span><span class="bi-micbtn">↑</span></div>
          </div>

          <div class="bi-view bi-v2" data-bi-view="2">
            <div class="bi-orb-wrap" data-bi="orb"><span class="bi-ring"></span><span class="bi-ring"></span><span class="bi-ring"></span><div class="bi-orb"></div></div>
            <div class="bi-photo" data-bi="photo" hidden>
              <span class="bi-corner a"></span><span class="bi-corner b"></span><span class="bi-corner c"></span><span class="bi-corner d"></span>
              <em>খাতার ছবি</em>
              ৭। ৫ কেজি ভরের একটি বস্তুর উপর ২০ নিউটন বল প্রয়োগ করা হলো। বস্তুটির ত্বরণ নির্ণয় করো।
            </div>
            <div class="bi-state"><span class="bi-bars"><i></i><i></i><i></i><i></i></span><span data-bi="state">শুনছি…</span></div>
            <div class="bi-asked" data-bi="asked"></div>
            <span class="bi-tapnote">ট্যাপ করো →</span>
          </div>

          <div class="bi-view bi-v3" data-bi-view="3">
            <div class="bi-chat-head"><img src="bondhu-logo.png" alt="" /><span><b>Ask Bondhu</b><small>SSC পদার্থবিজ্ঞান, বল</small></span></div>
            <div class="bi-thread" data-bi="thread">
              <div class="bi-u bi-r" data-bi-rv="1"><small data-bi="via">🎙️ ভয়েস মেসেজ</small><span data-bi="utext"></span></div>
              <div class="bi-a bi-r" data-bi-rv="2">
                <div class="bi-engine">✦ বন্ধু ইঞ্জিন</div>
                <div class="bi-dots" data-bi="dots"><i></i><i></i><i></i></div>
                <div class="bi-body" data-bi="body" hidden>
                  <div class="step-card bi-r" data-bi-rv="3">
                    <div class="step-card-head">🧩 বল, ভর ও ত্বরণ (ঘর্ষণসহ)</div>
                    <div><strong>💡 হিন্ট:</strong> লব্ধি বল = প্রযুক্ত বল − ঘর্ষণ বল = ma</div>
                  </div>
                  <div class="step-card bi-steps bi-r" data-bi-rv="4">
                    <div class="bi-summary">🪜 ধাপে ধাপে সমাধান ও উত্তর দেখো</div>
                    <div style="margin-top:6px;">
                      <div style="margin-bottom:4px;">দেওয়া আছে: ভর m = ৫ কেজি, প্রযুক্ত বল F = ২০ নিউটন</div>
                      <div style="margin-bottom:4px;">ধ্রুবক: f = ০ নিউটন</div>
                      <div style="margin-bottom:4px;">নির্ণেয়: ত্বরণ a</div>
                      <div class="bi-r bi-formula" data-bi-rv="5" style="margin:6px 0;padding:8px 11px;background:#FEF3C7;border:1.5px solid #F59E0B;border-left:5px solid #D97706;border-radius:9px;">
                        <div style="font-size:.875rem;font-weight:700;color:#92400E;letter-spacing:0;margin-bottom:2px;">📐 সূত্র</div>
                        <div style="font-size:14.5px;font-weight:700;color:#78350F;">F − f = ma</div>
                      </div>
                      <div class="bi-r" data-bi-rv="6">
                        <div style="margin-bottom:4px;">মান বসিয়ে: ২০ = ৫ × a</div>
                        <div style="margin-bottom:4px;">∴ a = ৪ মি/সে²</div>
                        <div class="eval-verdict eval-verdict--ok" style="margin-top:6px;"><strong>✅ ত্বরণ a = ৪ মি/সে²</strong></div>
                        <div class="verified-code" style="margin-top:6px;">যাচাই করেছে: SymPy</div>
                      </div>
                    </div>
                  </div>
                  <div class="bi-r bi-foot" data-bi-rv="7">
                    <span class="mini-pill" style="font-size:.875rem;display:inline-block;">📖 NCTB: পদার্থবিজ্ঞান (৯ম-১০ম), অধ্যায় ৩: বল, পৃষ্ঠা ৯০</span>
                    <span class="report-flag-btn">🚩 ভুল রিপোর্ট</span>
                  </div>
                </div>
              </div>
            </div>
            <span class="bi-tapnote">ট্যাপ করো →</span>
          </div>

          <div class="bi-view bi-v4" data-bi-view="4">
            <img src="bondhu-logo.png" alt="" />
            <h3>বন্ধু বোঝে তোমাকে</h3>
            <p>তোমার পড়ার সাথী প্রস্তুত</p>
            <div class="bi-ticks">
              <span><b>✓</b> লিখে, ছবি দিয়ে বা মুখে বলে প্রশ্ন</span>
              <span><b>✓</b> হিন্ট, সূত্র আর ধাপে ধাপে সমাধান</span>
              <span><b>✓</b> অনুশীলন আর প্রতিদিনের প্ল্যান</span>
            </div>
          </div>
        </section>
      </main>`;
  }

  /* ---------- layout ---------- */
  function applyLayout() {
    if (!overlay) return;
    const inFrame = document.body.classList.contains('phone-mode');
    const w = inFrame ? overlay.clientWidth : window.innerWidth;
    const h = inFrame ? overlay.clientHeight : window.innerHeight;
    const phone = inFrame || w < PHONE_MAX_WIDTH;
    overlay.classList.toggle('bi-is-phone', phone);
    overlay.classList.toggle('bi-is-web', !phone);
    overlay.classList.toggle('bi-short', phone && h < 680);
  }

  /* ---------- copy + progress ---------- */
  function copyFor(i) {
    const c = COPY[i];
    return i === 2 ? Object.assign({}, c[choice] || c.voice, { next: c.next }) : c;
  }
  function paintCopy(instant) {
    const c = copyFor(step);
    const inner = $('.bi-copy-inner');
    const write = () => {
      $('[data-bi="kicker"]').textContent = c.kicker;
      $('[data-bi="title"]').textContent = c.title;
      $('[data-bi="text"]').textContent = c.text;
      inner.classList.remove('bi-swap');
    };
    $('[data-bi-next]').textContent = c.next;
    $('[data-bi-back]').disabled = step === 0;
    if (instant || still) { write(); return; }
    inner.classList.add('bi-swap');
    setTimeout(write, 220);
  }
  function paintSegs(ms) {
    overlay.style.setProperty('--bi-dur', `${ms || 4000}ms`);
    $$('.bi-seg').forEach((s, i) => {
      s.classList.toggle('bi-done', i < step);
      s.classList.remove('bi-cur');
      s.setAttribute('aria-current', i === step ? 'step' : 'false');
    });
    const cur = $(`.bi-seg[data-bi-go="${step}"]`);
    void cur.offsetWidth; // restart the fill animation
    cur.classList.add('bi-cur');
  }
  function setAuto(on) {
    auto = on;
    overlay.classList.toggle('bi-auto', on && !still);
  }

  /* ---------- steps ---------- */
  function goTo(n, dir) {
    if (!overlay) return;
    n = Math.max(0, Math.min(LAST, n));
    clearStepTimers();
    const back = dir === 'back' || n < step;
    step = n;
    $$('.bi-view').forEach((v) => {
      const i = Number(v.dataset.biView);
      v.classList.toggle('bi-on', i === n);
      v.classList.toggle('bi-prev', back ? i > n : i < n);
    });
    paintCopy();
    enter[n]();
    const ms = autoDelay(n);
    paintSegs(ms);
    if (auto && ms && n < LAST) later(ms, () => goTo(step + 1));
  }
  function autoDelay(n) {
    if (n === 2) return 700 + QUESTIONS[choice].length * 170 + 1300;
    if (n === 3) return 3700 + 2400;
    return COPY[n].ms || 0;
  }

  const enter = [
    () => {},
    () => {
      $$('.bi-opt').forEach((o) => o.classList.remove('bi-hint', 'bi-picked'));
      later(1300, () => { const v = $('.bi-opt[data-bi-choice="voice"]'); if (v) v.classList.add('bi-hint'); });
      // In autoplay the demo "taps" the voice card just before moving on.
      if (auto) later(3100, () => $('.bi-opt[data-bi-choice="voice"]').classList.add('bi-picked'));
    },
    () => {
      const v2 = $('.bi-v2');
      const words = QUESTIONS[choice];
      $('[data-bi="orb"]').hidden = choice !== 'voice';
      $('[data-bi="photo"]').hidden = choice !== 'photo';
      const asked = $('[data-bi="asked"]');
      asked.classList.toggle('bi-asked--box', choice === 'text');
      asked.innerHTML = words.map((w) => `<span class="bi-w${NUMBERS.has(w) ? ' bi-num' : ''}">${w}</span>`).join(' ');
      $('[data-bi="via"]').textContent = { voice: '🎙️ ভয়েস মেসেজ', photo: '📷 ছবির প্রশ্ন', text: '⌨️ লেখা প্রশ্ন' }[choice];
      $('[data-bi="utext"]').textContent = words.join(' ');
      v2.classList.remove('bi-thinking');
      v2.classList.add('bi-listening');
      $('[data-bi="state"]').textContent = { voice: 'শুনছি…', photo: 'ছবির লেখা পড়ছি…', text: 'লিখছ…' }[choice];
      typed = 0;
      words.forEach((_, i) => later(700 + i * 170, typeOne));
    },
    () => {
      revealed = 0;
      $$('.bi-v3 [data-bi-rv]').forEach((n) => n.classList.remove('bi-show'));
      $('[data-bi="dots"]').hidden = false;
      $('[data-bi="body"]').hidden = true;
      [250, 700, 1500, 2050, 2700, 3200, 3700].forEach((t) => later(t, revealOne));
    },
    () => { $('[data-bi-next]').focus({ preventScroll: true }); }
  ];

  function typeOne() {
    const words = $$('.bi-asked .bi-w');
    if (typed >= words.length) return;
    words[typed].classList.add('bi-show');
    typed += 1;
    if (typed === words.length) {
      const v2 = $('.bi-v2');
      v2.classList.remove('bi-listening');
      v2.classList.add('bi-thinking');
      $('[data-bi="state"]').textContent = { voice: 'বুঝে নিয়েছি, পাঠাচ্ছি…', photo: 'লেখাটা মিলিয়ে নাও, তারপর পাঠাও', text: 'পাঠানো হলো' }[choice];
    }
  }
  function revealOne() {
    revealed += 1;
    if (revealed === 3) { $('[data-bi="dots"]').hidden = true; $('[data-bi="body"]').hidden = false; }
    const n = $(`.bi-v3 [data-bi-rv="${revealed}"]`);
    if (n) n.classList.add('bi-show');
    const th = $('[data-bi="thread"]');
    if (th) th.scrollTo({ top: th.scrollHeight, behavior: still ? 'auto' : 'smooth' });
  }

  /* ---------- interaction ---------- */
  function takeControl() {
    if (auto) { setAuto(false); clearStepTimers(); paintSegs(); }
  }
  function next() {
    if (step >= LAST) { close(); return; }
    goTo(step + 1);
  }
  // Tapping the demo first finishes what is playing in it, then moves on.
  function stageTap() {
    const wasAuto = auto;
    takeControl();
    const total = QUESTIONS[choice].length;
    if (step === 2 && typed < total) { clearStepTimers(); while (typed < total) typeOne(); return; }
    if (step === 3 && revealed < REVEALS) { clearStepTimers(); while (revealed < REVEALS) revealOne(); return; }
    if (step === 1 && !wasAuto) { choose('voice'); return; }
    next();
  }
  function choose(kind) {
    takeControl();
    clearStepTimers();
    choice = QUESTIONS[kind] ? kind : 'voice';
    $$('.bi-opt').forEach((o) => o.classList.remove('bi-hint', 'bi-picked'));
    const picked = $(`.bi-opt[data-bi-choice="${choice}"]`);
    if (picked) picked.classList.add('bi-picked');
    later(260, () => goTo(2));
  }

  function onClick(e) {
    const t = e.target;
    if (t.closest('[data-bi-skip]')) { close(); return; }
    if (t.closest('[data-bi-next]')) { takeControl(); next(); return; }
    if (t.closest('[data-bi-back]')) { takeControl(); goTo(step - 1, 'back'); return; }
    const seg = t.closest('[data-bi-go]');
    if (seg) { takeControl(); goTo(Number(seg.dataset.biGo)); return; }
    const opt = t.closest('[data-bi-choice]');
    if (opt) { choose(opt.dataset.biChoice); return; }
    if (t.closest('[data-bi-stage]')) stageTap();
  }

  function onKey(e) {
    if (!overlay) return;
    const onButton = document.activeElement && document.activeElement.tagName === 'BUTTON' && overlay.contains(document.activeElement);
    if (e.key === 'Escape') { e.preventDefault(); close(); return; }
    if (e.key === 'ArrowRight' || e.key === 'PageDown') { e.preventDefault(); takeControl(); next(); return; }
    if (e.key === 'ArrowLeft' || e.key === 'PageUp') { e.preventDefault(); takeControl(); goTo(step - 1, 'back'); return; }
    if ((e.key === 'Enter' || e.key === ' ') && !onButton) { e.preventDefault(); stageTap(); return; }
    if (e.key === 'Tab') {
      const items = [...overlay.querySelectorAll('button, [tabindex="0"]')].filter((b) => !b.disabled && b.offsetParent !== null && !b.closest('.bi-view:not(.bi-on)'));
      if (!items.length) return;
      const i = items.indexOf(document.activeElement);
      e.preventDefault();
      items[(i + (e.shiftKey ? items.length - 1 : 1) + (i < 0 && e.shiftKey ? 1 : 0)) % items.length].focus();
    }
  }

  /* ---------- open / close ---------- */
  function close() {
    if (!overlay || closing) return;
    closing = true;
    clearStepTimers();
    markSeen();
    const el = overlay;
    el.classList.remove('bi-in');
    el.classList.add('bi-out');
    document.removeEventListener('keydown', onKey, true);
    window.removeEventListener('resize', applyLayout);
    setTimeout(() => {
      el.remove();
      if (overlay === el) overlay = null;
      closing = false;
      if (lastFocus && document.contains(lastFocus)) lastFocus.focus();
      document.dispatchEvent(new CustomEvent('bondhu:intro-closed'));
    }, 480);
  }

  function play() {
    if (overlay) { clearStepTimers(); overlay.remove(); overlay = null; closing = false; document.removeEventListener('keydown', onKey, true); }
    lastFocus = document.activeElement;
    markSeen();
    still = reducedMotion();
    step = 0;
    choice = 'voice';
    overlay = document.createElement('div');
    overlay.className = 'bi-overlay';
    overlay.setAttribute('role', 'dialog');
    overlay.setAttribute('aria-modal', 'true');
    overlay.setAttribute('aria-label', 'বন্ধু পরিচিতি');
    overlay.setAttribute('translate', 'no');
    overlay.classList.add('notranslate');
    if (still) overlay.classList.add('bi-still');
    overlay.innerHTML = markup();
    // In the app's Phone preview the intro lives inside the phone frame.
    const frame = document.body.classList.contains('phone-mode') && document.querySelector('.app-workspace');
    if (frame) { overlay.classList.add('bi-in-frame'); frame.appendChild(overlay); } else document.body.appendChild(overlay);
    applyLayout();
    overlay.addEventListener('click', onClick);
    document.addEventListener('keydown', onKey, true);
    window.addEventListener('resize', applyLayout);
    setAuto(!still); // reduced motion: no autoplay, the person steps through
    void overlay.offsetWidth;
    overlay.classList.add('bi-in');
    goTo(0);
    paintCopy(true);
    $('[data-bi-next]').focus({ preventScroll: true });
  }

  function maybeAutoplay() {
    if (hasSeen()) return false;
    play();
    return true;
  }

  window.BondhuIntro = { play, close, maybeAutoplay, hasSeen, reset, SEEN_KEY };
})();

(() => {
  const stage = document.querySelector('.orbit-stage');
  if (!stage) return;
  stage.addEventListener('pointermove', e => {
    if(e.pointerType !== 'mouse' || matchMedia('(prefers-reduced-motion: reduce)').matches) return;
    const r = stage.getBoundingClientRect();
    stage.style.setProperty('--pitch', (0.5-(e.clientY-r.top)/r.height)*48+'deg');
    stage.style.setProperty('--yaw', ((e.clientX-r.left)/r.width-0.5)*60+'deg');
  });
  stage.addEventListener('pointerleave', () => {
    stage.style.removeProperty('--pitch');
    stage.style.removeProperty('--yaw');
  });
})();
