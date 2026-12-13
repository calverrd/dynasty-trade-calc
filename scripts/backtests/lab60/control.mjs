// Lab 60 control, ADDED AFTER LOOKING at Part A (labelled as such in README): is Part A's lean about 3rd/4th prices, or
// does the same scoring lean the same way for any pick or for the side taking more pieces? Same code as lab60.mjs.
import fs from 'fs'; import path from 'path';
const ROOT = path.resolve(process.argv[2] || '.');
const code = fs.readFileSync(path.join(ROOT, 'scripts/backtests/lab60/lab60.mjs'), 'utf8').split('const start = Date.UTC(2026, 10, 23) / 1000;')[0];
const run = new Function('fs', 'path', 'crypto', 'process', code.replace(/^import .*$/gm, '') + `
const start = Date.UTC(2026, 10, 23) / 1000, K = { leg: 'K', P: P06, lm: false }, B = { leg: 'B', P: P06, lm: false };
const tw = rows.filter(x => x.t >= start && x.n === 12 && x.sides.length === 2);
for (const [lab, rd] of [['1st', 1], ['2nd', 2], ['3rd', 3], ['4th', 4]]) {
  const set = tw.filter(x => x.sides.some(s => s[1].some(p => p.endsWith('.' + rd)))), f = r => r === rd;
  for (const [sl, S] of [['K', K], ['B', B]]) { const res = score(set, S, f, 1); console.log(fmtR('  ' + lab + '-round receivers, ' + sl, res, false) + '; implied multiplier ' + implied(set, S, f).toFixed(3)); }
}
// player-only trades: the side taking more pieces (no picks involved)
const po = tw.filter(x => x.sides.every(s => !s[1].length) && x.sides[0][0].length !== x.sides[1][0].length);
const res = [];
for (const x of po) { const day = dayOf(x.t), fmt = fmtOf(x); const v = x.sides.map(s => s[0].map(id => playerVal(day, fmt, x.tep, id))); if (v.some(a => !a.length || a.some(z => !z))) continue;
  const ev = evalValues(v[0], v[1], 1.0, 9999), more = v[0].length > v[1].length ? 0 : 1, a = more === 0 ? ev.effA : ev.effB, b = more === 0 ? ev.effB : ev.effA; res.push({ g: (a - b) / Math.max(a, b, 1) * 100 }); }
console.log(fmtR('  player-only trades, side taking more pieces (KTC adjustment at full strength)', res, false));
const res0 = []; for (const x of po) { const day = dayOf(x.t), fmt = fmtOf(x); const v = x.sides.map(s => s[0].map(id => playerVal(day, fmt, x.tep, id))); if (v.some(a => !a.length || a.some(z => !z))) continue;
  const ev = evalValues(v[0], v[1], 0, 9999), more = v[0].length > v[1].length ? 0 : 1, a = more === 0 ? ev.effA : ev.effB, b = more === 0 ? ev.effB : ev.effA; res0.push({ g: (a - b) / Math.max(a, b, 1) * 100 }); }
console.log(fmtR('  the same, no value adjustment (raw totals)', res0, false));
`);
console.log('Lab 60 control (added after looking at Part A): 12-team leagues, Nov 23-Dec 13, trade-date KTC values');
run(fs, path, (await import('crypto')).default, { argv: [null, null, ROOT] });
