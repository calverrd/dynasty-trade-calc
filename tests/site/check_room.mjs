// League → Draft & Picks → Roster room (Dec 24 2026): each team's players plus the rookies its picks bring, against its roster spots, and who's good enough to be missed. Made-up leagues
// (fixture.mjs) with every kind of roster setting; players, picks, spots, taxi room, who goes, and the last spot's worth are worked out again here from the rosters, Sleeper's names file and
// the page's own values. No network.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=] OFFLINE=1 [TW_CSS=] [V=1] [SHOT=<folder>] node tests/site/check_room.mjs [root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8797), OFF = process.env.OFFLINE === '1', V = process.env.V;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const NAMES = JSON.parse(fs.readFileSync(`${ROOT}/data/sleeper-names.json`, 'utf8')).p, KTC = JSON.parse(fs.readFileSync(`${ROOT}/ktc.json`, 'utf8')).players, onK = new Set(KTC.map(p => String(p.sleeperId)));
const BAD = { names: false }, srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u); if ((BAD.names && /sleeper-names/.test(u)) || !f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b); }).listen(PORT);
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms)), J = JSON.stringify, ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x != null ? ' :: ' + String(x).slice(0, 500) : ''}`); };
const exp = id => (NAMES[id] && NAMES[id][3] !== '' && NAMES[id][3] != null ? Number(NAMES[id][3]) : null), posOf = id => (/^[A-Z]{2,3}$/.test(id) ? 'DEF' : (NAMES[id] || [])[1] || '');
// S: the league's settings (taxi, years, vets, ir, kdef, rounds, idp) and what's been done to its rosters
function world(S) {
  const { L, body } = buildLeague(ROOT), lg = body[`/league/${L}`], R = body[`/league/${L}/rosters`], s = lg.settings, used = new Set(R.flatMap(r => r.players)), spare = f => Object.keys(NAMES).filter(id => !used.has(id) && f(id));
  Object.assign(s, { taxi_slots: S.taxi || 0, taxi_years: S.years == null ? 0 : S.years, taxi_allow_vets: S.vets ? 1 : 0, reserve_slots: 2, draft_rounds: S.rounds || 4 });
  if (S.kdef) { lg.roster_positions = ['K', 'DEF', ...lg.roster_positions]; const ks = spare(id => posOf(id) === 'K' && !onK.has(id)); ['PHI', 'DAL', 'KC', 'BUF', 'SF', 'DEN', 'DET', 'GB', 'LAR', 'MIN', 'NYG', 'CHI'].forEach((d, i) => { R[i].players = [...R[i].players, ks[i], d]; }); }
  if (S.idp) lg.roster_positions = ['LB', ...lg.roster_positions];
  // team 2: a rookie, a second-year man and a veteran on the taxi squad, one on IR; team 3: two nobody prices; team 4: eight short
  const kid = e => spare(id => onK.has(id) && exp(id) === e && ['WR', 'RB', 'TE', 'QB'].includes(posOf(id)))[0];
  if (S.taxi) { const t = [0, 1, 5].map(kid).filter(Boolean); t.forEach(x => used.add(x)); R[1].players = [...R[1].players, ...t]; R[1].taxi = t; } R[1].reserve = [R[1].players[4]];
  const none = spare(id => !onK.has(id) && ['WR', 'RB'].includes(posOf(id))).slice(0, 2); R[2].players = [...R[2].players.slice(0, 22), ...none, ...R[2].players.slice(24)]; R[3].players = R[3].players.filter((_, i) => i < 7 || i > 14);
  R.forEach(r => { r.starters = r.players.slice(0, 9); }); body[`/league/${L}/users`][6].metadata.team_name = 'Team 7, whose name is a good deal too long for a phone';
  // picks: team 5 has traded all of its next draft to team 1, team 6 a third to team 4, and with a taxi squad team 2 all of its own to team 4: only who's already on it can fill it
  body[`/league/${L}/traded_picks`] = [...(S.taxi ? Array.from({ length: S.rounds || 4 }, (_, i) => ({ season: '2027', round: i + 1, roster_id: 2, owner_id: 4 })) : []), ...Array.from({ length: S.rounds || 4 }, (_, i) => ({ season: '2027', round: i + 1, roster_id: 5, owner_id: 1 })), { season: '2027', round: 3, roster_id: 6, owner_id: 4 }, { season: '2028', round: 1, roster_id: 7, owner_id: 1 }];
  return { L, body, R, lg };
}
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
async function open(S, width = 1280) {
  const B = world(S), ctx = await browser.newContext({ viewport: { width, height: 900 } }), page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg, r]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: r, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }])); } catch (e) { /* */ } }, [B.L, S.rounds || 4]);
  await page.route(/^https?:\/\/(?!localhost)/, route => { const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = B.body[u.pathname.replace('/v1', '')]; return route.fulfill({ body: J(b !== undefined ? b : []), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } }); }
    return /fantasycalc|sleeper\.com/.test(u.host) ? route.fulfill({ status: 500, body: 'x' }) : route.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#league`); if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s); for (let i = 0; i < 60; i++) { try { if (await ev(`owners.length >= 12 && !!V && !!MU.names && Object.keys(MODEL_DY).length > 0`)) break; } catch (e) { /* */ } await sleep(300); } await sleep(700);
  await page.click('#lgTabs [data-lgsub="draft"]').catch(() => {}); await ev('renderRoom()'); await sleep(200); await page.click('#roomCard details[data-fold] > summary').catch(() => {}); await sleep(100);   // (Dec 31, shorter pages) the card starts as one line
  return { B, S, ctx, page, errs, ev };
}
// the same numbers from the raw rosters. val: Sleeper id -> the page's value; pv: 'rd|roster' -> its value for that team's own pick
async function again({ B, S, ev }) {
  const val = JSON.parse(await ev(`JSON.stringify(Object.fromEntries(P.map((p, i) => [p.sleeperId, V[i] || 0]).filter(x => x[0])))`)), free = JSON.parse(await ev(`JSON.stringify(P.map((p, i) => [p.pick, p.pos, V[i] || 0]).filter(x => !x[0]).map(x => x[2]))`)), pv = JSON.parse(await ev(`JSON.stringify((() => { const o = {}; for (let rd = 1; rd <= 5; rd++) Object.entries(SLOT_BY_RID).forEach(([r, s]) => { const i = PICK_LOOKUP['2027_' + rd + '_' + s]; if (i !== undefined) o[rd + '|' + r] = [P[i].name, V[i] || 0]; }); return o; })())`));
  const T = B.body[`/league/${B.L}/traded_picks`], rds = S.rounds || 4, spots = B.lg.roster_positions.filter(x => !/^(IR|TAXI|K|DEF)$/.test(x)).length, tx = S.taxi || 0, Y = S.years || 0, all = free.slice(), rows = {};
  B.R.forEach(r => { const ids = r.players.map(String).filter(id => !/^(K|DEF)$/.test(posOf(id))), pk = []; for (let rd = 1; rd <= rds; rd++) B.R.forEach(z => { const t = T.find(x => x.season === '2027' && x.round === rd && x.roster_id === z.roster_id); if ((t ? t.owner_id : z.roster_id) === r.roster_id) pk.push(pv[`${rd}|${z.roster_id}`] || ['2027 late pick', 0]); }); all.push(...pk.map(x => x[1]));
    const may = ids.filter(id => (S.vets || (r.taxi || []).includes(id)) && (!Y || (exp(id) != null && exp(id) + 1 <= Y))).length, taxi = Math.min(tx, pk.length + may), over = ids.length + pk.length - spots - taxi;
    rows[r.roster_id] = { n: ids.length, pk: pk.length, taxi, over, go: [...ids.map(id => [val[id] ? '' : '', val[id] || 0, id]), ...pk.map(x => [x[0], x[1]])].sort((a, b) => a[1] - b[1]).slice(0, Math.max(0, over)) }; });
  const cap = Object.values(rows).reduce((s, r) => s + spots + r.taxi, 0), last = all.sort((a, b) => b - a)[cap - 1] || 0; Object.values(rows).forEach(r => { r.miss = r.go.filter(x => x[1] > last).map(x => x[1]).sort((a, b) => b - a); r.cost = r.miss.reduce((s, x) => s + x - last, 0); }); return { rows, cap, last, spots };
}
const page0 = ev => ev(`JSON.stringify((() => { const R = rosterRoom(); return R && { y: R.y, spots: R.spots, cap: R.cap, last: R.last, rows: R.rows.map(r => [T[r.o].rid, r.n, r.pk, r.taxi, r.over, r.miss.map(x => x.v), Math.round(r.cost)]) }; })())`).then(JSON.parse);
const KINDS = [['no taxi, 4 rounds', {}], ['a kicker and a D/ST', { kdef: true }], ['taxi, second-year men at most, no veterans', { taxi: 3, years: 1 }], ['taxi, two years, veterans allowed', { taxi: 5, years: 2, vets: true }], ['taxi, anyone', { taxi: 4, years: 0 }], ['taxi, 5 rounds, kicker and D/ST', { taxi: 2, years: 3, rounds: 5, kdef: true }], ['7 rounds, two past the last priced one', { rounds: 7 }], ['2 rounds', { rounds: 2 }]];
let seen = 0; for (const [nm, S] of KINDS) {
  const O = await open(S), a = await page0(O.ev), w = await again(O), want = a && a.rows.map(r => { const z = w.rows[r[0]]; return [r[0], z.n, z.pk, z.taxi, z.over, z.miss, Math.round(z.cost)]; });
  ok(`${nm}: players, rookies, taxi room, who's over and who'd be missed, every team`, a && a.spots === w.spots && a.cap === w.cap && a.last === w.last && J(a.rows) === J(want), a ? a.rows.map((r, i) => (J(r) === J(want[i]) ? '' : `${J(r)} / ${J(want[i])}`)).filter(Boolean).join(' ; ') || J([a.spots, w.spots, a.cap, w.cap, a.last, w.last]) : 'no card'); if (a) seen += a.rows.reduce((s, r) => s + r[5].length, 0);
  { const m = JSON.parse(await O.ev(`JSON.stringify((() => { const r = rosterRoom().rows.find(x => x.o === ME); return [r.over, r.miss.map(x => x.pid == null)]; })())`)), t = await O.page.evaluate(() => (document.querySelector('#roomCard details > div > p') || { textContent: '' }).textContent);
    ok(`${nm}: your own line's words fit`, m[0] <= 0 ? /You can take the extra player/.test(t) : !m[1].length ? /costs you next to nothing/.test(t) : (t.match(/Trade (him|it|them) before the draft/) || [])[1] === (m[1].length > 1 ? 'them' : m[1][0] ? 'it' : 'him'), t); }
  ok(`${nm}: the ones who cost the most first`, a && a.rows.every((r, i) => !i || a.rows[i - 1][6] >= r[6])); ok(`${nm}: no page errors`, !O.errs.length, O.errs.join(' | '));
  if (nm === 'no taxi, 4 rounds') {
    const t = await O.page.evaluate(() => document.getElementById('roomCard').innerText.replace(/\s+/g, ' ')), me = w.rows[1], line = await O.page.evaluate(() => document.querySelector('#roomCard details > div > p').textContent), shown = await O.page.evaluate(() => [...document.querySelectorAll('#roomCard tbody tr')].map(r => [...r.children].map(c => c.textContent.trim())));
    ok('your own line: players, rookies, spots, how many over', line.startsWith(`You'd be ${me.over} over: ${me.n} players and ${me.pk} rookies for ${w.spots} spots. `) && me.pk === 8, line); ok('and who of them is good enough for a spot, or that nobody is', me.miss.length ? me.miss.every(v => line.includes(v.toLocaleString())) && /good enough for a spot in this league/.test(line) : /costs you next to nothing/.test(line), line);
    ok('the table: one row a team, "over", "open" or "Full"', shown.length === 12 && shown.every(r => { const z = w.rows[Number(r[0].match(/\d+/)[0])]; return r[1] === (z.over > 0 ? `${z.over} over` : z.over < 0 ? `${-z.over} open` : 'Full') && r[2] === String(z.n) && r[3] === String(z.pk) && (z.miss.length ? z.miss.every(v => r[4].includes(v.toLocaleString())) : r[4] === (z.over > 0 ? 'Nobody' : '–')); }), J(shown));
    ok('numbers read right: 371st, 112th', await O.ev(`[1, 2, 3, 4, 10, 11, 12, 13, 21, 111, 112, 113, 371, 372, 373, 374, 1021].map(ordN).join(' ')`) === '1st 2nd 3rd 4th 10th 11th 12th 13th 21st 111th 112th 113th 371st 372nd 373rd 374th 1021st');
    ok('it says what the last spot is worth', t.includes('Roster room for the 2027 draft') && (await O.page.evaluate(() => document.getElementById('roomCard').textContent)).includes(`${w.cap} spots in all, and the ${w.cap}${/(^|[^1])[123]$/.test(String(w.cap)) ? { 1: 'st', 2: 'nd', 3: 'rd' }[w.cap % 10] : 'th'} best player or rookie, free agents included, is worth ${w.last.toLocaleString()}`), t.slice(0, 200));
    // one over, and the only piece past the limit is a second-round pick
    const one = await O.ev(`(() => { const t = T[ME], a = t.sids, b = t.pk, n = t.nextPicks; t.sids = P.map((p, i) => [p, V[i] || 0]).filter(x => !x[0].pick && x[0].sleeperId).sort((x, y) => y[1] - x[1]).slice(0, Number(activeLeague.rosterCap)).map(x => String(x[0].sleeperId));
      t.pk = b.filter(([i]) => P[i].year === DRAFT_YEARS[0] && P[i].rd === 2).slice(0, 1); t.nextPicks = 1; renderRoom(); const s = document.querySelector('#roomCard details > div > p').textContent; t.sids = a; t.pk = b; t.nextPicks = n; renderRoom(); return s; })()`);
    ok('one over by a pick: singular all through, and a pick is an "it"', /^You'd be 1 over: 24 players and 1 rookie for 24 spots\. The one who'd go is good enough for a spot in this league: 2027 2\.\d\d [\d,]+\. Trade it before the draft, /.test(one), one);
    const b = O.page.locator('#roomCard tbody button[data-player]').first(); if (await b.count()) { const n = await b.innerText(); await b.click(); await sleep(500); ok('a tap on a name opens his card', (await O.page.evaluate(() => document.body.innerText)).includes(n) && await O.ev('pmIsOpen()')); }
  }
  await O.ctx.close();
}
ok('the made-up leagues do have players good enough but without room', seen > 5, seen);
{ const O = await open({ idp: true }); ok('a league that starts defensive players has no card (they have no price here)', await page0(O.ev) === null && await O.page.evaluate(() => document.getElementById('roomCard').classList.contains('hidden'))); await O.ctx.close(); }
{ BAD.names = true; const O = await open({ taxi: 2, years: 1 }); ok('no names file: no card rather than a wrong one', await page0(O.ev) === null && !O.errs.length); await O.ctx.close(); BAD.names = false; }
{ const O = await open({ taxi: 3, years: 1 }, 390); const z = await O.page.evaluate(() => ({ wide: document.documentElement.scrollWidth > innerWidth + 1, on: !document.getElementById('roomCard').classList.contains('hidden'), box: (b => b.scrollWidth - b.clientWidth)(document.querySelector('#roomCard .overflow-x-auto')), tap: Math.min(...[...document.querySelectorAll('#roomCard tbody button')].map(b => b.getBoundingClientRect().height)) })); ok('phones: the page fits and so does the table, names and all', !z.wide && z.on && z.box <= 1, J(z)); if (process.env.SHOT) await (await O.page.$('#roomCard')).screenshot({ path: `${process.env.SHOT}/room_390.png` }); await O.ctx.close(); }
if (process.env.SHOT) { const O = await open({ taxi: 3, years: 1 }); await (await O.page.$('#roomCard')).screenshot({ path: `${process.env.SHOT}/room_1280.png` }); await O.ctx.close(); }
await browser.close(); srv.close(); console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
