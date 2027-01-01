// The best lineup behind the trade card, the League tab and the trade's lineup lines (index.html solveLineup), against every possible lineup, on made-up rosters and slots. No browser.
//   1. the total is the best there is, in every mix of slots, a W/R beside a W/T too; 2. each man sits in one slot that takes him; 3. with a waiver level, the empty slots alone get it, each slot its own,
//      and a W/R beside a W/T never makes the total lower than slot by slot (Jan 1 2027, Fable: 86 of 3,024 lineups of a 24-team league were)
//   Negative control: without the part for W/R beside W/T it has to miss some (6 in 100 of those rosters did until Dec 31 2026)
// Usage: node tests/site/check_lineup.mjs [repo root]
import fs from 'fs'; import path from 'path';
const s = fs.readFileSync(path.join(path.resolve(process.argv[2] || '.'), 'index.html'), 'utf8'), end = 'return { total, filled };\n    }', i = s.indexOf('    function solveLineup('), j = s.indexOf(end, i) + end.length;
if (i < 0 || j < i) throw new Error('solveLineup not found');
const E = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], WRRB_FLEX: ['RB', 'WR'], REC_FLEX: ['WR', 'TE'], FLEX: ['RB', 'WR', 'TE'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] };
let seed = 41; const rnd = () => (seed = (seed * 16807) % 2147483647) / 2147483647, c = n => Math.floor(rnd() * n);
function best(slots, men) { const memo = new Map(), go = (k, used) => { if (k === slots.length) return 0; const key = `${k}|${used}`; if (memo.has(key)) return memo.get(key); let b = go(k + 1, used); men.forEach((m, q) => { if (!(used >> q & 1) && E[slots[k]].includes(m.pos)) b = Math.max(b, m.v + go(k + 1, used | 1 << q)); }); memo.set(key, b); return b; }; return go(0, 0); }
const BOTH = "slots.includes('WRRB_FLEX') && slots.includes('REC_FLEX')";
function run(code, times) {
  const out = { n: 0, both: 0, short: 0, illegal: 0, fill: 0, lower: 0, gain: 0 }, plain = code.replace(BOTH, 'false');
  for (let t = 0; t < times; t++) {
    const x = (k, n) => Array(c(n)).fill(k), slots = ['QB', ...x('RB', 3), ...x('WR', 3), ...x('TE', 2), ...x('WRRB_FLEX', 3), ...x('REC_FLEX', 3), ...x('FLEX', 2), ...x('SUPER_FLEX', 2)], P = [], V = [];
    for (let k = 0, m = 8 + c(4); k < m; k++) { P.push({ id: k, pos: ['QB', 'RB', 'WR', 'TE'][c(4)] }); V.push(c(10) ? 1 + c(9000) : 0); }
    const make = c0 => new Function('P', 'V', 'activeLeague', `${c0}\nreturn solveLineup;`)(P, V, { slots }), solve = make(code), ids = P.map(p => p.id), r = solve(ids), L = { QB: 900, RB: 100 * c(8), WR: 100 * c(8), TE: 100 * c(5) }, lv = k => Math.max(...E[k].map(x => L[x])), w = solve(ids, null, lv), v = make(plain)(ids, null, lv), men = r.filled.filter(f => f.id != null);
    out.n++; out.both += slots.includes('WRRB_FLEX') && slots.includes('REC_FLEX'); out.short += best(slots, P.map(p => ({ pos: p.pos, v: V[p.id] }))) - r.total > 1e-6;
    out.illegal += r.filled.length !== slots.length || new Set(men.map(f => f.id)).size !== men.length || men.some(f => !E[f.slot].includes(P[f.id].pos) || f.val !== V[f.id]);
    out.fill += w.filled.some(f => f.id == null ? f.val !== lv(f.slot) || f.waiver !== lv(f.slot) > 0 : f.val !== V[f.id]) || Math.abs(w.total - w.filled.reduce((a, f) => a + f.val, 0)) > 1e-6;
    out.lower += v.total - w.total > 1e-6; out.gain += w.total - v.total > 1e-6;
  }
  return out;
}
const now = run(s.slice(i, j), 4000), old = run(s.slice(i, j).replace(BOTH, 'false'), 4000); let bad = 0; const ok = (m, y, d) => { if (!y) bad++; console.log(`${y ? 'ok  ' : 'FAIL'} ${m}${y ? '' : ` :: ${JSON.stringify(d)}`}`); };
ok(`the best lineup there is on ${now.n} made-up rosters, ${now.both} with a W/R beside a W/T`, !now.short && now.both > 1000, now); ok('each man in one slot that takes him, at his own value', !now.illegal, now); ok('a waiver level fills the empty slots and nothing else', !now.fill, now); ok(`with one it's never lower than slot by slot, and higher on ${now.gain}`, !now.lower && now.gain > 40, now);
ok(`without the part for W/R beside W/T it misses some (${old.short} of ${old.both})`, old.short > 40, old); process.exit(bad ? 1 : 0);
