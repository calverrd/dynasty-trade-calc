// Lab 62 Part B (PLAN.md, filed before this ran): the Auto adjustment's pull (ADJ_SHRINK_N, 25). Per league: the page's fit
// on its older uneven trades, the Auto strength at each pull, scored on its newer uneven trades. Pooled numbers only (the
// Actions log is public): no league id, name, team, user or per-league row.
// Usage: node scripts/backtests/lab62/l62b.mjs <repo root> <leagues.json from fetch_leagues.py>
//        node scripts/backtests/lab62/l62b.mjs <repo root> --selftest     (made-up leagues from the log's own trades; code check only)
import fs from 'fs'; import path from 'path'; import crypto from 'crypto';
import { loadPage, loadData, makeValuer, grid, bestOf, median } from './l62core.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), IN = process.argv[3], SELF = IN === '--selftest';
const page = loadPage(ROOT), D = loadData(ROOT, page), value = makeValuer(D, page);
const kDay = D.kdays[D.kdays.length - 1], fDay = D.fdays[D.fdays.length - 1];
const MIN_UNEVEN = 12, MIN_LEAGUES = 60, NB = 2000;   // the plan's (PLAN.md Part B)
const PULLS = [0, 5, 10, 25, 50, 100, 200, Infinity];
const STARTS = { ktc: [page.prior.ktc, 1.75], fc: [page.prior.fc] };   // shipped, and Part A's recommended KTC start (lab62a_out.txt)
const sha = crypto.createHash('sha256').update(page.src).digest('hex').slice(0, 16);

