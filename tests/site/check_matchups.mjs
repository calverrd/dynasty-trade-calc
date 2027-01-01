// League -> Matchups and Title odds, three things a second build of the numbers found wrong on Dec 22 2026 (scripts/backtests/second_build), on the made-up
// league (moments.mjs), no network:
//   A. the lineup check starts nobody in an IR or taxi slot. Sleeper's matchup rows don't mark them (only the rosters do), so 10 of the owner's 36 taxi-league lineups were offered one
//   B. the day or two after a playoff round, before Sleeper settles it (moments.mjs `blank`: no results, no teams in the next round, no games posted). The page has to read as it
//      does once Sleeper has filled the bracket in: the same games, win chances, title odds, Toilet Bowl odds, tile and lineup check, for a 6-team field with byes, an 8-team
//      field with a Consolation bracket, and a league whose own rules play for 1.01. Then: a re-seeded league (the pairs aren't knowable from Sleeper's bracket: "opponent not posted
//      yet", the odds already right), a level score, a commissioner's change to a score, last week's scores not loading, the weeks before and after, and the final
//   C. a tag left over from last week (check_mix.mjs has the rule itself): the lineup check and the win chance count him, and say "was Out"; on Saturday they don't
//   D. (Dec 23, owner) the lineup check says "If he plays" about a player whose tag says he might not (it said "clear call (70%+)" on the points alone), which day the other one plays
//      when that's sooner, and which of the starters it's counting on; and it says when a kicker, D/ST or any other starting slot has nobody in it
//   E. (Jan 1 2027) the rounds after this week's go by points so far and the lineups for the weeks left (lab J163)
// The results are worked out here from the made-up scores, not read off the page. Run it on an older index.html (first argument) and it fails.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=] OFFLINE=1 [TW_CSS=] [V=1: list passes too] [PART=A|B|C|D|E] node tests/site/check_matchups.mjs [repo root]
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

// the League tab's season page at a moment M. edit(B) changes the made-up answers first; o: { me (roster number), dead (addresses that don't answer), rules, tz }
async function open(M, edit, o = {}) {
  const B = buildMoment(FIX, M); if (edit) edit(B);
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, timezoneId: o.tz || 'America/Chicago' }), page = await ctx.newPage(), errs = [], n = {};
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
// the cards as they end up: the same text three times running with nothing on its way (with a busy machine it stood still for a moment before the projections landed)
async function settle(S) {
  let last = '', n = 0;
  for (let i = 0; i < 80; i++) {
    await sleep(300); const busy = await S.ev('PROJ.loading || LINES.loading || LSCH.loading || SCHED.loading || MU.koLoading ? 1 : 0');
    const t = await S.page.evaluate(() => ['matchupsCard', 'playoffCard', 'lgSnap'].map(i => (document.getElementById(i) || {}).textContent || '').join('|'));
    n = !busy && t === last && !/Loading/.test(t) && /Lineup|lineup|odds|Champion/.test(t) ? n + 1 : 0; last = t; if (n >= 2) return;
  }
}
// what the two cards and the tile say
const read = S => S.page.evaluate(() => {
  const T = x => x.replace(/\s+/g, ' ').trim(), mu = document.getElementById('matchupsCard'), po = document.getElementById('playoffCard'), tm = x => T(x).replace(/ ?YOU$/, '');
  const games = [...mu.querySelectorAll('[data-mu-open]')].map(b => { const lab = b.querySelector('.uppercase'), nm = [...b.querySelectorAll('.truncate.text-xs')].map(e => tm(e.textContent)), pc = [...b.querySelectorAll('span.w-12')].map(e => e.textContent); return { k: nm.slice().sort().join(' v '), lab: lab ? T(lab.textContent) : '', p: Object.fromEntries(nm.map((x, i) => [x, pc[i]]).sort()) }; });
  const idle = {}; [...mu.querySelectorAll('div')].forEach(d => { const m = !d.querySelector('div') && T(d.textContent).match(/^(Playoff bye|Knocked out|Missed the playoffs|Not decided yet|Still in, opponent not posted yet|(?:Toilet Bowl|Consolation)(?: bye|, opponent not posted yet)): (.*)$/); if (m) idle[m[1]] = m[2].split(', ').sort(); });
  const lc = [...mu.querySelectorAll('div')].find(d => /^Your lineup check/.test(T(d.textContent)));
  return { games: games.sort((a, b) => (a.k < b.k ? -1 : 1)), idle, unposted: /hasn't posted this week's games yet/.test(mu.textContent), lineup: lc ? T(lc.textContent) : '', li: lc ? [...lc.querySelectorAll('li')].map(e => T(e.textContent)) : [], count: ((lc && T(lc.textContent).match(/Counting on .*? to play(?: \([^)]*\))?\./)) || [''])[0], status: T(mu.textContent).slice(0, 60),
    title: Object.fromEntries([...po.querySelectorAll('tbody tr')].map(r => [tm(r.cells[0].textContent), [...r.cells].slice(1).map(c => T(c.textContent))])), tb: (T(po.textContent).match(/the winner picks 1\.01\): (.*)$/) || [])[1] || '', po: T(po.textContent),
    tile: (e => (e ? T(e.closest('button').textContent) : ''))([...document.querySelectorAll('#lgSnap button div')].find(d => /Wk \d+|Season|Matchup/.test(d.textContent))) };
});
const PART = process.env.PART || 'ABCDE', TUE = { now: '2026-12-22T18:00Z', week: 16, type: 'regular' }, WED = { now: '2026-12-16T18:00Z', week: 15, type: 'regular' }, nm = r => `Team ${r}`, vs = (a, b) => [nm(a), nm(b)].sort().join(' v ');

