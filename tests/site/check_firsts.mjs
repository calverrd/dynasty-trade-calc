// Next year's firsts priced by their chances (Jan 1 2027, owner: yes; lab J152, scripts/backtests/first_chance; NUMBERS N339, N343). The made-up league (moments.mjs) at several moments of a season, no
// network. What it checks:
//   A. Week 10, a league that drafts by the standings: KTC's half of every first is the sum over the slots of its team's chance there x what that slot brings at the end, the chances worked out here by
//      the redraft simulator from Sleeper's own rows (not the page's state); every team's chances add up to 1, and every slot's; FantasyCalc's half, the seconds and next years' firsts stay as they were
//   B. Week 3: the same without lineups (they come in from Week 4 on, as tested)
//   C. Friday of Week 10: a man whose game is over still counts in how strong his team is
//   D. leagues it wasn't tested for (under 10 teams, a lottery, a toilet bowl), a season that's over, a league still to draft, no league: the slot's own price and no word of chances; a league with
//      divisions: the chances of the slots, each division's best team picking with the playoff teams (Fable's check 42), and the Draft Board's order the same; lowest Max PF (lab J162), with divisions or not: the slots by every team's Max PF at the end, worked out here,
//      the playoff card's "Lowest Max PF" in step with the pick, no chances while Sleeper sends no Max PF
//   E. the regular season over: the order stands, the 1.01 at its own price; the tests of A use these as the prices at the end
//   F. the rest-of-season file, the schedule, the projections or the simulator missing: today's slot price, no error, nothing stuck; when a file comes late the price follows by itself
//   G. the words: beside the pick in the calculator, in its tooltip, on the pick's card; the Draft Board keeps each slot's own price; a second Sync changes nothing
// Planted faults (each on a changed copy, run by hand): see the list at the end of the file.
// Usage: [OFFLINE=1] node tests/site/check_firsts.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8846), PART=A,B,… (M: D's cases on lowest Max PF), V=1.
import path from 'path'; import { seasonPages, KO } from './season_page.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8846), OFF = process.env.OFFLINE === '1', PART = (process.env.PART || '').split(',').filter(Boolean), RUN = p => !PART.length || PART.includes(p);
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 420) : ''}`); return c; };
const { open, state, chances, close, J } = await seasonPages(ROOT, { port: PORT, offline: OFF });
const near = (a, b, e = 1) => Math.abs(a - b) <= e, sum = a => a.reduce((x, y) => x + y, 0);

// ---- E first: what each slot brings once the order stands
let END = null, LINE = null;
{ const S = await open(KO.w15), f = await S.firsts(); END = f.map(p => p.k); const E = J('ktc.json').players.find(p => p.playerName === '2027 Early 1st');
  if (RUN('E')) { ok('E. the regular season over: no chances, the order stands', f.every(p => !p.ch) && !S.errs.length, [f.map(p => p.ch), S.errs]);
    ok('E. the 1.01 is at its own price, 1.30 x the Early 1st; the slots go down', E && near(f[0].k, 1.3 * E.superflexValues.value, 2) && f.every((p, i) => !i || p.k <= f[i - 1].k), [f.map(p => p.k), E && E.superflexValues.value]); }
  await S.ctx.close(); }
{ const S = await open(KO.w10, { set: { draftLottery: true } }); await sleep(2500); const f = await S.firsts(); LINE = f.map(p => p.k);
  if (RUN('D')) { ok('D. a lottery: the slot\'s own price, no chances, and the 1.01 on the line', f.every(p => !p.ch) && LINE[0] < END[0] && LINE.slice(1).every((v, i) => near(v, END[i + 1])) && !S.errs.length, [LINE, END, S.errs]); const t = await S.page.evaluate(() => document.body.innerText); ok('D. and no word of chances', !/by its chances/.test(t)); }
  await S.ctx.close(); }
ok('the 1.01 and the 1.12 are worth different things (or nothing here would show)', END[0] > 1.5 * END[11], END);

const A = async (name, when, lineups, o, draft) => {
  const S = await open(when, o), f = await S.wait(), want = await chances(S, lineups, draft && await draft(S)); let off = f.map(p => p.ch && Math.max(...p.ch.map((q, i) => Math.abs(q - want.at[p.rid][i]))));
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
  // the same league without the chances (a lottery's price of every other pick and player): nothing else moves
  const M = await open(KO.w10, { set: { draftLottery: true } }); await sleep(2000); const all = S => S.ev(`Object.fromEntries(Object.values(P).filter(p => p.pick && !(p.ch || p.line)).map(p => [p.id, [p.k, p.f]]))`), [a, b] = [await all(x.S), await all(M)], fc = await M.firsts();
  ok(`A. the other picks are as they were (${Object.keys(a).length})`, Object.keys(a).length > 30 && JSON.stringify(a) === JSON.stringify(b)); ok("A. FantasyCalc's half of a first goes by today's slot, as before", x.f.every((p, i) => p.f === fc[i].f) && x.f.some(p => p.f > 0), [x.f.map(p => p.f), fc.map(p => p.f)]);
  const plain = await chances(x.S, false); const far = Math.max(...x.f.flatMap(p => (p.ch || []).map((q, i) => Math.abs(q - plain.at[p.rid][i])))); ok('A. the lineups matter: without them some chance is over two points off', far > .02, far); await M.ctx.close(); }
if (RUN('B')) { const x = await A('B. Week 3', KO.w3, false); await x.S.ctx.close(); }
if (RUN('C')) { const x = await A('C. Friday of Week 10', KO.w10f, true), P0 = x.S.D.players, had = Object.entries(P0).filter(([, p]) => p.had > 0), a = W10.S.D || (await chances(W10.S, true), W10.S.D);
  ok(`C. ${had.length} men have played, and count at their usual number: the one of the weeks after`, had.length > 10 && had.filter(([, p]) => { const l = Object.values(p.weekly).filter(v => v > 0); return !l.length || near(p.had, Math.max(...l), .01); }).length === had.length && had.every(([, p]) => Object.values(p.weekly)[0] === 0) && Object.values(a.players).every(p => !p.had), [had.filter(([, p]) => { const l = Object.values(p.weekly).filter(v => v > 0); return l.length && !near(p.had, Math.max(...l), .01); }).slice(0, 4), Object.values(a.players).filter(p => p.had).length]); await x.S.ctx.close(); }
if (RUN('D') || RUN('M')) {
  // three divisions, one of them the four worst records: its best team is in the playoffs all the same
  const rec = r => r.settings.wins * 1e5 + r.settings.fpts, split = (l, B) => { l.settings.divisions = 3; const R = B.body[`/league/${B.L}/rosters`].slice().sort((a, b) => rec(b) - rec(a)); R.forEach((r, i) => { r.settings.division = i >= 8 ? 3 : (i % 2) + 1; }); };
  // the draft a final table leads to there: the places are six, the best of each division has one, the next three records have the others (worked out here, not read from the page)
  const inn = (t, D, n = 6) => { const won = [1, 2, 3].map(d => t.find(r => D[r] === d)); return new Set([...won, ...t.filter(r => !won.includes(r)).slice(0, n - 3)]); }, divOf = S => Object.fromEntries(S.B.body[`/league/${S.B.L}/rosters`].map(r => [r.roster_id, r.settings.division])), last = (t, f) => [...t.filter(r => !f.has(r)).reverse(), ...t.filter(r => f.has(r)).reverse()];
  if (RUN('D')) { const x = await A('D. divisions', KO.w10, true, { league: split }, S => { const D = divOf(S); return t => last(t, inn(t, D)); }), R = x.S.B.body[`/league/${x.S.B.L}/rosters`].slice().sort((a, b) => rec(b) - rec(a)).map(r => r.roster_id), w = R[8], lo = [8, 9, 10, 11].map(i => R[i]), head = (o, n) => sum(lo.map(r => sum(o[r].slice(0, n))));
    ok('D. and that rule matters: by the table the weak division has the 1.01 to 1.04 far more often than it can', near(sum(R.map(r => x.want.at[r][11])), 1, 1e-9) && head(x.want.at, 6) < 3.001 && head(Object.fromEntries(R.map(r => [r, [...x.want.place[r]].reverse()])), 6) > 3.5, [head(x.want.at, 6), w]);
    ok('D. the order on the Draft Board: the weak division\'s best picks with the playoff teams', x.f.map(p => p.rid).join() === last(R, inn(R, divOf(x.S))).join() && x.f.findIndex(p => p.rid === w) === 6, [x.f.map(p => p.rid), R]); await x.S.ctx.close(); }
  // the playoffs are on: the order stands, and the bracket's own teams pick last, whoever the rule would have put in
  if (RUN('D')) for (const [what, set] of [['the standings', {}], ['lowest Max PF', { draftOrder: 'maxpf' }]]) { const S = await open(KO.w15, { league: split, set }); await sleep(1500); const f = await S.firsts(), B = S.B.body, wb = new Set(B[`/league/${S.B.L}/winners_bracket`].flatMap(m => [m.t1, m.t2]).filter(Number.isInteger));
    ok(`D. divisions, the playoffs on, ${what}: no chances, the 1.01 at its own price, the bracket's teams last`, f.every(p => p && !p.ch) && wb.size === 6 && f.slice(6).every(p => wb.has(p.rid)) && near(f[0].k, END[0], 2) && !S.errs.length, [f.map(p => p.rid), [...wb], f[0].k, S.errs]); await S.ctx.close(); }
  // lowest Max PF: the weak teams' Max PF lies close together here and their points far apart, so what a team leaves on the bench decides (in the made-up league it's the same share for all, and its last team is far behind). The teams out of the playoffs pick by their Max PF at the end: so far, and the points the played-out season gives them, and their
  // bench points a week for the weeks left: the league's average and k / (k + 10) of their own distance from it. Written out here, not read from the page
  const WEEKS = r => r.settings.wins + r.settings.losses + r.settings.ties, uneven = (l, B) => B.body[`/league/${B.L}/rosters`].forEach((r, i) => { r.settings.ppts = Math.floor(Math.max(r.settings.fpts * 1.04, WEEKS(r) * 116 + ((i * 5) % 7) * 6)); }), both = (l, B) => { split(l, B); uneven(l, B); const R = B.body[`/league/${B.L}/rosters`].slice().sort((a, b) => rec(b) - rec(a)); R[8].settings.ppts = WEEKS(R[8]) * 116 - 15; };   // the weak division's best, in the playoffs, has the lowest Max PF
  const byMax = (fold, GAP = 10) => async S => { const R = S.B.body[`/league/${S.B.L}/rosters`], D = divOf(S), lg = S.B.body[`/league/${S.B.L}`], st = await state(S), k = st.currentWeek - 1, left = lg.settings.playoff_week_start - 1 - k, by = f => Object.fromEntries(R.map(r => [r.roster_id, f(r.settings)])), mx = by(s => s.ppts + s.ppts_decimal / 100), pf = by(s => s.fpts + s.fpts_decimal / 100), ids = R.map(r => r.roster_id);
    const gap = Object.fromEntries(ids.map(t => [t, (mx[t] - pf[t]) / k])), mid = sum(ids.map(t => gap[t])) / ids.length; S.left = left;
    return (t, end) => { const f = fold ? inn(t, D) : new Set(t.slice(0, 6)), m = r => mx[r] + end[r].pf - pf[r] + left * (mid + k / (k + GAP) * (gap[r] - mid)); return [...t.filter(r => !f.has(r)).reverse().sort((x, y) => m(x) - m(y)), ...t.filter(r => f.has(r)).reverse()]; }; };
  const cardOf = S => S.ev('Object.fromEntries(owners.map((k, i) => [T[k].rid, playoffModel().base.last[i] / 100]))');
  const MX = { set: { draftOrder: 'maxpf' } }, far = (f, at) => Math.max(...f.flatMap(p => p.ch.map((q, i) => Math.abs(q - at[p.rid][i]))));
  if (RUN('M')) { const x = await A('D. lowest Max PF', KO.w10, true, { ...MX, league: uneven }, byMax(false)), R = x.S.B.body[`/league/${x.S.B.L}/rosters`], best = R.slice().sort((a, b) => rec(b) - rec(a)).map(r => r.roster_id), mx = Object.fromEntries(R.map(r => [r.roster_id, r.settings.ppts]));
    ok('D. lowest Max PF: today\'s order is the page\'s, the teams out of it by Max PF', x.f.map(p => p.rid).join() === [...best.slice(6).reverse().sort((a, b) => mx[a] - mx[b]), ...best.slice(0, 6).reverse()].join(), x.f.map(p => p.rid));
    const table = await chances(x.S, true), flat = await chances(x.S, true, await byMax(false, 1e9)(x.S)); ok('D. lowest Max PF: not the chances by the standings, and a team\'s own bench points matter', far(x.f, table.at) > .1 && far(x.f, flat.at) > .01, [far(x.f, table.at), far(x.f, flat.at), x.S.left]);
    const card = await cardOf(x.S); ok('D. lowest Max PF: the playoff card\'s chance of the 1.01 is the pick\'s, two simulations of 2,000 apart', x.f.every(p => near(card[p.rid], p.ch[0], .05)) && near(sum(Object.values(card)), 1, .01), x.f.map(p => [p.rid, card[p.rid], p.ch[0]])); await x.S.ctx.close(); }
  if (RUN('M')) { const x = await A('D. lowest Max PF with divisions', KO.w10, true, { ...MX, league: both }, byMax(true)), R = x.S.B.body[`/league/${x.S.B.L}/rosters`].slice().sort((a, b) => rec(b) - rec(a)).map(r => r.roster_id);
    ok('D. lowest Max PF with divisions: the weak division\'s best picks with the playoff teams, the sixth best record with the others', x.f.slice(6).map(p => p.rid).join() === [R[8], R[4], R[3], R[2], R[1], R[0]].join(), [x.f.map(p => p.rid), R]);
    const card = await cardOf(x.S); ok('D. lowest Max PF with divisions: the card\'s chance of the 1.01 is the pick\'s there too', x.f.every(p => near(card[p.rid], p.ch[0], .05)) && near(sum(Object.values(card)), 1, .01), x.f.map(p => [p.rid, card[p.rid], p.ch[0]])); await x.S.ctx.close(); }
  if (RUN('M')) { const x = await A('D. lowest Max PF, Week 3', KO.w3, false, { ...MX, league: uneven }, byMax(false)); await x.S.ctx.close(); }
  if (RUN('M')) { const S = await open(KO.w10, { ...MX, league: (l, B) => { uneven(l, B); B.body[`/league/${B.L}/rosters`][4].settings.ppts = 0; } }); await sleep(2500); const f = await S.firsts(); ok('D. lowest Max PF, a team without one: the slot\'s price, no chances', f.every((p, i) => p && !p.ch && p.k === LINE[i]) && !S.errs.length, [f.map(p => p && p.k), S.errs]);
    const at = m => S.ev(m), hid = await at('playoffModel().hideLast'); await at(`switchTab('league')`).catch(() => {}); await sleep(700); ok('D. lowest Max PF, a team without one: the playoff card has no chance of the 1.01 either', hid === true && !/Lowest Max PF/i.test(await S.page.evaluate(() => document.body.innerText)), hid); { const c = await S.page.evaluate(() => document.getElementById('playoffCard').textContent); ok('D. and says why, without talk of a Toilet Bowl it has no rule for', /Sleeper has no Max PF for some teams yet/.test(c) && !/Toilet Bowl/.test(c), c.slice(0, 200)); }
    await S.ctx.close(); }
  // the lottery switch on too: Max PF goes before it, as in the order itself
  if (RUN('M')) { const x = await A('D. lowest Max PF with the lottery switch on', KO.w10, true, { set: { draftOrder: 'maxpf', draftLottery: true }, league: uneven }, byMax(false)); await x.S.ctx.close(); }
  // rules of its own: the page's order follows those, and no test graded them
  if (RUN('M')) { const S = await open(KO.w10, { ...MX, league: uneven }), f0 = await S.wait(); await S.ev(`(LEAGUE_RULES[activeLeague.id] = { draft: 'toiletbowl' }, syncAll())`).catch(() => {}); await S.wait(false); await sleep(1500); const f = await S.firsts();
    ok('D. lowest Max PF and rules of its own: the chances go with the next Sync', f0.every(p => p && p.ch) && f.every(p => p && !p.ch) && !S.errs.length, [f0.map(p => p && !!p.ch), f.map(p => p && !!p.ch), S.errs]); await S.ctx.close(); }
  // Tuesday: the records hold the week, Sleeper's week number hasn't moved on. Played, not still to come; with the records a week behind it is still on
  if (RUN('D')) { const S = await open(KO.w10); await S.wait(); const w = await S.ev(`(() => { const d = playoffData(), s = d.state, was = s.week, G = poWeeksIn(d), rec = owners.map(k => T[k].r); s.week = G; const tue = poWeeksIn(d), m = playoffModel(), left = m && m.left, games = m && m.w0.length; owners.forEach((k, i) => { const [a, b, c] = rec[i].split('-').map(Number); T[k].r = a ? [a - 1, b, c || 0].join('-') : [a, b - 1, c || 0].join('-'); }); const mon = poWeeksIn(d); owners.forEach((k, i) => { T[k].r = rec[i]; }); s.week = was; return { G, tue, mon, left, end: d.regEnd }; })()`);
    ok('D. on Tuesday a week in the records is over, and its games are not played again', w.G > 3 && w.tue === w.G && w.mon === w.G - 1 && w.left === w.end - w.G, w); await S.ctx.close(); }
  // divisions turned off, the old numbers still on the rosters (Sleeper keeps them): the table alone decides
  if (RUN('D')) { const x = await A('D. divisions turned off', KO.w10, true, { league: (l, B) => { split(l, B); l.settings.divisions = 0; } }), R = x.S.B.body[`/league/${x.S.B.L}/rosters`], best = R.slice().sort((a, b) => rec(b) - rec(a)).map(r => r.roster_id);
    ok('D. divisions turned off: the order is the table\'s, and the playoff card names no divisions', R.every(r => r.settings.division) && x.f.map(p => p.rid).join() === [...best].reverse().join() && await x.S.ev('owners.every(k => !T[k].div) && !playoffModel().divLead'), x.f.map(p => p.rid)); await x.S.ctx.close(); }
  if (RUN('D')) for (const [name, o] of [['a lottery', { set: { draftLottery: true } }]]) {
    const S = await open(KO.w10, o); await sleep(2500); const f = await S.firsts(); ok(`D. ${name}: no chances, nothing new`, f.every(p => p && !p.ch) && !/by its chances/.test(await S.page.evaluate(() => document.body.innerText)) && !S.errs.length, [f.map(p => p && p.k), S.errs]); await S.ctx.close(); }
  if (RUN('D')) { const S = await open(KO.w10); await S.wait(); const at = n => S.ev(`(() => { const o = owners.slice(); while (owners.length < ${n}) owners.push(o[owners.length % 12]); owners.splice(${n}); let r; try { r = !!firstOdds(); } catch (e) { r = 'threw'; } owners.splice(0, owners.length, ...o); return r; })()`);
    const r = []; for (const n of [8, 9, 10, 12, 14, 15, 24, 32, 33]) r.push(await at(n)); ok('D. 10 to 32 teams, as tested: none at 8, 9 or 33', JSON.stringify(r) === JSON.stringify([false, false, true, true, true, true, true, true, false]), r); await S.ctx.close(); }
  if (RUN('D')) { const S = await open(KO.w10), f0 = await S.wait(); await S.ev(`(LEAGUE_RULES[activeLeague.id] = { draft: 'toiletbowl' }, syncAll())`).catch(() => {}); const f = await S.wait(false); await sleep(1500); const g = await S.firsts();
    ok('D. a toilet bowl for the first picks: the chances go with the next Sync, the slot\'s price is back', f0.every(p => p && p.ch) && [f, g].every(x => x.every((p, i) => p && !p.ch && p.k === LINE[i])) && !S.errs.length, [f0.map(p => p && !!p.ch), g.map(p => p && p.k), LINE, S.errs]); await S.ctx.close(); }
  if (RUN('D')) { const S = await open({ now: '2027-01-14T18:00:00Z', week: 18, type: 'post' }); await sleep(2000); const f = await S.firsts(); ok("D. a season that's over: the real order's prices", f.every(p => p && !p.ch) && near(f[0].k, END[0], 2) && !S.errs.length, [f.map(p => p && p.k), S.errs]); await S.ctx.close(); }
}
if (RUN('F')) {
  for (const [name, dead] of [['the rest-of-season file', u => u.includes('projections_ros')], ['the schedule', u => /schedule\/nfl/.test(u)], ['any projections', u => /data\/proj\.json/.test(u) || /projections\/nfl/.test(u)], ['the simulator', u => u.includes('leagueMath.js')]]) {
    const S = await open(KO.w10, { dead }); await sleep(3500); const f = await S.firsts(); ok(`F. without ${name}: the slot's price, no errors`, f.every((p, i) => p && !p.ch && p.k === LINE[i]) && !S.errs.length, [f.map(p => p && p.k), S.errs]); await S.ctx.close(); }
  const S = await open(KO.w10, { late: u => (u.includes('projections_ros') ? 6000 : 0) }), f0 = await S.firsts(), f = await S.wait(); ok('F. the rest-of-season file six seconds late: first the slot\'s price, then the chances, by itself', f0.every((p, i) => !p.ch && p.k === LINE[i]) && f.every(p => p.ch) && f.some((p, i) => p.v !== f0[i].v) && !S.errs.length, [f0.map(p => p.k), f.map(p => p.k), S.errs]); await S.ctx.close();
}
if (RUN('G')) { const { S, f } = W10, { page, ev } = S, id = f[1].id, pct = x => (x > 0 && x < .005 ? '<1' : x < 1 && x >= .995 ? '>99' : Math.round(100 * x)) + '%';
  await ev(`openPlayerModal(${JSON.stringify(id)})`).catch(() => {}); await sleep(600);
  const card = await page.evaluate(() => (document.body.innerText.match(/Projected [^\n]*price by its chances[^\n]*/) || [''])[0]), top3 = pct(f[1].ch[0] + f[1].ch[1] + f[1].ch[2]);
  ok('G. the pick\'s card says it, with the chance of the 1.01 and of the top three', card.includes(`KTC's price by its chances: 1.01 ${pct(f[1].ch[0])}, top 3 ${top3}`), card.slice(0, 300));
  const t = await ev(`chanceText(P[${JSON.stringify(id)}])`); ok('G. the tooltip: every slot this team can land on, and which half it is', t.includes(`1.01 ${pct(f[1].ch[0])}`) && t.includes(`top 3 ${top3}`) && t.includes(`1.10 to 1.12 ${pct(f[1].ch[9] + f[1].ch[10] + f[1].ch[11])}`) && /KTC's half/.test(t) && !/undefined|NaN/.test(t), t);
  const body = await page.evaluate(() => document.body.innerText); ok("G. and the card doesn't call KTC's half published", /KTC's by its chances/i.test(body) && body.includes('Worth what it would bring at every slot'), (body.match(/KTC \/ FantasyCalc[^]{0,160}/) || [''])[0]);
  await page.keyboard.press('Escape'); const before = JSON.stringify(f.map(p => [p.k, p.v])); await ev(`typeof syncAll === 'function' ? syncAll() : null`).catch(() => {}); let jump = 0; for (let i = 0; i < 14; i++) { await sleep(250); const g = await S.firsts().catch(() => null); if (g && g.every(Boolean) && JSON.stringify(g.map(p => [p.k, p.v])) !== before) jump++; }
  ok('G. a second Sync: the same prices, and never another in between', jump === 0 && !S.errs.length, [jump, S.errs]);
  await ev(`switchTab('draft')`).catch(() => {}); await sleep(800); ok('G. no errors on the Draft tab', !S.errs.length, S.errs);
}
if (W10) await W10.S.ctx.close();
console.log(`\n${pass} passed, ${fail} failed`); await close(); process.exit(fail ? 1 : 0);

// Planted faults (Jan 1 2027), each in a copy of index.html, all caught: lineups never in, or from Week 1; the best team at the 1.01; the slots at today's price; this week counted as played; a lottery
// or a toilet bowl let in; a man who has played counting for nothing; the 1.01 at the line once the order stands; the price not following when the simulator comes late; the card calling KTC's half published.
// (J162) and ten on lowest Max PF, all caught: a team's own bench points at the league's average, in full, or for one week only; the played-out points left out; the highest first; playoff teams by Max PF too; no chances at all; a missing
// Max PF read as none; the playoff card without bench points, or with the points counted twice.
// (Fable's check 43) three that got past all of this, caught now: the card's lowest Max PF taken from the table's cut in a league with divisions; Max PF with rules of its own let in; the lottery switch stopping it. And the card with a chance
// while a team has no Max PF; old division numbers counted in a league that turned its divisions off.
