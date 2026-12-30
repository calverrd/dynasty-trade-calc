// Lab 61 R44 (PLAN.md, its R44 section and amendment, filed before this ran): the page's team types (teamArchetype, NUMBERS.md
// N94) graded on finished seasons of the built-in leagues' previous_league_id chains. Runs in GitHub Actions (Sleeper's API);
// prints pooled numbers only: no league id, name, team, user or per-league row.
// Usage: node scripts/backtests/lab61/r44.mjs <DynastyProcess data clone> LEAGUE_ID [LEAGUE_ID ...]
//        node scripts/backtests/lab61/r44.mjs --selftest      (made-up seasons from tests/site/fixture.mjs; code check only)
import fs from 'fs'; import path from 'path'; import crypto from 'crypto'; import { execFileSync } from 'child_process'; import { fileURLToPath } from 'url';
import { loadCore } from '../playoff_odds/po_core.mjs';
import { parseCsv } from '../../update-ktc.mjs';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.resolve(HERE, '../../..');
const HTML = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8'), SHA = crypto.createHash('sha256').update(HTML).digest('hex').slice(0, 16);
const SELFTEST = process.argv.includes('--selftest'), DP = SELFTEST ? null : path.resolve(process.argv[2]);
const playoffOdds = loadCore(HTML);
const NB = 2000, MIN_LABELLED = 60, BETTER = 5, COVER = 0.8, CHECKS = [4, 5, 6, 7, 8, 9, 10];   // the plan's (PLAN.md R44 + its three amendments)
// DynastyProcess snapshot dates: Week 1 on or before Sep 7; after Week N on or before Sep 7 + 7N days (after Week 4: Oct 5)
const dateAt = (y, N) => new Date(Date.UTC(y, 8, 7 + 7 * N)).toISOString().slice(0, 10);

// ---------------------------------------------------------------- the page's code, verbatim
const grab = s => { const i = HTML.indexOf(s); if (i < 0) throw new Error('index.html: missing ' + s); let d = 0, j = HTML.indexOf('{', i);
  for (; j < HTML.length; j++) { if (HTML[j] === '{') d++; else if (HTML[j] === '}' && !--d) break; } return HTML.slice(i, j + 1); };
