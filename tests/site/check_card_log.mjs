// Self-test of the weekly trade-card log (scripts/log/card_log.mjs) and its replay (scripts/log/card_replay.mjs); Lab 61
// R43. Headless Chromium on the site checks' made-up league (fixture.mjs), plus made-up trades, no network. What it checks
// (CLAUDE.md rule 4):
//   1. the right trades are logged and every other kind is skipped and counted: inside CARD_DAYS, the fixture's own two
//      trades (rosters as the fixture built them) and two trades whose rosters show the trade done (as Sleeper's do), one
//      with a pick; skipped: the fixture's older trades, a 3-team trade, a trade with an already-drafted pick; a failed trade
//      is never loaded (the page's own loader keeps completed trades only)
//   2. the undo matters and works: without it the done trades fail the page's ownership check (the card would drop to its
//      no-teams read); with it every logged trade has both teams; players moved back = what each trade moved; the IR and
//      taxi lists and the active / IR counts move with the players (one received player put on taxi, one on IR, checked
//      against counts worked out here from the fixture's own rosters)
//   3. the logged calls and scores equal the page's own ideaCard (the Trade Finder's dry read) on the same trades, and each
//      call is the card's label for its score
//   4. every piece of page state the log touches is back exactly as it was (rosters, IR / taxi lists and counts, ownership,
//      calculator sides and teams, team-type override)
//   5. reads hang together: each side's Market is the other's with the sign flipped; values are there for both sources
//   6. the replay: from the raw inputs alone, card_replay.mjs at the page's weights gives the page's points, score and call
//      on the logged trades (from their rounded inputs) and, exactly, on several hundred made-up trades; every branch of the
//      card's arithmetic is reached by those trades (or named as unreachable, with the reason); every weight, when moved,
//      changes at least one score (so none is dead in the replay)
//   7. the trade code is the trade log's one-way hash; nothing identifying is in the output (league id, team or user
//      names, transaction ids, roster numbers); the data-ready flags are written
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_card_log.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';
import { logCards, tradeCode, CARD_DAYS, UNDO_SRC } from '../../scripts/log/card_log.mjs';
import { replaySide, callFor, CARD_WEIGHTS, CALL_LABELS } from '../../scripts/log/card_replay.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8794);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);

// ---------------------------------------------------------------- the made-up league and its trades
const { L, body: SL } = buildLeague(ROOT);
const ros = SL[`/league/${L}/rosters`], rosOf = rid => ros.find(r => r.roster_id === rid), plOf = rid => rosOf(rid).players;
const now = Date.now(), day = 864e5, extra = [];
const move = (sid, from, to) => { const a = plOf(from); a.splice(a.indexOf(sid), 1); plOf(to).push(sid); };   // the roster shows the trade done
const tx = (id, rids, adds, drops, picks, age, status = 'complete') => extra.push({ type: 'trade', status, transaction_id: id, roster_ids: rids, adds, drops,
  draft_picks: picks, waiver_budget: [], created: now - age * day, status_updated: now - age * day });