try {
  // ---- A. IR and taxi (Week 10, a Wednesday: nobody has kicked off) ----
  if (PART.includes('A')) {
    const M = { now: '2026-11-11T18:00Z', week: 10, type: 'regular' }, startOf = t => (t.match(/Start (.*?)(?:Bench|$)/) || ['', ''])[1], S0 = await open(M), r0 = await read(S0), names = S0.B.names, mine = S0.B.body[`/league/${S0.B.L}/rosters`][0];
    const ins = mine.players.filter(id => !mine.starters.includes(id) && names[id] && startOf(r0.lineup).includes(`${names[id][0]} `)); await S0.close();
    ok(`A. the case can fail: the check starts ${ins.length} bench players`, ins.length >= 2, r0.lineup);
    const put = (t, i) => B => { const r = B.body[`/league/${B.L}/rosters`][0]; r.taxi = t; r.reserve = i; }, S = await open(M, put([ins[0]], [ins[1]])), r = await read(S);
    ok('A. neither the one on the taxi squad nor the one on IR is offered, as a start or a close call', r.lineup && !r.lineup.includes(names[ins[0]][0]) && !r.lineup.includes(names[ins[1]][0]), r.lineup);
    // the best total, worked out here: every legal lineup from the players who can start, at the page's own projections
    const pr = JSON.parse(await S.ev(`JSON.stringify(Object.fromEntries(${JSON.stringify(mine.players)}.map(i => [i, (projOf(i, activeLeague.sc) || { v: 0 }).v])))`)), play = new Set(S.B.sched.filter(g => g.week === 10).flatMap(g => [g.home, g.away])), byes = mine.players.filter(i => pr[i] > 0 && !play.has(S.B.tmOf(i))), pos = id => (names[id] || [])[1];
    byes.forEach(i => { pr[i] = 0; });   // the made-up projections have a number for a man on a bye; the check counts him 0 (Dec 30)
    const bestOf = out => { const L = mine.players.filter(i => !out.includes(i)).sort((a, b) => pr[b] - pr[a]), by = p => L.filter(i => pos(i) === p), used = [...by('QB').slice(0, 1), ...by('RB').slice(0, 2), ...by('WR').slice(0, 2), ...by('TE').slice(0, 1)], rest = L.filter(i => !used.includes(i)), fl = rest.filter(i => pos(i) !== 'QB'), q = rest.find(i => pos(i) === 'QB');
      const a = [...fl.slice(0, 2)], sf = [q, fl[2]].filter(Boolean).sort((x, y) => pr[y] - pr[x])[0]; return [...used, ...a, sf].reduce((t, i) => t + pr[i], 0).toFixed(1); };
    const shown = (r.lineup.match(/best ([\d.]+)/) || [])[1];
    ok(`A. ${byes.length} of my men with a projection are on a bye: none is started`, byes.length > 0 && !byes.some(i => startOf(r.lineup).includes(`${names[i][0]} `)), byes.map(i => names[i][0]).join());
    ok(`A. the best lineup is the best one without them (${shown})`, shown === bestOf([ins[0], ins[1]]) && shown !== bestOf([]), `${shown} against ${bestOf([ins[0], ins[1]])}, with them ${bestOf([])}`);
    ok('A. no page error', !S.errs.length, S.errs.join(' | ')); await S.close();
    // the page left open while he moves the one on the taxi squad up, in Sleeper: 11 minutes later the card asks again
    const later = async (S, m) => { await S.page.clock.setFixedTime(new Date(Date.parse(M.now.replace('Z', ':00Z')) + m * 60000)); await S.ev('(renderMatchups(), 1)'); await settle(S); return read(S); }, rost = S => S.n[`api.sleeper.app/v1/league/${S.B.L}/rosters`];
    const S2 = await open(M, put([ins[0]], [])), a = await read(S2), n0 = rost(S2); S2.B.body[`/league/${S2.B.L}/rosters`][0].taxi = []; const a9 = await later(S2, 9), n9 = rost(S2), b = await later(S2, 11);
    ok('A. moved off the taxi squad with the page open: offered at the next refresh, as on a new page', !a.lineup.includes(names[ins[0]][0]) && a9.lineup === a.lineup && b.lineup === r0.lineup, b.lineup);
    ok('A. that refresh asks for the rosters once, and not before 10 minutes', n9 === n0 && rost(S2) === n0 + 1 && !S2.errs.length, `${n0} ${n9} ${rost(S2)} ${S2.errs}`); await S2.close();
    // moved up and started, and the rosters don't answer: he's in the lineup, so he counts
    const o = {}, S3 = await open(M, put([ins[0]], []), o), L3 = S3.B.body[`/league/${S3.B.L}/matchups/10`].find(x => x.roster_id === 1), out = L3.starters.filter(i => pos(i) === pos(ins[0])).sort((x, y) => pr[x] - pr[y])[0]; L3.starters = L3.starters.map(i => (i === out ? ins[0] : i)); o.dead = /\/rosters$/;
    const c = await later(S3, 11), [set, best] = (c.lineup.match(/Set ([\d.]+) · best ([\d.]+)/) || []).slice(1).map(Number);
    ok('A. in the lineup Sleeper has, with the rosters not answering: he counts, so the best is never under what\'s set', best >= set && set > 0 && !new RegExp(`Bench [^.]*${names[ins[0]][0]}`).test(c.lineup), c.lineup.slice(0, 400)); await S3.close();
    // (Dec 24) a starter on his bye: no game for his team in the schedule, no projection for his teammates. He counted as already under way, so the check never said to bench him
    const away = mine.starters.find(i => ['RB', 'WR'].includes(pos(i)) && !new RegExp(`Bench [^.]*${names[i][0]}`).test(r0.lineup)), tm = names[away][2], bye = B => { const f = B.schedOf, g = B.sleeperProj; B.schedOf = y => f(y).filter(x => x.week !== 10 || (x.home !== tm && x.away !== tm)); B.sleeperProj = u => { const x = g(u); return Array.isArray(x) ? x.filter(z => (z.team || (z.player || {}).team) !== tm) : x; }; const h = B.files['data/proj.json']; B.files['data/proj.json'] = x => { const o = h(x); return { ...o, teams: (o.teams || []).filter(t => t !== tm), p: Object.fromEntries(Object.entries(o.p).filter(([i]) => (names[i] || [])[2] !== tm)) }; }; };
    const S4 = await open(M, bye), d = await read(S4), line = d.li.find(t => t.includes(`over ${names[away][0]}`)) || '', nm0 = names[away][0]; ok('A. a starter on his bye: the check says to bench him, and why', new RegExp(`Bench [^.]*${nm0}|, ${nm0}`).test(d.lineup) && line.includes(`(${nm0} projects 0, on bye)`) && !S4.errs.length, [names[away], line, d.lineup.slice(0, 500), S4.errs]);
    await S4.ev(`(P.find(p => p && String(p.sleeperId) === '${away}').team = 'FA', renderMatchups(), 1)`); await settle(S4); const fa = (await read(S4)).li.find(t => t.includes(`over ${nm0}`)) || ''; ok('A. one without a team is benched too, and isn\'t called on bye', fa.includes(`(${nm0} projects 0)`), fa); await S4.close();
  }

  // ---- B. the round after, before Sleeper settles it ----
  if (PART.includes('B')) {
  const pts = (B, w, r) => { const x = B.body[`/league/${B.L}/matchups/${w}`].find(z => z.roster_id === r); return x.custom_points != null ? x.custom_points : x.points; };
  for (const [name, X, o] of [['6 teams, 2 byes, a Toilet Bowl', {}, {}], ['8 teams, a Consolation bracket', { field: 8, consol: true }, {}], ['8 teams, the Toilet Bowl plays for 1.01', { field: 8, consol: true, div: true }, { rules: true }]]) {
    const F = await open({ ...TUE, ...X }, null, o), f = await read(F), B = F.B, sd = B.seed; await F.close();
    // who should be through, from the scores: the higher one, in a Toilet Bowl the lower one
    const go = (a, b, low) => ((pts(B, 15, a) > pts(B, 15, b)) !== !!low ? [a, b] : [b, a]), g8 = X.field === 8;
    const W = g8 ? [go(sd(1), sd(8)), go(sd(4), sd(5)), go(sd(2), sd(7)), go(sd(3), sd(6))] : [go(sd(4), sd(5)), go(sd(3), sd(6))], N = g8 ? [go(sd(9), sd(12), !X.consol), go(sd(10), sd(11), !X.consol)] : [go(sd(10), sd(11), !X.consol), go(sd(9), sd(12), !X.consol)];
    const want = g8 ? [vs(W[0][0], W[1][0]), vs(W[2][0], W[3][0]), vs(W[0][1], W[1][1]), vs(W[2][1], W[3][1]), vs(N[0][0], N[1][0]), vs(N[0][1], N[1][1])] : [vs(sd(1), W[0][0]), vs(sd(2), W[1][0]), vs(W[0][1], W[1][1]), vs(sd(7), N[0][0]), vs(sd(8), N[1][0]), vs(N[0][1], N[1][1])];
    const title = g8 ? [W[0][0], W[1][0], W[2][0], W[3][0]] : [sd(1), sd(2), W[0][0], W[1][0]], out = W.map(x => x[1]);
    for (const me of [title[0], title[title.length - 1], out[0], N[0][0]]) {   // seen as a favorite, a team that just won, one that's out and one that never was in
      const tag = `B. ${name}, as ${me === title[0] ? 'a title team' : me === out[0] ? 'a team knocked out' : me === N[0][0] ? 'a team outside the playoffs' : 'last week\'s winner'}`;
      const S1 = await open({ ...TUE, ...X }, null, { ...o, me }), full = await read(S1); await S1.close();
      const S = await open({ ...TUE, ...X, blank: true }, null, { ...o, me }), r = await read(S);
      ok(`${tag}: the 6 games are paired from last week's scores`, same(r.games.map(g => g.k), want.slice().sort()), `${r.games.map(g => g.k)} against ${want.slice().sort()}`);
      ok(`${tag}: labels and win chances as once Sleeper has posted them`, same(r.games, full.games) && r.games.length === 6, JSON.stringify([r.games, full.games]));
      ok(`${tag}: nobody is called knocked out, and nobody is idle`, same(r.idle, {}) && same(full.idle, {}), JSON.stringify(r.idle));
      ok(`${tag}: title odds as with Sleeper's results, only the 4 teams left in it`, same(r.title, full.title) && same(Object.keys(r.title).sort(), title.map(nm).sort()), JSON.stringify([r.title, full.title]));
      ok(`${tag}: the 1.01 odds too`, r.tb === full.tb && (o.rules ? r.tb.split(' · ').length === 2 && N.every(x => r.tb.includes(nm(x[0]))) : r.tb === ''), `${r.tb} against ${full.tb}`);
      ok(`${tag}: the tile and the lineup check`, r.tile === full.tile && /vs Team \d+.*to win/.test(r.tile) && r.lineup === full.lineup && r.lineup.length > 100, `${r.tile} against ${full.tile}`);
      ok(`${tag}: it says where the games come from, and stops saying so once they're posted`, r.unposted && !full.unposted && /hasn't filled in last week's results yet/.test(r.po) && !/hasn't filled in/.test(full.po), r.po.slice(0, 400));
      ok(`${tag}: no page error, last week asked for once`, !S.errs.length && !S1.errs.length && S.n[`api.sleeper.app/v1/league/${B.L}/matchups/15`] === 1, `${S.errs} ${S.n[`api.sleeper.app/v1/league/${B.L}/matchups/15`]}`);
      if (me === title[0]) {   // the weeks on either side of it
        const page = async w => { await S.page.evaluate(w => { const b = document.querySelector(`[data-mu-week="${w}"]`); b.click(); }, w); await settle(S); return read(S); };
        const w17 = await page(17), w16 = await page(16), w15 = await page(15);
        ok(`${tag}: next week's page says who isn't decided and who is out`, same(w17.idle['Not decided yet'], title.map(nm).sort()) && same(w17.idle['Knocked out'], out.map(nm).sort()), JSON.stringify(w17.idle));
        ok(`${tag}: last week's page still has its games${g8 ? '' : ', and its byes'}`, w15.games.length === 6 - (g8 ? 0 : 2) && (g8 || same(w15.idle['Playoff bye'], [nm(sd(1)), nm(sd(2))].sort())) && !w15.idle['Knocked out'], JSON.stringify([w15.games.length, w15.idle]));
        ok(`${tag}: and back`, same(w16.games, r.games), JSON.stringify(w16.games));
      }
      await S.close();
    }
  }
  {   // re-seeded: Sleeper's bracket doesn't say who plays whom
    const F = await open({ ...TUE, reseed: true }), f = await read(F), sd = F.B.seed, B = F.B; await F.close();
    const W = [[4, 5], [3, 6]].map(([a, b]) => (pts(B, 15, sd(a)) > pts(B, 15, sd(b)) ? sd(a) : sd(b))), alive = [sd(1), sd(2), ...W].map(nm).sort();
    const S = await open({ ...TUE, reseed: true, blank: true }, null, { me: W[0] }), r = await read(S), strip = t => Object.fromEntries(Object.entries(t).map(([k, v]) => [k, v.slice(0, 2)]));
    ok('B. re-seeded: 4 teams still in, their opponents not posted yet', same(r.idle['Still in, opponent not posted yet'], alive) && !r.games.some(g => alive.some(a => g.k.split(' v ').includes(a))), JSON.stringify([r.idle, r.games]));
    ok('B. re-seeded: the odds are already the ones with Sleeper\'s pairs', same(strip(r.title), strip(f.title)) && Object.values(r.title).every(v => v[2] === 'Opponent not posted yet'), JSON.stringify([r.title, f.title]));
    ok('B. re-seeded: your tile and lineup check know you\'re in', /Still in ?Opponent not posted yet/.test(r.tile) && r.lineup.length > 100, r.tile); await S.close();
  }
  {   // a level score, and a commissioner's change
    const set = (r1, v1, r2, v2) => B => { const L = B.body[`/league/${B.L}/matchups/15`]; L.find(x => x.roster_id === B.seed(r1)).custom_points = v1; L.find(x => x.roster_id === B.seed(r2)).custom_points = v2; };
    const T1 = await open({ ...TUE, blank: true }, set(4, 111.1, 5, 111.1)), t = await read(T1), sd = T1.B.seed; ok('B. a level score goes to the higher seed', t.games.some(g => g.k === vs(sd(1), sd(4))) && !!t.title[nm(sd(4))] && !t.title[nm(sd(5))], JSON.stringify(t.games.map(g => g.k))); await T1.close();
    for (const [a, b] of [[4, 5], [5, 4]]) { const S = await open({ ...TUE, blank: true }, set(a, 200, b, 1)), r = await read(S); ok(`B. a score the commissioner set counts (seed ${a} through)`, r.games.some(g => g.k === vs(sd(1), sd(a))) && !!r.title[nm(sd(a))] && !r.title[nm(sd(b))], JSON.stringify(r.games.map(g => g.k))); await S.close(); }
    const L1 = await open({ ...TUE, blank: true }, set(9, 50, 12, 50)), l = await read(L1);
    ok('B. a level Toilet Bowl score waits for Sleeper', !l.games.some(g => g.k.split(' v ').includes(nm(sd(8)))) && (l.idle['Toilet Bowl, opponent not posted yet'] || []).includes(nm(sd(8))) && [9, 12].every(i => (l.idle['Missed the playoffs'] || []).includes(nm(sd(i)))), JSON.stringify([l.games.map(g => g.k), l.idle])); await L1.close();
  }
  {   // last week's scores don't load: nothing is claimed
    const S = await open({ ...TUE, blank: true }, null, { dead: /\/matchups\/15$/ }), r = await read(S), sd = S.B.seed, tot = Object.values(r.title).reduce((a, v) => a + (/^</.test(v[0]) ? 0.25 : /^>/.test(v[0]) ? 99.75 : parseFloat(v[0])), 0);
    ok('B. last week\'s scores missing: "not decided yet", nobody knocked out', same(r.idle['Not decided yet'], [3, 4, 5, 6].map(i => nm(sd(i))).sort()) && same(r.idle['Still in, opponent not posted yet'], [1, 2].map(i => nm(sd(i))).sort()) && !r.idle['Knocked out'] && !r.unposted, JSON.stringify(r.idle));
    ok('B. last week\'s scores missing: odds for all six, adding to 100, and it asks once (three tries counted as one)', Object.keys(r.title).length === 6 && Math.abs(tot - 100) <= 3 && [1, 3].includes(S.n[`api.sleeper.app/v1/league/${S.B.L}/matchups/15`]) && !S.errs.length, `${tot} ${S.n[`api.sleeper.app/v1/league/${S.B.L}/matchups/15`]} ${S.errs}`); await S.close();
  }
  {   // Sunday afternoon: a score that can still change isn't a result
    const S = await open({ now: '2026-12-27T19:30Z', week: 16, type: 'regular' }), r = await read(S);
    ok('B. games in progress: all four still have a chance, and nothing is read off this week\'s scores', Object.keys(r.title).length === 4 && Object.values(r.title).every(v => v[0] !== '0%' && !/^(0|100)%/.test(v[2])) && !/hasn't filled in/.test(r.po) && /In progress/.test(r.status), JSON.stringify([r.title, r.status])); await S.close();
  }
  {   // (a made-up final can end level, as it did on Dec 24's prices: the bracket's winner stands) after the final, before Sleeper names the champion; and a bye team that has lost since, in the week it had off
    const M = { now: '2027-01-05T18:00Z', week: 18, type: 'regular' }, F = await open(M), fin = F.B.body[`/league/${F.B.L}/winners_bracket`].find(x => x.p === 1), f = await read(F);
    const S = await open({ ...M, blank: true }), r = await read(S);
    const note = 'By the final\'s score. Sleeper hasn\'t made it official yet.';
    ok('B. the champion is the final\'s higher score until Sleeper says, and the card says that', r.po.includes(`Champion: Team ${fin.w} `) && r.po.includes(`over Team ${fin.l}`) && r.po === f.po + note && !f.po.includes('official') && pts(F.B, 17, fin.w) >= pts(F.B, 17, fin.l), `${r.po.slice(0, 200)} against ${f.po.slice(0, 200)}`);
    ok('B. and the season reads as over', /Season over/.test(r.tile) && r.tile === f.tile, r.tile); await S.close();
    await F.page.evaluate(() => { const b = document.querySelector('[data-mu-week="16"]'); b.click(); }); await settle(F); await F.page.evaluate(() => { const b = document.querySelector('[data-mu-week="15"]'); b.click(); }); await settle(F); const w15 = await read(F), sd = F.B.seed;
    ok('B. Round 1\'s page keeps its byes, whatever happened to them later', same(w15.idle['Playoff bye'], [nm(sd(1)), nm(sd(2))].sort()) && !w15.idle['Knocked out'], JSON.stringify(w15.idle)); await F.close();
  }
  }

  // ---- C. a tag left over from last week, in the lineup check and the win chance ----
  if (PART.includes('C')) {
    const tagged = (ids, back) => B => { const f = B.sleeperProj, day = tm => (B.sched.find(g => g.week === 15 && (g.home === tm || g.away === tm)) || {}).date; B.sleeperProj = u => f(u).map(x => (ids.includes(x.player_id) ? { ...x, date: day(x.team), player: { ...x.player, injury_status: 'Out', metadata: { injury_return_date: back || day(x.team) } } } : x)); };
    const M = { ...WED, field: 8 }, S0 = await open(M), r0 = await read(S0), rows = S0.B.body[`/league/${S0.B.L}/matchups/15`], mine = rows.find(x => x.roster_id === 1), opp = rows.find(x => x !== mine && x.matchup_id === mine.matchup_id), N = S0.B.names, ph = JSON.parse(await S0.ev(`JSON.stringify(Object.fromEntries(${JSON.stringify([...mine.players, ...opp.starters])}.map(i => [i, (projOf(i, activeLeague.sc) || { v: 0 }).v])))`)); await S0.close();
    const late = id => { const g = N[id] && S0.B.sched.find(z => z.week === 15 && (z.home === N[id][2] || z.away === N[id][2])); return g && new Date(`${g.date}T12:00Z`).getUTCDay() === 0; }, top = L => L.filter(late).sort((a, b) => ph[b] - ph[a])[0], bench = top(mine.players.filter(i => !mine.starters.includes(i) && r0.lineup.includes(N[i][0]))), foe = top(opp.starters);   // Sunday players; an empty spot ("0") isn't one: team 8 has no tight end on the saved prices, and the day's projections decide who the opponent is (Dec 26)
    ok('C. the case can fail: a bench player worth starting and an opponent worth 10+', !!bench && ph[foe] >= 10, `${bench} ${ph[foe]}`);
    const S = await open(M, tagged([bench, foe])), r = await read(S);
    ok('C. Wednesday, tags from last week: the same win chance and lineup as without them', same(r.games, r0.games) && r.lineup.replace(/ · was Out| \(was Out\)|If he plays, | · [^·]+ plays first, (?:on [A-Z][a-z]+day|[A-Z][a-z]+day at [\d:]+\s[AP]M)/g, '') === r0.lineup && /\bwas Out/.test(r.lineup) && /If he plays, |Close calls?: .*?\(was Out\)/.test(r.lineup),   // which of the two sentences names him goes by how close the call is, so by the day's prices
       `${r.lineup.slice(0, 500)} || ${r0.lineup.slice(0, 500)}`); await S.close();
    const S2 = await open(M, tagged([bench, foe], '2027-01-03')), r2 = await read(S2);
    ok('C. out for this game too: he isn\'t started, and his opponent is the likelier winner', !new RegExp(`Start [^.]*${N[bench][0]}`).test(r2.lineup) && !same(r2.games, r0.games), r2.lineup.slice(0, 400)); await S2.close();
    const S3 = await open({ ...M, now: '2026-12-19T18:00Z' }, tagged([bench, foe])), r3 = await read(S3);
    ok('C. Saturday: the same tags count', !new RegExp(`Start [^.]*${N[bench][0]}`).test(r3.lineup) && !/was Out/.test(r3.lineup), r3.lineup.slice(0, 400)); await S3.close();
  }

  // ---- D. might not play, and nobody in a slot ----
  if (PART.includes('D')) {
    // (Dec 24, owner) Teams 1 and 2 are made up for this part, their players and their projections. Drafted from the day's prices and projected by the day's file, Team 2 could have a slot nobody on it could
    // fill, or two men level on points, and these checks failed with the page fine. In lineup order, then the bench. Team 1 has two changes to make, a back (15 over 7) and a receiver (14 over 6); Team 2 has
    // none. In Week 15 SF plays on Thursday and SEA on Saturday; everyone else has a Sunday game that week and in Week 10. Real names from Sleeper's list that no team in the league has
    const SIDE = { 1: [['QB', 20, 'DET'], ['RB', 18, 'MIN'], ['RB', 7, 'NYJ'], ['WR', 17, 'CIN'], ['WR', 6, 'CAR'], ['TE', 12, 'LV'], ['RB', 13, 'GB'], ['WR', 11, 'HOU'], ['QB', 19, 'MIA'], ['RB', 15, 'ATL'], ['WR', 14, 'JAX'], ['QB', 5, 'TEN'], ['TE', 2, 'IND']],
      2: [['QB', 21, 'CLE'], ['RB', 18, 'SF'], ['RB', 16, 'NO'], ['WR', 17, 'SEA'], ['WR', 15, 'ARI'], ['TE', 13, 'PIT'], ['RB', 14, 'DAL'], ['WR', 12, 'LAR'], ['QB', 19, 'NYJ'], ['RB', 6, 'CIN'], ['WR', 5, 'CAR'], ['QB', 4, 'TEN'], ['TE', 2, 'IND']] };
    const B0 = buildMoment(FIX, WED), R0 = B0.body[`/league/${B0.L}/rosters`], times = {}; Object.values(B0.names).forEach(x => { times[x[0]] = (times[x[0]] || 0) + 1; });
    const owned = new Set(R0.flatMap(x => x.players)), spare = Object.keys(B0.names).filter(id => !owned.has(id) && times[B0.names[id][0]] === 1 && /^[A-Z][a-z]+ [A-Z][a-z]+$/.test(B0.names[id][0])).sort((x, y) => x - y);
    const CAST = Object.fromEntries(Object.entries(SIDE).map(([rid, L]) => [rid, L.map(([pos, v, tm]) => ({ id: spare.splice(spare.findIndex(id => B0.names[id][1] === pos), 1)[0], pos, v, tm }))])), ALL = [...CAST[1], ...CAST[2]], ownTeam = Object.fromEntries(ALL.map(c => [c.id, c.tm]));
    const unread = new Set([...ALL.map(c => c.id), ...R0.filter(x => x.roster_id < 3).flatMap(x => x.players)]);   // the ones the two teams drafted stay on the bench, with no projection
    const cast = B => { [1, 2].forEach(rid => Object.keys(B.body).filter(k => /\/(rosters|matchups\/\d+)$/.test(k)).forEach(k => B.body[k].filter(x => x.roster_id === rid).forEach(x => { x.starters = [...CAST[rid].slice(0, 9).map(c => c.id), ...x.starters.slice(9)]; x.players = [...CAST[rid].map(c => c.id), ...x.players]; })));
      const f = B.sleeperProj, h = B.files['data/proj.json'], keep = o => Object.fromEntries(Object.entries(o || {}).filter(([id]) => !unread.has(id))); B.files['data/proj.json'] = x => { const o = h(x); return { ...o, p: keep(o.p), m: keep(o.m) }; };
      B.sleeperProj = u => { const q = new URL(u), w = +q.pathname.split('/').pop(), want = q.searchParams.getAll('position[]'); return [...f(u).filter(x => !unread.has(String(x.player_id))), ...ALL.filter(c => want.includes(c.pos)).map(c => { const g = B.sched.find(z => z.week === w && (z.home === c.tm || z.away === c.tm)), [a1, b1] = B.names[c.id][0].split(' ');
        return g && { player_id: c.id, team: c.tm, opponent: g.home === c.tm ? g.away : g.home, stats: { rec_yd: 10 * c.v, pts_ppr: c.v }, player: { position: c.pos, first_name: a1, last_name: b1, injury_status: null, team: c.tm } }; }).filter(Boolean)]; }; };
    const openD = (m, edit, o) => open(m, B => { cast(B); if (edit) edit(B); }, o);
    // every projection gets its game's date, as Sleeper sends them; fix(row, id) changes some
    const rows = fix => B => { const f = B.sleeperProj, day = (w, tm) => (B.sched.find(g => g.week === w && (g.home === tm || g.away === tm)) || {}).date; B.sleeperProj = u => { const w = +new URL(u).pathname.split('/').pop(); return f(u).map(x => { const d = { ...x, date: day(w, x.team) }; return (fix && fix(d, String(x.player_id))) || d; }); }; };
    const tag = (d, t, back) => ({ ...d, player: { ...d.player, injury_status: t, ...(back ? { metadata: { injury_return_date: d.date } } : {}) } }), clean = L => L.map(t => t.replace(/ · (Questionable|was Out)/g, '')), noPlay = t => !/If he plays|Counting on|plays first/.test(t);
    const M = { ...WED, field: 8 }, S0 = await openD(M, rows()), r0 = await read(S0), N = S0.B.names, mine = S0.B.body[`/league/${S0.B.L}/matchups/15`].find(x => x.roster_id === 1), nmOf = id => N[id][0];
    const sw = r0.li.map(t => t.match(/^(.+?) over (.+?): \+/)).filter(Boolean).map(m => [1, 2].map(i => mine.players.find(id => nmOf(id) === m[i])))[0] || []; await S0.close();
    const [a, b] = sw, line = r => r.li.find(t => t.includes(`${nmOf(a)} over ${nmOf(b)}: `)) || '', call = t => t.split(' · implied')[0], bare = t => t.replace(/ · [^·]+ plays first, (?:on [A-Z][a-z]+day|[A-Z][a-z]+day at [\d:]+\s[AP]M)/, '');   // call: without the betting line's words, which go by team
    ok('D. the case can fail: the two changes are suggested, and with nobody tagged the check has no "if"', a === CAST[1][9].id && b === CAST[1][2].id && r0.li.length === 4 && noPlay(r0.lineup) && line(r0).startsWith(nmOf(a)), r0.lineup.slice(0, 500));
    // the two get a team each, so the day and the kickoff are the ones meant here, whoever they are: Week 15 has SF on Thursday, CHI on Saturday, DAL and MIA on Sunday, NE on Monday
    const on = (ta, tb, t = 'Questionable', more = {}) => rows((d, id) => (id === a ? { ...(t ? tag(d, t) : d), team: ta, ...more.a } : id === b ? { ...d, team: tb, ...more.b } : null)), go = async (e, o) => { const S = await openD(M, e, o), r = await read(S); ok('D. his day: no page error', !S.errs.length, S.errs.join()); await S.close(); return r; };
    { const days = Object.fromEntries(['SF', 'CHI', 'DAL', 'MIA', 'NE'].map(t => [t, new Date(`${(S0.B.sched.find(g => g.week === 15 && (g.home === t || g.away === t)) || {}).date}T12:00Z`).getUTCDay()])); ok('D. the days these teams play', same(days, { SF: 4, CHI: 6, DAL: 0, MIA: 0, NE: 1 }), JSON.stringify(days)); }
    { // the one it would start is Questionable: an earlier day, the same game, a later day, by the schedule
      const same1 = await go(on('DAL', 'DAL')); ok('D. Questionable: "If he plays" in front of the same call, and nothing else changes', line(same1) === `If he plays, ${call(line(r0))}` && same(clean(same1.li).map(t => call(t.replace('If he plays, ', ''))), r0.li.map(call)) && !same1.count, JSON.stringify([same1.li, r0.li]));
      for (const [ta, tb, say] of [['DAL', 'SF', 'Thursday'], ['DAL', 'CHI', 'Saturday'], ['NE', 'DAL', 'Sunday'], ['SF', 'NE', ''], ['DAL', 'NE', '']]) { const x = line(await go(on(ta, tb))); ok(`D. his game ${ta}'s, the other one's ${tb}'s: ${say || 'nothing about it'}`, x.startsWith(`If he plays, ${call(line(r0))}`) && (say ? x.includes(` · ${nmOf(b)} plays first, on ${say}`) : !/plays first/.test(x)), x); }
      const blank = line(await go(on('DAL', 'SF', 'Questionable', { b: { date: null } }))); ok('D. Sleeper gives the other one no date (it does that at 0 points): the schedule has it', blank.includes(`${nmOf(b)} plays first, on Thursday`), blank);
      const early = line(await go(on('DAL', 'DAL', 'Questionable', { a: { date: '2026-12-20' }, b: { date: '2026-12-17' } }), { dead: /schedule\/nfl/ })); ok('D. no schedule: the day on the projection stands in', early.includes(`${nmOf(b)} plays first, on Thursday`), early);
      const none = await go(on('DAL', 'SF', '')); ok('D. nobody tagged and the other one plays sooner: nothing about that either', noPlay(none.lineup) && line(none).startsWith(nmOf(a)), line(none));
    }
    { // the same day, by kickoff: DAL for the one who might not play, MIA for the other. He locks before a's inactives (90 minutes before a's game), or he doesn't
      const at = (ka, kb, week, t) => B => { on('DAL', 'MIA', t)(B); const f = B.files['data/streamers.json']; B.files['data/streamers.json'] = x => { const o = f(x); return { ...o, week: week || o.week, ko: { ...o.ko, DAL: ka, MIA: kb } }; }; }, one = async (e, o) => line(await go(e, o));
      const noon = '2026-12-20T18:00Z', night = '2026-12-21T01:20Z', says = new RegExp(` · ${nmOf(b)} plays first, Sunday at 12:00\\sPM`);
      const first = await one(at(night, noon)); ok('D. the same Sunday, noon against the night game: it says he plays first, and when', /^If he plays, /.test(first) && says.test(first), first);
      for (const [lab, ka, kb, yes] of [['4:05 against 4:25 Eastern', '2026-12-20T21:25Z', '2026-12-20T21:05Z', false], ['89 minutes', '2026-12-20T19:29Z', noon, false], ['90 minutes', '2026-12-20T19:30Z', noon, true], ['the other one later', noon, night, false]]) { const x = await one(at(ka, kb)); ok(`D. the same Sunday, ${lab}: ${yes ? 'said' : 'nothing'}`, /^If he plays, /.test(x) && says.test(x) === yes && /plays first/.test(x) === yes, x); }
      const none = await one(at(night, noon, 0, '')); ok('D. the same Sunday, nobody tagged: nothing', noPlay(none) && none.startsWith(nmOf(a)), none);
      const old = await one(at(night, noon, 14)), gone = await one(at(night, noon), { dead: /streamers\.json/ }); ok('D. kickoffs from another week, or none at all: nothing is claimed about the same day', [old, gone].every(x => /^If he plays, /.test(x) && !/plays first/.test(x)), JSON.stringify([old, gone]));
      const syd = await one(at(night, noon), { tz: 'Australia/Sydney' }); ok('D. a visitor in Sydney reads his own day and time', new RegExp(`${nmOf(b)} plays first, Monday at 5:00\\sAM`).test(syd), syd);
      const thu = await one(on('DAL', 'SF'), { dead: /streamers\.json/ }); ok('D. an earlier day is said without the kickoffs', thu.includes(`${nmOf(b)} plays first, on Thursday`), thu);
    }
    { // a tag set aside, and one that counts
      const S = await openD(M, rows((d, id) => (id === a ? tag(d, 'Out', true) : null))), r = await read(S); ok('D. an Out tag left over from last week: "If he plays" too', bare(line(r)) === `If he plays, ${line(r0)}` && /was Out/.test(r.li[0]), JSON.stringify(r.li)); await S.close();
      const S2 = await openD(M, rows((d, id) => (id === a ? tag(d, 'Questionable') : id === b ? tag(d, 'Out') : null))), r2 = await read(S2); ok('D. the other one is out: "If he plays" there as well', new RegExp(`^If he plays, ${nmOf(a)} over ${nmOf(b)}: \\+[\\d.]+ \\(${nmOf(b)} projects 0, Out\\)`).test(line(r2)), JSON.stringify(r2.li)); await S2.close();
    }
    { // starters who stay in: Team 1 with changes to make, then Team 2 with none. (Sunday's date on the two: an old tag counts from the day before a Thursday game)
      const out = new Set(r0.li.map(t => t.match(/^(?:If he plays, )?.+? over (.+?): \+/)).filter(Boolean).map(m => m[1])), W15 = S0.B.body[`/league/${S0.B.L}/matchups/15`], stay = mine.starters.filter(id => N[id] && !out.has(nmOf(id))).slice(0, 2), sunD = { date: '2026-12-20' };
      const S = await openD(M, rows((d, id) => (id === stay[0] ? tag({ ...d, ...sunD }, 'Questionable') : id === stay[1] ? tag({ ...d, ...sunD }, 'Out', true) : null))), r = await read(S);
      ok('D. starters already in the lineup who might not play are named, the rest as before', [0, 1].some(i => r.count === `Counting on ${nmOf(stay[i])} (${i ? 'was Out' : 'Questionable'}) and ${nmOf(stay[1 - i])} (${i ? 'Questionable' : 'was Out'}) to play.`) && same(r.li, r0.li), JSON.stringify([r.count, stay.map(nmOf), r.li])); await S.close();
      const two = W15.find(x => x.roster_id === 2), q = two.starters[0], T2 = await openD(M, rows((d, id) => (id === q ? tag(d, 'Questionable') : null)), { me: 2 }), t2 = await read(T2);
      ok('D. a lineup that is already the best: it says that, and who it counts on', new RegExp(`already the best projected lineup\\. ?Counting on ${nmOf(q)} to play \\(Questionable\\)\\.`).test(t2.lineup) && !t2.li.length, t2.lineup.slice(0, 400)); await T2.close();
      // Sunday morning, everyone on Team 2 tagged: two have played, on Thursday and Saturday, and seven haven't
      const sun = { ...M, now: '2026-12-20T15:00Z' }, B1 = buildMoment(FIX, sun), st = id => B1.statusOf(15, ownTeam[id]);
      const U = await openD(sun, rows((d, id) => (two.starters.includes(id) ? tag(d, 'Questionable') : null)), { me: 2 }), u = await read(U), pre = two.starters.filter(id => st(id) === 'pre_game' && u.count.includes(nmOf(id))), gone = two.starters.filter(id => st(id) === 'complete');
      ok(`D. Sunday morning: starters still to play are named (${pre.length}), the ones who have played (${gone.length}) aren't, and the tag they share is said once`, pre.length === 7 && gone.length === 2 && /^Counting on [^()]+ to play \(Questionable\)\.$/.test(u.count) && !gone.some(id => u.count.includes(nmOf(id))), JSON.stringify([u.count, gone.map(nmOf)])); await U.close();
    }
    // a league that starts a kicker and a D/ST. slot(B, who's in the last two slots, who else is on the roster)
    const K10 = { now: '2026-11-11T18:00Z', week: 10, type: 'regular', kdef: true }, at = (me, k, d, more = [], drop = []) => B => { rows()(B); const x = B.body[`/league/${B.L}/matchups/10`].find(z => z.roster_id === me), r = B.body[`/league/${B.L}/rosters`].find(z => z.roster_id === me), n = x.starters.length, fix = L => L.map((id, i) => (i === n - 2 ? (k === null ? id : k) : i === n - 1 ? (d === null ? id : d) : id)); x.starters = fix(x.starters); r.starters = x.starters; x.players = [...x.players.filter(id => !drop.includes(id)), ...more]; r.players = x.players; };
    const KS = await openD(K10, at(2, null, null), { me: 2 }), k0 = await read(KS), two = KS.B.body[`/league/${KS.B.L}/matchups/10`].find(x => x.roster_id === 2), [k2, d2] = two.starters.slice(-2), kn = KS.B.names[k2][0], byes = [...new Set(KS.B.sched.flatMap(g => [g.home, g.away]))].filter(t => !KS.B.sched.some(g => g.week === 10 && (g.home === t || g.away === t))); await KS.close();
    const see = async (m, e, me = 2) => { const S = await openD(m, e, { me }), r = await read(S); ok('D. slots: no page error', !S.errs.length, S.errs.join()); await S.close(); return r; };
    ok('D. a kicker and a D/ST in their slots: nothing about slots', !/slot/.test(k0.lineup.split('From this week')[0]) && /already the best projected lineup/.test(k0.lineup), k0.lineup.slice(0, 300));
    let r = await see(K10, at(2, null, '0')); ok('D. nobody in the D/ST slot: it says so and names the one on his bench, with no empty "Start"', same(r.li, [`Your D/ST slot is empty. ${d2} D/ST is on your bench.`]) && !/already the best/.test(r.lineup), JSON.stringify([r.li, r.lineup.slice(0, 200)]));
    r = await see(K10, at(2, '0', '0')); ok('D. nor a kicker: both, by name', same(r.li, [`Your kicker slot is empty. ${kn} is on your bench.`, `Your D/ST slot is empty. ${d2} D/ST is on your bench.`]), JSON.stringify(r.li));
    r = await see(K10, at(2, null, '0', [], [d2])); ok('D. he dropped it: the slot is empty, and nobody is offered', same(r.li, ['Your D/ST slot is empty.']), JSON.stringify(r.li));
    r = await see(K10, B => { at(2, '0', null)(B); const f = B.sleeperProj; B.sleeperProj = u => f(u).map(x => (String(x.player_id) === k2 ? tag(x, 'Out') : x)); }); ok('D. a kicker who is out isn\'t offered', same(r.li, ['Your kicker slot is empty.']), JSON.stringify(r.li));
    ok(`D. Week 10 has byes (${byes.join()})`, byes.length > 1); r = await see(K10, at(2, null, '0', byes.slice(0, 1), [d2])); ok('D. a D/ST on its bye isn\'t offered', same(r.li, ['Your D/ST slot is empty.']), JSON.stringify(r.li));
    r = await see(K10, at(1, null, '0'), 1); ok('D. with a change to make as well: the empty slot first, then the change', /^Your D\/ST slot is empty\./.test(r.li[0]) && /^Start /.test(r.li[1]) && r.li.length > 3, JSON.stringify(r.li));
    // Sunday evening and Monday night
    for (const [lab, now] of [['Sunday afternoon', '2026-11-15T19:30Z'], ['Monday, before the last game', '2026-11-16T18:00Z'], ['Monday night, the last game on', '2026-11-17T02:00Z']]) {
      const S = await openD({ ...K10, now }, at(2, null, '0'), { me: 2 }), x = await read(S), st = S.B.statusOf(10, d2), any = S.B.sched.some(g => g.week === 10 && g.status === 'pre_game'), e = x.li.find(t => /D\/ST slot/.test(t)) || '';
      ok(`D. ${lab} (his D/ST: ${st}, games to come: ${any}): ${any ? 'still said' : 'no longer said'}`, any ? e === `Your D/ST slot is empty.${st === 'pre_game' ? ` ${d2} D/ST is on your bench.` : ''}` : !e, JSON.stringify([x.li, x.lineup.slice(0, 200)])); await S.close();
    }
    { // an ordinary slot: filled from the bench, and with nobody left to fill it
      const cut = keep => B => { rows()(B); const x = B.body[`/league/${B.L}/matchups/15`].find(z => z.roster_id === 2), r = B.body[`/league/${B.L}/rosters`].find(z => z.roster_id === 2); x.starters = x.starters.map((id, i) => (i === 7 ? '0' : id)); r.starters = x.starters; if (!keep) { x.players = x.starters.filter(id => id !== '0'); r.players = x.players; } };
      const S = await openD(M, cut(true), { me: 2 }), x = await read(S); ok('D. an empty FLEX with someone on the bench: started, and filled', /^Start /.test(x.li[0]) && x.li.includes('1 empty starting slot filled'), JSON.stringify(x.li)); await S.close();
      const S2 = await openD(M, cut(false), { me: 2 }), y = await read(S2); ok('D. with nobody on the bench: it doesn\'t say it filled it', same(y.li, ['A starting slot is empty, and nobody on your bench can fill it.']), JSON.stringify(y.li)); await S2.close();
    }
  }
  if (PART.includes('E')) {   // (J163, Jan 1 2027) the rounds after this week's: points so far and the lineup each can field in the rounds left, 0.8 of the difference (scripts/backtests/title_now)
    const cdf = z => { const t = 1 / (1 + 0.2316419 * Math.abs(z)), p = Math.exp(-z * z / 2) / Math.sqrt(2 * Math.PI) * t * (0.31938153 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429)))); return z > 0 ? 1 - p : p; }, mean = a => a.reduce((x, y) => x + y, 0) / a.length;
    const words = S => S.page.evaluate(() => document.getElementById('playoffCard').textContent.replace(/\s+/g, ' ')), total = S => S.ev('(() => { const x = playoffNow(); return x.o ? Object.values(x.o.champ).reduce((a, b) => a + b, 0) : 0; })()');
    const S = await open(WED, null), a = await S.ev(`(() => { const x = playoffNow(), d = playoffData(), L = lgProj(), G = d.regEnd, t = titleStrength(d, G + 2, G + x.R), st = lgState(d, G), m = LGM.m;
      const pts = Object.fromEntries(owners.map(k => [k, d.weeks.slice(0, G).map(w => ptsOf((w || []).find(z => z.roster_id === T[k].rid)))]));
      const one = w => m.projectedStrength({ ...st, settings: { ...st.settings, playoffs: { ...st.settings.playoffs, startWeek: 18 } } }, { ...L, weeks: [w] });
      return { strong: x.strong, cur: x.cur, R: x.R, G, pts, w16: one(G + 2), w17: one(G + 3), mean: t.mean, sd: t.sd, rid: Object.fromEntries(owners.map(k => [k, T[k].rid])), p: owners.slice(1).map(k => x.pOf(x.cur + 1, T[owners[0]].rid, T[k].rid)), old: owners.slice(1).map(k => { const q = playoffModel(); return muCdf((q.mu[q.ix[owners[0]]] - q.mu[q.ix[k]]) / (q.sdG * Math.SQRT2)); }), ks: owners }; })()`);
    // the same numbers worked out here: a team's scores pulled to the league's by four made-up weeks, half of that distance, 0.57 of its projected lineup's, averaged over the weeks after this one
    const A = a.ks.map(k => mean(a.pts[k])), lg = mean(Object.values(a.pts).flat()), pulled = a.ks.map((k, i) => (A[i] * a.G + lg * 4) / (a.G + 4)), lm = mean(pulled), now = a.ks.map(k => (a.w16[k] + a.w17[k]) / 2), ln = mean(now), mine = a.ks.map((k, i) => lm + 0.5 * (pulled[i] - lm) + 0.57 * (now[i] - ln));
    ok('E. the eve of the playoffs: three rounds, the new strength is in', a.strong && a.cur === 1 && a.R === 3, JSON.stringify([a.strong, a.cur, a.R]));
    ok('E. a team\'s strength is its points so far and its lineups for the rounds after this one, worked out here', mine.every((v, i) => Math.abs(v - a.mean[a.ks[i]]) < 0.02) && new Set(mine.map(v => v.toFixed(1))).size > 6, JSON.stringify(mine.map((v, i) => [+v.toFixed(2), +a.mean[a.ks[i]].toFixed(2)])));
    const want = a.ks.slice(1).map((k, i) => cdf(0.8 * (mine[0] - mine[i + 1]) / (a.sd * Math.SQRT2)));
    ok('E. a later game goes by 0.8 of the difference', want.every((v, i) => Math.abs(v - a.p[i]) < 0.002) && want.some(v => Math.abs(v - 0.5) > 0.05) && a.old.some((v, i) => Math.abs(v - a.p[i]) > 0.01), JSON.stringify(want.map((v, i) => [+v.toFixed(3), +a.p[i].toFixed(3), +a.old[i].toFixed(3)])));
    ok('E. the chances add up to one title', Math.abs(await total(S) - 1) < 1e-9); const t1 = await words(S);
    ok('E. and the card says what they rest on and how they did', /later rounds use points so far and the lineup each can field in the weeks left/.test(t1) && /teams given about 44% won 43%/.test(t1) && !/can't be tested/.test(t1), t1.slice(0, 900)); await S.close();
    const D = await open(WED, null, { dead: /engines\/leagueMath\.js/ }), t2 = await words(D), o = await D.ev('(() => { const x = playoffNow(); return [x.strong, Math.round(1e6 * Object.values(x.o.champ).reduce((a, b) => a + b, 0))]; })()');
    ok('E. the engine doesn\'t come: the older strength stands in, and the words say that one', same(o, [false, 1e6]) && /Win Now lineup/.test(t2) && !/44%/.test(t2), JSON.stringify([o, t2.slice(0, 500)])); await D.close();
    const F = await open({ now: '2026-12-29T18:00Z', week: 17, type: 'regular' }, null), t3 = await words(F); ok('E. the final has no later round, and claims no more than was tested', /Championship week/.test(t3) && !/later rounds use/.test(t3) && /on the eve of the playoffs only/.test(t3), t3.slice(0, 600)); await F.close();
  }
} finally { await browser.close(); srv.close(); }
console.log(`\n${pass} passed, ${fail} failed`); process.exitCode = fail ? 1 : 0;
