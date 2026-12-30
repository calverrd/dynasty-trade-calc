// Lab 59 (J8): the page's own playoff odds graded on finished seasons, division leagues included; Sleeper's default
// division rule checked on real brackets. Plan: lab59_plan_playoff_divisions.txt (filed first, commit 279b4e3).
// Runs in GitHub Actions (Sleeper's API); prints pooled numbers only: no league id, name, team, or per-league row.
// Usage: node scripts/backtests/lab59/l59.mjs LEAGUE_ID [LEAGUE_ID ...]     (each id's previous_league_id chain is followed)
//        node scripts/backtests/lab59/l59.mjs --selftest                     (made-up seasons from tests/site/fixture.mjs;
//                                                                              an end-to-end check of the code only)
import fs from 'fs'; import path from 'path'; import crypto from 'crypto'; import { fileURLToPath } from 'url';
import { loadCore, builtInRules, coreSource } from '../playoff_odds/po_core.mjs'; import { lgCode } from '../../my_leagues.mjs';

const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '../../..');
const HTML = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const SHA = crypto.createHash('sha256').update(HTML).digest('hex').slice(0, 16);
const playoffOdds = loadCore(HTML), BUILT = builtInRules(HTML);
const playoffSeeds = new Function(`${coreSource(HTML).fns.find(f => f.startsWith('function playoffSeeds('))}; return playoffSeeds;`)();
const LR = {}, ruleOf = lid => LR[lid] || HOUSE[lgCode(lid, HTML)] || null;   // season id -> rule object: by the page's one-way code of the ID (HOUSE; Dec 30 2026, was LEAGUE_RULES by the ID itself). LR: the self-test's
const HOUSE = Object.fromEntries(['B', 'C'].flatMap(k => { const name = (HTML.match(new RegExp(`HOUSE_${k} = \\{ rules: ([A-Z_]+)`)) || [])[1]; if (!BUILT[name]) throw new Error(`no rules for HOUSE_${k}`);
  return [...HTML.slice(HTML.indexOf('const HOUSE = {')).split('\n')[0].matchAll(new RegExp(`'(\\w+)': HOUSE_${k}`, 'g'))].map(m => [m[1], BUILT[name]]); }));
const N_SIM = 3000, SELFTEST = process.argv.includes('--selftest');

// ---------------------------------------------------------------- data
let get;
if (SELFTEST) get = await fakeApi();
else get = async p => {
  for (let a = 0; a < 3; a++) {
    const r = await fetch(`https://api.sleeper.app/v1/${p}`, { headers: { 'User-Agent': 'lab59-backtest' } });
    if (r.status === 404) return null;
    if (r.ok) return r.json();
    await new Promise(res => setTimeout(res, 1500 * (a + 1)));
  }
  throw new Error('Sleeper API kept failing');   // no path printed: it carries a league id
};
async function loadSeason(lid) {
  const lg = await get(`league/${lid}`); if (!lg) return null;
  const st = lg.settings || {}, regEnd = (Number(st.playoff_week_start) || 15) - 1;
  const weeks = []; for (let w = 1; w <= regEnd; w++) weeks.push((await get(`league/${lid}/matchups/${w}`)) || []);
  return { lid: String(lid), lg, st, regEnd, weeks, wb: (await get(`league/${lid}/winners_bracket`)) || [], rosters: (await get(`league/${lid}/rosters`)) || [] };
}
const starts = SELFTEST ? ['9000000001', '9000000003'] : process.argv.slice(2).filter(a => /^\d+$/.test(a));
const seasons = [], taken = new Set();   // a season reached from two starting ids counts once
for (const s0 of starts) {
  const chain = []; let id = s0; const seen = new Set();
  while (id && !seen.has(String(id))) { seen.add(String(id)); const S = await loadSeason(id); if (!S) break; chain.push(S); id = S.lg.previous_league_id; }
  const rule = chain.map(S => ruleOf(S.lid)).find(Boolean) || null;   // a league's custom rule covers its whole chain
  chain.forEach(S => { S.rule = rule; if (S.lg.status === 'complete' && S.wb.length && !taken.has(S.lid)) { taken.add(S.lid); seasons.push(S); } });
}