let X1;
{ // x1: 2-for-1, done on the rosters; since then team 1 put a on its taxi squad and team 2 put c on IR
  const a = plOf(2)[4], b = plOf(2)[5], c = plOf(1)[2];
  tx('x1', [1, 2], { [a]: 1, [b]: 1, [c]: 2 }, { [a]: 2, [b]: 2, [c]: 1 }, [], 2); move(a, 2, 1); move(b, 2, 1); move(c, 1, 2);
  rosOf(1).taxi = [a]; rosOf(2).reserve = [c]; X1 = { a, b, c }; }
{ // x2: player + a 2028 2nd for a player, done on the rosters
  const a = plOf(4)[6], c = plOf(3)[6];
  tx('x2', [3, 4], { [a]: 3, [c]: 4 }, { [a]: 4, [c]: 3 }, [{ season: '2028', round: 2, roster_id: 4, previous_owner_id: 4, owner_id: 3 }], 4); move(a, 4, 3); move(c, 3, 4); }
{ // x3: three teams (skipped)
  const a = plOf(5)[7], b = plOf(6)[7], c = plOf(7)[7];
  tx('x3', [5, 6, 7], { [a]: 6, [b]: 7, [c]: 5 }, { [a]: 5, [b]: 6, [c]: 7 }, [], 1); }
{ // x4: a pick from a draft already held (skipped: the page values it at 0)
  const a = plOf(8)[9];
  tx('x4', [8, 9], { [a]: 9 }, { [a]: 8 }, [{ season: '2024', round: 1, roster_id: 9, previous_owner_id: 9, owner_id: 8 }], 5); }
{ // x5: a failed trade (the page's loader keeps completed trades only)
  const a = plOf(10)[9], b = plOf(11)[9];
  tx('x5', [10, 11], { [a]: 11, [b]: 10 }, { [a]: 10, [b]: 11 }, [], 2, 'failed'); }
const fixtureTx = SL[`/league/${L}/transactions/1`];
SL[`/league/${L}/transactions/1`] = fixtureTx.concat(extra);
const fixtureOld = fixtureTx.filter(t => t.status === 'complete' && t.status_updated < now - CARD_DAYS * day).length;   // the fixture's own trades past the window
const userNames = SL[`/league/${L}/users`].flatMap(u => [u.display_name, u.metadata && u.metadata.team_name]).filter(Boolean);
// x1's undo worked out here from the rosters (Sleeper's count: players minus IR minus taxi): team 1 gives back a (taxi) and
// b, gets c back with c's IR status; team 2 gives back c (IR), gets a (taxi status) and b back
const nActNow = rid => plOf(rid).filter(s => !rosOf(rid).reserve.includes(s) && !rosOf(rid).taxi.includes(s)).length;
const X1_EXPECT = { nAct1: nActNow(1) - 1, nAct2: nActNow(2) + 1, res1: [String(X1.c)], tx1: [], res2: [], tx2: [String(X1.a)], nRes1: 1, nRes2: 0 };

// ---------------------------------------------------------------- the page
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
await page.addInitScript(([lg]) => { try {
  localStorage.setItem('dtv_hub_active_league_v2', lg);
  localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
    slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }]));
} catch (e) { /* */ } }, [L]);
await page.route(/^https?:\/\/(?!localhost)/, route => {
  const u = new URL(route.request().url());
  if (/cdn\.tailwindcss\.com/.test(u.host)) return route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' });
  if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
  if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
  return route.fulfill({ body: '' });
});
await page.goto(`http://localhost:${PORT}/index.html#calc`);
const ev = s => page.evaluate(x => window.__ev(x), s);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const until = async (expr, ms) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await ev(expr)) return true; } catch (e) { /* not ready */ } await sleep(500); } return false; };
await until('owners.length >= 12 && P.length > 100', 60000); await sleep(1500);

const snap = `JSON.stringify({ t: owners.map(o => [T[o].ids, T[o].res, T[o].tx, T[o].nAct, T[o].nRes]), own: OWN, A: st.A, B: st.B, tA: st.tA, tB: st.tB, arch: TAKE_ARCH })`;
const before = await ev(snap);
const res = await logCards(ev, until, now, 20000);
const after = await ev(snap);

