/* newlook.js: puts class "nl" on <html> on every page (newlook.css only ever matches under html.nl). Runs in <head>
   before first paint.
   (Dec 10, patch 107) The Classic look is retired: the New look is the only look. A device that had picked Classic
   (localStorage dtc_look === 'classic') is moved to 'new' here, and the storage event carries that to any other open
   tab or embedded page. dtcLook keeps its shape so callers don't break; set() can no longer pick Classic. The Classic
   markup and code paths are still in the pages, unused, until the January cleanup removes them. */
(function () {
  var FONT = 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap';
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

  /* (Dec 12) Glass: an opt-in style on top of the look above. On (localStorage dtc_glass = '1') = html.glass plus
     glass.css linked; off = neither, so the page is exactly the plain look. Every page loads this file, and the
     storage event carries a change made in the hub to the embedded pages and other open tabs. */
  var GKEY = 'dtc_glass';
  function glassOn() { try { return localStorage.getItem(GKEY) === '1'; } catch (e) { return false; } }
  function glass(on) {
    var h = document.documentElement, l = document.getElementById('glass-css');
    if (on) h.classList.add('glass'); else h.classList.remove('glass');
    if (on && !l) {
      l = document.createElement('link'); l.id = 'glass-css'; l.rel = 'stylesheet'; l.href = './glass.css';
      (document.head || h).appendChild(l);
    }
    if (!on && l && l.parentNode) l.parentNode.removeChild(l);
  }
  glass(glassOn());
  window.addEventListener('storage', function (e) { if (e.key === GKEY) glass(glassOn()); });
  window.dtcGlass = {
    on: glassOn,
    set: function (v) { try { localStorage.setItem(GKEY, v ? '1' : '0'); } catch (e) {} glass(!!v); }
  };
})();
