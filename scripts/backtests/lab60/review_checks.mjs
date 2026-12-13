// Lab 60 checks ADDED AFTER LOOKING (Gemini's review, Dec 13): (1) the implied-multiplier intervals at the plan's 2,000
// resamples (lab60.mjs's impliedCI used 300, an unlogged deviation); (2) Part B on trades with the same number of pieces
// on each side (no consolidation effect), and on 24- vs 32-team leagues; (3) the review's other checks: Part B with the
// value adjustment at half strength (k 0.5), Part B split by whether a trade has a pick past the priced rounds (the
// decay's job) or not (the discount's job only), and the consolidation control in 24/32-team leagues. Same code as lab60.mjs.
// Usage: node scripts/backtests/lab60/review_checks.mjs [repo root] [parts]   (run on the inputs at commit 674111d to match lab60_out.txt)
// parts: any of 1p (primary intervals), 1s (Sep-Dec intervals), 2 (subsets), 3 (review checks); default all, in that
// order. Parts 1p and 1s share one random stream, so the reference output (review_checks_out.txt) is the default run.
import fs from 'fs'; import path from 'path';
const ROOT = path.resolve(process.argv[2] || '.'), PARTS = (process.argv[3] || '1p,1s,2,3').split(',');
let code = fs.readFileSync(path.join(ROOT, 'scripts/backtests/lab60/lab60.mjs'), 'utf8').split('const start = Date.UTC(2026, 10, 23) / 1000;')[0];
// The third swap only adds a cache around pickPrice (same function, same inputs, same values; it draws no random numbers),
// because pickPrice rebuilds the FantasyCalc pick table on every call and 2,000 resamples x 40 search steps made the
// Sep-Dec run take hours. Check: the primary intervals match the run without the cache digit for digit (README).
for (const [a, b] of [['for (let i = 0; i < 300; i++)', 'for (let i = 0; i < 2000; i++)'], ['return [ms[7], ms[292]];', 'return [ms[49], ms[1949]];'],
  ['const pickPrice = (S, day, fmt, n, year, rd) => {', 'const pcache = new Map(), pickPrice = (S, day, fmt, n, year, rd) => { const key = [S.leg, S.P === P06 ? 0.6 : 0.83, S.lm, day, fmt, n, year, rd].join(); if (!pcache.has(key)) pcache.set(key, pickPrice0(S, day, fmt, n, year, rd)); return pcache.get(key); };\nconst pickPrice0 = (S, day, fmt, n, year, rd) => {'],
  ['const ev = evalValues(sideVals[0], sideVals[1], 1.0, 9999);', 'const ev = evalValues(sideVals[0], sideVals[1], KSTR, 9999);']]) {
  if (!code.includes(a)) throw new Error('lab60.mjs changed: ' + a); code = code.replace(a, b); }
