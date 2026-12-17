/* Shared pieces of the teacher-support features for /student and /college: labels, chips, a dialog and the
   notification bell. Loaded after portal-common.js and before student-support.js / college-support.js. */
window.Support = (() => {
  'use strict';
  const {esc, bn, api, safe, when} = Portal;
  const REQ = {new: 'নতুন', viewed: 'দেখা হয়েছে', in_progress: 'কাজ চলছে', consultation_scheduled: 'পরামর্শ নির্ধারিত',
    awaiting_student: 'শিক্ষার্থীর উত্তরের অপেক্ষায়', resolved: 'সমাধান হয়েছে', reassessment_required: 'পুনঃমূল্যায়ন দরকার'};
  const REQ_TONE = {new: 'red', viewed: 'gold', in_progress: 'blue', consultation_scheduled: 'blue', awaiting_student: 'gold', resolved: 'green', reassessment_required: 'gold'};
  const REASON = {concept: 'ধারণাটা বুঝিনি', question: 'প্রশ্নটা বুঝতে পারিনি', calculation: 'হিসাবে ভুল হয়', another_explanation: 'অন্যভাবে বুঝিয়ে দিন',
    diagram: 'চিত্র / ডায়াগ্রাম বুঝিনি', consultation: 'সামনাসামনি কথা বলতে চাই', shy: 'ক্লাসে জিজ্ঞেস করতে সংকোচ হয়', other: 'অন্য কারণ'};
  const WANT = {written: 'লিখিত ব্যাখ্যা', individual: 'একক পরামর্শ', group: 'গ্রুপ সেশন', practice: 'অনুশীলনের প্রশ্ন'};
  const SCOPE = {exam: 'পুরো পরীক্ষা', subject: 'বিষয়', chapter: 'অধ্যায়', topic: 'টপিক', question: 'একটি প্রশ্ন', cq_part: 'সৃজনশীলের একটি অংশ'};
  const WEAK = {strong: 'ভালো আছে', practice: 'আরও অনুশীলন', intervention: 'সাহায্য দরকার', insufficient: 'তথ্য কম'};
  const CONF = {high: 'নিশ্চয়তা বেশি', medium: 'নিশ্চয়তা মাঝারি', low: 'নিশ্চয়তা কম'};
  const MISTAKE = {concept: 'ধারণাগত ভুল', calculation: 'হিসাবের ভুল', unit: 'এককের ভুল', reading: 'প্রশ্ন / চিত্র পড়ায় ভুল', unanswered: 'উত্তর দেয়নি'};
  const OUTCOME = {correct: 'সঠিক', incorrect: 'ভুল', partial: 'আংশিক', unanswered: 'উত্তর দেওয়া হয়নি', pending: 'শিক্ষক নম্বর দেননি'};
  const SUBJECT = Object.assign({}, Portal.SUBJECT);

  const chip = (tone, text) => `<span class="chip ${tone}">${esc(text)}</span>`;
  const reqChip = s => chip(REQ_TONE[s] || 'gold', REQ[s] || s);
  const outChip = o => chip({correct: 'green', incorrect: 'red', partial: 'gold', unanswered: 'grey', pending: 'blue'}[o] || 'grey', OUTCOME[o] || o);
  const weakChip = (status, mastery, evidence) => chip({strong: 'green', practice: 'gold', intervention: 'red', insufficient: 'grey'}[status] || 'grey',
    (WEAK[status] || status) + (mastery !== null && mastery !== undefined && status !== 'insufficient' ? ' · ' + bn(mastery) + '%' : '') +
    (evidence !== undefined ? ' · ' + bn(evidence) + 'টি উত্তর' : ''));
  const pct = v => v === null || v === undefined ? '—' : bn(v) + '%';
  const meter = (v, tone = '') => `<div class="meter ${tone}"><span style="width:${Math.max(0, Math.min(100, v || 0))}%"></span></div>`;
  const subj = k => SUBJECT[k] || k || '';

  function dialog(title, wide = false) {
    const dlg = document.createElement('dialog');
    dlg.className = 'sup-dialog panel' + (wide ? ' wide' : '');
    dlg.innerHTML = `<div class="row between sup-head"><h2 class="tight"></h2><button type="button" class="ghost small">বন্ধ করো</button></div><div class="sup-body"></div>`;
    dlg.querySelector('h2').textContent = title;
    const close = () => dlg.close();
    dlg.querySelector('.sup-head button').onclick = close;
    dlg.onclose = () => dlg.remove();
    dlg.addEventListener('click', e => { if (e.target === dlg) close(); });
    document.body.append(dlg);
    dlg.showModal();
    return {dlg, body: dlg.querySelector('.sup-body'), close, title: t => { dlg.querySelector('h2').textContent = t; }};
  }

  // conversation: student and staff messages, with explanation / material / status kinds
  function thread(messages, viewer) {
    if (!messages.length) return '<p class="muted">এখনো কোনো বার্তা নেই।</p>';
    return '<ol class="thread">' + messages.map(m => {
      if (m.kind === 'status') {
        const [a, b] = m.body.split(' → ');
        return `<li class="sys">${esc(m.author)}: ${esc(REQ[a] || a)} → ${esc(REQ[b] || b)} · ${esc(when(m.created_at))}</li>`;
      }
      const mine = viewer === 'student' ? m.role === 'student' : m.role !== 'student';
      return `<li class="${mine ? 'me' : 'them'}${m.private ? ' private' : ''}"><div class="who">${esc(m.author)}${m.kind === 'explanation' ? ' · ব্যাখ্যা' : m.kind === 'material' ? ' · উপকরণ' : ''}${m.private ? ' · শুধু শিক্ষকদের জন্য' : ''}</div>
        <div class="txt">${esc(m.body)}</div>${m.link ? `<a href="${esc(m.link)}" target="_blank" rel="noopener">${esc(m.link.startsWith('sims.html') ? 'সিমুলেশন খোলো' : m.link)}</a>` : ''}<time>${esc(when(m.created_at))}</time></li>`;
    }).join('') + '</ol>';
  }

  // notification bell in the page header
  function bell(onOpen) {
    const top = document.querySelector('main .top');
    if (!top || top.querySelector('.bell')) return;
    const b = document.createElement('button');
    b.type = 'button'; b.className = 'bell ghost small';
    b.setAttribute('aria-label', 'নোটিফিকেশন');
    b.innerHTML = '<svg viewBox="0 0 24 24" width="18" height="18" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round" aria-hidden="true"><path d="M6 8a6 6 0 1 1 12 0c0 7 3 8 3 8H3s3-1 3-8M10 20a2 2 0 0 0 4 0"/></svg><span class="count" hidden></span>';
    top.append(b);
    let data = {unread: 0, items: []};
    async function refresh() {
      try { data = await api('/notifications?limit=40'); } catch { return; }
      const c = b.querySelector('.count');
      c.hidden = !data.unread; c.textContent = bn(data.unread > 99 ? '99+' : data.unread);
      b.setAttribute('aria-label', `নোটিফিকেশন, ${bn(data.unread)}টি না-পড়া`);
    }
    b.onclick = safe(async () => {
      await refresh();
      const d = dialog('নোটিফিকেশন');
      const all = document.createElement('button'); all.type = 'button'; all.className = 'ghost small'; all.textContent = 'সব পড়া হয়েছে';
      all.onclick = safe(async () => { await api('/notifications/read-all', 'POST'); await refresh(); draw(); });
      const list = document.createElement('div');
      d.body.append(all, list);
      function draw() {
        list.replaceChildren();
        if (!data.items.length) { list.innerHTML = '<p class="empty">কোনো নোটিফিকেশন নেই।</p>'; return; }
        for (const n of data.items) {
          const row = document.createElement('button');
          row.type = 'button'; row.className = 'note-row' + (n.read ? '' : ' unread');
          row.innerHTML = `${n.kind === 'help_alert' ? '<em class="note-tag">স্মার্ট সতর্কতা · স্বয়ংক্রিয়</em>' : ''}<strong>${esc(n.kind === 'help_alert' ? n.title.replace(/^স্মার্ট সতর্কতা: /, '') : n.title)}</strong>${n.body ? `<span>${esc(n.body)}</span>` : ''}<time>${esc(when(n.created_at))}</time>`;
          row.onclick = safe(async () => {
            if (!n.read) await api(`/notifications/${n.id}/read`, 'POST');
            d.close(); await refresh();
            if (onOpen) await onOpen(n);
          });
          list.append(row);
        }
      }
      draw();
    });
    refresh();
    setInterval(refresh, 60000);
    return {refresh};
  }

  return {REQ, REASON, WANT, SCOPE, WEAK, CONF, MISTAKE, OUTCOME, chip, reqChip, outChip, weakChip, pct, meter, subj, dialog, thread, bell};
})();