// injected failures (CLAUDE.md rule 4, cross-seam): a depth chart that loaded but didn't take (stale) and Year 2-3 odds that
// didn't take settle at once and are flagged; matchups that never answer make the wait run out (2 seconds here) and are
// flagged; the cards are still logged
await ev(`(() => { window.__inj = { d: DEPTH, y: Y2IDX.rev, l: PLAYOFF.loading }; DEPTH = null; Y2IDX.rev = 0; PLAYOFF.loading = true; })()`);
const resInj = await logCards(ev, until, now, 2000);
await ev(`(() => { const k = window.__inj; DEPTH = k.d; Y2IDX.rev = k.y; PLAYOFF.loading = k.l; delete window.__inj; })()`);
// injected: matchups that answered with no scores (the page turns a failed fetch into an empty week): matchups reads as
// there, and scaleWeeks 0 says the This season scale fell back to the starter count
await ev(`(() => { window.__inj = PLAYOFF.data; PLAYOFF.data = { ...PLAYOFF.data, weeks: PLAYOFF.data.weeks.map(() => []) }; LS_CACHE = { key: '', v: null }; })()`);
const resEmpty = await logCards(ev, until, now, 2000);
const fallbackK = JSON.parse(await ev(`JSON.stringify(Math.round(Math.max(0.65, Math.min(1.25, Math.sqrt((activeLeague.slots || []).length / 11))) * 100) / 100)`));
await ev(`(() => { PLAYOFF.data = window.__inj; delete window.__inj; LS_CACHE = { key: '', v: null }; })()`);

// x1's undo, read in the page while undone (the log's own undo function), then put back
const x1In = JSON.parse(await ev(`JSON.stringify((() => { const undo = ${UNDO_SRC}, pid = s => SLEEPER_TO_PID.get(String(s)), sid = id => String(P[id].sid || P[id].sleeperId || '');
  const k1 = RID_TO_KEY[1], k2 = RID_TO_KEY[2], u = undo(k1, k2, [pid('${X1.a}'), pid('${X1.b}')], [pid('${X1.c}')]);
  const o = { nAct1: T[k1].nAct, nAct2: T[k2].nAct, res1: T[k1].res.map(sid), tx1: T[k1].tx.map(sid), res2: T[k2].res.map(sid), tx2: T[k2].tx.map(sid), nRes1: T[k1].nRes, nRes2: T[k2].nRes,
    own: [OWN[pid('${X1.a}')] === k2, OWN[pid('${X1.c}')] === k1], cacheEmpty: TS_CACHE.size === 0 && REP_CACHE.size === 0 && !Object.keys(FA_CACHE).length };
  u.restore(); return o; })())`));
const afterX1 = await ev(snap);

// reference: the same trades through the page's own ideaCard (same undo), and the ownership check without the undo
const ref = JSON.parse(await ev(`JSON.stringify((() => { const out = {}, undo = ${UNDO_SRC};
  for (const t of TRADE_HISTORY) { const g = gradeTrade(t); if (g.sides.length !== 2 || g.incomplete || (t.status_updated || 0) < ${now - CARD_DAYS * day}) continue;
    const k0 = g.sides[0].key, k1 = g.sides[1].key, asItems = sd => sd.got.filter(a => a.id != null).map(a => ({ id: a.id, via: '' }));
    const keep = { A: st.A, B: st.B, tA: st.tA, tB: st.tB };
    st.tA = k0; st.tB = k1; st.A = asItems(g.sides[1]); st.B = asItems(g.sides[0]);
    const mismatchWithoutUndo = calcOwnMismatch().length;
    st.A = keep.A; st.B = keep.B; st.tA = keep.tA; st.tB = keep.tB;
    const pl = sd => sd.got.filter(a => a.id != null && P[a.id] && !P[a.id].pick).map(a => a.id);
    const u = undo(k0, k1, pl(g.sides[0]), pl(g.sides[1])); IDEA_TAKE_CACHE.clear();
    const c = ideaCard(k0, k1, asItems(g.sides[1]), asItems(g.sides[0]), null);
    u.restore(); IDEA_TAKE_CACHE.clear();
    out[t.transaction_id] = { mismatchWithoutUndo, me: c.me, them: c.them, meScore: Math.round(c.meScore * 100) / 100, themScore: Math.round(c.themScore * 100) / 100 };
  } return out; })())`));

