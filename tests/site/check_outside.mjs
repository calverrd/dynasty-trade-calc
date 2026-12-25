// What comes from outside, and what doesn't come at all (Dec 24 2026, from Gemini's audit of the whole repo). Headless Chromium, a made-up league, no network:
//   A. another site names a tab "dtc:..." and sends it here, by a link or window.open: nothing it wrote is saved and nothing runs, then or after a reload.
//      The page's own reload still brings its note, once, by its history entry (check_paths part K has the whole trip with storage off)
//   B. a saved league with code in every field: every tab opens and none of it runs. The same with code in every name Sleeper sends (the league's, the teams', the divisions'). A good saved league comes back as it was
//   C. Trade Log: a month that doesn't load keeps its button, and the second try brings its trades
//   D. projections: neither our file nor Sleeper's comes, then both do: the page asks again by itself after a minute (it kept the empty answer for the visit)
//   E. the Draft Board on its own (?league=): a league that has renewed shows this season's draft until it's held, then the next one
//   F. TE premium: a tight end's FantasyCalc 30-day change is in points of the price shown, the other positions' as FantasyCalc has it
//   G. a trade of a player for FAAB alone changes nothing in the Auto fit; one where FAAB only balances the deal still counts
//   H. a team's top kicker is ruled out: our kicker model goes to the one who fills in; both out: no one gets points
//   I. every page of the site asks search engines to stay away
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_outside.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8871), HERE = `http://127.0.0.1:${PORT}`, OUT = `http://localhost:${PORT + 1}`;   // two sites, as the browser sees them
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const { L, body } = buildLeague(ROOT), HOOK = '    function all() {', PWN = '"><img src=x onerror="window.__ran=1">';
const PWN_UP = `"><img src=x onerror="${[...'window.__ran=1'].map(ch => `&#${ch.charCodeAt(0)};`).join('')}">`;   // the same with its letters as numbers: it still runs after toUpperCase
const DEAD = new Set(), TYPE = { '.html': 'text/html', '.json': 'application/json', '.css': 'text/css', '.js': 'text/javascript' };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if ([...DEAD].some(x => u.includes(x)) || !f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f);
  if (u === '/' || u === '/index.html') b = b.toString('utf8').replace(HOOK, `    window.__ev = s => eval(s);\n${HOOK}`);
  if (u === '/draft-board.html') b = b.toString('utf8').replace('    const nextSeason = ', '    window.__ev = s => eval(s);\n    const nextSeason = ');
  r.writeHead(200, { 'content-type': TYPE[path.extname(f)] || 'text/plain' }); r.end(b);
}).listen(PORT);
let evil = ''; const other = http.createServer((q, r) => { const j = JSON.stringify(evil).replace(/</g, '\\u003c'); r.writeHead(200, { 'content-type': 'text/html' });
  r.end(q.url === '/open' ? `<button id="go">go</button><script>go.onclick = () => window.open('${HERE}/index.html', ${j})</script>` : `<script>window.name = ${j}; location.href = '${HERE}/index.html'</script>`); }).listen(PORT + 1);

