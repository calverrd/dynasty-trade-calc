// The League tab's playoff odds on the formula tested for both sites (Jan 1 2027; labs J143, J148 and J149, scripts/backtests/one_odds, move_worth and fresh_leagues; NUMBERS N343, N345), on season_page.mjs's
// made-up league. From Week 4 on a team's strength is its points so far and the lineup it can field for the weeks left; before that, or when a file doesn't come, the older Win Now blend stands. What it checks:
//   A. Week 10: every team's strength is the redraft engine's own, worked out here from Sleeper's rows; the chances of the playoffs, a bye and last place are its simulator's (10,000 seasons) within the page's
//      own noise (2,000); the lineups and the draw of each team's true strength both matter; the card and Matchups (next week's games) say what the model says
//   B. Week 3: the older blend, its formula worked out again here (P6 to P10), and the trade strip's "Not tested"
//   C. files that come late: the card, Matchups and the trade strip say they're loading, then fill in by themselves, once; a file that doesn't come: the older blend, no error, nothing left loading
//   D. a trade: only its two teams move, by the points a week their best lineups gain or lose (worked out here), counted in full; picks alone move nothing; on Friday nobody gets a game that's over
//   E. other leagues: a weekly game against the median, four playoff teams, divisions (each one's best team in and seeded first), divisions with their own quotas, a fixed bracket, lowest Max PF: each on the new strengths, the chances adding up
//   F. a season that's over, and a phone: nothing breaks, nothing sticks out
// Planted faults (each on a changed copy, run by hand): see the end of the file.
// Usage: [OFFLINE=1] node tests/site/check_odds.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8847), PART=A,B,… , V=1.
import path from 'path'; import { seasonPages, KO } from './season_page.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8847), PART = (process.env.PART || '').split(',').filter(Boolean), RUN = p => !PART.length || PART.includes(p);
const { open, state, points, chances, close, LM } = await seasonPages(ROOT, { port: PORT, offline: process.env.OFFLINE === '1' });
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 420) : ''}`); return c; };
const near = (a, b, e) => Math.abs(a - b) <= e, sum = a => a.reduce((x, y) => x + y, 0), avg = a => sum(a) / a.length, top = a => Math.max(...a.map(Math.abs)), r2 = x => Math.round(100 * x) / 100;

/** What the page's model holds, by roster id. */
const model = S => S.ev(`(() => { const m = playoffModel(); if (!m) return { wait: PO_WAIT }; const s = simulatePlayoffs(), by = f => Object.fromEntries(m.keys.map((k, i) => [T[k].rid, f(k, i)]));
  return { now: s.now, mu: by((k, i) => m.mu[i]), sd: m.sd, sdW: m.sdW, sdT: m.sdT, sdG: m.sdG, left: m.left, G: m.G, pt: m.pt, byes: m.byes, po: by(k => s.res[k].raw.po), bye: by(k => s.res[k].raw.bye), last: by(k => s.res[k].raw.last), title: by(k => s.res[k].raw.title),
    blend: { wPpg: m.wPpg, ptsPerWn: m.ptsPerWn, wnMean: m.wnMean, mean: m.mean, wn: by(k => m.wn[k]) } }; })()`);
/** The League tab opened, and its odds in (or whatever it shows after ms). */
const settle = async (S, want = m => !m.wait, ms = 20000) => { await S.ev(`switchTab('league')`).catch(() => {}); let m = null; for (const t = Date.now(); Date.now() - t < ms;) { m = await model(S).catch(() => null); if (m && want(m)) break; await sleep(250); } await sleep(500); return model(S); };
const card = (S, id = 'playoffCard') => S.page.evaluate(i => { const e = document.getElementById(i); return e ? e.textContent.replace(/\s+/g, ' ') : ''; }, id);
const strip = S => S.page.evaluate(() => [...document.querySelectorAll('[data-tpfold]')].map(e => e.textContent.replace(/\s+/g, ' ')).join(' | '));
/** The engine's own answer: strengths and, over 10,000 seasons, the chances in percent. */
async function engine(S, plain) { const st = await state(S), L = await points(S), now = plain ? null : LM.projectedStrength(st, L), sc = now ? LM.withStrength(LM.teamScoring(st), now) : LM.teamScoring(st), o = LM.playoffOdds(st, { sims: 10000, strength: now }), n = st.teams.length;
  return { st, L, now, sc, po: Object.fromEntries(st.teams.map(t => [t.teamId, 100 * o.odds[t.teamId].playoff])), bye: Object.fromEntries(st.teams.map(t => [t.teamId, 100 * o.odds[t.teamId].bye])), last: Object.fromEntries(st.teams.map(t => [t.teamId, 100 * o.odds[t.teamId].at[n - 1]])) }; }
/** The rest of the season played out again here, from the engine's strengths: the chances of the playoffs, a bye and the title in percent. div: each team's division (its best team is in and seeded first), or {}. Six places,
 *  two byes, one week a round: 1 meets the winner of 4 and 5, 2 that of 3 and 6. again: the round is seeded again, so 1 meets the lower of the two. two: the final is the sum of two weeks. */
function mine(E, div, sims, far = 1, { again = false, two = false } = {}) {
  let q = 159; const rnd = () => { q = (q + 0x6D2B79F5) | 0; let x = Math.imul(q ^ (q >>> 15), 1 | q); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };   // the same luck every run
  const { st, sc } = E, T = st.teams.map(t => t.teamId), mid = avg(T.map(t => sc[t].mean)), now = st.currentWeek, left = {}, z = () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd()), c = { po: {}, bye: {}, title: {} }; for (const k of Object.keys(c)) T.forEach(t => { c[k][t] = 0; });
  st.matchups.filter(m => m.week >= now).forEach(m => { const k = `${m.week}|${m.matchupId}`; (left[k] = left[k] || []).push(m.teamId); });
  for (let i = 0; i < sims; i++) { const good = {}, w = {}, pf = {}; st.teams.forEach(t => { good[t.teamId] = mid + far * (sc[t.teamId].mean - mid) + sc[t.teamId].meanSd * z(); w[t.teamId] = t.record.wins; pf[t.teamId] = t.pf; }); const pts = t => good[t] + sc[t].sd * z(), win = (a, b) => (pts(a) > pts(b) ? a : b);
    for (const [a, b] of Object.values(left)) { const x = pts(a), y = pts(b); pf[a] += x; pf[b] += y; w[x > y ? a : b]++; }
    const table = [...T].sort((a, b) => w[b] - w[a] || pf[b] - pf[a]), seen = new Set(), lead = table.filter(t => div[t] && !seen.has(div[t]) && seen.add(div[t])), s = [...lead, ...table.filter(t => !lead.includes(t))].slice(0, 6);
    s.forEach(t => c.po[t]++); c.bye[s[0]]++; c.bye[s[1]]++; const x = win(s[3], s[4]), y = win(s[2], s[5]), low = again && s.indexOf(y) > s.indexOf(x), a = win(s[0], low ? y : x), b = win(s[1], low ? x : y); c.title[two ? (pts(a) + pts(a) > pts(b) + pts(b) ? a : b) : win(a, b)]++; }
  for (const k of Object.keys(c)) T.forEach(t => { c[k][t] *= 100 / sims; }); return c;
}
const gap = (a, b) => Object.keys(b).map(k => a[k] - b[k]);
const ids = S => S.ev(`Object.fromEntries(owners.map(k => [T[k].rid, { k, ids: T[k].ids.filter(i => P[i] && !P[i].pick && P[i].sleeperId && /^(QB|RB|WR|TE)$/.test(P[i].pos)).map(i => ({ id: i, sid: String(P[i].sleeperId) })) }]))`);

if (RUN('A') || RUN('D')) {
  const S = await open(KO.w10), m = await settle(S), E = await engine(S), R = Object.keys(E.sc);
  if (RUN('A')) {
    ok('A. Week 10: on the lineups', m.now && E.now && m.G === 9, [m.now, m.G]);
    ok("A. every team's strength is the engine's own", R.every(r => near(m.mu[r], E.sc[r].mean, 1e-9)), R.map(r => [r2(m.mu[r]), r2(E.sc[r].mean)]));
    ok("A. and so are the spreads, week to week and of a team's true strength", near(m.sdW, E.sc[R[0]].sd, 1e-9) && near(m.sdT, E.sc[R[0]].meanSd, 1e-9) && near(m.sdG, Math.hypot(m.sdW, m.sdT), 1e-9) && m.sdT > 0, [m.sdW, m.sdT]);
    for (const [what, k] of [['the playoffs', 'po'], ['a bye', 'bye'], ['last place', 'last']]) { const g = gap(m[k], E[k]); ok(`A. the chances of ${what} are its simulator's: no team over 4 points off, 1.2 on average`, top(g) < 4 && avg(g.map(Math.abs)) < 1.2, g.map(r2)); }
    { const W = mine(E, {}, 20000), g = gap(m.title, W.title); ok('A. the title chances are the ones worked out here, round by round', top(g) < 4 && avg(g.map(Math.abs)) < 1.2, g.map(r2));
      // and with the teams four times as far apart, where one playoff game's luck decides most
      const far = await S.ev(`(() => { const m = playoffModel(), a = m.mu.reduce((x, y) => x + y, 0) / m.mu.length, r = runPlayoffSim(m, m.mu.map(x => a + 4 * (x - a))); return Object.fromEntries(m.keys.map((k, i) => [T[k].rid, r.title[i]])); })()`), V = mine(E, {}, 20000, 4).title, h = gap(far, V); ok('A. and with the teams four times as far apart', top(h) < 4 && Math.max(...Object.values(V)) > 30, [h.map(r2), Math.max(...Object.values(V))]); }
    ok('A. the chances add up: six playoff places, two byes, one champion, one last', near(sum(Object.values(m.po)), 600, 1) && near(sum(Object.values(m.bye)), 200, 1) && near(sum(Object.values(m.title)), 100, 1) && near(sum(Object.values(m.last)), 100, 1));
    const P0 = await engine(S, true), g = gap(m.po, P0.po); ok('A. the lineups matter: without them a team is over 4 points away', top(g) > 4, g.map(r2));
    const flat = await S.ev(`(() => { const m = playoffModel(), r = runPlayoffSim({ ...m, sdT: 0 }, m.mu); return Object.fromEntries(m.keys.map((k, i) => [T[k].rid, r.po[i]])); })()`), ext = o => avg(Object.values(o).map(x => Math.abs(x - 50))); ok("A. so does the draw of each team's true strength: without it the odds are more extreme", ext(flat) > ext(m.po) + .3, [ext(flat), ext(m.po)]);
    const rows = await S.page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#playoffCard tbody tr')].map(t => [t.cells[0].querySelector('div').textContent.replace(/ ?YOU$/, '').trim(), t.cells[2].textContent.trim()]))), N = await S.ev(`Object.fromEntries(owners.map(k => [T[k].rid, T[k].n]))`), txt = x => `${x > 0 && Math.round(x) === 0 ? '<1' : x < 100 && Math.round(x) === 100 ? '>99' : Math.round(x)}%`, off = R.filter(r => rows[N[r]] !== txt(m.po[r])); ok('A. the card shows them', Object.keys(rows).length === 12 && !off.length, [off, rows]);
    // next week's games, before anything of them is known: the chance at season strength
    for (const w of [11, 12]) { await S.page.evaluate(w => document.querySelector(`#matchupsCard [aria-label="Next week"][data-mu-week="${w}"]`).click(), w); await sleep(900); }
    const mu = await card(S, 'matchupsCard'), st = E.st.matchups.filter(x => x.week === 12), pairs = {}; st.forEach(x => (pairs[x.matchupId] = pairs[x.matchupId] || []).push(x.teamId));
    const want = Object.values(pairs).map(([a, b]) => { const z = (E.sc[a].mean - E.sc[b].mean) / (Math.hypot(E.sc[a].sd, E.sc[a].meanSd) * Math.SQRT2); return [a, b, z]; }), cdf = z => S.ev(`muCdf(${z})`);
    const miss = []; for (const [a, b, z] of want) { const p = Math.round(100 * await cdf(Math.abs(z))); if (!mu.includes(`${p}%`)) miss.push([a, b, p]); } ok('A. Matchups, two weeks on: every game\'s chance at season strength', want.length === 6 && !miss.length, [miss, mu.slice(0, 300)]);
    ok('A. no errors', !S.errs.length, S.errs);
  }
  if (RUN('D')) await trade(S, E, 'D. Week 10', false);
  await S.ctx.close();
}

