// The player card (#pmn) as one piece (owner, Dec 22 2026: "Parts of it have been checked, but never the whole card"). It opens from
// every tab, so a wrong word or another man's numbers on it are wrong everywhere. Made-up league, no network; what the season has done so
// far is made up where the committed files can't show it yet (a class whose three years are over, an IR stint, a report's HOLD).
//   ids      whose stats: every past player in the models gets his own seasons, by stats ID (namesakes, fathers, men the files list at
//            another position); every row of Profile Buckets and Prospects opens the right man; a WR in the model valued as a TE says so
//   ways     every way in: the Rookies rows, the Trade Log's and the Weekly Report's names, the header search and comps, all of them against
//            the man on the row; and two made-up players with one name
//   odds     Years 2-3: a finished class shows its result, a Year 2 hit shows that season's PPG, two models that contradict are named
//   calls    a SELL badge over a contender BUY is explained; a riser's call is Scout's; the report's calls end six weeks after it
//   injury   no finish odds on IR, a line under them when he's Out, Questionable without opening Scout first
//   same     value, rank, split, season line and projection against the Value chart, Stats and Projections; comps against Profile Buckets
//   words    0% without a sign, no 0.0 for "no season", LAR, no "next 4" on a finished season, years instead of "next season"
//   late     betting lines and depth charts that come in after the card is drawn
//   moments  game time, after the season, May, Week 1 of the next season, after the draft
//   phone    Back, and no sideways scroll on any of the five kinds of card
// Usage: PW_MODULE=<playwright> [CHROME_PATH=] OFFLINE=1 [TW_CSS=] [ONLY=ids,odds,..] [V=1: list passes too] node tests/site/check_card.mjs [root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment } from './moments.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8811), OFF = process.env.OFFLINE === '1', ONLY = (process.env.ONLY || '').split(',').filter(Boolean);
const FIX = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');   // the fixture's data come from this checkout, also when ROOT is an older one
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  if (u === '/bucket-explorer.html') b = b.toString('utf8').replace('    function wrmStatComps(', '    window.__bev = s => eval(s);\n    function wrmStatComps(');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x != null ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 420) : ''}`); return c; };
const want = s => !ONLY.length || ONLY.includes(s);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const disk = f => JSON.parse(fs.readFileSync(path.join(FIX, f), 'utf8'));
// files: { path: json => json } on top of the moment's own; gate: { path: promise } answers once the promise resolves
async function open(M, { width = 1280, files = {}, gate = {} } = {}) {
  const B = buildMoment(FIX, M), ctx = await browser.newContext({ viewport: { width, height: 900 }, timezoneId: 'America/Chicago', hasTouch: width < 640, isMobile: width < 640 }), page = await ctx.newPage(), errs = [], n = {};
  await page.clock.setFixedTime(new Date(M.now));
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 220)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load|net::ERR|ERR_FAILED|status of|CORS|access control/i.test(m.text())) errs.push('console: ' + m.text().slice(0, 200)); });
  await page.addInitScript(([lg]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }])); localStorage.setItem('dtc_bsview', 'all'); } catch (e) { /* */ } }, [B.L]);
  const js = (route, o) => route.fulfill({ body: JSON.stringify(o), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, async route => {
    const url = route.request().url(), u = new URL(url), f = u.pathname.slice(1); n[u.host.startsWith('localhost') ? f : u.host + u.pathname] = (n[u.host.startsWith('localhost') ? f : u.host + u.pathname] || 0) + 1;
    if (gate[f]) await gate[f];
    if (u.host.startsWith('localhost')) {
      const fp = path.join(ROOT, f); let o = null;
      if (B.files[f] && fs.existsSync(fp)) o = B.files[f](JSON.parse(fs.readFileSync(fp, 'utf8')));
      if (files[f]) o = files[f](o || (fs.existsSync(fp) ? JSON.parse(fs.readFileSync(fp, 'utf8')) : null));
      return (o ? js(route, o) : route.continue()).catch(() => {});
    }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(route, B.sleeperProj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) return js(route, B.schedOf(+u.pathname.split('/').pop())); const b = B.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
    if (/fantasycalc/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/index.html#chart`);
  if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s);
  for (let i = 0; i < 40; i++) { try { if (await ev('owners.length') >= 12 && await ev(`Object.keys(MODEL).length === 4 && Y2IDX.season != null && Object.keys(PPG).length > 0`)) break; } catch (e) { /* */ } await sleep(300); }
  const S = { B, ctx, page, errs, ev, n };
  // in-page helpers: a card's text, by tab
  await ev(`(window.__t = h => { const d = document.createElement('div'); d.innerHTML = h; return (d.textContent || '').replace(/\\s+/g, ' ').trim(); }, window.__card = t => { st.pm.nlTab = t; renderPmNl(); return ({ overview: 'pmnOverview', value: 'pmnValue', outlook: 'pmnOutlook', stats: 'pmnStatsWrap' })[t].split().map(i => document.getElementById(i).innerText.replace(/\\s+/g, ' ')).join(' '); }, 1)`);
  S.card = async (id, t) => { await ev(`(openPlayerModal(${id}), 1)`); return ev(`window.__card('${t}')`); };
  S.warm = async () => { await ev(`(async () => { await statsLoad(); await statsLoad(STATS.index.current); await loadHistory(); projLoad(); linesLoad(); scoutReportLoad(); frLoad(); tradeCountsLoad(); stratExpEnsure(); await loadSched(STATS.index.current); dcLoad(); statsSpanLoad(); return 1; })()`); for (let i = 0; i < 40 && !(await ev(`!!(PROJ.doc && LINES.data && DC.data && STATS.span && FR && SCOUT_RPT)`)); i++) await sleep(200); };
  return S;
}
const NOW = { now: '2026-12-16T18:00Z', week: 15, type: 'regular' };   // a Wednesday in season, nothing kicked off
const part = async (name, f) => { if (!want(name)) return; const p0 = pass, f0 = fail; try { await f(); } catch (e) { ok(`${name}: runs to the end`, false, e.stack || e.message); } console.log(`-- ${name}: ${pass - p0} passed, ${fail - f0} failed`); };
try {
  const IN = ['ids', 'ways', 'odds', 'calls', 'injury', 'same', 'words'].some(want);
  if (IN) {
    const S = await open(NOW); const { ev, page } = S; await S.warm();
    await part('ids', async () => {
      await ev(`(async () => { for (const s of STATS.index.seasons) await statsLoad(s.season); return 1; })()`);
      // the truth, from the files on disk: stats ID -> his seasons; and each past rookie's ID by position, name and class
      const seas = {}, idx = disk('data/stats/index.json'); idx.seasons.forEach(s => { Object.keys(disk(`data/stats/${s.season}.json`).players).forEach(g => { (seas[g] = seas[g] || []).push(s.season); }); });
      const y2 = {}, Y = disk('data/rookie-y2.json'); Object.entries(Y.pos).forEach(([pos, P]) => P.players.forEach(x => { if (x.gid) y2[`${pos}|${x.n}|${x.yr}`] = x.gid; }));
      const R = await ev(`(() => { const o = []; Object.entries(MODEL).forEach(([pos, M]) => M.rows.filter(r => r.yr <= Y2IDX.season).forEach(r => { const p = { id: null, name: r.n, pos, team: '', kind: 'hist', mrow: { M, r } }, g = {}; Object.entries(STATS.files).forEach(([y, F]) => { const pl = F && statsPlFor(F, p); if (pl && pl.rows.length) (g[pl.gid] = g[pl.gid] || []).push(+y); }); o.push([pos, r.n, r.yr, g, statsSpanOf(p)]); })); return o; })()`);
      const thru = NOW.week - 1, same = (a, b) => JSON.stringify([...a].sort()) === JSON.stringify([...b].sort());
      const known = R.filter(r => y2[`${r[0]}|${r[1]}|${r[2]}`]), bad = known.filter(([pos, n, yr, g]) => { const id = y2[`${pos}|${n}|${yr}`], k = Object.keys(g); return k.some(x => x !== id) || (k.length ? !same(g[id].filter(y => y < idx.current), (seas[id] || []).filter(y => y < idx.current)) : (seas[id] || []).some(y => y < idx.current)); });
      ok(`ids: every past player with a stats ID shows that man's seasons, all of them and nobody else's (${known.length} players)`, known.length > 500 && !bad.length, `${bad.length}: ${bad.slice(0, 6).map(r => `${r[1]} ${r[2]} ${JSON.stringify(r[3])}`).join('; ')}`);
      const mixed = R.filter(([, , yr, g]) => Object.keys(g).length > 1 || Object.values(g).some(L => Math.min(...L) < yr));
      ok(`ids: no card mixes two men, or shows a season before his draft class (${R.length} players)`, !mixed.length, `${mixed.length}: ${mixed.slice(0, 8).map(r => `${r[1]} ${r[2]}`).join(', ')}`);
      // an outside check on the men found by name: the league hands its IDs out in order, so a man's is near his draft class's (the Year 2-3 file's)
      const no = g => +String(g).split('-')[1], rng = {}; known.forEach(r => { const n = no(y2[`${r[0]}|${r[1]}|${r[2]}`]), a = rng[r[2]] = rng[r[2]] || [n, n]; a[0] = Math.min(a[0], n); a[1] = Math.max(a[1], n); });
      const far = R.filter(r => !y2[`${r[0]}|${r[1]}|${r[2]}`] && rng[r[2]] && Object.keys(r[3]).some(g => no(g) < rng[r[2]][0] - 150 || no(g) > rng[r[2]][1] + 150)), byName = R.filter(r => !y2[`${r[0]}|${r[1]}|${r[2]}`] && Object.keys(r[3]).length);
      ok(`ids: a man found by name has a stats ID from his own draft class (${byName.length} players)`, byName.length > 100 && !far.length, `${far.length}: ${far.slice(0, 6).map(r => `${r[1]} ${r[2]} ${Object.keys(r[3])}`).join('; ')}`);
      // (Dec 22, Gemini) two men with one name, position and draft class could only be told apart by an ID: none today, and this goes red if one turns up
      const tw = await ev(`(() => { const by = {}; Object.values(STATS.files).forEach(F => F.players.forEach(x => { const k = aliasKey(x.n); (by[k] = by[k] || {})[x.gid] = x.pos; })); return ${JSON.stringify(byName.map(r => r.slice(0, 3)))}.map(r => [...r, Object.entries(by[aliasKey(r[1])] || {})]); })()`), twin = tw.filter(r => r[3].filter(([g, pos]) => pos === r[0] && no(g) >= rng[r[2]][0] - 150 && no(g) <= rng[r[2]][1] + 150).length > 1);
      ok(`ids: and none of them shares his name, position and class with another man (${tw.length} players)`, tw.length > 100 && tw.every(r => r[3].length) && !twin.length, twin.slice(0, 5).map(r => `${r[1]} ${r[0]} ${r[2]}: ${r[3].map(x => x[0])}`).join('; '));
      const early = R.filter(r => r[4] && r[4][0] < r[2]); ok('ids: the season buttons start at his own first season', !early.length, `${early.length}: ${early.slice(0, 8).map(r => `${r[1]} ${r[2]}: ${r[4]}`).join(', ')}`);
      const at = (n, yr) => { const r = R.find(x => x[1] === n && x[2] === yr); return r ? Object.values(r[3]).flat().sort() : null; };
      ok('ids: Chris Harper (2013) and the Chris Harper who came in 2015 are kept apart', same(at('Chris Harper', 2013) || [], [2013]), at('Chris Harper', 2013));
      // with only the other man's season loaded, the card doesn't settle on him
      const hp = await ev(`(() => { const M = MODEL.WR, r = M.rows.find(x => x.n === 'Chris Harper' && x.yr === 2013), p = { id: null, name: r.n, pos: 'WR', team: '', kind: 'hist', mrow: { M, r } }, f = STATS.files, one = { 2015: f[2015] }; STATS.files = one; const s = statsSpanOf(p); STATS.files = f; return [s, statsSpanOf(p)]; })()`);
      ok('ids: and with only 2015 loaded, his card still covers 2013', hp[0] && hp[0][0] === 2013 && same(hp[1] || [], [2013, 2013]), hp);
      ok('ids: Cordarrelle Patterson, a WR in the model and an RB in the files, has his 12 seasons', (at('Cordarrelle Patterson', 2013) || []).length === 12, at('Cordarrelle Patterson', 2013));
      const btn = async (n, pos, yr) => { await ev(`(openModelCard({ name: ${JSON.stringify(n)}, pos: '${pos}', yr: ${yr} }), window.__card('stats'), 1)`); await sleep(600); return page.evaluate(() => [...document.querySelectorAll('#pmnStatsWrap [data-pmseason]')].map(b => b.dataset.pmseason)); };
      const mw = await btn('Mike Williams', 'WR', 2017); ok("ids: Mike Williams's (2017) Stats tab offers 2017-2024 and Career", same(mw, ['2024', '2023', '2022', '2021', '2020', '2019', '2018', '2017', 'career', '2024', '2023', '2022', '2021', '2020', '2019', '2018', '2017']), mw.join(' '));
      // valued players: a name-only match in an old file has to be a season he could have played
      const V1 = await ev(`P.filter(p => p && !p.pick && (V[p.id] || 0) > 0 && modelRow(p)).map(p => [p.name, modelRow(p).r.yr, statsSpanOf(p)])`), v0 = V1.filter(r => r[2] && r[2][0] < r[1]);
      ok(`ids: no valued player's Stats tab starts before his draft class (${V1.length} players)`, V1.length > 300 && !v0.length, v0.map(r => r.join(' ')).join('; '));
      const ud = await ev(`(() => { const q = P.find(p => p && !p.pick && (V[p.id] || 0) > 0 && !modelRow(p) && statsSpanOf(p)); if (!q) return null; const id = P.length; P.push({ id, name: 'Made Up Rookie', pos: 'RB', team: 'FA', age: 23.1, k: 1100, fRaw: 0, f: 0, sleeperId: '0' }); V[id] = 1100; openPlayerModal(id); window.__card('stats'); const n = document.querySelectorAll('#pmnStatsWrap [data-pmseason]').length; P.pop(); delete V[id]; closePm(); return n; })()`);
      ok('ids: an undrafted rookie with no stats is offered this season and Career, not every season since 1999', ud === 2, ud);
      const O = await ev(`(() => { const o = []; Object.values(STATS.files).forEach(F => F.players.forEach(pl => { const i = statsPid(pl.sl, pl); if (i == null) return; const m = modelRow(P[i]); if (m && F.season < m.r.yr) o.push(P[i].name + ' ' + F.season); })); return o; })()`);
      ok("ids: no old season's row on Stats opens (or prices) a son's card", !O.length, O.join(', '));
      const F0 = await ev(`(() => { const q = P.find(p => p && !p.pick && (V[p.id] || 0) > 0 && Number(p.age) < 26 && P.filter(x => x && !x.pick && x.pos === p.pos && aliasKey(x.name) === aliasKey(p.name)).length === 1), was = STATS.index.current - 30; return [statsPid('', { n: q.name, pos: q.pos, ssn: was }) ?? null, statsPid('', { n: q.name, pos: q.pos, ssn: STATS.index.current }) === q.id, q.name]; })()`);
      ok('ids: a name alone (made up): not him 30 years ago, him this season', F0[0] === null && F0[1], F0);
      // every row of Profile Buckets / Prospects, as those pages ask for it
      const W = await ev(`(() => { const bad = []; let n = 0; Object.entries(MODEL).forEach(([pos, M]) => M.rows.forEach(r => { n++; const d = { name: r.n, pos, yr: r.yr }, q = playerByRef(d), m = q ? modelRow(q) : openModelCard(d) ? st.pm.mp.mrow : null; if (!m || m.r.n !== r.n || m.r.yr !== r.yr) bad.push(r.n + ' ' + r.yr); })); return { n, bad }; })()`);
      ok(`ids: every model row opens its own man (${W.n} rows)`, W.n > 1000 && !W.bad.length, W.bad.slice(0, 8).join(', '));
      // a past WR valued today at another position (made up on Cordarrelle Patterson)
      const X = await ev(`(() => { const id = P.length; P.push({ id, name: 'Cordarrelle Patterson', pos: 'RB', team: 'FA', age: 35, k: 1500, fRaw: 0, f: 0 }); V[id] = 1500; openModelCard({ name: 'Cordarrelle Patterson', pos: 'WR', yr: 2013 }); const h = document.getElementById('pmnHeader'), b = h.querySelector('[data-player]'), t = h.innerText.replace(/\\s+/g, ' '); if (b) b.click(); const to = document.getElementById('pmnHeader').innerText.replace(/\\s+/g, ' '); P.pop(); delete V[id]; return { t, b: !!b, to }; })()`);
      ok('ids: a man valued today at another position: the card says so and opens that card', !/Not in today/.test(X.t) && /Valued as an RB today/.test(X.t) && X.b && /Cordarrelle Patterson ?RB/.test(X.to), X);
      ok('ids: no page errors', !S.errs.length, S.errs.slice(0, 2).join(' | '));
    });
    await part('ways', async () => {
      await ev(`(async () => { for (const s of STATS.index.seasons) await statsLoad(s.season); return 1; })()`);
      // Rookies: every row of every class, through the tab's own opener
      await ev(`switchTab('rbs')`); for (let i = 0; i < 40 && !(await ev('!!(Y2 && Y2.data)')); i++) await sleep(200);
      const R = await ev(`(async () => { const D = Y2.data, bad = [], o1 = openPlayerModal, o2 = openStatsCard; let n = 0, got = null; openPlayerModal = id => { got = ['P', id]; }; openStatsCard = x => { got = ['S', x]; }; try { for (const [pos, Q] of Object.entries(D.pos)) for (const p of Q.players) { got = null; n++; await rokOpen({ ...p, live: p.yr === D.season }, pos, p.yr); const m = got && got[0] === 'P' && modelRow(P[got[1]]); if (!got || (got[0] === 'P' ? m && m.r.yr !== p.yr : got[1].gid !== p.gid)) bad.push(p.n + ' ' + p.yr); } } finally { openPlayerModal = o1; openStatsCard = o2; } return { n, bad }; })()`);
      ok(`ways: every Rookies row, every class (${R.n})`, R.n > 800 && !R.bad.length, R.bad.slice(0, 6).join(', '));
      // the Trade Log's names, by Sleeper ID; the Weekly Report's, by name and position
      const N = Object.entries(disk('data/trades/names.json')).filter(x => Array.isArray(x[1])).map(([sid, n]) => ({ sid, name: n[0], pos: n[1] || '' })).filter(x => x.name && x.name !== 'Unknown player');
      const T = await ev(`(() => { const sl = {}, o = { v: 0, past: 0, bad: [] }; Object.values(STATS.files).forEach(F => F.players.forEach(x => { if (x.sl) sl[x.gid] = String(x.sl); })); ${JSON.stringify(N)}.forEach(d => { const q = playerByRef(d); if (q) { o.v++; if (q.sleeperId && String(q.sleeperId) !== d.sid) o.bad.push(d.name + ' ' + d.sid + ' → ' + q.sleeperId); return; } if (!openModelCard(d)) return; o.past++; const g = typeof statsGidOf === 'function' ? statsGidOf(st.pm.mp, true) : null; if (g && sl[g] && sl[g] !== d.sid) o.bad.push(d.name + ' ' + d.sid + ' → ' + st.pm.mp.mrow.r.yr); }); closePm(); return o; })()`);
      ok(`ways: every name in the Trade Log opens the man with that Sleeper ID (${T.v} valued, ${T.past} past players)`, T.v > 300 && !T.bad.length, T.bad.slice(0, 6).join(', '));
      const ed = disk('data/reports/index.json'), W = await ev(`(() => { const E = SCOUT_RPT.ed, L = [...(E.up || []), ...(E.down || [])].map(u => ({ name: u.n, pos: u.pos })).concat([...(E.hot || []), ...(E.cold || [])].map(h => ({ name: h[0], pos: h[1] }))), bad = L.filter(d => { const q = playerByRef(d); return q ? q.pos !== d.pos || aliasKey(q.name) !== aliasKey(d.name) : false; }); return [L.length, bad.map(d => d.name)]; })()`); ok(`ways: the Weekly Report's risers, fallers, hot and cold (${W[0]})`, !!ed && W[0] > 20 && !W[1].length, W[1].slice(0, 6).join(', '));
      // the header search, by click: valued players, and players with stats only
      const L = await ev(`P.filter(p => p && !p.pick && !p.alt && (V[p.id] || 0) > 0).filter((_, i) => i % 25 === 0).map(p => [p.id, p.name, p.pos])`), so = await ev(`STATS.files[STATS.index.current].players.filter(x => ['QB', 'RB', 'WR', 'TE'].includes(x.pos) && statsPid(x.sl, x) == null).filter((_, i) => i % 30 === 0).map(x => [x.gid, x.n, x.pos])`), bs = [];
      const srch = async (n, test) => { await page.evaluate(() => document.querySelector('[data-nlsearch]')?.click()); await sleep(80); await page.fill('#nlPalInput', n); let i = -1; for (let k = 0; k < 15 && i < 0; k++) { await sleep(100); i = await page.evaluate(([n, t]) => [...document.querySelectorAll('#nlPalList [data-i]')].findIndex(b => { const x = b.textContent.replace(/\s+/g, ' '); return x.includes(n) && new RegExp(t).test(x); }), [n, test]); } if (i < 0) { await page.keyboard.press('Escape'); return null; } await page.evaluate(i => document.querySelectorAll('#nlPalList [data-i]')[i].click(), i); for (let k = 0; k < 15 && !(await ev('pmIsOpen()')); k++) await sleep(100); await sleep(60); const o = await ev(`({ id: st.pm.id, gid: (st.pm.extra || {}).gid || null, h: document.getElementById('pmnHeader').innerText.replace(/\\s+/g, ' ') })`); await ev(`(closePm(), 1)`); await sleep(80); return o; };
      for (const [id, n, pos] of L) { const o = await srch(n, pos); if (!o || o.id !== id) bs.push(`${n} → ${o ? o.h.slice(0, 30) : 'not listed'}`); } for (const [gid, n] of so) { const o = await srch(n, 'stats only'); if (!o || o.gid !== gid) bs.push(`${n} (stats only) → ${o ? o.h.slice(0, 30) : 'not listed'}`); }
      ok(`ways: the header search (${L.length} valued, ${so.length} with stats only)`, L.length > 10 && so.length > 2 && !bs.length, bs.slice(0, 5).join('; '));
      // comps inside a card, by click
      const bc = []; let nc = 0; for (const [id] of L.slice(0, 12)) { const C = await ev(`(openPlayerModal(${id}), st.pm.nlTab = 'outlook', renderPmNl(), [...document.querySelectorAll('#pmn [data-pmncomp]')].map(b => b.dataset.pmncomp))`); for (let i = 0; i < C.length; i++) { await ev(`(openPlayerModal(${id}), st.pm.nlTab = 'outlook', renderPmNl(), 1)`); await page.evaluate(i => document.querySelectorAll('#pmn [data-pmncomp]')[i].click(), i); nc++; const y = await ev(`(m => (m ? m.r.n + '|' + m.r.yr : ''))(st.pm.id != null && P[st.pm.id] ? modelRow(P[st.pm.id]) : st.pm.mp && st.pm.mp.mrow)`); if (y !== C[i].split('|').slice(1).join('|')) bc.push(`${C[i]} → ${y}`); } } await ev(`(closePm(), 1)`);
      ok(`ways: a comp inside another card (${nc})`, nc > 5 && !bc.length, bc.slice(0, 5).join('; '));
      // two men, one name (made up; none are valued today): by Sleeper ID, by position, and an ID neither has
      const M = await ev(`(() => { const q = P.find(p => p && !p.pick && p.pos === 'WR' && (V[p.id] || 0) > 0 && p.sleeperId && modelRow(p)), a = P.length, b = a + 1; P.push({ id: a, name: q.name, pos: 'WR', team: 'FA', age: 22, k: 900, fRaw: 0, f: 0, sleeperId: '777001' }, { id: b, name: q.name, pos: 'TE', team: 'FA', age: 22, k: 900, fRaw: 0, f: 0, sleeperId: '777002' }); V[a] = V[b] = 900;
        const id = d => (x => (x ? x.id : null))(playerByRef(d)), r = { q: q.id, a, b, sidA: id({ sid: '777001', name: q.name, pos: 'WR' }), sidQ: id({ sid: q.sleeperId, name: q.name, pos: 'WR' }), te: id({ name: q.name, pos: 'TE' }), cls: id({ name: q.name, pos: 'WR', yr: modelRow(q).r.yr }), none: id({ sid: '777003', name: q.name, pos: 'WR' }), noneCard: openModelCard({ sid: '777003', name: q.name, pos: 'WR' }) }; closePm(); P.length = a; delete V[a]; delete V[b]; return r; })()`);
      ok('ways (made up): two valued players with one name: by Sleeper ID and by position, each opens his own card', M.sidA === M.a && M.sidQ === M.q && M.te === M.b, M); ok("ways (made up): a Trade Log name whose Sleeper ID is another man's doesn't open the valued player with that name", M.none === null && !M.noneCard, M);
      await ev(`switchTab('chart')`); await sleep(300); ok('ways: no page errors', !S.errs.length, S.errs.slice(0, 2).join(' | '));
    });
    await part('odds', async () => {
      // one Year 3 player's row, rewritten to each state in turn and put back
      const T = await ev(`(() => { const sea = Y2IDX.season, q = P.find(p => { if (!p || p.pick || !((V[p.id] || 0) > 0)) return false; const m = modelRow(p), y = m && y2By(p.pos, p.name); return y && p.pos === 'WR' && m.r.yr === sea - 2 && y.yr === m.r.yr && Array.isArray(y.v) && !((m.r.sc6 || [])[Math.max(1, MODEL_MARKS[p.pos].indexOf(m.M.head))] >= 1); });
        if (!q) return null; const y = y2By(q.pos, q.name), bak = { ...y }, set = o => { Object.keys(y).forEach(k => delete y[k]); Object.assign(y, bak, { s2on: false, now0: undefined, settled: false }, o); }, txt = () => window.__t(pmnCurvePanel(q) + ' ' + pmnLivePanel(q)), R = { yr: bak.yr, mark: bak.mark, sea };
        const v = [null, 50, 60, 70, 79, null, null, null, null, null, null, null, null, 79];
        set({ settled: true, now: 79, best: 11.6, v }); R.miss = txt(); R.off = ageTableOff(q); R.missB = window.__t(y2Badge(q, y)) + ' | ' + ((bucketBadge(q).match(/title="([^"]*)"/) || [])[1] || '');
        set({ settled: true, now: 20, best: 11.6, ppg: 13.4, thin: false, v }); R.ahead = pmnSignalList(q).map(x => x[0]).join(', '); set({ settled: false, now: 20, ppg: 13.4, thin: false, v }); R.ahead0 = pmnSignalList(q).map(x => x[0]).join(', ');
        set({ settled: true, now: 79, best: 17.3, v }); R.hit = txt(); R.hitB = window.__t(y2Badge(q, y));
        set({ settled: true, now: 79, best: 0, v }); R.none = txt();
        set({ s2on: true, s2_stage: 'settled', now: 100, now0: 50, y2: 21.4, s2_ppg: 16.2, s2_g: 12, s2_thru: 13 }); R.y2 = txt(); { const s = Y2IDX.s2s; Y2IDX.s2s = bak.yr + 1; R.y2b = txt(); Y2IDX.s2s = s; } R.badge = window.__t(y2Badge(q, y).replace(/.*title="([^"]*)".*/, '$1'));
        set({ yr: sea, now: 61.1, now12: 81.9, proj: 12.6, mark: 15, starter: 12, v }); R.love = window.__t(pmnPriorTable(q, y));
        set({ yr: sea, now: 61.1, now12: 81.9, proj: 16.2, mark: 15, starter: 12, v }); R.agree = window.__t(pmnPriorTable(q, y));
        set({ yr: sea, now: 78, now12: 54.2, proj: 14.9, mark: 14, starter: 16, v }); R.low = window.__t(pmnPriorTable(q, y));
        Object.keys(y).forEach(k => delete y[k]); Object.assign(y, bak); return R; })()`);
      ok('odds: a Year 3 player to try it on', !!T, 'none valued today'); if (!T) return;
      const y1 = T.yr + 1, y2 = T.yr + 2;
      ok(`odds: a class whose Years 2 and 3 are over shows what he did (a miss)`, new RegExp(`No ${T.mark}\\+ season`).test(T.miss) && T.miss.includes('11.6 PPG') && T.miss.includes(`${y1} and ${y2}`), T.miss);
      ok('odds: and not his old odds as if they were ahead of him', !/79\.0%/.test(T.miss) && !/season in \d{4} or \d{4}/.test(T.miss), T.miss);
      ok('odds: a hit', new RegExp(`Hit ${T.mark}\\+`).test(T.hit) && T.hit.includes('17.3 PPG'), T.hit); ok('odds: no full season', /No season of 8\+ games/.test(T.none), T.none);
      ok('odds: the next-year line is back once his Year 2-3 odds are over', T.off === false, T.off);
      ok("odds: the Value chart's badge gives the same result, not the old odds", T.missB.startsWith(`No ${T.mark}+ in Y2–3`) && T.missB.includes('11.6 PPG') && T.hitB === `Hit ${T.mark}+ in Y2–3`, `${T.missB} || ${T.hitB}`);
      ok('odds: "PPG ahead of odds" is about odds still running, not a finished class', /PPG AHEAD/.test(T.ahead0) && !/PPG AHEAD/.test(T.ahead), `${T.ahead0} || ${T.ahead}`);
      ok(`odds: a Year 2 hit names that season's PPG first, and this season's with its year`, T.y2.includes(`in Year 2, 21.4 in ${y1}`) && new RegExp(`${T.sea}: 16\\.2 PPG`).test(T.y2), T.y2);
      ok('odds: before his Year 3 starts, the one season once', T.y2b.includes(`in Year 2, 21.4 in ${y1} (12 games)`) && !/16\.2/.test(T.y2b), T.y2b);
      ok("odds: the Value chart's badge says the same", T.badge.includes(`21.4 in ${y1}`), T.badge);
      ok('odds: 61% for 15+ beside a middle guess of 12.6: the card says they disagree', /don't agree/.test(T.love) && /12\.6/.test(T.love) && /under 50%/.test(T.love), T.love);
      ok('odds: nothing said when they agree', !/don't agree/.test(T.agree), T.agree); ok('odds: the starter mark counts too', /don't agree/.test(T.low) && /16\+/.test(T.low), T.low);
      const live = await ev(`P.filter(p => p && !p.pick && (V[p.id] || 0) > 0 && lifeStage(p) && lifeStage(p).y).map(p => [p.name, window.__t(pmnCurvePanel(p) + pmnLivePanel(p))])`);
      ok(`odds: no card says "this season" of a rookie year that will be last season (${live.length} cards)`, live.length > 60 && !live.some(x => /not this season|this season never counts/.test(x[1])), (live.find(x => /not this season|this season never counts/.test(x[1])) || []).join(': '));
    });
    await part('calls', async () => {
      // every card with a SELL badge over a contender BUY or HOLD, or a hot / cold call pointing the other way
      const L = await ev(`(() => { const M = strategyTagMap(); return P.filter(p => p && !p.pick && M && M.get(p.id)).map(p => { const si = sellInfo(p), t = M.get(p.id); return { n: p.name, sell: !!(si && si.flag), c: t.c, r: t.r, why: (window.__t(pmnStratPanel(p)).match(/(Both can be right|These can all be right)\\..*?(?=Reasons|$)/) || [''])[0] }; }); })()`);
      const ny = await ev('PPG_SEASON + 1'), S1 = L.filter(x => x.sell && x.c !== 'SELL'); ok(`calls: a SELL badge over a contender BUY or HOLD is explained (${S1.length} cards)`, S1.every(x => x.why.includes(`SELL badge: ${ny}, by his age`) && x.why.includes(`Contender ${x.c}: win-now points`)), S1.filter(x => !x.why).map(x => x.n).join(', '));
      const U = await ev(`(() => { const s0 = strategyTagMap, i0 = sellInfo, g0 = pmnSignalList, q = P.find(p => p && !p.pick && (V[p.id] || 0) > 0), R = {}, run = (flag, c, r, sig) => { sellInfo = () => (flag ? { flag: 'now' } : null); strategyTagMap = () => new Map([[q.id, { c, r, whyC: 'x', whyR: 'y' }]]); pmnSignalList = () => sig.map(k => [k, 'x', 'amber']); return window.__t(pmnStratPanel(q)); };
        try { R.a = run(true, 'BUY', 'SELL', []); R.b = run(false, 'BUY', 'SELL', []); R.c = run(true, 'SELL', 'SELL', []); R.d = run(false, 'BUY', 'HOLD', ['RUNNING COLD · SELL-LEAN']); R.e = run(false, 'SELL', 'BUY', ['RUNNING HOT · HOLD']); R.f = run(false, 'HOLD', 'HOLD', ['RUNNING HOT · HOLD']); } finally { strategyTagMap = s0; sellInfo = i0; pmnSignalList = g0; } return R; })()`);
      ok('calls (made up): a SELL badge over BUY: both named, and why both can be right', /Both can be right/.test(U.a) && U.a.includes(`SELL badge: ${ny}, by his age`) && /Contender BUY: win-now points/.test(U.a), U.a);
      ok('calls (made up): cold over BUY, hot over SELL: explained', /Running cold/.test(U.d) && /Running hot/.test(U.e), `${U.d} || ${U.e}`);
      ok('calls (made up): nothing to explain when nothing disagrees, or only the two tiles do', ![U.b, U.c, U.f].some(x => /can (both|all)? ?be right/.test(x)), JSON.stringify([U.b, U.c, U.f]));
      // risers: the card's call is Scout's, on the edition's own and with a WATCH, a HOLD and an IR stint made up
      await ev(`switchTab('scout')`); await sleep(1200);
      const made = await ev(`(() => { const L = SCOUT_RPT.ed.up.map(u => [u, P.find(p => p && !p.pick && p.pos === u.pos && aliasKey(p.name) === aliasKey(u.n) && (V[p.id] || 0) > 0)]).filter(x => x[1]); SCOUT_RPT.art = SCOUT_RPT.art || {}; const N = SCOUT_RPT.art.notes = SCOUT_RPT.art.notes || {};
        SCOUT_RPT.ed.built = new Date().toISOString().slice(0, 16) + 'Z'; if (L[0]) { N[L[0][0].n] = { tag: 'WATCH', t: 'Takeaway 1. Role score 26 to 76; expect about 7.1 a game.' }; L[0][0].late = null; } if (L[1]) N[L[1][0].n] = { tag: 'HOLD', t: 'Role score 31 to 63. Borrowed while a teammate is out.' }; window.__out0 = DEPTH.out; if (L[2]) DEPTH.out = { ...(DEPTH.out || {}), [String(L[2][1].sleeperId || L[2][1].sid)]: 'IR' }; renderBuySell(); return L.map(x => x[1].id); })()`);
      await ev(`(st.scoutAll = { ...(st.scoutAll || {}), bs_buy: true }, renderBuySell(), 1)`); await sleep(300);
      const sc = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('[data-bscard="buy"] [data-player]')].map(b => { let r = b; while (r && !/items-start justify-between/.test(r.className)) r = r.parentElement; const t = [...r.querySelectorAll('span')].filter(x => /tracking-wide/.test(x.className) && /^(BUY|WAIT A GAME|WATCH|HOLD|INJURY)$/.test(x.textContent.trim())).pop(); return [b.dataset.player, t ? t.textContent.trim() : '']; })));
      const cd = await ev(`Object.fromEntries(${JSON.stringify(made)}.map(id => [id, (pmnSignalList(P[id]).map(x => x[0]).find(x => x.startsWith('ROLE RISER')) || '').replace('ROLE RISER · ', '')]))`);
      const seen = made.filter(id => sc[id]), diff = seen.filter(id => sc[id] !== cd[id]);
      ok(`calls: a riser's call on the card is Scout's (${seen.length} risers: ${[...new Set(seen.map(id => sc[id]))].join(', ')})`, seen.length >= 5 && !diff.length && ['WATCH', 'HOLD', 'INJURY'].every(t => seen.some(id => sc[id] === t)), diff.map(id => `${id}: Scout ${sc[id]}, card ${cd[id]}`).join('; ') || seen.map(id => sc[id]).join(','));
      const old = await ev(`(() => { const R = SCOUT_RPT.ed, b = R.built, on = r => { const n = Array.isArray(r) ? r[0] : r.n, pos = Array.isArray(r) ? r[1] : r.pos; return P.find(p => p && !p.pick && p.pos === pos && aliasKey(p.name) === aliasKey(n)); }, q = [...R.hot, ...R.cold, ...R.up].map(on).filter(Boolean), cnt = () => q.filter(p => pmnSignalList(p).some(x => /^(RUNNING|ROLE RISER)/.test(x[0]))).length, a = cnt(), at = d => { R.built = new Date(Date.now() - d * 864e5).toISOString().slice(0, 16) + 'Z'; const n = cnt(); R.built = b; return n; }; return { a, d30: at(30), d50: at(50), wk: q.map(p => pmnSignalList(p).find(x => /^RUNNING/.test(x[0]))).filter(Boolean).every(x => /^Weekly Report Week \\d+: /.test(x[1])) }; })()`);
      ok('calls: the report\'s calls last the six weeks they were graded on (30 days on, 50 days off)', old.a > 10 && old.d30 === old.a && old.d50 === 0, old); ok('calls: hot and cold say which week they are from', old.wk, old);
      await ev(`(DEPTH.out = window.__out0, switchTab('chart'), 1)`);
    });
    await part('injury', async () => {
      const R = await ev(`(() => { const q = P.find(p => p && !p.pick && ['RB', 'WR', 'TE'].includes(p.pos) && (V[p.id] || 0) > 0 && !injNow(p) && /Top 6/.test(window.__t(pmnSeasonPanel(p)))); if (!q) return null; const sid = String(q.sid || q.sleeperId), o0 = DEPTH.out, i0 = DEPTH.inj, R = { n: q.name, fit: window.__t(pmnSeasonPanel(q)) }, hd = () => { const d = document.createElement('div'); d.innerHTML = pmnHeaderHtml(q, 'player'); const s = [...d.querySelectorAll('span')].find(x => /^(IR|Out|Questionable|Doubtful)/.test(x.textContent)); return s ? s.textContent + '|' + s.className : ''; };
        DEPTH.out = { ...(o0 || {}), [sid]: 'IR' }; R.ir = window.__t(pmnSeasonPanel(q)); R.irH = hd(); DEPTH.out = o0; DEPTH.inj = { ...(i0 || {}), [sid]: ['Out', 'Knee'] }; R.out = window.__t(pmnSeasonPanel(q)); R.outH = hd(); DEPTH.inj = { ...(i0 || {}), [sid]: ['Questionable', 'Knee'] }; R.q = window.__t(pmnSeasonPanel(q)); R.qH = hd(); DEPTH.inj = i0; return R; })()`);
      ok('injury: a healthy player with finish odds to try it on', !!R, 'none'); if (!R) return;
      ok('injury: on IR there are no rest-of-season finish odds, and the card says why', !/Top 6/.test(R.ir) && /On IR/.test(R.ir), R.ir); ok('injury: listed Out: the odds stay, with a line that they don\'t count it', /Top 6/.test(R.out) && /listed Out/.test(R.out), R.out);
      // (Gemini, Dec 22) a tag left over from last week, by Sleeper's own feed (index.html injLeft): the card says why there's a projection under a red tag
      const W = await ev(`(() => { const q = P.find(p => p && p.name === ${JSON.stringify(R.n)}), sid = String(q.sid || q.sleeperId), i0 = DEPTH.inj, o0 = DEPTH.out, s0 = PROJ.sl[sid], n0 = NFL_ST, put = x => { PROJ.sl[sid] = x; }, day = '2026-12-20', tag = (t, back) => put({ ...s0, date: day, player: { ...s0.player, injury_status: t, metadata: { injury_return_date: back } } }), t = () => window.__t(pmnSeasonPanel(q)), R = {};
        DEPTH.inj = { ...(i0 || {}), [sid]: ['Out', 'Knee'] }; tag('Out', day); R.old = t(); NFL_ST = { ...(n0 || {}), season: PROJ.doc.season, season_type: 'post' }; R.over = t(); NFL_ST = n0; tag('Out', '2026-12-27'); R.now = t(); DEPTH.inj = i0; DEPTH.out = { ...(o0 || {}), [sid]: 'IR' }; tag('IR', day); R.ir = t(); DEPTH.out = o0; put(s0); R.end = t(); return R; })()`);
      ok('injury: an Out tag left over from last week: the projection says so, and the line gives the week he\'s back', /Week 15 proj [\d.]+ ?was Out/.test(W.old) && /Sleeper still lists him Out, but has him back for Week 15\./.test(W.old) && !/don.t count that/.test(W.old) && /Top 6/.test(W.old), W.old);
      ok('injury: due off IR: the projection says so, still no finish odds', /Week 15 proj [\d.]+ ?due off IR/.test(W.ir) && /On IR/.test(W.ir) && !/Top 6/.test(W.ir), W.ir);
      ok('injury: out for this game: no projection, the usual line', !/Week 15 proj/.test(W.now) && /listed Out, and these odds don.t count that/.test(W.now) && !/was Out/.test(W.now), W.now);
      ok('injury: once the season is over an old tag isn\'t news', /season over/.test(W.over) && !/was Out/.test(W.over) && W.end === R.fit, W.over);
      ok('injury: healthy or Questionable: no such line', !/listed/.test(R.fit) && !/listed/.test(R.q) && /Top 6/.test(R.q), R.q); ok('injury: Questionable is amber, Out and IR red, as on Scout', /amber/.test(R.qH) && !/rose/.test(R.qH) && /rose/.test(R.outH) && /rose/.test(R.irH), [R.qH, R.outH, R.irH].join(' || '));
    });
    await part('same', async () => {
      await ev(`(st.pos = 'ALL', st.q = '', switchTab('chart'), renderChart(), 1)`); await sleep(400);
      for (let i = 0; i < 12; i++) { const m = await page.$('[data-chartmore]'); if (!m) break; await m.click(); await sleep(120); }
      const ch = await page.evaluate(() => [...document.querySelectorAll('#chartBody tr')].map(tr => { const b = tr.querySelector('[data-player]'); return b ? [+b.dataset.player, [...tr.cells].map(c => c.innerText.replace(/\s+/g, ' ').trim())] : null; }).filter(Boolean));
      const C = await ev(`${JSON.stringify(ch.map(x => x[0]))}.map(id => { openPlayerModal(id); const h = document.getElementById('pmnHeader').innerText.replace(/\\s+/g, ' '), v = window.__card('value'); return [h, v]; })`);
      const off = { v: [], r: [], k: [], s: [] }; let nr = 0;
      ch.forEach(([, c], i) => { const [h, v] = C[i], nm = h.slice(0, 24), rk = (c[1].match(/^(QB|RB|WR|TE)(\d+) /) || []).slice(1).join(''); if (!v.includes(c[6])) off.v.push(nm); if (rk) { nr++; if (!new RegExp(`\\b${rk}\\b`).test(h)) off.r.push(`${nm} ${rk}`); } if (!v.includes(c[4])) off.k.push(`${nm} ${c[4]}`); const sp = (v.match(/KTC vs FC (\S+)/) || [])[1] || '—'; if (sp !== c[5]) off.s.push(`${nm}: chart ${c[5]}, card ${sp}`); });
      ok(`same: value on the Value chart (${ch.length} rows)`, ch.length > 400 && !off.v.length, off.v.slice(0, 5).join('; ')); ok(`same: position rank (${nr})`, nr > 300 && !off.r.length, off.r.slice(0, 5).join('; ')); ok('same: KTC / FantasyCalc as published', !off.k.length, off.k.slice(0, 5).join('; ')); ok('same: KTC vs FC, to the sign', !off.s.length, `${off.s.length}: ${off.s.slice(0, 5).join('; ')}`);
      // Stats → Players and Projections against the card's season line
      const line = await ev(`Object.fromEntries(P.filter(p => p && !p.pick && (V[p.id] || 0) > 0).map(p => { const t = window.__t(pmnSeasonPanel(p)); return [p.id, [(t.match(/(\\d+) G · (\\S+) PPG · (\\S+) pts/) || []).slice(1), (t.match(/Week \\d+ proj ([\\d.]+)/) || [])[1] || '']]; }))`);
      const ds = []; let ns = 0;
      for (const pos of ['QB', 'RB', 'WR', 'TE']) { await ev(`(switchTab('stats'), STV.sub = 'players', STV.pos = '${pos}', STV.minG = 1, STV.show = 2000, renderStats(), 1)`); await sleep(500);
        const T = await page.evaluate(() => { const t = document.querySelector('#statsBox table'); return t ? { H: [...t.querySelectorAll('thead th')].map(x => x.innerText.split('\n')[0].replace(/ [▾▴].*/, '').trim().toUpperCase()), R: [...t.querySelectorAll('tbody tr')].map(tr => { const b = tr.querySelector('[data-player]'); return b ? [b.dataset.player, [...tr.cells].map(c => c.innerText.replace(/\s+/g, ' ').trim())] : null; }).filter(Boolean) } : null; });
        if (!T) continue; const g = T.H.indexOf('G'), p = T.H.indexOf('PPG'), q = T.H.indexOf('PTS'); T.R.forEach(([id, c]) => { const l = line[id]; if (!l) return; ns++; if (!(l[0][0] === c[g] && l[0][1] === c[p] && l[0][2].replace(/,/g, '') === c[q].replace(/,/g, ''))) ds.push(`${c[0]}: ${l[0]} / ${c[g]} ${c[p]} ${c[q]}`); }); }
      ok(`same: games, PPG and points on Stats (${ns} players)`, ns > 250 && !ds.length, ds.slice(0, 4).join('; '));
      await ev(`(STV.sub = 'proj', PROJ.pos = 'ALL', PROJ.owner = 'all', PROJ.show = 2000, renderStats(), 1)`); await sleep(900);
      const pj = await page.evaluate(() => { const t = document.querySelector('#projPane table'); return t ? [...t.querySelectorAll('tbody tr')].map(tr => { const b = tr.querySelector('[data-player]'); return b ? [b.dataset.player, tr.cells[3].innerText.trim()] : null; }).filter(Boolean) : []; }), dp = pj.filter(([id, v]) => line[id] && line[id][1] !== v);
      ok(`same: this week's projection on Projections (${pj.length} players)`, pj.length > 150 && !dp.length, dp.slice(0, 5).map(x => `${x} card ${line[x[0]][1]}`).join('; '));
      // comps against Profile Buckets, whoever is opened first there
      await ev(`switchTab('buckets')`); let fr = null; for (let i = 0; i < 40 && !fr; i++) { await sleep(300); fr = page.frames().find(f => f.url().includes('bucket-explorer.html')); } for (let i = 0; i < 40; i++) { try { if (await fr.evaluate(() => !!(window.__bev && ['WR', 'RB', 'TE', 'QB'].every(p => (window.__bev(`wrmS('${p}')`).rows || []).length)))) break; } catch (e) { /* loading */ } await sleep(300); }
      const mine = await ev(`(() => { const o = {}; Object.entries(MODEL).forEach(([pos, M]) => M.rows.forEach(r => { o[pos + r.n + r.yr] = pmnStatComps(pos, M, r).map(x => x.n + x.yr).join('|'); })); return o; })()`);
      const theirs = first => fr.evaluate(f => { const o = {}, k = window.__bev('wrmStatComps'); ['WR', 'RB', 'TE', 'QB'].forEach(pos => { const s = window.__bev(`wrmS('${pos}')`), L = s.rows; delete s._sd; k(f ? L.slice().sort((a, b) => (a.pk || 999) - (b.pk || 999))[f] : L[0]); L.forEach(r => { o[pos + r.n + r.yr] = k(r).map(x => x.n + x.yr).join('|'); }); }); return o; }, first);
      const d1 = await theirs(0), d2 = await theirs(3), w1 = Object.keys(mine).filter(k => d1[k] !== mine[k]), w2 = Object.keys(mine).filter(k => d2[k] !== mine[k]);
      ok(`same: comps on Profile Buckets, whoever is opened first there (${Object.keys(mine).length} players)`, Object.keys(d1).length > 1000 && !w1.length && !w2.length, `${w1.length} and ${w2.length} differ: ${[...w1, ...w2].slice(0, 6).join(', ')}`);
      await ev(`switchTab('chart')`);
    });
    await part('words', async () => {
      const A = await ev(`(() => { const o = { zero: [], none: [], since: [], ppg: [] }; P.forEach(p => { if (!p || p.pick || !((V[p.id] || 0) > 0)) return; const c = pmnCompsPanel(p), l = window.__t(pmnLadderPanel(p)), a = window.__t(pmnAgePanel(p)); if (/>0\\.0</.test(c)) o.zero.push(p.name); if (/>none</.test(c)) o.none.push(p.name); if (/since \\d{4}/.test(l)) o.since.push(p.name); if (/next season/.test(a) || /(^|[ (])\\d+ PPG in \\d{4}/.test(a)) o.ppg.push(p.name + ': ' + a.slice(0, 120)); }); return o; })()`);
      ok('words: a comp who never played a season reads "none", not 0.0 PPG', !A.zero.length && A.none.length > 5, `${A.zero.length} cards: ${A.zero.slice(0, 4).join(', ')}`);
      ok('words: seasons at each PPG level says which seasons it covers', !A.since.length, `${A.since.length} cards: ${A.since.slice(0, 4).join(', ')}`);
      ok('words: next-year odds name the year, and PPG to one decimal', !A.ppg.length, A.ppg.slice(0, 2).join(' || '));
      const t17 = await ev(`(x => x.tgt + ' | ' + x.paren)(nextYearText({ kind: 'table', k: 20, n: 40, odds: 50, ppg: 17, season: 2026, ageS: 25 }))`); ok('words (made up): 17 PPG in 2026 reads 17.0, and the odds are for 2027', /in 2027/.test(t17) && /17\.0 PPG in 2026/.test(t17), t17);
      const st1 = await ev(`(async () => { const cur = STATS.index.current; await statsLoad(cur - 1); const F = STATS.files[cur - 1], F1 = STATS.files[cur], q = P.find(p => { if (!p || p.pick || !['RB', 'WR', 'TE'].includes(p.pos) || !((V[p.id] || 0) > 0)) return false; const a = statsPlFor(F, p), b = statsPlFor(F1, p); return a && b && a.rows.length > 10 && a.rows.some(r => r.opp === 'LA') && b.rows.length > 5; }); openPlayerModal(q.id); st.pm.season = cur - 1; const last = window.__card('stats'), opp = [...document.querySelectorAll('#pmnStatsWrap tbody tr td:nth-child(2)')].map(x => x.textContent); st.pm.season = cur; const now = window.__card('stats'); return { n: q.name, last, now, opp, cur }; })()`);
      ok('words: the Rams are LAR on the Stats tab, as everywhere else', st1.opp.includes('LAR') && !st1.opp.includes('LA'), `${st1.n}: ${st1.opp.join(' ')}`);
      ok('words: "next 4" games only on a season being played', /next 4/i.test(st1.now) && !/next 4/i.test(st1.last) && new RegExp(`end of ${st1.cur - 1}`, 'i').test(st1.last), st1.last.slice(0, 260));
      const pk = await ev(`(() => { const p = P.find(x => x && x.pick && x.ktcKey && !x.alt); openPlayerModal(p.id); return window.__card('value'); })()`); ok("words: a pick's card ranks him among picks, not players", /Pick rank/i.test(pk) && !/the player’s rank/.test(pk), pk.slice(-260));
      const pr = await ev(`(async () => { pmnBoard({ name: 'x', pos: 'QB' }); for (let i = 0; i < 20 && !PMN_BOARD; i++) await new Promise(r => setTimeout(r, 100)); const M = MODEL.WR, r = M.rows.filter(x => x.yr > Y2IDX.season && !(x.st === 'final' && x.pk)).sort((a, b) => (a.rk || 999) - (b.rk || 999))[0]; if (!r) return ''; openModelCard({ name: r.n, pos: 'WR', yr: r.yr }); return document.getElementById('pmn').innerText.replace(/\\s+/g, ' '); })()`);
      if (pr) ok('words: the board date reads as a date', /consensus, [A-Z][a-z]{2} \d+, \d{4}/.test(pr) && !/consensus, \d{4}-/.test(pr) && /Not drafted yet/.test(pr), pr.slice(0, 420)); else console.log('note words: every prospect in the model file is drafted (April to the next class), so the board date is not checked');
      const an = await ev(`(() => { const R = SCOUT_RPT.ed, h = R.hot[0], q = P.find(p => p && !p.pick && p.pos === h[1] && aliasKey(p.name) === aliasKey(h[0])), b = h[5], o = {}; [11.8, 8.3, 18.1, 10.2, 21.5].forEach(v => { h[5] = v; o[v] = (pmnSignalList(q).find(x => /HOT/.test(x[0])) || ['', ''])[1].match(/on (an? [\\d.]+)-point/)?.[1]; }); h[5] = b; return o; })()`); ok('words: "an 11.8-point", "a 10.2-point"', an['11.8'] === 'an 11.8' && an['8.3'] === 'an 8.3' && an['18.1'] === 'an 18.1' && an['10.2'] === 'a 10.2' && an['21.5'] === 'a 21.5', an);
      // a redraw keeps the fold he opened
      const fd = await ev(`(() => { const M = strategyTagMap(), p = P.find(x => x && !x.pick && M.get(x.id)); openPlayerModal(p.id); const d = document.querySelector('#pmnOverview details'); d.open = true; renderPmNl(); const a = document.querySelector('#pmnOverview details').open; const q = P.find(x => x && !x.pick && x !== p && M.get(x.id)); openPlayerModal(q.id); return [a, document.querySelector('#pmnOverview details').open]; })()`); ok('words: a file coming in late does not close "Reasons & track record" (and the next card starts closed)', fd[0] === true && fd[1] === false, fd);
      ok('words: no page errors', !S.errs.length, S.errs.slice(0, 2).join(' | '));
    });
    await S.ctx.close();
  }
  await part('late', async () => {
    // the betting lines and the depth charts answer only after the card is up and everything else is in (a Tuesday morning)
    let who = null, freeL, freeD; const gate = { 'data/lines.json': new Promise(r => { freeL = r; }), 'data/depth-chart.json': new Promise(r => { freeD = r; }) };
    // a starting WR the daily file has healthy, made Questionable in the depth-chart file (the only one that carries it at his position)
    const files = { 'data/depth-chart.json': d => { const ci = Object.fromEntries(d.cols.map((c, i) => [c, i])), day = disk('depth.json'), kt = new Set(disk('ktc.json').players.map(p => String(p.sleeperId))); outer: for (const L of Object.values(d.teams)) for (const r of L) { const id = String(r[ci.sid]); if (['LWR', 'RWR'].includes(r[ci.slot]) && Number(r[ci.o]) === 1 && kt.has(id) && !(day.inj || {})[id] && !(day.out || {})[id]) { r[ci.inj] = 'Questionable'; who = id; break outer; } } return d; } };
    const S = await open(NOW, { files, gate }), { ev } = S, head = () => ev(`document.getElementById('pmnHeader').innerText.replace(/\\s+/g, ' ')`), rank = async () => ((await ev(`document.getElementById('pmnOverview').innerText.replace(/\\s+/g, ' ')`)).match(/Sched #(\d+)/) || [])[1] || '';
    await ev(`(async () => { await statsLoad(); await statsLoad(STATS.index.current); await loadHistory(); projLoad(); frLoad(); scoutReportLoad(); tradeCountsLoad(); await loadSched(STATS.index.current); return 1; })()`); for (let i = 0; i < 40 && !(await ev(`!!(PROJ.doc && schedOf(STATS.index.current) && FR && SCOUT_RPT)`)); i++) await sleep(150);
    const ids = await ev(`P.filter(p => p && !p.pick && (V[p.id] || 0) > 0 && ['RB', 'WR', 'TE'].includes(p.pos) && p.team && p.team !== 'FA').slice(0, 25).map(p => p.id)`), early = [];
    for (const id of ids) { await S.card(id, 'overview'); early.push(await rank()); }
    await S.card(ids[0], 'overview'); freeL(); for (let i = 0; i < 20 && !(await ev('!!LINES.data')); i++) await sleep(150); await sleep(2500); const got = await rank();
    await ev(`statsLoad(STATS.index.current - 1).then(() => 1)`); await sleep(300);   // the Edge reads last season's file too
    const truth = await ev(`${JSON.stringify(ids)}.map(id => { const m = schedEdgeNext4(P[id].pos), r = m && m[teamKey(P[id].team)]; return r ? String(r.rk) : ''; })`);
    ok('late: an open card picks up his schedule rank when the lines come in', truth[0] !== '' && got === truth[0], `card #${got}, Schedule Edge #${truth[0]}`);
    ok('late: no other rank is shown while they are on their way', early.every((r, i) => !r || r === truth[i]), early.map((r, i) => `${r || '-'}/${truth[i]}`).join(' '));
    for (let i = 0; i < 10 && !S.n['data/depth-chart.json']; i++) await sleep(150); ok('late: the card asks for the depth charts itself', S.n['data/depth-chart.json'] > 0, 'never asked for'); freeD(); await sleep(300);
    const pid = who && await ev(`(p => (p ? p.id : null))(P.find(x => x && !x.pick && String(x.sleeperId || x.sid) === '${who}'))`); if (pid != null) { await ev(`(openPlayerModal(${pid}), 1)`); await sleep(900); } ok('late: Questionable shows without opening Scout first', pid != null && /Questionable/.test(await head()), `${who}: ${await head()}`);
    const many = Object.entries(S.n).filter(([k, c]) => c > 3 && /^data|^ppg|^ktc|schedule/.test(k)); ok('late: no file is asked for over and over', !many.length, many.join(' ')); ok('late: no page errors', !S.errs.length, S.errs.slice(0, 2).join(' | ')); await S.ctx.close();
  });
  await part('moments', async () => {
    const vet = `P.filter(p => p && !p.pick && (V[p.id] || 0) > 0 && p.pos === 'RB' && modelRow(p) && modelRow(p).r.yr < 2025)`;
    { // Sunday afternoon of Week 15: some games over, some on, some to come
      const S = await open({ now: '2026-12-20T19:30Z', week: 15, type: 'regular' }), { ev, B } = S; await S.warm();
      const L = await ev(`P.filter(p => p && !p.pick && (V[p.id] || 0) > 0).map(p => [(PROJ.sl[String(p.sleeperId)] || {}).team || p.team, (window.__t(pmnSeasonPanel(p)).match(/Week 15 proj [\\d.]+( · (?:played|playing now))?/) || [])[0] || '', p.name]).filter(x => x[1])`);
      const tm = t => ({ LAR: 'LA' }[t] || t), state = t => B.statusOf(15, t) || B.statusOf(15, tm(t)) || 'pre_game', bad = L.filter(([t, x]) => (/ · played$/.test(x) ? 'complete' : / · playing now$/.test(x) ? 'in_game' : 'pre_game') !== state(t));
      const kinds = new Set(L.map(x => state(x[0]))); ok(`moments: Sunday, Week 15: the projection says played or playing now, as the games stand (${L.length} cards, ${[...kinds].join(' / ')})`, L.length > 150 && kinds.size >= 2 && !bad.length, `${bad.length}: ${bad.slice(0, 4).map(x => `${x[2]} (${state(x[0])}): ${x[1]}`).join('; ')}`);
      ok('moments: Sunday: "this season" says how far its stats go', /This season · 2026, through Week 14/i.test(await S.card(await ev(`${vet}[0].id`), 'overview')), ''); ok('moments: Sunday: no page errors', !S.errs.length, S.errs[0]); await S.ctx.close(); }
    const fin = { 'data/stats/2026.json': b => ({ ...b, final: true, weeks: 18 }), 'data/stats/index.json': b => ({ ...b, current: 2026, seasons: b.seasons.filter(s => s.season <= 2026).map(s => (s.season === 2026 ? { ...s, final: true, weeks: 18 } : s)) }), ...Object.fromEntries(['wr', 'rb', 'te', 'qb'].map(p => [`data/predraft-${p}.json`, b => ({ ...b, lcs: 2025 })])) };
    const rook = `P.find(p => p && !p.pick && (V[p.id] || 0) > 0 && modelRow(p) && modelRow(p).r.yr === 2026 && (s => s && !s.none && s.A.g > 5)(pmnSeasonAgg(p)))`;
    { // January: the season is over, the model files haven't taken it in yet
      const S = await open({ now: '2027-01-20T18:00Z', week: 2, type: 'post' }, { files: fin }), { ev } = S; await S.warm(); const v = await ev(`${vet}[0].id`), o = await S.card(v, 'overview'), s = await S.card(v, 'stats');
      ok('moments: January: this season is final, with no finish odds left', /This season · 2026, final/i.test(o) && !/Rest of season/i.test(o), o.slice(0, 500)); ok('moments: January: the projection says the season is over', !/proj \d/.test(o) || /Week \d+ proj [\d.]+ · season over/.test(o), (o.match(/.{0,30}proj [\d.]+.{0,20}/) || [])[0]);
      ok('moments: January: the Role Forecast is the season\'s last one', !/next 4 /i.test(s.slice(0, 400)), s.slice(0, 300)); const l = await ev(`(p => p && window.__t(pmnLadderPanel(p)))(${rook})`); ok("moments: January: a rookie's finished season isn't \"no season yet\"", /2026 season \([\d.]+ PPG in \d+ games\) joins this count in March 2027/.test(l || ''), l);
      ok('moments: January: no page errors', !S.errs.length, S.errs[0]); await S.ctx.close(); }
    const may = { now: '2027-05-10T18:00Z', week: 0, type: 'off', season: 2027, fresh: true, noSched: true, projSeason: 2026, projWeek: 18 };
    { const S = await open(may, { files: fin }), { ev } = S; await S.warm(); const v = await ev(`${vet}[0].id`), o = await S.card(v, 'overview');
      ok('moments: May: last season is called last season', /Last season · 2026/i.test(o) && !/This season/i.test(o), o.slice(0, 500)); ok("moments: May: so is its projection, as on Projections", !/proj \d/.test(o) || /Last season's Week 18 proj/.test(o), (o.match(/.{0,30}proj [\d.]+.{0,20}/) || [])[0]);
      const g = await ev(`(() => { const R = SCOUT_RPT.ed, q = [...R.hot, ...R.cold].map(h => P.find(p => p && !p.pick && p.pos === h[1] && aliasKey(p.name) === aliasKey(h[0]))).filter(Boolean); return [q.length, q.filter(p => pmnSignalList(p).some(x => /^RUNNING/.test(x[0]))).map(p => p.name)]; })()`); ok("moments: May: last season's hot and cold calls are gone", g[0] > 5 && !g[1].length, g[1].slice(0, 4).join(', '));
      ok('moments: May: no page errors', !S.errs.length, S.errs[0]); await S.ctx.close(); }
    { // Week 1 of the next season: the stats files are still last season's until Tuesday
      const S = await open({ now: '2027-09-12T19:30Z', week: 1, type: 'regular', season: 2027, fresh: true, status: 'in_season' }, { files: fin }), { ev } = S; await S.warm(); await sleep(600); const v = await ev(`${vet}[0].id`), o = await S.card(v, 'overview'); for (let i = 0; i < 50 && !(await ev('!!schedOf(2027)')); i++) await sleep(200);   // the card asks for the new season's schedule
      ok('moments: Week 1: last season\'s stats aren\'t "This season", and the card says when the new ones come', /Last season · 2026/i.test(o) && !/This season/i.test(o) && /2027 stats start with Tuesday's update/.test(o), o.slice(0, 500));
      const pj = await ev(`P.filter(p => p && !p.pick && (V[p.id] || 0) > 0).map(p => [(PROJ.sl[String(p.sleeperId)] || {}).team || p.team, (window.__t(pmnSeasonPanel(p)).match(/(Last season's )?Week 1 proj [\\d.]+( · (?:played|playing now))?/) || [])[0] || '']).filter(x => x[1])`), st = t => S.B.statusOf(1, t) || S.B.statusOf(1, { LAR: 'LA' }[t] || t) || 'pre_game';
      ok(`moments: Week 1: this week's projections, marked as the games stand (${pj.length} cards)`, pj.length > 100 && pj.every(([t, x]) => !/^Last/.test(x) && (/ · played$/.test(x) ? 'complete' : / · playing now$/.test(x) ? 'in_game' : 'pre_game') === st(t)), pj.find(([t, x]) => (/ · played$/.test(x) ? 'complete' : / · playing now$/.test(x) ? 'in_game' : 'pre_game') !== st(t)));
      ok('moments: Week 1: the schedule is not asked for over and over', Object.entries(S.n).filter(([k]) => /schedule/.test(k)).every(x => x[1] <= 6), Object.entries(S.n).filter(([k]) => /schedule/.test(k)).join(' ')); ok('moments: Week 1: no page errors', !S.errs.length, S.errs[0]); await S.ctx.close(); }
    { // after the draft (fixtures/postdraft, as the builders write it): a drafted rookie no value source lists yet
      const S = await open(may, { files: { ...fin, ...Object.fromEntries(['wr', 'rb', 'te', 'qb'].map(p => [`data/predraft-${p}.json`, () => disk(`tests/site/fixtures/postdraft/predraft-${p}.json`)])) } }), { ev } = S;
      const t = await ev(`(async () => { const r = MODEL.WR.rows.find(x => x.yr === 2027 && x.pk && x.rd); openModelCard({ name: r.n, pos: 'WR', yr: 2027 }); await new Promise(q => setTimeout(q, 900)); return [r.n, r.rd, r.pk, document.getElementById('pmn').innerText.replace(/\\s+/g, ' ')]; })()`);
      ok('moments: after the draft: a drafted rookie isn\'t "not drafted yet"', !/Not drafted yet|until the draft/.test(t[3]) && t[3].includes(`Rd ${t[1]} Pick ${t[2]}`) && /Drafted in round/.test(t[3]), t[3].slice(0, 420)); await S.ctx.close(); }
  });
  await part('phone', async () => {
    const S = await open(NOW, { width: 390 }), { ev, page } = S; await S.warm(); const back = async () => { await page.goBack({ timeout: 4000 }).catch(() => {}); await sleep(600); }, st = async () => [await ev(`pmIsOpen()`), await ev('st.tab')];
    await ev(`switchTab('calc')`); await ev(`switchTab('chart')`); await sleep(500); const v = await ev(`P.filter(p => p && !p.pick && (V[p.id] || 0) > 0 && modelRow(p) && modelRow(p).r.yr < 2025)[0].id`), kinds = { player: `openPlayerModal(${v})`, pick: `openPlayerModal(P.find(p => p && p.pick && !p.alt).id)`, past: `openModelCard({ name: 'Todd Gurley', pos: 'RB', yr: 2015 })`, prospect: `openModelCard((r => ({ name: r.n, pos: 'WR', yr: r.yr }))(MODEL.WR.rows.find(x => x.yr > Y2IDX.season && x.rk === 1)))`, stats: `openStatsCard((x => ({ gid: x.gid, name: x.n, pos: x.pos, team: '' }))(STATS.files[STATS.index.current].players.find(x => statsPid(x.sl, x) == null && x.pos === 'WR')))` };
    for (const [k, js] of Object.entries(kinds)) { await ev(`(${js}, 1)`); await sleep(500); const tabs = await page.evaluate(() => [...document.querySelectorAll('#pmnTabs [data-pmntab]')].filter(b => !b.classList.contains('hidden')).map(b => b.dataset.pmntab)), wide = []; for (const t of tabs.length ? tabs : ['value']) { if (tabs.length > 1) await ev(`window.__card('${t}')`); await sleep(150); const o = await page.evaluate(() => [document.documentElement.scrollWidth - innerWidth, document.getElementById('pmnScroll').scrollWidth - document.getElementById('pmnScroll').clientWidth]); if (o[0] > 2 || o[1] > 2) wide.push(`${t} ${o}`); }
      ok(`phone: a ${k} card has no sideways scroll`, !wide.length, wide.join('; ')); await back(); const a = await st(); ok(`phone: Back closes a ${k} card and stays on the tab`, a[0] === false && a[1] === 'chart', a); }
    await ev(`(openPlayerModal(${v}), window.__card('outlook'), 1)`); await sleep(300); const c = page.locator('#pmn [data-pmncomp]').first(), nm = (await c.innerText()).split('\n')[0]; await c.tap(); await sleep(600); const h = await ev(`document.getElementById('pmnName').textContent`); ok("phone: a comp opens that player's card", h.trim() === nm.trim(), `${nm} -> ${h}`); await back(); ok('phone: Back closes it', (await st())[0] === false, await st());
    await ev(`(openPlayerModal(${v}), 1)`); await page.locator('#pmnClose').tap(); await back(); ok('phone: Back after the X goes to the tab before', (await st()).join() === 'false,calc', await st());
    await ev(`switchTab('trades')`); await sleep(2500); await ev(`switchTab('chart')`); await sleep(300); await ev(`(openPlayerModal(${v}), window.__card('value'), 1)`); await sleep(300); await page.locator('#pmn a[data-trq]').first().tap(); await sleep(2500); const at = await st(), f = page.frames().find(x => x.url().includes('trades.html')); ok('phone: See his trades opens the Trade Log on him', at[1] === 'trades' && /pid=/.test(f ? f.url() : ''), f && f.url()); await back(); ok('phone: one Back from there returns to the chart', (await st()).join() === 'false,chart', await st());
    ok('phone: no page errors', !S.errs.length, S.errs.slice(0, 2).join(' | ')); await S.ctx.close();
  });
} finally { await browser.close(); srv.close(); }
console.log(`\n${pass} passed, ${fail} failed`); process.exitCode = fail ? 1 : 0;
