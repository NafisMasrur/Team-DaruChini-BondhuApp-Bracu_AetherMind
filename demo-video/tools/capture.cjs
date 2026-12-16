// Captures the real Bondhu screens used in the showcase video.
// Usage (from demo-video/):  node tools/capture.cjs [baseUrl] [only]
//   baseUrl  default http://127.0.0.1:8044 (a backend started on a COPY of backend/bondhu.db, see README)
//   only     optional comma list of shot groups: app,chat,photo,sims,practice,qmaker,student,college,tutor,parent
// Every screen comes from the running app and its seeded demo data (illustrative, not real students).
const {chromium} = require('playwright-core');
const fs = require('fs'), path = require('path');
const BASE = process.argv[2] || 'http://127.0.0.1:8044';
const ONLY = (process.argv[3] || '').split(',').filter(Boolean);
const OUT = path.join(__dirname, '..', 'assets', 'screens');
const CHROME = process.env.CHROME || 'C:/Program Files/Google/Chrome/Application/chrome.exe';
fs.mkdirSync(OUT, {recursive: true});
const VIEW = {width: 1600, height: 1000};
const want = g => !ONLY.length || ONLY.includes(g);
const wait = (p, ms) => p.waitForTimeout(ms);
const shot = async (p, name, opts = {}) => { await wait(p, 600); await p.screenshot({path: path.join(OUT, name + '.png'), ...opts}); console.log('  saved', name); };
const tab = async (p, label) => { await p.locator(`text="${label}"`).first().click({timeout: 6000}); await wait(p, 2200); };

async function context(b) {
  const ctx = await b.newContext({viewport: VIEW, deviceScaleFactor: 1.25, locale: 'bn-BD'});
  const p = await ctx.newPage();
  p.on('pageerror', e => console.log('  pageerror', e.message.slice(0, 120)));
  return [ctx, p];
}
async function openApp(p) {
  await p.goto(BASE + '/app', {waitUntil: 'networkidle'}); await wait(p, 1800);
  const gate = p.locator('text=লগইন ছাড়াই ঘুরে দেখুন');
  if (await gate.count()) { await gate.first().click(); await wait(p, 800); }
  const skip = p.locator('#btnSkipHome');
  if (await skip.isVisible().catch(() => false)) { await skip.click(); await wait(p, 1500); }
}
async function hideStudioBar(p) {   // the developer pills on top of the local preview are not part of the product
  await p.addStyleTag({content: '.studio-bar,.studio-top,#studioBar{display:none!important}'}).catch(() => {});
}
async function scrollThreadTo(p, selector, first = false) {
  await p.evaluate(([sel, first]) => { const els = document.querySelectorAll(sel); const el = first ? els[0] : els[els.length - 1]; if (el) el.scrollIntoView({block: 'start'}); }, [selector, first]);
  await wait(p, 500);
}
async function login(p, path, button) {
  await p.goto(BASE + path, {waitUntil: 'networkidle'}); await wait(p, 1200);
  await p.click(`button:has-text("${button}")`); await wait(p, 3200);
}

