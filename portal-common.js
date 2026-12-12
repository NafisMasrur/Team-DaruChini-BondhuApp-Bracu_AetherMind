/* Shared helpers for the /student and /college portals. Every access decision is made by the API. */
window.Portal = (() => {
  'use strict';
  const base = window.BONDHU_API || (location.protocol === 'file:' ? 'http://127.0.0.1:8000' : '');
  const $ = id => document.getElementById(id);
  const esc = v => String(v ?? '').replace(/[&<>"']/g, c => ({'&':'&amp;','<':'&lt;','>':'&gt;','"':'&quot;',"'":'&#39;'}[c]));
  const BN = '০১২৩৪৫৬৭৮৯';
  const bn = v => String(v ?? '').replace(/\d/g, d => BN[d]);
  const token = () => localStorage.getItem('bondhu_token') || '';

  async function api(path, method = 'GET', body) {
    const r = await fetch(base + path, {method, headers: {'Content-Type': 'application/json', Authorization: 'Bearer ' + token()},
      body: body === undefined ? undefined : JSON.stringify(body)});
    let data = null;
    try { data = await r.json(); } catch { data = {}; }
    if (!r.ok) {
      const err = new Error(typeof data.detail === 'string' ? data.detail : Array.isArray(data.detail) ? data.detail.map(d => d.msg).join('; ') : 'Request failed');
      err.status = r.status;
      if (r.status === 401) { localStorage.removeItem('bondhu_token'); }
      throw err;
    }
    return data;
  }

  let toastTimer;
  function toast(text, error = false) {
    let el = $('toast');
    if (!el) { el = document.createElement('div'); el.id = 'toast'; el.setAttribute('role', 'status'); el.setAttribute('aria-live', 'polite'); document.body.append(el); }
    el.className = 'notice' + (error ? ' error' : '');
    el.textContent = text; el.hidden = false;
    clearTimeout(toastTimer); toastTimer = setTimeout(() => { el.hidden = true; }, error ? 6000 : 3500);
  }
  const safe = fn => async event => { event?.preventDefault?.(); try { await fn(event); } catch (e) { toast(e.message, true); if (e.status === 401) location.reload(); } };

  const when = ts => ts ? new Date(ts * 1000).toLocaleString('bn-BD', {day: 'numeric', month: 'short', hour: 'numeric', minute: '2-digit'}) : '';
  const day = ts => ts ? new Date(ts * 1000).toLocaleDateString('bn-BD', {day: 'numeric', month: 'short', year: 'numeric'}) : '';
  const localISO = (d = new Date()) => new Date(d.getTime() - d.getTimezoneOffset() * 60000).toISOString();
  const today = () => localISO().slice(0, 10);
  const fromLocalInput = v => v ? new Date(v).getTime() / 1000 : null;
  const toLocalInput = ts => ts ? localISO(new Date(ts * 1000)).slice(0, 16) : '';

  const STATUS = {pending: 'অনুমোদনের অপেক্ষায়', active: 'Enrolled', rejected: 'অনুমোদন হয়নি', upcoming: 'Upcoming', ongoing: 'চলছে', completed: 'শেষ',
    needs_support: 'বেশি সাহায্য দরকার', early_signal: 'নজর রাখো', on_track: 'ঠিক আছে', open: 'Follow-up বাকি', scheduled: 'Scheduled', resolved: 'সমাধান হয়েছে',
    present: 'উপস্থিত', absent: 'অনুপস্থিত', late: 'দেরিতে', excused: 'ছুটি', incorrect: 'ভুল', unanswered: 'উত্তর দেওয়া হয়নি'};
  const badge = (key, text) => `<span class="badge ${esc(key)}">${esc(text || STATUS[key] || key)}</span>`;
  const SUBJECT = {math: 'গণিত', higher_math: 'উচ্চতর গণিত', physics: 'পদার্থবিজ্ঞান', chemistry: 'রসায়ন'};
  const KIND = {school: 'স্কুল', college: 'কলেজ', coaching: 'কোচিং'};

  function authForm(onDone, title) {
    const box = $('auth');
    box.innerHTML = `<div class="panel auth"><a class="brand" href="/"><img src="bondhu-logo.png" alt=""><div><strong>বন্ধু</strong><small>বন্ধু বোঝে তোমাকে</small></div></a>
      <h1>${esc(title)}</h1><p>তোমার Bondhu account দিয়ে ঢোকো। নতুন হলে account তৈরি করো।</p>
      <form id="authForm"><label>মোবাইল নম্বর<input name="phone" type="tel" autocomplete="username" required placeholder="01712345678"></label>
      <label>PIN (৪–৬ সংখ্যা)<input name="pin" type="password" inputmode="numeric" autocomplete="current-password" pattern="[0-9]{4,6}" required minlength="4" maxlength="6"></label>
      <label>নাম (শুধু নতুন account-এর জন্য)<input name="name" maxlength="80" autocomplete="name"></label>
      <div class="row"><button name="action" value="login">Sign in</button><button class="ghost" name="action" value="register">নতুন account</button></div></form></div>`;
    $('authForm').onsubmit = safe(async event => {
      const f = new FormData(event.target), action = event.submitter?.value || 'login';
      if (action === 'register' && !String(f.get('name') || '').trim()) throw new Error('নতুন account-এর জন্য নাম লেখো।');
      const r = await api('/auth/' + action, 'POST', {phone: f.get('phone'), pin: f.get('pin'), name: f.get('name') || ''});
      localStorage.setItem('bondhu_token', r.token);
      box.hidden = true;
      await onDone();
    });
    box.hidden = false;
  }

  function signOut() { localStorage.removeItem('bondhu_token'); location.reload(); }

  return {$, esc, bn, api, toast, safe, when, day, today, fromLocalInput, toLocalInput, STATUS, badge, SUBJECT, KIND, authForm, signOut, token};
})();