/** A trade worked out here: each team's best lineup over the weeks left with the men it gets and without those it gives, a game already over counting for nobody. */
async function trade(S, E, name, friday) {
  const T = await ids(S), had = x => (E.L.players[x.sid] || {}).had || 0, most = r => Math.max(0, ...T[r].ids.map(had)), R = Object.keys(T), [a, b] = friday ? [...R].sort((x, y) => most(y) - most(x)) : R, val = x => sum(Object.values((E.L.players[x.sid] || { weekly: {} }).weekly)), best = r => [...T[r].ids].sort((x, y) => val(y) - val(x));
  const go = (out, inn) => S.ev(`(() => { const A = ${JSON.stringify(T[a].k)}, B = ${JSON.stringify(T[b].k)}, out = new Set(${JSON.stringify(out)}), inn = new Set(${JSON.stringify(inn)}), m = playoffModel(), base = m.mu.slice(), run = runPlayoffSim; let got = null;
    runPlayoffSim = (q, mu) => { got = mu.slice(); return run(q, mu); }; let x; try { x = tradeOddsImpact([{ key: A, idsAfter: [...T[A].ids.filter(i => !out.has(i)), ...inn] }, { key: B, idsAfter: [...T[B].ids.filter(i => !inn.has(i)), ...out] }]); } finally { runPlayoffSim = run; }
    return x && { d: Object.fromEntries(m.keys.map((k, i) => [T[k].rid, got[i] - base[i]])), rows: x.rows.map(r => r.po.delta) }; })()`);
  const swap = (out, inn) => { const o = new Set(out.map(x => x.sid)), i = new Set(inn.map(x => x.sid)), teams = E.st.teams.map(t => (t.teamId === a ? { ...t, roster: [...t.roster.filter(s => !o.has(s)), ...i] } : t.teamId === b ? { ...t, roster: [...t.roster.filter(s => !i.has(s)), ...o] } : t)),
    f = { had: false }, x = LM.projectedStrength(E.st, E.L, f), y = LM.projectedStrength({ ...E.st, teams }, E.L, f); return Object.fromEntries(R.map(r => [r, y[r] - x[r]])); };
  const star = best(a)[0], bench = best(b).slice(-2), x = await go([star.id], bench.map(p => p.id)), want = swap([star], bench);
  ok(`${name}: a star for two bench men: both lineups move by the points worked out here, counted in full, and nobody else's`, x && R.every(r => near(x.d[r], r === a || r === b ? want[r] : 0, 1e-9)) && want[a] < -2 && want[b] > 1, x && [want, x.d]);
  const p = await S.ev(`(() => { const [A, B] = [${JSON.stringify(T[a].k)}, ${JSON.stringify(T[b].k)}], pa = (T[A].pk || []).map(([i]) => i)[0], x = tradeOddsImpact([{ key: A, idsAfter: T[A].ids.filter(i => i !== pa) }, { key: B, idsAfter: [...T[B].ids, pa] }]); return x && [pa, x.rows.map(r => [r.po.delta, r.title.delta])]; })()`);
  const none = await go([], []); ok(`${name}: nothing traded, nothing moves; a pick alone neither`, none && R.every(r => none.d[r] === 0) && p && p[0] && p[1].length === 2 && p[1].flat().every(d => d === 0), [none && none.d, p]);
  if (friday) { const g = [...T[a].ids].sort((x, y) => had(y) - had(x))[0]; ok(`${name}: somebody on the first team has played`, had(g) > 5, had(g));
    const x1 = await go([g.id], []), w1 = swap([g], []), L0 = E.L; E.L = { ...L0, players: { ...L0.players, [g.sid]: { ...L0.players[g.sid], weekly: { ...L0.players[g.sid].weekly, [L0.weeks[0]]: had(g) } } } }; const w2 = swap([g], []); E.L = L0;
    ok(`${name}: a man who has played counts for his weeks after this one only`, x1 && R.every(r => near(x1.d[r], w1[r], 1e-9)) && top(R.map(r => w2[r] - w1[r])) > .5, x1 && [w1, x1.d, w2]); }
  // the strip under the calculator
  await S.ev(`(switchTab('calc'), st.tA = ${JSON.stringify(T[a].k)}, st.tB = ${JSON.stringify(T[b].k)}, st.A = [{ id: ${JSON.stringify(star.id)} }], st.B = ${JSON.stringify(bench.map(p => ({ id: p.id })))}, renderCalc())`).catch(e => S.errs.push(String(e).slice(0, 200))); await sleep(600);
  const body = await strip(S); ok(`${name}: the strip under the trade says what it counts, and that it's tested`, /by the points a week their best lineups gain or lose over the regular-season weeks left/.test(body) && /1,179 finished league seasons/.test(body) && !/how far a lineup change moves them was not/.test(body), (body.match(/Both columns replay[^]{0,300}/) || ['no strip'])[0]);
  ok(`${name}: no errors`, !S.errs.length, S.errs);
}
if (RUN('D')) { const S = await open(KO.w10f); await settle(S); await trade(S, await engine(S), 'D. Friday', true); await S.ctx.close(); }

