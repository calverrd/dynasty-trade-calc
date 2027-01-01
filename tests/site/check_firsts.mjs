// Next year's firsts priced by their chances (Jan 1 2027, owner: yes; lab J152, scripts/backtests/first_chance; NUMBERS N339, N343). The made-up league (moments.mjs) at several moments of a season, no
// network. What it checks:
//   A. Week 10, a league that drafts by the standings: KTC's half of every first is the sum over the slots of its team's chance there x what that slot brings at the end, the chances worked out here by
//      the redraft simulator from Sleeper's own rows (not the page's state); every team's chances add up to 1, and every slot's; FantasyCalc's half, the seconds and next years' firsts stay as they were
//   B. Week 3: the same without lineups (they come in from Week 4 on, as tested)
//   C. Friday of Week 10: a man whose game is over still counts in how strong his team is
//   D. leagues it wasn't tested for (under 10 or over 14 teams, lowest Max PF, a lottery, a toilet bowl, divisions), a season that's over, a league still to draft, no league: the slot's own price and no word of chances
//   E. the regular season over: the order stands, the 1.01 at its own price; the tests of A use these as the prices at the end
//   F. the rest-of-season file, the schedule, the projections or the simulator missing: today's slot price, no error, nothing stuck; when a file comes late the price follows by itself
//   G. the words: beside the pick in the calculator, in its tooltip, on the pick's card; the Draft Board keeps each slot's own price; a second Sync changes nothing
// Planted faults (each on a changed copy, run by hand): see the list at the end of the file.
// Usage: [OFFLINE=1] node tests/site/check_firsts.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8846), PART=A,B,… , V=1.
import http from 'http'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
import { buildMoment } from './moments.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8846), OFF = process.env.OFFLINE === '1', PART = (process.env.PART || '').split(',').filter(Boolean), RUN = p => !PART.length || PART.includes(p);
const { chromium } = await import(process.env.PW_MODULE || 'playwright'), LM = await import(pathToFileURL(path.join(ROOT, 'redraft/assets/js/engines/leagueMath.js')).href);
const J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')), ROS = J('tests/site/fixtures/ros_w15.json'), FILE = 'redraft/data/projections_ros.json';
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 420) : ''}`); return c; };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const SLOTS = ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'];

// o: { set: what the saved league says about its draft, league: (league body, B) => void, dead: url => bool, late: url => ms to wait, width }
async function open(M, o = {}) {
  const B = buildMoment(ROOT, { type: 'regular', ...M }), ctx = await browser.newContext({ viewport: { width: o.width || 1280, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = [], dead = o.dead || (() => false);
  if (o.league) o.league(B.body[`/league/${B.L}`], B);
  const files = { [FILE]: () => ({ ...ROS, season: 2026, statsThroughWeek: M.week - 1 }) };
  await page.clock.setFixedTime(new Date(M.now)); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 220))); page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|net::ERR/.test(m.text())) errs.push(m.text().slice(0, 220)); });
  await page.addInitScript(([lg, set, slots]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots, me: 'Team1', qbValMode: 'auto', ...set }])); } catch (e) { /* */ } }, [B.L, o.set || {}, SLOTS]);
  const js = (route, x) => route.fulfill({ body: JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, async route => { const url = route.request().url(), u = new URL(url), wait = o.late ? o.late(url) : 0;
    if (wait) await sleep(wait); if (dead(url)) return u.host.startsWith('localhost') ? route.fulfill({ status: 404, body: '' }) : route.abort();
    if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1), g = files[f] || B.files[f]; return g && fs.existsSync(path.join(ROOT, f)) ? js(route, g(J(f))) : route.continue(); }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(route, B.sleeperProj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) return js(route, B.schedOf(+u.pathname.split('/').pop())); const b = B.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
    if (/fantasycalc/.test(u.host)) return route.fulfill({ status: 500, body: 'x' }); return route.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#calc`); const ev = s => page.evaluate(x => window.__ev(x), s);
  for (let i = 0; i < 40; i++) { try { if (await ev('owners.length') >= 12) break; } catch (e) { /* */ } await sleep(300); }
  const S = { B, M, ctx, page, errs, ev };
  /** This draft year's firsts by slot, as the page prices them. */
  S.firsts = () => ev(`Array.from({ length: owners.length }, (_, i) => { const p = P[PICK_LOOKUP[DRAFT_YEARS[0] + '_1_' + (i + 1)]]; return p && { id: p.id, k: p.k, f: p.f, line: p.line, end: p.end, ch: p.ch || null, rid: +Object.entries(SLOT_BY_RID).find(e => e[1] === i + 1)[0], v: V[p.id] }; })`);
  S.wait = async (want = true, ms = 20000) => { let f = null; for (const t = Date.now(); Date.now() - t < ms;) { f = await S.firsts(); if (f.every(p => p && (!!p.ch) === want)) break; await sleep(250); } await sleep(400); return S.firsts(); };
  return S;
}
const KO = { w3: { now: '2026-09-22T18:00:00Z', week: 3 }, w10: { now: '2026-11-10T18:00:00Z', week: 10 }, w10f: { now: '2026-11-13T18:00:00Z', week: 10 }, w15: { now: '2026-12-15T18:00:00Z', week: 15 } };
const ELIG = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] };
/** The chances worked out here: the redraft pages' state built from Sleeper's rows, their simulator, the lineups from the Cheat sheet's own rows. {roster id: [chance of slot 1, 2, …]} */
async function chances(S, lineups) {
  const { B, M } = S, L = B.L, ros = B.body[`/league/${L}/rosters`], lg = B.body[`/league/${L}`], end = lg.settings.playoff_week_start - 1, G = M.week - 1, count = {}; SLOTS.forEach(s => { count[s] = (count[s] || 0) + 1; });
  // the page's own order of teams: the simulator deals its luck in that order
  const ids = (await S.ev('owners.map(k => T[k].rid)')).map(Number), by = Object.fromEntries(ros.map(r => [r.roster_id, r]));
  const state = { syncedAt: 'x', currentWeek: G + 1, settings: { playoffs: { teams: lg.settings.playoff_teams, startWeek: end + 1, byes: 0, weeks: 0 }, divisions: [], median: false, starterSlots: Object.entries(count).map(([slot, count]) => ({ slot, count, eligible: ELIG[slot] })) },
    teams: ids.map(id => ({ teamId: String(id), name: String(id), pf: by[id].settings.fpts, record: { wins: by[id].settings.wins, losses: by[id].settings.losses, ties: 0 }, roster: by[id].players, ir: [] })),
    matchups: Array.from({ length: end }, (_, i) => B.body[`/league/${L}/matchups/${i + 1}`].map(m => ({ week: i + 1, teamId: String(m.roster_id), matchupId: m.matchup_id, points: i < G ? m.points : 0 }))).flat() };
  let strength = null;
  if (lineups) { const D = await S.ev(`(() => { const D = csData(); return { weeks: D.weeks, players: Object.fromEntries(['QB','RB','WR','TE'].flatMap(pos => D.rows[pos].map(r => [r.sid, { pos, weekly: r.by, had: r.had }]))) }; })()`); S.D = D; strength = LM.projectedStrength(state, { inSeason: true, ...D }); }
  const r = LM.playoffOdds(state, { sims: await S.ev('PO_N'), strength }); return { status: r.status, strength, at: Object.fromEntries(ids.map(id => [id, r.odds[String(id)].at && [...r.odds[String(id)].at].reverse()])) };
}
const near = (a, b, e = 1) => Math.abs(a - b) <= e, sum = a => a.reduce((x, y) => x + y, 0);