const SOLVE = grab('function solveLineup('), ARCH = grab('function teamArchetype(');
const VALID = JSON.parse(HTML.match(/const validSlots = (\[[^\]]*\]);/)[1].replace(/'/g, '"'));   // fetchSleeperLeagueMeta's
// the four win% lines (N94), each found exactly once; a variant moves one of them
const LINES = { c58: ['wp >= 0.58)', 0.58], c50: ['wp >= 0.5 && pctRank <= 0.25', 0.5], r36: ['wp <= 0.36)', 0.36], r42: ['wp <= 0.42 && pctRank >= 0.65', 0.42] };
for (const [k, [pat]] of Object.entries(LINES)) if (ARCH.split(pat).length !== 2) throw new Error(`teamArchetype changed: ${k}`);
function archFor(variant) {   // variant: { line: 'c58', to: 0.55 } or null (shipped)
  let src = ARCH;
  if (variant) { const [pat, from] = LINES[variant.line]; src = src.replace(pat, pat.replace(String(from), String(variant.to))); }
  // HAS_RDV: history has no redraft values, so the page's dynasty-value path (amendment); longOut is only read on the other path
  return (T, owners, activeLeague, P, V) => new Function('T', 'owners', 'activeLeague', 'P', 'V',
    `let ARCH_CACHE = {}; const HAS_RDV = () => false; const longOut = () => false, DRAFT_DUE = null;\n${SOLVE}\n${src}\nreturn teamArchetype;`)(T, owners, activeLeague, P, V);
}
// each line ±3 points, except the 50% line's move down: no record lands in 47-50% (third amendment), so 44% (4-5 after 9 games)
const VARIANTS = [null, { line: 'c58', to: 0.55 }, { line: 'c58', to: 0.61 }, { line: 'c50', to: 0.44 }, { line: 'c50', to: 0.53 },
  { line: 'r36', to: 0.33 }, { line: 'r36', to: 0.39 }, { line: 'r42', to: 0.39 }, { line: 'r42', to: 0.45 }];
// Every move must be able to change a label: some win% a team can have after one of the graded weeks must lie between the
// shipped line and the moved one, ties aside (CLAUDE.md rule 4). Checked apart for leagues without median games (W of N games)
// and with them (W of 2N results), so a move that only one kind of league can trigger fails too (Gemini's note).
const reachable = (v, perWeek) => { const from = LINES[v.line][1], lo = Math.min(from, v.to), hi = Math.max(from, v.to), ge = v.line[0] === 'c', out = [];
  for (const N of CHECKS) { const G = perWeek * N; for (let w = 0; w <= G; w++) { const wp = w / G; if (ge ? (wp >= lo && wp < hi) : (wp > lo && wp <= hi)) out.push(`${w}/${G}`); } }
  return out; };
const vName = v => v ? `${v.line[0] === 'c' ? 'Contender' : 'Rebuild'} ${Math.round(LINES[v.line][1] * 100)}% -> ${Math.round(v.to * 100)}%` : 'shipped';
{ const dead = VARIANTS.filter(v => v && (!reachable(v, 1).length || !reachable(v, 2).length));
  if (dead.length) { console.log(`Grid check FAILED: no possible win% between the lines, in leagues without median games or with them, for ${dead.map(v => vName(v)).join(', ')}.`); process.exit(1); } }

// ---------------------------------------------------------------- data
let get, valuesAt;
if (SELFTEST) ({ get, valuesAt } = await fakeData());
else {
  get = async p => { for (let a = 0; a < 3; a++) { const r = await fetch(`https://api.sleeper.app/v1/${p}`, { headers: { 'User-Agent': 'r44-backtest' } });
      if (r.status === 404) return null; if (r.ok) return r.json(); await new Promise(res => setTimeout(res, 1500 * (a + 1))); }
    throw new Error('Sleeper API kept failing'); };   // no path printed: it carries a league id
  const git = (...a) => execFileSync('git', ['-C', DP, ...a], { encoding: 'utf8', maxBuffer: 1 << 28 });
  const idsNow = parseCsv(git('show', 'HEAD:files/db_playerids.csv'));
  const cache = {};
  valuesAt = date => {   // DynastyProcess: the last values-players.csv on or before the date; sleeper id -> { v1, v2 }
    if (date in cache) return cache[date];   // a cached null (no values that date) counts too
    const sha = git('log', '-1', '--format=%H', `--before=${date}T23:59:59Z`, '--', 'files/values-players.csv').trim(); if (!sha) return (cache[date] = null);
    const when = git('log', '-1', '--format=%ad', '--date=short', sha).trim();
    const vals = parseCsv(git('show', `${sha}:files/values-players.csv`)), H = vals[0], iF = H.indexOf('fp_id'), i1 = H.indexOf('value_1qb'), i2 = H.indexOf('value_2qb');
    if (iF < 0 || i1 < 0 || i2 < 0) return (cache[date] = null);   // before mid-2020 the file held rankings only (no values, no ids): no values
    let ids; try { ids = parseCsv(git('show', `${sha}:files/db_playerids.csv`)); } catch (e) { ids = idsNow; }
    const fpToSl = new Map();
    for (const tbl of [ids, idsNow]) { const h = tbl[0], s = h.indexOf('sleeper_id'), f = h.indexOf('fantasypros_id');
      for (const r of tbl.slice(1)) if (r[s] && r[s] !== 'NA' && r[f] && r[f] !== 'NA' && !fpToSl.has(r[f])) fpToSl.set(r[f], r[s]); }
    const out = new Map(); for (const r of vals.slice(1)) { const sl = fpToSl.get(r[iF]); if (sl) out.set(String(sl), { v1: Number(r[i1]) || 0, v2: Number(r[i2]) || 0 }); }
    return (cache[date] = { when, map: out, rows: vals.length - 1 });
  };
}
async function loadSeason(lid) {
  const lg = await get(`league/${lid}`); if (!lg) return null;
  const st = lg.settings || {}, regEnd = (Number(st.playoff_week_start) || 15) - 1;
  const done = lg.status === 'complete', wk = {};
  for (let w = 1; w <= (done ? regEnd : 5); w++) if (done || w === 5) wk[w] = (await get(`league/${lid}/matchups/${w}`)) || [];
  const weeks = done ? Array.from({ length: regEnd }, (_, i) => wk[i + 1]) : [];
  return { lid: String(lid), lg, st, regEnd, wk, weeks, done, rosters: (await get(`league/${lid}/rosters`)) || [] };
}
const starts = SELFTEST ? ['9000000101', '9000000201'] : process.argv.slice(3).filter(a => /^\d+$/.test(a));
const seasons = [], taken = new Set(), nextOf = new Map();
for (const s0 of starts) {
  let id = s0, later = null; const seen = new Set();
  while (id && !seen.has(String(id))) { seen.add(String(id)); const S = await loadSeason(id); if (!S) break;
    if (later) nextOf.set(S.lid, later);
    if (S.done && !taken.has(S.lid)) { taken.add(S.lid); seasons.push(S); }
    later = S; id = S.lg.previous_league_id; }
}

// ---------------------------------------------------------------- one checkpoint of one season
function leagueMeta(S) {
  const rp = S.lg.roster_positions || [], slots = rp.filter(s => VALID.includes(s)), n = Number(S.lg.total_rosters) || S.rosters.length;
  const isSf = slots.includes('SUPER_FLEX') || slots.filter(s => s === 'QB').length >= 2;
  const qbSlots = slots.filter(s => s === 'QB' || s === 'SUPER_FLEX').length || (isSf ? 2 : 1);   // startingQbCount
  return { slots: slots.length ? slots : ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX'], median: Number(S.st.league_average_match) === 1, n, sf: isSf || n * qbSlots >= 20 };   // useSfValues (Auto)
}
const rosterAt = (S, w) => { const m = {}; for (const x of S.wk[w] || []) m[String(x.roster_id)] = (x.players || []).map(String); return m; };   // that week's matchup roster
function valueMap(vals, sf) { const V = {}, P = {}; if (vals) for (const [id, v] of vals.map) { V[id] = sf ? v.v2 : v.v1; } return { V, P }; }
function inputs(S) {   // po_core's record input, as Lab 59's setup()
  const keys = S.rosters.map(r => String(r.roster_id)), T = {};
  S.rosters.forEach(r => { T[String(r.roster_id)] = { r: '0-0', pf: 0, mpf: 0, div: Number(r.settings?.division) || 0, rid: r.roster_id }; });
  const meta = leagueMeta(S);
  return { league: { id: S.lid, season: S.lg.season, playoffTeams: Number(S.st.playoff_teams) || 6, playoffType: Number(S.st.playoff_round_type) || 0,
    playoffReseed: Number(S.st.playoff_seed_type) === 1, median: meta.median, draftOrder: '' }, owners: keys, T, data: { weeks: S.weeks, regEnd: S.regEnd, state: null }, rules: null, winNow: {} };
}
function label(S, N, variant, ctx) {   // N = games played (0 = Week 1) -> { [rosterKey]: 'contender' | 'rebuild' | 'retool' }
  const meta = leagueMeta(S), ids = rosterAt(S, N + 1), keys = Object.keys(ids); if (keys.length < 4) return null;
  const T = {}, P = {}; const { V } = valueMap(ctx.vals, meta.sf);
  for (const k of keys) { T[k] = { r: N ? ctx.rec[k] : '0-0', ids: ids[k] }; for (const id of ids[k]) P[id] = { id, pos: ctx.pos[id] || '', pick: false }; }
  const arch = archFor(variant)(T, keys, { slots: meta.slots, median: meta.median }, P, V), out = {};
  for (const k of keys) out[k] = arch(k).archetype;
  return out;
}

// ---------------------------------------------------------------- grade every season
const pos = SELFTEST ? (await fakeData()).pos : await sleeperPositions();
const units = [];   // one per team-season and checkpoint: { ck (games: 0 = Week 1), ts (team-season), ls (league-season), labels: [by variant], top, rising }
let step0 = { same: 0, n: 0 }; const years = {}; let noValues = 0, tsN = 0;
const irTaxi = { ir: 0, irIn: 0, taxi: 0, taxiIn: 0 };   // are IR / taxi players in Sleeper's matchup rosters? (pooled diagnostic)
seasons.forEach((S, si) => {
  const inp = inputs(S), keys = inp.owners, n = keys.length, y = Number(S.lg.season);
  const fin = playoffOdds.records(inp, S.regEnd), order = keys.slice().sort((a, b) => fin.w[b] - fin.w[a] || fin.pf[b] - fin.pf[a]);
  const rank = Object.fromEntries(order.map((k, i) => [k, i + 1]));
  // Step 0: the page's records against Sleeper's own season record (wins incl. median games)
  for (const r of S.rosters) { step0.n++; if (Math.abs((fin.w[String(r.roster_id)] || 0) - (Number(r.settings?.wins) || 0) - 0.5 * (Number(r.settings?.ties) || 0)) < 1e-9) step0.same++; }
  const per = inp.league.median ? 2 : 1;
  { const last = rosterAt(S, S.regEnd); for (const r of S.rosters) { const inM = new Set(last[String(r.roster_id)] || []);   // final rosters vs the last regular-season week
      for (const id of r.reserve || []) { irTaxi.ir++; if (inM.has(String(id))) irTaxi.irIn++; } for (const id of r.taxi || []) { irTaxi.taxi++; if (inM.has(String(id))) irTaxi.taxiIn++; } } }
  if (!valuesAt(dateAt(y, 0)) || !valuesAt(dateAt(y, 4))) { noValues++; return; }
  years[y] = (years[y] || 0) + 1;
  // Rebuild's "value rising": share of league roster value, Week 5 next season vs Week 5 this season, same roster id
  const share = (SS, vals) => { if (!vals) return null; const { V } = valueMap(vals, leagueMeta(SS).sf), ro = rosterAt(SS, 5), tot = {}; let all = 0;
    for (const [k, ids] of Object.entries(ro)) { tot[k] = ids.reduce((s, id) => s + (V[id] || 0), 0); all += tot[k]; } return all ? Object.fromEntries(Object.entries(tot).map(([k, v]) => [k, v / all])) : null; };
  const nx = nextOf.get(S.lid), now5 = share(S, valuesAt(dateAt(y, 4))), next5 = nx ? share(nx, valuesAt(dateAt(Number(nx.lg.season), 4))) : null;
  const tsOf = {}; keys.forEach(k => { tsOf[k] = tsN++; });
  for (const N of [0, ...CHECKS.filter(c => c + 1 <= S.regEnd)]) {
    const r = N ? playoffOdds.records(inp, N) : null, rec = r ? Object.fromEntries(keys.map(k => [k, `${r.w[k]}-${N * per - r.w[k]}-0`])) : null;   // wins may hold half a tie
    const ctx = { vals: valuesAt(dateAt(y, N)), rec, pos }, labs = VARIANTS.map(v => (!N && v) ? null : label(S, N, v, ctx));
    if (!labs[0]) continue;
    for (const k of Object.keys(labs[0])) units.push({ ck: N, ts: tsOf[k], ls: si, labels: labs.map(l => l ? l[k] : null), top: rank[k] <= n / 2,
      rising: next5 && now5 && next5[k] != null && now5[k] != null ? next5[k] > now5[k] : null });
  }
});

// ---------------------------------------------------------------- report
const ys = Object.keys(years).sort();
console.log(`R44 team types${SELFTEST ? ' SELFTEST (made-up seasons; numbers mean nothing)' : ''}. index.html ${SHA}. ${seasons.length} finished league-seasons found` +
  `${noValues ? ` (${noValues} before DynastyProcess's value history, mid-2020, left out)` : ''}; graded ${ys.length ? `${ys[0]}-${ys[ys.length - 1]}` : 'none'}: ${ys.map(y => `${y} ${years[y]}`).join(', ')}.`);
console.log(`Step 0: the page's records match Sleeper's season wins for ${step0.same} of ${step0.n} team-seasons${step0.n && step0.same < 0.95 * step0.n ? ' -- under 95%: no test' : ''}.`);
if (step0.n && step0.same < 0.95 * step0.n) process.exit(1);
console.log(`Matchup rosters (last regular-season week) hold ${irTaxi.irIn} of ${irTaxi.ir} players on IR and ${irTaxi.taxiIn} of ${irTaxi.taxi} on taxi at season's end (a rough check: a player moved to IR after the regular season counts as missing; the runner, like the page's dynasty path, counts every player listed).`);
if (!SELFTEST && ys.length) { const v = valuesAt(dateAt(Number(ys[0]), 0)); console.log(`Values: DynastyProcess snapshots on or before Sep 7 + 7 days a week (first used: ${v ? v.when : '-'}).`); }
const right = (u, lab) => lab === 'contender' ? u.top : lab === 'rebuild' ? (!u.top || u.rising === true) : null;
const rate = (us, vi, lab) => { let a = 0, b = 0; for (const u of us) if (u.labels[vi] === lab) { b++; if (right(u, lab)) a++; } return { n: b, r: b ? 100 * a / b : NaN }; };
let seed = 44; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32;   // a fixed seed so a rerun repeats
const shippedLine = (us, title) => {
  const cnt = lab => us.filter(u => u.labels[0] === lab).length, c = rate(us, 0, 'contender'), r = rate(us, 0, 'rebuild');
  const rb = us.filter(u => u.labels[0] === 'rebuild'), bottom = rb.filter(u => !u.top).length, withNext = rb.filter(u => u.rising != null), rose = withNext.filter(u => u.rising).length;
  console.log(`${title}: ${us.length} labels; Contender ${cnt('contender')}, Rebuild ${cnt('rebuild')}, Retool ${cnt('retool')}. Contenders finished top half ${c.r.toFixed(1)}%; ` +
    `Rebuilds right ${r.r.toFixed(1)}% (bottom half ${(100 * bottom / Math.max(1, rb.length)).toFixed(1)}%; value share rose by next Week 5 ${(100 * rose / Math.max(1, withNext.length)).toFixed(1)}% of ${withNext.length} with a next season); ` +
    `Retools finished top half ${(100 * us.filter(u => u.labels[0] === 'retool' && u.top).length / Math.max(1, cnt('retool'))).toFixed(1)}%.`);
};
console.log('');
shippedLine(units.filter(u => u.ck === 0), 'Week 1 (lineup rules only; reported, no test)');
for (const N of CHECKS) { const us = units.filter(u => u.ck === N); if (us.length) shippedLine(us, `After Week ${N} (reported)`); }
const pooled = units.filter(u => u.ck > 0);
console.log(`\n== Pooled, after Weeks ${CHECKS.join(' / ')} (the pass rule): ${pooled.length} labels from ${new Set(pooled.map(u => u.ts)).size} team-seasons in ${new Set(pooled.map(u => u.ls)).size} league-seasons.`);
shippedLine(pooled, 'Shipped');
const deadInData = [];
VARIANTS.forEach((v, vi) => { if (!v) return;
  const us = pooled, lab = v.line[0] === 'c' ? 'contender' : 'rebuild', a = rate(us, vi, lab), b = rate(us, 0, lab), d = a.r - b.r;
  const tsLabelled = new Set(us.filter(u => u.labels[0] === lab).map(u => u.ts)).size;
  const boot = key => { const groups = Object.values(us.reduce((m, u) => ((m[u[key]] = m[u[key]] || []).push(u), m), {})), out = [];
    for (let i = 0; i < NB; i++) { const s = []; for (let j = 0; j < groups.length; j++) s.push(...groups[Math.floor(rnd() * groups.length)]); const x = rate(s, vi, lab).r - rate(s, 0, lab).r; if (Number.isFinite(x)) out.push(x); }
    out.sort((p, q) => p - q); return out.length ? [out[Math.floor(0.025 * out.length)], out[Math.min(out.length - 1, Math.floor(0.975 * out.length))]] : [NaN, NaN]; };   // a resample with no such label is skipped
  const [l1, h1] = boot('ts'), [l2, h2] = boot('ls'), cover = a.n / Math.max(1, b.n), moved = us.filter(u => u.labels[vi] !== u.labels[0]).length;
  if (!moved) deadInData.push(vName(v));
  const pass = tsLabelled >= MIN_LABELLED && d >= BETTER && l1 > 0 && cover >= COVER;
  console.log(`  ${vName(v)}: right ${a.r.toFixed(1)}% (${a.n} labels) vs shipped ${b.r.toFixed(1)}% (${b.n}; ${tsLabelled} team-seasons): ${d >= 0 ? '+' : ''}${d.toFixed(1)} points, ` +
    `95% ${l1.toFixed(1)} to ${h1.toFixed(1)} by team-season (${l2.toFixed(1)} to ${h2.toFixed(1)} by league-season); labels ${(100 * cover).toFixed(0)}% as many, ${moved} moved -> ` +
    `${tsLabelled < MIN_LABELLED ? `no test (under ${MIN_LABELLED} team-seasons labelled)` : pass ? 'PASSES' : 'keep'}`);
});
console.log('Pass rule (PLAN.md): 5+ points better, 95% interval by team-season above 0, 80%+ as many labels, 60+ team-seasons labelled.');
if (deadInData.length) console.log(`Note: no label moved for ${deadInData.join(', ')} in these seasons (reachable in principle; no team sat between the lines).`);
if (SELFTEST) {   // the self-test's own checks (CLAUDE.md rule 4): every move moves a label; a season with no values is left out
  const fails = [...(deadInData.length ? [`moves that moved nothing: ${deadInData.join(', ')}`] : []), ...(noValues === 1 ? [] : [`expected 1 season without values left out, got ${noValues}`])];
  console.log(fails.length ? `SELFTEST FAILED: ${fails.join('; ')}` : 'SELFTEST checks: every move moved a label; the season without values was left out.');
  if (fails.length) process.exit(1);
}

// ---------------------------------------------------------------- helpers
async function sleeperPositions() {   // player id -> position, from Sleeper's player list (the page reads positions the same way)
  const all = await get('players/nfl') || {}, out = {}; for (const [id, p] of Object.entries(all)) { const ps = p.fantasy_positions || [p.position];
    out[id] = ['QB', 'RB', 'WR', 'TE'].find(x => p.position === x) || ['QB', 'RB', 'WR', 'TE'].find(x => (ps || []).includes(x)) || p.position || ''; }
  return out;
}
async function fakeData() {   // three made-up seasons of one made-up league, plus the current one; values from ktc.json, nudged by season
  const { buildLeague } = await import('../../../tests/site/fixture.mjs');
  const { L, body } = buildLeague(ROOT), clone = x => JSON.parse(JSON.stringify(x)), out = {};
  const ids = [['9000000101', '9000000102', '2026', 'in_season'], ['9000000102', '9000000103', '2025', 'complete'], ['9000000103', '9000000104', '2024', 'complete'],
    ['9000000104', null, '2019', 'complete'], ['9000000201', null, '2025', 'complete']];   // 2019: before the value history, so it must be left out
  ids.forEach(([id, prev, season, status], j) => {
    const lg = clone(body[`/league/${L}`]); Object.assign(lg, { league_id: id, previous_league_id: prev, season, status }); out[`league/${id}`] = lg;
    out[`league/${id}/rosters`] = clone(body[`/league/${L}/rosters`]);
    for (let w = 1; w <= 14; w++) { const m = clone(body[`/league/${L}/matchups/${w}`] || []);   // rotate scores by season so standings differ
      if (j) m.forEach(x => { x.points = Math.round((x.points + 7 * j * (x.roster_id % 5)) * 100) / 100; }); out[`league/${id}/matchups/${w}`] = m; }
    // the season's own record, from the same matchups (so Step 0 must pass)
    const T = {}; out[`league/${id}/rosters`].forEach(r => { T[String(r.roster_id)] = { w: 0, l: 0 }; });
    for (let w = 1; w <= 14; w++) { const by = {}; out[`league/${id}/matchups/${w}`].forEach(x => (by[x.matchup_id] = by[x.matchup_id] || []).push(x));
      Object.values(by).forEach(([a, b]) => { if (!b) return; const [W, Lz] = a.points >= b.points ? [a, b] : [b, a]; T[W.roster_id].w++; T[Lz.roster_id].l++; }); }
    out[`league/${id}/rosters`].forEach(r => { r.settings.wins = T[String(r.roster_id)].w; r.settings.losses = T[String(r.roster_id)].l; r.settings.ties = 0; });
  });
  const ktc = JSON.parse(fs.readFileSync(path.join(ROOT, 'ktc.json'), 'utf8')).players.filter(p => p.sleeperId);
  const pos = Object.fromEntries(ktc.map(p => [String(p.sleeperId), p.position]));
  const valuesAt = date => { const y = Number(date.slice(0, 4)), map = new Map(); if (y < 2020) return null;   // as the real file before mid-2020
    ktc.forEach((p, i) => map.set(String(p.sleeperId), { v1: Math.round((p.oneQBValues?.value || 0) * (1 + 0.05 * ((i + y) % 7 - 3))), v2: Math.round((p.superflexValues?.value || 0) * (1 + 0.05 * ((i + y) % 7 - 3))) }));
    return { when: date, map, rows: ktc.length }; };
  return { get: async p => (p in out ? clone(out[p]) : null), valuesAt, pos };
}
