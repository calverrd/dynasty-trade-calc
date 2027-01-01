// The orange Obsidian Glass look (assets/css/obsidian.css, newlook.js) on every tab, light and dark, at 390 and 1280 px (and dark at 360). A made-up league, no network (moments.mjs answers for everything).
// Every view: each word reads at 4.5 to 1 (3 to 1 if it's big); nothing is wider than the screen; the one picked of several is lit glass and never orange; solid orange is only on a button that does something; a menu draws its own arrow (Safari on a Mac makes any other 22 px high) and is a finger high on a phone.
// S. Light or dark is the hub's own switch (dtv_hub_state_v2), or the device's when it says "system" or was never touched; a change reaches an open page and the page in its frame; ?glass=0 takes the look off.
// Usage: node tests/site/check_look.mjs    PART=390d | 390l | 360d | 1280d | 1280l | S (about a minute each; none: all of them)    HALF=1/2   SELFTEST=1: twenty-two breaks, each has to be caught    ENGINE=webkit: Safari's
import { whereIs, inside } from '../../where.mjs';
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
import { chromium, webkit } from 'playwright';
import { buildSeason, forecast, LEAGUE_ID } from './moments.mjs';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../..'), { PART = '', HALF = '', SELFTEST = '' } = process.env, sleep = ms => new Promise(r => setTimeout(r, ms));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.json': 'application/json', '.css': 'text/css' };
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = whereIs(ROOT, u === '/' ? '/index.html' : u);
  if (!inside(ROOT, f) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); fs.createReadStream(f).pipe(r); });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const BASE = `http://127.0.0.1:${srv.address().port}/`;
let pass = 0, fails = [], quiet = false; const ok = (m, c, x) => { if (c) pass++; else fails.push(m); if (!c && !quiet) console.log(`FAIL ${m} :: ${JSON.stringify(x)?.slice(0, 700)}`); };
const browser = process.env.ENGINE === 'webkit' ? await webkit.launch() : await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const TABS = [['league', 'weekly'], ['league', 'ros'], ['calc'], ['chart'], ['weekly'], ['stats', 'players'], ['stats', 'stream'], ['stats', 'usage'], ['stats', 'proj'], ['weather'], ['keepers'], ['buysell'], ['waivers'], ['cheatsheet', 'ros'], ['cheatsheet', 'week'], ['draft'], ['preseason']];

