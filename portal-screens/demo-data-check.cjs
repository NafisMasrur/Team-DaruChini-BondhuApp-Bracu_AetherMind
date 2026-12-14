const {chromium} = require('playwright-core');
const fs = require('fs'), path = require('path');
const OUT = process.argv[2], BASE = 'http://127.0.0.1:8032';
const T = JSON.parse(fs.readFileSync(path.join(__dirname, 'tokens.json'), 'utf8'));
fs.mkdirSync(OUT, {recursive: true});
const problems = [], notes = [];
(async () => {
  const browser = await chromium.launch({channel: 'msedge', headless: true});
  async function open(token, w, h, tag, url) {
    const ctx = await browser.newContext({viewport: {width: w, height: h}});
    const p = await ctx.newPage();
    p.on('dialog', d => d.accept());
    p.on('console', m => { if (m.type() === 'error') problems.push(`[${tag}] console: ${m.text()}`); });
    p.on('pageerror', e => problems.push(`[${tag}] pageerror: ${e.message}`));
    p.on('response', r => { if (r.status() >= 400) problems.push(`[${tag}] HTTP ${r.status()} ${r.url()}`); });
    await p.goto(BASE + url); await p.evaluate(t => { localStorage.clear(); localStorage.setItem('bondhu_token', t); }, token); await p.reload();
    return p;
  }
  const nav = (p, text) => p.locator(`#sideNav .nav-item:has-text("${text}"), #bottomNav .nav-item:has-text("${text}")`).locator('visible=true').first().click();
  async function settle(p) { await p.waitForFunction(() => !document.querySelector('.skeleton-wrap')); await p.waitForTimeout(900); }
  const overflow = p => p.evaluate(() => document.documentElement.scrollWidth > innerWidth + 1);
  for (const [who, phone] of [['admin', '01700000001'], ['teacher', '01700000002']]) {
    for (const [w, h, size] of [[1366, 860, 'desktop'], [375, 812, 'mobile']]) {
      const tag = `${who}-${size}`;
      const p = await open(T[phone], w, h, tag, '/college');
      await p.waitForSelector('#sideNav .nav-item');
      for (const view of ['Overview', 'Classes & Sections', 'Students', 'Attendance', 'Exams', 'Learning Reports', 'Consultations']) {
        const t0 = Date.now();
        await nav(p, view); await settle(p);
        const ms = Date.now() - t0;
        const text = await p.locator('#view').innerText();
        let info = '';
        if (view === 'Overview') info = (await p.locator('.stat').allInnerTexts()).map(s => s.replace(/\n/g, ' ')).join(' | ');
        if (view === 'Students') { if (who === 'admin') await p.locator('.subtabs button:has-text("Enrolled")').click(); await p.waitForTimeout(800); info = 'rows=' + await p.locator('#view tbody tr').count(); }
        if (view === 'Attendance') info = 'register rows=' + await p.locator('#view .panel').first().locator('tbody tr').count() + ' report rows=' + await p.locator('#view .panel').nth(1).locator('tbody tr').count();
        if (view === 'Exams') { info = 'exams=' + await p.locator('#view details.card:not(.nctb-bank)').count(); await p.locator('#view details.card:has-text("মোল ধারণা") summary').first().click(); await p.waitForTimeout(900); info += ' results rows=' + await p.locator('#view details.card[open] tbody tr').count(); }
        if (view === 'Learning Reports') info = 'topic cards=' + await p.locator('#view details.topic-card').count() + ' class-help=' + await p.locator('#view .panel').nth(1).locator('details').count();
        if (view === 'Consultations') info = 'items=' + await p.locator('#view details.card').count() + (text.includes('Private note') ? ' (private notes visible)' : '');
        if (view === 'Classes & Sections') info = 'sections=' + await p.locator('#view .grid > .card').count();
        notes.push(`${tag} ${view}: ${ms}ms ${info}${await overflow(p) ? ' OVERFLOW' : ''}`);
        const file = `${who}-${size}-${view.replace(/[^a-z]+/gi, '-').toLowerCase()}.png`;
        await p.screenshot({path: path.join(OUT, file), fullPage: size === 'desktop' && !['Students', 'Learning Reports', 'Exams', 'Attendance'].includes(view)});
      }
      await p.context().close();
    }
  }
  for (const [w, h, size] of [[1366, 860, 'desktop'], [375, 812, 'mobile']]) {
    const p = await open(T['01999000004'], w, h, 'student-' + size, '/student');
    await p.waitForSelector('#v-home .grid .card'); await p.waitForTimeout(900);
    await p.screenshot({path: path.join(OUT, `student-${size}-home.png`)});
    await nav(p, 'Report'); await settle(p);
    notes.push(`student-${size} report: topics=${await p.locator('#v-report details.topic-card').count()} mistakes=${await p.locator('#v-report button:has-text("বুঝিয়ে দাও")').count()}`);
    await p.screenshot({path: path.join(OUT, `student-${size}-report.png`)});
    await nav(p, 'Institution'); await settle(p);
    await p.locator('[data-sub=support]').click(); await p.waitForTimeout(900);
    notes.push(`student-${size} teacher support: ${(await p.locator('#instBody').innerText()).replace(/\n/g, ' ').slice(0, 160)}`);
    await p.locator('[data-sub=attendance]').click(); await p.waitForTimeout(900);
    await p.screenshot({path: path.join(OUT, `student-${size}-attendance.png`)});
    await p.context().close();
  }
  await browser.close();
  console.log(notes.join('\n'));
  console.log('\nPROBLEMS (' + problems.length + ')\n' + [...new Set(problems)].join('\n'));
})().catch(e => { console.log(notes.join('\n')); console.log('SCRIPT FAIL', e.message.split('\n').slice(0, 4).join(' ')); console.log(problems.join('\n')); process.exit(1); });