// ---- E first: what each slot brings once the order stands
let END = null, LINE = null;
{ const S = await open(KO.w15), f = await S.firsts(); END = f.map(p => p.k); const E = J('ktc.json').players.find(p => p.playerName === '2027 Early 1st');
  if (RUN('E')) { ok('E. the regular season over: no chances, the order stands', f.every(p => !p.ch) && !S.errs.length, [f.map(p => p.ch), S.errs]);
    ok('E. the 1.01 is at its own price, 1.30 x the Early 1st; the slots go down', E && near(f[0].k, 1.3 * E.superflexValues.value, 2) && f.every((p, i) => !i || p.k <= f[i - 1].k), [f.map(p => p.k), E && E.superflexValues.value]); }
  await S.ctx.close(); }
{ const S = await open(KO.w10, { set: { draftOrder: 'maxpf' } }); await sleep(2500); const f = await S.firsts(); LINE = f.map(p => p.k);
  if (RUN('D')) { ok('D. lowest Max PF first: the slot\'s own price, no chances, and the 1.01 on the line', f.every(p => !p.ch) && LINE[0] < END[0] && LINE.slice(1).every((v, i) => near(v, END[i + 1])) && !S.errs.length, [LINE, END, S.errs]); const t = await S.page.evaluate(() => document.body.innerText); ok('D. and no word of chances', !/by its chances/.test(t)); }
  await S.ctx.close(); }
