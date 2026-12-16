const {chromium} = require('playwright-core');
const BASE='http://127.0.0.1:8044', OUT='explore';
(async () => {
  const b = await chromium.launch({executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  for (const [path, btn, tag] of [['/student','তাসনিম','stu'],['/college','Demo Teacher','col'],['/teacher', null, 'tch']]) {
    const ctx = await b.newContext({viewport: {width: 1600, height: 1000}});
    const p = await ctx.newPage(); p.on('pageerror', e=>console.log('ERR', e.message));
    await p.goto(BASE + path, {waitUntil: 'networkidle'}); await p.waitForTimeout(1500);
    if (btn) { await p.click(`button:has-text("${btn}")`); await p.waitForTimeout(3500); }
    await p.screenshot({path: `${OUT}/${tag}-0.png`});
    const vis = await p.$$eval('button, a', bs => bs.filter(b=>b.offsetParent).map(b=>b.innerText.trim().replace(/\s+/g,' ').slice(0,40)).filter(Boolean));
    console.log(tag, vis.join(' | '));
    await ctx.close();
  }
  await b.close();
})();