/** The older blend worked out again: points a game so far and the lineup's Win Now, P6 to P10. */
const older = (S, m) => { const { wPpg, ptsPerWn, wnMean, mean, wn } = m.blend, pf = {}; for (let w = 1; w <= m.G; w++) S.B.body[`/league/${S.B.L}/matchups/${w}`].forEach(x => { pf[x.roster_id] = (pf[x.roster_id] || 0) + x.points; });
  return wPpg === m.G / (m.G + 8) && ptsPerWn > 0 && Object.keys(m.mu).every(r => near(m.mu[r], wPpg * pf[r] / m.G + (1 - wPpg) * (mean + ptsPerWn * (wn[r] - wnMean)), 1e-6)) && m.sdT === 0 && m.sdW === m.sd && m.sdG === m.sd; };
if (RUN('B')) { const S = await open(KO.w3), m = await settle(S); ok('B. Week 3: the older blend, as it was', m.now === false && m.G === 2 && older(S, m) && near(sum(Object.values(m.po)), 600, 1), [m.now, m.G, m.blend]);
  const t = await card(S); ok('B. its card is up', /Playoff odds/.test(t) && !/Loading/.test(t), t.slice(0, 200)); await S.ev(`(switchTab('calc'), st.tA = owners[0], st.tB = owners[1], st.A = [{ id: T[owners[0]].ids.find(i => P[i] && !P[i].pick) }], st.B = [{ id: T[owners[1]].ids.find(i => P[i] && !P[i].pick) }], renderCalc())`); await sleep(500);
  const body = await strip(S); ok('B. the trade strip says a trade\'s size is untested there', /FantasyCalc redraft values/.test(body) && /how far a lineup change moves them was not/.test(body), (body.match(/Both columns replay[^]{0,300}/) || ['no strip'])[0]); ok('B. no errors', !S.errs.length, S.errs); await S.ctx.close(); }

