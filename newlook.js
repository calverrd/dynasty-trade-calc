/* newlook.js: puts class "nl" on <html> on every page (newlook.css only ever matches under html.nl). Runs in <head>
   before first paint.
   (Dec 10, patch 107) The Classic look is retired: the New look is the only look. A device that had picked Classic
   (localStorage dtc_look === 'classic') is moved to 'new' here, and the storage event carries that to any other open
   tab or embedded page. dtcLook keeps its shape so callers don't break; set() can no longer pick Classic. The Classic
   markup and code paths are still in the pages, unused, until the January cleanup removes them. */
(function () {
  var FONT = 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap';
  /* (Dec 23) Storage switched off (cookies blocked, some in-app browsers) or full: the hub stopped before any league
     loaded, or a choice it reads back from storage did nothing. The choices are then kept in memory, for this visit and
     for the pages shown inside this one. When it's only full, each one is still written if it fits, and what's removed
     leaves the browser too, or it would stay full for good. */
  var came = null;
  /* (Dec 24, an outside audit) Any site can name a tab and send it here, and what it wrote went into the saved leagues, some of
     it onto the page as code. A note counts only after this page loaded itself again (dtcCarry below), which no other site can
     make a tab do, and only for the keys these pages use. On any other load the note is dropped, or a later reload would read it. */
  function again() {
    try { var n = performance.getEntriesByType('navigation')[0]; if (n) return n.type === 'reload'; } catch (e) { /* older browser */ }
    try { return performance.navigation.type === 1; } catch (e) { return false; }
  }
  try { if (/^dtc:/.test(window.name)) { var note = window.name.slice(4); window.name = ''; if (window.parent === window && again()) came = JSON.parse(note); } } catch (e) { /* not ours */ }
  if (!came || typeof came !== 'object' || Array.isArray(came)) came = {};
  Object.keys(came).forEach(function (k) { if (!/^(dtc|dtv|dpbe)_[\w-]+$/.test(k) || typeof came[k] !== 'string') delete came[k]; });
  try {
    localStorage.setItem('dtc_try', '1'); localStorage.removeItem('dtc_try');
    /* (Dec 23, Gemini) there's room again, so what came along is written. It was dropped here: the trade was gone */
    Object.keys(came).forEach(function (k) { (k === 'dtc_again' ? sessionStorage : localStorage).setItem(k, came[k]); });
  } catch (e) {
    var kept = null, real = null;
    try { real = window.localStorage; } catch (x) { /* off */ }
    try { kept = window.parent !== window && window.parent.dtcKept; } catch (x) { /* inside another site */ }
    if (!kept) {
      kept = {};
      try { Object.keys(real).forEach(function (k) { kept[k] = real.getItem(k); }); } catch (x) { /* off */ }
      Object.keys(came).forEach(function (k) { kept[k] = String(came[k]); });
    }
    window.dtcKept = kept;
    /* before the hub loads itself again (index.html, syncAll): what isn't in the browser goes along in the tab's name, the
       one thing a reload keeps without storage. A league added this visit was gone after an hour away */
    window.dtcCarry = function () {
      var o = {};
      Object.keys(kept).forEach(function (k) { var r = null; try { r = real.getItem(k); } catch (x) { /* off */ } if (kept[k] !== r) o[k] = kept[k]; });
      try { window.name = 'dtc:' + JSON.stringify(o); } catch (x) { /* it opens as a first visit */ }
    };
    try {
      Object.defineProperty(window, 'localStorage', { configurable: true, value: {
        getItem: function (k) { return Object.prototype.hasOwnProperty.call(kept, k) ? kept[k] : null; },
        setItem: function (k, v) { kept[k] = String(v); try { real.setItem(k, kept[k]); } catch (x) { /* off, or no room */ } },
        removeItem: function (k) { delete kept[k]; try { real.removeItem(k); } catch (x) { /* off */ } }
      } });
    } catch (x) { /* the pages' own guards */ }
  }
  try { if (localStorage.getItem('dtc_look') === 'classic') localStorage.setItem('dtc_look', 'new'); } catch (e) {}
  function isNew() { return true; }
  function font() {
    if (document.getElementById('nl-font')) return;
    var l = document.createElement('link'); l.id = 'nl-font'; l.rel = 'stylesheet'; l.href = FONT;
    (document.head || document.documentElement).appendChild(l);
  }
  function apply() { document.documentElement.classList.add('nl'); font(); }
  apply();
  window.addEventListener('storage', function (e) { if (e.key === 'dtc_look') apply(); });
  window.dtcLook = { isNew: isNew, set: function () { apply(); } };

  /* (Dec 23) Here because every page loads this file before it asks for anything. One request lost on a weak signal left
     its part of the page empty, or saying there was nothing to show ("No completed trades found"). A read gets two more
     tries, after 0.7 and then 2 seconds, when the connection drops, the server is busy (429, 5xx), or nothing has come
     back in 20 seconds (a phone leaving its Wi-Fi: "Loading" stayed up until the browser gave up). A 404 is an answer. */
  var ask = window.fetch;
  if (ask) window.fetch = function (u, o) {
    var read = !(o && o.method && !/^(get|head)$/i.test(o.method)), left = read ? 2 : 0;
    function later() { return new Promise(function (z) { setTimeout(z, left-- === 2 ? 700 : 2000); }).then(go); }
    function go() {
      var c = read && !(o && o.signal) && window.AbortController ? new AbortController() : null;
      var t = c && setTimeout(function () { c.abort(); }, 20000);
      return ask.call(window, u, c ? Object.assign({}, o, { signal: c.signal }) : o).then(
        function (r) { clearTimeout(t); return left && (r.status === 429 || r.status >= 500) ? later() : r; },
        function (e) { clearTimeout(t); if (left) return later(); throw e; });
    }
    return go();
  };

  /* (Dec 12) Glass: an opt-in style on top of the look above. On (localStorage dtc_glass = '1') = html.glass plus
     glass.css linked; off = neither, so the page is exactly the plain look. Every page loads this file, and the
     storage event carries a change made in the hub to the embedded pages and other open tabs.
     (Dec 13) Added, all only while Glass is on:
     - ?glass=1 / ?glass=0 in a page's address turns it on or off for this visit only (sessionStorage, which the
       embedded pages share), without changing the saved choice; the Glass button clears the visit override.
     - Clear <-> Tinted: --glass-tint (0 to 1, default 0.45 = the Dec 12 look), saved as dtc_glass_tint.
     - viewport-fit=cover on the viewport tag, so iPhones give Glass the safe-area insets; taken off with Glass.
     - html.glass-edge once the page is scrolled past 8px: the header is clear at the top and frosted below. */
  var GKEY = 'dtc_glass', SKEY = 'dtc_glass_visit', TKEY = 'dtc_glass_tint', TINT0 = 0.45;
  try {
    var q = new URLSearchParams(location.search).get('glass');
    if (q === '1' || q === '0') sessionStorage.setItem(SKEY, q);
  } catch (e) { /* storage blocked: the saved choice alone decides */ }
  function glassOn() {
    try {
      var v = sessionStorage.getItem(SKEY);
      if (v === '1' || v === '0') return v === '1';
      return localStorage.getItem(GKEY) === '1';
    } catch (e) { return false; }
  }
  function tint() {
    try { var t = parseFloat(localStorage.getItem(TKEY)); return isFinite(t) ? Math.min(1, Math.max(0, t)) : TINT0; } catch (e) { return TINT0; }
  }
  function vfit(on) {
    var m = document.querySelector('meta[name="viewport"]');
    if (!m) return;
    var c = m.getAttribute('content') || '', has = /viewport-fit\s*=\s*cover/.test(c);
    if (on && !has) m.setAttribute('content', c + ', viewport-fit=cover');
    if (!on && has) m.setAttribute('content', c.replace(/,?\s*viewport-fit\s*=\s*cover/, ''));
  }
  function edge() {
    var h = document.documentElement, on = h.classList.contains('glass') && (window.scrollY || 0) > 8;
    if (on !== h.classList.contains('glass-edge')) h.classList.toggle('glass-edge', on);
  }
  function glass(on) {
    var h = document.documentElement, l = document.getElementById('glass-css');
    if (on) h.classList.add('glass'); else h.classList.remove('glass');
    if (on) h.style.setProperty('--glass-tint', String(tint()));
    else if (h.style.getPropertyValue('--glass-tint')) { h.style.removeProperty('--glass-tint'); if (!h.getAttribute('style')) h.removeAttribute('style'); }
    if (on && !l) {
      l = document.createElement('link'); l.id = 'glass-css'; l.rel = 'stylesheet'; l.href = './glass.css';
      (document.head || h).appendChild(l);
    }
    if (!on && l && l.parentNode) l.parentNode.removeChild(l);
    vfit(on);
    edge();
  }
  glass(glassOn());
  window.addEventListener('scroll', edge, { passive: true });
  window.addEventListener('storage', function (e) {
    if (e.key === GKEY) glass(glassOn());
    if (e.key === TKEY && glassOn()) document.documentElement.style.setProperty('--glass-tint', String(tint()));
  });
  window.dtcGlass = {
    on: glassOn,
    set: function (v) {
      try { localStorage.setItem(GKEY, v ? '1' : '0'); sessionStorage.removeItem(SKEY); } catch (e) { /* */ }
      glass(!!v);
    },
    tint: tint,
    setTint: function (t) {
      t = Math.min(1, Math.max(0, Number(t)));
      if (!isFinite(t)) return;
      try { localStorage.setItem(TKEY, String(t)); } catch (e) { /* */ }
      if (glassOn()) document.documentElement.style.setProperty('--glass-tint', String(t));
    }
  };
})();