ok('the 1.01 and the 1.12 are worth different things (or nothing here would show)', END[0] > 1.5 * END[11], END);

const A = async (name, when, lineups) => {
  const S = await open(when), f = await S.wait(), want = await chances(S, lineups); let off = f.map(p => p.ch && Math.max(...p.ch.map((q, i) => Math.abs(q - want.at[p.rid][i]))));
  ok(`${name}: every first has its team's chances, the redraft simulator's own`, want.status === 'simulated' && !!want.strength === lineups && off.every(x => x !== null && x < 1e-9), [want.status, off]);
  if (f.every(p => p.ch)) {
    ok(`${name}: a team's chances add up to 1, and so do a slot's`, f.every(p => near(sum(p.ch), 1, 1e-9)) && END.every((_, i) => near(sum(f.map(p => p.ch[i])), 1, 1e-9)));
    ok(`${name}: the price is what every slot brings at the end, by the chances`, f.every(p => near(p.k, sum(p.ch.map((q, i) => q * END[i])), 1.5)), f.map(p => [p.k, Math.round(sum(p.ch.map((q, i) => q * END[i])))]));
    ok(`${name}: it's not the slot's price (it moves more than 1% for four firsts or more), and the whole round is worth what it is at the end`, f.filter((p, i) => Math.abs(p.k - LINE[i]) > .01 * LINE[i]).length >= 4 && near(sum(f.map(p => p.k)), sum(END), 12), [f.map(p => p.k), LINE]);
    ok(`${name}: the slot's own price is kept beside it`, f.every((p, i) => p.line === LINE[i] && p.end === END[i]), [f.map(p => p.line), LINE]);
    ok(`${name}: a better chance at the top, a higher price: the last team's first is worth more than the first team's`, f[0].k > f[11].k && f[0].ch[0] > f[11].ch[0], [f[0].k, f[11].k]);
  }
  ok(`${name}: no errors`, !S.errs.length, S.errs); return { S, f, want };
};
let W10 = null;
if (RUN('A') || RUN('G') || RUN('C')) { const x = W10 = await A('A. Week 10', KO.w10, true);
  // the same league without the chances (Max PF's price of every other pick and player): nothing else moves
  const M = await open(KO.w10, { set: { draftOrder: 'maxpf' } }); await sleep(2000); const all = S => S.ev(`Object.fromEntries(Object.values(P).filter(p => p.pick && !(p.ch || p.line)).map(p => [p.id, [p.k, p.f]]))`), [a, b] = [await all(x.S), await all(M)], fc = await M.firsts();
  ok(`A. the other picks are as they were (${Object.keys(a).length})`, Object.keys(a).length > 30 && JSON.stringify(a) === JSON.stringify(b)); ok("A. FantasyCalc's half of a first goes by today's slot, as before", x.f.every((p, i) => p.f === fc[i].f) && x.f.some(p => p.f > 0), [x.f.map(p => p.f), fc.map(p => p.f)]);
  const plain = await chances(x.S, false); const far = Math.max(...x.f.flatMap(p => (p.ch || []).map((q, i) => Math.abs(q - plain.at[p.rid][i])))); ok('A. the lineups matter: without them some chance is over two points off', far > .02, far); await M.ctx.close(); }