// ---------------------------------------------------------------- per season
function setup(S, winNow) {
  const keys = S.rosters.map(r => String(r.roster_id)), T = {};
  S.rosters.forEach(r => { T[String(r.roster_id)] = { r: '0-0', pf: 0, mpf: 0, div: Number(r.settings?.division) || 0, rid: r.roster_id }; });
  const league = { id: S.lid, season: S.lg.season, playoffTeams: Number(S.st.playoff_teams) || 6, playoffType: Number(S.st.playoff_round_type) || 0,
    playoffReseed: Number(S.st.playoff_seed_type) === 1, median: Number(S.st.league_average_match) === 1, draftOrder: '' };
  const hasDiv = keys.some(k => T[k].div);
  return { league, owners: keys, T, data: { weeks: S.weeks, regEnd: S.regEnd, state: null }, rules: hasDiv ? S.rule : null,
    winNow: winNow === 'equal' ? Object.fromEntries(keys.map(k => [k, 1])) : {} };
}
function outcome(S) {   // as Dec 10: round-1 teams, plus round-2 teams that skipped round 1 (byes); the final's winner
  const r1 = S.wb.filter(m => m.r === 1), inR1 = new Set(r1.flatMap(m => [m.t1, m.t2]).filter(Number.isInteger));
  const byes = new Set(S.wb.filter(m => m.r === 2).flatMap(m => [m.t1, m.t2]).filter(t => Number.isInteger(t) && !inR1.has(t)));
  const last = Math.max(...S.wb.map(m => m.r)), fin = S.wb.filter(m => m.r === last && (m.p === 1 || m.p == null));
  const pairs = new Set(r1.filter(m => Number.isInteger(m.t1) && Number.isInteger(m.t2)).map(m => [m.t1, m.t2].sort((a, b) => a - b).join('-')));
  return { made: new Set([...inR1, ...byes]), byes, champ: fin[0] && fin[0].w != null ? fin[0].w : null, pairs };
}
const sameSet = (a, b) => a.size === b.size && [...a].every(x => b.has(x));
function bracketCheck(field, byes, pairs, O) { return { field: sameSet(field, O.made), byes: sameSet(byes, O.byes), pairs: sameSet(pairs, O.pairs) }; }
function pairsFrom(seedsInOrder, nb, reseed, bracket, pt) {   // round-1 pairs the page's bracket logic would draw
  const out = new Set(), add = (a, b) => { if (a != null && b != null && a >= 0 && b >= 0) out.add([a, b].sort((x, y) => x - y).join('-')); };
  if (bracket) { for (let q = 0; q + 1 < seedsInOrder.length; q += 2) add(seedsInOrder[q], seedsInOrder[q + 1]); return out; }
  if (reseed) { const pool = seedsInOrder.slice(nb); for (let a = 0, b = pool.length - 1; a < b; a++, b--) add(pool[a], pool[b]); return out; }
  let S2 = 1; while (S2 < pt) S2 *= 2; let order = [1]; while (order.length < S2) { const m2 = order.length * 2 + 1; order = order.flatMap(x => [x, m2 - x]); }
  const slots = order.map(sd => (sd <= pt ? seedsInOrder[sd - 1] : -1)); for (let q = 0; q < slots.length; q += 2) add(slots[q], slots[q + 1]);
  return out;
}
function finalStandings(S, inp) {
  const r = playoffOdds.records(inp, S.regEnd), keys = inp.owners, pa = Object.fromEntries(keys.map(k => [k, 0]));
  S.weeks.forEach(wk => { const by = {}; (wk || []).forEach(m => { if (m.matchup_id && m.points != null) (by[m.matchup_id] = by[m.matchup_id] || []).push(m); });
    Object.values(by).forEach(pr => { if (pr.length === 2) { const ptsOf = m => Number(m.custom_points != null ? m.custom_points : m.points) || 0; pa[String(pr[0].roster_id)] += ptsOf(pr[1]); pa[String(pr[1].roster_id)] += ptsOf(pr[0]); } }); });
  return { w: r.w, pf: r.pf, pa };
}
function step0b(S, inp) {   // the page's own seeding on the final standings, against Sleeper's actual bracket
  const keys = inp.owners, n = keys.length, { w, pf } = finalStandings(S, inp), div = keys.map(k => inp.T[k].div), rule = inp.rules;
  const quota = rule && rule.quota ? rule.quota : null, bracket = rule && rule.bracket ? rule.bracket : null;
  const idx = keys.map((_, i) => i).sort((a, b) => w[keys[b]] - w[keys[a]] || pf[keys[b]] - pf[keys[a]]);
  const pt = bracket ? bracket.length : quota ? quota.reduce((a, q) => a + q[1], 0) : Math.min(n, inp.league.playoffTeams);
  let S2 = 1; while (S2 < pt) S2 *= 2; const nb = S2 - pt;
  const seeds = playoffSeeds(idx, pt, quota, div, bracket).map(i => inp.T[keys[i]].rid);
  return bracketCheck(new Set(seeds), new Set(seeds.slice(0, nb)), pairsFrom(seeds, nb, inp.league.playoffReseed && !bracket, bracket, pt), outcome(S));
}
function partB(S, inp) {   // Sleeper's documented default for division leagues: winners first, then record > PF > higher PA
  const keys = inp.owners, n = keys.length, { w, pf, pa } = finalStandings(S, inp), cmp = (a, b) => w[b] - w[a] || pf[b] - pf[a] || pa[b] - pa[a];
  const byDiv = {}; keys.forEach(k => { (byDiv[inp.T[k].div] = byDiv[inp.T[k].div] || []).push(k); });
  const winners = Object.values(byDiv).map(g => g.slice().sort(cmp)[0]).sort(cmp), rest = keys.filter(k => !winners.includes(k)).sort(cmp);
  const pt = Math.min(n, inp.league.playoffTeams); let S2 = 1; while (S2 < pt) S2 *= 2; const nb = S2 - pt;
  const seeds = [...winners, ...rest].slice(0, pt).map(k => inp.T[k].rid);
  return bracketCheck(new Set(seeds), new Set(seeds.slice(0, nb)), pairsFrom(seeds, nb, inp.league.playoffReseed, null, pt), outcome(S));
}