if (RUN('C')) {
  const set = S => S.ev(`(st.tA = owners[0], st.tB = owners[1], st.A = [{ id: T[owners[0]].ids.find(i => P[i] && !P[i].pick) }], st.B = [{ id: T[owners[1]].ids.find(i => P[i] && !P[i].pick) }], renderCalc())`), all = strip;
  { const S = await open(KO.w10, { late: u => (u.includes('projections_ros') ? 7000 : 0) }); await settle(S, m => m.wait, 4000); await set(S); await S.ev('(renderPlayoffCard(), renderMatchups())'); const [t, a] = [await card(S), await all(S)];
    ok('C. the rest-of-season file seven seconds late: the card says so, the trade strip too', /Loading each team's projected lineups/.test(t) && /Loading playoff odds/.test(a), [t.slice(0, 160)]);
    await S.ev(`(window.__n = 0, (f => { renderPlayoffCard = () => { window.__n++; f(); }; })(renderPlayoffCard))`); for (let i = 0; i < 50 && /Loading each team/.test(await card(S)); i++) await sleep(300); await sleep(1500);
    const [t2, a2, mu, m, n] = [await card(S), await all(S), await card(S, 'matchupsCard'), await model(S), await S.ev('window.__n')]; ok('C. then the card, Matchups and the strip fill in by themselves', m.now && /top 6 make the playoffs/.test(t2) && !/Loading/.test(t2) && /by the points a week their best lineups/.test(a2) && !/Loading playoff odds/.test(a2) && /%/.test(mu) && !S.errs.length, [t2.slice(0, 160), mu.slice(0, 160), S.errs]);
    ok('C. without drawing the card over and over (six times at most)', n >= 1 && n <= 6, n); await S.ctx.close(); }
  for (const [name, dead] of [['the rest-of-season file', u => u.includes('projections_ros')], ['the schedule', u => /schedule\/nfl/.test(u)], ['any projections', u => /data\/proj\.json/.test(u) || /projections\/nfl/.test(u)], ['the simulator', u => u.includes('leagueMath.js')]]) {
    const S = await open(KO.w10, { dead }); const m = await settle(S); await set(S); await sleep(300); const [t, a] = [await card(S), await all(S)]; ok(`C. without ${name}: the older blend, and nothing left loading`, m.now === false && older(S, m) && /make the playoffs/.test(t) && !/Loading (each team|playoff odds)/.test(t + a) && /how far a lineup change moves them was not/.test(a) && !S.errs.length, [m, t.slice(0, 120), S.errs]); await S.ctx.close(); }
}
if (RUN('E')) {
  const divs = n => (l, B) => { l.settings.divisions = n; B.body[`/league/${B.L}/rosters`].forEach((r, i) => { r.settings.division = (i % n) + 1; }); };
  { const S = await open(KO.w10, { league: l => { l.settings.league_average_match = 1; } }), m = await settle(S), E = await engine(S), g = gap(m.po, E.po); ok('E. a weekly game against the median: the engine\'s chances again', m.now && E.st.settings.median && top(g) < 4 && avg(g.map(Math.abs)) < 1.2 && !S.errs.length, [m.now, g.map(r2), S.errs]); await S.ctx.close(); }
  { const S = await open(KO.w10, { league: l => { l.settings.league_average_match = 1; } }); await settle(S); const f = await S.ev(`(c => c && Object.fromEntries(owners.map(k => [T[k].rid, [...c[k]]])))(firstOdds())`), w = f && await chances(S, true), far = f ? Math.max(...Object.keys(w.at).flatMap(r => f[r].map((q, i) => Math.abs(q - w.at[r][i])))) : 9;
    ok('E. and the chances of every slot behind the prices of firsts count that game too', far < 1e-9, far); await S.ctx.close(); }
  { const S = await open(KO.w10, { league: l => { l.settings.playoff_teams = 4; } }), m = await settle(S), E = await engine(S), g = gap(m.po, E.po); ok('E. four playoff teams, no byes: the engine\'s chances again', m.now && m.pt === 4 && !m.byes && near(sum(Object.values(m.po)), 400, 1) && top(g) < 4 && avg(g.map(Math.abs)) < 1.2 && !S.errs.length, [m.pt, g.map(r2), S.errs]); await S.ctx.close(); }
  // more divisions than places: eight divisions, six places, the best two records in one division: the six best of the eight winners are in (right in 9 of 10 such seasons; the second record isn't)
  { const rec = r => r.settings.wins * 1e5 + r.settings.fpts, by = {}; const many = (l, B) => { l.settings.divisions = 8; B.body[`/league/${B.L}/rosters`].slice().sort((a, b) => rec(b) - rec(a)).forEach((r, i) => { r.settings.division = by[r.roster_id] = [1, 1, 2, 2, 3, 3, 4, 4, 5, 6, 7, 8][i]; }); };
    const S = await open(KO.w10, { league: many }), m = await settle(S), E = await engine(S), W = mine(E, by, 20000), plain = mine(E, {}, 20000), t = await card(S);
    for (const [what, k] of [['the playoffs', 'po'], ['the title', 'title']]) { const g = gap(m[k], W[k]); ok(`E. more divisions than places: the chances of ${what} are the ones worked out here, the best winners in`, top(g) < 4 && avg(g.map(Math.abs)) < 1.2 && top(gap(plain[k], W[k])) > (k === 'po' ? 15 : 3), [g.map(r2), gap(plain[k], W[k]).map(r2)]); }
    ok('E. and the card says that', /More divisions than places: the best of their winners are in, as Sleeper does it/.test(t) && !/Each division's winner is in/.test(t) && !S.errs.length, [t.slice(0, 300), S.errs]); await S.ctx.close(); }
  // rounds seeded again, and a final over two weeks (Fable's check 42: nothing here looked at either): worked out again here, with the teams three times as far apart so that the way the bracket is played shows
  for (const [what, set, how] of [['rounds seeded again', { playoff_seed_type: 1 }, { again: true }], ['a final over two weeks', { playoff_round_type: 1 }, { two: true }]]) {
    const S = await open(KO.w10, { league: l => { Object.assign(l.settings, set); } }), m = await settle(S), E = await engine(S), got = await S.ev(`(() => { const m = playoffModel(), a = m.mu.reduce((x, y) => x + y, 0) / m.mu.length, r = runPlayoffSim(m, m.mu.map(x => a + 3 * (x - a))); return [Object.fromEntries(m.keys.map((k, i) => [T[k].rid, r.title[i]])), [m.reseed, ...m.wpr]]; })()`).then(([t, w]) => { m.way = w; return t; }), W = mine(E, {}, 60000, 3, how).title, O = mine(E, {}, 60000, 3).title, g = gap(got, W);
    ok(`E. ${what}: the title chances are the ones worked out here`, m.now && top(g) < 3.2 && avg(g.map(Math.abs)) < .9 && m.way.join() === (how.again ? 'true,1,1,1' : 'false,1,1,2') && !S.errs.length, [m.way, g.map(r2), gap(O, W).map(r2), S.errs]); await S.ctx.close(); }
  // and on brackets with an answer on paper (P: the chance a team d points a week better wins over k weeks), the table set so that the six are in for certain
  { const S = await open(KO.w10); await settle(S); const r = await S.ev(`(() => { const m = playoffModel(), n = m.n, w0 = Float64Array.from({ length: n }, (_, i) => 1000 - 50 * i), go = (six, x) => runPlayoffSim({ ...m, w0, sdT: 0, sdW: 10, ...x }, Float64Array.from({ length: n }, (_, i) => six[i] || 60)).title, A = [140, 140, 100, 100, 100, 140], B = [110, 100, 100, 100, 100, 100], re = { reseed: true }; return { plain: go(A, {}), again: go(A, re), plainB: go(B, {}), againB: go(B, re), two: go(B, { wpr: [1, 1, 2], PW: 4, Zp: Float32Array.from({ length: 2000 * 4 * n }, (_, i) => m.Zp[i % m.Zp.length]) }) }; })()`), P = (d, k) => { let a = 0; for (let x = -6; x < 6; x += .001) a += Math.exp(-x * x / 2) / Math.sqrt(2 * Math.PI) * .001 * +(d * Math.sqrt(k) + x * 10 * Math.SQRT2 > 0); return 100 * a; };
    // the first, second and sixth seeds as good as each other, the rest far behind. Fixed: the first has a free way to the final and the other two meet. Seeded again: the first meets the sixth and the second has the free way
    ok('E. rounds seeded again: the first seed meets the lowest one left', near(r.plain[0], 50, 4) && near(r.plain[1], 25, 4) && near(r.plain[5], 25, 4) && near(r.again[0], 25, 4) && near(r.again[1], 50, 4) && near(r.again[5], 25, 4), [r.plain.slice(0, 6), r.again.slice(0, 6)]);
    const p = P(10, 1) / 100; ok('E. the first seed has two games to win, seeded again or not: it has a bye', near(r.plainB[0], 100 * p * p, 4) && near(r.againB[0], 100 * p * p, 4), [r.plainB[0], r.againB[0], 100 * p * p]);
    ok('E. a final over two weeks is the sum of both: the better team wins it more often', near(r.two[0], p * P(10, 2), 4) && r.two[0] > r.plainB[0] + 2, [r.two[0], r.plainB[0], p * P(10, 2)]); await S.ctx.close(); }
  // three divisions, one of them the four worst records: its best team is in and seeded with the other two winners (Sleeper's rule, lab J158). The chances are worked out again here, title and all (mine)
  { const rec = r => r.settings.wins * 1e5 + r.settings.fpts, by = {}; const weak = (l, B) => { l.settings.divisions = 3; B.body[`/league/${B.L}/rosters`].slice().sort((a, b) => rec(b) - rec(a)).forEach((r, i) => { r.settings.division = by[r.roster_id] = i >= 8 ? 3 : (i % 2) + 1; }); };
    const S = await open(KO.w10, { league: weak }), m = await settle(S), E = await engine(S), W = mine(E, by, 20000), plain = mine(E, {}, 20000);
    for (const [what, k] of [['the playoffs', 'po'], ['a bye', 'bye'], ['the title', 'title']]) { const g = gap(m[k], W[k]); ok(`E. a weak division: the chances of ${what} are the ones worked out here, each division's best in and seeded first`, top(g) < 4 && avg(g.map(Math.abs)) < 1.2, g.map(r2)); }
    const d3 = Object.keys(by).filter(r => by[r] === 3), at = o => sum(d3.map(r => o[r])); ok('E. and that rule matters: the weak division has a place for certain, over 30 points more than by the overall table', at(m.po) > 99.9 && at(m.po) - at(plain.po) > 30, [at(m.po), at(plain.po)]);
    const t = await card(S), first = await S.ev(`(() => { const m = playoffModel(), r = poRankOf(m); return owners.map(k => T[k].rid).sort((a, b) => r(a) - r(b)); })()`), R = S.B.body[`/league/${S.B.L}/rosters`].slice().sort((a, b) => rec(b) - rec(a)).map(r => r.roster_id);
    ok('E. the card says so, and the seeds are in that order today', /Each division's winner is in and seeded first, as Sleeper does it/.test(t) && first.map(Number).join() === [R[0], R[1], R[8], ...R.filter((_, i) => ![0, 1, 8].includes(i))].join() && !S.errs.length, [first, R, t.slice(0, 300), S.errs]); await S.ctx.close(); }
  { const S = await open(KO.w10, { league: divs(2) }), m = await settle(S), E = await engine(S); ok('E. divisions: the same strengths, six places', m.now && gap(m.mu, Object.fromEntries(Object.entries(E.sc).map(([k, v]) => [k, v.mean]))).every(x => near(x, 0, 1e-9)) && near(sum(Object.values(m.po)), 600, 1) && !S.errs.length, [m.now, S.errs]);
    for (const [name, rules, places] of [['quotas by division', '{ quota: [[1, 4, "East"], [2, 2, "West"]] }', [4, 2]], ['a fixed bracket', '{ bracket: [[1, 1], [2, 2], [2, 1], [1, 2]], text: "top 2 of each division" }', [2, 2]]]) {
      await S.ev(`(LEAGUE_RULES[activeLeague.id] = ${rules}, renderPlayoffCard())`); const q = await model(S), of = d => sum(E.st.teams.filter((t, i) => S.B.body[`/league/${S.B.L}/rosters`].find(r => String(r.roster_id) === t.teamId).settings.division === d).map(t => q.po[t.teamId]));
      ok(`E. ${name}: on the new strengths, ${places.join(' and ')} places`, q.now && near(of(1), 100 * places[0], 1) && near(of(2), 100 * places[1], 1) && near(sum(Object.values(q.title)), 100, 1) && !S.errs.length, [q.now, of(1), of(2), S.errs]); }
    await S.ctx.close(); }
  { const S = await open(KO.w10, { set: { draftOrder: 'maxpf' } }), m = await settle(S), E = await engine(S), g = gap(m.po, E.po); ok('E. a league that drafts by lowest Max PF: the odds are the engine\'s too', m.now && top(g) < 4 && !S.errs.length, [m.now, g.map(r2), S.errs]); await S.ctx.close(); }
}
if (RUN('F')) {
  { const S = await open({ now: '2027-01-14T18:00:00Z', week: 18, type: 'post' }); await settle(S); const t = await card(S); ok("F. a season that's over: no odds left, no errors", !/Loading/.test(t) && !S.errs.length, [t.slice(0, 200), S.errs]); await S.ctx.close(); }
  { const S = await open(KO.w15), m = await settle(S); const t = await card(S); ok('F. the week after the regular season: the bracket, not a simulation of it', !/Loading/.test(t) && !S.errs.length, [m, t.slice(0, 200), S.errs]); await S.ctx.close(); }
  { const S = await open(KO.w10, { width: 390 }), m = await settle(S), w = await S.page.evaluate(() => [document.documentElement.scrollWidth, innerWidth, document.getElementById('playoffCard').getBoundingClientRect().right]); ok('F. a phone: the card fits', m.now && w[0] <= w[1] && w[2] <= w[1] && !S.errs.length, [w, S.errs]); await S.ctx.close(); }
}
// Planted in the page, one at a time, and caught here (Jan 1 2027): this week left out of the week the engine counts from; no draw for how good a team really is; one game's spread without that draw; the older strengths
// under the new spread; a trade counted by half; a man who has played still counted this week; the man who leaves kept on the roster; the man who comes never counted; the lineups used from Week 3 on; a file still loading
// read as not there; a file that failed read as still loading; the median game left out of the finishes; the card not drawn again once the file is in.
// Later the same day, caught too: the playoff games 1.5 times as wild as the others (Fable's find: it got past the first version); division winners not in by right, or in but not seeded first, or not in the seeds shown today.
console.log(`\n${pass} passed, ${fail} failed`); await close(); process.exit(fail ? 1 : 0);