/** The app with the league synced. hub: what the dynasty hub has saved (null: nothing); device: the device's own setting; swap: [file, old, new], a break put in on the way to the page */
async function open({ width = 1280, hub = { theme: 'dark' }, device = 'light', swap = [], q = '' }) {
  const S = buildSeason(ROOT, ROOT, { now: '2026-12-25T02:30Z' }), ctx = await browser.newContext({ viewport: { width, height: 900 }, isMobile: width < 700, hasTouch: width < 700, colorScheme: device, timezoneId: 'America/Chicago', locale: 'en-US' }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200))); await page.clock.setFixedTime(new Date(S.now));
  const js = (r, o) => r.fulfill({ body: JSON.stringify(o), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } }).catch(() => 0);
  await page.route(/./, r => { const url = r.request().url(), u = new URL(url), f = u.pathname.slice(1);
    if (u.hostname === '127.0.0.1') { const w = swap.filter(x => x[0] === f); if (w.length) { let s = fs.readFileSync(path.join(ROOT, f), 'utf8'); for (const [, a, b] of w) { if (!s.includes(a)) throw new Error(`the self-test's mark is gone from ${f}: ${a}`); s = s.replaceAll(a, b); } return r.fulfill({ body: s, contentType: TYPES[path.extname(f)] }).catch(() => 0); }
      if (!/^data\//.test(f)) return r.continue().catch(() => 0); const o = S.file(f, S.now); return o === undefined ? r.continue().catch(() => 0) : o === null ? r.fulfill({ status: 404, body: '' }).catch(() => 0) : js(r, o); }
    if (u.hostname === 'api.sleeper.com') return js(r, S.projections(url, S.now)); if (u.hostname === 'api.open-meteo.com') return js(r, forecast(url));
    if (u.hostname === 'api.sleeper.app') { if (/^\/schedule\//.test(u.pathname)) return js(r, S.schedule(+u.pathname.split('/').pop(), S.now)); const b = S.sleeper(S.now)[u.pathname.replace('/v1', '')]; return b === undefined ? r.fulfill({ status: 404, body: '' }).catch(() => 0) : js(r, b); }
    return r.abort().catch(() => 0); });
  await page.addInitScript(h => { try { if (h && !sessionStorage.getItem('look')) localStorage.setItem('dtv_hub_state_v2', typeof h === 'string' ? h : JSON.stringify(h)); sessionStorage.setItem('look', '1'); } catch { /* about:blank */ } }, hub);
  await page.goto(`${BASE}${q}#league`); await page.fill('#f-league', LEAGUE_ID); await page.click('form button[type=submit]'); await page.waitForFunction(() => /League synced/.test(document.querySelector('#view')?.textContent || ''), null, { timeout: 15000 });
  await page.evaluate(([l, me]) => localStorage.setItem('rtc_my_team', JSON.stringify({ [l]: me })), [LEAGUE_ID, S.me]); await page.reload();
  return { page, errs, ctx, close: async () => { await ctx.close(); S.clean(); } };
}
const FRAME = { stats: 'stats.html', weekly: 'report.html', weather: 'view=weather' }, frameOf = (page, tab) => page.frames().find(f => f.url().includes(FRAME[tab] || '#none'));
async function show(page, [tab, sub]) {
  await page.evaluate(h => { location.hash = h; }, `#${tab}`); await page.waitForFunction(t => document.querySelector(`#tabs a[data-tab="${t}"]`)?.getAttribute('aria-current') === 'page', tab, { timeout: 8000 });
  const press = async (w, q) => { for (let i = 0; i < 60; i++) { const f = w(); if (f && await f.evaluate(q => { const b = document.querySelector(q); if (b) b.click(); return !!b; }, q).catch(() => false)) return true; await sleep(120); } return false; };
  if (tab === 'league') await press(() => page, `#league-dash [data-view="${sub}"]`); if (tab === 'cheatsheet') await press(() => page, `[data-mode="${sub}"]`); if (tab === 'stats') await press(() => frameOf(page, 'stats'), `[data-statssub="${sub}"]`);
  let last = '', same = 0; for (let i = 0; i < 60 && same < 2; i++) { let t = await page.evaluate(() => document.querySelector('#view').textContent); const f = frameOf(page, tab); if (f) t += await f.evaluate(() => document.body.innerText).catch(() => ''); same = t === last && t.length > 60 && !/Loading|Syncing…/.test(t) ? same + 1 : 0; last = t; await sleep(110); }
  await sleep(250);
}
// one page (or the page in its frame) read: words too faint for what's behind them, wider than the screen, orange where it shouldn't be
const READ = () => {   // a table counts as too wide only where it did fit before: the weather's, on the narrowest phone
  document.querySelectorAll('details').forEach(d => { d.open = true; });
  const P = s => ((s || '').match(/rgba?\([^)]*\)/g) || []).map(x => { const n = x.match(/[\d.]+/g).map(Number); return [n[0], n[1], n[2], n.length > 3 ? n[3] : 1]; }), over = (a, b) => [0, 1, 2].map(i => a[i] * a[3] + b[i] * (1 - a[3])).concat(1);
  const L = c => { const f = v => { v /= 255; return v <= .03928 ? v / 12.92 : ((v + .055) / 1.055) ** 2.4; }; return .2126 * f(c[0]) + .7152 * f(c[1]) + .0722 * f(c[2]); }, R = (a, b) => { const x = L(a), y = L(b); return (Math.max(x, y) + .05) / (Math.min(x, y) + .05); };
  const page = document.documentElement.classList.contains('dark') ? [5, 5, 7, 1] : [246, 245, 243, 1], faint = {}, orange = [], lit = [], dull = []; let n = 0;
  const solid = e => { const g = getComputedStyle(e); return P(g.backgroundImage).concat(P(g.backgroundColor)).some(c => c[3] > .5 && c[0] > 140 && c[0] - c[2] > 80 && c[1] > 50 && c[1] < 125); };
  for (const e of document.querySelectorAll('body *')) {
    if (e.closest('svg, option') || !e.checkVisibility({ opacityProperty: true, visibilityProperty: true })) continue;
    if (solid(e) && !e.matches('[data-heat], [style*="--hc"], [style*="background"], input') && !e.closest('[data-heat], [style*="--hc"]')) { if (e.matches('button, a') && !e.matches('[aria-pressed], [aria-current], [aria-selected]')) lit.push(e.textContent.trim().slice(0, 20)); else orange.push(e.outerHTML.slice(0, 120)); }
    if (e.matches(':is([role="group"], #jump) > :is([aria-pressed="true"], [aria-selected="true"], .acc)')) { const g = getComputedStyle(e); if (g.backgroundImage === 'none' && !(P(g.backgroundColor)[0] || [])[3]) dull.push(e.textContent.trim().slice(0, 20)); }
    const own = [...e.childNodes].filter(x => x.nodeType === 3 && x.textContent.trim()), val = e.matches('select, input:not([type="range"], [type="checkbox"], [type="radio"])'), hint = val && !e.value && e.placeholder; if (!own.length && !(val && (e.value || hint))) continue;
    const b = e.getBoundingClientRect(); if (b.width < 2 || b.height < 2) continue; const up = []; for (let x = e; x; x = x.parentElement) up.unshift(x); let bgs = [page], op = 1;
    for (const x of up) { const g = getComputedStyle(x), c = P(g.backgroundColor)[0]; if (c && c[3]) bgs = bgs.map(b => over(c, b)); const st = P(g.backgroundImage); if (st.length && /gradient/.test(g.backgroundImage)) bgs = bgs.flatMap(b => [over(st[0], b), over(st[st.length - 1], b)]); op *= Number(g.opacity); }
    const g = getComputedStyle(e), c = P((hint ? getComputedStyle(e, '::placeholder') : g).color)[0], z = parseFloat(g.fontSize); if (!z || !c || e.closest(':disabled')) continue; n++;
    const w = Math.min(...bgs.map(b => R(over([c[0], c[1], c[2], c[3] * op], b), b))); if (w < (z >= 24 || (z >= 18.66 && Number(g.fontWeight) >= 700) ? 3 : 4.5)) faint[String(e.className || e.tagName).slice(0, 90)] = [Math.round(w * 100) / 100, (own[0] ? own[0].textContent : e.value || hint).trim().slice(0, 20)];
  }
  return { n, faint: Object.entries(faint), side: document.documentElement.scrollWidth - document.documentElement.clientWidth, orange, lit, dull, menus: [...document.querySelectorAll('select')].filter(e => e.checkVisibility() && (getComputedStyle(e).appearance !== 'none' || !/svg/.test(getComputedStyle(e).backgroundImage) || document.documentElement.clientWidth < 700 && e.offsetHeight < 40)).map(e => [e.id, e.offsetHeight]), cut: [...document.querySelectorAll('#wxRoot table')].filter(t => t.scrollWidth - t.parentElement.clientWidth > 1).length, dark: document.documentElement.classList.contains('dark') };
};
// the same page with the sheet off and on: no word may go or come, and a colour that says something (green, red, amber, violet, a receiver's blue) stays that colour, and none is cut off; what is yours has an orange ring or an orange row (Fable, Jan 1 2027)
const SAME = () => {
  if (!document.getElementById('obsidian-css')?.sheet) return { n: 0, says: 0, bad: ['the sheet isn\'t on'], mine: 0 };
  const still = document.createElement('style'); still.textContent = '*, ::before, ::after { transition: none !important; animation: none !important; }'; document.head.appendChild(still);
  const name = (s, pale = 40) => { const m = (s.match(/rgba?\([^)]*\)/g) || []).pop(); if (!m) return 'none'; const [r, g, b, a = 1] = m.match(/[\d.]+/g).map(Number), x = Math.max(r, g, b), d = x - Math.min(r, g, b); if (!a) return 'none'; if (d < pale) return 'grey';
    const h = (60 * (x === r ? (g - b) / d : x === g ? 2 + (b - r) / d : 4 + (r - g) / d) + 360) % 360; return h >= 335 || h < 11 ? 'red' : h < 21 ? 'orange' : h < 60 ? 'amber' : h < 75 ? 'lime' : h < 175 ? 'green' : h < 262 ? 'blue' : 'violet'; };
  const sheet = document.getElementById('obsidian-css').sheet, E = [...document.querySelectorAll('body *')].filter(e => !e.closest('svg, option, script, style') && [...e.childNodes].some(x => x.nodeType === 3 && x.textContent.trim()));
  // a word is cut off when what holds it hides what sticks out and can't be scrolled to it (Fable, Jan 1 2027: a table clipped after 300 rows)
  const read = () => { const G = new Map(), of = p => { if (!G.has(p)) { const g = getComputedStyle(p); G.set(p, [g.overflowX, g.overflowY, p.getBoundingClientRect()]); } return G.get(p); };
    const cut = (e, b) => { for (let p = e.parentElement; p; p = p.parentElement) { const [ox, oy, q] = of(p), x = (b.left + b.right) / 2, y = (b.top + b.bottom) / 2, h = x < q.left || x > q.right, v = y < q.top || y > q.bottom; if (!h && !v) continue;
      if (h && /hidden|clip/.test(ox) || v && /hidden|clip/.test(oy)) return true; if (h && /auto|scroll/.test(ox) || v && /auto|scroll/.test(oy)) b = q; }
      return b.right <= 1 || b.bottom + scrollY <= 1; };      // left of the page or above it: nobody can scroll there (Fable, check 34)
    const ink = e => { const t = [...e.childNodes].find(x => x.nodeType === 3 && x.textContent.trim()), g = document.createRange(); g.selectNodeContents(t); return g.getBoundingClientRect(); };      // where the words stand, not their box: a box stays when its words are pushed out
    const gone = e => { if (parseFloat(getComputedStyle(e).fontSize) < 2) return true; for (let p = e; p; p = p.parentElement) if (/inset|polygon|circle|ellipse|path/.test(getComputedStyle(p).clipPath)) return true; return false; };      // words at no size, or behind a clip: their box stands as before (Fable, check 36)
    return E.map(e => { const b = e.getBoundingClientRect(), seen = e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) && b.width > 1 && b.height > 1; return [seen, name(getComputedStyle(e).color), seen && cut(e, ink(e)), seen && gone(e)]; }); };
  const T = [...document.querySelectorAll('body *')].filter(e => !e.closest('svg, option') && /(^|[\s:])bg-(emerald|green|rose|red|amber|yellow)-/.test(e.getAttribute('class') || '')), ground = () => T.map(e => (e.checkVisibility({ opacityProperty: true, visibilityProperty: true }) ? name(getComputedStyle(e).backgroundColor, 9) : null));      // a badge's or a row's colour behind the words, pale as it may be
  const on = read(), gOn = ground(); sheet.disabled = true; const off = read(), gOff = ground(); sheet.disabled = false; const bad = []; let n = 0, says = 0, tints = 0;
  T.forEach((e, i) => { if (!/red|amber|lime|green/.test(gOff[i] || '') || gOn[i] === null) return; tints++; if (gOn[i] !== gOff[i]) bad.push(`"${e.textContent.trim().slice(0, 30)}" on ${gOff[i]} -> on ${gOn[i]}`); });
  E.forEach((e, i) => { const t = `"${e.textContent.trim().slice(0, 30)}"`; if (on[i][0] !== off[i][0]) bad.push(`${t} ${on[i][0] ? 'comes' : 'goes'} with the look`); if (!on[i][0]) return; n++; if (on[i][2] && !off[i][2]) bad.push(`${t} is cut off with the look`); if (on[i][3] && !off[i][3]) bad.push(`${t} can't be seen with the look: no size, or clipped away`);
    if (off[i][1] === 'orange' && !/orange|amber|red/.test(on[i][1]) && !(e.matches('.n-pos.WR') && on[i][1] === 'blue') /* a receiver is sky on every page: obsidian.css says why */ && !e.closest('[aria-current="page"], [aria-current="true"]')) bad.push(`${t} orange -> ${on[i][1]}`);
    if (/red|amber|green|violet|blue/.test(off[i][1])) { const want = off[i][1] === 'blue' && e.closest('#view li[class~="bg-sky-100"]') ? 'orange' : off[i][1]; says++; if (on[i][1] !== want) bad.push(`${t} ${off[i][1]} -> ${on[i][1]}`); } });
  const shown = q => [...document.querySelectorAll(q)].filter(e => e.checkVisibility()), ring = shown('[class~="border-sky-400"], [class~="border-sky-300"]'), rows = shown(':is(tr, li):is([class~="bg-sky-50"], [class~="bg-sky-100"])');
  for (const e of ring) if (name(getComputedStyle(e).borderTopColor) !== 'orange') bad.push(`your own card's ring is ${getComputedStyle(e).borderTopColor}`);
  for (const e of rows) if (name(getComputedStyle(e).backgroundColor) !== 'orange') bad.push(`your own row is ${getComputedStyle(e).backgroundColor}`);
  still.remove(); return { n, says, tints, bad, mine: ring.length + rows.length };
};
// what lights the open tab: a gradient or white, not a colour of its own
const TAB = () => { const e = document.querySelector('#tabs a[aria-current="page"]'), g = getComputedStyle(e); return e.offsetWidth ? [g.backgroundImage.slice(0, 15), g.backgroundColor] : null; };

