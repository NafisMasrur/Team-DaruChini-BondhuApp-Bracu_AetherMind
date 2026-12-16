// WCAG 2.2 AA check of the main screens with axe-core (automated rules only: contrast, names, labels, structure,
// target size). Phone (375) and laptop (1366) widths. Manual checks are listed in tests/mobile/WCAG-REPORT.md.
// Usage: node tests/mobile/wcag.cjs <baseUrl> <outJson> [pageName,...]
//   axe-core is looked up next to this file, in demo-video/, or in AXE_DIR (npm i axe-core in any folder).
const fs = require('fs'), path = require('path');
const {loadPlaywright, CHROME, login} = require('./lib.cjs');
const {chromium} = loadPlaywright();
const BASE = process.argv[2] || 'http://127.0.0.1:8056';
const OUT = path.resolve(process.argv[3] || 'wcag.json');
const FILTER = (process.argv[4] || '').split(',').filter(Boolean);

function axeSource() {
  const roots = [__dirname, path.join(__dirname, '..', '..', 'demo-video'), process.env.AXE_DIR].filter(Boolean);
  for (const r of roots) {
    try { return fs.readFileSync(require.resolve('axe-core/axe.min.js', {paths: [r]}), 'utf8'); } catch { /* next */ }
  }
  throw new Error('axe-core not found: npm i axe-core in tests/mobile, or set AXE_DIR');
}

const skipIntro = async p => {
  const g = p.locator('text=লগইন ছাড়াই ঘুরে দেখুন');
  if (await g.count()) { await g.first().click().catch(() => {}); await p.waitForTimeout(600); }
  const s = p.locator('#btnSkipHome'); if (await s.isVisible().catch(() => false)) await s.click();
};
const PAGES = [
  {name: 'landing', path: '/'},
  {name: 'showcase', path: '/showcase'},
  {name: 'app', path: '/app', prep: skipIntro},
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
  {name: 'school', path: '/school.html'},
  {name: 'operations', path: '/operations.html'},
];

(async () => {
  const AXE = axeSource();
  const browser = await chromium.launch({executablePath: CHROME});
  const report = [];
  for (const pg of PAGES.filter(p => !FILTER.length || FILTER.includes(p.name))) {
    for (const width of [375, 1366]) {
      const tok = pg.who ? await login(BASE, pg.who) : null;
      const ctx = await browser.newContext({viewport: {width, height: width < 768 ? 800 : 860}, locale: 'bn-BD', reducedMotion: 'reduce'});
      if (tok) await ctx.addInitScript(([k, t]) => localStorage.setItem(k, t), [tok.key, tok.token]);
      const p = await ctx.newPage();
      try {
        await p.goto(BASE + pg.path, {waitUntil: 'networkidle', timeout: 30000});
        if (pg.wait) await p.waitForSelector(pg.wait, {timeout: 15000}).catch(() => {});
        if (pg.prep) await pg.prep(p);
        await p.waitForTimeout(800);
        await p.addScriptTag({content: AXE});
        const res = await p.evaluate(() => window.axe.run(document, {
          runOnly: {type: 'tag', values: ['wcag2a', 'wcag2aa', 'wcag21a', 'wcag21aa', 'wcag22aa']},
          resultTypes: ['violations']}));
        const v = res.violations.map(x => ({id: x.id, impact: x.impact, help: x.help, count: x.nodes.length,
          nodes: x.nodes.slice(0, 6).map(n => ({target: n.target.join(' '), summary: (n.failureSummary || '').split('\n').slice(1, 3).join(' ').slice(0, 220)}))}));
        report.push({page: pg.name, width, violations: v});
        console.log(`${pg.name.padEnd(26)} ${width}  ${v.length ? v.map(x => `${x.id}×${x.count}`).join(', ') : 'clean'}`);
      } catch (e) {
        report.push({page: pg.name, width, error: String(e.message || e).slice(0, 200)});
        console.log(`${pg.name.padEnd(26)} ${width}  ERROR ${String(e.message || e).slice(0, 120)}`);
      }
      await ctx.close();
    }
  }
  await browser.close();
  fs.writeFileSync(OUT, JSON.stringify(report, null, 2));
  const bad = report.filter(r => r.error || r.violations.length).length;
  console.log(`\n${report.length - bad} of ${report.length} page/width runs clean. Details: ${OUT}`);
})();
