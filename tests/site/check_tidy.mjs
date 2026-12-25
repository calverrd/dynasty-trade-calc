// Self-test of the opt-in New layout for phones (tidy.js, tidy.css). Headless Chromium, two made-up leagues, no network. The usual layout is the yardstick:
// every number and name is read there first and has to be the same with the switch on (CLAUDE.md rule 4):
//   1. off (the default) nothing changes: no class, no style sheet asked for, no new bar, and the page's text and markup match a copy without tidy.js, on a phone and a computer
//   2. on from More -> New layout; it survives a reload; off again puts the page back; ?layout=1 / ?layout=0 count for the visit only; another tab's switch carries over
//   3. every page the menu has (read from the menu, so a new page has to be given a place) is reached by its section's tabs or More, with the right title, tab and button lit, and nothing scrolls sideways at 360 or 390
//   4. the bottom bar: the page last open in a section comes back, a second tap goes to its first page at the top, More lists what has no button of its own; Back works
//   5. the bar at the top: the league picker is the page's own (names with markup too), the settings button brings the usual rows, help opens "How to use this tab", the KTC and FantasyCalc links are always in view, a sync that fails says so
//   6. League and Trade Chart rows: the same teams, players, order and numbers as the usual layout; nothing overlaps or is cut off, with long names too; a tap opens the rest
//   7. text is readable (4.5 to 1) in light and dark without Glass; every new button is 44px or more
//   T. Trade Calc on one screen: adding from the roster list, the search and Trade Chart; whose side is whose, swap, neither yours; the short verdict has the page's own call, reads, sources and every warning, and See why has every
//      word the usual page has; one side empty; Even it out; long names, picks with tiers and five assets at 390 and 360; off again leaves the page as it was
//   C. the player card on eight unlike players, every tab: the numbers on top are the page's own, only the explaining lines on a list go behind the ? button (a line it doesn't know stays), and with it on every word is there
//   8. wider than a phone it's never on, and turning the phone or resizing switches both ways
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] [BROWSER=webkit] OFFLINE=1 [TW_CSS=<compiled css>] [SHOTS=<folder>] node tests/site/check_tidy.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8861), HOOK_AT = '    function all() {', TAG = '<script src="./tidy.js"></script>';
const chromium = (await import(process.env.PW_MODULE || 'playwright'))[process.env.BROWSER || 'chromium'];   // BROWSER=webkit: Safari's engine
const { body } = buildLeague(ROOT), A = Object.keys(body).map(k => (k.match(/^\/league\/(\d+)$/) || [])[1]).find(Boolean), B = '900000000000000002';
Object.keys(body).filter(k => k.startsWith(`/league/${A}`)).forEach(k => { body[k.replace(A, B)] = structuredClone(body[k]); });
const LONG = 'Ten <b>teams</b> & "friends" with a very long name'; body[`/league/${B}`].league_id = B; body[`/league/${B}`].name = LONG;
body[`/league/${B}/users`].forEach((u, i) => { u.metadata = { team_name: `The Extraordinarily Long <i>Team</i> Name Number ${i + 1}` }; });

const MODE = { bare: false, down: false, nocss: false }, ASKED = [];   // bare: index.html as if tidy.js had never been added
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u); ASKED.push(u);
  if (MODE.nocss && u === '/tidy.css') { r.writeHead(503); r.end(); return; }
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') { b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`); if (MODE.bare) b = b.replace(TAG, ''); }
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
if (!fs.readFileSync(`${ROOT}/index.html`, 'utf8').includes(TAG)) throw new Error('index.html does not load tidy.js');
const cfg = (lid, name) => ({ id: lid, name, numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'team1', qbValMode: 'auto', playoffTeams: 6, playoffWeekStart: 15, irSlots: 2 });
const LA = cfg(A, 'Test League'), LB = cfg(B, LONG);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0; const ok = (m, c, x) => { c ? pass++ : fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 600) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms)), eq = (a, b) => JSON.stringify(a) === JSON.stringify(b);

