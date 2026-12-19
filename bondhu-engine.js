// Local-only bridge to the Bondhu backend (FastAPI). It turns on only when this page is served by the
// local backend (http://127.0.0.1:8000 or localhost) and /health answers. Anywhere else it stays off and
// the prototype keeps its built-in demo answers.
(function () {
  'use strict';
  const LOCAL = /^(127\.0\.0\.1|localhost|\[::1\])$/.test(location.hostname) && location.protocol.startsWith('http');
  const API = window.BONDHU_API || (LOCAL ? location.origin : null);
  const engine = { on: false, ready: null, ask: null };

  const studentToken = () => sessionStorage.getItem('bondhu_token') || localStorage.getItem('bondhu_token');
  const signedIn = studentToken();
  engine.studentSession = !!signedIn;
  async function api(path, opts = {}) {
    const headers = {};
    const token = signedIn || localStorage.getItem('bondhu_local_token');
    if (signedIn && signedIn !== studentToken()) {
      location.replace('/');
      throw new Error('Student session changed');
    }
    if (token) headers.Authorization = `Bearer ${token}`;
    if (opts.body) headers['Content-Type'] = 'application/json';
    const res = await fetch(API + path, { method: opts.method || 'GET', headers, body: opts.form || (opts.body && JSON.stringify(opts.body)) });
    if (res.status===401 && signedIn && signedIn===studentToken()) {
      const store=sessionStorage.getItem('bondhu_token') ? sessionStorage : localStorage;
      store.removeItem('bondhu_token');
      location.replace('/student?next=home');
    }
    const data = await res.json().catch(() => ({}));
    if (!res.ok) { const e = new Error(data.detail || `Error ${res.status}`); e.status = res.status; throw e; }
    return data;
  }

  // A demo student account on this computer only (random number + PIN kept in localStorage).
  async function signIn() {
    if (signedIn) {
      engine.student = await api('/me');
      return;
    }
    if (localStorage.getItem('bondhu_local_token')) {
      try { engine.student = await api('/me'); return; } catch (_) { localStorage.removeItem('bondhu_local_token'); }
    }
    let acc = JSON.parse(localStorage.getItem('bondhu_local_account') || 'null');
    const register = (a) => api('/auth/register', { method: 'POST', body: { ...a, name: 'Local Demo', klass: 10 } });
    let r;
    if (!acc) {
      // first visit: a fresh demo account, registered straight away (no login attempt, so no 401 in the console)
      acc = { phone: '017' + String(Math.floor(Math.random() * 1e8)).padStart(8, '0'), pin: '1234' };
      r = await register(acc);
      localStorage.setItem('bondhu_local_account', JSON.stringify(acc));
    } else {
      try { r = await api('/auth/login', { method: 'POST', body: acc }); }
      catch (e) {
        if (signedIn || e.status !== 401) throw e;   // only "no such account" (e.g. the database was reset) registers again
        r = await register(acc);
      }
    }
    localStorage.setItem('bondhu_local_token', r.token);
    engine.student = r.user || await api('/me').catch(() => null);
  }

  engine.ready = !API ? Promise.resolve(false) : fetch(API + '/health')
    .then((r) => (r.ok ? signIn().then(() => true) : false))
    .catch(() => false)
    .then((ok) => { engine.on = ok; if (ok) console.info('[Bondhu] Local engine connected:', API); return ok; })
    .then((ok) => { if (ok) api('/ask/ai-status').then((s) => { engine.ai = s; }).catch(() => {}); return ok; });

  // Once the student says "in bangla" / "বাংলায় বলো" (or "in English"), every later answer comes in that language.
  engine.replyLang = () => localStorage.getItem('bondhu_reply_lang');
  engine.ask = async function (text, lang) {
    // Send a standard speed unit even to local servers running the older parser.
    const body = { text: text.replace(/([0-9০-৯]\s*)(?:kmph|kph|(?:km|kilomet(?:er|re)s?)\s*(?:\/\s*|per\s+)(?:hours?|hrs?|h))\b/gi, '$1km/h') };
    const pref = engine.replyLang();
    if (pref) body.language = pref;
    else if (lang === 'bn' || lang === 'en') body.language = lang;
    let data;
    try { data = await api('/ask', { method: 'POST', body }); }
    catch (e) {
      if (signedIn || e.status !== 401) throw e;
      localStorage.removeItem('bondhu_local_token'); await signIn();
      data = await api('/ask', { method: 'POST', body });
    }
    if (data && (data.set_language === 'bn' || data.set_language === 'en')) localStorage.setItem('bondhu_reply_lang', data.set_language);
    return data;
  };
  // Photo -> text only (the student checks/fixes the text, then it goes through ask() like typed text).
  engine.readPhoto = async function (blob) {
    const type = ['image/png', 'image/jpeg', 'image/webp'].includes(blob.type) ? blob.type : 'image/png';
    const f = new FormData();
    f.append('image', blob, blob.name || ('photo.' + type.split('/')[1]));
    return api('/ask/photo/read', { method: 'POST', form: f });
  };
  engine.report = (doubtId) => api(`/ask/${doubtId}/report`, { method: 'POST' });
  // Any other JSON call for the optional features (feat-*.js); signs in again once if the session expired.
  engine.call = async function (path, opts = {}) {
    try { return await api(path, opts); }
    catch (e) {
      if (signedIn || e.status !== 401) throw e;
      localStorage.removeItem('bondhu_local_token'); await signIn();
      return api(path, opts);
    }
  };
  engine.checkHandle = (val) => api('/handles/check?handle=' + encodeURIComponent(val));
  engine.updateHandle = async function (val) {
    const r = await engine.call('/me/handle', { method: 'PATCH', body: { handle: val } });
    if (engine.student && r && r.handle) engine.student.handle = r.handle;
    return r;
  };

  window.BondhuEngine = engine;
})();
