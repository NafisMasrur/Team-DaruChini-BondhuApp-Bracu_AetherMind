// Screenshots of the smart alert (স্মার্ট সতর্কতা) for the teacher. Usage: node tests/mobile/alerts-shots.cjs <baseUrl> <outDir>
// Run against a server on a COPY of the lean demo db where তাসনিম has already submitted the live exam.
const fs = require('fs'), path = require('path');
const {loadPlaywright, CHROME, login} = require('./lib.cjs');
const {chromium} = loadPlaywright();
const BASE = process.argv[2] || 'http://127.0.0.1:8011';
const OUT = path.resolve(process.argv[3] || 'alerts-shots');
fs.mkdirSync(OUT, {recursive: true});
(async () => {
  const browser = await chromium.launch({executablePath: CHROME});
  for (const [who, w, h] of [['teacher', 1366, 900], ['teacher', 390, 844], ['admin', 1366, 900]]) {
    const tok = await login(BASE, who);
    const ctx = await browser.newContext({viewport: {width: w, height: h}, deviceScaleFactor: 2, locale: 'bn-BD', isMobile: w < 768, hasTouch: w < 768});
    await ctx.addInitScript(([k, t]) => localStorage.setItem(k, t), [tok.key, tok.token]);
    const p = await ctx.newPage();
    const errors = []; p.on('pageerror', e => errors.push(e.message));
    await p.goto(BASE + '/college#overview');
    await p.waitForSelector('.smart-alerts .sa-item', {timeout: 20000});
    await p.waitForTimeout(600);
    const tag = `${who}-${w}`;
    await p.locator('.smart-alerts').screenshot({path: path.join(OUT, `${tag}-panel.png`)});
    if (who === 'teacher') {
      await p.click('main .top .bell');
      await p.waitForSelector('dialog .note-row');
      await p.waitForTimeout(400);
      await p.screenshot({path: path.join(OUT, `${tag}-bell.png`)});
      await p.click('dialog .note-row >> nth=0');
      await p.waitForSelector('dialog .sa-reasons');
      await p.waitForTimeout(400);
      await p.screenshot({path: path.join(OUT, `${tag}-alert.png`), fullPage: false});
    }
    console.log(tag, errors.length ? 'ERRORS ' + errors.join(' | ') : 'ok');
    await ctx.close();
  }
  await browser.close();
})().catch(e => { console.error(e); process.exit(1); });
