// Screenshots of every /college tab for the teacher (and admin settings) at laptop and phone sizes.
// Usage: node shots.cjs <outDir> [baseUrl]   (read-only: only logs in and opens tabs)
const {chromium} = require('D:/Bondhu Final/demo-video/node_modules/playwright-core');
const fs = require('fs'), path = require('path');
const OUT = process.argv[2] || 'shots';
const BASE = process.argv[3] || 'http://127.0.0.1:8000';
fs.mkdirSync(OUT, {recursive: true});
const VIEWS = ['overview', 'academic', 'reports', 'inbox', 'consultations', 'exams', 'marking', 'students', 'sections', 'attendance'];
const problems = [];

async function login(phone, pin) {
  const r = await fetch(BASE + '/auth/login', {method: 'POST', headers: {'Content-Type': 'application/json'}, body: JSON.stringify({phone, pin})});
  const d = await r.json(); if (!d.token) throw new Error('login failed ' + JSON.stringify(d)); return d.token;
}
(async () => {
  const browser = await chromium.launch({channel: 'msedge', headless: true});
  const sizes = [['desktop', 1440, 900], ['mobile', 390, 844]];
  const who = [['teacher', '01700000002', '2222', VIEWS], ['admin', '01700000001', '1111', ['overview', 'settings']]];
  for (const [role, phone, pin, views] of who) {
    const tok = await login(phone, pin);
    for (const [tag, w, h] of sizes) {
      const ctx = await browser.newContext({viewport: {width: w, height: h}, deviceScaleFactor: 1});
      await ctx.addInitScript(t => { localStorage.setItem('bondhu_institution_token', t); }, tok);
      const p = await ctx.newPage();
      p.on('pageerror', e => problems.push(`${role}/${tag} pageerror ${e.message}`));
      p.on('console', m => { if (m.type() === 'error' && !/Failed to load resource/.test(m.text())) problems.push(`${role}/${tag} console ${m.text()}`); });
      for (const v of views) {
        await p.goto(BASE + '/college#' + v);
        await p.waitForSelector('#view .view-enter, #view.view-enter', {timeout: 15000}).catch(() => problems.push(`${role}/${tag}/${v} no render`));
        await p.waitForTimeout(900);
        const over = await p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
        if (over > 1) problems.push(`${role}/${tag}/${v} horizontal overflow ${over}px`);
        await p.screenshot({path: path.join(OUT, `${role}-${v}-${tag}.png`), fullPage: true});
      }
      await ctx.close();
    }
  }
  await browser.close();
  console.log(problems.length ? problems.join('\n') : 'no problems');
})().catch(e => { console.error(e); process.exit(1); });