// made-up trades for the replay: random two-team trades on the made-up league (seeded), in four groups that reach the
// card's branches: as the league is; with every roster full (open roster spots: cuts and free agents); with 6 starters
// (league depth: 12 x 9 starters is too close to neutral for it); with a side holding another team's player (no team
// context, the neutral read); plus trades sending team 2's IR player (out long-term)
const sample = JSON.parse(await ev(`JSON.stringify((() => {
  let seed = 20261213; const rnd = () => { seed = (seed + 0x6D2B79F5) | 0; let t = Math.imul(seed ^ (seed >>> 15), 1 | seed); t = (t + Math.imul(t ^ (t >>> 7), 61 | t)) ^ t; return ((t ^ (t >>> 14)) >>> 0) / 4294967296; };
  const pickN = (a, n) => { const c = a.slice(), o = []; while (c.length && o.length < n) o.push(c.splice(Math.floor(rnd() * c.length), 1)[0]); return o; };
  const keep = { A: st.A, B: st.B, tA: st.tA, tB: st.tB, arch: TAKE_ARCH, cap: activeLeague.rosterCap, slots: activeLeague.slots };
  const clear = () => { ARCH_CACHE = {}; TS_CACHE.clear(); REP_CACHE.clear(); Object.keys(FA_CACHE).forEach(k => { delete FA_CACHE[k]; }); LS_CACHE = { key: '', v: null }; };
  const assets = k => [...(T[k].ids || []).filter(id => (V[id] || 0) > 0), ...(T[k].pk || []).map(([id]) => id).filter(id => (V[id] || 0) > 0)];
  const out = [], one = (ka, kb, A, B, group) => {
    st.tA = ka; st.tB = kb; st.A = A.map(id => ({ id, via: '' })); st.B = B.map(id => ({ id, via: '' })); TAKE_ARCH = null; ARCH_CACHE = {};
    const e = evalIds(A, B, st.src), r = renderTradeTake(T[ka].n, T[kb].n, e.gradeA ?? e.effA, e.gradeB ?? e.effB, true);
    if (!r) return;
    const sd = x => ({ type: r.take[x].arch.archetype, raw: r.take[x].raw, score0: r.take[x].score0, score: r.take[x].score, call: r.take[x].call[0], byCat: r.take[x].byCat });
    out.push({ group, g: r.raw, A: sd('A'), B: sd('B') });
  };
  const pair = () => { const ka = owners[Math.floor(rnd() * owners.length)]; let kb = ka; while (kb === ka) kb = owners[Math.floor(rnd() * owners.length)]; return [ka, kb]; };
  const random = (n, group) => { for (let i = 0; i < n; i++) { const [ka, kb] = pair(); one(ka, kb, pickN(assets(ka), 1 + Math.floor(rnd() * 3)), pickN(assets(kb), 1 + Math.floor(rnd() * 3)), group); } };
  try {
    random(240, 'as is');
    activeLeague.rosterCap = Math.min(...owners.map(o => T[o].nAct)); clear(); random(120, 'full rosters'); activeLeague.rosterCap = keep.cap; clear();
    activeLeague.slots = keep.slots.slice(0, 6); clear(); random(80, '6 starters'); activeLeague.slots = keep.slots; clear();
    for (let i = 0; i < 20; i++) { const [ka, kb] = pair(), other = owners.find(o => o !== ka && o !== kb); one(ka, kb, [...pickN(assets(ka), 1), pickN(T[other].ids, 1)[0]], pickN(assets(kb), 2), 'no team context'); }
    const k2 = RID_TO_KEY[2], ir = T[k2].res[0];
    for (let i = 0; i < 20; i++) { let ka = k2, kb = k2; while (kb === k2) kb = owners[Math.floor(rnd() * owners.length)]; one(kb, ka, pickN(assets(kb), 1 + Math.floor(rnd() * 2)), [ir, ...pickN(assets(ka).filter(id => id !== ir), Math.floor(rnd() * 2))], 'IR player'); }
  } finally { st.A = keep.A; st.B = keep.B; st.tA = keep.tA; st.tB = keep.tB; TAKE_ARCH = keep.arch; activeLeague.rosterCap = keep.cap; activeLeague.slots = keep.slots; clear(); }
  return { fair: st.fair, out };
})())`));
const afterSample = await ev(snap);
const teamNames = JSON.parse(await ev('JSON.stringify(owners.map(o => T[o].n))'));
await browser.close(); srv.close();

