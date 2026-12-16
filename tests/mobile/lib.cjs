// Shared helpers for the mobile readability checks. No new framework: playwright-core driving the Chrome already
// installed on this computer. playwright-core is looked up next to this file first, then in demo-video/.
const path = require('path');
const fs = require('fs');

function loadPlaywright() {
  const roots = [__dirname, path.join(__dirname, '..', '..', 'demo-video')];
  for (const r of roots) {
    try { return require(require.resolve('playwright-core', {paths: [r]})); } catch { /* next */ }
  }
  throw new Error('playwright-core not found. Run "npm i playwright-core" in tests/mobile or demo-video.');
}

const CHROME = process.env.CHROME || ['C:/Program Files/Google/Chrome/Application/chrome.exe',
  'C:/Program Files (x86)/Microsoft/Edge/Application/msedge.exe', '/opt/pw-browsers/chromium'].find(p => fs.existsSync(p));

// Demo accounts of the local seeded database (illustrative people, never real students). Tests run on a COPY.
const ACCOUNTS = {
  admin: {phone: '01700000001', pin: '1111', key: 'bondhu_institution_token'},
  teacher: {phone: '01700000002', pin: '2222', key: 'bondhu_institution_token'},
  tutor: {phone: '01811000002', pin: '1234', key: 'bondhu_teacher_token'},
  student: {phone: '01999000001', pin: '2468', key: 'bondhu_token'},
};

async function login(base, who) {
  const a = ACCOUNTS[who];
  const r = await fetch(base + '/auth/login', {method: 'POST', headers: {'content-type': 'application/json'}, body: JSON.stringify({phone: a.phone, pin: a.pin})});
  if (!r.ok) throw new Error('login failed for ' + who + ': ' + r.status);
  return {key: a.key, token: (await r.json()).token};
}

// Runs in the page: overflow, small text, touch targets and the typefaces the page asks for.
function measure() {
  const vw = document.documentElement.clientWidth;
  const doc = {scrollWidth: document.documentElement.scrollWidth, clientWidth: vw, bodyScroll: document.body.scrollWidth};
  const visible = el => { const r = el.getBoundingClientRect(); const s = getComputedStyle(el); return r.width > 0 && r.height > 0 && s.visibility !== 'hidden' && s.display !== 'none' && !el.closest('[hidden],[aria-hidden=true]'); };
  // nested horizontal overflow: any box whose content is wider than the box itself
  const nested = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!visible(el)) continue;
    const s = getComputedStyle(el);
    if (el.scrollWidth > el.clientWidth + 2 && el.clientWidth > 0 && ['auto', 'scroll'].includes(s.overflowX)) {
      nested.push({sel: el.tagName.toLowerCase() + (el.id ? '#' + el.id : '') + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/).slice(0, 2).join('.') : ''),
        content: el.scrollWidth, box: el.clientWidth, optional: !!el.closest('[data-optional-scroll]')});
    }
  }
  // elements that stick out of the viewport (would cause page-level sideways scroll or be cut off)
  const outside = [];
  for (const el of document.querySelectorAll('body *')) {
    if (!visible(el)) continue;
    const r = el.getBoundingClientRect();
    if (r.right > vw + 1 && !el.closest('[data-optional-scroll]') && !hasScrollAncestor(el)) outside.push(el.tagName.toLowerCase() + (el.className && typeof el.className === 'string' ? '.' + el.className.trim().split(/\s+/)[0] : '') + ' ' + Math.round(r.right));
  }
  function hasScrollAncestor(el) { for (let p = el.parentElement; p && p !== document.body; p = p.parentElement) { const o = getComputedStyle(p).overflowX; if (o === 'auto' || o === 'scroll' || o === 'hidden' || o === 'clip') return true; } return false; }
  // text: every element with its own non-empty text node
  const bangla = /[\u0980-\u09FF]/;
  let textEls = 0, small = 0, smallBn = 0, minSize = 99; const smallSamples = [];
  const families = {};
  for (const el of document.querySelectorAll('body *')) {
    if (!visible(el)) continue;
    const own = [...el.childNodes].filter(n => n.nodeType === 3).map(n => n.textContent.trim()).join(' ');
    if (!own) continue;
    textEls++;
    const s = getComputedStyle(el);
    const fs = parseFloat(s.fontSize);
    const fam = s.fontFamily.split(',')[0].replace(/["']/g, '').trim();
    families[fam] = (families[fam] || 0) + 1;
    if (fs < 14) { small++; if (bangla.test(own)) smallBn++; if (smallSamples.length < 8) smallSamples.push(fs.toFixed(2) + 'px ' + own.slice(0, 30)); }
    minSize = Math.min(minSize, fs);
  }
  // controls under 44 and under 24 CSS px
  let controls = 0, under44 = 0, under24 = 0; const tinyControls = [];
  for (const el of document.querySelectorAll('button, a[href], input:not([type=hidden]), select, textarea, [role=button], [role=tab], summary')) {
    if (!visible(el)) continue;
    if (el.tagName === 'INPUT' && ['checkbox', 'radio'].includes(el.type) && el.closest('label')) continue;   // the label is the target
    if (el.tagName === 'A' && el.closest('p,li') && getComputedStyle(el).display === 'inline') continue;      // inline text links are exempt (WCAG 2.5.8)
    controls++;
    const r = el.getBoundingClientRect();
    if (r.height < 44 || r.width < 44) under44++;
    if (r.height < 24 || r.width < 24) { under24++; if (tinyControls.length < 6) tinyControls.push(el.tagName.toLowerCase() + ' ' + Math.round(r.width) + 'x' + Math.round(r.height) + ' ' + (el.textContent || el.getAttribute('aria-label') || '').trim().slice(0, 20)); }
  }
  return {doc, nested: nested.slice(0, 12), outside: outside.slice(0, 8), text: {elements: textEls, below14: small, below14Bangla: smallBn, min: minSize, samples: smallSamples},
    families, controls: {total: controls, under44, under24, samples: tinyControls}};
}

// Typeface actually used to draw a node (not just what CSS asks for): CDP CSS.getPlatformFontsForNode.
async function renderedFonts(page, selectors) {
  const cdp = await page.context().newCDPSession(page);
  await cdp.send('DOM.enable'); await cdp.send('CSS.enable');
  const {root} = await cdp.send('DOM.getDocument', {depth: -1});
  const out = {};
  for (const sel of selectors) {
    try {
      const {nodeId} = await cdp.send('DOM.querySelector', {nodeId: root.nodeId, selector: sel});
      if (!nodeId) continue;
      const {fonts} = await cdp.send('CSS.getPlatformFontsForNode', {nodeId});
      out[sel] = fonts.map(f => f.familyName + (f.isCustomFont ? '' : ' (system)') + ' ×' + f.glyphCount).join(', ');
    } catch { /* selector absent */ }
  }
  await cdp.detach();
  return out;
}

module.exports = {loadPlaywright, CHROME, ACCOUNTS, login, measure, renderedFonts};
