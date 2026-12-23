// League -> Matchups and Title odds, two things a second build of the numbers found wrong on Dec 22 2026 (scripts/backtests/second_build), on the made-up
// league (moments.mjs), no network:
//   A. the lineup check starts nobody in an IR or taxi slot. Sleeper's matchup rows don't mark them (only the rosters do), so 10 of the owner's 36 taxi-league lineups were offered one
//   C. a tag left over from last week (check_mix.mjs has the rule itself): the lineup check and the win chance count him, and say "was Out"; on Saturday they don't
// The results are worked out here from the made-up scores, not read off the page. Run it on an older index.html (first argument) and it fails.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=] OFFLINE=1 [TW_CSS=] [V=1: list passes too] [PART=A|B|C] node tests/site/check_matchups.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment } from './moments.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8799), OFF = process.env.OFFLINE === '1', FIX = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}), sleep = ms => new Promise(r => setTimeout(r, ms));
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x != null ? ' :: ' + String(x).slice(0, 700) : ''}`); return c; };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);

// the League tab's season page at a moment M. edit(B) changes the made-up answers first; o: { me (roster number), dead (addresses that don't answer), rules }
async function open(M, edit, o = {}) {
  const B = buildMoment(FIX, M); if (edit) edit(B);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = [], n = {};
  await page.clock.setFixedTime(new Date(M.now)); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 220)));
  await page.addInitScript(([lg, me]) => { try { localStorage.setItem('dtc_lgsub', 'season'); localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: `Team${me}`, qbValMode: 'auto' }])); } catch (e) { /* */ } }, [B.L, o.me || 1]);
  const js = (route, x) => route.fulfill({ body: JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, route => {
    const url = route.request().url(), u = new URL(url); n[u.host + u.pathname] = (n[u.host + u.pathname] || 0) + 1;
    if (o.dead && o.dead.test(url)) return route.abort();
    if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1); return B.files[f] && fs.existsSync(path.join(ROOT, f)) ? js(route, B.files[f](JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')))) : route.continue(); }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(route, B.sleeperProj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) return js(route, B.schedOf(+u.pathname.split('/').pop())); const b = B.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
    if (/fantasycalc/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/index.html#league`); if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s);
  for (let i = 0; i < 40; i++) { try { if (await ev('owners.length') >= 12) break; } catch (e) { /* */ } await sleep(300); }
  if (o.rules) { await ev(`(LEAGUE_RULES['${B.L}'] = DIV_BRACKET_RULES, syncLiveSleeperAndFC(true).then(() => 1))`); await sleep(800); }
  const S = { B, page, errs, ev, n, close: () => ctx.close() }; await settle(S); return S;
}
async function settle(S) { let last = ''; for (let i = 0; i < 40; i++) { await sleep(300); const t = await S.page.evaluate(() => ['matchupsCard', 'playoffCard', 'lgSnap'].map(i => (document.getElementById(i) || {}).textContent || '').join('|')); if (t === last && !/Loading/.test(t) && /Lineup|lineup|odds|Champion/.test(t)) return; last = t; } }
// what the two cards and the tile say
const read = S => S.page.evaluate(() => {
  const T = x => x.replace(/\s+/g, ' ').trim(), mu = document.getElementById('matchupsCard'), po = document.getElementById('playoffCard'), tm = x => T(x).replace(/ ?YOU$/, '');
  const games = [...mu.querySelectorAll('[data-mu-open]')].map(b => { const lab = b.querySelector('.uppercase'), nm = [...b.querySelectorAll('.truncate.text-xs')].map(e => tm(e.textContent)), pc = [...b.querySelectorAll('span.w-12')].map(e => e.textContent); return { k: nm.slice().sort().join(' v '), lab: lab ? T(lab.textContent) : '', p: Object.fromEntries(nm.map((x, i) => [x, pc[i]]).sort()) }; });
  const idle = {}; [...mu.querySelectorAll('div')].forEach(d => { const m = !d.querySelector('div') && T(d.textContent).match(/^(Playoff bye|Knocked out|Missed the playoffs|Not decided yet|Still in, opponent not posted yet|(?:Toilet Bowl|Consolation)(?: bye|, opponent not posted yet)): (.*)$/); if (m) idle[m[1]] = m[2].split(', ').sort(); });
  const lc = [...mu.querySelectorAll('div')].find(d => /^Your lineup check/.test(T(d.textContent)));
  return { games: games.sort((a, b) => (a.k < b.k ? -1 : 1)), idle, unposted: /hasn't posted this week's games yet/.test(mu.textContent), lineup: lc ? T(lc.textContent) : '', status: T(mu.textContent).slice(0, 60),
    title: Object.fromEntries([...po.querySelectorAll('tbody tr')].map(r => [tm(r.cells[0].textContent), [...r.cells].slice(1).map(c => T(c.textContent))])), tb: (T(po.textContent).match(/the winner picks 1\.01\): (.*)$/) || [])[1] || '', po: T(po.textContent),
    tile: (e => (e ? T(e.closest('button').textContent) : ''))([...document.querySelectorAll('#lgSnap button div')].find(d => /Wk \d+|Season|Matchup/.test(d.textContent))) };
});
const PART = process.env.PART || 'AC', WED = { now: '2026-12-16T18:00Z', week: 15, type: 'regular' };

