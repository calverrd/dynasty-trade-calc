// The draft guide's My picks and its printed sheet, offline: node tests/engines/check_plan.mjs
import fs from 'node:fs';
import { myPicks, sheet, PLAN, SHEET } from '../../assets/js/engines/plan.js';
import { race, waitCost } from '../../assets/js/engines/availability.js';
import { pickNoAt } from '../../assets/js/engines/draft.js';
import { rankBoard, draftLists, tiers, QB_TE, DART_FROM_ROUND } from '../../assets/js/engines/preseason.js';
import { DEFAULT_SETTINGS } from '../../assets/js/engines/vorp.js';

let pass = 0; const fails = [];
const ok = (c, name, extra = '') => { if (c) pass++; else fails.push(`${name}${extra ? ` (${extra})` : ''}`); };
const read = p => JSON.parse(fs.readFileSync(new URL(`../../${p}`, import.meta.url), 'utf8'));
const M = read('data/preseason_model.json'), C = M.curves['2026'], B = read('data/preseason/2026.json').players;
const world = (N, players = B) => { const set = { ...DEFAULT_SETTINGS, numTeams: N }, ranked = rankBoard(players, C, set); return { N, ranked, lists: draftLists(ranked, N), set }; };
const plan = (w, spot, more = {}) => myPicks(w.ranked, w.lists, { spot, numTeams: w.N, rounds: 14, ...more }), W = world(12), ids = a => a.map(q => q.r.id).join();
const every = f => [8, 10, 12, 14].flatMap(N => { const w = N === 12 ? W : world(N); return Array.from({ length: N }, (_, i) => i + 1).flatMap(s => plan(w, s).map(p => f(p, w, s))); });

// ---------- the picks ----------
ok(every((p, w, s) => p.no === pickNoAt(p.round, s, w.N) && (p.round === 14 ? p.next === null : p.next === pickNoAt(p.round + 1, s, w.N))).every(Boolean), 'every spot in leagues of 8 to 14: its own picks, and none after the last round');
ok(plan(W, 5).map(p => p.no).join() === '5,20,29,44,53,68,77,92,101,116,125,140,149,164', "spot 5 of 12, counted by hand");
ok(plan(W, 5, { order: 'linear' }).slice(0, 3).map(p => p.no).join() === '5,17,29' && plan(W, 5, { reversalRound: 3 }).slice(0, 4).map(p => p.no).join() === '5,20,32,41', 'a linear draft, and one that turns round again in round 3');
ok([0, 13, undefined, null, '5', 2.5, NaN].every(s => !plan(W, s).length) && plan(W, 5).length === 14, 'no such spot, or one that is not a whole number: nothing, not a wrong plan');
ok(DART_FROM_ROUND === 11 && every(p => p.late === (p.round >= 11)).every(Boolean), 'the late rounds are 11 and on, to the round');

// ---------- the chances are the race's ----------
{ const R = race(W.ranked.map(r => ({ id: r.id, price: r.price, gone: false })), 0), p = plan(W, 5)[2], A = R(p.no - 1), Z = R(p.next - 1);
  ok(p.there.length === 5 && p.there.every(q => q.now === A.get(q.r.id) && q.then === Z.get(q.r.id)), 'the two chances are availability.js\'s, after the picks made before each'); }
ok(every(p => [...p.there, ...p.slip, ...p.wait, ...p.leave].every(q => q.now >= 0 && q.now <= 1 && (p.next === null ? q.then === null : q.then <= q.now + 1e-9))).every(Boolean), 'nobody is likelier to be there later than now');