let pass = 0, fail = 0; const ok = (m, c, x) => { c ? pass++ : fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + (typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 500) : ''}`); };
const sleep = ms => new Promise(z => setTimeout(z, ms)), browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
// sl: Sleeper's answers by path (a function may answer null for "nothing"); K: its projections, by position
async function ctx(sl = () => undefined, K = () => []) {
  const c = await browser.newContext({ viewport: { width: 1280, height: 900 } }); c.errs = [];
  await c.route(/^https:/, r => { const u = new URL(r.request().url()); if (!/sleeper/.test(u.host)) return r.abort();
    const p = u.pathname.replace(/^\/v1/, ''); let b = /\/projections\//.test(p) ? K(u.searchParams.getAll('position[]')) : sl(p); if (b === undefined) b = p === '/state/nfl' ? { season: '2026', week: 16, season_type: 'regular' } : body[p];
    return b == null ? r.fulfill({ status: 404, body: 'null' }) : r.fulfill({ contentType: 'application/json', body: JSON.stringify(b) }); });
  c.on('page', p => p.on('pageerror', e => c.errs.push(String(e).slice(0, 200)))); return c;
}
const ev = (p, s) => p.evaluate(x => window.__ev(x), s), until = async (p, s, n = 80) => { for (let i = 0; i < n; i++) { try { if (await ev(p, s)) return true; } catch (e) { /* not yet */ } await sleep(250); } return false; };
const KEY = 'dtv_hub_leagues_v2', saved = p => p.evaluate(k => localStorage.getItem(k) || '', KEY), ran = p => p.evaluate(() => window.__ran || 0);
const LG = { id: L, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto', season: 2026, playoffTeams: 6, playoffWeekStart: 15, irSlots: 2, taxiSlots: 3, taxiYears: 2, taxiVets: true, rosterCap: 24 };
const hub = async (c, lg = [LG]) => { const p = await c.newPage(); await p.addInitScript(([k, v]) => { if (!sessionStorage.getItem('t_put')) { localStorage.setItem(k, v); sessionStorage.setItem('t_put', '1'); } }, [KEY, JSON.stringify(lg)]); await p.goto(`${HERE}/index.html`); return p; };

const part = async (nm, f) => { try { await f(); } catch (e) { ok(`${nm}. stopped: ${String(e).split('\n')[0].slice(0, 160)}`, false); DEAD.clear(); } };   // one that stops fails, and the rest still run

// ---- A ----
{ const bad = [{ id: '900000000000000009', name: 'From outside', numTeams: PWN, isSf: true, ppr: 1, tep: PWN, rounds: PWN, slots: ['QB'] }]; evil = `dtc:${JSON.stringify({ [KEY]: JSON.stringify(bad), dtc_look: 'x-outside' })}`;
  for (const way of ['a link', 'window.open']) {
    const c = await ctx(); let p = await c.newPage(); await p.goto(`${OUT}/${way === 'a link' ? 'link' : 'open'}`).catch(() => {});
    if (way !== 'a link') [p] = await Promise.all([c.waitForEvent('page'), p.click('#go')]);
    await p.waitForURL(/127\.0\.0\.1/); await sleep(2500); const s1 = await saved(p);
    ok(`A. ${way}: nothing another site wrote is saved and nothing runs`, !/From outside/.test(s1) && !(await ran(p)) && await p.evaluate(() => localStorage.getItem('dtc_look')) !== 'x-outside', s1.slice(0, 120));
    await p.reload(); await sleep(2000); ok(`A. ${way}: nor after a reload`, !/From outside/.test(await saved(p)) && !(await ran(p)), (await saved(p)).slice(0, 120)); await c.close();
  }
  const c = await ctx(), p = await hub(c); await sleep(1500);
  await p.evaluate(() => { history.replaceState({ ...history.state, dtcNote: { dtc_rkpos: 'TE' } }, ''); location.reload(); }); await sleep(2500); const at = () => p.evaluate(() => [localStorage.getItem('dtc_rkpos'), !!(history.state && history.state.dtcNote)]), one = await at();
  await p.evaluate(() => { localStorage.setItem('dtc_rkpos', 'WR'); location.reload(); }); await sleep(2000); const two = await at(); ok('A. the page\'s own reload brings its note, once', JSON.stringify([one, two]) === '[["TE",false],["WR",false]]', [one, two]); await c.close(); }

// ---- B ----
await part('B', async () => { const good = JSON.parse(JSON.stringify(LG)); const c = await ctx(), p = await hub(c, [good]); await until(p, 'owners.length === 12'); const back = JSON.parse(await ev(p, `JSON.stringify(lgClean(${JSON.stringify(good)}))`));
  ok('B. a good saved league comes back as it was', Object.keys(good).filter(k => k !== 'slots').every(k => back[k] === good[k]), back);
  ok('B. a number saved as text stays; what isn\'t a number goes', await ev(p, `JSON.stringify(lgClean({ season: '2026', tep: '0.5', numTeams: 'x', rounds: '4<b>' }))`) === '{"season":"2026","tep":"0.5"}'); await c.close();
  const TABS = ['calc', 'chart', 'trades', 'league', 'rookies', 'pros', 'buckets', 'draft', 'stats', 'scout', 'report', 'mine', 'weather', 'about'], bad = Object.fromEntries(Object.keys(LG).map(k => [k, k === 'slots' ? ['QB', PWN] : PWN]));
  for (const [nm, lg] of [['the open league', { ...bad, id: L }], ['the open league, its ID too', bad], ['another saved league', bad]]) {
    const c2 = await ctx(), p2 = await hub(c2, nm.startsWith('another') ? [LG, lg] : [lg]); await sleep(2500); const seen = [];
    for (const t of TABS) { try { await ev(p2, `(switchTab('${t}'), 1)`); } catch (e) { /* a tab may refuse such a league; it must not run it */ } await sleep(350); if (await ran(p2)) { seen.push(t); await p2.evaluate(() => { window.__ran = 0; }); } }
    try { await ev(p2, '(applyActiveLeagueConfig(), renderSavedLeaguesModal(), 1)'); } catch (e) { /* the same */ } await sleep(300); if (await ran(p2)) seen.push('league list');
    ok(`B. code in every field of ${nm}: none of it runs on any tab`, !seen.length, seen); await c2.close();
  } });

// a saved copy of KeepTradeCut's list, used when ktc.json doesn't come, with code in names, positions and teams
await part('B', async () => { const K = JSON.parse(fs.readFileSync(path.join(ROOT, 'ktc.json'), 'utf8')), players = K.players.map((x, i) => (i % 3 ? x : { ...x, position: `${x.position}${PWN_UP}`, playerName: `${x.playerName}${PWN}`, team: PWN })); DEAD.add('/ktc.json');
  const c = await ctx(), p = await c.newPage(); await p.addInitScript(([a1, b1, k]) => { localStorage.setItem(a1, b1); localStorage.setItem('dtv_apes_ktc_v1', k); }, [KEY, JSON.stringify([LG]), JSON.stringify(players)]); await p.goto(`${HERE}/index.html`);
  const in1 = await until(p, 'owners.length === 12 && P.some(x => /onerror/.test(x.name))', 60), seen = []; for (const t of ['calc', 'chart', 'league', 'scout', 'stats', 'mine']) { await ev(p, `(switchTab('${t}'), 1)`).catch(() => {}); await sleep(500); if (await ran(p)) { seen.push(t); await p.evaluate(() => { window.__ran = 0; }); } }
  ok('B. code in a saved price list: the list is read and none of it runs', in1 && !seen.length, [in1, seen]); DEAD.clear(); await c.close(); });

// code in every name Sleeper sends (Dec 25, Gemini): anyone who runs a league can name it, and every manager names his team. K and D/ST start here, so their own views open too
await part('B', async () => { const lg0 = body[`/league/${L}`], named = { ...lg0, name: `League${PWN}`, roster_positions: ['K', 'DEF', ...lg0.roster_positions], metadata: { division_1: `East${PWN}`, division_2: `West${PWN}` }, settings: { ...lg0.settings, divisions: 2, taxi_slots: 3, taxi_years: PWN }, scoring_settings: { ...lg0.scoring_settings, sack: 1, int: 2, pts_allow_0: 10, fgm_30_39: 3, fgm_40_49: 4, xpm: 1 } };
  const SCHED = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/lines.json'), 'utf8')).g.map(a => ({ week: a[0], home: a[1], away: a[2], date: a[0] < 14 ? '2020-01-01' : '2099-01-01', status: a[0] < 14 ? 'complete' : 'pre_game' }));
  const c = await ctx(p => (/schedule\/nfl/.test(p) ? SCHED : p === `/league/${L}` ? named : p === `/league/${L}/users` ? body[p].map((u, i) => ({ ...u, display_name: i ? `${u.display_name}${PWN}` : u.display_name, metadata: { team_name: `${u.metadata.team_name}${PWN}` } })) : p === `/league/${L}/rosters` ? body[p].map((r, i) => ({ ...r, settings: { ...r.settings, division: 1 + i % 2 } })) : undefined));
  const p = await hub(c, [LG]), seen = [], at = async (nm, s, ms = 700) => { try { await ev(p, `(${s}, 1)`); } catch (e) { seen.push(`${nm} stopped: ${String(e).slice(0, 80)}`); } await sleep(ms); if (await ran(p)) { seen.push(nm); await p.evaluate(() => { window.__ran = 0; }); } };
  const in1 = await until(p, 'owners.length === 12 && /onerror/.test(activeLeague.name) && /onerror/.test(T[owners[3]].n)'); await at('loading', '1', 1500);
  for (const t of ['calc', 'chart', 'trades', 'league', 'rookies', 'pros', 'buckets', 'draft', 'stats', 'scout', 'report', 'mine', 'weather', 'about']) await at(t, `switchTab('${t}')`);
  for (const x of ['players', 'usage', 'proj', 'stream']) await at(`stats: ${x}`, `(switchTab('stats'), STV.sub = '${x}', renderStats())`);
  for (const x of ['QB', 'RB', 'WR', 'TE', 'K', 'DST']) await at(`Schedule Edge: ${x}`, `(STV.sub = 'stream', SF.pos = '${x}', renderStats())`); for (const x of ['K', 'DST']) await at(`Projections: ${x}`, `(STV.sub = 'proj', PROJ.pos = '${x}', renderStats())`);
  await until(p, `(() => { STV.sub = 'stream'; SF.pos = 'K'; renderStats(); return /K scoring/.test(document.getElementById('streamPane').textContent); })()`, 40); for (const x of ['K', 'DST']) await at(`Schedule Edge, loaded: ${x}`, `(STV.sub = 'stream', SF.pos = '${x}', renderStats())`);
  const kd = await ev(p, `(() => { const t = []; for (const x of ['K', 'DST']) { STV.sub = 'stream'; SF.pos = x; renderStats(); t.push(/^League/.test((x === 'K' ? kScoringNow() : defScoringNow()).label || '') && document.getElementById('streamPane').textContent.includes('League"><img')); } return JSON.stringify(t); })()`);
  await at('a trade', `(st.tA = ME, st.tB = owners.find(o => o !== ME), st.A = [{ id: T[ME].ids[3] }], st.B = [{ id: T[owners.find(o => o !== ME)].ids[3] }], switchTab('calc'), renderCalc())`, 1500); await at('league list', 'renderSavedLeaguesModal()'); await at('a player card', 'openPlayerModal(T[owners.find(o => o !== ME)].ids[0])', 1200);
  ok('B. code in every name Sleeper sends: none of it runs, on any tab, Schedule Edge\'s K and D/ST included', in1 && !seen.length, [in1, seen]); ok('B. and both of those views name the league, as text', kd === '[true,true]', kd); await c.close(); });

// ---- C ----
await part('C', async () => { const idx = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/trades/index.json'), 'utf8')), ms = Object.keys(idx.months).sort().reverse(), c = await ctx(), p = await c.newPage(), said = () => p.evaluate(() => { const b = document.getElementById('older'); return b.hidden ? '' : b.textContent; });
  DEAD.add(`/data/trades/${ms[0]}.json`); await p.goto(`${HERE}/trades.html`); await sleep(2500); const s0 = await said(); ok('C. the newest month doesn\'t load: it has a button', /^Load /.test(s0), s0);
  const top = () => p.evaluate(() => (document.querySelector('#list .t') || { innerText: '' }).innerText), n0 = await top(); await p.click('#older'); await sleep(900); ok('C. still down: the button stays', await said() === s0, await said());
  DEAD.clear(); await p.click('#older'); await sleep(1800); const n1 = await top(); ok('C. back up: the month\'s trades come and the button moves on', !!n1 && n1 !== n0 && await said() !== s0, [n0, n1, await said()]); await c.close(); });

// ---- D ----
await part('D', async () => { let up = false; DEAD.add('/data/proj.json'); const row = (id, pos) => ({ player_id: id, team: 'KC', opponent: 'DEN', stats: { rec_yd: 80, pts_ppr: 12 }, player: { first_name: 'Some', last_name: 'One', position: pos, team: 'KC' } });
  const c = await ctx(undefined, q => (up ? (q.includes('WR') ? [row('77771', 'WR')] : []) : null)), p = await hub(c); await until(p, 'owners.length === 12'); await ev(p, `(projLoad(), 1)`); await until(p, '!PROJ.loading && (PROJ.failed || PROJ.doc)', 60);
  ok('D. neither comes: it says so and keeps no empty week', await ev(p, '!PROJ.doc && !!PROJ.failed && !!PROJ.err'), await ev(p, 'JSON.stringify([PROJ.doc, PROJ.failed, PROJ.err])'));
  up = true; await ev(p, '(projLoad(), 1)'); await sleep(600); ok('D. not asked again within the minute', await ev(p, '!PROJ.doc'));
  await ev(p, '(PROJ.failed -= 61000, projLoad(), 1)'); await until(p, '!!PROJ.doc', 40); ok('D. a minute later it asks again: the projections are there and the message is gone', await ev(p, '!!PROJ.doc && Object.keys(PROJ.sl).length === 1 && !PROJ.err'), await ev(p, 'JSON.stringify([!!PROJ.doc, PROJ.err])')); DEAD.clear(); await c.close(); });

// ---- E ----
await part('E', async () => { const D = (season, status, type = 1) => ({ draft_id: `d${season}${status}`, league_id: L, season: String(season), status, type: 'snake', start_time: 0, settings: { teams: 12, rounds: 4, player_type: type } }), lg = (season, status, prev = '900000000000000008') => ({ ...body[`/league/${L}`], season: String(season), status, previous_league_id: prev });
  for (const [say, want, l, dr, noPlayers] of [['in season', 2027, lg(2026, 'in_season'), [D(2026, 'complete')]], ['renewed for 2027, its draft ahead', 2027, lg(2027, 'pre_draft'), [D(2027, 'pre_draft')]], ['renewed, no draft on Sleeper yet', 2027, lg(2027, 'pre_draft'), []],
    ['renewed, drafting now', 2027, lg(2027, 'drafting'), [D(2027, 'drafting')]], ['renewed, its rookie draft held', 2028, lg(2027, 'pre_draft'), [D(2027, 'complete')]], ['a new league before its startup draft', 2028, lg(2027, 'pre_draft', null), [D(2027, 'pre_draft', 0)], true], ['renewed, but nobody has a player: it starts over', 2028, lg(2027, 'pre_draft'), [D(2027, 'pre_draft', 0)], true]]) {
    const c = await ctx(p => (p === `/league/${L}` ? l : p === `/league/${L}/drafts` ? dr : p === `/league/${L}/rosters` && noPlayers ? body[p].map(x => ({ ...x, players: [] })) : /^\/draft\//.test(p) ? (/picks$/.test(p) ? [] : dr.find(d => p === `/draft/${d.draft_id}`) || null) : undefined)), p = await c.newPage();
    await p.clock.install({ time: new Date(l.season === '2026' ? '2026-12-24T18:00Z' : '2027-01-20T18:00Z') }); await p.goto(`${HERE}/draft-board.html?league=${L}&me=Team1`); await until(p, '!!S.league && !S.loading', 60); const y = await ev(p, 'nextSeason()');
    ok(`E. on its own, ${say}: ${want}`, y === want, y); await c.close();
  } });

// ---- F, G ----
await part('F, G', async () => { const fc = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/fc/fc-sf-ppr1-none.json'), 'utf8')), rows = Array.isArray(fc) ? fc : fc.data || fc.rows || [], c = await ctx(), look = `JSON.stringify(P.filter(p => !p.pick && p.fcKey).map(p => [p.fcKey, p.pos, p.fRaw, p.fcTrend30]))`;
  const at = async tep => { const l = { ...LG, tep }; const c2 = await ctx(p => (p === `/league/${L}` ? { ...body[p], scoring_settings: { ...body[p].scoring_settings, bonus_rec_te: tep } } : undefined)), p = await hub(c2, [l]); await until(p, 'owners.length === 12 && P.some(p => p.fcTrend30)'); const o = JSON.parse(await ev(p, look)); return [o, p, c2]; };
  const [a, pa, ca] = await at(0), [b, , cb] = await at(0.5), B = new Map(b.map(x => [x[0], x])), te = a.filter(x => x[1] === 'TE' && Math.abs(x[3]) > 20 && B.has(x[0])), rest = a.filter(x => x[1] !== 'TE' && x[3] && B.has(x[0]));
  ok(`F. TE +0.5: ${te.length} tight ends' 30-day change grows with their price, ×1.149`, te.length > 5 && te.every(x => Math.abs(B.get(x[0])[3] - x[3] * 1.149) <= 0.51 && Math.abs(B.get(x[0])[2] - x[2] * 1.149) <= 0.51), te.slice(0, 3).map(x => [x, B.get(x[0])]));
  ok(`F. the other positions' (${rest.length}) are as FantasyCalc has them`, rest.length > 50 && rest.every(x => B.get(x[0])[3] === x[3])); await cb.close(); await c.close();
  await ev(pa, `(switchTab('league'), 1)`); await until(pa, 'TRADE_HISTORY && TRADE_HISTORY.length > 3');
  const r = JSON.parse(await ev(pa, `(() => { const G = TRADE_HISTORY.map(t => (t.sides ? t : gradeTrade(t))).filter(g => !g.incomplete), ids = G.flatMap(g => g.sides.flatMap(s => s.got)).filter(a => a.v > 0), faab = { name: '$50 FAAB', v: 0, id: null, pos: 'FAAB' };
    const mk = (A, B) => ({ sides: [{ got: A }, { got: B }], when: new Date(), incomplete: false }), only = Object.assign(mk([ids[0]], [faab]), { faabOnly: true, incomplete: true }), bal = mk([ids[0]], [ids[1], faab]);
    return JSON.stringify([calibrateAdj(G), calibrateAdj([...G, only, only, only]), calibrateAdj([...G, bal]).n, G.length]); })()`));
  ok('G. a player for FAAB alone changes nothing in the Auto fit', r[0].n >= 4 && JSON.stringify(r[0]) === JSON.stringify(r[1]), [r[0], r[1]]); ok('G. FAAB that only balances a deal still counts', r[2] === r[0].n + 1, r); await ca.close(); });