// ---------------------------------------------------------------- checks
const checks = [], ok = (name, cond, detail = '') => checks.push([name, !!cond, detail]);
const byCode = Object.fromEntries(res.trades.map(t => [t.code, t])), code = tradeCode, IN = ['t1', 't2', 'x1', 'x2'];
const sides = t => ['A', 'B'].map(x => [x, t[x]]);
ok('page loaded with no errors', !errs.length, errs.slice(0, 2).join(' | '));
ok(`logged: the fixture's two trades inside ${CARD_DAYS} days and the two done trades`, res.trades.length === 4 && IN.every(k => byCode[code(k)]), `logged ${res.trades.length}`);
ok(`skipped and counted: ${fixtureOld} older, 1 three-team, 1 already-drafted pick; none for a missing team or an error`,
  fixtureOld > 0 && res.skipped.old === fixtureOld && res.skipped.multi === 1 && res.skipped.unvalued === 1 && res.skipped.team === 0 && res.skipped.error === 0, JSON.stringify(res.skipped));
ok('the failed trade was never loaded', !byCode[code('x5')] && Object.values(res.skipped).reduce((a, b) => a + b, 0) === fixtureOld + 2);
ok('without the undo, the done trades fail the ownership check (the undo matters)', ref.x1 && ref.x1.mismatchWithoutUndo > 0 && ref.x2 && ref.x2.mismatchWithoutUndo > 0, `x1 ${ref.x1 && ref.x1.mismatchWithoutUndo}, x2 ${ref.x2 && ref.x2.mismatchWithoutUndo}`);
ok('with the undo, every logged trade reads both teams', res.trades.every(t => t.teams === true));
ok('players moved back: 3 for the 2-for-1, 2 for the player swap, 0 where the rosters already showed it undone, 1 for the fixture trade x2 moved on',
  byCode[code('x1')]?.undone === 3 && byCode[code('x2')]?.undone === 2 && byCode[code('t1')]?.undone === 0 && byCode[code('t2')]?.undone === 1, IN.map(k => byCode[code(k)]?.undone).join(' / '));
const x1Bad = Object.keys(X1_EXPECT).filter(k => JSON.stringify(x1In[k]) !== JSON.stringify(X1_EXPECT[k]));
ok('the undo moves IR and taxi status and the active / IR counts with the players (x1, against counts from the fixture)', !x1Bad.length && x1In.own.every(Boolean) && x1In.cacheEmpty,
  x1Bad.map(k => `${k} ${JSON.stringify(x1In[k])} vs ${JSON.stringify(X1_EXPECT[k])}`).join('; '));
ok('calls and scores equal the page\'s own ideaCard on the same trades', IN.every(k => { const t = byCode[code(k)], r = ref[k];
  return t && r && t.A.call === r.me && t.B.call === r.them && Math.abs(t.A.score - r.meScore) < 1e-9 && Math.abs(t.B.score - r.themScore) < 1e-9; }),
  IN.map(k => `${k}: ${byCode[code(k)]?.A.call}/${byCode[code(k)]?.B.call} vs ${ref[k]?.me}/${ref[k]?.them}`).join('; '));
ok('each logged call is the card\'s label for its score', res.trades.every(t => sides(t).every(([, s]) => s.call === callFor(s.score))));
ok('page state restored exactly (rosters, IR / taxi lists and counts, ownership, calculator sides and teams, team-type override)',
  before === after && after === afterX1 && after === afterSample);