try {
  // ---- A. IR and taxi (Week 10, a Wednesday: nobody has kicked off) ----
  if (PART.includes('A')) {
    const M = { now: '2026-11-11T18:00Z', week: 10, type: 'regular' }, startOf = t => (t.match(/Start (.*?)(?:Bench|$)/) || ['', ''])[1], S0 = await open(M), r0 = await read(S0), names = S0.B.names, mine = S0.B.body[`/league/${S0.B.L}/rosters`][0];
    const ins = mine.players.filter(id => !mine.starters.includes(id) && names[id] && startOf(r0.lineup).includes(`${names[id][0]} `)); await S0.close();
    ok(`A. the case can fail: the check starts ${ins.length} bench players`, ins.length >= 2, r0.lineup);
    const put = (t, i) => B => { const r = B.body[`/league/${B.L}/rosters`][0]; r.taxi = t; r.reserve = i; }, S = await open(M, put([ins[0]], [ins[1]])), r = await read(S);
    ok('A. neither the one on the taxi squad nor the one on IR is offered, as a start or a close call', r.lineup && !r.lineup.includes(names[ins[0]][0]) && !r.lineup.includes(names[ins[1]][0]), r.lineup);
    // the best total, worked out here: every legal lineup from the players who can start, at the page's own projections
    const pr = JSON.parse(await S.ev(`JSON.stringify(Object.fromEntries(${JSON.stringify(mine.players)}.map(i => [i, (projOf(i, activeLeague.sc) || { v: 0 }).v])))`)), pos = id => (names[id] || [])[1];
    const bestOf = out => { const L = mine.players.filter(i => !out.includes(i)).sort((a, b) => pr[b] - pr[a]), by = p => L.filter(i => pos(i) === p), used = [...by('QB').slice(0, 1), ...by('RB').slice(0, 2), ...by('WR').slice(0, 2), ...by('TE').slice(0, 1)], rest = L.filter(i => !used.includes(i)), fl = rest.filter(i => pos(i) !== 'QB'), q = rest.find(i => pos(i) === 'QB');
      const a = [...fl.slice(0, 2)], sf = [q, fl[2]].filter(Boolean).sort((x, y) => pr[y] - pr[x])[0]; return [...used, ...a, sf].reduce((t, i) => t + pr[i], 0).toFixed(1); };
    const shown = (r.lineup.match(/best ([\d.]+)/) || [])[1];
    ok(`A. the best lineup is the best one without them (${shown})`, shown === bestOf([ins[0], ins[1]]) && shown !== bestOf([]), `${shown} against ${bestOf([ins[0], ins[1]])}, with them ${bestOf([])}`);
    ok('A. no page error', !S.errs.length, S.errs.join(' | ')); await S.close();
  }

  // ---- C. a tag left over from last week, in the lineup check and the win chance ----
  if (PART.includes('C')) {
    const tagged = (ids, back) => B => { const f = B.sleeperProj, day = tm => (B.sched.find(g => g.week === 15 && (g.home === tm || g.away === tm)) || {}).date; B.sleeperProj = u => f(u).map(x => (ids.includes(x.player_id) ? { ...x, date: day(x.team), player: { ...x.player, injury_status: 'Out', metadata: { injury_return_date: back || day(x.team) } } } : x)); };
    const M = { ...WED, field: 8 }, S0 = await open(M), r0 = await read(S0), rows = S0.B.body[`/league/${S0.B.L}/matchups/15`], mine = rows.find(x => x.roster_id === 1), opp = rows.find(x => x !== mine && x.matchup_id === mine.matchup_id), N = S0.B.names, ph = JSON.parse(await S0.ev(`JSON.stringify(Object.fromEntries(${JSON.stringify([...mine.players, ...opp.starters])}.map(i => [i, (projOf(i, activeLeague.sc) || { v: 0 }).v])))`)); await S0.close();
    const late = id => { const g = S0.B.sched.find(z => z.week === 15 && (z.home === N[id][2] || z.away === N[id][2])); return g && new Date(`${g.date}T12:00Z`).getUTCDay() === 0; }, top = L => L.filter(late).sort((a, b) => ph[b] - ph[a])[0], bench = top(mine.players.filter(i => !mine.starters.includes(i) && r0.lineup.includes(N[i][0]))), foe = top(opp.starters);   // Sunday players
    ok('C. the case can fail: a bench player worth starting and an opponent worth 10+', !!bench && ph[foe] >= 10, `${bench} ${ph[foe]}`);
    const S = await open(M, tagged([bench, foe])), r = await read(S);
    ok('C. Wednesday, tags from last week: the same win chance and lineup as without them', same(r.games, r0.games) && r.lineup.replace(/ · was Out| \(was Out\)/g, '') === r0.lineup && / was Out/.test(r.lineup), `${r.lineup.slice(0, 500)} || ${r0.lineup.slice(0, 500)}`); await S.close();
    const S2 = await open(M, tagged([bench, foe], '2027-01-03')), r2 = await read(S2);
    ok('C. out for this game too: he isn\'t started, and his opponent is the likelier winner', !new RegExp(`Start [^.]*${N[bench][0]}`).test(r2.lineup) && !same(r2.games, r0.games), r2.lineup.slice(0, 400)); await S2.close();
    const S3 = await open({ ...M, now: '2026-12-19T18:00Z' }, tagged([bench, foe])), r3 = await read(S3);
    ok('C. Saturday: the same tags count', !new RegExp(`Start [^.]*${N[bench][0]}`).test(r3.lineup) && !/was Out/.test(r3.lineup), r3.lineup.slice(0, 400)); await S3.close();
  }
} finally { await browser.close(); srv.close(); }
console.log(`\n${pass} passed, ${fail} failed`); process.exitCode = fail ? 1 : 0;