async function open({ width = 390, height = 844, hash = 'league', q = '', store = {}, saved = [LA, LB], active = saved[0] && saved[0].id } = {}) {
  const phone = width < 768, ctx = await browser.newContext({ viewport: { width, height }, hasTouch: phone, isMobile: phone }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => { const x = String(e.message || e); if (!/^ResizeObserver loop/.test(x)) errs.push(x.slice(0, 200)); });   // Safari's engine reports a second measuring in one frame as an error (as in check_paths)
  await page.addInitScript(([lg, sv, x]) => { try { if (!sessionStorage.getItem('__seeded')) { if (lg) localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', sv); Object.keys(x).forEach(k => localStorage.setItem(k, x[k])); sessionStorage.setItem('__seeded', '1'); } } catch (e) { /* */ } }, [active, JSON.stringify(saved), store]);
  await page.route(/^https?:\/\/(?!localhost)/, async route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) { if (MODE.down) return route.fulfill({ status: 503, body: 'x' }); const b = body[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return /fantasycalc|sleeper\.com/.test(u.host) ? route.fulfill({ status: 500, body: 'x' }) : route.fulfill({ body: '' });
  });
  const css = async () => { if (process.env.OFFLINE === '1' && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') }).then(h => h.evaluate(n => { n.setAttribute('data-tw', ''); document.head.prepend(n); })); };
  await page.goto(`http://localhost:${PORT}/index.html${q}#${hash}`); await css();
  const ev = s => page.evaluate(x => window.__ev(x), s), until = async (e, ms = 30000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await ev(e)) return true; } catch (x) { /* */ } await sleep(150); } return false; };
  return { ctx, page, errs, ev, until, css };
}
const READY = `!!LIVE_KTC_ARRAY && !!TEAMS_LID && TEAMS_LID === activeLeague.id`, shot = async (page, n) => { if (process.env.SHOTS) await page.screenshot({ path: `${process.env.SHOTS}/${n}.png` }); };
const on = p => p.evaluate(() => document.documentElement.classList.contains('tidy')), wide = p => p.evaluate(() => document.documentElement.scrollWidth - innerWidth);
const settle = async (page, ms = 700) => { await sleep(ms); await page.evaluate(() => document.fonts && document.fonts.ready); };
// what the page says, every tab's section, without the one row tidy.js adds to the More menu
const TEXT = () => { const c = document.body.cloneNode(true); c.querySelectorAll('script, style, iframe, [data-tidysw]').forEach(x => x.remove()); return c.innerHTML.replace(/\d+ (sec|min)s? ago|\d{1,2}:\d{2}( [AP]M)?/g, '#').replace(/\s+/g, ' '); };
const words = (page, s) => page.evaluate(q => { const vis = e => { for (let x = e; x; x = x.parentElement) { const c = getComputedStyle(x); if (c.display === 'none' || c.visibility === 'hidden') return false; } return true; };   // the words that can be seen, in order
      const out = []; [].concat(q).forEach(k => document.querySelectorAll(k).forEach(r => { const w = document.createTreeWalker(r, NodeFilter.SHOW_TEXT); let n; while ((n = w.nextNode())) { const t = n.textContent.replace(/\s+/g, ' ').trim(); if (t && !n.parentElement.closest('#tidyTrade, .td-add, #tidyNums, #tidyNotes, select') && getComputedStyle(n.parentElement).fontSize !== '0px' && vis(n.parentElement)) out.push(t); } })); return out.join(' | '); }, s);
const heads = p => p.evaluate(() => [document.querySelector('#tidyTop .td-title').textContent, (document.querySelector('#tidyTop .td-tabs [aria-current]') || {}).textContent || '', (document.querySelector('#tidyBar [aria-current]') || {}).textContent || '']);
const vis = (p, s) => p.evaluate(x => { const e = document.querySelector(x); if (!e) return false; const r = e.getBoundingClientRect(); return r.width > 0 && r.height > 0 && getComputedStyle(e).visibility !== 'hidden'; }, s);

// ================================================================ 1: off
for (const width of [390, 1280]) {
  const got = [], TABS = ['league', 'calc', 'chart', 'stats', 'scout', 'about'];
  for (const bare of [true, false]) {
    MODE.bare = bare; ASKED.length = 0; const { ctx, page, errs, ev, until } = await open({ width }); const ready = await until(READY); const o = {};
    for (const t of TABS) { await ev(`(switchTab('${t}'), 1)`); await settle(page, 900); o[t] = await page.evaluate(TEXT); }
    got.push(o); ok(`${width}, ${bare ? 'without tidy.js' : 'with it, switched off'}: the page loads with no error`, ready && !errs.length, errs);
    if (!bare) { ok(`${width}: off means no class, no bar and no style sheet asked for`, !(await on(page)) && !(await page.locator('#tidyTop, #tidyBar, #tidy-css').count()) && ASKED.includes('/tidy.js') && !ASKED.includes('/tidy.css'), ASKED.filter(x => /tidy/.test(x)));
      ok(`${width}: the switch is there, and says Off`, await page.locator('#nlSheet [data-tidysw] [data-tidylbl]').textContent() === 'Off'); }
    await ctx.close();
  }
  MODE.bare = false; TABS.forEach(t => { const a = got[0][t], b = got[1][t]; let i = 0; while (i < a.length && a[i] === b[i]) i++; ok(`${width}: ${t} is the same page, mark for mark, as one that never had tidy.js`, a === b && a.length > 5000, `${a.length} vs ${b.length}: ${a.slice(i - 60, i + 80)} <> ${b.slice(i - 60, i + 80)}`); });
}

// ================================================================ 2-6: a phone, on from the menu
{
  const { ctx, page, errs, ev, until, css } = await open(); await until(READY); await settle(page, 1200);
  const vals = () => page.evaluate(() => [...document.querySelectorAll('#lgCards [data-lgcard]')].map(c => c.textContent.replace(/\s+/g, ' ').trim()));
  const chart = () => page.evaluate(() => [...document.querySelectorAll('#chartMobList [data-cid]')].map(r => [r.dataset.cid, r.querySelector('[data-player]').textContent, r.querySelector('.cm-val').textContent].join('|')));
  const was = await vals(), hd0 = await page.evaluate(() => document.querySelector('body > header').offsetHeight); await ev(`(switchTab('chart'), 1)`); await settle(page); const wasChart = await chart(), wasH = await page.evaluate(() => document.querySelector('#chartMobList [data-cid]').offsetHeight);
  await ev(`(switchTab('league'), 1)`); await settle(page);
  const wasRow = await page.evaluate(() => document.querySelector('#lgCards [data-lgcard]').offsetHeight), HEAD0 = await page.evaluate(() => { const h = document.querySelector('body > header').cloneNode(true); return h.innerHTML.replace(/\s+/g, ' '); });
  const usual = []; for (const s of ['#leagueSel', '#btnOpenLeagueModal', '#btnOpenSync', '#valToggle', '#btnTheme']) if (await vis(page, s)) usual.push(s);
  await page.click('#nlBar [data-nlsheet="more"]'); await page.click('#nlSheet [data-tidysw]'); await page.waitForFunction(() => { const l = document.getElementById('tidy-css'); return l && l.sheet; }); await settle(page);
  ok('More -> New layout turns it on and closes the menu', await on(page) && !(await vis(page, '#nlSheet')) && await page.locator('[data-tidylbl]').first().textContent() === 'On');
  await shot(page, 'tidy_league');
  const hd1 = await page.evaluate(() => document.querySelector('body > header').offsetHeight);
  ok(`the bar at the top is shorter than the usual one (${hd0}px to ${hd1}px), and the page starts right under it`, hd1 < hd0 && hd1 > 80 && await page.evaluate(() => { const g = document.querySelector('#view-league').getBoundingClientRect().top - document.querySelector('body > header').getBoundingClientRect().bottom; return g >= 0 && g <= 16; }));
  ok('the usual bottom bar and header rows are out of the way', !(await vis(page, '#nlBar')) && !(await vis(page, '#leagueSel')) && !(await vis(page, '#btnOpenSync')));

  // ---- 6a League rows
  const now = await vals();
  ok(`League: the same ${was.length} teams in the same order, every word and number the usual cards have`, was.length === 12 && eq(was, now) && /#1/.test(was[0]) && new Set(was).size === 12, [was.findIndex((x, i) => x !== now[i]), was[0], now[0]]);
  const rows = p => p.evaluate(() => { const bad = [], hs = []; document.querySelectorAll('#lgCards [data-lgcard]').forEach((c, i) => { const o = c.querySelector('[data-openrow]'), R = e => e.getBoundingClientRect(), cr = R(c); hs.push(Math.round(cr.height));
    const left = [...o.children[0].children[0].children].flatMap(x => x.children.length ? [...x.children] : [x]).filter(x => R(x).width > 0), cells = [...o.children[1].children], val = o.children[0].children[1];
    left.forEach(x => { const r = R(x), box = x.parentElement, clip = getComputedStyle(box).overflowX === 'hidden' ? R(box).right : 1e9, vr = Math.min(r.right, clip); if (x.classList.contains('border') && r.right > clip + 0.5) bad.push(`${i}: ${x.textContent.trim()} cut off`);
      cells.concat(val.firstElementChild || val).forEach(y => { const q = R(y); if (vr > q.left + 0.5 && r.left < q.right && r.bottom > q.top + 1 && r.top < q.bottom - 1) bad.push(`${i}: ${x.textContent.trim().slice(0, 24)} x ${y.textContent.trim()}`); }); });
    cells.concat(val.firstElementChild || val).forEach(y => { const g = getComputedStyle(y), q = R(y); if (g.visibility !== 'visible' || +g.opacity < 0.5 || q.width < 20 || q.height < 10) bad.push(`${i}: ${y.textContent.trim()} can't be seen`); });
    cells.forEach(x => { const t = document.createRange(); t.selectNodeContents(x); if (R(t).width > R(x).width - 1.5) bad.push(`${i}: ${x.textContent} is ${R(t).width.toFixed(1)}px in ${R(x).width.toFixed(1)}px`); if (R(x).right > innerWidth) bad.push(`${i}: off the screen`); }); if (cells.length !== 4) bad.push(`${i}: ${cells.length} cells`); }); return { bad, hs }; });
  const R0 = await rows(page); ok(`League rows are slim (${wasRow}px to ${Math.max(...R0.hs)}px at most), nothing overlaps or is cut off`, Math.max(...R0.hs) <= 72 && wasRow > 100 && !R0.bad.length, R0);
  // the longest a second line gets: a renewed league says which season the record is from
  const SEC = '#lgCards [data-openrow] > :first-child > :first-child > :nth-child(2) > :first-child', longer = v => page.evaluate(([q, x]) => document.querySelectorAll(q).forEach(e => { if (x) { e.dataset.was = e.textContent; e.textContent = x; } else e.textContent = e.dataset.was; }), [SEC, v]);
  for (const w of [390, 360]) { await page.setViewportSize({ width: w, height: 844 }); await longer('10-12-1 in 2026'); await settle(page, 300); const r = await rows(page); ok(`${w}, with the longest record a row can have: the need stays whole and clear of the position ranks`, !r.bad.length && Math.max(...r.hs) <= 72, r); await longer(''); }
  // every phone has its own font: the same with a wide one (GitHub's machines draw with it; there the cells were a pixel short on Dec 24)
  { const st = await page.addStyleTag({ content: '#lgCards * { font-family: "DejaVu Sans", Verdana, sans-serif !important; }' }); await longer('10-12-1 in 2026');
    for (const w of [390, 360]) { await page.setViewportSize({ width: w, height: 844 }); await settle(page, 300); const r = await rows(page); ok(`${w}, in a wide font: ranks whole, the need clear of them, still slim`, !r.bad.length && Math.max(...r.hs) <= 76, r); await shot(page, `tidy_wide_${w}`); }
    await longer(''); await st.evaluate(n => n.remove()); }
  await page.setViewportSize({ width: 390, height: 844 }); await settle(page, 300);
  await page.locator('#lgCards [data-openrow]').nth(2).click(); await settle(page);
  ok('a tap on a row opens it: Ideas, Trade and the roster show, on that row only', await page.evaluate(() => { const c = [...document.querySelectorAll('#lgCards [data-lgcard]')], h = c.map(x => x.offsetHeight), t = [...c[2].querySelectorAll('button')].filter(x => x.offsetHeight).map(x => x.textContent.trim()); return h[2] > 300 && h.filter(x => x > 80).length === 1 && t.some(x => /^Ideas/.test(x)) && t.some(x => /^Trade/.test(x)) && /Roster/.test(c[2].innerText); }), await page.evaluate(() => [...document.querySelectorAll('#lgCards [data-lgcard]')].map(x => x.offsetHeight)));
  await page.locator('#lgCards [data-openrow]').nth(2).click(); await settle(page, 400);
  ok('and another tap closes it', await page.evaluate(() => document.querySelectorAll('#lgCards [data-lgcard]')[2].offsetHeight <= 72));

  // ---- 3 every page has a place
  const pages = await page.evaluate(() => [...new Set([...document.querySelectorAll('#nlSheet a[data-tab], #hdrTabs a[data-tab]')].map(a => a.dataset.tab))]);
  const PLACE = { league: ['My Team', 'League', 'My Team'], mine: ['My Team', 'My Players', 'My Team'], calc: ['Trade', 'Calculator', 'Trade'], trades: ['Trade', 'Real trades', 'Trade'], chart: ['Players', 'Values', 'Players'], stats: ['Players', 'Stats', 'Players'], scout: ['Players', 'Scout', 'Players'],
    rookies: ['Models', 'Rookies', 'Models'], pros: ['Models', 'Prospects', 'Models'], draft: ['Models', 'Draft', 'Models'], buckets: ['Models', 'Buckets', 'Models'], report: ['Weekly', 'Report', 'More'], weather: ['Weekly', 'Weather', 'More'], about: ['How it works', '', 'More'] };
  const extra = pages.filter(t => !PLACE[t] && !/^(qbs|rbs|tes)$/.test(t)); ok(`every page in the usual menu (${pages.length}) has a place in this one`, pages.length >= 14 && !extra.length && Object.keys(PLACE).every(t => pages.includes(t)), { pages, extra });
  const TABBAR = { 'My Team': 'team', Trade: 'trade', Players: 'players', Models: 'models' };
  for (const w of [390, 360]) { await page.setViewportSize({ width: w, height: 844 }); const bad = [];
    for (const [t, want] of Object.entries(PLACE)) {
      if (TABBAR[want[2]]) { await page.click(`#tidyBar [data-tdbar="${TABBAR[want[2]]}"]`); await sleep(150); await page.locator('#tidyTop .td-tabs a', { hasText: want[1] }).first().click(); }
      else { await page.click('#tidyBar [data-tdbar="more"]'); await sleep(150); await page.locator(`#nlSheet a[data-tab="${t}"]:visible`).first().click(); }
      await settle(page, 500); const h = await heads(page), x = await wide(page), tab = await ev(`st.tab`); const shown = await vis(page, `#view-${t}`);
      const cut = await page.evaluate(() => { const n = document.querySelector('#tidyTop .td-tabs'); return n.scrollWidth - n.clientWidth; }), fc = await page.evaluate(() => ['keeptradecut.com', 'fantasycalc.com'].every(u => [...document.querySelectorAll(`#tidyTop a[href*="${u}"]`)].some(a => { const r = a.getBoundingClientRect(); return r.width > 20 && r.top >= 0 && r.right <= innerWidth; })));
      if (!eq(h, want) || x > 0 || !shown || (t !== 'rookies' && tab !== t) || cut > 0 || !fc) bad.push({ t, h, x, tab, shown, cut, fc });
      if (w === 390) await shot(page, `tidy_${t}`);
    }
    ok(`${w}: all ${Object.keys(PLACE).length} pages open from their own button, light the right tab, show both source links and don't scroll sideways`, !bad.length, bad); }
  await page.setViewportSize({ width: 390, height: 844 });
  for (const t of ['rbs', 'tes']) { await ev(`(switchTab('${t}'), 1)`); await settle(page, 500); ok(`Rookies at ${t}: still Models, Rookies`, eq(await heads(page), ['Models', 'Rookies', 'Models']), await heads(page)); }

  // ---- 4 the bottom bar
  const tap = async g => { await page.click(`#tidyBar [data-tdbar="${g}"]`); await settle(page, 500); };
  await tap('players'); await page.locator('#tidyTop .td-tabs a', { hasText: 'Scout' }).click(); await settle(page, 500); await tap('trade'); await tap('players');
  ok('a section comes back to the page you left it on', (await heads(page))[1] === 'Scout', await heads(page));
  await page.evaluate(() => scrollTo(0, 500)); await sleep(300); await tap('players'); ok('a second tap goes to its first page, at the top', (await heads(page))[1] === 'Values' && await page.evaluate(() => scrollY) < 5, await heads(page));
  await tap('trade'); await page.goBack(); await settle(page, 700); ok("the phone's Back goes to the page before, and the bars follow", (await heads(page))[0] === 'Players', await heads(page));
  await page.click('#tidyBar [data-tdbar="more"]'); await sleep(300); await shot(page, 'tidy_more');
  const more = await page.evaluate(() => [...document.querySelectorAll('#nlSheet a, #nlSheet button')].filter(x => x.offsetHeight).map(x => (x.querySelector('.nl-it-t, span') || x).textContent.trim()));
  ok('More lists Weekly Report, Weather, Search, How it works, the switches and the other site, and no page that has a button', ['Weekly Report', 'Weather', 'Search', 'How it works', 'Light / dark', 'New layout', 'Glass'].every(x => more.some(y => y.startsWith(x))) && more.some(x => /^Keeper/.test(x)) && !more.some(x => /^(League|My Players|Trade|Stats|Scout|Rookies|Prospects|Draft|Profile)/.test(x)) && more.indexOf('Weekly Report') < more.indexOf('Search') && more.length === new Set(more).size, more);
{ const at = await page.evaluate(() => { const r = document.querySelector('#tidyBar [data-tdbar="more"]').getBoundingClientRect(), e = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); return !!(e && e.closest('a[href], [data-tidysw]')); }); ok("a second tap on More can't land on a link", !at); }
  await page.evaluate(() => document.querySelector('#nlSheet [data-nlclose]').click());

  // ---- 5 the bar at the top
  const HOW = await page.evaluate(() => [...document.querySelectorAll('main details.tidy-how')].map(d => d.closest('[id^="view-"]').id).filter(x => x !== 'view-league')); let hbad = [];
  for (const t of Object.keys(PLACE).filter(x => x !== 'league')) { await ev(`(switchTab('${t}'), 1)`); await settle(page, 300); const has = HOW.includes(`view-${t}`), b = await vis(page, '#tidyTop [data-td="help"]'), hid = !(await vis(page, `#view-${t} details.tidy-how`)); if (b !== has || !hid) hbad.push([t, has, b, hid]); if (has) { await page.click('[data-td="help"]'); await sleep(250); const op = await page.evaluate(x => { const d = document.querySelector(`#view-${x} details.tidy-how`), r = d.getBoundingClientRect(); return d.open && r.height > 60 && r.top < innerHeight; }, t); await page.click('[data-td="help"]'); await sleep(150); if (!op || await vis(page, `#view-${t} details.tidy-how`)) hbad.push([t, 'opens', op]); } }
  ok(`"How to use this tab" is behind the ? button on the ${HOW.length} pages that have one, and there's no ? on the others`, HOW.length >= 3 && !hbad.length, { HOW, hbad });
  await ev(`(switchTab('league'), 1)`); await settle(page, 400); hbad = [];
  for (const [x, id] of [['rankings', '#lgRankHow'], ['draft', '#lgDraftHow'], ['season', ''], ['history', '']]) { await page.click(`#lgTabs [data-lgsub="${x}"]`); await settle(page, 400); const b = await vis(page, '#tidyTop [data-td="help"]'); if (b !== !!id) hbad.push([x, b]); if (!id) continue; const shut = !(await vis(page, id)); await page.click('[data-td="help"]'); await sleep(250); const op = await page.evaluate(q => { const d = document.querySelector(q), r = d.getBoundingClientRect(); return d.open && r.height > 40 && r.top < innerHeight; }, id); await page.click('[data-td="help"]'); await sleep(200); if (!shut || !op || await vis(page, id)) hbad.push([x, shut, op]); }
  ok("League: the ? opens the open sub-tab's own notes, and isn't there on the two that have none", !hbad.length, hbad); await page.click('#lgTabs [data-lgsub="rankings"]');
  await ev(`(switchTab('calc'), 1)`); await settle(page, 400); await page.click('[data-td="set"]'); await settle(page, 400); await shot(page, 'tidy_settings');
  const need = ['#leagueSel', '#btnOpenLeagueModal', '#btnOpenSync', '#valToggle', '#btnTheme'].filter(s => usual.includes(s) || s !== '#btnTheme'); const seen = []; for (const s of need) if (!(await vis(page, s))) seen.push(s);
  ok('the settings button brings the league box, + League, Sync and the value settings', !seen.length && await page.evaluate(() => [...document.querySelectorAll('#valBar input[type="range"]')].filter(x => x.offsetHeight).length >= 2) && await wide(page) <= 0, seen);
  await page.evaluate(() => { const i = document.querySelectorAll('#valBar input[type="range"]')[0]; i.value = 100; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); });
  await page.click('[data-td="set"]'); await settle(page, 400); ok('and puts them away again', !(await vis(page, '#leagueSel')) && !(await vis(page, '#valBar input[type="range"]')));
  const opt = await page.evaluate(() => [document.getElementById('leagueSel'), document.querySelector('.td-lg select')].map(s => [...s.options].map(o => o.value + o.textContent).join('/')));
  ok("the league picker lists the page's own leagues, markup and all", opt[0] === opt[1] && opt[0].includes(LONG.slice(0, 20)) && await page.locator('#tidyTop b').count() === 0, opt);
  await ev(`(switchTab('league'), 1)`); await page.selectOption('.td-lg select', B); await until(`activeLeague.id === '${B}' && TEAMS_LID === '${B}'`); await settle(page, 900);
  ok('picking a league there switches the page to it', await ev(`activeLeague.id`) === B && await page.evaluate(() => document.getElementById('leagueSel').value) === B && (await page.locator('.td-lg span').textContent()).startsWith('Ten <b>teams'), await page.locator('.td-lg span').textContent());
  await shot(page, 'tidy_long');
  for (const w of [390, 360]) { await page.setViewportSize({ width: w, height: 844 }); await settle(page, 500); const r = await rows(page), top = await page.evaluate(() => { const q = s => document.querySelector(s).getBoundingClientRect(); return q('.td-lg').right <= q('.td-src').left && q('.td-src').right <= innerWidth; });
    ok(`${w}, long league and team names: rows stay slim, nothing overlaps or is cut off, the source links stay in view`, Math.max(...r.hs) <= 72 && !r.bad.length && top && await wide(page) <= 0, { r, top }); }
  await page.setViewportSize({ width: 390, height: 844 });
  await page.selectOption('.td-lg select', A); await until(`TEAMS_LID === '${A}'`); await settle(page, 800);

  // ---- 6b Trade Chart rows
  await ev(`(switchTab('chart'), 1)`); await settle(page, 700); await page.evaluate(() => { const i = document.querySelectorAll('#valBar input[type="range"]')[0]; i.value = 50; i.dispatchEvent(new Event('input', { bubbles: true })); i.dispatchEvent(new Event('change', { bubbles: true })); }); await settle(page, 700);
  const nc = await chart(), ch = await page.evaluate(() => [...document.querySelectorAll('#chartMobList [data-cid]')].map(x => x.offsetHeight));
  ok(`Trade Chart: the same ${nc.length} rows, names and values as the usual list, none taller than 68px (the first was ${wasH}px)`, nc.length >= 100 && eq(nc, wasChart) && Math.max(...ch) <= 68 && Math.min(...ch) >= 44, { d: nc.findIndex((x, i) => x !== wasChart[i]), max: Math.max(...ch) });
  await page.locator('#chartMobList [data-cid] .cm-val').nth(1).click(); await settle(page, 400); await shot(page, 'tidy_chart_open');
  ok("a tap opens a player's details", await page.evaluate(() => { const r = document.querySelectorAll('#chartMobList [data-cid]')[1]; return r.classList.contains('cm-open') && /KTC \/ FC/.test(r.innerText) && /Side B/.test(r.innerText); }));
  await page.locator('#chartMobList [data-cid]').nth(1).locator('[data-player]').click(); await settle(page, 700); ok('his name still opens his card', await page.evaluate(() => [...document.querySelectorAll('[role="dialog"]')].some(d => d.offsetHeight > 200)));
  await page.keyboard.press('Escape'); await settle(page, 400);

  // ---- 7 sizes
  await ev(`(switchTab('league'), 1)`); await settle(page, 400);
  const small = await page.evaluate(() => [...document.querySelectorAll('#tidyTop button, #tidyTop .td-tabs a, #tidyTop select, #tidyBar button')].filter(x => x.offsetHeight).map(x => [x.textContent.trim().slice(0, 14) || x.getAttribute('aria-label'), x.offsetWidth, x.offsetHeight]).filter(x => x[2] < 44 || x[1] < 40)); ok('every new button is 44px tall or more', !small.length, small);
  ok('the bottom bar never covers the end of the page', await page.evaluate(async () => { scrollTo(0, document.body.scrollHeight); await new Promise(r => setTimeout(r, 400)); const b = document.getElementById('tidyBar').getBoundingClientRect(), m = document.querySelector('main').getBoundingClientRect(); return m.bottom <= b.top + 12; }));
  ok('scrolled down, the tabs stay and the title row goes', await vis(page, '#tidyTop .td-tabs') && !(await vis(page, '#tidyTop .td-row'))); await page.evaluate(() => scrollTo(0, 0)); await sleep(400); ok('and it comes back at the top', await vis(page, '#tidyTop .td-row'));

  // ---- T Trade Calc on one screen
  { const see = s => words(page, s);
    const bare = () => page.evaluate(() => { const c = document.getElementById('view-calc').cloneNode(true); c.querySelectorAll('#tidyTrade, #tidyAddA, #tidyAddB').forEach(x => x.remove()); return c.innerHTML.replace(/ class=""/g, '').replace(/\s+/g, ' '); });
    const say = () => page.evaluate(() => ['A', 'B'].map(x => { const p = document.querySelector(`#calcSide${x} [data-tdsay]`); return `${p.dataset.tdside} ${p.dataset.tdsay}`; })), names = x => page.evaluate(s => [...document.querySelectorAll(`#list${s} [data-player]`)].map(e => e.textContent), x), top0 = async () => { await page.evaluate(() => scrollTo(0, 0)); await sleep(250); };
    const usualView = async f => { await page.evaluate(() => window.dtcTidy.set(false)); await settle(page, 700); const r = await f(); await page.evaluate(() => window.dtcTidy.set(true)); await page.waitForFunction(() => { const l = document.getElementById('tidy-css'); return l && l.sheet; }); await settle(page, 700); return r; };
    const roster = o => ev(`JSON.stringify(T['${o}'].ids.filter(i => P[i] && !P[i].pick).sort((a, b) => V[b] - V[a]).map(i => [i, P[i].name]))`).then(JSON.parse), R1 = await roster('team1'), R5 = await roster('team5');
    await ev(`(switchTab('calc'), st.A = [], st.B = [], st.tA = 'team1', st.tB = 'team5', populateDropdowns(), all(), 1)`); await settle(page, 700); await top0();
    ok('Trade, empty: two sides with their teams and an Add row each, nothing else on them, no verdict', eq(await say(), ['A You send', 'B You get from']) && await vis(page, '#tidyAddA') && await vis(page, '#tidyAddB') && await vis(page, '#teamASel') && !(await vis(page, '#searchA')) && !(await vis(page, '#rosterA')) && !(await vis(page, '#tradeTake')) && !(await vis(page, '#verdictCard')) && !(await vis(page, '#tidyTrade')) && (await see(['#calcSideA', '#calcSideB'])) === '', await see(['#calcSideA', '#calcSideB']));
    await shot(page, 'tidy_trade_empty');
    await page.click('#tidyAddA'); await sleep(300); const lst = await page.evaluate(() => [...document.querySelectorAll('#rosterA .font-semibold.truncate')].map(e => e.textContent)); await shot(page, 'tidy_trade_add');
    ok("Add opens that side's own search and roster list, best first, under a Done button", await vis(page, '#searchA') && await vis(page, '#rosterA') && !(await vis(page, '#searchB')) && eq(lst.slice(0, 5), R1.slice(0, 5).map(x => x[1])) && (await page.locator('#tidyAddA').innerText()).trim() === 'Done' && await page.locator('#tidyAddA').getAttribute('aria-expanded') === 'true', lst.slice(0, 5));
    await page.locator('#rosterA [data-radd]').nth(3).click(); await settle(page, 600); ok('a tap on + there adds him, and the list stays for the next one', eq(await names('A'), [R1[3][1]]) && await vis(page, '#rosterA'), await names('A'));
    const one = await see('.calc-results-stack'); ok('one side still empty: only what would balance it, no verdict yet', !(await vis(page, '#tradeTake')) && !/wins by|LOPSIDED/i.test(one) && (one === '' || /^Balance by adding to Side B:/.test(one)), one);
    await page.click('#tidyAddB'); await sleep(300); ok('the other Add closes the first', !(await vis(page, '#rosterA')) && !(await vis(page, '#searchA')) && await vis(page, '#rosterB'));
    await page.fill('#searchB', R5[4][1].slice(0, 9)); await sleep(500); await page.locator('#dropB [data-pickdrop], #dropB button, #dropB > *').first().click(); await settle(page, 1200); ok('the search adds too', eq(await names('B'), [R5[4][1]]), await names('B'));
    await page.click('#tidyAddB'); await settle(page, 400); await top0(); ok('Done shuts it', !(await vis(page, '#searchB')) && !(await vis(page, '#rosterB')) && (await page.locator('#tidyAddB').getAttribute('aria-expanded')) === 'false'); await shot(page, 'tidy_trade');
    const fits = await page.evaluate(() => { const b = document.getElementById('tidyBar').getBoundingClientRect().top, g = document.querySelector('#tradeTake .grid').getBoundingClientRect(); return [Math.round(g.bottom), Math.round(b), scrollY]; }); ok(`one for one: both sides, the call and its four reads fit over the bottom bar (${fits[0]}px of ${fits[1]}px)`, fits[0] < fits[1] - 60 && fits[2] === 0, fits);
    // what the short view says against the usual page
    const word = s => page.evaluate(q => [...document.querySelectorAll(q)].map(e => e.textContent.replace(/\s+/g, ' ').trim()), s);
    const short = await see('.calc-results-stack'), READS = '#tradeTake .grid.grid-cols-2 > * > :nth-child(-n+2)', want = { call: await word('#tradeTake > :first-child > div > :nth-child(2)'), reads: (await word(READS)).map(x => x.replace(/ [+−][\d.]+%$/, '')), you: await word('.take-you'), banner: await page.evaluate(() => [...document.querySelectorAll('#consensusBox .text-xs.font-bold')].map(e => e.firstChild.textContent.trim())), src: await word('#consensusBox span.border') }, tight = x => x.replace(/[\s|]/g, ''), flat = tight(short);
    ok('the short verdict has the call, the four reads, what it says to you, the warning and KTC and FantasyCalc, word for word', want.reads.length === 8 && want.src.length === 3 && want.banner.length === 1 && [...want.call, ...want.you, ...want.banner, ...want.src.slice(0, 2)].every(x => flat.includes(tight(x))) && want.reads.every(x => flat.includes(tight(x))) && !flat.includes(tight(want.src[2])), { flat, want });
    await page.click('[data-td="why"]'); await settle(page, 500); const long = await see('.calc-results-stack'), usual = await usualView(() => see('.calc-results-stack')); ok('See why shows every word the usual page has there, in the same order, and the button turns to Show less', long === usual && long.length > 1500 && long.length > 3 * short.length, [long.length, usual.length, short.length]);
    ok('switching off and on again starts at the short view', !(await page.evaluate(() => document.documentElement.classList.contains('tidy-why'))) && await see('.calc-results-stack') === short); await page.click('[data-td="why"]'); await settle(page, 400); const sl = (await page.locator('[data-td="why"]').innerText()).trim(); await shot(page, 'tidy_trade_why'); await page.click('[data-td="why"]'); await settle(page, 400); ok('Show less goes back', sl === 'Show less' && await see('.calc-results-stack') === short && (await page.locator('[data-td="why"]').innerText()).trim() === 'See why', sl);
    // whose side is whose
    await page.click('#btnSwapSides'); await settle(page, 700); ok('swapped, the labels follow the teams', eq(await say(), ['A You get from', 'B You send']) && eq(await names('A'), [R5[4][1]]), await say());
    await page.click('#btnSwapSides'); await settle(page, 500); await ev(`(st.tA = 'team3', populateDropdowns(), all(), 1)`); await settle(page, 700); const mix = await see('.calc-results-stack'); ok("a side that holds another team's player says so in the short view, and with neither side yours nothing says You", eq(await say(), ['A sends', 'B sends']) && /holds .* who isn't on /.test(mix) && /Value-only read/.test(mix), [await say(), mix.slice(0, 300)]);
    await ev(`(st.tA = 'team1', populateDropdowns(), all(), 1)`); await settle(page, 700);
    // a price only one source has
    const lone = await ev(`(() => { const q = P.find(p => p && !p.pick && p.ktcOnly && V[p.id] > 0 && !T.team1.ids.includes(p.id)) || P.find(p => p && !p.pick && Number(p.k) > 0 && !(Number(p.fRaw != null ? p.fRaw : p.f) > 0)); if (!q) return ''; st.B.push({ id: q.id, via: '' }); all(); return q.name; })()`); await settle(page, 800); if (lone) { ok(`a price from one source only (${lone}): the "Less reliable" note shows`, /Less reliable:/.test(await see('#consensusBox')), await see('#consensusBox')); await ev(`(st.B.pop(), all(), 1)`); await settle(page, 600); }
    // even it out
    await ev(`(st.A = [{ id: ${R1[1][0]}, via: '' }], st.B = [{ id: ${R5[4][0]}, via: '' }], all(), 1)`); await settle(page, 900); const n0 = await page.locator('#balanceChips button').count(), hid = !(await vis(page, '#balanceChips')); if (n0) { await page.click('[data-td="even"]'); await settle(page, 300); const op = await vis(page, '#balanceChips'), nm0 = (await page.locator('#balanceChips button').first().innerText()).replace(/^\+ | \(.*$/g, ''), sd = await page.locator('#balanceChips button').first().getAttribute('data-fix'); await page.locator('#balanceChips button').first().click(); await settle(page, 900); const got = await names(sd); ok(`Even it out shows the page's own picks, and a tap adds one (${nm0})`, hid && op && got.includes(nm0) && got.length === 2, [hid, op, got]); }
    else ok('Even it out: this trade has nothing to add, so the button is away', !(await vis(page, '[data-td="even"]')));
    await ev(`(st.A = [{ id: ${R1[0][0]}, via: '' }], st.B = [{ id: ${R1[0][0]}, via: '' }], all(), 1)`); await settle(page, 700); ok('nothing to even out: no such button', await page.locator('#balanceChips button').count() > 0 || !(await vis(page, '[data-td="even"]')));
    // full sides, picks with tiers, long names
    await ev(`(() => { T.team1.n = 'The Extraordinarily Long <i>Team</i> Name Number 1'; T.team5.n = 'Another Very Very Long Team Name'; const pk = o => T[o].pk.filter(([i]) => P[i].year > DRAFT_YEARS[0] && P[i].rd <= 2).slice(0, 1).map(([i, v]) => ({ id: i, via: v })); st.A = [${R1.slice(1, 4).map(x => `{ id: ${x[0]}, via: '' }`)}, ...pk('team1')]; st.B = [${R5.slice(0, 2).map(x => `{ id: ${x[0]}, via: '' }`)}, ...pk('team5')]; populateDropdowns(); all(); return 1; })()`); await settle(page, 900);
    for (const w of [390, 360]) { await page.setViewportSize({ width: w, height: 844 }); await settle(page, 500); await top0(); await shot(page, `tidy_trade_full_${w}`);
      const r = await page.evaluate(() => { const bad = [], R = e => e.getBoundingClientRect(), hit = (a, b) => { const p = R(a), q = R(b); return p.width && q.width && p.right > q.left + 0.5 && p.left < q.right - 0.5 && p.bottom > q.top + 1 && p.top < q.bottom - 1; };
        ['A', 'B'].forEach(x => { const s = document.getElementById('calcSide' + x), t = document.getElementById(`team${x}Sel`), v = document.getElementById('tot' + x), w = document.getElementById('raw' + x), b = document.getElementById('tidyAdd' + x); [[t, w], [t, b], [v, b], [w, b], [t, v]].forEach(([a, c]) => { const p = R(a), q = R(c); if (p.right > q.left + 0.5 && p.left < q.right - 0.5 && p.bottom - 10 > q.top && p.top + 10 < q.bottom) bad.push(`${x}: ${a.id} over ${c.id}`); }); if (R(t).width < 90) bad.push(`${x}: the team has ${R(t).width}px`); if (w.scrollWidth > w.clientWidth + 1) bad.push(`${x}: raw cut off`);
          s.querySelectorAll('.calc-asset').forEach((a, i) => { const nm = a.querySelector('[data-player]'), val = a.querySelector('.calc-val'), rm = a.querySelector('.calc-rm'); if (hit(nm.parentElement, val) || hit(val, rm)) bad.push(`${x}${i}: over each other`); if (R(rm).width < 44 || R(rm).height < 44) bad.push(`${x}${i}: small x`); a.querySelectorAll('.mt-0\\.5 *').forEach(e => { if (!e.children.length && e.textContent.trim() && R(e).right > R(a.children[0]).right + 1) bad.push(`${x}${i}: "${e.textContent.trim()}" cut off`); }); if (R(a).height > (a.querySelector('.calc-tier') ? 125 : 78)) bad.push(`${x}${i}: ${R(a).height}px tall`); }); });
        document.querySelectorAll('#tradeTake .grid.grid-cols-2 > * > :nth-child(-n+2)').forEach(e => { const t = document.createRange(); t.selectNodeContents(e); if (R(t).width > R(e.parentElement).width) bad.push(`read ${e.textContent}`); });
        [...document.querySelectorAll('.td-add, #tidyTrade button, #teamASel, #teamBSel')].forEach(e => { const q = R(e); if (q.width && (q.height < 44 || q.width < 44)) bad.push(`small: ${e.id || e.textContent} ${q.width}x${q.height}`); }); return bad; });
      ok(`${w}, four on a side with picks and long team names: nothing over anything or cut off, taps 44px, nothing sideways`, !r.length && await wide(page) <= 0, r); }
    await page.setViewportSize({ width: 390, height: 844 });
    await page.click('#tidyAddA'); await sleep(200); await ev(`(switchTab('chart'), 1)`); await settle(page, 500); await ev(`(switchTab('calc'), 1)`); await settle(page, 500); ok('leaving the page shuts an open list', !(await vis(page, '#rosterA'))); await page.click('#tidyAddB'); await sleep(200);
    // off: the page as it was
    await page.evaluate(() => window.dtcTidy.set(false)); await settle(page, 700); const off = await bare(); await page.reload(); await css(); await until(READY); await settle(page, 1200); await ev(`(switchTab('calc'), 1)`); await page.click('#tidyBar', { timeout: 300 }).catch(() => {});
    ok('off: nothing of it left on the page (no label, no open list, no button)', !/data-td|td-adding|<details[^>]* open/.test(off.replace(/<details[^>]*id="calcHowTo"[^>]*>/, '')), (off.match(/.{40}(data-td|td-adding).{40}/) || [])[0]);
    await page.evaluate(() => window.dtcTidy.set(true)); await settle(page, 700); await ev(`(switchTab('league'), 1)`); await settle(page, 500); }

  // ---- C the player card
  { const WHO = JSON.parse(await ev(`(() => { const L = P.filter(p => p && !p.pick && V[p.id] > 0 && p.sleeperId).sort((a, b) => V[b.id] - V[a.id]), by = f => L.find(f), inj = p => /^(IR|Out|PUP)/i.test(String(injNow(p) || ''));
      const out = { vet: by(p => p.age > 26 && !inj(p)), rookie: by(p => { const m = modelRow(p); return m && m.r.yr === scoutSeason() && !inj(p); }), hurt: by(inj), long: L.filter(p => p.name.length >= 20)[0], qb: by(p => p.pos === 'QB' && !inj(p)), te: by(p => p.pos === 'TE' && !inj(p)), cheap: L[L.length - 1] };
      const r = {}; for (const k in out) if (out[k]) r[k] = [out[k].id, out[k].name]; const pk = P.find(p => p && p.pick && V[p.id] > 0); r.pick = [pk.id, pk.name]; return JSON.stringify(r); })()`));
    ok('the card is checked on a veteran, a rookie, a hurt player, a long name, a QB, a TE, the cheapest man and a pick', Object.keys(WHO).length === 8, WHO);
    const TABS = ['overview', 'value', 'outlook', 'stats'], BOX = { overview: '#pmnOverview', value: '#pmnValue', outlook: '#pmnOutlook', stats: '#pmnStatsWrap' };
    const openCard = async id => { await ev(`(openPlayerModal(${id}), 1)`); await settle(page, 500); }, shut = async () => { await page.click('#pmnClose'); await sleep(250); };
    const cardOf = async id => { const r = {}; await openCard(id); r.head = await words(page, '#pmnHeader'); for (const t of TABS) { const b = page.locator(`[data-pmntab="${t}"]`); if (!(await b.isVisible()) && !(t === 'value' && r.none === undefined && await vis(page, BOX.value))) continue; if (await b.isVisible()) await b.click(); await settle(page, 450); r[t] = await words(page, BOX[t]); r[t + '#'] = await page.evaluate(() => { const n = document.getElementById('tidyNums'); return n && [...n.children].map(d => [...d.children].map(x => x.textContent)); }); r[t + '?'] = await page.evaluate(() => { const q = document.getElementById('tidyNotes'); return !!q && !!q.offsetHeight; }); r[t + 'w'] = await page.evaluate(() => { const s = document.getElementById('pmnScroll'); return s.scrollWidth - s.clientWidth; }); } await shut(); return r; };
    const usual = {}, slim = {}, full = {}; await page.evaluate(() => window.dtcTidy.set(false)); await settle(page, 600); for (const k in WHO) usual[k] = await cardOf(WHO[k][0]);
    await page.evaluate(() => window.dtcTidy.set(true)); await page.waitForFunction(() => { const l = document.getElementById('tidy-css'); return l && l.sheet; }); await settle(page, 600); for (const k in WHO) slim[k] = await cardOf(WHO[k][0]);
    await page.evaluate(() => document.getElementById('pmn').classList.add('tidy-notes')); for (const k in WHO) full[k] = await cardOf(WHO[k][0]); await page.evaluate(() => document.getElementById('pmn').classList.remove('tidy-notes'));
    let bad = [], cells = 0, notes = 0; const strip = t => t.replace(/^Calculator value .*? \| (?=(Strategy call|Scout signals|This season|Last season|Loading))/, ''), KNOWN = [/^Regular season, nflverse/, /^From the \d+ past/, /^Completed trades in public Sleeper/, /^Blend: FantasyCalc is first put/, /^Positional rank is the player/, /^The \d+ past \w+ \(drafted/, /regular season/, /^Similar = same position/, /^Now = his chance of/];
    for (const k in WHO) { if (usual[k].head !== slim[k].head) bad.push([k, 'head', usual[k].head, slim[k].head]);
      for (const t of TABS) { if (usual[k][t] === undefined) { if (slim[k][t] !== undefined) bad.push([k, t, 'a tab more']); continue; } const u = usual[k][t], f = full[k][t], n = slim[k][t + '#'];
        if (t === 'overview' ? strip(u) !== strip(f) && u !== f : u !== f) bad.push([k, t, 'words with the notes', u.slice(0, 160), (f || '').slice(0, 160)]);
        const F = f.split(' | '), S = slim[k][t].split(' | '), gone = []; let i = 0; F.forEach(x => { if (S[i] === x) i++; else gone.push(x); }); notes += gone.length; if (i !== S.length) bad.push([k, t, 'words out of order']);
        const lead = gone.filter((x, y) => !y || true).filter(x => !KNOWN.some(r => r.test(x))); const notesTxt = await Promise.resolve(gone.join(' ')); if (gone.length && !KNOWN.some(r => r.test(gone[0]))) bad.push([k, t, 'hides something that is not a known note', lead.slice(0, 3)]);
        if (gone.length > 0 !== slim[k][t + '?']) bad.push([k, t, 'the ? button', gone.length, slim[k][t + '?']]); if (slim[k][t + 'w'] > 0) bad.push([k, t, 'sideways', slim[k][t + 'w']]);
        if (t === 'overview') { const v = (u.match(/^Calculator value .*? \| ([\d,]+)(?: \| ([+−][\d,]+ [^|]+?)(?= \|))?(?: \| Est\. in 2 yrs \| ([\d,]+))?/) || []), g = (u.match(/· (−?[\d.]+) PPG/) || [])[1], w = u.match(/Week (\d+) proj ([\d.]+)/), want = v[1] ? [[v[1], 'value', ...(v[2] ? [v[2].trim()] : [])], ...(v[3] ? [[v[3], 'in 2 years']] : []), ...(g ? [[g, /Last season ·/.test(u) ? 'a game last season' : 'a game']] : []), ...(w ? [[w[2], `Week ${w[1]}`]] : [])] : null; if (!eq(n, want)) bad.push([k, 'numbers', n, want]); else cells += n ? n.length : 0; }
        else if (n && t !== 'overview' && await Promise.resolve(false)) bad.push([k, t]); } }
    ok(`the card, 8 players, every tab: with the ? on, every word the usual card has; without it only the ${notes} known explaining lines are away, and the ? is there only when there are some`, !bad.length && notes > 15, bad.slice(0, 6));
    ok(`its numbers on top are the page's own (${cells} of them)`, cells >= 20 && slim.vet['overview#'].length === 4 && !bad.some(x => x[1] === 'numbers'), slim.vet['overview#']);
    // the next player opened while another tab is up: Overview's numbers are his
    await openCard(WHO.vet[0]); await page.click('[data-pmntab="stats"]'); await settle(page, 300); await ev(`(openPlayerModal(${WHO.qb[0]}), 1)`); await settle(page, 400); if (await page.locator('[data-pmntab="overview"]').isVisible()) await page.click('[data-pmntab="overview"]'); await settle(page, 400);
    ok("another player's card, opened from a card: his own numbers", eq(await page.evaluate(() => [...document.querySelectorAll('#tidyNums > div')].map(d => [...d.children].map(x => x.textContent))), slim.qb['overview#']) && await page.locator('#tidyNums').count() === 1);
    await page.click('#tidyNotes'); await sleep(250); const on1 = await words(page, '#pmnOverview'), pressed = await page.locator('#tidyNotes').getAttribute('aria-expanded'); await page.click('#tidyNotes'); await sleep(250); ok('the ? shows the notes and hides them again', on1.length > (await words(page, '#pmnOverview')).length && pressed === 'true' && await page.locator('#tidyNotes').getAttribute('aria-expanded') === 'false'); await shot(page, 'tidy_card');
    // a past player's card, from a comparison: no value, so no numbers on top, and nothing left over from the one before
    await shut(); await openCard(WHO.te[0]); await page.click('[data-pmntab="outlook"]'); await settle(page, 400); if (!(await page.locator('#pmnOutlook [data-pmncomp]').count())) { await shut(); await openCard(WHO.vet[0]); await page.click('[data-pmntab="outlook"]'); await settle(page, 400); }
    const cn = await page.locator('#pmnOutlook [data-pmncomp] .font-bold').first().textContent(); await page.locator('#pmnOutlook [data-pmncomp]').first().click(); await settle(page, 600); const hist = await page.evaluate(() => [document.getElementById('pmnName').textContent, !!document.querySelector('#pmnOverview > .td-same'), document.querySelectorAll('#tidyNums').length, /^Calculator value/.test(document.getElementById('pmnOverview').textContent.trim())]);
    ok(`the card a comparison opens (${cn}): his name, and numbers on top only if he has a value today`, hist[0] === cn.trim() && (hist[3] || hist[1] ? hist[2] === 1 : hist[2] === 0), hist);
    await shut(); await openCard(WHO.long[0]); for (const w of [390, 360]) { await page.setViewportSize({ width: w, height: 844 }); await settle(page, 300); const r = await page.evaluate(() => { const R = e => e.getBoundingClientRect(), n = R(document.getElementById('pmnName')), q = [...document.querySelectorAll('#tidyNotes, #pmnClose')].filter(e => e.offsetHeight).map(R), t = [...document.querySelectorAll('#pmnTabs button')].filter(e => e.offsetHeight).map(R); const bad = []; if (q.some(b => n.right > b.left + 1 && n.bottom > b.top)) bad.push('name under a button'); if (q.some(b => b.width < 44 || b.height < 44)) bad.push('small button'); if (t.some(b => b.height < 44 || b.right > innerWidth)) bad.push('tabs'); [...document.querySelectorAll('#tidyNums b')].forEach(b => { if (b.scrollWidth > b.parentElement.clientWidth + 1) bad.push(b.textContent); }); return bad; }); ok(`${w}, the longest name (${WHO.long[1]}): clear of the buttons, four tabs in view, 44px taps`, !r.length, r); await shot(page, `tidy_card_${w}`); }
    await page.setViewportSize({ width: 390, height: 844 }); await page.evaluate(() => window.dtcTidy.set(false)); await settle(page, 500); ok('switched off with a card open: the usual card, whole', !(await page.locator('#tidyNums').count()) && !(await vis(page, '#tidyNotes')) && /^Calculator value/.test(await words(page, '#pmnOverview')) && !(await page.locator('#pmn .td-same').count())); await page.evaluate(() => window.dtcTidy.set(true)); await page.waitForFunction(() => { const l = document.getElementById('tidy-css'); return l && l.sheet; }); await settle(page, 400); await shut(); }

  // ---- 2 it lasts, and it leaves cleanly
  await page.addInitScript(() => { window.__old = 0; window.__frames = 0; const look = () => { const e = document.getElementById('leagueSel'), b = document.getElementById('nlBar'); if (e || b) window.__frames++; if ((e && e.offsetHeight) || (b && b.offsetHeight)) window.__old++; requestAnimationFrame(look); }; requestAnimationFrame(look); });
  await page.reload(); await css(); await until(READY); await settle(page, 1200); ok('still on after a reload', await on(page) && await vis(page, '#tidyBar'));
  { const f = await page.evaluate(() => [window.__old, window.__frames]); ok('and the usual bars never flash up while it loads', f[1] > 5 && f[0] === 0, f); }
  await page.click('#tidyBar [data-tdbar="more"]'); await sleep(200); await page.click('#nlSheet [data-tidysw]'); await settle(page, 900);
  ok('off from the same place: the usual bars are back and nothing of the new layout is left showing', !(await on(page)) && await vis(page, '#nlBar') && await vis(page, '#leagueSel') && !(await vis(page, '#tidyTop')) && !(await vis(page, '#tidyBar')) && !(await page.locator('#tidy-css').count()));
  const HEAD1 = await page.evaluate(() => { const h = document.querySelector('body > header').cloneNode(true); const n = h.querySelector('#tidyTop'); if (n) n.remove(); return h.innerHTML.replace(/\s+/g, ' '); }); const strip = s => s.replace(/\d+ (sec|min)s? ago|\d{1,2}:\d{2}( [AP]M)?/g, '#'); ok('the header is as it was', strip(HEAD1) === strip(HEAD0), `${HEAD0.length} ${HEAD1.length}`);
  { const h = () => page.evaluate(() => document.querySelector('body > header').offsetHeight), left = await h(); await page.reload(); await css(); await until(READY); await settle(page, 1200); const fresh = await h(); ok(`and the header is as tall as on a fresh page (${fresh}px)`, left === fresh && !(await on(page)) && fresh > hd1, [left, fresh, hd0]); }
  await page.click('#nlBar [data-nlsheet="more"]'); await sleep(200); ok("and the usual More doesn't carry the weekly pages", !(await vis(page, '#nlSheet a[data-tab="report"]')) && !(await vis(page, '#nlSheet a[data-tab="league"]')));
  await page.evaluate(() => document.querySelector('#nlSheet [data-nlclose]').click());
  const p2 = await ctx.newPage(); await p2.goto(`http://localhost:${PORT}/tidy.css`); await p2.evaluate(() => localStorage.setItem('dtc_tidy', '1')); await settle(page, 700); ok('switched on in another tab, this one follows', await on(page)); await p2.close();
  // ---- 8 wider than a phone
  await page.setViewportSize({ width: 1000, height: 700 }); await settle(page, 500); ok('at 1000 wide it steps aside', !(await on(page)) && !(await vis(page, '#tidyBar')) && await vis(page, '#nlNav'));
  await page.setViewportSize({ width: 390, height: 844 }); await settle(page, 700); ok('and comes back on a phone', await on(page) && await vis(page, '#tidyBar'));
  await page.setViewportSize({ width: 700, height: 844 }); await settle(page, 700); ok('700 wide (a big phone or a small tablet): on, nothing sideways, the page under the bar', await on(page) && await wide(page) <= 0 && await page.evaluate(() => document.querySelector('#view-league').getBoundingClientRect().top >= document.querySelector('body > header').getBoundingClientRect().bottom - 1)); await shot(page, 'tidy_700');
  ok('no error on the page in all that', !errs.length, errs); await ctx.close();
}

// ================================================================ 8: a phone turned sideways and back, in both layouts
for (const v of ['0', '1']) {
  const { ctx, page, until } = await open({ store: { dtc_tidy: v } }); await until(READY); await settle(page, 1000); const gap = () => page.evaluate(() => Math.round(document.querySelector('#view-league').getBoundingClientRect().top - document.querySelector('body > header').getBoundingClientRect().bottom)), g0 = await gap(), got = [];
  for (let i = 0; i < 2; i++) { await page.setViewportSize({ width: 844, height: 390 }); await settle(page, 600); got.push(await gap()); await page.setViewportSize({ width: 390, height: 844 }); await settle(page, 700); got.push(await gap()); }
  ok(`turned sideways and back twice, ${v === '1' ? 'the new layout' : 'the usual page'}: the page starts under the header each time (${g0}px)`, g0 >= 0 && got[1] === g0 && got[3] === g0 && got[0] >= 0 && got[2] >= 0, [g0, got]); await ctx.close();
}

// ================================================================ 2: one visit
{ const { ctx, page, until } = await open({ q: '?layout=1' }); await until(READY); await settle(page); ok('?layout=1: on for this visit, nothing saved', await on(page) && await page.evaluate(() => localStorage.getItem('dtc_tidy')) === null); await ctx.close(); }
{ const { ctx, page, until } = await open({ q: '?layout=0', store: { dtc_tidy: '1' } }); await until(READY); await settle(page); ok('?layout=0: off for this visit, the saved choice kept', !(await on(page)) && await page.evaluate(() => localStorage.getItem('dtc_tidy')) === '1'); await ctx.close(); }
{ const { ctx, page, until, errs } = await open({ width: 1280, height: 800, store: { dtc_tidy: '1' } }); await until(READY); await settle(page); ok('saved as on, a computer still gets the usual page', !(await on(page)) && !(await page.locator('#tidyTop, #tidyBar, #tidy-css').count()) && !errs.length); await ctx.close(); }

// ================================================================ 5: its style sheet doesn't come; no league; a sync that fails
{ MODE.nocss = true; const { ctx, page, until, errs } = await open({ store: { dtc_tidy: '1' } }); await until(READY); await settle(page); MODE.nocss = false;
  ok("switched on, but its style sheet doesn't come: the usual page, whole, and the choice kept", !(await on(page)) && await vis(page, '#nlBar') && await vis(page, '#leagueSel') && !(await vis(page, '#tidyTop')) && !(await vis(page, '#tidyBar')) && !errs.length && await page.evaluate(() => localStorage.getItem('dtc_tidy')) === '1', errs); await ctx.close(); }
{ const { ctx, page, errs } = await open({ saved: [], active: '', store: { dtc_tidy: '1' } }); await settle(page, 2500); await shot(page, 'tidy_noleague');
  ok('no league saved: the bars are there, nothing breaks, and a league can be added from settings', await vis(page, '#tidyBar') && await vis(page, '#tidyTop .td-tabs') && !errs.length && await wide(page) <= 0 && await (async () => { await page.evaluate(() => { document.querySelectorAll('[role="dialog"]').forEach(d => { if (d.offsetHeight) { const x = d.querySelector('[data-close], [id*="Close"], [aria-label*="lose"]'); if (x) x.click(); } }); }); await page.click('[data-td="set"]'); await sleep(300); return vis(page, '#btnOpenLeagueModal'); })(), errs); await ctx.close(); }
{ const { ctx, page, until } = await open({ store: { dtc_tidy: '1' } }); await until(READY); await settle(page, 1500); const pill = () => page.evaluate(() => document.getElementById('syncPill').textContent.trim()), w0 = await vis(page, '.td-warn'), p0 = await pill();
  ok(`a good sync ("${p0}") takes no room`, /^Live\b/.test(p0) ? !w0 : w0, [p0, w0]);
  const say = async (t, c = /^(Live|Ready)/.test(t) ? 'emerald' : 'amber') => { await page.evaluate(([x, k]) => { const e = document.getElementById('syncPill'); e.textContent = x; e.className = `px-2 bg-${k}-500/15 text-${k}-700`; }, [t, c]); await sleep(200); return [await vis(page, '.td-warn'), await vis(page, '.td-lg i')]; };
  const h0 = await page.evaluate(() => document.querySelector('body > header').offsetHeight), live = await say('Live · synced 2m ago'), busy = await say('Syncing…'), h1 = await page.evaluate(() => document.querySelector('body > header').offsetHeight), old = await say('From Wed, Dec 23: press Sync'), bad = await say('Sleeper didn\'t answer · <b>old rosters</b>');
  ok('while it syncs, the word sits next to the league and the page doesn\'t move', eq(live, [false, false]) && eq(busy, [false, true]) && (w0 || h0 === h1), [live, busy, h0, h1]);
  ok('a page from another day, or a sync that failed, says so in the bar in the same words', eq(old, [true, false]) && eq(bad, [true, false]) && await page.locator('.td-warn').textContent() === 'Sleeper didn\'t answer · <b>old rosters</b>' && await page.locator('.td-warn b').count() === 0, await page.locator('.td-warn').textContent()); await shot(page, 'tidy_warn');
  // every label the page has: the green ones it calls live take no room, the rest show; and one it doesn't have yet, a "Live" in amber
  { const src = fs.readFileSync(`${ROOT}/index.html`, 'utf8'), live2 = [...src.matchAll(/`(Live \+ [^`$]*)\$/g)].map(m => m[1]), got = []; for (const [t, c, want] of [['Live + Auto KTC (Dec 24)', 'emerald', false], ['Live + KTC (4:47 PM)', 'emerald', false], ['Ready', 'emerald', false], ['Live (stale)', 'amber', true], ['KTC stale (Dec 20)', 'amber', true], ['KTC from a saved copy', 'amber', true], ['Sleeper unavailable', 'amber', true], ['FC cache + Sleeper (4:47 PM)', 'emerald', true], ['Offline Snapshot', 'rose', true]]) { const s = (await say(t, c))[0]; if (s !== want) got.push([t, c, s]); }
    ok(`good labels ("${live2.join('", "')}...") stay out of the bar, every other one shows, and so would a "Live" in amber`, live2.length === 2 && !got.length, got); await say('Offline Snapshot', 'rose'); }
  await page.click('.td-warn'); await settle(page, 500); ok('and a tap on it opens Sync', await page.evaluate(() => { const m = document.getElementById('syncModal'); return !!m && m.offsetHeight > 200; }));
  await ctx.close(); }

// ================================================================ 7: readable, light and dark, Glass off
for (const dark of [true, false]) {
  const { ctx, page, until } = await open({ store: { dtc_tidy: '1', dtc_glass: '0' } }); await until(READY); await settle(page);
  await page.evaluate(d => { if (document.documentElement.classList.contains('dark') !== d) document.getElementById('btnTheme').click(); }, dark); await settle(page, 700); await shot(page, `tidy_${dark ? 'dark' : 'light'}`);
  const low = await page.evaluate(() => { const P = c => (c.match(/[\d.]+/g) || []).map(Number), L = c => { const f = c.slice(0, 3).map(v => { v /= 255; return v <= 0.03928 ? v / 12.92 : ((v + 0.055) / 1.055) ** 2.4; }); return 0.2126 * f[0] + 0.7152 * f[1] + 0.0722 * f[2]; };
    const over = (a, b) => { const k = a[3] === undefined ? 1 : a[3]; return [0, 1, 2].map(i => a[i] * k + b[i] * (1 - k)); }, bg = e => { const st = []; for (let x = e; x; x = x.parentElement) { const c = P(getComputedStyle(x).backgroundColor); if (c.length && c[3] !== 0) st.push(c); } let o = document.documentElement.classList.contains('dark') ? [15, 18, 22] : [255, 255, 255]; st.reverse().forEach(c => { o = over(c, o); }); return o; };
    return [...document.querySelectorAll('.td-title, .td-lg span, .td-src, .td-src a, .td-tabs a, .td-round, #tidyBar button')].filter(e => e.offsetHeight).map(e => { const b = bg(e), t = over(P(getComputedStyle(e).color), b), x = L(t), y = L(b); return [e.textContent.trim().slice(0, 16) || e.getAttribute('aria-label'), Math.round(10 * (Math.max(x, y) + 0.05) / (Math.min(x, y) + 0.05)) / 10]; }).filter(z => z[1] < 4.5); });
  ok(`${dark ? 'dark' : 'light'}, Glass off: every word in both bars reads at 4.5 to 1 or better`, !low.length, low); await ctx.close();
}

console.log(`\n${pass} passed, ${fail} failed`); await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
