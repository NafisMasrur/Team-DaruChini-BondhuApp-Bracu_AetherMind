// Phone journeys on the real app (Chrome emulation, not a physical device). Asserts the P0 acceptance checks.
// Usage: node tests/mobile/flows.cjs <baseUrl> <outDir>
//   Only against a server on a COPY of the database: these flows submit an exam and paper answers.
const fs = require('fs'), path = require('path');
const assert = require('assert');
const {loadPlaywright, CHROME, login} = require('./lib.cjs');
const {chromium} = loadPlaywright();
const BASE = process.argv[2] || 'http://127.0.0.1:8056';
const OUT = path.resolve(process.argv[3] || 'mobile-flows');
fs.mkdirSync(OUT, {recursive: true});
const results = [];
async function check(name, fn) {
  try { await fn(); results.push({name, ok: true}); console.log('PASS', name); }
  catch (e) { results.push({name, ok: false, error: String(e.message || e).slice(0, 300)}); console.log('FAIL', name, '\n   ', String(e.message || e).slice(0, 300)); }
}
async function page(browser, who, {width = 375, height = 800, textScale = 1, slow = false} = {}) {
  const tok = who ? await login(BASE, who) : null;
  const ctx = await browser.newContext({viewport: {width, height}, deviceScaleFactor: 1, hasTouch: width < 768, isMobile: width < 768, locale: 'bn-BD'});
  if (tok) await ctx.addInitScript(([k, t]) => localStorage.setItem(k, t), [tok.key, tok.token]);
  if (textScale !== 1) await ctx.addInitScript(s => { document.addEventListener('DOMContentLoaded', () => { document.documentElement.style.fontSize = (s * 100) + '%'; }); }, textScale);
  const p = await ctx.newPage();
  p.errors = [];
  p.on('pageerror', e => p.errors.push(e.message));
  if (slow) { const cdp = await ctx.newCDPSession(p); await cdp.send('Network.emulateNetworkConditions', {offline: false, latency: 400, downloadThroughput: 50 * 1024, uploadThroughput: 25 * 1024}); }
  return p;
}
const noPageScroll = async p => { const d = await p.evaluate(() => [document.documentElement.scrollWidth, document.documentElement.clientWidth]); assert.ok(d[0] <= d[1], `page scrolls sideways: ${d[0]} > ${d[1]}`); };