if (RUN('B')) { const x = await A('B. Week 3', KO.w3, false); await x.S.ctx.close(); }
if (RUN('C')) { const x = await A('C. Friday of Week 10', KO.w10f, true), P0 = x.S.D.players, had = Object.entries(P0).filter(([, p]) => p.had > 0), a = W10.S.D || (await chances(W10.S, true), W10.S.D);
  ok(`C. ${had.length} men have played, and count at their usual number: the one of the weeks after`, had.length > 10 && had.filter(([, p]) => { const l = Object.values(p.weekly).filter(v => v > 0); return !l.length || near(p.had, Math.max(...l), .01); }).length === had.length && had.every(([, p]) => Object.values(p.weekly)[0] === 0) && Object.values(a.players).every(p => !p.had), [had.filter(([, p]) => { const l = Object.values(p.weekly).filter(v => v > 0); return l.length && !near(p.had, Math.max(...l), .01); }).slice(0, 4), Object.values(a.players).filter(p => p.had).length]); await x.S.ctx.close(); }
if (RUN('D')) {
  for (const [name, o] of [['a lottery', { set: { draftLottery: true } }], ['divisions', { league: (l, B) => { l.settings.divisions = 2; B.body[`/league/${B.L}/rosters`].forEach((r, i) => { r.settings.division = (i % 2) + 1; }); } }]]) {
    const S = await open(KO.w10, o); await sleep(2500); const f = await S.firsts(); ok(`D. ${name}: no chances, nothing new`, f.every(p => p && !p.ch) && !/by its chances/.test(await S.page.evaluate(() => document.body.innerText)) && !S.errs.length, [f.map(p => p && p.k), S.errs]); await S.ctx.close(); }
  { const S = await open(KO.w10); await S.wait(); const at = n => S.ev(`(() => { const o = owners.slice(); while (owners.length < ${n}) owners.push(o[owners.length % 12]); owners.splice(${n}); let r; try { r = !!firstOdds(); } catch (e) { r = 'threw'; } owners.splice(0, owners.length, ...o); return r; })()`);
    const r = []; for (const n of [8, 9, 10, 12, 14, 15, 24]) r.push(await at(n)); ok('D. 10 to 14 teams, as tested: none at 8, 9, 15 or 24', JSON.stringify(r) === JSON.stringify([false, false, true, true, true, false, false]), r); await S.ctx.close(); }
  { const S = await open(KO.w10), f0 = await S.wait(); await S.ev(`(LEAGUE_RULES[activeLeague.id] = { draft: 'toiletbowl' }, syncAll())`).catch(() => {}); const f = await S.wait(false); await sleep(1500); const g = await S.firsts();
    ok('D. a toilet bowl for the first picks: the chances go with the next Sync, the slot\'s price is back', f0.every(p => p && p.ch) && [f, g].every(x => x.every((p, i) => p && !p.ch && p.k === LINE[i])) && !S.errs.length, [f0.map(p => p && !!p.ch), g.map(p => p && p.k), LINE, S.errs]); await S.ctx.close(); }
  const S = await open({ now: '2027-01-14T18:00:00Z', week: 18, type: 'post' }); await sleep(2000); const f = await S.firsts(); ok("D. a season that's over: the real order's prices", f.every(p => p && !p.ch) && near(f[0].k, END[0], 2) && !S.errs.length, [f.map(p => p && p.k), S.errs]); await S.ctx.close();
}
if (RUN('F')) {
  for (const [name, dead] of [['the rest-of-season file', u => u.includes('projections_ros')], ['the schedule', u => /schedule\/nfl/.test(u)], ['any projections', u => /data\/proj\.json/.test(u) || /projections\/nfl/.test(u)], ['the simulator', u => u.includes('leagueMath.js')]]) {
    const S = await open(KO.w10, { dead }); await sleep(3500); const f = await S.firsts(); ok(`F. without ${name}: the slot's price, no errors`, f.every((p, i) => p && !p.ch && p.k === LINE[i]) && !S.errs.length, [f.map(p => p && p.k), S.errs]); await S.ctx.close(); }
  const S = await open(KO.w10, { late: u => (u.includes('projections_ros') ? 6000 : 0) }), f0 = await S.firsts(), f = await S.wait(); ok('F. the rest-of-season file six seconds late: first the slot\'s price, then the chances, by itself', f0.every((p, i) => !p.ch && p.k === LINE[i]) && f.every(p => p.ch) && f.some((p, i) => p.v !== f0[i].v) && !S.errs.length, [f0.map(p => p.k), f.map(p => p.k), S.errs]); await S.ctx.close();
}
if (RUN('G')) { const { S, f } = W10, { page, ev } = S, id = f[1].id, pct = x => (x > 0 && x < .005 ? '<1' : x < 1 && x >= .995 ? '>99' : Math.round(100 * x)) + '%';
  await ev(`openPlayerModal(${JSON.stringify(id)})`).catch(() => {}); await sleep(600);
  const card = await page.evaluate(() => (document.body.innerText.match(/Projected [^\n]*priced by its chances[^\n]*/) || [''])[0]), top3 = pct(f[1].ch[0] + f[1].ch[1] + f[1].ch[2]);
  ok('G. the pick\'s card says it, with the chance of the 1.01 and of the top three', card.includes(`priced by its chances: 1.01 ${pct(f[1].ch[0])}, top 3 ${top3}`), card.slice(0, 300));
  const t = await ev(`chanceText(P[${JSON.stringify(id)}])`); ok('G. the tooltip: every slot this team can land on, and which half it is', t.includes(`1.01 ${pct(f[1].ch[0])}`) && t.includes(`top 3 ${top3}`) && t.includes(`1.10 to 1.12 ${pct(f[1].ch[9] + f[1].ch[10] + f[1].ch[11])}`) && /KTC's half/.test(t) && !/undefined|NaN/.test(t), t);
  const body = await page.evaluate(() => document.body.innerText); ok("G. and the card doesn't call KTC's half published", /KTC's by its chances/i.test(body) && body.includes('Worth what it would bring at every slot'), (body.match(/KTC \/ FantasyCalc[^]{0,160}/) || [''])[0]);
  await page.keyboard.press('Escape'); const before = JSON.stringify(f.map(p => [p.k, p.v])); await ev(`typeof syncAll === 'function' ? syncAll() : null`).catch(() => {}); let jump = 0; for (let i = 0; i < 14; i++) { await sleep(250); const g = await S.firsts().catch(() => null); if (g && g.every(Boolean) && JSON.stringify(g.map(p => [p.k, p.v])) !== before) jump++; }
  ok('G. a second Sync: the same prices, and never another in between', jump === 0 && !S.errs.length, [jump, S.errs]);
  await ev(`switchTab('draft')`).catch(() => {}); await sleep(800); ok('G. no errors on the Draft tab', !S.errs.length, S.errs);
}
if (W10) await W10.S.ctx.close();
console.log(`\n${pass} passed, ${fail} failed`); await browser.close(); srv.close(); process.exit(fail ? 1 : 0);

// Planted faults (Jan 1 2027), each in a copy of index.html, all caught: lineups never in, or from Week 1; the best team at the 1.01; the slots at today's price; this week counted as played; divisions, a lottery,
// a toilet bowl or lowest Max PF let in; a man who has played counting for nothing; the 1.01 at the line once the order stands; the price not following when the simulator comes late; the card calling KTC's half published.
