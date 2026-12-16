const {chromium} = require('playwright-core');
const BASE='http://127.0.0.1:8044', OUT='explore';
const plans = [
 ['/student','তাসনিম','stu',['হোম','আমার শিক্ষকবৃন্দ','লার্নিং পাসপোর্ট','পরীক্ষা','আমার রিপোর্ট','শেখো','আমার প্রতিষ্ঠান']],
 ['/college','Demo Teacher','col',['সারসংক্ষেপ','একাডেমিক বিশ্লেষণ','শিক্ষার্থী সহায়তা','পরীক্ষা','উপস্থিতি']],
 ['/college','Demo Admin','adm',['সারসংক্ষেপ','Learning reports']],
];
(async () => {
  const b = await chromium.launch({executablePath: 'C:/Program Files/Google/Chrome/Application/chrome.exe'});
  for (const [path, btn, tag, tabs] of plans) {
    const ctx = await b.newContext({viewport: {width: 1600, height: 1000}});
    const p = await ctx.newPage(); p.on('pageerror', e=>console.log('ERR', e.message));
    await p.goto(BASE + path, {waitUntil: 'networkidle'}); await p.waitForTimeout(1500);
    await p.click(`button:has-text("${btn}")`); await p.waitForTimeout(3000);
    let i=0;
    for (const t of tabs) {
      try { await p.locator(`nav >> text="${t}"`).first().click({timeout:4000}); } catch { try { await p.locator(`text="${t}"`).first().click({timeout:4000}); } catch(e) { console.log('miss', tag, t); continue; } }
      await p.waitForTimeout(2500);
      await p.screenshot({path: `${OUT}/${tag}-t${i++}.png`, fullPage: true});
      console.log(tag, t, (await p.innerText('main').catch(()=>p.innerText('body'))).replace(/\s+/g,' ').slice(0, 500));
    }
    await ctx.close();
  }
  await b.close();
})();
