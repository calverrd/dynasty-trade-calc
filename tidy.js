/* tidy.js: the "New layout" for phones and computers (Dec 24 2026, owner: "What if we create the new ui as a toggle, like we
   did when we first built the glass option before we made it the standard?").

   On for everybody since Dec 30 2026 (owner: "make New layout the default for everyone", then "i'd just have everyone use the new layout and phase
   out the old"); until then it was opt-in. Only localStorage dtc_tidy = 'off', which the switch writes since that day, turns it off: the '0' it wrote
   before doesn't count, so whoever had switched it off has it too. The switch and the old look are taken out after Week 18. On = class "tidy" on <html> plus tidy.css
   linked, on screens under 768px wide. Off = neither, and nothing on the page is touched, so it's exactly the old layout. The switch is in
   the phone menu: More -> New layout. ?layout=1 / ?layout=0 in the address turns it on or off for this visit only.
   (Dec 26, DESIGN.md stage 2) From 768px up the same switch means class "tidy-pc" and tidy-pc.css: no bar, nothing
   moved. What the sheet leaves out of a table opens from a link beside it. The two never meet, so a change to one can't reach the other. Its button is in the
   header's settings row, next to Glass.

   What it does: one slim bar at the top of every page (the page's name, the league, search, settings, help), one row of
   tabs for the pages that go together, five buttons at the bottom, and slim rows on League and Trade Chart. It changes
   no number and moves none of the page's own controls: the bar's buttons press the ones that are already there, and the
   settings button shows the usual header rows. Everything it adds has an id that starts with "tidy".

   (Dec 26, DESIGN.md stage 3A, "Obsidian Glass") Both widths also link tidy-look.css: the surfaces, the position marks,
   the motion and the room around things, for every page of the main site and its windows (the pages in a frame: tidy-frames.js). Room comes in two sizes: Comfortable, or
   Compact (localStorage dtc_density = 'compact' = data-density="compact" on <html>), switched beside New layout.

   Kept in view on purpose: the KeepTradeCut and FantasyCalc links (FantasyCalc's terms ask for a link near the data),
   and what the sync pill says whenever it isn't "Live". */
