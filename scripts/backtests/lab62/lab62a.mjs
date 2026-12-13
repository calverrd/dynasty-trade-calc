// Lab 62 Part A (PLAN.md, filed before this ran): the Auto adjustment's start, market-wide. The page's own fit objective
// (median gap over uneven two-team trades) on the trade log, for KTC and FantasyCalc, on a 0-3.00 grid. Pooled numbers only.
// Usage: node scripts/backtests/lab62/lab62a.mjs [repo root]            Part A
//        node scripts/backtests/lab62/lab62a.mjs [repo root] step0b     Step 0(b): Lab 60's control (run on Lab 60's inputs)
import path from 'path'; import crypto from 'crypto';
import { loadPage, loadData, makeValuer, grid, bestOf, median, fastMedian, gapsFor, signedMore } from './l62core.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), MODE = process.argv[3] || 'run';
const page = loadPage(ROOT), D = loadData(ROOT, page), value = makeValuer(D, page);
const sha = crypto.createHash('sha256').update(page.src).digest('hex').slice(0, 16), S = D.stamp;
console.log(`Lab 62 Part A. index.html ${sha}; trade log ${S.trades} trades ${S.first} to ${S.last}; ktc-history ${S.ktcDays.join(' / ')}; ` +
  `fc-history ${S.fcDays.join(' / ')}; ktc.json ${S.ktcUpdated}; FantasyCalc cache ${S.fcUpdated}.`);
console.log(`Page: start KTC x${page.prior.ktc} / FantasyCalc x${page.prior.fc} / Blend x${page.prior.blend}; pull ${page.shrinkN}; fit grid 0-${page.pageGridMax.toFixed(2)}.`);

if (MODE === 'step0b') {   // control.mjs's player-only check, through this lab's value code
  const start = Date.UTC(2026, 10, 23) / 1000; const res = [], res9 = [];
  for (const x of D.rows) {
    if (x.t < start || x.n !== 12 || x.sides.length !== 2 || !x.sides.every(s => !s[1].length) || x.sides[0][0].length === x.sides[1][0].length) continue;
    const v = value(x, 'ktc', D.ktcDayOf(x.t)); if (!v || !v.a.length || !v.b.length) continue;
    const more = v.a.length > v.b.length;
    res.push(signedMore(page.evalValues, v.a, v.b, v.vmax, 1.0, more)); res9.push(signedMore(page.evalValues, v.a, v.b, 9999, 1.0, more));
  }
  const m = a => a.reduce((s, z) => s + z, 0) / a.length;
  console.log(`Step 0(b): 12-team player-only trades Nov 23-Dec 13, side taking more pieces, KTC trade-date values, adjustment x1.00: ` +
    `${res.length} trades, mean ${m(res).toFixed(2)}% (top value = the day's top; control.mjs used 9,999: ${m(res9).toFixed(2)}%). Lab 60: 105 trades, +17.42%.`);
  process.exit(0);
}

const G = grid(3.0), PG = G.filter(k => k <= page.pageGridMax + 1e-9).length;   // PLAN.md: 0-3.00 in 0.05 steps; PG = the page's own 0-1.50 part
const NB = 2000; let seed = 62; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32;   // PLAN.md's 2,000 resamples; a fixed seed so a rerun repeats
const last = D.kdays[D.kdays.length - 1], lastF = D.fdays[D.fdays.length - 1];
const since120 = Date.UTC(2026, 11, 13) / 1000 - 120 * 86400;   // the page's own 120 days (calibrateAdj, NUMBERS.md N100), back from Dec 13
const WINDOWS = [
  ['primary (trade-date values)', x => true, src => x => (src === 'ktc' ? D.ktcDayOf : D.fcDayOf)(x.t)],
  ['sensitivity (last 120 days, Dec 13 values)', x => x.t >= since120, src => () => src === 'ktc' ? last : lastF],
  ['whole log (Dec 13 values; reported only)', x => true, src => () => src === 'ktc' ? last : lastF],
];
const groupOf = x => [`teams ${x.n <= 10 ? '8-10' : x.n <= 12 ? '12' : x.n <= 14 ? '14' : x.n <= 16 ? '16' : x.n < 24 ? '18-22' : '24+'}`, fmtName(x), x.tep > 0 ? 'TE+' : 'no TE+'];
function fmtName(x) { return (x.qb >= 2 || x.qb * x.n >= 20) ? 'superflex values' : '1QB values'; }

