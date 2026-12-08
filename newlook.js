/* newlook.js: the Classic / New look switch, shared by every page. Puts class "nl" on <html> when
   localStorage dtc_look === 'new' (newlook.css only ever matches under html.nl). Runs in <head> before first
   paint, and follows changes made in any other tab or embedded page through the storage event. Classic is the
   default: no key, or any other value, means Classic. */
(function () {
  var FONT = 'https://fonts.googleapis.com/css2?family=JetBrains+Mono:wght@400;500;600;700&display=swap';
  function isNew() { try { return localStorage.getItem('dtc_look') === 'new'; } catch (e) { return false; } }
  function font() {
    if (document.getElementById('nl-font')) return;
    var l = document.createElement('link'); l.id = 'nl-font'; l.rel = 'stylesheet'; l.href = FONT;
    (document.head || document.documentElement).appendChild(l);
  }
  function apply() { var n = isNew(); document.documentElement.classList.toggle('nl', n); if (n) font(); }
  apply();
  window.addEventListener('storage', function (e) { if (e.key === 'dtc_look') apply(); });
  window.dtcLook = { isNew: isNew, set: function (on) { try { localStorage.setItem('dtc_look', on ? 'new' : 'classic'); } catch (e) {} apply(); } };
})();