async function views(width, dark, o = {}) {
  const X = await open({ width, hub: { theme: dark ? 'dark' : 'light' }, device: dark ? 'light' : 'dark', swap: o.swap }), at = `${width} ${dark ? 'dark' : 'light'}`; let words = 0, says = 0; const mine = {}, grounds = {}, acts = new Set(), [h, k] = HALF && !o.tabs ? HALF.split('/').map(Number) : [1, 1];
  const list = (o.tabs || TABS).filter((_, i) => i % k === h - 1);
  for (const T of list) { await show(X.page, T); const m = `${at} ${T.join(' ')}`, R = [await X.page.evaluate(READ)], f = frameOf(X.page, T[0]), t = await X.page.evaluate(TAB); if (f) R.push(await f.evaluate(READ));
    if (FRAME[T[0]] && !f) ok(`${m}: its frame is there`, false); for (const [i, r] of R.entries()) { const w = i ? `${m}, its frame` : m; words += r.n; r.lit.forEach(x => acts.add(x));
      ok(`${w}: every word reads (${r.n})`, !r.faint.length && r.n > 8, r.faint.slice(0, 6)); const s = await (i ? f : X.page).evaluate(SAME); says += s.says; grounds[T.join(' ')] = (grounds[T.join(' ')] || 0) + (s.tints || 0); mine[T.join(' ')] = (mine[T.join(' ')] || 0) + s.mine; ok(`${w}: with the look on, the same words, none cut off, in the same green, red, amber and blue (${s.n}), and yours in orange`, !s.bad.length && s.n > 8, s.bad.slice(0, 6));
      ok(`${w}: nothing wider than the screen`, r.side <= 0 && !r.cut, [r.side, r.cut]); ok(`${w}: no orange but on a button that does something`, !r.orange.length, r.orange.slice(0, 3)); ok(`${w}: the one picked of several is lit`, !r.dull.length, r.dull); ok(`${w}: every menu has our arrow and its height`, !r.menus.length, r.menus); ok(`${w}: ${dark ? 'dark' : 'light'} as the switch says`, r.dark === dark); }
    ok(`${m}: the open tab is lit glass`, T[0] === 'league' ? t === null : !!t && (dark ? /^linear-gradient/.test(t[0]) : t[1] === 'rgb(255, 255, 255)'), t); 
    if (T[0] === 'keepers') { const tall = await X.page.evaluate(() => { const e = document.querySelector('[data-team] span.w-9'); if (!e) return null; const was = e.offsetHeight; e.className = 'inline-block w-9 text-center text-[11px] font-semibold rounded border px-1 bg-slate-50 text-slate-600 border-slate-200 dark:bg-slate-900 dark:text-slate-300 dark:border-slate-700'; e.textContent = 'K'; return [was, e.offsetHeight]; }); ok(`${m}: a kicker's badge is as small as the others`, !!tall && Math.abs(tall[0] - tall[1]) <= 1, tall); } }
  for (const t of ['keepers', 'weather']) if (t in grounds) ok(`${at} ${t}: coloured backgrounds were found (${grounds[t]})`, grounds[t] > 0, grounds);
  for (const t of ['league weekly', 'keepers']) if (t in mine) ok(`${at} ${t}: what is yours was found`, mine[t] > 0, mine);
  if (!o.tabs) ok(`${at}: words in a colour that says something were read (${says})`, says > 60 / k, says);
  if (!o.tabs) ok(`${at}: enough was read (${words} words)`, words > 3000 / k, words); if (list.some(T => T[0] === 'league')) ok(`${at}: the button that does the main thing is orange`, acts.has('Sync'), [...acts]);
  ok(`${at}: ${list.length} views read`, list.length > 0 && words > 0); ok(`${at}: no page errors`, !X.errs.length, X.errs); await X.close();
}
async function theSwitch(o = {}) {
  const dark = p => p.evaluate(() => document.documentElement.classList.contains('dark')), sheets = p => p.evaluate(() => ['glass-css', 'obsidian-css'].map(i => !!document.getElementById(i)));
  for (const [hub, device, want] of [[{ theme: 'dark' }, 'light', true], [{ theme: 'light' }, 'dark', false], [{ theme: 'system' }, 'dark', true], [{ theme: 'system' }, 'light', false], [null, 'dark', true], [null, 'light', false], ['not json', 'dark', true]]) {
    const X = await open({ hub, device, swap: o.swap }); ok(`S. hub ${typeof hub === 'string' ? 'unreadable' : hub ? hub.theme : 'never opened'}, device ${device}: ${want ? 'dark' : 'light'}`, await dark(X.page) === want);
    if (hub && hub.theme === 'dark') { await show(X.page, ['stats', 'players']); const f = frameOf(X.page, 'stats'), other = await X.ctx.newPage(); ok('S. the page in the frame is dark too', await dark(f)); await other.route(/./, r => r.fulfill({ body: '<p>hub', contentType: 'text/html' })); await other.goto(`${BASE}hub.html`);
      for (const [t, w] of [['light', false], ['dark', true]]) { await other.evaluate(t => localStorage.setItem('dtv_hub_state_v2', JSON.stringify({ theme: t })), t); await sleep(400); ok(`S. ${t} picked on the dynasty pages: an open page and its frame follow`, await dark(X.page) === w && await dark(f) === w, [await dark(X.page), await dark(f)]); } }
    if (hub && hub.theme === 'system') { await X.page.emulateMedia({ colorScheme: device === 'dark' ? 'light' : 'dark' }); await sleep(200); ok(`S. "system": the device changes from ${device} and the page follows`, await dark(X.page) === !want); }
    await X.close(); }
  const X = await open({ q: '?glass=0', swap: o.swap }); ok('S. ?glass=0: neither sheet is on', !(await sheets(X.page)).some(Boolean)); await X.close(); const Y = await open({ swap: o.swap }); ok('S. usually both are, this one last', (await sheets(Y.page)).every(Boolean) && await Y.page.evaluate(() => !!(document.getElementById('glass-css').compareDocumentPosition(document.getElementById('obsidian-css')) & 4))); await Y.close();
}
const css = 'assets/css/obsidian.css', nl = 'assets/js/newlook.js';
if (SELFTEST) {
  const INK = 'html.glass body { color: var(--ob-ink); }', B = [['the sheet is not linked', views, [390, true], [[nl, "o.id = 'obsidian-css'", "o.disabled = true; o.media = 'print'; o.id = 'obsidian-css'"]], [['chart']]],
    ['the quiet words a shade too faint, in light', views, [390, false], [[css, '--ob-muted: #5b6472', '--ob-muted: #8a93a1']], [['chart']]], ['the picked position isn\'t lit, in the frame', views, [1280, true], [[css, '> button:is(.acc, [class~="bg-white"]),', '> button:is(.nope),']], [['stats', 'players']]],
    ['a badge of yours in solid orange', views, [1280, true], [[css, '.acc:not(button) { background: var(--ob-on) !important', '.nope { background: var(--ob-on) !important']], [['stats', 'stream']]], ['a menu left to the browser', views, [390, true], [[css, 'select:not([multiple], [size]), html.glass[class].nl #ed {', 'select.nope {']], [['chart']]], ['a strip wider than the phone', views, [390, true], [[css, 'max-width: 100%; overflow-x: auto; scrollbar-width: none; }', 'min-width: 520px; }']], [['chart']]],
    ['a kicker\'s badge drawn as a card', views, [390, true], [[css, ':not(span, input, select, textarea, button, .inline-flex) {', ':not(input, select, textarea, button, .inline-flex) {']], [['keepers']]],
    ['the hub\'s switch is not read', theSwitch, [], [[nl, "var HUB = 'dtv_hub_state_v2'", "var HUB = 'dtv_hub_state'"]]], ['a change on the dynasty pages is not heard', theSwitch, [], [[nl, 'if (e.key === HUB) theme();', '']]],
    ['every row after the third hidden', views, [1280, true], [[css, INK, `${INK} #view tbody tr:nth-child(n+4) { display: none; }`]], [['chart']]], ['green words turned red', views, [1280, false], [[css, INK, `${INK} html.glass #view :is([class*="text-emerald-"], [class*="text-green-"]) { color: #b91c1c !important; }`]], [['league', 'weekly'], ['waivers'], ['buysell']]],
    ['the same in the page in its frame', views, [1280, false], [[css, INK, `${INK} html.glass #view-stats :is([class*="text-emerald-"], [class*="text-green-"]) { color: #b91c1c !important; }`]], [['stats', 'stream'], ['stats', 'proj']]],
    ['tables cut off after 300 px', views, [1280, true], [[css, INK, `${INK} html.glass #view :is(table, div:has(> table)) { display: block; max-height: 300px; overflow: hidden; }`]], [['chart']]], ['a receiver\'s blue words in dark orange', views, [1280, false], [[css, INK, `${INK} html.glass #view [class*="text-sky-"] { color: #a04628 !important; }`]], [['keepers'], ['cheatsheet', 'ros']]],
    ['headings and table heads pushed off the left edge', views, [390, true], [[css, INK, `${INK} html.glass #view :is(h1, h2, h3, th) { text-indent: -9999px; }`]], [['chart']]], ['a badge without its ground', views, [1280, false], [[css, INK, `${INK} html.glass #view [class*="bg-emerald-"] { background-color: transparent !important; }`]], [['keepers']]],
    ['headings at no size', views, [390, true], [[css, INK, `${INK} html.glass #view :is(h1, h2, h3, th) { font-size: 0 !important; }`]], [['chart']]], ['headings clipped away', views, [390, true], [[css, INK, `${INK} html.glass #view :is(h1, h2, h3, th) { clip-path: inset(50%); }`]], [['chart']]],
    ['orange words turned blue', views, [1280, false], [[css, INK, `${INK} html.glass [class*="text-orange-"] { color: #1d4ed8 !important; }`]], [['weather']]],
    ['orange words in grey', views, [1280, false], [[css, INK, `${INK} html.glass [class*="text-orange-"] { color: #475569 !important; }`]], [['weather']]],
    ['your own card without its ring', views, [1280, true], [[css, 'html.glass #view#view :is([class~="border-sky-400"]', 'html.glass #view :is([class~="border-sky-400"]']], [['keepers']]], ['your own row without its colour', views, [390, true], [[css, ':is(tr, li):is([class~="bg-sky-50"], [class~="bg-sky-100"]) { background: var(--ob-on)', ':is(tr, li):is(.nope) { background: var(--ob-on)']], [['league', 'ros']]]];
  quiet = true; let caught = 0; const run = async ([name, fn, args, swap, tabs]) => { fails = []; await fn(...args, { swap, tabs }); if (fails.length) caught++; console.log(`${fails.length ? 'caught' : 'MISSED'}  ${name}: ${fails.slice(0, 2).join(' | ')}`); };
  const [h, k] = HALF ? HALF.split('/').map(Number) : [1, 1], mine = B.filter((_, i) => i % k === h - 1); for (const b of mine) await run(b); console.log(`${caught} of ${mine.length} breaks caught`); await browser.close(); srv.close(); process.exit(caught === mine.length ? 0 : 1);
}
for (const [p, w, d] of [['390d', 390, true], ['390l', 390, false], ['360d', 360, true], ['1280d', 1280, true], ['1280l', 1280, false]]) if (!PART || PART === p) await views(w, d);
if (!PART || PART === 'S') await theSwitch();
console.log(`${pass} passed, ${fails.length} failed`); await browser.close(); srv.close(); process.exit(fails.length ? 1 : 0);