const run = new Function('fs', 'path', 'crypto', 'process', 'PARTS', 'let KSTR = 1.0;\n' + code.replace(/^import .*$/gm, '') + `
const start = Date.UTC(2026, 10, 23) / 1000, all = () => true;
const deep = x => x.n >= 24 && x.sides.length === 2 && x.sides.some(s => s[1].length);
const Bp = rows.filter(x => x.t >= start && deep(x)), Bs = rows.filter(x => x.t >= Date.UTC(2026, 8, 1) / 1000 && deep(x));
const S = [['S0', { leg: 'B', P: P06, lm: true }], ['S1', { leg: 'B', P: P083, lm: true }], ['S2', { leg: 'B', P: P083, lm: false }]];
if (PARTS.includes('1p') || PARTS.includes('1s')) console.log('(1) Part B implied multiplier, 95% interval at 2,000 resamples (lab60.mjs used 300):');
for (const [label, set, day0] of [['primary Nov 23-Dec 13', Bp, null, '1p'], ['sensitivity Sep 1-Dec 13', Bs, days[days.length - 1], '1s']].filter(z => PARTS.includes(z[3])))
  for (const [lab, sc] of S) { const m = implied(set, sc, all, day0), [l, h] = impliedCI(set, sc, all, true, day0); console.log('  ' + label + ' ' + lab + ': x' + m.toFixed(3) + ' (95% ' + l.toFixed(3) + ' to ' + h.toFixed(3) + ')'); }
const pieces = s => s[0].length + s[1].length, eq = x => pieces(x.sides[0]) === pieces(x.sides[1]);
if (PARTS.includes('2')) console.log('(2) Part B mean gap on subsets (point estimates):');
if (PARTS.includes('2')) for (const [label, set, day0] of [['primary', Bp, null], ['sensitivity', Bs, days[days.length - 1]]])
  for (const [sub, f] of [['same number of pieces each side', eq], ['24-team', x => x.n === 24], ['32-team', x => x.n === 32]]) {
    const sel = set.filter(f); const out = S.map(([lab, sc]) => { const r = score(sel, sc, all, 1, day0); return lab + ' ' + (r.length ? (mean(r.map(z => z.g)) >= 0 ? '+' : '') + mean(r.map(z => z.g)).toFixed(2) + '% (n ' + r.length + ')' : 'none'); });
    console.log('  ' + label + ', ' + sub + ': ' + out.join(' | ')); }

const fmtM = m => 'x' + m.toFixed(3);
if (PARTS.includes('3')) {
  console.log('(3) Review checks (point estimates):');
  KSTR = 0.5;
  for (const [label, set, day0] of [['primary', Bp, null], ['sensitivity', Bs, days[days.length - 1]]])
    console.log('  value adjustment at half strength (k 0.5), ' + label + ': ' + S.map(([lab, sc]) => lab + ' ' + fmtM(implied(set, sc, all, day0))).join(' | '));
  KSTR = 1.0;
  // a pick is past the priced rounds when its 12-team round (pickPrice's own formula) is beyond the last round in the
  // KTC or FantasyCalc table for its year: the only picks the x0.6 -> x0.83 decay change touches
  const pastPriced = (x, day) => { const fmt = fmtOf(x), kT = ktcTable(day, fmt), fT = P06.buildPickTable(fcPicks[fmt]);
    return x.sides.some(sd => sd[1].some(p => { const [y, r] = p.split('.').map(Number), rd12 = Math.ceil(((r - 1) * x.n + (x.n + 1) / 2) / 12);
      return [kT, fT].some(T => { const yt = T[y]; return !yt || rd12 > Math.max(...Object.keys(yt).map(Number)); }); })); };
  for (const [label, set, day0] of [['primary', Bp, null], ['sensitivity', Bs, days[days.length - 1]]])
    for (const [sub, want] of [['a pick past the priced rounds', true], ['no pick past the priced rounds', false]]) {
      const sel = set.filter(x => { const d = day0 || dayOf(x.t); return d && pastPriced(x, d) === want; }), n = score(sel, S[0][1], all, 1, day0).length;
      console.log('  ' + label + ', ' + sub + ' (' + n + ' usable): ' + (n ? S.map(([lab, sc]) => lab + ' ' + fmtM(implied(sel, sc, all, day0))).join(' | ') : 'none')); }
  // the consolidation control (control.mjs) in 24/32-team leagues: player-only trades, the side taking more pieces
  for (const [label, from, day0] of [['primary Nov 23-Dec 13, trade-date values', start, null], ['sensitivity Sep 1-Dec 13, Dec 13 values', Date.UTC(2026, 8, 1) / 1000, days[days.length - 1]], ['whole log, Dec 13 values', 0, days[days.length - 1]]]) {
    const po = rows.filter(x => x.t >= from && x.n >= 24 && x.sides.length === 2 && x.sides.every(sd => !sd[1].length) && x.sides[0][0].length !== x.sides[1][0].length);
    const out = [];
    for (const k of [1.0, 0]) { const res = [];
      for (const x of po) { const day = day0 || dayOf(x.t); if (!day) continue; const fmt = fmtOf(x), v = x.sides.map(sd => sd[0].map(id => playerVal(day, fmt, x.tep, id))); if (v.some(a => !a.length || a.some(z => !z))) continue;
        const ev = evalValues(v[0], v[1], k, 9999), more = v[0].length > v[1].length ? 0 : 1, a = more === 0 ? ev.effA : ev.effB, b = more === 0 ? ev.effB : ev.effA; res.push(((a - b) / Math.max(a, b, 1)) * 100); }
      out.push((k ? 'full adjustment' : 'raw totals') + ' ' + (res.length ? (mean(res) >= 0 ? '+' : '') + mean(res).toFixed(2) + '% (n ' + res.length + ')' : 'none')); }
    console.log('  24/32-team player-only trades, side taking more pieces, ' + label + ': ' + out.join(' | ')); }
}
`);
run(fs, path, (await import('crypto')).default, { argv: [null, null, ROOT] }, PARTS);