const result = {};
for (const [wname, inWin, dayFor] of WINDOWS) {
  console.log(`\n== ${wname}`);
  result[wname] = {};
  for (const src of ['ktc', 'fc']) {
    const df = dayFor(src); let two = 0, dropped = 0, even = 0; const fit = [];
    for (const x of D.rows) {
      if (!inWin(x) || x.sides.length !== 2) continue; const day = df(x); if (!day) continue; two++;
      const v = value(x, src, day); if (!v) { dropped++; continue; }
      if (v.pieces[0] === v.pieces[1]) { even++; continue; }
      fit.push({ x, v });
    }
    const n = fit.length, cols = G.map(() => new Float64Array(n));
    fit.forEach(({ v }, i) => { const g = gapsFor(page.evalValues, v.a, v.b, v.vmax, G); for (let j = 0; j < G.length; j++) cols[j][i] = g[j]; });
    const meds = cols.map(c => median(Array.from(c)));
    const buf = new Float64Array(n); cols.forEach((c, j) => { buf.set(c); if (Math.abs(fastMedian(buf, n) - meds[j]) > 1e-12) throw new Error('fastMedian differs from the page median'); });
    const best = bestOf(meds, G), bestPage = bestOf(meds.slice(0, PG), G);
    const bs = [];
    for (let r = 0; r < NB; r++) {
      const idx = new Uint32Array(n); for (let i = 0; i < n; i++) idx[i] = Math.floor(rnd() * n);
      const mm = cols.map(c => { for (let i = 0; i < n; i++) buf[i] = c[idx[i]]; return fastMedian(buf, n); });
      bs.push(bestOf(mm, G).k);
    }
    bs.sort((p, q) => p - q); const lo = bs[49], hi = bs[1949];
    // Lab 60's control measure: the strength at which the side taking more pieces is even on average
    const meanMore = k => fit.reduce((s, { v }) => s + signedMore(page.evalValues, v.a, v.b, v.vmax, k, v.pieces[0] > v.pieces[1]), 0) / n;
    let sTxt; { const m0 = meanMore(0), m3 = meanMore(3); if (m0 * m3 > 0) sTxt = `none on 0-3 (side taking more pieces ${m0 >= 0 ? '+' : ''}${m0.toFixed(1)}% at x0, ${m3 >= 0 ? '+' : ''}${m3.toFixed(1)}% at x3)`;
      else { let a = 0, b = 3; for (let i = 0; i < 30; i++) { const c = (a + b) / 2; if ((meanMore(c) > 0) === (m0 > 0)) a = c; else b = c; } sTxt = `x${((a + b) / 2).toFixed(2)} (mean at x1.00: ${meanMore(1) >= 0 ? '+' : ''}${meanMore(1).toFixed(2)}%)`; } }
    const at = k => meds[G.findIndex(z => Math.abs(z - k) < 1e-9)];
    const shipped = page.prior[src];
    console.log(`${src === 'ktc' ? 'KTC' : 'FantasyCalc'}: ${two} two-team trades in the window, ${dropped} dropped (an asset this source doesn't value), ${even} even, ` +
      `${n} uneven fitted. Best x${best.k.toFixed(2)} (median gap ${best.med.toFixed(2)}%), 95% x${lo.toFixed(2)} to x${hi.toFixed(2)} (${NB} resamples by trade); ` +
      `on the page's 0-${page.pageGridMax.toFixed(2)} grid x${bestPage.k.toFixed(2)}. Median gap at the shipped start x${shipped.toFixed(2)}: ${at(shipped).toFixed(2)}%; at x0: ${at(0).toFixed(2)}%. ` +
      `Side taking more pieces even at ${sTxt}.`);
    console.log(`  median gap by strength: ${G.filter((_, j) => j % 4 === 0).map(k => `x${k.toFixed(1)} ${at(k).toFixed(1)}`).join(' | ')}`);
    // by format (reported only; no intervals)
    const groups = {};
    fit.forEach((f, i) => { for (const gname of groupOf(f.x)) (groups[gname] = groups[gname] || []).push(i); });
    const gl = Object.entries(groups).sort((p, q) => p[0].localeCompare(q[0])).map(([gname, ix]) => { const mm = cols.map(c => median(ix.map(i => c[i]))); return `${gname} x${bestOf(mm, G).k.toFixed(2)} (${ix.length})`; });
    console.log(`  by format, best strength (uneven trades): ${gl.join(' | ')}`);
    result[wname][src] = { best: best.k, lo, hi, shipped, n };
  }
}

// Pass rule (PLAN.md)
console.log('\n== Pass rule');
const [P, Sx] = [WINDOWS[0][0], WINDOWS[1][0]];
for (const src of ['ktc', 'fc']) {
  const p = result[P][src], s = result[Sx][src], out = w => w.shipped < w.lo - 1e-9 || w.shipped > w.hi + 1e-9;
  const name = src === 'ktc' ? 'KTC' : 'FantasyCalc';
  if (out(p) && out(s)) console.log(`${name}: the shipped start x${p.shipped.toFixed(2)} is outside both intervals -> recommend x${p.best.toFixed(2)} (the primary window's best).`);
  else console.log(`${name}: the shipped start x${p.shipped.toFixed(2)} is inside ${out(p) ? 'the sensitivity' : out(s) ? 'the primary' : 'both'} interval${out(p) || out(s) ? '' : 's'} -> keep.`);
  if (p.best >= 1.5 - 1e-9 && s.best >= 1.5 - 1e-9) console.log(`${name}: best at or above the page's 1.50 cap in both windows -> recommend a cap of x${Math.min(3, Math.ceil(p.hi / 0.05 - 1e-9) * 0.05).toFixed(2)}.`);
  else console.log(`${name}: the page's 1.50 cap doesn't bind in both windows -> keep it.`);
}
