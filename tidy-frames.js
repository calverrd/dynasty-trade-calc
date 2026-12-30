/* tidy-frames.js: the "New layout" on the pages the hub shows in a frame: Draft Board, Prospects, Profile Buckets, Real trades,
   Rookies 2.0 and the Weekly Report (Dec 27 2026, DESIGN.md stage 4).

   On for everybody since Dec 30 2026, as in tidy.js; off (a saved 'off') = nothing here touches the page. On = the hub's own classes on <html> ("tidy" on a phone, "tidy-pc" on a computer,
   data-density="compact" for Compact) plus "tidy-fr", with two sheets linked: tidy-look.css, for the colours and the room, and
   tidy-frames.css, for these pages. Inside the hub the page copies what the hub has on, so the switch, Comfortable / Compact and turning
   a phone reach it at once, and it gets "tidy-in" too: no page of its own behind its cards. Opened by itself it reads the saved choice.
   No number is worked out or changed here. */
(function () {
  var H = document.documentElement, UP = null, here = null, small = window.matchMedia('(max-width: 767.98px)');
  try { if (window.parent !== window && window.parent.dtcTidy) UP = window.parent.document.documentElement; } catch (e) { /* inside another site: as if by itself */ }
  if (!UP) { try { var q = new URLSearchParams(location.search).get('layout'); if (q === '1' || q === '0') { here = q; sessionStorage.setItem('dtc_tidy_visit', q); here = null; } } catch (e) { /* the browser keeps nothing: here has it, for this page */ } }   // by itself: ?layout=0 / 1 for this visit, as on the hub
  function wanted() { if (here !== null) return here === '1'; try { var v = sessionStorage.getItem('dtc_tidy_visit'); if (v === '1' || v === '0') return v === '1'; return localStorage.getItem('dtc_tidy') !== 'off'; } catch (e) { return true; } }   // tidy.js's own rule: keep the two in step
  function now() {   // [the class, Compact?]
    if (UP) return [UP.classList.contains('tidy') ? 'tidy' : UP.classList.contains('tidy-pc') ? 'tidy-pc' : '', UP.getAttribute('data-density') === 'compact'];
    var c = false; try { c = localStorage.getItem('dtc_density') === 'compact'; } catch (e) { /* Comfortable */ }
    return [wanted() ? (small.matches ? 'tidy' : 'tidy-pc') : '', c];
  }
  function sheet(id, on) { var l = document.getElementById(id); if (on && !l) { l = document.createElement('link'); l.id = id; l.rel = 'stylesheet'; l.setAttribute('blocking', 'render'); l.href = './' + id.replace('-css', '') + '.css'; l.onload = pills; (document.head || H).appendChild(l); } if (!on && l) l.parentNode.removeChild(l); }
  function set(c, on) { if (H.classList.contains(c) !== on) H.classList.toggle(c, on); }
  function apply() {
    var s = now(), on = !!s[0];
    set('tidy', s[0] === 'tidy'); set('tidy-pc', s[0] === 'tidy-pc'); set('tidy-fr', on); set('tidy-in', on && !!UP);
    if (on && s[1]) H.setAttribute('data-density', 'compact'); else H.removeAttribute('data-density');
    sheet('tidy-look-css', on); sheet('tidy-frames-css', on); if (document.body) pills();
  }

  /* the lit block that slides behind a row of buttons, as tidy.js does it for the hub's own rows (pillAt there): keep the two in step */
  var ROWS = ':is(main, [id$="Modal"]) :is([class~="overflow-hidden"][class~="border"]:is([class~="rounded-lg"], [class~="rounded-xl"]), [class~="gap-1"][class~="p-1"][class~="rounded-xl"], [class~="gap-1"][class~="overflow-x-auto"][class~="pb-0.5"], .db-rds, #dbNlSub, #bkNlTabs, #jump, .pb-seg, .n-seg, .n-tog, .seg, .q2mode)',
    LIT = '[aria-pressed="true"], [aria-selected="true"], .bg-blue-600, .bg-violet-600, .bg-sky-600, .text-white, .on, .on-up, .on-dn, .on-am', was = {}, watching = false;
  function off(g) { g.removeAttribute('data-obpill'); ['l', 't', 'w', 'h'].forEach(function (k) { g.style.removeProperty('--p' + k); }); if (!g.getAttribute('style')) g.removeAttribute('style'); }
  function put(g, at) { ['l', 't', 'w', 'h'].forEach(function (k, i) { g.style.setProperty('--p' + k, at[i] + 'px'); }); }
  function name(g) { var b = g.firstElementChild; return g.id || [].map.call(b.attributes, function (a) { return a.name; }).filter(function (n) { return n.indexOf('data-') === 0; })[0] || g.className; }
  function one(g) {
    if (g.children.length < 2 || ![].every.call(g.children, function (b) { return b.tagName === 'BUTTON'; }) || !g.offsetWidth) return;
    var lit = [].filter.call(g.children, function (b) { return b.matches(LIT); }), b = lit[0]; if (lit.length !== 1) { off(g); return; }   // none, or two at once: each lights up by itself
    var x = g.getBoundingClientRect(), y = b.getBoundingClientRect(), z = x.width / g.offsetWidth || 1, n = name(g), old = was[n],
      at = was[n] = [(y.left - x.left) / z - g.clientLeft + g.scrollLeft, (y.top - x.top) / z - g.clientTop + g.scrollTop, y.width / z, y.height / z].map(function (v) { return Math.round(v * 10) / 10; });
    if (g.hasAttribute('data-obpill')) { put(g, at); return; }
    put(g, old && old.join() !== at.join() ? old : at); g.setAttribute('data-obpill', '');
    requestAnimationFrame(function () { requestAnimationFrame(function () { if (g.hasAttribute('data-obpill')) { g.setAttribute('data-obpill', 'on'); one(g); } }); });
  }
  function pills() {
    var on = H.classList.contains('tidy-fr'); if (!on) { [].forEach.call(document.querySelectorAll('[data-obpill]'), off); return; }
    [].forEach.call(document.querySelectorAll(ROWS), one); if (watching || !document.body) return; watching = true;
    var due = false, go = function () { if (due || !H.classList.contains('tidy-fr')) return; due = true; requestAnimationFrame(function () { due = false; pills(); }); };
    new MutationObserver(go).observe(document.body, { attributes: true, childList: true, subtree: true, attributeFilter: ['aria-pressed', 'aria-selected', 'class', 'hidden'] });
    if (window.ResizeObserver) new ResizeObserver(go).observe(document.body); window.addEventListener('resize', go);
  }

  apply();
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', apply);
  if (UP) { try { new MutationObserver(apply).observe(UP, { attributes: true, attributeFilter: ['class', 'data-density'] }); } catch (e) { /* set once, above */ } }
  else { window.addEventListener('storage', function (e) { if (e.key === 'dtc_tidy' || e.key === 'dtc_density') apply(); }); if (small.addEventListener) small.addEventListener('change', apply); }
})();
