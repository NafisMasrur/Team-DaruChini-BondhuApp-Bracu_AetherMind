const {chromium} = require('playwright-core');
const BASE = process.argv[2] || 'http://127.0.0.1:8000';
const OUT = process.argv[3] || 'explore';
(async () => {
  const b = await chromium.launch({executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe', headless: true});
  const p = await b.newPage({viewport: {width: 1440, height: 900}});
  for (const [n, u] of [['home','/'],['practice','/practice'],['sims','/sims.html'],['student','/student'],['college','/college'],['teacher','/teacher'],['lessons','/lessons.html'],['questions','/questions.html?mode=student'],['demo','/demo.html']]) {
    try { await p.goto(BASE + u, {waitUntil: 'networkidle', timeout: 20000}); } catch (e) { console.log(n, e.message.slice(0,80)); }
    await p.waitForTimeout(2500);
    await p.screenshot({path: `${OUT}/${n}.png`});
    console.log(n, (await p.innerText('body')).replace(/\s+/g,' ').slice(0, 300));
  }
  await b.close();
})();