// ---- H ----
await part('H', async () => { const doc = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/proj.json'), 'utf8')), stats = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/stats/index.json'), 'utf8')), F = JSON.parse(fs.readFileSync(path.join(ROOT, `data/stats/${stats.current}.json`), 'utf8')), tm = (F.k.find(r => r) || []).slice(0, 4);
  const k = (id, name, team, fgm, inj) => ({ player_id: id, team, opponent: 'DEN', stats: { fgm_30_39: fgm, xpm: 2 }, player: { first_name: name, last_name: 'Kicker', position: 'K', team, injury_status: inj } }), OUTS = { a: 'Out', b: null };
  const c = await ctx(undefined, q => (q.includes('K') ? [k('88881', 'Main', 'KC', 2, OUTS.a), k('88882', 'Fill', 'KC', 1, OUTS.b), k('88883', 'Well', 'BUF', 2, null)] : [])), p = await hub(c); await until(p, 'owners.length === 12');
  const read = async () => { await ev(p, '(PROJ.doc = null, PROJ.failed = 0, projLoad(), linesLoad(), statsLoad(STATS.index ? STATS.index.current : undefined), 1)'); await until(p, 'PROJ.doc && LINES.data && STATS.index && STATS.files[STATS.index.current]', 60); return Object.fromEntries(JSON.parse(await ev(p, `JSON.stringify(projKRows(K_STD_SC, () => {}).map(r => [r.nm.split(' ')[0], r.v, r.ours, r.sl]))`)).map(r => [r[0], r.slice(1)])); };
  const r1 = await read(); ok('H. the top kicker is Out: he has 0 and the model goes to the one who fills in', !!r1.Main && r1.Main[0] === 0 && !!r1.Fill && r1.Fill[1] != null && r1.Fill[0] === r1.Fill[1], r1); ok('H. the one who\'s out keeps his row and his number beside the 0 (the Cheat Sheet reads his later weeks from it)', !!r1.Main && r1.Main[1] === r1.Fill[1], r1); ok('H. another team\'s healthy kicker has the model too', !!r1.Well && r1.Well[1] != null, r1);
  OUTS.a = null; const r2 = await read(); ok('H. nobody is hurt: the model goes to the top one only, as before', !!r2.Main && r2.Main[1] != null && r2.Fill[1] == null, r2);
  OUTS.a = 'Out'; OUTS.b = 'Doubtful'; const r3 = await read(); ok('H. both are out: neither has points', ['Main', 'Fill'].every(x => !r3[x] || r3[x][0] === 0), r3); void doc; void tm; await c.close(); });

// ---- I ----
{ const no = fs.readdirSync(ROOT).filter(f => f.endsWith('.html') && !/<meta name="robots" content="noindex, nofollow">/.test(fs.readFileSync(path.join(ROOT, f), 'utf8').slice(0, 4000))); ok('I. every page has noindex', !no.length, no); }

console.log(`${pass} passed, ${fail} failed`); await browser.close(); srv.close(); other.close(); process.exit(fail ? 1 : 0);
