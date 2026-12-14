/* Optional features (spaced review, XP, study heatmap, custom exam). Each lives in feat-<name>.js and is loaded
   only when the local backend is running (bondhu-engine.js) and GET /features says that feature is switched on.
   With the backend off, or every feature off, nothing here changes the app. */
(function () {
  'use strict';
  const BN = '০১২৩৪৫৬৭৮৯';
  const app = () => window.BondhuApp;
  const listeners = [];
  let last = { view: null, lang: null };

  const F = {
    status: {},
    api: (path, opts) => window.BondhuEngine.call(path, opts),
    lang: () => (app() ? app().lang() : 'bn'),
    isBn: () => F.lang() === 'bn',
    tr: (bn, en) => (F.isBn() ? bn : en),
    /** Bangla digits in Bangla mode, for numbers and for text that holds numbers. */
    nf: (x) => (F.isBn() ? String(x).replace(/\d/g, (d) => BN[d]) : String(x)),
    esc: (v) => String(v ?? '').replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c])),
    pick: (obj, key) => (obj ? (F.isBn() ? obj[key + '_bn'] : obj[key + '_en']) || obj[key + '_bn'] || obj[key + '_en'] || '' : ''),
    /** Called after every app render with {view, lang, viewChanged, langChanged}. */
    onRender(fn) { listeners.push(fn); },

    /** A box on Home, under Today's Daily Plan; boxes keep their order whichever feature loads first. */
    homeSlot(id, order) {
      let host = document.getElementById('fxHomeSlots');
      if (!host) {
        const plan = document.getElementById('dailyPlanHero');
        if (!plan) return null;
        host = document.createElement('div');
        host.id = 'fxHomeSlots';
        host.className = 'fx-home-slots';
        plan.after(host);
      }
      let el = document.getElementById(id);
      if (!el) {
        el = document.createElement('div');
        el.id = id;
        el.dataset.order = order;
        el.hidden = true;
        const after = [...host.children].find((c) => Number(c.dataset.order) > order);
        host.insertBefore(el, after || null);
      }
      return el;
    },

    /** The mock-test modal with our own stage in it (one question at a time screens reuse its look). */
    openStage(owner) {
      const modal = document.getElementById('mockTestModal');
      let stage = document.getElementById('fxMockStage');
      if (!stage) {
        const setup = document.getElementById('mockStageSetup');
        stage = document.createElement('div');
        stage.id = 'fxMockStage';
        stage.dataset.extraMockStage = 'fx';
        setup.parentNode.appendChild(stage);
        document.getElementById('btnCloseMock').addEventListener('click', () => F.closeStage());
      }
      ['mockStageSetup', 'mockStageRun', 'mockStageResult', 'mockStagePractice'].forEach((id) => {
        const el = document.getElementById(id);
        if (el) el.classList.add('hidden');
      });
      stage.classList.remove('hidden');
      stage.dataset.owner = owner;
      stage.innerHTML = '';
      modal.classList.remove('hidden');
      const body = stage.closest('.mock-modal-card');
      if (body) body.scrollTop = 0;
      return stage;
    },
    closeStage() {
      const stage = document.getElementById('fxMockStage');
      if (stage && stage.dataset.owner) {
        const owner = stage.dataset.owner;
        stage.dataset.owner = '';
        (F.onClose[owner] || (() => {}))();
      }
      document.getElementById('mockTestModal').classList.add('hidden');
      if (app()) app().render();
    },
    onClose: {},

    /** "আজ", "কাল", "৩ দিন পরে" / "today", "tomorrow", "in 3 days". */
    inDays(n) {
      if (n <= 0) return F.tr('আজ', 'today');
      if (n === 1) return F.tr('কাল', 'tomorrow');
      return F.tr(`${F.nf(n)} দিন পরে`, `in ${n} days`);
    },
  };
  window.BondhuFeatures = F;

  function loadFeature(name) {
    const css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = `feat-${name}.css`;
    document.head.appendChild(css);
    const js = document.createElement('script');
    js.src = `feat-${name}.js`;
    js.onerror = () => console.warn('[Bondhu] feature file missing:', name);
    document.body.appendChild(js);
  }

  async function start() {
    const eng = window.BondhuEngine;
    if (!eng || !app() || !(await eng.ready)) return;
    const css = document.createElement('link');
    css.rel = 'stylesheet';
    css.href = 'feat-common.css';
    document.head.appendChild(css);
    try { F.status = await F.api('/features'); } catch (_) { return; }
    app().onRender(({ view, lang }) => {
      const info = { view, lang, viewChanged: view !== last.view, langChanged: lang !== last.lang };
      last = { view, lang };
      listeners.forEach((fn) => { try { fn(info); } catch (e) { console.error(e); } });
    });
    Object.entries(F.status).forEach(([name, s]) => { if (s && s.on) loadFeature(name); });
  }
  start();
})();
