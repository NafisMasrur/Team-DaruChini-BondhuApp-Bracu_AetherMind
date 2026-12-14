// End-to-end check of /student and /college. Usage: node e2e.cjs <outDir> [baseUrl]
const {chromium} = require('playwright-core');
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || 'shots';
const BASE = process.argv[3] || 'http://127.0.0.1:8031';
const DB = 'D:/Bondhu Final/backend/portaltest.db';
fs.mkdirSync(OUT, {recursive: true});
const RUN = String(Date.now()).slice(-5);
const ph = n => '017' + RUN + String(n).padStart(3, '0');   // 01 + 7 + 5 + 3 = 11 digits
const PIN = '2468';
const problems = [], steps = [];
const log = (ok, name, extra = '') => { steps.push(`${ok ? 'PASS' : 'FAIL'} ${name}${extra ? ' — ' + extra : ''}`); if (!ok) problems.push(name + ' ' + extra); };
const expectedErr = [/\/campus\/join(\/preview)?$/, /\/auth\/login$/, /\/auth\/register$/, /\/recovery\/\d+$/, /\/sittings\/\d+\/recovery$/, /\/sections$/];

async function api(p, method = 'GET', body, token) {
  const r = await fetch(BASE + p, {method, headers: {'Content-Type': 'application/json', ...(token ? {Authorization: 'Bearer ' + token} : {})}, body: body ? JSON.stringify(body) : undefined});
  const d = await r.json().catch(() => ({}));
  if (!r.ok) throw new Error(method + ' ' + p + ' ' + r.status + ' ' + JSON.stringify(d));
  return d;
}
const reg = async (n, name) => (await api('/auth/register', 'POST', {phone: ph(n), pin: PIN, name})).token;

