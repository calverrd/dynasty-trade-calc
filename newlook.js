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
})();