// ---------- who gets a line ----------
ok(every((p, w) => p.there.every(q => q.now >= PLAN.there && w.lists.get(q.r.id) !== 'avoid')).every(Boolean), 'there: at least an even chance, and never an avoid');
ok(every((p, w) => p.late || p.turn || p.there.length <= PLAN.least || p.there.every(q => p.next === null || q.then < PLAN.waits)).every(Boolean), 'there: nobody who can wait, unless fewer than three would be left');
ok(every((p, w) => p.late || p.there.every(q => q.r.adjAdp <= p.no + w.N)).every(Boolean), 'there: nobody more than a round before our own price');
ok(every((p, w) => p.there.length <= PLAN.rows && QB_TE.every(pos => p.there.filter(q => q.r.pos === pos && w.lists.get(q.r.id) !== 'target').length <= PLAN.perPos)).every(Boolean), 'there: five names, two a position but for targets');
// each line written out again from its rule, so a line that leaves somebody out fails too, not only one that lets somebody in
const target = (w, q) => w.lists.get(q.r.id) === 'target', chances = (w, p) => { const R = race(w.ranked.map(r => ({ id: r.id, price: r.price, gone: false })), 0), own = p.mine; const at = no => R(no - 1 - (own.has(no - 1) ? 1 : 0)), A = at(p.no), Z = p.next === null ? null : at(p.next); return w.ranked.filter(r => !r.out).map(r => ({ r, now: A.get(r.id), then: Z ? Z.get(r.id) : null })); };
const redo = [[8, 3], [12, 1], [12, 5], [12, 12], [14, 9]].flatMap(([N, s]) => { const w = N === 12 ? W : world(N), P = plan(w, s), mine = new Set(P.map(p => p.no)); return P.map(p => { const all = chances(w, { ...p, mine }); if (p.late) all.sort((a, b) => a.r.price - b.r.price || a.r.rank - b.r.rank);
  const named = new Set(p.there.map(q => q.r.id)), will = q => p.next !== null && !p.turn && q.then >= 0.7, near = q => p.late || q.r.adjAdp <= p.no + N, first = f => all.filter(f).slice(0, 3), wait = first(q => target(w, q) && q.now >= 0.5 && near(q) && will(q) && !named.has(q.r.id)), w3 = new Set(wait.map(q => q.r.id));
  return { w, p, all, slip: ids(first(q => target(w, q) && q.now >= 0.1 && q.now < 0.5)), wait: ids(wait), leave: ids(first(q => w.lists.get(q.r.id) === 'avoid' && q.now >= 0.5 && !will(q) && q.r.price <= p.no + N)),
    more: all.filter(q => target(w, q) && q.now >= 0.5 && near(q) && !named.has(q.r.id) && !w3.has(q.r.id)).length }; }); });
for (const k of ['slip', 'wait', 'leave']) ok(redo.every(x => ids(x.p[k]) === x[k]) && redo.some(x => x[k]), `${k}: the first three by its rule, nobody missing`);
ok(redo.every(x => x.p.more === x.more) && redo.some(x => x.more > 0) && redo.some(x => x.more === 0), 'more: the targets worth this pick who are not named');
ok(every(p => !p.more || p.there.length === PLAN.rows || p.wait.length === PLAN.few).every(Boolean), 'a target worth this pick is left unnamed only when the lines are full, never for his position');
ok(plan(W, 1)[0].there.filter(q => q.r.pos === 'RB').length === 3, 'pick 1: three backs named, two of them targets (dropped before by the two-a-position limit)');
ok(every(p => p.there.every((q, i) => !i || (p.late ? p.there[i - 1].r.price <= q.r.price : p.there[i - 1].r.rank < q.r.rank || (q.then >= PLAN.waits && p.there[i - 1].then < PLAN.waits)))).every(Boolean), 'in our order; from the late rounds on, in draft order');
ok(every((p, w) => p.slip.every(q => w.lists.get(q.r.id) === 'target' && q.now < PLAN.there && q.now >= PLAN.slips)).every(Boolean), 'slips: targets who probably will not last');
ok(every((p, w) => p.wait.every(q => w.lists.get(q.r.id) === 'target' && q.then >= PLAN.waits)).every(Boolean), 'can wait: targets who will probably still be there');
ok(every((p, w) => p.leave.every(q => w.lists.get(q.r.id) === 'avoid' && q.now >= PLAN.there && q.r.price <= p.no + w.N)).every(Boolean), 'leave: avoids who are there, within a round of your pick');
ok(every(p => { const a = [...p.there, ...p.slip, ...p.wait, ...p.leave].map(q => q.r.id); return new Set(a).size === a.length; }).every(Boolean), 'nobody stands in two lines of one round');
{ const seen = { slip: 0, wait: 0, leave: 0, turn: 0 }; every(p => { for (const k of ['slip', 'wait', 'leave']) seen[k] += p[k].length; seen.turn += p.turn; }); ok(Object.values(seen).every(n => n > 20), 'the checks above had something to check', JSON.stringify(seen)); }
ok(every((p, w) => p.there.length >= (p.no > 160 ? 0 : PLAN.least)).every(Boolean), 'at least three names at every pick up to 160', String(every((p, w, s) => p.no <= 160 && p.there.length < PLAN.least ? `${w.N}/${s} rd ${p.round}` : '').filter(Boolean).slice(0, 5)));