// ---------------------------------------------------------------- grade
const G = { 'division rules': [], 'no divisions': [], 'divisions, no custom rule': [], 'rule mismatch': [] };
const s0 = { n: 0, field: 0, byes: 0, pairs: 0 }, pb = { n: 0, field: 0, byes: 0, pairs: 0 };
for (const S of seasons) {
  const inp = setup(S, 'equal'), hasDiv = inp.owners.some(k => inp.T[k].div);
  let group = !hasDiv ? 'no divisions' : S.rule ? 'division rules' : 'divisions, no custom rule';
  if (group === 'division rules') { const c = step0b(S, inp); s0.n++; s0.field += c.field; s0.byes += c.byes; s0.pairs += c.pairs; if (!c.field) group = 'rule mismatch'; }
  if (group === 'divisions, no custom rule' && Number(S.st.divisions) >= 2) { const c = partB(S, inp); pb.n++; pb.field += c.field; pb.byes += c.byes; pb.pairs += c.pairs; }
  const O = outcome(S), rows = [];
  for (let g = 3; g <= S.regEnd - 1; g++) {
    const r = playoffOdds.records(inp, g), asOf = { G: g, w: r.w, pf: r.pf, N: N_SIM };
    const m = playoffOdds({ ...inp, asOf }), base = playoffOdds.sim(inp, m, new Float64Array(m.n).fill(m.mean));
    const raw = playoffOdds({ ...setup(S, 'none'), rules: inp.rules, asOf }).base;
    inp.owners.forEach((k, i) => { const rid = inp.T[k].rid;
      rows.push({ left: m.left, y: [O.made.has(rid) ? 1 : 0, O.byes.has(rid) ? 1 : 0, O.champ === rid ? 1 : 0],
        p: [m.base.po[i], m.base.bye[i], m.base.title[i]].map(x => x / 100), b: [base.po[i], base.bye[i], base.title[i]].map(x => x / 100),
        q: [raw.po[i], raw.bye[i], raw.title[i]].map(x => x / 100) }); });
  }
  G[group].push({ season: Number(S.lg.season), rows });
}
const brier = (rows, key, j) => rows.reduce((a, r) => a + (r[key][j] - r.y[j]) ** 2, 0) / Math.max(1, rows.length);
const f4 = x => x.toFixed(4), pc = x => (Number.isFinite(x) ? `${x >= 0 ? '+' : ''}${(100 * x).toFixed(1)}%` : 'n/a (nothing to score)');
console.log(`LAB 59 (J8). index.html sha256 ${SHA}. ${SELFTEST ? 'SELF-TEST on made-up seasons (not evidence).' : 'Finished seasons reached through the built-in leagues\' chains.'}`);
console.log(`Model: the page's own code (po_core.mjs), the same Win Now for every team, ${N_SIM} seeded seasons, as of Week 3 to the second-to-last regular-season week; baseline: every team at the league mean.`);
console.log(`STEP 0 (b): custom division rules on the final standings reproduce Sleeper's playoff field in ${s0.field} of ${s0.n} seasons, bye teams in ${s0.byes} of ${s0.n}, round-1 pairings in ${s0.pairs} of ${s0.n}.`);
console.log('STEP 0 (c): ' + Object.entries(G).map(([k, v]) => `${k} ${v.length} league-seasons / ${v.reduce((a, s) => a + s.rows.length, 0)} team-weeks`).join('; '));
const LAB = ['playoffs', 'bye', 'title'];
const report = (name, list) => {
  if (!list.length) return;
  const all = list.flatMap(s => s.rows);
  const per = j => { const m = list.map(s => brier(s.rows, 'p', j)), b = list.map(s => brier(s.rows, 'b', j)); const mm = m.reduce((a, x) => a + x, 0) / m.length, bb = b.reduce((a, x) => a + x, 0) / b.length; return { mm, bb, beat: m.filter((x, i) => x < b[i]).length }; };
  console.log(`\n${name} (${list.length} league-seasons, ${all.length} team-weeks)`);
  LAB.forEach((lab, j) => { const e = per(j), pm = brier(all, 'p', j), pbb = brier(all, 'b', j), pq = brier(all, 'q', j);
    console.log(`  ${lab.padEnd(8)} equal-season Brier ${f4(e.mm)} vs records only ${f4(e.bb)}, skill ${pc(1 - e.mm / e.bb)}, beat it in ${e.beat} of ${list.length} | pooled ${f4(pm)} vs ${f4(pbb)}, skill ${pc(1 - pm / pbb)} | raw-PPG fallback, pooled skill ${pc(1 - pq / pbb)}`); });
  const bins = [[1, 3], [4, 7], [8, 11]].map(([lo, hi]) => { const r = all.filter(x => x.left >= lo && x.left <= hi); return `${lo}-${hi} left ${f4(brier(r, 'p', 0))} vs ${f4(brier(r, 'b', 0))} (${r.length})`; });
  console.log('  playoffs by games left: ' + bins.join('; '));
  const cb = [[0, .05], [.05, .2], [.2, .4], [.4, .6], [.6, .8], [.8, .95], [.95, 1.01]].map(([lo, hi]) => { const r = all.filter(x => x.p[0] >= lo && x.p[0] < hi); return r.length ? `${Math.round(100 * r.reduce((a, x) => a + x.p[0], 0) / r.length)}% -> ${Math.round(100 * r.reduce((a, x) => a + x.y[0], 0) / r.length)}% (${r.length})` : null; }).filter(Boolean);
  console.log('  playoffs calibration, said -> happened: ' + cb.join(', '));
};
// parity check first (the plan: before reading anything else)
const par = G['no divisions'].filter(s => s.season >= 2023 && s.season <= 2025), parAll = par.flatMap(s => s.rows);
const parSkill = parAll.length ? 1 - brier(parAll, 'p', 0) / brier(parAll, 'b', 0) : NaN;
console.log(`\nPARITY: no-division seasons 2023-2025: ${par.length} league-seasons (Dec 10: 6), pooled playoff skill ${Number.isFinite(parSkill) ? pc(parSkill) : 'n/a'} (Dec 10: +15.0%; tolerance 0.5 points) -> `
  + (!par.length ? 'nothing to compare' : par.length !== 6 ? 'different season count: compare counts only' : Math.abs(100 * parSkill - 15.0) <= 0.5 ? 'within tolerance' : 'OUTSIDE TOLERANCE: trace the difference before reading on'));
