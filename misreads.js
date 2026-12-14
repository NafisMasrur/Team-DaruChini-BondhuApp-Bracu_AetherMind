/* "ভুল বুঝেছে? জানাও": the review list of misread photos (Bondhu team), or a student's own reports. */
(() => {
  'use strict';
  const P = window.Portal, {$, esc, bn} = P;
  const DEMO = [{label: '🧑‍🏫 Demo Teacher', phone: '01700000002', pin: '2222'}, {label: '🏫 Demo Admin', phone: '01700000001', pin: '1111'}];
  const LABEL = {new: 'নতুন', seen: 'দেখা হয়েছে', fixed: 'ঠিক করা হয়েছে'};
  const SUBJ = {math: 'গণিত', physics: 'পদার্থবিজ্ঞান', chemistry: 'রসায়ন', higher_math: 'উচ্চতর গণিত', biology: 'জীববিজ্ঞান'};
  let filter = '';

  const when = iso => { try { return new Date(iso + 'Z').toLocaleString('bn-BD', {dateStyle: 'medium', timeStyle: 'short', timeZone: 'Asia/Dhaka'}); } catch { return iso; } };
  const pairs = list => list.map(c => `<span><s>${esc(c.read || '∅')}</s> → <b>${esc(c.fixed || '∅')}</b></span>`).join('');

  function item(m, team) {
    const subj = m.subject ? (SUBJ[String(m.subject).toLowerCase()] || m.subject) : '';
    return `<article class="mr-item" data-id="${m.id}">
      <div class="meta"><span class="badge ${esc(m.status)}">${esc(LABEL[m.status] || m.status)}</span><span>#${bn(m.id)}</span><span>${esc(when(m.created_at))}</span>
        ${subj ? `<span>📘 ${esc(subj)}${m.chapter ? ' · ' + esc(m.chapter) : ''}</span>` : ''}${m.klass ? `<span>শ্রেণি ${bn(m.klass)}</span>` : ''}
        ${m.ocr_engine ? `<span>পাঠক: ${esc(m.ocr_engine)}</span>` : ''}</div>
      <div class="mr-cols"><div class="mr-read"><small>ছবি থেকে যা পড়েছিল</small>${esc(m.read_text)}</div>
        <div class="mr-fixed"><small>শিক্ষার্থীর ঠিক করা লেখা</small>${esc(m.corrected_text)}</div></div>
      ${m.changes && m.changes.length ? `<div class="mr-changes"><b>ভুলগুলো:</b> ${pairs(m.changes)}</div>` : ''}
      ${team ? `<div class="mr-actions">
          ${['new', 'seen', 'fixed'].map(s => `<button type="button" class="ghost small" data-set="${s}"${m.status === s ? ' disabled' : ''}>${esc(LABEL[s])}</button>`).join('')}
          <input type="text" maxlength="300" placeholder="দলের নোট (যেমন: নতুন নিয়ম যোগ হয়েছে)" value="${esc(m.team_note)}" aria-label="দলের নোট">
          <button type="button" class="small" data-note>নোট রাখো</button></div>`
        : m.team_note ? `<div class="mr-changes"><b>দলের নোট:</b> ${esc(m.team_note)}</div>` : ''}
    </article>`;
  }

  async function team() {
    const r = await P.api('/misread/review' + (filter ? '?status=' + filter : ''));
    const c = r.counts;
    $('view').innerHTML = `
      <div class="grid">
        <div class="card"><div class="stat">${bn(r.total)}<small>মোট রিপোর্ট</small></div></div>
        <div class="card"><div class="stat">${bn(c.new)}<small>নতুন, দেখা বাকি</small></div></div>
        <div class="card"><div class="stat">${bn(c.fixed)}<small>পাঠক ঠিক করা হয়েছে</small></div></div>
      </div>
      <div class="panel" style="margin-top:16px"><h2 style="margin:0">🔁 Bondhu-এর শেখার চক্র</h2>
        <p class="mr-loop"><b>১. ছবি পড়ে</b> → <b>২. শিক্ষার্থী ভুল ধরিয়ে দেয়</b> → <b>৩. দল এখানে দেখে</b> → <b>৪. পাঠকের নিয়ম ঠিক হয়</b> → পরের বার সঠিক পড়ে</p>
        <h3 style="margin:14px 0 0;font-size:15px">সবচেয়ে বেশি যে ভুলগুলো হয়</h3>
        ${r.common.length ? `<div class="mr-pairs">${r.common.map(p => `<span class="mr-pair"><s>${esc(p.read || '∅')}</s> → <b>${esc(p.fixed || '∅')}</b> · ${bn(p.times)} বার</span>`).join('')}</div>` : '<p class="mr-loop">এখনো কোনো রিপোর্ট আসেনি।</p>'}
      </div>
      <div class="mr-filter" role="group" aria-label="অবস্থা অনুযায়ী দেখাও">
        ${[['', 'সব'], ['new', 'নতুন'], ['seen', 'দেখা হয়েছে'], ['fixed', 'ঠিক করা হয়েছে']].map(([k, t]) => `<button type="button" class="ghost small" data-filter="${k}" aria-pressed="${filter === k}">${t}</button>`).join('')}
      </div>
      ${r.items.length ? r.items.map(m => item(m, true)).join('') : '<div class="empty">এই তালিকায় কোনো রিপোর্ট নেই। শিক্ষার্থীরা ছবির প্রশ্নে "ভুল বুঝেছে? জানাও" চাপলে এখানে আসবে।</div>'}`;
    $('view').querySelectorAll('[data-filter]').forEach(b => { b.onclick = P.safe(async () => { filter = b.dataset.filter; await team(); }); });
    $('view').querySelectorAll('.mr-item').forEach(el => {
      const id = el.dataset.id;
      el.querySelectorAll('[data-set]').forEach(b => { b.onclick = P.safe(async () => { await P.api('/misread/' + id, 'PATCH', {status: b.dataset.set}); P.toast('অবস্থা বদলানো হয়েছে'); await team(); }); });
      const note = el.querySelector('[data-note]');
      if (note) note.onclick = P.safe(async () => { await P.api('/misread/' + id, 'PATCH', {team_note: el.querySelector('input').value}); P.toast('নোট রাখা হয়েছে'); });
    });
  }

  async function mine() {
    const r = await P.api('/misread/mine');
    $('view').innerHTML = `<div class="panel"><h2 style="margin:0">আমার পাঠানো রিপোর্ট</h2>
        <p class="mr-loop">ছবির প্রশ্ন ভুল পড়লে "ভুল বুঝেছে? জানাও" চেপে ঠিক লেখাটা পাঠাও। Bondhu-এর দল দেখে পাঠক ঠিক করে।</p></div>
      ${r.items.length ? r.items.map(m => item(m, false)).join('') : '<div class="empty">তুমি এখনো কোনো রিপোর্ট পাঠাওনি।</div>'}`;
  }

  async function load() {
    const me = await P.api('/me');
    $('who').textContent = me.name || '';
    $('app').hidden = false;
    const {reviewer} = await P.api('/misread/can-review');
    await (reviewer ? team() : mine());
  }

  async function start() {
    try { await load(); }
    catch (e) {
      if (e.status === 401) { P.authForm(load, 'ছবি পড়ার ভুলের তালিকা', DEMO); return; }
      $('app').hidden = false; $('view').innerHTML = `<div class="empty">${esc(e.message)}</div>`;
    }
  }
  $('signOut').onclick = e => { e.preventDefault(); P.signOut(); };
  if (P.token()) start(); else P.authForm(load, 'ছবি পড়ার ভুলের তালিকা', DEMO);
})();