(function () {
  var KEY = 'dtc_tidy', SKEY = 'dtc_tidy_visit', H = document.documentElement, small = window.matchMedia('(max-width: 767.98px)');
  var here = null;   // set only when the browser couldn't keep a choice (storage blocked, or full): the address or the switch, for this page
  try { var q = new URLSearchParams(location.search).get('layout'); if (q === '1' || q === '0') { here = q; sessionStorage.setItem(SKEY, q); here = null; } } catch (e) { /* here has it */ }
  function wanted() {
    if (here !== null) return here === '1';
    try { var v = sessionStorage.getItem(SKEY); if (v === '1' || v === '0') return v === '1'; return localStorage.getItem(KEY) !== 'off'; } catch (e) { return true; }
  }
  /* the pages that go together: [page's own tab, its name in the row]; more = reached from More, so nothing at the bottom but More lights up */
  var GROUPS = {
    team: { title: 'My Team', bar: 'team', tabs: [['league', 'League'], ['mine', 'My Players']] },
    trade: { title: 'Trade', bar: 'trade', tabs: [['calc', 'Calculator'], ['chart', 'Trade Chart'], ['trades', 'Real trades']] },   // (Dec 26, owner) the chart sat under Players as "Values"
    players: { title: 'Players', bar: 'players', tabs: [['stats', 'Stats'], ['proj', 'Projections'], ['scout', 'Scout']] },   // (Dec 26, owner) proj: Stats' fourth view, with a tab of its own; the page still calls it Stats, so its address is #stats
    models: { title: 'Models', bar: 'models', tabs: [['rookies', 'Rookies'], ['pros', 'Prospects'], ['draft', 'Draft'], ['buckets', 'Buckets']] },
    weekly: { title: 'Weekly', bar: 'more', tabs: [['report', 'Report'], ['weather', 'Weather']] },
    about: { title: 'How it works', bar: 'more', tabs: [] }
  };
  var ROOK = { qbs: 1, rbs: 1, tes: 1, rookies: 1 };
  var groupOf = function (t) { if (ROOK[t]) t = 'rookies'; for (var g in GROUPS) if (GROUPS[g].tabs.some(function (x) { return x[0] === t; })) return g; return 'about'; };
  var $ = function (s, r) { return (r || document).querySelector(s); }, all = function (s, r) { return Array.prototype.slice.call((r || document).querySelectorAll(s)); };
  /* (Dec 30) a sheet asked for from the head: the browser waits for it before it draws anything, as for the page's own sheets. Without it a slow connection showed the page half built for a moment */
  function first(l) { l.setAttribute('blocking', 'render'); }
  function el(tag, attrs, html) { var e = document.createElement(tag); Object.keys(attrs || {}).forEach(function (k) { e.setAttribute(k, attrs[k]); }); if (html != null) e.innerHTML = html; return e; }
  function svg(d, w) { return '<svg aria-hidden="true" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="' + (w || 2) + '" stroke-linecap="round" stroke-linejoin="round">' + d + '</svg>'; }
  var I = {
    search: '<circle cx="11" cy="11" r="7"/><path d="M20 20l-4-4"/>', set: '<path d="M4 7h9M19 7h1M4 17h1M11 17h9"/><circle cx="16" cy="7" r="2.6"/><circle cx="8" cy="17" r="2.6"/>', down: '<path d="M6 9l6 6 6-6"/>',
    plus: '<path d="M12 5v14M5 12h14"/>', swap: '<path d="M8 19V5M4 9l4-4 4 4M16 5v14M12 15l4 4 4-4"/>', help: '<path d="M9 9.2a3 3 0 1 1 4.400 2.700c-.9.500-1.400 1.100-1.400 2.100M12 17.500h.01"/>', team: '<path d="M4 11l8-7 8 7v9H4z"/>', trade: '<path d="M4 9h15l-4-4M20 15H5l4 4"/>',
    players: '<circle cx="9" cy="8" r="3.600"/><path d="M2.500 20c.5-4 3-6 6.500-6s6 2 6.500 6M16 4.800a3.600 3.600 0 0 1 0 6.400M18.500 14.500c1.800.9 2.800 2.800 3 5.500"/>', models: '<path d="M4 17l5-6 4 3 7-9M20 5v5M20 5h-5"/>', more: '<path d="M5 12h.01M12 12h.01M19 12h.01"/>'
  };
  var built = false, lost = false, lostPc = false, extra = [], watch = [], cur = '';

  function tabNow() { var s = all('main > section[id^="view-"]').find(function (x) { return !x.classList.contains('hidden'); }); if (s) return s.id.slice(5);
    var b = $('#rookBeta'), p = b && !b.classList.contains('hidden') && $('.rook-pos[aria-pressed="true"]');   // (Dec 26) Rookies 2.0 Beta has a section of its own: every view-* is hidden while it's open, and the bars stayed on the page before it
    return p ? p.getAttribute('data-rookpos') : ''; }
  var statsSub = 'players', sub = function () { var b = $('[data-statssub][aria-pressed="true"]'); return b ? b.getAttribute('data-statssub') : 'players'; };   // the view of Stats that's open, by its own buttons
  function pageNow() { var t = tabNow(); return t === 'stats' && sub() === 'proj' ? 'proj' : t; }
  /* the page's own link for a tab does the switching, so the last rookie position, the address and Back behave as they do now */
  function go(t) { var proj = t === 'proj'; if (proj) t = 'stats'; go1(t); if (t === 'stats' && (sub() === 'proj') !== proj) { var b = $('[data-statssub="' + (proj ? 'proj' : statsSub) + '"]'); if (b) b.click(); } }
  function go1(t) { var a = $('#nlSheet a[data-tab="' + t + '"]') || $('#hdrTabs a[data-tab="' + t + '"]'); if (a) a.click(); window.scrollTo(0, 0); }

  function build() {
    if (built) return;
    var head = $('body > header'), inner = head && head.firstElementChild, main = $('main');
    if (!inner || !main || !$('#leagueSel') || !$('#nlBar')) return;   // not the hub
    var BTNS = '<div class="td-btns"><button type="button" class="td-round" data-td="help" aria-label="How to use this page" aria-expanded="false">' + svg(I.help) + '</button><button type="button" class="td-round" data-td="search" aria-label="Search pages and players">' + svg(I.search) + '</button>'
      + '<button type="button" class="td-round" data-td="set" aria-label="League, sync and value settings" aria-expanded="false">' + svg(I.set) + '</button></div>';
    var top = el('div', { id: 'tidyTop' },
      '<div class="td-row"><div class="td-title" role="heading" aria-level="1"></div>'
      + BTNS + '</div><div class="td-sub"><label class="td-lg"><span></span><i hidden>Syncing…</i>' + svg(I.down, 2.4) + '<select aria-label="League"></select></label>'
      + '<span class="td-src"><a href="https://keeptradecut.com" target="_blank" rel="noopener">KeepTradeCut</a> + <a href="https://fantasycalc.com" target="_blank" rel="noopener">FantasyCalc</a></span></div>'
      + '<button type="button" class="td-new" data-td="league" hidden><strong>+ League</strong> to see your own team</button>'   // (Dec 30) a first visit, or a league with nobody marked as you: on the page itself, as the old header and a computer's have it, not behind the settings button
      + '<button type="button" class="td-warn" data-td="sync" hidden></button><nav class="td-tabs" aria-label="Pages in this section"></nav>');
    inner.insertBefore(top, inner.firstChild);
    var bar = el('nav', { id: 'tidyBar', 'aria-label': 'Sections' }, [['team', 'My Team'], ['trade', 'Trade'], ['players', 'Players'], ['models', 'Models'], ['more', 'More']].map(function (b) {
      return '<button type="button" data-tdbar="' + b[0] + '">' + svg(I[b[0]], b[0] === 'more' ? 3.4 : 1.9) + b[1] + '</button>'; }).join(''));
    document.body.appendChild(bar);

    /* the usual header rows, value settings unfolded; what I unfolded I fold again, so the choice the page remembers stays the owner's */
    var mine = false;
    function settings(on) { var v = $('#valToggle'), open = v && v.getAttribute('aria-expanded') === 'true'; H.classList.toggle('tidy-set', on); top.querySelector('[data-td="set"]').setAttribute('aria-expanded', String(on));
      if (on && v && !open) { mine = true; v.click(); } else if (!on) { if (mine && open) v.click(); mine = false; } }
    build.settings = settings;
    /* Trade Calc: both sides and the verdict on one screen. "+" on a side shows that side's own search box and roster list; "See why" shows the whole card;
       "Even it out" shows the page's own balance picks. Nothing here works out a value: every word but the buttons' is the page's */
    var calc = $('#view-calc'), stack = calc && $('.calc-results-stack', calc), adding = '', trade = function () {};
    function add(side) {   // '' = both shut
      adding = side; ['A', 'B'].forEach(function (x) { var s = $('#calcSide' + x), d = s.querySelector('details'), on = x === side, b = $('#tidyAdd' + x); s.classList.toggle('td-adding', on); if (d) d.open = on;
        b.setAttribute('aria-expanded', String(on)); b.innerHTML = on ? '<span>Done</span>' : svg(I.plus, 2.2) + '<span>Add a player or pick</span>'; });
    }
    if (calc && stack && $('#calcSideA') && $('#calcSideB')) {
      var say = $('#tradeIdeasSection > div:first-child'); if (say) { var sq = el('button', { type: 'button', 'class': 'td-say', 'aria-expanded': 'false', 'aria-label': 'How the idea finder works' }, '<span aria-hidden="true">?</span>'); sq.addEventListener('click', function () { sq.setAttribute('aria-expanded', String($('#tradeIdeasSection').classList.toggle('td-says'))); }); say.appendChild(sq); extra.push(sq); }
      ['A', 'B'].forEach(function (x) { var b = el('button', { type: 'button', id: 'tidyAdd' + x, 'class': 'td-add', 'data-td': 'add' + x }); $('#calcSide' + x).appendChild(b); extra.push(b); });
      var tb = el('div', { id: 'tidyTrade' }, '<button type="button" data-td="why" aria-expanded="false"></button><button type="button" data-td="even" aria-expanded="false">Even it out</button>'); stack.appendChild(tb); extra.push(tb);
      calc.addEventListener('click', function (e) {
        var b = e.target.closest('[data-td]'), k = b && b.getAttribute('data-td'); if (!k) return;
        if (k === 'addA' || k === 'addB') add(adding === k.slice(3) ? '' : k.slice(3));
        if (k === 'why') { var on = H.classList.toggle('tidy-why'); trade(); if (on) window.scrollTo(0, Math.max(0, stack.getBoundingClientRect().top + window.scrollY - head.offsetHeight - 10)); }
        if (k === 'even') { H.classList.toggle('tidy-even'); trade(); }
      });
      trade = function () {
        if (!H.classList.contains('tidy')) return;
        ['A', 'B'].forEach(function (x) { $('#tidyAdd' + x).setAttribute('aria-label', adding === x ? 'Done adding' : 'Add a player or pick to Side ' + x); });
        var why = H.classList.contains('tidy-why'), even = !!$('#balanceChips button'), w = tb.firstChild, v = tb.lastChild; w.textContent = why ? 'Show less' : 'See why'; w.setAttribute('aria-expanded', String(why)); v.hidden = !even || why; v.setAttribute('aria-expanded', String(H.classList.contains('tidy-even')));
        tb.hidden = !!$('#tradeTake.hidden');
      };
      add('');
      /* the page writes both roster labels every time it draws a trade */
      [$('[data-rosterlbl="A"]'), $('[data-rosterlbl="B"]'), $('#balanceChips'), $('#teamASel')].forEach(function (n) { if (!n) return; var o = new MutationObserver(function () { trade(); }); o.observe(n, { childList: true, characterData: true, subtree: true }); });
      build.shut = function () { add(''); H.classList.remove('tidy-why', 'tidy-even'); var f = $('#tradeIdeasSection'), q = $('.td-say'); if (f && q) { f.classList.remove('td-says'); q.setAttribute('aria-expanded', 'false'); } };
    }
    var last = {};   // the page last open in each section, so its button goes back there
    top.addEventListener('click', function (e) {
      var b = e.target.closest('[data-td]'), t = e.target.closest('[data-tdtab]');
      if (t) { e.preventDefault(); go(t.getAttribute('data-tdtab')); return; }
      if (!b) return; var k = b.getAttribute('data-td');
      if (k === 'search') { var s = $('#nlSheet [data-nlsearch]'); if (s) s.click(); }
      if (k === 'set') { settings(!H.classList.contains('tidy-set')); window.scrollTo(0, 0); }
      if (k === 'league') { var lm = $('#btnOpenLeagueModal'); if (lm) lm.click(); }
      if (k === 'sync') { var y = $('#btnOpenSync'); if (y) y.click(); }
      if (k === 'help') { var d = help(), o = d && !d.classList.contains('tidy-shown'); if (d) { d.classList.toggle('tidy-shown', o); H.classList.toggle('tidy-help', o); d.open = o; b.setAttribute('aria-expanded', String(o)); window.scrollTo(0, 0); } }
    });
    bar.addEventListener('click', function (e) {
      var b = e.target.closest('[data-tdbar]'); if (!b) return; var g = b.getAttribute('data-tdbar');
      if (g === 'more') {
        var m = $('#nlBar [data-nlsheet="more"]'); if (m) m.click();
        var open = !$('#nlSheet').classList.contains('hidden');
        ['weekly', 'team'].forEach(function (n) { var w = $('#nlSheet [data-nlsheetgroup="' + n + '"]'); if (w) w.classList.toggle('hidden', !open); });   // the weekly pages, and the link to the other site, sit with the rest of More
        return;
      }
      if (tabNow() && groupOf(tabNow()) === g) { window.scrollTo(0, 0); go(GROUPS[g].tabs[0][0]); return; }   // a second tap: the section's first page, at the top
      go(last[g] || GROUPS[g].tabs[0][0]);
    });
    top.querySelector('.td-lg select').addEventListener('change', function (e) { var s = $('#leagueSel'); s.value = e.target.value; s.dispatchEvent(new Event('change', { bubbles: true })); });

    /* what the ? opens: the page's "How to use this tab"; on League, which has none on a phone, the open sub-tab's own "How ... work" */
    function help() { var t = tabNow(), v = $('#view-' + t); if (t === 'league') { var id = { rankings: '#lgRankHow', draft: '#lgDraftHow' }[v.getAttribute('data-lgsub')]; return id ? $(id) : null; }
      if (v && v.classList.contains('hidden')) return null;   // Rookies 2.0: the page under it has one, out of sight
      return v && all('details', v).find(function (d) { var s = d.firstElementChild; return s && /^\s*How to use/i.test(s.textContent); }); }
    function sync() {
      var t = pageNow(); if (!t) return; if (t === 'stats') statsSub = sub(); var g = groupOf(t), G = GROUPS[g]; last[g] = ROOK[t] ? 'rookies' : t;
      all('details').forEach(function (d) { var s = d.firstElementChild; if (s && s.tagName === 'SUMMARY' && /^\s*How to use/i.test(s.textContent)) d.classList.add('tidy-how'); });
      top.querySelector('.td-title').textContent = G.title;
      var on = ROOK[t] ? 'rookies' : t, h = G.tabs.map(function (x) { return '<a href="#' + x[0] + '" data-tdtab="' + x[0] + '"' + (x[0] === on ? ' aria-current="page"' : '') + '>' + x[1] + '</a>'; }).join(''), n = top.querySelector('.td-tabs');
      if (n.innerHTML !== h) n.innerHTML = h; n.hidden = !G.tabs.length;
      all('[data-tdbar]', bar).forEach(function (b) { if (b.getAttribute('data-tdbar') === G.bar) b.setAttribute('aria-current', 'page'); else b.removeAttribute('aria-current'); });
      var d = help(), hb = top.querySelector('[data-td="help"]'); hb.hidden = !d; hb.setAttribute('aria-expanded', String(!!(d && d.classList.contains('tidy-shown'))));
      if (cur && cur !== t) { all('.tidy-shown').forEach(function (x) { x.classList.remove('tidy-shown'); }); H.classList.remove('tidy-help'); hb.setAttribute('aria-expanded', 'false'); if (H.classList.contains('tidy-set')) settings(false); if (adding) add(''); } cur = t; trade();
      var s = $('#leagueSel'), m = top.querySelector('.td-lg select'); if (m.innerHTML !== s.innerHTML) m.innerHTML = s.innerHTML; m.value = s.value;
      var nm = $('#headerTitle'), lb = top.querySelector('.td-lg span'), tx = nm ? nm.textContent.trim() : ''; if (lb.textContent !== tx) lb.textContent = tx;
      top.querySelector('.td-new').hidden = !head.classList.contains('hdr-new');
      var p = $('#syncPill'), w = top.querySelector('.td-warn'), pt = p ? p.textContent.trim() : '', busy = /^Syncing/.test(pt), good = /^(Live|Ready)\b/.test(pt) && !/amber|rose/.test(p.className), bad = pt && !busy && !good;   // good: the words and the page's own color ("Live + Auto KTC (Dec 24)" in green); a "Live" in amber still shows
      top.querySelector('.td-lg i').hidden = !busy; w.hidden = !bad; if (w.textContent !== (bad ? pt : '')) w.textContent = bad ? pt : '';
    }
    [[$('[data-statssub="proj"]'), { attributes: true, attributeFilter: ['aria-pressed'] }], [main, { attributes: true, attributeFilter: ['class', 'data-lgsub'], subtree: true }, function (r) { return r.some(function (x) { return x.target.parentNode === main; }); }], [$('#leagueSel'), { childList: true, attributes: true }], [$('#headerTitle'), { childList: true, characterData: true, subtree: true }], [$('#syncPill'), { childList: true, characterData: true, subtree: true }], [head, { attributes: true, attributeFilter: ['class'] }, function () { return top.querySelector('.td-new').hidden === head.classList.contains('hdr-new'); }]].forEach(function (z) {
      if (!z[0]) return; var o = new MutationObserver(function (r) { if (!z[2] || z[2](r)) sync(); }); o.observe(z[0], z[1]); watch.push(o);
    });
    $('#leagueSel').addEventListener('change', function () { setTimeout(sync, 0); });
    built = true; build.sync = sync; sync();
  }

  /* Trade Calc's cards, both widths (owner's pictures, Dec 28). Each side: whose it is, the total and what the adjustment adds, and a swap button on the seam. The call: a pill, a line, who it's for, the four reads,
     KTC beside FantasyCalc, and the pick to ask for. Every number is read off the page's own card, which "See why" (a phone) or its two links (a computer) still show whole; the buttons press the page's own.
     A sentence it doesn't know is shown as the page wrote it.
     No class names in what is added here, only data-tc: Tailwind's script builds its styles again for every class name it hasn't seen, and two builds at once can finish in the wrong order and lose the first one's (Safari did, Dec 28: 21 styles of the verdict) */
  var tradeNow = null, NS = 'QB|RB|WR|TE|K|DEF|DST|PICK|pick';
  function tradeInit() {
    var A = $('#calcSideA'), B = $('#calcSideB'), take = $('#tradeTake'), cons = $('#consensusBox'), sw = $('#btnSwapSides'); if (tradeNow || !A || !B || !take || !cons || !sw) return;
    var txt = function (n) { return n ? n.textContent.replace(/\s+/g, ' ').trim() : ''; }, esc = function (t) { return String(t).replace(/[&<>"]/g, function (c) { return { '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]; }); }, swap = null, mo;
    function sides(on) {
      if (on && !swap) { swap = el('button', { type: 'button', id: 'tidySwap', 'aria-label': 'Swap the two sides', title: 'Swap the two sides' }, svg(I.swap, 2)); swap.addEventListener('click', function () { sw.click(); }); }
      if (on && swap.parentNode !== A.parentNode) A.parentNode.insertBefore(swap, B); if (!on && swap && swap.parentNode) swap.parentNode.removeChild(swap);
      var me = ['A', 'B'].find(function (x) { var s = $('#team' + x + 'Sel'), o = s.options[s.selectedIndex]; return !!o && / \(YOU\)$/.test(o.textContent); });
      ['A', 'B'].forEach(function (x) {
        var p = $('#calcSide' + x + ' span'), raw = $('#raw' + x), adj = $('#tidyAdj' + x), m = txt(raw).match(/· ([+−][\d,]+) (value adj\.|source mix)$/);
        if (on) { p.setAttribute('data-tdsay', !me ? 'Side ' + x + ' sends' : me === x ? 'You send' : 'You get from'); p.setAttribute('data-tdside', x); } else { p.removeAttribute('data-tdsay'); p.removeAttribute('data-tdside'); }
        if (on && m) { if (!adj) { adj = el('div', { id: 'tidyAdj' + x, 'data-tc': 'adj' }); raw.parentNode.appendChild(adj); } var t = m[1] + (m[2] === 'source mix' ? ' mix' : ' adj'); if (adj.textContent !== t) adj.textContent = t; adj.title = txt(raw); } else if (adj) adj.parentNode.removeChild(adj);
        /* his position is on his mark: "WR · 28.0y" keeps the words, the first two out of sight */
        all('.calc-asset .text-right > :last-child', $('#list' + x)).forEach(function (d) { var k = d.firstChild, q; if (!k) return;
          if (on) { if (k.nodeType === 3 && (q = k.data.match(new RegExp('^(?:' + NS + ')(?: · |$)')))) { var s = el('span', { 'data-tc': 'pos' }); s.textContent = q[0]; k.data = k.data.slice(q[0].length); d.insertBefore(s, k); } }
          else if (k.nodeType === 1 && k.getAttribute('data-tc') === 'pos') { d.textContent = d.textContent; } });
      });
    }
    /* what the call says, from the page's card */
    function call() {
      var top = take.firstElementChild, line = top && top.querySelector(':scope > div > :nth-child(2)'), cards = all(':scope > .grid > div', take).filter(function (c) { return c.querySelector('.ml-auto'); }); if (!line || cards.length !== 2) return '';
      var nm = cards.map(function (c) { return txt(c.querySelector('.font-bold')); }), mine = cards.findIndex(function (c) { return all('span', c.firstElementChild).some(function (e) { return e.textContent === 'you'; }); }), grid = top.querySelector('.grid.grid-cols-2'), of = grid && grid.previousElementSibling && txt(grid.previousElementSibling.querySelector('strong')), me = mine >= 0 ? mine : Math.max(0, nm.indexOf(of));
      var says = txt(cards[me].querySelector('.ml-auto')), kind = /^(Take it|Lean yes)/.test(says) ? 'yes' : /^(Pass|Lean no)/.test(says) ? 'no' : 'even', whole = txt(line), who = txt(line.querySelector('strong')), head = whole;
      if (/^The side I'd take: /.test(whole)) { var why = whole.slice(whole.indexOf(who, 19) + who.length).replace(/^\.\s*|\.$/g, ''); why = why.charAt(0).toLowerCase() + why.slice(1); head = who + (!why ? ' comes out ahead' : /^(gets|comes|makes|fixes|adds|moves|takes|holds|sells|buys)\b/.test(why) ? ' ' + why : ': ' + why); }
      else if (/^Neither side is a clear yes\./.test(whole)) head = 'Neither side is a clear yes'; else if (/^(Works for both teams|Bad for both|Close call): /.test(whole)) head = whole.split(':')[0];
      /* KTC and FantasyCalc, from this side: + is more for it. A fair one has no side on the page, so none here */
      var src = all('span.border', cons).map(function (c) { var t = txt(c), n = t.split(':')[0], g = (t.match(/([\d.]+)%\)?$/) || [])[1]; if ((n !== 'KTC' && n !== 'FantasyCalc') || /no data$/.test(t) || g == null) return null; if (/: Fair \(/.test(t)) return [n, 'fair', 'Fair ' + g + '%'];
        var up = mine >= 0 ? !/rose/.test(c.className) : t.indexOf(n + ': ' + nm[me] + ' wins by ') === 0; return [n, up ? 'yes' : 'no', (up ? '+' : '−') + g + '%']; }).filter(Boolean);
      var c = { yes: 0, no: 0, fair: 0 }, sub = ''; src.forEach(function (x) { c[x[1]]++; }); var big = c.no ? 'no' : c.yes ? 'yes' : 'fair', n = c[big], one = n === 1, all1 = src.length === 1;
      if ($('#timelineCue')) sub = 'value is fine, the timeline or fit isn’t';
      else if (src.length) sub = (all1 ? src[0][0] : n + ' of ' + src.length + ' value sources') + ' ' + (mine < 0 ? (big === 'fair' ? (one ? 'calls' : 'call') + ' it fair' : (one ? 'has' : 'have') + ' it ' + (big === 'yes' ? 'ahead' : 'behind')) : big === 'no' ? (one ? 'says' : 'say') + ' pass' : big === 'yes' ? (one ? 'says' : 'say') + ' you win' : (one ? 'calls' : 'call') + ' it fair');
      /* no side is yours, or the page can't tell because a side holds another team's player: never Take it or Pass, which would be the other team's */
      if (mine < 0) { kind = 'even'; says = /^(The side I'd take|Neither side is a clear yes)/.test(whole) ? 'Better side' : 'Both sides'; }
      var tiles = grid ? all(':scope > div', grid).map(function (d) { var b = d.children[1].firstChild ? d.children[1].firstChild.textContent.trim() : '', z = !/[1-9]/.test(b); return '<div title="' + esc(d.title) + '"><span>' + esc(txt(d.children[0]).replace(/^This season$/i, 'Season')) + '</span><b data-is="' + (z ? '' : /^\+/.test(b) ? 'yes' : /^−/.test(b) ? 'no' : '') + '">' + esc(b) + '</b></div>'; }).join('') : '';
      var ask = $('.take-you [data-flipadd]', take), v = ask && txt(ask).match(/^(\+ Ask for .+?) \(([\d,]+)(?:, [^)]*)?\)$/), fix = v ? '<div data-tc="fix"><span>' + esc(ask.getAttribute('data-flipto')) + ' with' + '</span><button type="button" data-flipadd="' + esc(ask.getAttribute('data-flipadd')) + '" data-flipside="' + esc(ask.getAttribute('data-flipside')) + '" title="' + esc(ask.title) + '">' + esc(v[1]) + '</button><i>(' + v[2] + ')</i></div>' : '';
      /* the page's cautions about its own numbers stay in view: last season's odds behind Hit, a league with no redraft values, no teams picked. "Mixed market" is the bar itself */
      var warn = grid && grid.nextElementSibling ? [txt(grid.nextElementSibling)] : [], pill = top.children[1]; if (pill && !/^Mixed market/.test(txt(pill))) warn.push(pill.title || txt(pill)); if (fix && ask.hasAttribute('data-flippass')) warn.push('With that pick, their side reads as a Pass.');
      return '<div data-tc="pill">' + esc(says.replace(/:.*$/, '')) + '</div><div data-tc="head">' + esc(head) + '</div><div data-tc="sub">For ' + esc(nm[me]) + (sub ? ' · ' + esc(sub) : '') + '</div><div data-tc="nums">' + tiles + '</div>'
        + (src.length ? '<div data-tc="src">' + src.map(function (x) { return '<div><span>' + x[0] + '</span><b data-is="' + (x[1] === 'fair' ? '' : x[1]) + '">' + esc(x[2]) + '</b></div>'; }).join('') + '</div>' : '') + fix + warn.map(function (w) { return '<div data-tc="warn">' + esc(w) + '</div>'; }).join('') + '\n' + kind;
    }
    var last = '';
    tradeNow = function () {
      var on = lookOn(), old = $('#tidyCall'), h = ''; sides(on); try { h = on && !take.classList.contains('hidden') ? call() : ''; } catch (e) { h = ''; if (window.console) console.error('the short call', e); }   // the page's own card is there either way
      if (!h) { if (old) old.parentNode.removeChild(old); H.removeAttribute('data-tidycall'); last = ''; }
      else if (h !== last || !old) { var i = h.lastIndexOf('\n'), n = el('div', { id: 'tidyCall', 'data-call': h.slice(i + 1) }, h.slice(0, i)); if (old) old.parentNode.removeChild(old); take.appendChild(n); last = h; H.setAttribute('data-tidycall', ''); }
      if (mo) mo.takeRecords();
    };
    mo = new MutationObserver(function () { tradeNow(); });
    [$('[data-rosterlbl="A"]'), $('[data-rosterlbl="B"]'), $('#listA'), $('#listB'), $('#rawA'), $('#rawB'), cons].forEach(function (n) { if (n) mo.observe(n, { childList: true, characterData: true, subtree: true }); }); mo.observe(take, { childList: true, attributes: true, attributeFilter: ['class'] });
  }

  var cardNow = null, lookOn = function () { return H.classList.contains('tidy') || H.classList.contains('tidy-pc'); };
  /* The player card, both widths: its four numbers on top of Overview, copied from the page's own two boxes below (never worked out here), and the small print that explains a box behind a ? button.
     NOTES is a list on purpose: a line it doesn't know stays in view, so a new warning can't be hidden by accident */
  function cardInit() {
  var NOTES = [/^Regular season, nflverse/, /^From the \d+ past/, /^Completed trades in public Sleeper/, /^Blend: FantasyCalc is first put/, /^Positional rank is the player/, /^The \d+ past \w+ \(drafted/, /^(PPR|[\w. -]*PPR|[\w.-]+ pass TDs?), regular season/, /^Similar = same position/, /^Now = his chance of/];
  var pmn = $('#pmn'); if (cardNow || !pmn || !$('#pmnHeader') || !$('#pmnOverview') || !$('#pmnClose')) return;
    var q = el('button', { type: 'button', id: 'tidyNotes', 'class': 'td-round', 'data-td': 'notes', 'aria-label': 'What these numbers are', 'aria-expanded': 'false' }, svg(I.help)); $('#pmnClose').parentNode.insertBefore(q, $('#pmnClose'));
    q.addEventListener('click', function () { q.setAttribute('aria-expanded', String(pmn.classList.toggle('tidy-notes'))); });
    cardNow = function () {
      var o = $('#pmnOverview'), old = $('#tidyNums'); q.style.display = lookOn() ? '' : 'none'; if (!lookOn()) { if (old) old.parentNode.removeChild(old); all('[data-tds]', pmn).forEach(function (x) { x.removeAttribute('data-tds'); }); pmn.classList.remove('tidy-notes'); q.setAttribute('aria-expanded', 'false'); return; }
      var tab = ['#pmnOverview', '#pmnValue', '#pmnOutlook', '#pmnStatsWrap'].map(function (i) { return $(i); }).find(function (x) { return x && !x.classList.contains('hidden'); }), any = false;
      if (tab) all('div, p', tab).forEach(function (d) { if (d.children.length > 3 || d.closest('details, #tidyNums')) return; var t = d.textContent.trim(), n = /text-\[1[01](\.5)?px\]/.test(d.className) && NOTES.some(function (r) { return r.test(t); }); if (n) d.setAttribute('data-tds', 'note'); else if (d.getAttribute('data-tds') === 'note') d.removeAttribute('data-tds'); any = any || n; });
      q.hidden = !any;
      if (tab !== o || old) return;   // drawn once for each time the page draws Overview
      var box = o.firstElementChild, big = box && box.querySelector('.text-2xl'); if (!big || !/^Calculator value/.test(box.textContent.trim())) return;
      var two = box.lastElementChild !== box.firstElementChild && box.lastElementChild.lastElementChild, chip = big.nextElementSibling, season = all(':scope > .pmn-panel', o).find(function (x) { return /^(This|Last) season ·/.test(x.textContent.trim()); });
      var line = season && all('.font-bold, b', season).map(function (x) { return x.textContent; }), g = line && line.join(' | ').match(/· (−?[\d.]+) PPG/), wk = $('[data-pmnrk="week"]', o), w = wk ? (wk.firstElementChild.textContent + '|' + wk.lastElementChild.textContent).match(/^Week (\d+)\|([\d.]+) pts$/) : line && line.map(function (x) { return x.match(/^Week (\d+) proj ([\d.]+)/); }).find(Boolean), last = season && /^Last/.test(season.textContent.trim());
      var c = [[big.textContent, 'value', chip && chip.cloneNode(true)]]; if (two) c.push([two.textContent, 'in 2 years']); if (g) c.push([g[1], last ? 'a game last season' : 'a game']); if (w) c.push([w[2], 'Week ' + w[1]]);
      var n = el('div', { id: 'tidyNums' }); c.forEach(function (x) { var d = el('div', {}); d.appendChild(el('b')).textContent = x[0]; d.appendChild(el('span')).textContent = x[1]; if (x[2]) d.appendChild(x[2]); n.appendChild(d); });
      o.insertBefore(n, o.firstChild); box.setAttribute('data-tds', 'same');   /* not a class: see tradeInit */
    };
    var mo = new MutationObserver(function () { cardNow(); mo.takeRecords(); }); mo.observe($('#pmnHeader'), { childList: true });
    /* (Dec 30) a tab drawn again by itself, as Stats is when its file comes after the card is open: its small print stayed on the card and the ? button away until the next card */
    ['#pmnOverview', '#pmnValue', '#pmnOutlook', '#pmnStatsWrap'].forEach(function (i) { if ($(i)) mo.observe($(i), { childList: true, subtree: true }); });
  }

  /* the lit tab: one soft block behind a row of buttons that slides to the one in use. It is drawn by the sheet from four sizes measured here (--pl, --pw, --pt, --ph); without them the button lights up by itself.
     The page is drawn a tenth bigger on a computer, so what's measured is brought back to the sheet's own pixels (z). A filter bar too long for a phone slides, and the block with it.
     A page that redraws its row throws the old one away, so where the block last was is kept by the row's name, and the new row slides from there */
  var ROWS = '#tradeBar > div, #pmnTabs, #tidyBar', SEGS = ':is(main, #chartFilterSheet, #ideaFilterSheet, #playerModal) :is([class~="overflow-hidden"][class~="border"][class~="rounded-lg"], [class~="overflow-hidden"][class~="border"][class~="rounded-xl"], [class~="gap-1"][class~="p-1"][class~="rounded-xl"], [class~="gap-1.5"][class~="overflow-x-auto"][class~="pb-0.5"])', LIT = '[aria-pressed="true"], [aria-selected="true"], [aria-current], .bg-blue-600, [class~="bg-[#2563eb]"], .shadow-sm, .text-white', wasAt = {}, pillsOn = false;
  function pillRows() { return all(ROWS).concat(all(SEGS).filter(function (g) { return g.children.length > 1 && [].every.call(g.children, function (b) { return b.tagName === 'BUTTON'; }); })); }
  function pillName(g) { var b = g.querySelector('button'); return g.id || (b ? [].map.call(b.attributes, function (a) { return a.name; }).filter(function (n) { return n.indexOf('data-') === 0; })[0] || '' : ''); }
  function pillSet(g, at) { ['l', 't', 'w', 'h'].forEach(function (k, i) { g.style.setProperty('--p' + k, at[i] + 'px'); }); }
  function pillOff(g) { g.removeAttribute('data-obpill'); ['l', 't', 'w', 'h'].forEach(function (k) { g.style.removeProperty('--p' + k); }); if (!g.getAttribute('style')) g.removeAttribute('style'); }
  function pillAt(g) {
    var lit = [].filter.call(g.children, function (b) { return b.matches(LIT); }), b = lit[0]; if (!g.offsetWidth) return;   // out of sight: measured when it's back
    if (lit.length !== 1) { pillOff(g); return; }   // none, or two at once: each lights up by itself
    var x = g.getBoundingClientRect(), y = b.getBoundingClientRect(), z = x.width / g.offsetWidth || 1, at = [(y.left - x.left) / z - g.clientLeft + g.scrollLeft, (y.top - x.top) / z - g.clientTop + g.scrollTop, y.width / z, y.height / z].map(function (v) { return Math.round(v * 10) / 10; }), n = pillName(g), old = n && wasAt[n]; if (n) wasAt[n] = at;
    if (g.hasAttribute('data-obpill')) { pillSet(g, at); return; }
    pillSet(g, old && old.join() !== at.join() ? old : at); g.setAttribute('data-obpill', '');   // in place first, sliding from then on
    requestAnimationFrame(function () { requestAnimationFrame(function () { if (g.hasAttribute('data-obpill')) { g.setAttribute('data-obpill', 'on'); if (g.offsetWidth) pillAt(g); } }); });
  }
  function pills() { if (lookOn()) pillRows().forEach(pillAt); else all('[data-obpill]').forEach(pillOff); }
  function pillsInit() {
    if (!pillsOn) { pillsOn = true; var due = false, go = function () { if (due || !lookOn()) return; due = true; requestAnimationFrame(function () { due = false; pills(); }); };
      var mo = new MutationObserver(go), ro = window.ResizeObserver && new ResizeObserver(go);
      all('main, #tidyBar, #pmnTabs, #chartFilterSheet, #ideaFilterSheet, #playerModal').forEach(function (x) { mo.observe(x, { attributes: true, childList: true, subtree: true, attributeFilter: ['aria-pressed', 'aria-selected', 'aria-current', 'class'] }); if (ro) ro.observe(x); }); window.addEventListener('resize', go); }
    pills();
  }

  /* the five buttons, the idea finder's name and the warning line on a phone, in words alone. The page's own words come back with the switch off, whatever they say by then */
  var plain = {}, plainOn = false, SAID = [['#calcActions', 'button', /^[^\p{L}\p{N}]+/u], ['#tradeIdeasSection h2', 'h2', /^[^\p{L}\p{N}]+/u], ['#consensusBox', 'div', /^\p{Extended_Pictographic}\uFE0F?\s*/u]];   // the warning line sits among numbers: only a picture comes off there, never a sign
  function words() { SAID.forEach(function (q) { var box = $(q[0]); if (!box) return; var on = H.classList.contains('tidy'), t = document.createTreeWalker(box, NodeFilter.SHOW_TEXT), n;
      while ((n = t.nextNode())) { var was = n.data, k = was.trim(); if (!k || !n.parentNode.closest(q[1])) continue; if (on) { var now = k.replace(q[2], ''); if (now && now !== k) { plain[now] = was; n.data = now; } } else if (plain[k]) n.data = plain[k]; } });
    if (!plainOn) { plainOn = true; ['#calcActions', '#consensusBox'].forEach(function (q) { var b = $(q); if (b) new MutationObserver(words).observe(b, { childList: true, subtree: true, characterData: true }); }); } }

  /* the room around things: Comfortable or Compact */
  var DKEY = 'dtc_density', dens = function () { try { return localStorage.getItem(DKEY) === 'compact' ? 'compact' : 'comfortable'; } catch (e) { return densNow; } }, densNow = 'comfortable';
  function density() { densNow = dens(); if (lookOn() && densNow === 'compact') H.setAttribute('data-density', 'compact'); else H.removeAttribute('data-density'); all('[data-tddens]').forEach(function (b) { b.setAttribute('aria-pressed', String(b.getAttribute('data-tddens') === densNow)); }); }
  function densityInit() {
    var on = lookOn(), two = '<button type="button" data-tddens="comfortable">Comfortable</button><button type="button" data-tddens="compact">Compact</button>';
    var press = function (e) { var b = e.target.closest('[data-tddens]'); if (!b) return; densNow = b.getAttribute('data-tddens'); try { localStorage.setItem(DKEY, densNow); } catch (x) { /* this visit only */ } density(); window.dispatchEvent(new Event('resize')); };
    var pcBtn = $('#btnTidy'), sheet = $('#nlSheet [data-tidysw]'), a = $('#densityPc'), b = $('#densityPhone');
    if (on && !a && pcBtn) { a = el('span', { id: 'densityPc', 'class': 'td-dens', role: 'group', 'aria-label': 'Room around things' }, two); a.addEventListener('click', press); pcBtn.parentNode.insertBefore(a, pcBtn.nextSibling); }
    if (on && !b && sheet) { b = el('div', { id: 'densityPhone', 'class': sheet.className }, '<span class="text-xs font-semibold text-[#1a1f26] dark:text-[#e8ecf1]">Spacing</span><span class="td-dens" role="group" aria-label="Spacing">' + two + '</span>'); b.addEventListener('click', press); sheet.parentNode.insertBefore(b, sheet.nextSibling); }
    if (!on) [a, b].forEach(function (x) { if (x) x.parentNode.removeChild(x); });
    density();
  }
  /* the sheet for both widths. If it doesn't come, the layout is there without it */
  function lookCss() { var l = document.getElementById('tidy-look-css'), on = lookOn(); if (on && !l) { l = document.createElement('link'); l.id = 'tidy-look-css'; l.rel = 'stylesheet'; first(l); l.href = './tidy-look.css'; l.onload = function () { if (l.parentNode) { pills(); window.dispatchEvent(new Event('resize')); } }; (document.head || H).appendChild(l); } if (!on && l) l.parentNode.removeChild(l); if (on && dens() === 'compact') H.setAttribute('data-density', 'compact'); }

  function css() { if (document.getElementById('tidy-css')) return; var l = document.createElement('link'); l.id = 'tidy-css'; l.rel = 'stylesheet'; first(l); l.href = './tidy.css'; (document.head || H).appendChild(l);
    var hold = el('style', {}, 'html.tidy body > header > div > :not(#tidyTop), html.tidy #nlBar { display: none !important; }'), done = function () { if (hold.parentNode) hold.parentNode.removeChild(hold); };   // until the sheet is in
    (document.head || H).appendChild(hold); l.onload = done; l.onerror = function () { lost = true; done(); apply(); }; }   // no sheet, no new layout: the usual page
  /* a computer: the class and its sheet, and its links that open what the sheet takes out of a table (index.html's .tp-only buttons, data-tpmore) */
  var MORE = ['league', 'calc', 'proj'];
  document.addEventListener('click', function (e) { var b = e.target.closest && e.target.closest('[data-tpmore]'); if (!b) return; var k = b.getAttribute('data-tpmore'), on = H.classList.toggle('tp-open-' + k); all('[data-tpmore="' + k + '"]').forEach(function (x) { x.setAttribute('aria-expanded', String(on)); }); });
  function pc() {
    var on = wanted() && !small.matches && !lostPc, was = H.classList.contains('tidy-pc'), l = document.getElementById('tidy-pc-css');
    if (on && !l) { l = document.createElement('link'); l.id = 'tidy-pc-css'; l.rel = 'stylesheet'; first(l); l.href = './tidy-pc.css'; l.onload = function () { if (l.parentNode) window.dispatchEvent(new Event('resize')); }; l.onerror = function () { lostPc = true; pc(); }; (document.head || H).appendChild(l); }
    if (!on && l) l.parentNode.removeChild(l);
    if (!on) { MORE.forEach(function (k) { H.classList.remove('tp-open-' + k); }); all('[data-tpmore]').forEach(function (x) { x.setAttribute('aria-expanded', 'false'); }); }
    H.classList.toggle('tidy-pc', on); return on !== was;
  }
  /* this runs in the head, before the page is drawn: on, the usual bars never flash up first */
  if (wanted()) { if (small.matches) { css(); H.classList.add('tidy'); } else pc(); lookCss(); }

  function apply() {
    var on = wanted() && small.matches && !lost, was = built && H.classList.contains('tidy'), l = document.getElementById('tidy-css');
    if (on) css();
    if (!on && l) l.parentNode.removeChild(l);
    if (on) build();
    H.classList.toggle('tidy', on && built); if (built) [document.getElementById('tidyTop'), document.getElementById('tidyBar')].concat(extra).forEach(function (e) { e.hidden = !on; e.style.display = on ? '' : 'none'; });   // the style sheet is gone when it's off
    if (!on) { if (build.shut) { build.shut(); } if (H.classList.contains('tidy-set')) build.settings(false); H.classList.remove('tidy-help'); all('.tidy-shown').forEach(function (d) { d.classList.remove('tidy-shown'); }); }
    else if (built) build.sync();
    all('[data-tidylbl]').forEach(function (x) { x.textContent = wanted() ? 'On' : 'Off'; }); all('[data-tidysw]').forEach(function (x) { x.setAttribute('aria-pressed', String(wanted())); });
    var moved = pc(); lookCss(); if (lookOn()) { cardInit(); tradeInit(); } if (cardNow) cardNow(); if (tradeNow) tradeNow(); densityInit(); pillsInit(); words();
    if (moved || on !== was) window.dispatchEvent(new Event('resize'));   // the page measures its header again
  }
  window.dtcTidy = { on: wanted, set: function (v) { here = v ? '1' : '0'; try { localStorage.setItem(KEY, v ? '1' : 'off'); sessionStorage.removeItem(SKEY); here = null; } catch (e) { /* here has it */ } apply(); } };

  function start() {
    /* the switch: a row in the phone's More menu, next to Glass */
    var g = $('#nlSheet [data-nlglass]');
    if (g && !$('#nlSheet [data-tidysw]')) {
      var b = el('button', { type: 'button', 'data-tidysw': '', 'class': g.className }, '<span class="text-xs font-semibold text-[#1a1f26] dark:text-[#e8ecf1]">New layout</span><span data-tidylbl class="text-[11px] leading-snug text-[#5d6672] dark:text-[#98a2ae]"></span>');
      b.addEventListener('click', function () { var c = $('#nlSheet [data-nlclose]'); if (c) c.click(); window.dtcTidy.set(!wanted()); window.scrollTo(0, 0); });
      g.parentNode.insertBefore(b, g);
    }
    var d = $('#btnTidy'); if (d) d.addEventListener('click', function () { window.dtcTidy.set(!wanted()); });   // a computer: beside Glass in the header's settings row
    apply();
  }
  if (document.readyState === 'loading') document.addEventListener('DOMContentLoaded', start); else start();
  if (small.addEventListener) small.addEventListener('change', apply); else if (small.addListener) small.addListener(apply);
  window.addEventListener('storage', function (e) { if (e.key === KEY) apply(); if (e.key === DKEY) density(); });
})();