// ---------- the turn ----------
{ const [a, b] = plan(W, 12), c = plan(W, 11)[0]; ok(a.turn && !b.turn && c.turn && c.next - c.no === 3 && !plan(W, 10)[0].turn, 'the turn: picks 12 and 13, 11 and 14, not 10 and 15');
  ok([a, c].every(p => p.there.every(q => q.now > 0)) && a.there.every(q => q.then === q.now) && ids(a.there) === ids(b.there) && a.there.every((q, i) => b.there[i].now === q.now) && c.there.some(q => q.then < q.now), 'picks 12 and 13: nobody picks in between, so the same names with the same chances');
  ok(every((p, w, s) => p.next === null || ((n => p.there.every(q => { const z = [...n.there, ...n.slip, ...n.wait, ...n.leave].find(x => x.r.id === q.r.id); return !z || z.now === q.then; }))(plan(w, s)[p.round]))).every(Boolean), 'the chance at your next pick is the one that round shows');
  ok(!a.wait.length && !a.cost.length && a.there.some(q => q.then > PLAN.waits) && a.there.length === PLAN.rows, 'at the turn nobody has to wait: the best there, and no price for waiting'); }

// ---------- what waiting costs ----------
ok(every(p => (p.late || p.turn || p.next === null ? !p.cost.length : p.cost.length === 4 && p.cost.every(c => c.lost >= -1e-9))).every(Boolean), 'waiting costs: four positions, never a gain; none late, at the turn or after the last pick');
{ const p = plan(W, 5)[0], q = plan(W, 1)[0], of = (x, pos) => x.cost.find(c => c.pos === pos).lost; ok(of(q, 'RB') > of(p, 'RB') && of(q, 'WR') > of(p, 'WR'), 'a longer wait costs more (pick 1 to 24, pick 5 to 20)'); }

{ const w = world(12, B.map((x, i) => (i % 9 === 0 && i < 60 ? { ...x, out: true } : x))), P = plan(w, 5), R = race(w.ranked.map(r => ({ id: r.id, price: r.price, gone: false })), 0), odds = { at: no => R(no - 1) }, cost = (p, rows) => JSON.stringify(waitCost(rows, odds, p.no, p.next).map(c => [c.pos, c.lost])), got = p => JSON.stringify(p.cost.map(c => [c.pos, c.lost])), E = P.filter(p => p.cost.length);
  ok(E.length > 5 && E.every(p => got(p) === cost(p, w.ranked.filter(r => !r.out))) && E.some(p => got(p) !== cost(p, w.ranked)), 'waiting costs: men out for the season are not somebody you could still get'); }

// ---------- faults put in ----------
{ const t = plan(W, 5)[0].there[0].r, w = world(12, B.map(x => (x.id === t.id ? { ...x, out: true } : x))), has = p => ids([...p.there, ...p.slip, ...p.wait, ...p.leave]).split(',').includes(String(t.id));
  ok(plan(W, 5).some(has) && !plan(w, 5).some(has), 'a man out for the season is in no line'); }
{ const w = world(12, B.map((x, i) => (i === 40 ? { ...x, adp: null, adp_sf: null } : x))); ok(plan(w, 5).every(p => [...p.there, ...p.slip].every(q => Number.isFinite(q.now))), 'a man with no price is left out, and the rest still have chances'); }
{ const cases = { there: 0.8, waits: 0.3, slips: 0.4, turn: 9, rows: 4, perPos: 1, least: 5, few: 1 };
  for (const [k, v] of Object.entries(cases)) ok(JSON.stringify([...Array(12)].flatMap((_, s) => plan(W, s + 1, { set: { ...PLAN, [k]: v } }).map(p => [ids(p.there), ids(p.slip), ids(p.wait), ids(p.leave), p.cost.length]))) !== JSON.stringify([...Array(12)].flatMap((_, s) => plan(W, s + 1).map(p => [ids(p.there), ids(p.slip), ids(p.wait), ids(p.leave), p.cost.length]))), `${k} does something`); }

