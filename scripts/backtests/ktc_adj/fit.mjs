// Usage: node scripts/backtests/ktc_adj/fit.mjs index.html scripts/backtests/ktc_adj/ref_dec13.json
// index.html's own KTC_ADJ / ktcRaw / evalValues (read verbatim), with the four constants swappable, against KTC's
// live calculator readings. Prints each trade's error for the shipped constants and for a refit of the free ratios.
import { readFileSync } from 'fs';
const src = readFileSync(process.argv[2], 'utf8'), ref = JSON.parse(readFileSync(process.argv[3], 'utf8'));
const grab = (s, e) => { const i = src.indexOf(s), j = src.indexOf(e, i); return src.slice(i, j); };
const adjSrc = grab('const KTC_ADJ', 'let V_MAX'), evalSrc = grab('function evalValues', '\n    }\n') + '\n    }\n';
const shipped = eval('(' + adjSrc.match(/const KTC_ADJ = (\{[^}]+\})/)[1] + ')');
const make = C => new Function('st', 'topValueOverall', adjSrc.replace(/const KTC_ADJ = \{[^}]+\};/, `const KTC_ADJ = ${JSON.stringify(C)};`) + evalSrc + '; return evalValues;')({ adj: 1 }, () => 9999);
// what KTC prints: "add a player worth X" to the side behind after the adjustment = |effA - effB|; the adjustment goes to the side with the best asset
const pred = (C, t) => { const r = make(C)(t.A, t.B, 1.0, 9999); return { add: Math.abs(r.effA - r.effB), to: r.effA >= r.effB ? 2 : 1, va: Math.max(r.vaA, r.vaB) }; };
const report = (C, label) => {
  let se = 0, mx = 0, side = 0;
  const rows = ref.trades.map(t => { const p = pred(C, t), e = p.add - t.add; se += e * e; mx = Math.max(mx, Math.abs(e)); if (p.to !== t.to) side++; return `${t.id.padEnd(4)} KTC add ${String(t.add).padStart(5)} to ${t.to} | ours ${p.add.toFixed(0).padStart(5)} to ${p.to} (${e >= 0 ? '+' : ''}${e.toFixed(0)})`; });
  console.log(`${label}: d ${C.d.toFixed(5)} a ${C.a.toFixed(5)} b ${C.b.toFixed(5)} c ${C.c.toFixed(5)} | RMSE ${Math.sqrt(se / ref.trades.length).toFixed(1)}, max ${mx.toFixed(0)}, wrong side ${side} of ${ref.trades.length}`);
  return rows;
};
const rows0 = report(shipped, 'shipped (Nov 23 fit)'); rows0.forEach(r => console.log('  ' + r));
// refit: only ratios matter (scale invariance), so d stays; a, b, c >= 0 by Nelder-Mead from several starts
const loss = x => { if (x.some(v => v < 0)) return 1e12; const C = { d: shipped.d, a: x[0], b: x[1], c: x[2] }; return ref.trades.reduce((s, t) => { const e = pred(C, t).add - t.add; return s + e * e; }, 0); };
function nm(f, x0, it = 3000) { let P = [x0, ...x0.map((_, i) => x0.map((v, j) => j === i ? v * 1.3 + 0.01 : v))].map(p => [p, f(p)]);
  for (let k = 0; k < it; k++) { P.sort((u, v) => u[1] - v[1]); const n = x0.length, c = x0.map((_, j) => P.slice(0, n).reduce((s, p) => s + p[0][j], 0) / n);
    const w = P[n][0], xr = c.map((v, j) => v + (v - w[j])), fr = f(xr);
    if (fr < P[0][1]) { const xe = c.map((v, j) => v + 2 * (v - w[j])), fe = f(xe); P[n] = fe < fr ? [xe, fe] : [xr, fr]; }
    else if (fr < P[n - 1][1]) P[n] = [xr, fr];
    else { const xc = c.map((v, j) => v + 0.5 * (w[j] - v)), fc = f(xc); if (fc < P[n][1]) P[n] = [xc, fc]; else P = P.map((p, i) => i === 0 ? p : [p[0].map((v, j) => P[0][0][j] + 0.5 * (v - P[0][0][j])), f(p[0].map((v, j) => P[0][0][j] + 0.5 * (v - P[0][0][j])))]); } }
  P.sort((u, v) => u[1] - v[1]); return P[0]; }
let best = null;
for (const x0 of [[shipped.a, shipped.b, shipped.c], [0.3, 0.0001, 0.05], [0.2, 0.001, 0.1], [0.35, 0, 0.02], [0.25, 0.0005, 0.09]]) { const r = nm(loss, x0); if (!best || r[1] < best[1]) best = r; }
const refit = { d: shipped.d, a: best[0][0], b: best[0][1], c: best[0][2] };
console.log(''); report(refit, 'refit on all 20 (Dec 13)').forEach(r => console.log('  ' + r));
console.log(JSON.stringify({ refit }));