ok('each side\'s Market is the other\'s with the sign flipped', res.trades.every(t => Math.abs(t.A.reads.market + t.B.reads.market) <= 0.1 + 1e-9));
ok('every asset has a KTC and a FantasyCalc value; the pick is logged as season.round', res.trades.every(t => [...t.A.got, ...t.B.got].every(a => a[3] > 0 && a[4] > 0))
  && byCode[code('x2')].A.got.some(a => a[0] === 'k' && a[1] === '2028.2'));
ok('calls are the card\'s five labels; category points and raw inputs are there', res.trades.every(t => t.raw && t.raw.maxT > 0 && sides(t).every(([, s]) =>
  CALL_LABELS.includes(s.call) && Object.keys(s.cats).length >= 3 && s.raw && typeof s.raw.v === 'number' && Array.isArray(s.raw.cons))));

// the replay
const logRep = res.trades.flatMap(t => sides(t).map(([x, s]) => [s, replaySide(t.raw, s.raw, s.type, res.settings.fair, x)]));
ok('the replay at the page\'s weights gives each logged side\'s score and call from its rounded raw inputs',
  logRep.every(([s, r]) => Math.abs(r.score0 - s.score0) <= 0.01 && Math.abs(r.score - s.score) <= 0.01 && r.call === s.call),
  logRep.filter(([s, r]) => Math.abs(r.score - s.score) > 0.01 || r.call !== s.call).slice(0, 2).map(([s, r]) => `${s.score}/${s.call} vs ${r.score.toFixed(3)}/${r.call}`).join('; '));
const S = sample.out.flatMap(t => ['A', 'B'].map(x => ({ t, x, s: t[x] })));
const rep = (w = CARD_WEIGHTS) => S.map(({ t, x, s }) => replaySide(t.g, s.raw, s.type, sample.fair, x, w));
const base = rep(), catDiff = (a, b) => Math.max(0, ...[...new Set([...Object.keys(a), ...Object.keys(b)])].map(c => Math.abs((a[c] || 0) - (b[c] || 0))));
const off = S.map(({ s }, i) => [s, base[i]]).filter(([s, r]) => Math.abs(r.score0 - s.score0) > 1e-9 || Math.abs(r.score - s.score) > 1e-9 || r.call !== s.call || catDiff(r.cats, s.byCat) > 1e-9);
ok(`the replay equals the page exactly on ${S.length} sides of ${sample.out.length} made-up trades (points by category, score, call)`, S.length >= 800 && !off.length,
  off.slice(0, 2).map(([s, r]) => `${s.type} ${s.score0} vs ${r.score0}`).join('; '));
// every branch of the card's arithmetic, reached by the made-up trades
const BRANCHES = ['agreeWin', 'agreeLose', 'now', 'hurt', 'fixed', 'broke', 'cut', 'fa', 'bench', 'picks', 'depth', 'fut', 'old', 'young', 'capLose', 'capSteep'];
const reached = Object.fromEntries(BRANCHES.map(b => [b, base.filter(r => r.hit[b]).length]));
const types = Object.fromEntries(['contender', 'retool', 'rebuild', 'neutral'].map(a => [a, S.filter(({ s }) => s.type === a).length]));
const notReached = BRANCHES.filter(b => !reached[b]).concat(Object.keys(types).filter(a => !types[a]).map(a => `type ${a}`));
ok('every branch of the card\'s points and caps, and every team type, is reached by the made-up trades', !notReached.length, `not reached: ${notReached.join(', ')}`);
// every weight moved by half, up or else down (one at a time), changes at least one score or call; the one that can't is
// named (a capped line, like the 6-point roster cap, can need the move down; a threshold below every input, the move down)
const leaves = []; const walk = (o, p) => Object.entries(o).forEach(([k, v]) => typeof v === 'number' ? leaves.push([...p, k]) : walk(v, [...p, k])); walk(CARD_WEIGHTS, []);
const UNREACHABLE = { 'timeline.neutral.0': 'the neutral read only happens with no team context, and This season needs team context' };
const moves = p => [1.5, 0.5].some(m => {
  const w = JSON.parse(JSON.stringify(CARD_WEIGHTS)); let o = w; p.slice(0, -1).forEach(k => { o = o[k]; }); o[p[p.length - 1]] *= m;
  const r = rep(w); return r.some((x, i) => Math.abs(x.score - base[i].score) > 1e-9 || x.call !== base[i].call);
});
const dead = leaves.filter(p => !moves(p)).map(p => p.join('.'));
ok(`every one of the replay's ${leaves.length} weights changes a score when moved by half, but the one that can't (${Object.keys(UNREACHABLE).join(', ')})`,
  JSON.stringify(dead) === JSON.stringify(Object.keys(UNREACHABLE)), `no change: ${dead.join(', ') || 'none'}`);