function watch(page, tag) {
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) problems.push(`[${tag}] console: ${m.text()}`); });
  page.on('pageerror', e => problems.push(`[${tag}] pageerror: ${e.message}`));
  page.on('requestfailed', r => { if (!/youtube|ytimg|googlevideo/.test(r.url())) problems.push(`[${tag}] requestfailed: ${r.url()} ${r.failure()?.errorText}`); });
  page.on('response', r => { const u = r.url(); if (r.status() >= 400 && !expectedErr.some(x => x.test(new URL(u).pathname))) problems.push(`[${tag}] HTTP ${r.status()} ${u}`); });
}
async function shot(page, name) { await page.waitForTimeout(700); await page.screenshot({path: path.join(OUT, name + '.png'), fullPage: false}); }
async function toastText(page) { await page.waitForTimeout(700); try { return await page.locator('#toast').innerText({timeout: 3000}); } catch { return ''; } }
async function noMojibake(page, tag) {
  const t = await page.evaluate(() => document.body.innerText);
  if (/Ã|à¦|â€|undefined|\bnull\b|NaN|\[object/.test(t)) log(false, `${tag} text check`, (t.match(/.{0,30}(Ã|à¦|â€|undefined|\bnull\b|NaN|\[object).{0,30}/) || [''])[0]);
  const font = await page.evaluate(() => document.fonts.check('16px "Hind Siliguri"', 'বন্ধু'));
  if (!font) log(false, `${tag} Bengali font not loaded`);
}
async function signIn(page, phone, name, register = false) {
  await page.waitForSelector('#authForm');
  await page.fill('#authForm [name=phone]', phone); await page.fill('#authForm [name=pin]', PIN);
  if (name) await page.fill('#authForm [name=name]', name);
  await page.click(`#authForm button[value=${register ? 'register' : 'login'}]`);
}
const nav = (page, text) => page.locator(`#sideNav .nav-item:has-text("${text}"), #bottomNav .nav-item:has-text("${text}")`).locator('visible=true').first().click();
async function sqlite(sql) {
  const {execFileSync} = require('child_process');
  execFileSync('D:/Bondhu Final/backend/.venv/Scripts/python.exe', ['-c', `import sqlite3,sys;c=sqlite3.connect(sys.argv[1]);c.execute(sys.argv[2]);c.commit()`, DB, sql]);
}

(async () => {
  const browser = await chromium.launch({channel: 'msedge', headless: true});
  const pages = [];
  const mk = async (w, h, tag) => { const ctx = await browser.newContext({viewport: {width: w, height: h}, deviceScaleFactor: 1, permissions: ['clipboard-read', 'clipboard-write']}); const p = await ctx.newPage(); p.on('dialog', d => d.accept()); watch(p, tag); pages.push([tag, p]); return p; };
  try {
    // ---------------- college: admin registers and creates institution (UI)
    const A = await mk(1366, 860, 'college-admin');
    await A.goto(BASE + '/college');
    await shot(A, 'college-0-auth-desktop');
    await signIn(A, ph(1), 'Head Admin', true);
    await A.waitForSelector('#createForm');
    await A.fill('#createForm [name=name]', 'Ideal School ' + RUN);
    await A.click('#createForm button');
    await A.waitForSelector('form.panel [name=klass]');
    log(true, 'admin registers + creates institution');
    // empty states
    await noMojibake(A, 'college sections empty');
    await shot(A, 'college-1-sections-empty');
    // create section
    await A.fill('[name=klass]', '10'); await A.selectOption('[name=group]', 'Science'); await A.fill('[name=section]', 'a');
    await A.click('text=Section ও secret code তৈরি করুন');
    await A.waitForSelector('.code');
    const code = (await A.locator('.code').first().innerText()).trim();
    log(/^[A-Z0-9]{4}-[A-Z0-9]{4}$/.test(code), 'section created with code', code);
    // duplicate section error
    await A.fill('[name=klass]', '10'); await A.selectOption('[name=group]', 'Science'); await A.fill('[name=section]', 'A');
    await A.click('text=Section ও secret code তৈরি করুন');
    log(/already|আগেই|আছে/.test(await toastText(A)), 'duplicate section shows error', await toastText(A));
    // second section
    await A.fill('[name=klass]', '9'); await A.selectOption('[name=group]', ''); await A.fill('[name=section]', 'B');
    await A.click('text=Section ও secret code তৈরি করুন');
    await A.waitForFunction(() => document.querySelectorAll('.code').length === 2);
    const adminToken = await A.evaluate(() => localStorage.getItem('bondhu_token'));
    const mineA = await api('/campus/mine', 'GET', null, adminToken);
    const cid = mineA.institutions[0].id;
    const secs = await api(`/campus/${cid}/sections`, 'GET', null, adminToken);
    const secA = secs.find(s => s.klass === '10'), secB = secs.find(s => s.klass === '9');

    // teacher account + assign via UI
    const tTok = await reg(2, 'Math Teacher');
    const card = A.locator('.card', {hasText: 'Class 10'});
    await card.locator('summary').click();
    await card.locator('[name=phone]').fill(ph(2)); await card.locator('[name=subject]').fill('গণিত');
    await card.locator('text=Teacher assign করুন').click();
    await A.waitForTimeout(800);
    log((await A.locator('.card', {hasText: 'Class 10'}).innerText()).includes('Math Teacher'), 'teacher assigned via UI');
    await shot(A, 'college-2-sections');

    // ---------------- student joins (UI)
    const S = await mk(1366, 860, 'student');
    await S.goto(BASE + '/student');
    await shot(S, 'student-0-auth-desktop');
    await signIn(S, ph(99));
    const wrongPin = await toastText(S);
    await S.waitForTimeout(1500);
    log(/ভুল/.test(wrongPin) && await S.locator('#authForm').isVisible(), 'wrong PIN keeps the form and shows Bangla error', wrongPin);
    await signIn(S, ph(10), 'Rafi Student', true);
    await S.waitForSelector('#v-home .join-card, #v-home .panel');
    await noMojibake(S, 'student home (no institution)');
    await shot(S, 'student-1-home-empty');
    await nav(S, 'My Institution');
    const jc = S.locator('#v-inst .join-card');
    await jc.locator('[name=code]').fill('ZZZZ-ZZZZ'); await jc.locator('.code-form button').click();
    const bad = await toastText(S);
    log(!!bad, 'bad code shows error', bad);
    await jc.locator('[name=code]').fill(code.toLowerCase().replace('-', '')); await jc.locator('.code-form button').click();
    await jc.locator('.roll-form [name=roll]').waitFor();
    log((await jc.locator('.preview').innerText()).includes('Ideal School'), 'code preview shows institution');
    await jc.locator('[name=roll]').fill('7'); await jc.locator('.roll-form button:not(.cancel)').click();
    await S.waitForTimeout(800);
    log((await S.locator('#v-inst').innerText()).includes('অনুমোদনের অপেক্ষায়'), 'pending request shown');
    await shot(S, 'student-2-pending');

    // second student, to be rejected; third tries disabled code
    const s2 = await reg(11, 'Second Student');
    await api('/campus/join', 'POST', {code, roll: '7'}, s2);  // same roll -> roll_taken warning after approval
    // ---------------- admin approves / rejects (UI)
    await nav(A, 'Students');
    await A.waitForSelector('table');
    await shot(A, 'college-3-pending');
    const row1 = A.locator('tr', {hasText: 'Rafi Student'});
    await row1.locator('text=Approve').click();
    await A.waitForTimeout(700);
    const row2 = A.locator('tr', {hasText: 'Second Student'});
    log((await row2.innerText()).includes('আগেই'), 'duplicate roll flagged on pending');
    await row2.locator('.reject-note').fill('Roll মেলেনি');
    await row2.locator('text=Reject').click();
    await A.waitForTimeout(700);
    const mineS2 = await api('/campus/mine', 'GET', null, s2);
    log(mineS2.institutions[0].status === 'rejected' && mineS2.institutions[0].decision_note === 'Roll মেলেনি', 'reject with note');
    // code disable / expiry / regenerate via UI
    await nav(A, 'Classes & Sections');
    const c10 = A.locator('.card', {hasText: 'Class 10'});
    await c10.locator('summary').click();
    await c10.locator('text=Code বন্ধ করুন').click();
    await A.waitForTimeout(700);
    const s3 = await reg(12, 'Third Student');
    try { await api('/campus/join/preview', 'POST', {code}, s3); log(false, 'disabled code rejected'); } catch { log(true, 'disabled code rejected'); }
    const S3 = await mk(375, 812, 'student3-mobile');
    await S3.goto(BASE + '/student'); await signIn(S3, ph(12));
    await S3.waitForSelector('#v-home .panel');
    await nav(S3, 'My Institution');
    await S3.locator('#v-inst .join-card [name=code]').fill(code); await S3.locator('#v-inst .join-card .code-form button').click();
    const disabledMsg = await toastText(S3);
    log(!!disabledMsg, 'disabled code message (UI)', disabledMsg);
    await shot(S3, 'student-m-badcode-mobile');
    await A.locator('.card', {hasText: 'Class 10'}).locator('summary').click().catch(() => {});
    const c10b = A.locator('.card', {hasText: 'Class 10'});
    if (!(await c10b.locator('text=Code চালু করুন').isVisible())) await c10b.locator('summary').click();
    await c10b.locator('text=Code চালু করুন').click();
    await A.waitForTimeout(700);
    // expired code via API (past time)
    await api(`/campus/${cid}/sections/${secB.id}/code`, 'PATCH', {expires_at: Date.now() / 1000 - 60}, adminToken);
    try { await api('/campus/join/preview', 'POST', {code: secB.code}, s3); log(false, 'expired code rejected'); } catch (e) { log(/410/.test(e.message), 'expired code rejected', e.message.slice(0, 60)); }
    const regen = await api(`/campus/${cid}/sections/${secB.id}/code`, 'PATCH', {regenerate: true, clear_expiry: true}, adminToken);
    log(regen.code !== secB.code && regen.code_state === 'open', 'regenerate code');
    try { await api('/campus/join/preview', 'POST', {code: secB.code}, s3); log(false, 'old code stops working'); } catch { log(true, 'old code stops working'); }
    await api('/campus/join', 'POST', {code: regen.code, roll: '3'}, s3);

    // ---------------- second institution (coaching), student joins both
    const a2 = await reg(3, 'Coaching Owner');
    const c2 = await api('/campus', 'POST', {name: 'Udvash Coaching ' + RUN, kind: 'coaching'}, a2);
    const sec2 = await api(`/campus/${c2.id}/sections`, 'POST', {klass: '10', group: 'Science', section: 'M'}, a2);
    const stTok = await S.evaluate(() => localStorage.getItem('bondhu_token'));
    await api('/campus/join', 'POST', {code: sec2.code, roll: 'C-21'}, stTok);
    const pend2 = await api(`/campus/${c2.id}/students?status=pending`, 'GET', null, a2);
    await api(`/campus/${c2.id}/students/${pend2[0].enrollment_id}/decision`, 'POST', {action: 'approve'}, a2);

    // ---------------- exams: admin creates one via UI with NCTB chapter set
    await nav(A, 'Exams');
    await A.waitForSelector('text=নতুন পরীক্ষা তৈরি করুন');
    await shot(A, 'college-4-exams-empty');
    await A.locator('summary:has-text("নতুন পরীক্ষা তৈরি করুন")').click();
    await A.locator('summary:has-text("NCTB অধ্যায়ভিত্তিক")').click();
    await A.waitForSelector('[data-b=chapter] option', {state: 'attached'});
    await A.locator('text=রেডিমেড সেট যোগ করুন').click();
    await A.waitForTimeout(600);
    const nq = await A.locator('.qs fieldset').count();
    log(nq >= 10, 'NCTB chapter set added', nq + ' questions');
    await shot(A, 'college-5-exam-builder');
    await A.selectOption('[name=section]', String(secA.id));
    await A.locator('button:has-text("Publish করুন")').click();
    await A.waitForTimeout(1500);
    const pubMsg = await toastText(A);
    log(/publish/.test(pubMsg), 'exam published via UI', pubMsg);
    // a short exam via API that we will close after submission (for explain/credits)
    const now = Date.now() / 1000;
    const q = (t, topic, correct = 0) => ({text: t, subject: 'math', topic, question_type: 'সূত্র প্রয়োগ', options: ['১', '২', '৩', '৪'], correct, concept: 'ধারণা ' + t, solution: 'ধাপ ১\nধাপ ২'});
    const ex2 = await api(`/campus/${cid}/exams`, 'POST', {title: 'Quick quiz', section_id: secA.id, duration_minutes: 5, opens_at: now - 60, closes_at: now + 3600,
      questions: [q('২+২=?', 'যোগ', 3), q('১+১=?', 'যোগ', 1), q('৩-১=?', 'বিয়োগ', 1), q('৫-৪=?', 'বিয়োগ', 0)]}, adminToken);
    await api(`/campus/${cid}/exams`, 'POST', {title: 'Future test', section_id: secA.id, duration_minutes: 30, opens_at: now + 86400, closes_at: now + 2 * 86400, questions: [q('a', 'b')]}, adminToken);

    // ---------------- student: switcher, home, exam sitting
    await S.reload();
    await S.waitForSelector('#v-home .grid .card');
    log(!(await S.locator('#switcherBox').isHidden()), 'switcher shown for 2 institutions');
    await noMojibake(S, 'student home');
    await S.selectOption('#switcher', String(cid));
    await S.waitForTimeout(800);
    await shot(S, 'student-3-home');
    await nav(S, 'Exams');
    await S.waitForSelector('#v-exams .card');
    await shot(S, 'student-4-exams');
    await S.locator('#v-exams .card', {hasText: 'Quick quiz'}).locator('button').click();
    await S.waitForSelector('#sittingQuestions fieldset');
    await S.locator('#sittingQuestions fieldset').nth(0).locator('input').nth(3).check();
    await S.locator('#sittingQuestions fieldset').nth(1).locator('input').nth(0).check(); // wrong
    await S.waitForTimeout(800);
    log((await S.locator('#saveState').innerText()).includes('save'), 'answer autosave', await S.locator('#saveState').innerText());
    await shot(S, 'student-5-exam-sitting');
    // resume: go away and come back
    await nav(S, 'Exams');
    await S.locator('#v-exams .card', {hasText: 'Quick quiz'}).locator('button').click();
    await S.waitForSelector('#sittingQuestions fieldset');
    log(await S.locator('#sittingQuestions fieldset').nth(0).locator('input').nth(3).isChecked(), 'answers restored on resume');
    await S.locator('#submitExam').click();
    await S.waitForSelector('#result .score');
    await S.waitForTimeout(900);
    log((await S.locator('#result .score').innerText()).includes('১ / ৪'), 'submit + score', (await S.locator('#result .score').innerText()).replace(/\n/g, ' '));
    await shot(S, 'student-6-exam-result');
    // close the exam window so explanations open
    await sqlite(`update campus_exams set closes_at=${now - 5} where id=${ex2.id}`);
    await nav(S, 'My Report');
    await S.waitForSelector('#v-report .credit-line');
    await noMojibake(S, 'student report');
    const credit0 = await S.locator('#v-report .credit-line').innerText();
    log(/৩ \/ ৩/.test(credit0), 'free credits shown 3/3', credit0.split('\n')[0]);
    await S.locator('#v-report button:has-text("বুঝিয়ে দাও")').first().click();
    await S.locator('button:has-text("হ্যাঁ, বুঝিয়ে দাও")').click();
    await S.waitForSelector('#v-report .explain:has-text("সঠিক উত্তর")');
    await S.waitForTimeout(600);
    const credit1 = await S.locator('#v-report .credit-line').innerText();
    log(/২ \/ ৩/.test(credit1), 'credit decremented to 2/3', credit1.split('\n')[0]);
    await S.locator('#v-report .explain button:has-text("step"), #v-report .explain button:has-text("ধাপ")').first().click().catch(() => log(false, 'guided step button'));
    await shot(S, 'student-7-report');

    // ---------------- reports + consultation private note vs student message
    await nav(A, 'Learning Reports');
    await A.waitForSelector('#view details.topic-card');
    await shot(A, 'college-6-reports');
    const tc = A.locator('details.topic-card').first();
    await tc.locator('summary').click();
    await tc.locator('[name=when]').fill('2026-12-20T15:30');
    await tc.locator('[name=message]').fill('মঙ্গলবার রুম ৩');
    await tc.locator('[name=note]').fill('PRIVATE-NOTE-XYZ');
    await tc.locator('button:has-text("Save")').click();
    await A.waitForTimeout(900);
    const stRep = JSON.stringify(await api(`/campus/${cid}/my-report`, 'GET', null, stTok)) + JSON.stringify(await api(`/campus/${cid}/my-support`, 'GET', null, stTok));
    log(!stRep.includes('PRIVATE-NOTE-XYZ') && stRep.includes('মঙ্গলবার রুম ৩'), 'private note hidden from student, message visible');
    await nav(A, 'Consultations');
    await A.waitForSelector('#view details');
    log((await A.locator('#view').innerText()).includes('PRIVATE-NOTE-XYZ'), 'staff sees private note');
    await nav(S, 'My Institution');
    await S.locator('[data-sub=support]').click();
    await S.waitForTimeout(600);
    const sup = await S.locator('#instBody').innerText();
    log(sup.includes('মঙ্গলবার রুম ৩') && !sup.includes('PRIVATE'), 'student Teacher Support shows message only');

    // ---------------- attendance
    await nav(A, 'Attendance');
    await A.waitForSelector('#view table');
    await A.locator('#view tr', {hasText: 'Rafi Student'}).locator('button:has-text("উপস্থিত")').click();
    await A.waitForTimeout(700);
    await nav(A, 'Overview');
    await A.waitForSelector('.stat');
    await noMojibake(A, 'college overview');
    await shot(A, 'college-7-overview');
    await nav(S, 'My Institution');
    await S.locator('[data-sub=attendance]').click();
    await S.waitForTimeout(600);
    log((await S.locator('#instBody').innerText()).includes('উপস্থিত'), 'student sees attendance');

    // exam results in college
    await nav(A, 'Exams');
    await A.locator('details.card:has-text("Quick quiz") summary').click();
    await A.waitForTimeout(800);
    log((await A.locator('details.card:has-text("Quick quiz")').innerText()).includes('Rafi'), 'exam results table');
    await shot(A, 'college-8-exams');

    // ---------------- teacher view
    const T = await mk(1366, 860, 'teacher');
    await T.goto(BASE + '/college'); await signIn(T, ph(2));
    await T.waitForSelector('#sideNav .nav-item');
    const tnav = await T.locator('#sideNav').innerText();
    log(!tnav.includes('Settings'), 'teacher has no Settings');
    await nav(T, 'Classes & Sections');
    await T.waitForTimeout(600);
    log(!(await T.locator('#view').innerText()).includes('Class 9'), 'teacher sees only assigned section');
    await nav(T, 'Students'); await T.waitForTimeout(600);
    await nav(T, 'Learning Reports'); await T.waitForTimeout(800);
    await nav(T, 'Settings').catch(() => {});

    // settings
    await nav(A, 'Settings');
    await A.waitForSelector('#view table');
    await A.fill('#view [name=phone]', '01234'); await A.click('text=Staff যোগ করুন');
    log(!!(await toastText(A)), 'bad staff phone error', await toastText(A));

    // ---------------- practice modal
    await nav(S, 'Exams');
    await S.locator('#v-exams button:has-text("মক পরীক্ষা দাও")').click();
    await S.waitForSelector('dialog.practice[open]');
    await S.locator('dialog.practice button:has-text("শুরু করো")').click();
    await S.waitForSelector('dialog.practice fieldset input[type=radio]');
    await S.locator('dialog.practice fieldset').first().locator('input').first().check();
    await S.locator('dialog.practice form > button').click();
    await S.waitForSelector('dialog.practice .mock-review');
    log(true, 'practice mock exam runs');
    await shot(S, 'student-8-practice');
    await S.locator('dialog.practice .row button').first().click();

    // ---------------- mobile layouts
    const SM = await mk(375, 812, 'student-mobile');
    await SM.goto(BASE + '/student'); await SM.evaluate(t => localStorage.setItem('bondhu_token', t), stTok); await SM.reload();
    await SM.waitForSelector('#v-home .grid .card');
    await shot(SM, 'student-m1-home-mobile');
    const over = await SM.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
    log(!over, 'student mobile no horizontal overflow');
    await nav(SM, 'Exams'); await SM.waitForSelector('#v-exams .card'); await shot(SM, 'student-m2-exams-mobile');
    await nav(SM, 'Report'); await SM.waitForTimeout(900); await shot(SM, 'student-m3-report-mobile');
    log(!(await SM.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)), 'student report mobile no overflow');
    const AM = await mk(375, 812, 'college-mobile');
    await AM.goto(BASE + '/college'); await AM.evaluate(t => localStorage.setItem('bondhu_token', t), adminToken); await AM.reload();
    await AM.waitForSelector('.stat');
    await shot(AM, 'college-m1-overview-mobile');
    log(!(await AM.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)), 'college mobile overview no overflow');
    await nav(AM, 'Classes & Sections'); await AM.waitForSelector('.code'); await shot(AM, 'college-m2-sections-mobile');
    log(!(await AM.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)), 'college mobile sections no overflow');
    await nav(AM, 'Students'); await AM.waitForTimeout(900); await shot(AM, 'college-m3-students-mobile');
    await nav(AM, 'Exams'); await AM.waitForTimeout(900); await shot(AM, 'college-m4-exams-mobile');
    log(!(await AM.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1)), 'college mobile exams no overflow');

    // ---------------- reduced motion: pages still work, nothing animates
    const RM = await browser.newContext({viewport: {width: 1366, height: 860}, reducedMotion: 'reduce'});
    const R = await RM.newPage(); watch(R, 'reduced-motion'); pages.push(['reduced', R]);
    await R.goto(BASE + '/college'); await R.evaluate(t => localStorage.setItem('bondhu_token', t), adminToken); await R.reload();
    await R.waitForSelector('.stat');
    const anim = await R.evaluate(() => getComputedStyle(document.querySelector('.view-enter .card') || document.body).animationName);
    log(anim === 'none', 'reduced motion disables card animation', anim);
    await nav(R, 'Exams'); await R.waitForSelector('#view details'); 
    // ---------------- server down / network error state
    const N = await mk(1366, 860, 'offline');
    await N.goto(BASE + '/student'); await N.evaluate(t => localStorage.setItem('bondhu_token', t), stTok);
    await N.route('**/campus/**', r => r.abort());
    await N.reload(); await N.waitForTimeout(1500);
    const off = await N.evaluate(() => document.body.innerText);
    problems.splice(0, problems.length, ...problems.filter(p => !p.startsWith('[offline]')));
    log(/সার্ভার|ইন্টারনেট|connect|fetch/i.test(off), 'offline state shown', off.slice(0, 120).replace(/\n/g, ' | '));
    await shot(N, 'student-9-offline');
  } catch (e) {
    log(false, 'SCRIPT', e.message.split('\n').slice(0,3).join(' '));
    for (const [t, p] of pages) await p.screenshot({path: path.join(OUT, 'FAIL-' + t + '.png')}).catch(() => {});
  } finally {
    await browser.close();
    console.log(steps.join('\n'));
    console.log('\nPROBLEMS (' + problems.length + '):\n' + [...new Set(problems)].join('\n'));
  }
})();