(async () => {
  const b = await chromium.launch({executablePath: CHROME});
  let ctx, p;

  if (want('app')) {   // home: today's plan, ranked by weakness and how often the chapter comes in board exams
    [ctx, p] = await context(b); await openApp(p); await hideStudioBar(p);
    await shot(p, 'app-home');
    await ctx.close();
  }

  if (want('chat')) {   // Ask Bondhu: a typed physics question, solved and checked by the rule engine (no AI key)
    [ctx, p] = await context(b); await openApp(p); await hideStudioBar(p);
    await p.click('.sb-item[data-view="voice"]'); await wait(p, 1200);
    await p.click('#btnNewChat').catch(() => {}); await wait(p, 600);
    await p.fill('#inpTextDoubt', 'একটি রোধের দুই প্রান্তে 12 V বিভব পার্থক্য দিলে 3 A তড়িৎ প্রবাহিত হয়। রোধ কত?');
    await p.click('#btnSendDoubt'); await wait(p, 9000);
    await scrollThreadTo(p, '#chatThread .msg-user, #chatThread .chat-msg.user, #chatThread [class*="user"]');
    await shot(p, 'chat-answer');
    const steps = p.locator('#chatThread summary:has-text("ধাপে ধাপে")').last();
    if (await steps.count()) { await steps.click(); await wait(p, 800); await steps.scrollIntoViewIfNeeded(); await p.evaluate(() => { const t = document.querySelector('#chatThread'); }); }
    await shot(p, 'chat-steps');
    await ctx.close();
  }

  if (want('photo')) {   // a photo of a printed question, read on this computer (local OCR), then solved
    [ctx, p] = await context(b); await openApp(p); await hideStudioBar(p);
    await p.click('.sb-item[data-view="voice"]'); await wait(p, 1200);
    await p.click('#btnNewChat').catch(() => {}); await wait(p, 600);
    await p.setInputFiles('#inpSnapFile', path.join(__dirname, '..', 'assets', 'sample-question-photo.jpg'));
    for (let i = 0; i < 60; i++) { await wait(p, 1000); if (await p.locator('#photoDraftText').count()) break; }
    await wait(p, 1200);
    await shot(p, 'photo-read');
    const send = p.locator('#btnPhotoSolve, button:has-text("সমাধান করো")').first();
    if (await send.count()) { await send.click(); await wait(p, 9000); }
    await scrollThreadTo(p, '#chatThread img');   // the last picture is the matched video, at the end of the answer
    await shot(p, 'photo-answer-end');            // board importance line, a same-type practice question, a matched video
    await scrollThreadTo(p, '#chatThread img', true);
    await shot(p, 'photo-answer');
    await ctx.close();
  }

  if (want('sims')) {   // simulation lab: move a slider, the result changes
    [ctx, p] = await context(b);
    await p.goto(BASE + '/sims.html', {waitUntil: 'networkidle'}); await wait(p, 1800);
    const setRange = async (i, v) => p.evaluate(([i, v]) => { const r = document.querySelectorAll('input[type=range]')[i]; if (!r) return; r.value = v; r.dispatchEvent(new Event('input', {bubbles: true})); r.dispatchEvent(new Event('change', {bubbles: true})); }, [i, v]);
    await shot(p, 'sim-incline-1');
    await setRange(0, 35); await shot(p, 'sim-incline-2');
    await setRange(0, 50); await shot(p, 'sim-incline-3');
    await p.click('button:has-text("উচ্চতা")'); await wait(p, 1500);
    await shot(p, 'sim-height-1');
    await setRange(0, 60); await shot(p, 'sim-height-2');
    await p.click('button:has-text("সিরিজ")'); await wait(p, 1500);
    await shot(p, 'sim-ohm');
    await ctx.close();
  }

  if (want('practice')) {   // open self practice: a short mock exam, then the progress bar and "what next" list
    [ctx, p] = await context(b);
    await p.goto(BASE + '/practice', {waitUntil: 'networkidle'}); await wait(p, 1500);
    await shot(p, 'practice-before');
    await p.click('button:has-text("মক পরীক্ষা দাও")'); await wait(p, 1500);
    await shot(p, 'mock-setup');
    await p.locator('button:has-text("শুরু করো")').last().click(); await wait(p, 2500);
    await shot(p, 'mock-running');
    // answer every question with its first option (a realistic mixed score), then submit
    const radios = await p.$$('input[type=radio]');
    const seen = new Set();
    for (const r of radios) { const n = await r.getAttribute('name'); if (seen.has(n)) continue; seen.add(n); await r.check({force: true}).catch(() => {}); }
    const done = p.locator('button:has-text("জমা"), button:has-text("শেষ")').last();
    if (await done.count()) { await done.click(); await wait(p, 1200); }
    const confirm = p.locator('dialog button:has-text("জমা"), .modal button:has-text("জমা")');
    if (await confirm.count()) { await confirm.first().click().catch(() => {}); await wait(p, 1200); }
    await wait(p, 1800);
    await shot(p, 'mock-result');
    await p.goto(BASE + '/practice', {waitUntil: 'networkidle'}); await wait(p, 1800);
    await shot(p, 'practice-after');
    await ctx.close();
  }

  if (want('qmaker')) {
    [ctx, p] = await context(b);
    await p.goto(BASE + '/practice', {waitUntil: 'networkidle'}); await wait(p, 1500);
    await p.click('button:has-text("প্রশ্ন তৈরি করো")'); await wait(p, 1800);
    await shot(p, 'qmaker');
    await p.goto(BASE + '/questions.html?mode=student', {waitUntil: 'networkidle'}); await wait(p, 1800);
    await shot(p, 'qbank');
    await ctx.close();
  }

  if (want('student')) {   // Tasnim (demo student): one account, school + coaching + private teachers
    [ctx, p] = await context(b); await login(p, '/student', 'তাসনিম');
    await shot(p, 'student-home');
    await tab(p, 'পরীক্ষা'); await shot(p, 'student-exams');
    await tab(p, 'লার্নিং পাসপোর্ট'); await shot(p, 'student-passport');
    await tab(p, 'আমার শিক্ষকবৃন্দ'); await shot(p, 'student-teachers');
    await tab(p, 'আমার প্রতিষ্ঠান'); await shot(p, 'student-institution');
    await ctx.close();
  }

  if (want('college')) {   // the school's view: heatmap, help requests, consultation and reassessment
    [ctx, p] = await context(b); await login(p, '/college', 'Demo Teacher');
    await shot(p, 'college-overview');
    await p.evaluate(() => { const h = [...document.querySelectorAll('h2,h3')].find(x => /হিটম্যাপ/.test(x.textContent)); if (h) h.scrollIntoView({block: 'start'}); });
    await shot(p, 'college-heatmap');
    await tab(p, 'শিক্ষার্থী সহায়তা'); await shot(p, 'college-requests');
    await tab(p, 'পরামর্শ ও পুনঃমূল্যায়ন'); await shot(p, 'college-consult');
    await p.evaluate(() => { const h = [...document.querySelectorAll('h2,h3,h4,summary,div')].find(x => /^সম্পন্ন ও বাতিল/.test(x.textContent.trim())); if (h) h.scrollIntoView({block: 'start'}); });
    const ok = p.locator('text=/আগে.*পরে|৩০%.*৮০%|পুনঃমূল্যায়নের ফল/').first();
    await shot(p, 'college-consult-done');
    await tab(p, 'একাডেমিক বিশ্লেষণ'); await shot(p, 'college-analysis');
    await ctx.close();
  }

  if (want('tutor')) {   // a private tutor (আহমেদ স্যার, demo) uses the same teacher portal
    [ctx, p] = await context(b);
    await p.goto(BASE + '/teacher', {waitUntil: 'networkidle'}); await wait(p, 1200);
    await p.fill('input[type=tel], input[name=phone]', '01811000002');
    await p.fill('input[type=password], input[name=pin]', '1234');
    await p.click('button:has-text("সাইন ইন করুন")'); await wait(p, 3200);
    await shot(p, 'tutor-home');
    await ctx.close();
  }

  if (want('parent')) {   // guardian report, sent by the school or college
    [ctx, p] = await context(b); await openApp(p); await hideStudioBar(p);
    await p.click('.sb-item[data-view="reports"]'); await wait(p, 2000);
    await shot(p, 'parent-report');
    await ctx.close();
  }
  await b.close();
})();
