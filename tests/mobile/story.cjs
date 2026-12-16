// Clicks through the whole judge story in /showcase (every scenario and every screen inside it) at phone and laptop
// size, the way a presenter would. For each screen: it opened signed in (not a sign-in page), the key content is
// there, no script errors, no sideways page scroll. Screenshots go to <outDir>.
// Usage: node tests/mobile/story.cjs <baseUrl> <outDir>      (run against a server on a COPY of the demo database)
const fs = require('fs'), path = require('path');
const {loadPlaywright, CHROME} = require('./lib.cjs');
const {chromium} = loadPlaywright();
const BASE = process.argv[2] || 'http://127.0.0.1:8056';
const OUT = path.resolve(process.argv[3] || 'story');
fs.mkdirSync(OUT, {recursive: true});

// what each screen must show, in scene order (scene index -> view index -> check)
const EXPECT = [
  [{text: /বন্ধু/}],
  [{sel: '.section-heat', text: /হিটম্যাপ|সেকশন/}, {sel: '.heat, .empty'}, {text: /পরীক্ষা/}],
  [{text: /তাসনিম/}, {text: /তাসনিম|দক্ষতা/}, {text: /বার্তা|অনুরোধ|সাহায্য/}, {text: /পরামর্শ/}],
  [{text: /৩০%|30%/, text2: /৮০%|80%/}],
  [{text: /আজকের ডেইলি প্ল্যান|Today/, visible: '#screen-home'}, {visible: '#screen-mistakes'}],
  [{text: /সমত্বরণ গতির সমীকরণ|ধাপে ধাপে সমাধান/, wait: 9000}],
  [{text: /Zn|জিংক|CuSO/}, {text: /ওহম|Ohm|রোধ/}],
  [],
];

(async () => {
  const browser = await chromium.launch({executablePath: CHROME});
  const results = [];
  for (const [label, width, height] of [['laptop', 1366, 860], ['phone', 390, 844]]) {
    const ctx = await browser.newContext({viewport: {width, height}, locale: 'bn-BD', hasTouch: width < 768, isMobile: width < 768});
    const p = await ctx.newPage();
    const errors = [];
    p.on('pageerror', e => errors.push(e.message));
    p.on('console', m => { if (m.type() === 'error' && !/favicon|ERR_ABORTED|404/.test(m.text())) errors.push('console: ' + m.text()); });
    await p.goto(BASE + '/showcase', {waitUntil: 'networkidle'});
    await p.evaluate(() => sessionStorage.clear());
    await p.goto(BASE + '/showcase', {waitUntil: 'networkidle'});
    for (let s = 0; s < EXPECT.length; s++) {
      if (s > 0) await p.click('#next');
      await p.waitForTimeout(400);
      const views = Math.max(1, await p.locator('#notes [data-v]').count());
      for (let v = 0; v < views; v++) {
        if (v > 0) await p.click(`#notes [data-v="${v}"]`);
        const exp = EXPECT[s][v] || {};
        const name = `${label} scene ${s} view ${v}`;
        errors.length = 0;
        await p.waitForTimeout(exp.wait || 3500);
        try {
          if (s === EXPECT.length - 1) {
            const t = await p.locator('#closing').innerText();
            if (!/বন্ধু/.test(t)) throw new Error('closing card empty');
          } else {
            const f = p.frameLocator('#frame');
            const fr = await (await p.$('#frame')).contentFrame();
            if (!fr) throw new Error('screen did not load');
            await fr.waitForLoadState('networkidle').catch(() => {});
            if (exp.sel) await fr.waitForSelector(exp.sel, {timeout: 12000});
            if (exp.visible && !(await fr.locator(exp.visible).isVisible())) throw new Error(exp.visible + ' is not the screen shown');
            const info = await fr.evaluate(() => ({
              text: document.body.innerText,
              signin: !!document.querySelector('#auth:not([hidden]) input[type=password], #auth:not([hidden]) input[inputmode=numeric]'),
              sw: document.documentElement.scrollWidth, cw: document.documentElement.clientWidth, url: location.pathname + location.hash}));
            if (info.signin) throw new Error('opened on the sign-in page: ' + info.url);
            if (exp.text && !exp.text.test(info.text)) throw new Error(`missing ${exp.text} on ${info.url}`);
            if (exp.text2 && !exp.text2.test(info.text)) throw new Error(`missing ${exp.text2} on ${info.url}`);
            if (info.sw > info.cw + 1) throw new Error(`sideways scroll ${info.sw} > ${info.cw} on ${info.url}`);
            void f;
          }
          if (errors.length) throw new Error('script errors: ' + errors.slice(0, 3).join(' | '));
          results.push({name, ok: true}); console.log('PASS', name);
        } catch (e) {
          results.push({name, ok: false, error: String(e.message || e).slice(0, 300)}); console.log('FAIL', name, '\n    ', String(e.message || e).slice(0, 300));
        }
        await p.screenshot({path: path.join(OUT, `${label}-s${s}-v${v}.png`)});
      }
    }
    await ctx.close();
  }
  await browser.close();
  fs.writeFileSync(path.join(OUT, 'story.json'), JSON.stringify(results, null, 2));
  const bad = results.filter(r => !r.ok).length;
  console.log(`\n${results.length - bad} / ${results.length} story screens pass`);
  process.exitCode = bad ? 1 : 0;
})();