Object.entries(G).forEach(([k, v]) => report(k, v));
report('all', Object.values(G).flat());
console.log(`\nPART B: Sleeper's default division rule (winners first, then record > PF > higher PA) on final standings, leagues with 2+ divisions and no custom rule: `
  + (pb.n ? `field ${pb.field} of ${pb.n}, byes ${pb.byes} of ${pb.n}, round-1 pairings ${pb.pairs} of ${pb.n}` : 'no such season reachable'));

// ---------------------------------------------------------------- self-test data (made-up league, two linked seasons)
async function fakeApi() {
  const { buildLeague } = await import('../../../tests/site/fixture.mjs');
  const { L, body } = buildLeague(ROOT), A = '9000000001', B = '9000000002', C = '9000000003', out = {};
  const clone = x => JSON.parse(JSON.stringify(x));
  for (const [id, prev, divs] of [[A, B, 0], [B, null, 4], [C, null, 2]]) {
    const lg = clone(body[`/league/${L}`]); lg.league_id = id; lg.status = 'complete'; lg.previous_league_id = prev; lg.season = id === B ? '2024' : '2025';
    if (divs) lg.settings.divisions = divs;
    out[`league/${id}`] = lg;
    const ros = clone(body[`/league/${L}/rosters`]); if (divs) ros.forEach((r, i) => { r.settings.division = 1 + Math.floor(i / (12 / divs)); });
    out[`league/${id}/rosters`] = ros;
    for (let w = 1; w <= 14; w++) out[`league/${id}/matchups/${w}`] = clone(body[`/league/${L}/matchups/${w}`] || []);
  }
  if (!SELFTEST) return null;
  LR[B] = BUILT.DIV_BRACKET_RULES;   // self-test only: season B plays under the fixed-bracket rule
  // winners brackets from the page's own seeding on final standings (so step 0 (b) must pass); champion = seed 1
  for (const id of [A, B]) {
    const S = { lid: id, lg: out[`league/${id}`], st: out[`league/${id}`].settings, regEnd: 14, weeks: Array.from({ length: 14 }, (_, w) => out[`league/${id}/matchups/${w + 1}`]), rosters: out[`league/${id}/rosters`], wb: [], rule: id === B ? BUILT.DIV_BRACKET_RULES : null };
    const inp = setup(S, 'equal'), keys = inp.owners, { w, pf } = finalStandings(S, inp), div = keys.map(k => inp.T[k].div), rule = inp.rules;
    const idx = keys.map((_, i) => i).sort((a, b) => w[keys[b]] - w[keys[a]] || pf[keys[b]] - pf[keys[a]]);
    const pt = rule ? rule.bracket.length : 6, seeds = playoffSeeds(idx, pt, null, div, rule ? rule.bracket : null).map(i => inp.T[keys[i]].rid);
    const wb = [];
    if (rule) { for (let q = 0; q < 8; q += 2) wb.push({ r: 1, m: q / 2 + 1, t1: seeds[q], t2: seeds[q + 1], w: seeds[q] }); wb.push({ r: 2, m: 5, t1: seeds[0], t2: seeds[2], w: seeds[0] }, { r: 2, m: 6, t1: seeds[4], t2: seeds[6], w: seeds[4] }, { r: 3, m: 7, t1: seeds[0], t2: seeds[4], w: seeds[0], p: 1 }); }
    else { wb.push({ r: 1, m: 1, t1: seeds[3], t2: seeds[4], w: seeds[3] }, { r: 1, m: 2, t1: seeds[2], t2: seeds[5], w: seeds[2] }, { r: 2, m: 3, t1: seeds[0], t2: seeds[3], w: seeds[0] }, { r: 2, m: 4, t1: seeds[1], t2: seeds[2], w: seeds[1] }, { r: 3, m: 5, t1: seeds[0], t2: seeds[1], w: seeds[0], p: 1 }); }
    if (process.env.L59_BREAK && id === B) { const outsider = inp.T[keys[idx[keys.length - 1]]].rid; wb[0].t2 = outsider; }   // negative control: a team that missed
    out[`league/${id}/winners_bracket`] = wb;
  }
  { const S = { lid: C, lg: out[`league/${C}`], st: out[`league/${C}`].settings, regEnd: 14, weeks: Array.from({ length: 14 }, (_, w) => out[`league/${C}/matchups/${w + 1}`]), rosters: out[`league/${C}/rosters`], wb: [], rule: null };
    const inp = setup(S, 'equal'), keys = inp.owners, { w, pf, pa } = finalStandings(S, inp), cmp = (a, b) => w[b] - w[a] || pf[b] - pf[a] || pa[b] - pa[a];
    const byDiv = {}; keys.forEach(k => { (byDiv[inp.T[k].div] = byDiv[inp.T[k].div] || []).push(k); });
    const winners = Object.values(byDiv).map(g => g.slice().sort(cmp)[0]).sort(cmp), rest = keys.filter(k => !winners.includes(k)).sort(cmp);
    const sd = [...winners, ...rest].slice(0, 6).map(k => inp.T[k].rid);
    out[`league/${C}/winners_bracket`] = [{ r: 1, m: 1, t1: sd[3], t2: sd[4], w: sd[3] }, { r: 1, m: 2, t1: sd[2], t2: sd[5], w: sd[2] }, { r: 2, m: 3, t1: sd[0], t2: sd[3], w: sd[0] },
      { r: 2, m: 4, t1: sd[1], t2: sd[2], w: sd[1] }, { r: 3, m: 5, t1: sd[0], t2: sd[1], w: sd[0], p: 1 }]; }
  return async p => (p in out ? clone(out[p]) : null);
}