// ---------- the sheet ----------
{ const T = new Map(); for (const pos of QB_TE) for (const [id, t] of tiers(W.ranked.filter(r => r.pos === pos), SHEET[pos])) T.set(id, t);
  const S = sheet(W.ranked, W.lists, T, 12), all = QB_TE.flatMap(p => S[p]);
  ok(QB_TE.every(p => S[p].length === SHEET[p]) && all.length === 150, 'the sheet: 150 names in a 12-team league');
  ok(QB_TE.every(p => S[p].every((x, i) => x.n === i + 1 && x.r.pos === p && (!i || S[p][i - 1].r.rank < x.r.rank))), 'in our order, numbered from 1');
  ok(QB_TE.every(p => !S[p][0].line && S[p].filter(x => x.line).length === new Set(S[p].map(x => T.get(x.r.id))).size - 1), 'a line above each new tier, none above the first man');
  ok(all.every(x => x.list === (W.lists.get(x.r.id) || '')) && all.some(x => x.list === 'target') && all.some(x => x.list === 'avoid'), 'his mark is his list');
  ok(sheet(world(10).ranked, new Map(), new Map(), 10).RB.length === 45, 'scaled to the league');
  const w = world(12, B.map(x => (x.id === S.RB[0].r.id ? { ...x, out: true } : x))); ok(sheet(w.ranked, w.lists, T, 12).RB[0].r.id !== S.RB[0].r.id, 'a man out for the season is off the sheet'); }

// ---------- a league's own picks (cells) and the picks its keepers use up (used) ----------
{ const snake = Array.from({ length: 14 }, (_, i) => ({ round: i + 1, no: i % 2 ? (i + 1) * 12 - 4 : i * 12 + 5 })), a = plan(W, 5), b = plan(W, undefined, { cells: snake }), eq = (x, y) => JSON.stringify(x) === JSON.stringify(y);
  ok(eq(a, b), 'the same picks given as cells: the same answer as the spot');
  ok(eq(plan(W, undefined, { cells: [...snake].reverse() }), a), 'cells in any order');
  const two = plan(W, undefined, { cells: [{ round: 1, no: 3 }, { round: 1, no: 8 }, { round: 4, no: 40 }] }); ok(two.length === 3 && two[0].next === 8 && two[1].next === 40 && two[2].next === null && two[1].round === 1, 'traded picks: two in one round, none in the next two');
  // twelve keepers take the whole first round: pick 13 is the first man drafted, so everybody is still there
  const kept = new Set(Array.from({ length: 12 }, (_, i) => i + 1)), k = plan(W, undefined, { cells: snake, used: kept }); ok(k.length === 13 && k[0].no === 20 && k.every(p => !kept.has(p.no)), 'a pick a keeper uses up is not yours to make');
  const f = plan(W, undefined, { cells: [{ round: 2, no: 13 }, { round: 3, no: 30 }], used: kept }), first = plan(W, undefined, { cells: [{ round: 1, no: 1 }, { round: 2, no: 18 }] }); ok(f[0].there.every(q => q.now === 1) && eq(f[0].there.map(q => q.r.id), first[0].there.map(q => q.r.id)) && eq(f[0].there.map(q => q.then), first[0].there.map(q => q.then)), 'and nobody is drafted there: pick 13 after twelve kept is like the first pick'); }

console.log(`${pass} passed, ${fails.length} failed`); for (const f of fails) console.log(`  FAIL ${f}`);
process.exit(fails.length ? 1 : 0);
