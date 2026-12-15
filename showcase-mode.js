/* Inside /showcase (judge mode) every page hides its developer chrome: see html.showcase in ux.css. */
(() => {
  try {
    if (window.top !== window && window.top.location.pathname.replace(/\/$/, '') === '/showcase') document.documentElement.classList.add('showcase');
  } catch (_) { /* a different origin: not the showcase */ }
})();