let doc;
if (SELF) {   // made-up leagues: the log's own trades dealt out at random into 80 groups (no real league structure)
  let s = 62; const rnd = () => (s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32;
  const leagues = Array.from({ length: 80 }, () => ({ ok: true, rows: [] }));   // self-test size: enough to clear the 60-league minimum after the 5 flagged
  for (const x of D.rows) leagues[Math.floor(rnd() * 80)].rows.push(x);
  // failure injection (CLAUDE.md rule 4): 5 of the 80 come in flagged as not read in full, and must be left out
  doc = { season: 'selftest', week: 0, rounds: 0, leagues: leagues.map((l, i) => ({ ok: i % 16 !== 3, rows: l.rows.sort((a, b) => a.t - b.t) })) };
} else {
  const raw = JSON.parse(fs.readFileSync(IN, 'utf8'));
  const toRow = r => ({ code: r[0], t: r[1], qb: r[2], tep: r[3] || 0, n: r[4], ppr: r[5], sides: r[7] });   // trade_row's layout
  doc = { ...raw, leagues: raw.leagues.map(l => ({ ok: l.ok, rows: l.rows.map(toRow) })) };
}

// Step 0 (parse): trades in the log's months that are also in the log, by the crawler's one-way code
if (!SELF) {
  const codes = new Set(); let lo = Infinity, hi = 0;
  for (const f of fs.readdirSync(path.join(ROOT, 'data/trades')).filter(x => /^\d{4}-\d{2}\.json$/.test(x))) {
    const r = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/trades', f), 'utf8')), F = r.fields.indexOf('id'), T = r.fields.indexOf('t');
    for (const x of r.rows) { codes.add(x[F]); lo = Math.min(lo, x[T]); hi = Math.max(hi, x[T]); } }
  const inSpan = doc.leagues.flatMap(l => l.rows).filter(x => x.t >= lo && x.t <= hi), found = inSpan.filter(x => codes.has(x.code)).length;
  console.log(`Step 0 (parse): ${found} of ${inSpan.length} fetched trades inside the log's dates are in the log (${(100 * found / Math.max(1, inSpan.length)).toFixed(1)}%; the plan needs 95%).`);
  if (found < 0.95 * inSpan.length) { console.log('Step 0 failed: no test.'); process.exit(1); }
}

const now = doc.leagues.reduce((m, l) => l.rows.reduce((mm, x) => Math.max(mm, x.t), m), 0);
const since = now - 120 * 86400;
const G = grid(page.pageGridMax);
const fitOf = (set, src) => bestOf(G.map(k => median(set.map(z => page.evalValues(z.v[src].a, z.v[src].b, k, z.v[src].vmax).gapPct))), G).k;
const autoK = (start, fit, u, N) => N === Infinity ? start : N === 0 ? fit : Math.round((start + (fit - start) * u / (u + N)) * 100) / 100;   // autoAdjFor's rounding
const scoreAt = (set, src, k) => median(set.map(z => page.evalValues(z.v[src].a, z.v[src].b, k, z.v[src].vmax).gapPct));

const per = [];   // per league: { ktc: { [start]: [score by pull] }, fc: ... }   (kept in memory, never printed)
let counted = 0, short = 0, partial = 0;
for (const lg of doc.leagues) {
  if (!lg.ok) { partial++; continue; }   // a week failed to load: its trades would bend the time split (set before any run; Gemini's review)
  // the page's fit set, valued by both sources (a trade must be usable for both, so KTC and FantasyCalc score the same trades)
  const un = [];
  for (const x of lg.rows) {
    if (x.t < since || x.sides.length !== 2) continue;
    const vk = value(x, 'ktc', kDay), vf = value(x, 'fc', fDay); if (!vk || !vf) continue;
    if (vk.pieces[0] === vk.pieces[1]) continue;
    un.push({ t: x.t, v: { ktc: vk, fc: vf } });
  }
  if (un.length < MIN_UNEVEN) { short++; continue; }
  counted++;
  un.sort((a, b) => a.t - b.t); const h = Math.floor(un.length / 2), older = un.slice(0, h), newer = un.slice(h);
  const row = {};
  for (const src of ['ktc', 'fc']) { const fit = fitOf(older, src); row[src] = {};
    for (const st of STARTS[src]) row[src][st] = PULLS.map(N => scoreAt(newer, src, autoK(st, fit, older.length, N))); }
  per.push(row);
}
console.log(`Lab 62 Part B${SELF ? ' SELFTEST (made-up leagues; numbers mean nothing)' : ''}. index.html ${sha}; values of ${kDay} (KTC) / ${fDay} (FantasyCalc); ` +
  `season ${doc.season}, weeks 1-${doc.rounds}; trades from ${new Date(since * 1000).toISOString().slice(0, 10)} to ${new Date(now * 1000).toISOString().slice(0, 10)}.`);
console.log(`Leagues: ${doc.leagues.length} sampled; ${partial} left out (a week failed to load); ${counted} with ${MIN_UNEVEN}+ uneven trades usable by both sources; ${short} with fewer.`);
if (counted < MIN_LEAGUES) { console.log(`Fewer than ${MIN_LEAGUES} leagues: no test (PLAN.md).`); process.exit(0); }

let seed = 62; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32;   // a fixed seed so a rerun repeats
const mean = a => a.reduce((s, v) => s + v, 0) / a.length;
const i25 = PULLS.indexOf(25), res = {};
for (const src of ['ktc', 'fc']) for (const st of STARTS[src]) {
  const M = per.map(r => r[src][st]), n = M.length;
  const pooled = PULLS.map((_, j) => mean(M.map(m => m[j])));
  const diffs = PULLS.map((_, j) => M.map(m => m[j] - m[i25]));
  const ci = diffs.map(d => { const bs = []; for (let r = 0; r < NB; r++) { let s = 0; for (let i = 0; i < n; i++) s += d[Math.floor(rnd() * n)]; bs.push(s / n); } bs.sort((p, q) => p - q); return [bs[49], bs[1949]]; });
  res[`${src}${st}`] = { pooled, ci, n };
  console.log(`${src === 'ktc' ? 'KTC' : 'FantasyCalc'}, start x${st.toFixed(2)}${st === page.prior[src] ? ' (shipped)' : ' (Part A\'s recommendation)'}: mean of each league's newer-half median gap, by pull:`);
  console.log('  ' + PULLS.map((N, j) => `${N === Infinity ? 'start only' : N === 0 ? 'fit only' : 'N ' + N} ${pooled[j].toFixed(2)}%` +
    (j === i25 ? ' (shipped)' : ` (vs 25: ${(pooled[j] - pooled[i25]) >= 0 ? '+' : ''}${(pooled[j] - pooled[i25]).toFixed(2)}, 95% ${ci[j][0].toFixed(2)} to ${ci[j][1].toFixed(2)})`)).join(' | '));
}
// Pass rule (PLAN.md): the pull with the best mean of the two sources' pooled scores (shipped starts); 25 changes only if that
// pull's difference from 25 has a 95% interval below 0 for KTC and for FantasyCalc
const K = res[`ktc${page.prior.ktc}`], F = res[`fc${page.prior.fc}`];
const both = PULLS.map((_, j) => (K.pooled[j] + F.pooled[j]) / 2), bj = both.indexOf(Math.min(...both));
const Nb = PULLS[bj], label = Nb === Infinity ? 'start only' : Nb === 0 ? 'fit only' : `N ${Nb}`;
console.log(`Pass rule: best pull on the two sources' mean (shipped starts) = ${label} (${both[bj].toFixed(2)}%; 25: ${both[i25].toFixed(2)}%).`);
if (bj === i25) console.log('  -> keep 25 (it is the best).');
else if (K.ci[bj][1] < 0 && F.ci[bj][1] < 0) console.log(`  -> recommend ${label}: its difference from 25 is below 0 for both sources (KTC ${K.ci[bj].map(z => z.toFixed(2)).join(' to ')}, FantasyCalc ${F.ci[bj].map(z => z.toFixed(2)).join(' to ')}).`);
else console.log(`  -> keep 25: ${label}'s difference interval isn't below 0 for both sources (KTC ${K.ci[bj].map(z => z.toFixed(2)).join(' to ')}, FantasyCalc ${F.ci[bj].map(z => z.toFixed(2)).join(' to ')}).`);
if (SELF) {   // the self-test's own checks (CLAUDE.md rule 4)
  const injected = doc.leagues.filter(l => !l.ok).length, fails = [];
  if (partial !== injected || counted + short + partial !== doc.leagues.length) fails.push(`flagged leagues: ${injected} injected, ${partial} left out`);
  for (const [key, r] of Object.entries(res)) if (new Set(r.pooled.map(x => x.toFixed(6))).size < PULLS.length) fails.push(`${key}: some pulls give the same score`);   // all 8 must differ (Gemini's note)
  console.log(fails.length ? `SELFTEST FAILED: ${fails.join('; ')}` : `SELFTEST checks: the ${injected} flagged leagues were left out; every pull changes the score.`);
  if (fails.length) process.exit(1);
}
