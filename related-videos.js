// Bondhu: "রিলেটেড ভিডিও" section under topic answers and solutions.
// Data comes from videos.js (window.BONDHU_VIDEOS). Videos play in YouTube's official
// embed player (youtube-nocookie.com), with the channel named and linked on every card.
// Nothing is downloaded, and YouTube's own player (ads included) is left as it is.
// Offline: the player is not loaded; the card says so and keeps a plain YouTube link.
(function () {
  'use strict';

  const ID_RE = /^[A-Za-z0-9_-]{11}$/;
  const SHOW_FIRST = 3;
  const opened = new Set(); // "<scope>|<videoId>" for players the student opened, so a re-render keeps them

  const esc = (s) => String(s == null ? '' : s).replace(/[&<>"']/g, (c) => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' }[c]));
  const safeUrl = (u) => (/^https:\/\/(www\.|m\.)?youtube\.com\//.test(String(u || '')) ? String(u) : '');
  const online = () => navigator.onLine !== false;

  function topics() { return (window.BONDHU_VIDEOS && window.BONDHU_VIDEOS.topics) || {}; }

  // keys: "math-10" or ["math-10", "math-9"]. Returns unique, valid videos in order.
  function videosFor(keys) {
    const list = [];
    const seen = new Set();
    (Array.isArray(keys) ? keys : [keys]).forEach((k) => {
      const tp = topics()[k];
      ((tp && tp.videos) || []).forEach((v) => {
        if (!v || !ID_RE.test(v.id) || seen.has(v.id)) return;
        seen.add(v.id);
        list.push(v);
      });
    });
    return list;
  }

  // "math", 10 -> "math-10". Accepts the subject names the backend sends.
  function keyOf(subject, chapterNo) {
    const s = String(subject || '').toLowerCase();
    const subj = s.startsWith('chem') ? 'chemistry' : s.startsWith('phys') ? 'physics' : s.startsWith('math') ? 'math' : '';
    const n = parseInt(chapterNo, 10);
    return subj && n > 0 ? `${subj}-${n}` : null;
  }

  function embedSrc(v, autoplay) {
    const q = new URLSearchParams({ rel: '0', modestbranding: '1', playsinline: '1' });
    if (autoplay) q.set('autoplay', '1');
    const start = parseInt(v.start, 10);
    if (start > 0) q.set('start', String(start));
    return `https://www.youtube-nocookie.com/embed/${v.id}?${q.toString()}`;
  }

  function watchUrl(v) {
    const start = parseInt(v.start, 10);
    return `https://www.youtube.com/watch?v=${v.id}${start > 0 ? `&t=${start}s` : ''}`;
  }

  function playerHtml(v, autoplay) {
    return `<iframe class="rv-frame" src="${esc(embedSrc(v, autoplay))}" title="${esc(v.title)}" loading="lazy"
      allow="accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture; web-share"
      referrerpolicy="strict-origin-when-cross-origin" allowfullscreen></iframe>`;
  }

  function cardHtml(v, scope, isBn, hidden) {
    const isOpen = opened.has(`${scope}|${v.id}`) && online();
    const chUrl = safeUrl(v.channel_url);
    const channel = chUrl
      ? `<a href="${esc(chUrl)}" target="_blank" rel="noopener noreferrer">${esc(v.channel)}</a>`
      : esc(v.channel);
    const media = isOpen
      ? playerHtml(v, false)
      : `<button type="button" class="rv-thumb" data-rv-play="${esc(v.id)}" data-rv-scope="${esc(scope)}" aria-label="${isBn ? 'ভিডিও চালাও' : 'Play video'}: ${esc(v.title)}">
          <img src="https://i.ytimg.com/vi/${esc(v.id)}/mqdefault.jpg" alt="" loading="lazy" onerror="this.remove()" />
          <span class="rv-play-icon" aria-hidden="true">▶</span>
        </button>`;
    return `
      <div class="rv-card${hidden ? ' rv-card--more' : ''}" data-rv-id="${esc(v.id)}">
        <div class="rv-media">${media}</div>
        <div class="rv-meta">
          <div class="rv-title">${esc(v.title)}</div>
          <div class="rv-channel">${isBn ? 'চ্যানেল' : 'Channel'}: ${channel}</div>
          <div class="rv-actions">
            <a class="rv-yt-link" href="${esc(watchUrl(v))}" target="_blank" rel="noopener noreferrer">${isBn ? 'YouTube-এ দেখো ↗' : 'Watch on YouTube ↗'}</a>
          </div>
          <div class="rv-offline-msg" hidden>${isBn ? '📶 এখন ইন্টারনেট নেই। নেট এলে এখানে চালাতে পারবে, অথবা পরে YouTube লিংকে দেখো।' : '📶 You are offline. Play it here once you are back online, or use the YouTube link later.'}</div>
        </div>
      </div>`;
  }

  // Returns '' when the topic has no videos, so nothing shows for it.
  function sectionHtml(keys, isBn, scope) {
    const vids = videosFor(keys);
    if (!vids.length) return '';
    const sc = String(scope || (Array.isArray(keys) ? keys.join(',') : keys));
    const extra = vids.length - SHOW_FIRST;
    return `
      <div class="rv-section" data-rv-section>
        <div class="rv-head">🎬 ${isBn ? 'রিলেটেড ভিডিও' : 'Related videos'}</div>
        <div class="rv-offline-note">${isBn ? '📶 ইন্টারনেট নেই, তাই ভিডিও এখন চলবে না। নেট এলে চালাতে পারবে।' : '📶 No internet, so videos won’t play right now.'}</div>
        <div class="rv-list">${vids.map((v, i) => cardHtml(v, sc, isBn, i >= SHOW_FIRST)).join('')}</div>
        ${extra > 0 ? `<button type="button" class="rv-more-btn" data-rv-more>${isBn ? `আরও ${String(extra).replace(/\d/g, (d) => '০১২৩৪৫৬৭৮৯'[d])}টি ভিডিও দেখাও` : `Show ${extra} more`}</button>` : ''}
        <div class="rv-credit">${isBn
          ? 'ভিডিওগুলো YouTube থেকে, স্বত্ব নিজ নিজ চ্যানেলের। এসব চ্যানেলের সাথে বন্ধুর কোনো পার্টনারশিপ নেই।'
          : 'Videos are from YouTube and belong to their channels. Bondhu has no partnership with these channels.'}</div>
      </div>`;
  }

  // One click handler for every section, so app re-renders need no extra wiring.
  document.addEventListener('click', (e) => {
    const more = e.target.closest('[data-rv-more]');
    if (more) {
      const sec = more.closest('[data-rv-section]');
      if (sec) sec.querySelectorAll('.rv-card--more').forEach((c) => c.classList.remove('rv-card--more'));
      more.remove();
      return;
    }
    const btn = e.target.closest('[data-rv-play]');
    if (!btn) return;
    e.preventDefault();
    const card = btn.closest('.rv-card');
    const v = videosFor(Object.keys(topics())).find((x) => x.id === btn.dataset.rvPlay);
    if (!card || !v) return;
    if (!online()) {
      const msg = card.querySelector('.rv-offline-msg');
      if (msg) msg.hidden = false;
      return;
    }
    opened.add(`${btn.dataset.rvScope}|${v.id}`);
    card.querySelector('.rv-media').innerHTML = playerHtml(v, true);
  });

  function syncOnline() { document.documentElement.classList.toggle('rv-is-offline', !online()); }
  window.addEventListener('online', syncOnline);
  window.addEventListener('offline', syncOnline);
  syncOnline();

  const css = `
  .rv-section{margin-top:10px;padding:10px;border:1.5px solid #DCE6F5;border-radius:12px;background:#F7FAFF;}
  .rv-head{font-weight:800;font-size:13px;color:#122C56;margin-bottom:6px;}
  .rv-offline-note{display:none;font-size:11.5px;font-weight:700;color:#B45309;margin-bottom:6px;}
  .rv-is-offline .rv-offline-note{display:block;}
  .rv-list{display:grid;gap:8px;}
  .rv-card{display:grid;grid-template-columns:minmax(120px,160px) 1fr;gap:9px;align-items:start;background:#fff;border:1px solid #E3EAF5;border-radius:10px;padding:7px;}
  .rv-card--more{display:none;}
  .rv-media{position:relative;width:100%;aspect-ratio:16/9;background:#0B1B33;border-radius:8px;overflow:hidden;}
  .rv-card:has(.rv-frame){grid-template-columns:1fr;}
  .rv-thumb{all:unset;cursor:pointer;display:block;width:100%;height:100%;position:relative;}
  .rv-thumb img{width:100%;height:100%;object-fit:cover;display:block;}
  .rv-thumb:focus-visible{outline:3px solid #1D4ED8;outline-offset:2px;}
  .rv-play-icon{position:absolute;left:50%;top:50%;transform:translate(-50%,-50%);width:38px;height:27px;border-radius:8px;background:#E11D2E;color:#fff;font-size:14px;display:flex;align-items:center;justify-content:center;}
  .rv-is-offline .rv-play-icon{background:#64748B;}
  .rv-frame{width:100%;height:100%;border:0;display:block;}
  .rv-title{font-size:12.8px;font-weight:700;color:#071429;line-height:1.35;}
  .rv-channel{font-size:11.5px;color:#334E6F;margin-top:3px;}
  .rv-channel a,.rv-yt-link{color:#1D4ED8;font-weight:700;text-decoration:none;}
  .rv-channel a:hover,.rv-yt-link:hover{text-decoration:underline;}
  .rv-actions{margin-top:5px;font-size:11.5px;}
  .rv-offline-msg{margin-top:5px;font-size:11.5px;color:#B45309;font-weight:700;}
  .rv-more-btn{margin-top:8px;font-size:12px;font-weight:700;color:#1D4ED8;background:none;border:1px dashed #9DB7E8;border-radius:8px;padding:5px 10px;cursor:pointer;}
  .rv-credit{margin-top:7px;font-size:10.5px;color:#64748B;}
  @media (max-width:420px){.rv-card{grid-template-columns:1fr;}}`;
  const st = document.createElement('style');
  st.id = 'bondhu-related-videos-css';
  st.textContent = css;
  document.head.appendChild(st);

  window.BondhuVideos = { videosFor, keyOf, sectionHtml };
})();