const txt = JSON.stringify(res);
const leaks = [L, ...teamNames, ...userNames, '"x1"', '"x2"', '"t1"', '"t2"', 'txid', 'roster_id', '"rid"'].filter(s => s && txt.includes(String(s)));   // ('roster' alone is a card category: roster spots and cuts)
ok('nothing identifying in the output (league id, team or user names, transaction ids, roster numbers)', !leaks.length, leaks.slice(0, 3).join(', '));
ok('the logged settings are the page\'s, with each source\'s value adjustment', res.settings && typeof res.settings.src === 'string' && res.settings.fair > 0
  && ['ktc', 'fc', 'blend'].every(m => typeof res.settings.adj[m] === 'number'));
ok('injected: a stale depth chart, Year 2-3 odds that didn\'t take and matchups that never answer are flagged, the wait runs out, the cards are still logged',
  resInj.ready && resInj.ready.depth === false && resInj.ready.y2 === false && resInj.ready.matchups === false && resInj.ready.models === true
  && resInj.ready.waited >= 2000 && resInj.ready.waited < 10000 && resInj.trades.length === res.trades.length, JSON.stringify(resInj.ready));
ok('injected: matchups with no scores read as there, scaleWeeks 0 flags the starter-count scale, and the logged scale is that fallback',
  resEmpty.ready && resEmpty.ready.matchups === true && resEmpty.ready.scaleWeeks === 0 && res.ready.scaleWeeks >= 3
  && resEmpty.trades.length && resEmpty.trades.every(t => ['A', 'B'].every(x => t[x].raw.lsc === fallbackK)), `${JSON.stringify(resEmpty.ready)}; fallback ${fallbackK}; live weeks ${res.ready.scaleWeeks}`);
ok('the data-ready flags are written', res.ready && ['y2', 'models', 'ages', 'pickOdds', 'depth', 'redraft', 'matchups'].every(k => typeof res.ready[k] === 'boolean') && typeof res.ready.scaleWeeks === 'number', JSON.stringify(res.ready));

for (const [name, pass, detail] of checks) console.log(`${pass ? 'ok  ' : 'FAIL'} ${name}${!pass && detail ? ` (${detail})` : ''}`);
console.log(`\nReplay coverage (sides): ${Object.entries(reached).map(([b, n]) => `${b} ${n}`).join(', ')}; team types: ${Object.entries(types).map(([a, n]) => `${a} ${n}`).join(', ')}`);
console.log(`Made-up trades by group: ${Object.entries(sample.out.reduce((o, t) => { o[t.group] = (o[t.group] || 0) + 1; return o; }, {})).map(([g, n]) => `${g} ${n}`).join(', ')}`);
console.log(`Data ready in this run: ${JSON.stringify(res.ready)}`);
console.log(`\nSample record (made-up league; its code shown as "made-up" so scans for real trade codes stay clean): ${JSON.stringify({ ...byCode[code('x2')], code: 'made-up' })}`);
const failed = checks.filter(c => !c[1]).length;
console.log(failed ? `\ncard log self-test: ${failed} failed` : `\ncard log self-test: all ${checks.length} passed`);
process.exit(failed ? 1 : 0);