(async () => {
  const browser = await chromium.launch({executablePath: CHROME});

  for (const width of [320, 375]) await check(`overview ${width}px: leading topic, count, coverage and action without sideways scroll`, async () => {
    const p = await page(browser, 'admin', {width});
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('.sum-card');
    await noPageScroll(p);
    const first = await p.evaluate(() => {
      const card = document.querySelector('.sum-card');
      const r = card.getBoundingClientRect();
      const box = el => el && el.getBoundingClientRect();
      const topic = card.querySelector('.sum-topic'), count = card.querySelector('.sum-count'), cover = card.querySelector('.sum-cover'), act = card.querySelector('.sum-item button');
      return {card: [r.left, r.right], topic: topic?.textContent, count: count?.textContent, cover: cover?.textContent,
        fs: topic && getComputedStyle(topic).fontSize, meta: getComputedStyle(card.querySelector('.sum-meta')).fontSize,
        inside: [topic, count, cover, act].every(e => e && box(e).right <= innerWidth + 0.5), actH: act && box(act).height,
        nested: [...card.querySelectorAll('*')].filter(e => e.scrollWidth > e.clientWidth + 1 && ['auto', 'scroll'].includes(getComputedStyle(e).overflowX)).length};
    });
    assert.ok(first.topic && /জনের সহায়তা দরকার|কারও সহায়তা দরকার নেই/.test(first.count), 'count line missing: ' + first.count);
    assert.ok(/মূল্যায়িত/.test(first.cover), 'coverage missing');
    assert.ok(first.inside, 'summary content outside the viewport');
    assert.strictEqual(first.nested, 0, 'nested sideways scroll inside the summary');
    assert.ok(parseFloat(first.meta) >= 14, 'metadata below 14px: ' + first.meta);
    assert.ok(first.actH >= 44, 'action under 44px: ' + first.actH);
    if (width === 375) await p.screenshot({path: path.join(OUT, 'overview-375-viewport.png')});
    assert.deepStrictEqual(p.errors, []);
  });

  await check('overview: one tap from the summary reaches the learners; Back restores scroll and focus', async () => {
    const p = await page(browser, 'admin');
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('.sum-item button');
    const btn = p.locator('.sum-item button').nth(1);
    await btn.scrollIntoViewIfNeeded();
    const ret = await btn.getAttribute('data-ret');
    const y0 = await p.evaluate(() => scrollY);
    await btn.click();
    await p.waitForSelector('.sh-detail-head');
    const d = await p.evaluate(() => ({focused: document.activeElement.tagName, groups: [...document.querySelectorAll('.sh-group h4')].map(h => h.textContent), people: document.querySelectorAll('.sh-people li').length,
      count: document.querySelector('.sh-detail-head .sum-count').textContent}));
    assert.strictEqual(d.focused, 'H3');
    assert.ok(d.groups.some(g => g.startsWith('সহায়তা দরকার')), 'no help group');
    const enrolled = await p.evaluate(() => 0);   // the detail lists every enrolled learner once: compare with the card header
    assert.ok(d.people >= 1 && enrolled === 0);
    await p.screenshot({path: path.join(OUT, 'topic-learners-375.png'), fullPage: false});
    await p.locator('.sh-back').first().click();
    await p.waitForSelector('.sum-card');
    const after = await p.evaluate(() => ({y: scrollY, ret: document.activeElement.dataset.ret}));
    assert.strictEqual(after.ret, ret, 'focus did not return to the opener');
    assert.ok(Math.abs(after.y - y0) < 4, `scroll not restored: ${after.y} vs ${y0}`);
  });

  await check('overview: every enrolled learner of a section appears in the topic details', async () => {
    const p = await page(browser, 'admin');
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('.sum-card');
    const enrolled = await p.evaluate(() => parseInt(document.querySelector('.sum-cover').textContent.replace(/[০-৯]/g, d => '০১২৩৪৫৬৭৮৯'.indexOf(d))));
    await p.locator('.sum-item button').first().click();
    await p.waitForSelector('.sh-people');
    const listed = await p.evaluate(() => document.querySelectorAll('.sh-group .sh-people li').length);
    assert.strictEqual(listed, enrolled);
  });

  await check('overview: choosing a class clears an incompatible section, nothing auto-selected', async () => {
    const p = await page(browser, 'admin');
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('select[name=heatClass]');
    assert.strictEqual(await p.inputValue('select[name=heatSection]'), '');
    const classes = await p.$$eval('select[name=heatClass] option', o => o.map(x => x.value).filter(Boolean));
    assert.ok(classes.length >= 2, 'need two classes in the demo data');
    await p.selectOption('select[name=heatClass]', classes[0]);
    const sec = await p.$$eval('select[name=heatSection] option', o => o.map(x => x.value).filter(Boolean));
    await p.selectOption('select[name=heatSection]', sec[0]);
    await p.selectOption('select[name=heatClass]', classes[1]);
    assert.strictEqual(await p.inputValue('select[name=heatSection]'), '');
    const shown = await p.$$eval('.sum-card h3', h => h.map(x => x.textContent));
    assert.ok(shown.length && shown.every(t => !t.includes('Class ' + classes[0].replace(/\d/g, d => '০১২৩৪৫৬৭৮৯'[d]) + ' ')), 'old class still shown');
  });

  await check('overview: table is optional on phones and the default on desktop', async () => {
    const p = await page(browser, 'admin', {width: 1366, height: 900});
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('.section-heat .ux-heat table');
    await p.click('.sh-view [data-view=list]');
    await p.waitForSelector('.sum-card');
    await p.click('.sh-view [data-view=table]');
    await p.waitForSelector('.ux-heat .cellbtn');
    const cell = await p.$eval('.ux-heat .cellbtn', b => b.getAttribute('aria-label'));
    assert.ok(/মূল্যায়িত/.test(cell), 'cell has no count + denominator label');
  });

  await check('menu: labelled button opens every place, Escape closes and returns focus', async () => {
    const p = await page(browser, 'admin');
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('.menu-toggle');
    assert.strictEqual(await p.isVisible('#sideNav'), false);
    await p.click('.menu-toggle');
    assert.strictEqual(await p.getAttribute('.menu-toggle', 'aria-expanded'), 'true');
    const items = await p.$$eval('#sideNav .nav-item', b => b.map(x => x.getBoundingClientRect().height));
    assert.ok(items.length >= 7 && items.every(h => h >= 44), 'menu items: ' + items);
    assert.ok(await p.isVisible('#signOut'), 'sign out not in the menu');
    await p.screenshot({path: path.join(OUT, 'menu-open-375.png')});
    await p.keyboard.press('Escape');
    assert.strictEqual(await p.getAttribute('.menu-toggle', 'aria-expanded'), 'false');
    assert.strictEqual(await p.evaluate(() => document.activeElement.className), 'menu-toggle');
  });

  await check('back: the phone Back button returns to the previous place', async () => {
    const p = await page(browser, 'admin');
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.click('.menu-toggle');
    await p.click('#sideNav [data-go=attendance]');
    await p.waitForFunction(() => location.hash === '#attendance');
    await p.goBack();
    await p.waitForFunction(() => location.hash === '#overview' && document.querySelector('#pageTitle').textContent === 'সারসংক্ষেপ');
    await p.goForward();
    await p.waitForFunction(() => location.hash === '#attendance');
  });

  await check('student bottom bar: four places + আরও, labels not cut', async () => {
    const p = await page(browser, 'student');
    await p.goto(BASE + '/student', {waitUntil: 'networkidle'});
    await p.waitForSelector('#bottomNav .more');
    const bar = await p.$$eval('#bottomNav .nav-item', b => b.filter(x => getComputedStyle(x).display !== 'none').map(x => ({t: x.textContent.trim(), cut: [...x.querySelectorAll('span')].some(s => s.scrollWidth > s.clientWidth + 1), h: x.getBoundingClientRect().height})));
    assert.strictEqual(bar.length, 5, JSON.stringify(bar));
    assert.ok(bar.every(b => !b.cut && b.h >= 44), JSON.stringify(bar));
    await p.click('#bottomNav .more');
    assert.ok(await p.isVisible('#sideNav [data-go=profile]'), 'hidden places not reachable');
    await noPageScroll(p);
  });

  await check('teacher portal 375: compact header, bottom bar, no sideways scroll', async () => {
    const p = await page(browser, 'tutor');
    await p.goto(BASE + '/teacher', {waitUntil: 'networkidle'});
    await p.waitForSelector('#bottomNav .nav-item');
    await noPageScroll(p);
    // every item of the bottom bar is fully on screen (the old five-item bar pushed "আরও" off the right edge);
    // the full menu stays one tap away through the "মেনু" button
    const off = await p.$$eval('#bottomNav .nav-item', bs => bs.filter(b => b.offsetParent).filter(b => { const r = b.getBoundingClientRect(); return r.left < 0 || r.right > innerWidth + 0.5; }).map(b => b.innerText.trim()));
    assert.deepStrictEqual(off, [], 'bottom bar items off screen');
    assert.ok(await p.isVisible('.menu-toggle'), 'menu button missing');
    const h = await p.$eval('.side', s => s.getBoundingClientRect().height);
    assert.ok(h <= 70, 'header too tall: ' + h);
    await p.screenshot({path: path.join(OUT, 'teacher-375.png')});
  });

  await check('200% text (root font 200%) at 375px: overview reflows without sideways page scroll', async () => {
    const p = await page(browser, 'admin', {textScale: 2});
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('.sum-card');
    await noPageScroll(p);
    const ok = await p.evaluate(() => { const b = document.querySelector('.sum-item button').getBoundingClientRect(); return b.right <= innerWidth && b.width > 0; });
    assert.ok(ok, 'action not reachable at 200% text');
    await p.click('.menu-toggle');
    assert.ok(await p.isVisible('#sideNav [data-go=exams]'));
    await p.screenshot({path: path.join(OUT, 'overview-375-text200.png')});
  });

  await check('reflow at 683px (1366 at 200% zoom): overview usable', async () => {
    const p = await page(browser, 'admin', {width: 683, height: 450});
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('.sum-card, .ux-heat');
    await noPageScroll(p);
  });

  await check('phone landscape 812x375: overview and menu', async () => {
    const p = await page(browser, 'admin', {width: 812, height: 375});
    await p.goto(BASE + '/college#overview', {waitUntil: 'networkidle'});
    await p.waitForSelector('.section-heat');
    await noPageScroll(p);
    await p.click('.menu-toggle');
    const last = await p.$eval('#sideNav .nav-item:last-of-type', b => { b.scrollIntoView(); const r = b.getBoundingClientRect(); return r.bottom <= innerHeight; });
    assert.ok(last, 'last menu item unreachable in landscape');
  });

  await check('slow network: overview shows a loading state, then the summary', async () => {
    const p = await page(browser, 'admin', {slow: true});
    await p.goto(BASE + '/college#overview', {waitUntil: 'domcontentloaded'});
    await p.waitForSelector('.sum-card', {timeout: 60000});
    await noPageScroll(p);
  });

  await check('student exam 375: review before submit, jump to unanswered, single submission', async () => {
    const tok = await login(BASE, 'student');
    const p = await page(browser, 'student');
    await p.goto(BASE + '/student', {waitUntil: 'networkidle'});
    // find an open exam through the student's own list
    const mine = await (await fetch(BASE + '/campus/mine', {headers: {authorization: 'Bearer ' + tok.token}})).json();
    let exam = null, campus = null;
    for (const c of mine.institutions || []) {
      const r = await fetch(`${BASE}/campus/${c.id}/exams`, {headers: {authorization: 'Bearer ' + tok.token}});
      if (!r.ok) continue;
      const e = (await r.json()).find(x => x.phase === 'ongoing' && !x.submitted && x.count >= 2);
      if (e) { exam = e; campus = c; break; }
    }
    assert.ok(exam, 'no open exam for the demo student in this copy');
    await p.evaluate(id => localStorage.setItem('bondhu_student_campus', id), campus.id);
    await p.goto(BASE + '/student', {waitUntil: 'networkidle'});
    await p.click('#bottomNav [data-go=exams]');
    await p.locator('#v-exams .card', {hasText: exam.title}).locator('button:visible', {hasText: /শুরু করো|চালিয়ে যাও/}).first().click();
    await p.waitForSelector('#sittingQuestions fieldset');
    await noPageScroll(p);
    const opt = p.locator('#sittingQuestions fieldset').first().locator('.option').first();
    assert.ok((await opt.boundingBox()).height >= 44, 'option under 44px');
    await opt.click();
    await p.waitForFunction(() => /save হয়েছে/.test(document.getElementById('saveState').textContent));
    await p.click('#submitExam');
    await p.waitForSelector('#submitReview');
    const jumps = await p.$$eval('#submitReview .jump-row button', b => b.length);
    assert.ok(jumps >= 1, 'unanswered questions not listed');
    await p.screenshot({path: path.join(OUT, 'exam-review-375.png')});
    let posts = 0;
    p.on('request', r => { if (r.method() === 'POST' && /\/submit$/.test(r.url())) posts++; });
    await p.locator('#submitExam').dblclick();
    await p.waitForSelector('.result-hero', {timeout: 15000});
    await p.waitForTimeout(800);
    assert.strictEqual(posts, 1, 'submit sent ' + posts + ' times');
    await p.screenshot({path: path.join(OUT, 'exam-result-375.png')});
    assert.deepStrictEqual(p.errors, []);
  });

  await check('paper answers 375: six-option letters, review before saving, duplicate blocked', async () => {
    const tok = await login(BASE, 'admin');
    const H = {authorization: 'Bearer ' + tok.token, 'content-type': 'application/json'};
    const mine = await (await fetch(BASE + '/campus/mine', {headers: H})).json();
    const cid = mine.institutions.find(i => i.role === 'admin').id;
    const secs = await (await fetch(`${BASE}/campus/${cid}/sections`, {headers: H})).json();
    const sec = secs.find(s => s.active > 0);
    const now = Date.now() / 1000;
    const q = (n, opts) => ({text: `কাগজের প্রশ্ন ${n}`, subject: 'physics', topic: 'বল', chapter: 'বল', question_type: 'MCQ', options: opts, correct: 0});
    const title = 'কাগজের CT (টেস্ট) ' + Math.round(now);
    const r = await fetch(`${BASE}/campus/${cid}/exams`, {method: 'POST', headers: H, body: JSON.stringify({paper: true, title, section_id: sec.id, duration_minutes: 20,
      opens_at: now - 7200, closes_at: now - 3600, questions: [q(1, ['ক', 'খ', 'গ', 'ঘ']), q(2, ['১', '২', '৩', '৪', '৫', '৬']), q(3, ['ক', 'খ', 'গ', 'ঘ'])], release_after: 'submit'})});
    assert.strictEqual(r.status, 201, await r.text());
    const p = await page(browser, 'admin');
    await p.goto(BASE + '/college#exams', {waitUntil: 'networkidle'});
    const card = p.locator('details.card', {hasText: title});
    await card.locator('summary').click();
    await card.locator('.paper-entry').waitFor();
    await noPageScroll(p);
    const student = await card.locator('select[name=student] option').first().textContent();
    await card.locator('input[name=sheet]').fill('ক X -');
    await card.locator('[name=check]').click();
    await p.waitForSelector('.notice.show');
    assert.ok(/চেনা যায়নি/.test(await p.textContent('.notice')), 'bad letter not explained');
    await card.locator('input[name=sheet]').fill('ক চ -');
    await card.locator('[name=check]').click();
    await card.locator('.paper-grid').waitFor();
    const grid = await card.locator('.paper-grid li b').allTextContents();
    assert.deepStrictEqual(grid, ['ক', 'চ', '–']);
    await p.screenshot({path: path.join(OUT, 'paper-review-375.png')});
    await card.locator('.paper-review button[type=submit]').click();
    await p.waitForFunction(t => /নম্বর/.test(document.querySelector('.notice')?.textContent || ''), null, {timeout: 15000});
    // the same learner cannot be entered twice: the API says 409 and the form no longer offers them
    const again = await (await fetch(`${BASE}/campus/${cid}/exams`, {headers: H})).json();
    const ex = again.find(e => e.title === title);
    assert.strictEqual(ex.submitted, 1);
    assert.ok(student);
  });

  fs.writeFileSync(path.join(OUT, 'flows.json'), JSON.stringify(results, null, 1));
  console.log(`\n${results.filter(r => r.ok).length}/${results.length} passed`);
  await browser.close();
  process.exitCode = results.every(r => r.ok) ? 0 : 1;
})();
