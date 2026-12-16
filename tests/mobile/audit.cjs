// Measures every routed page at phone, tablet and desktop widths: page and nested overflow, text below 14px,
// controls below 44/24 CSS px, the typeface Chrome really drew, and page errors. Writes report.json + screenshots.
// Usage: node tests/mobile/audit.cjs <baseUrl> <outDir> [pageFilter] [widths]
//   Run it against a server started on a COPY of the database (see tests/mobile/README.md). Never production.
const fs = require('fs'), path = require('path');
const {loadPlaywright, CHROME, login, measure, renderedFonts} = require('./lib.cjs');
const {chromium} = loadPlaywright();
const BASE = process.argv[2] || 'http://127.0.0.1:8055';
const OUT = path.resolve(process.argv[3] || 'mobile-audit');
const FILTER = (process.argv[4] || '').split(',').filter(Boolean);
const WIDTHS = (process.argv[5] || '320,360,375,390,412,768,1024,1366').split(',').map(Number);
const SHOTS = new Set([375, 1366]);
fs.mkdirSync(OUT, {recursive: true});

const PAGES = [
  {name: 'landing', path: '/'},
  {name: 'app', path: '/app', prep: async p => { const g = p.locator('text=লগইন ছাড়াই ঘুরে দেখুন'); if (await g.count()) { await g.first().click().catch(() => {}); await p.waitForTimeout(600); } const s = p.locator('#btnSkipHome'); if (await s.isVisible().catch(() => false)) await s.click(); }},
  {name: 'college-signin', path: '/college'},
  {name: 'college-overview', path: '/college#overview', who: 'admin', wait: '.section-heat'},
  {name: 'college-overview-teacher', path: '/college#overview', who: 'teacher', wait: '.section-heat'},
  {name: 'college-academic', path: '/college#academic', who: 'admin', wait: '.heat, .empty'},
  {name: 'college-exams', path: '/college#exams', who: 'admin'},
  {name: 'college-attendance', path: '/college#attendance', who: 'admin'},
  {name: 'college-consultations', path: '/college#consultations', who: 'teacher'},
  {name: 'student-signin', path: '/student'},
  {name: 'student-home', path: '/student', who: 'student'},
  {name: 'teacher-signin', path: '/teacher'},
  {name: 'teacher-home', path: '/teacher', who: 'tutor'},
  {name: 'practice', path: '/practice'},
  {name: 'questions', path: '/questions'},
  {name: 'lessons', path: '/lessons.html'},
  {name: 'demo', path: '/demo'},
  {name: 'school', path: '/school.html'},
  {name: 'operations', path: '/operations.html'},
];
const FONT_PROBES = ['h1', 'h2', 'h3', 'p', 'button', 'label', 'th small', 'td', '.ux-heat th small', '.sum-topic', '.sum-count', 'small'];

(async () => {
  const browser = await chromium.launch({executablePath: CHROME});
  const report = [];
  const tokens = {};
  for (const pg of PAGES.filter(p => !FILTER.length || FILTER.includes(p.name))) {
    if (pg.who && !tokens[pg.who]) tokens[pg.who] = await login(BASE, pg.who);
    for (const width of WIDTHS) {
      const ctx = await browser.newContext({viewport: {width, height: width < 768 ? 800 : 900}, deviceScaleFactor: 1, locale: 'bn-BD', hasTouch: width < 768});
      if (pg.who) await ctx.addInitScript(([k, t]) => { localStorage.setItem(k, t); localStorage.setItem('bondhu_intro_seen', '1'); }, [tokens[pg.who].key, tokens[pg.who].token]);
      const page = await ctx.newPage();
      const errors = [];
      page.on('pageerror', e => errors.push('pageerror: ' + e.message.slice(0, 160)));
      page.on('console', m => { if (m.type() === 'error') errors.push('console: ' + m.text().slice(0, 160)); });
      try {
        await page.goto(BASE + pg.path, {waitUntil: 'networkidle', timeout: 30000});
        if (pg.prep) await pg.prep(page);
        if (pg.wait) await page.waitForSelector(pg.wait, {timeout: 15000}).catch(() => errors.push('wait timeout: ' + pg.wait));
        await page.evaluate(() => document.fonts.ready);
        await page.waitForTimeout(700);
        const m = await page.evaluate(measure);
        const fonts = width === 375 || width === 1366 ? await renderedFonts(page, FONT_PROBES) : undefined;
        if (SHOTS.has(width)) await page.screenshot({path: path.join(OUT, `${pg.name}-${width}.png`), fullPage: true});
        report.push({page: pg.name, width, ...m, fonts, errors});
        const pageScroll = m.doc.scrollWidth > m.doc.clientWidth;
        console.log(`${pg.name.padEnd(26)} ${String(width).padStart(4)}  page-x:${pageScroll ? 'YES ' + m.doc.scrollWidth : 'no'}  nested:${m.nested.filter(n => !n.optional).length}  <14px:${m.text.below14}/${m.text.elements} (bn ${m.text.below14Bangla}) min ${m.text.min.toFixed(2)}  ctl<44:${m.controls.under44}/${m.controls.total} <24:${m.controls.under24}  err:${errors.length}`);
      } catch (e) {
        report.push({page: pg.name, width, failed: String(e).slice(0, 200), errors});
        console.log(`${pg.name} ${width} FAILED ${String(e).slice(0, 120)}`);
      }
      await ctx.close();
    }
  }
  fs.writeFileSync(path.join(OUT, 'report.json'), JSON.stringify(report, null, 1));
  await browser.close();
})();
