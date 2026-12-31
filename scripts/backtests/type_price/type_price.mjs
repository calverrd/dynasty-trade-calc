// Which players go for less than KTC says? Plan and rule: PLAN.md, filed with this script before any scored run. Prints pooled numbers only.
// usage: node type_price.mjs REPO KTC_WEEKLY_DIR PLAYERS_JSON   (Sleeper's player list, for birth dates; not committed)      node type_price.mjs REPO --selftest
import { lists, read } from '../offer_line/offer_line.mjs'; import { lines } from '../slot_price/slot_price.mjs'; import { rowsOf } from '../pick_price/pick_price.mjs'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const [ROOT, DIR, PF] = process.argv.slice(2), NB = 2000, JUL = Date.UTC(2026, 6, 1) / 1000, LEAST = 40, AWAY = .05;
const rng = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }, mean = a => a.reduce((s, x) => s + x, 0) / a.length;
export const KINDS = [['QB up to 25', 'QB', 0, 26], ['QB 26 to 30', 'QB', 26, 31], ['QB 31 and up', 'QB', 31, 99], ['RB up to 23', 'RB', 0, 24], ['RB 24 to 26', 'RB', 24, 27], ['RB 27 and up', 'RB', 27, 99], ['WR up to 23', 'WR', 0, 24], ['WR 24 to 27', 'WR', 24, 28], ['WR 28 and up', 'WR', 28, 99], ['TE up to 25', 'TE', 0, 26], ['TE 26 and up', 'TE', 26, 99]];
export const kindOf = r => KINDS.findIndex(([, p, a, b]) => r.pos === p && r.a >= a && r.a < b);
const z1 = (r, W) => W[r.k] ? (Math.log(r.S) - W[r.k].a) / W[r.k].b - Math.log(r.v) : null;
// R: prices { d (deal), k, v, S, g (kind) } -> each kind's ratio with a 99.5% range; deals are drawn whole
export function kinds(R, seed = 61, nb = NB) {
  const est = Q => KINDS.map((_, g) => { const W = lines(Q.filter(r => r.g !== g)), v = Q.filter(r => r.g === g).map(r => z1(r, W)).filter(x => x != null); return v.length ? mean(v) : NaN; }), by = {}; for (const r of R) (by[r.d] = by[r.d] || []).push(r); const D = Object.values(by), r = rng(seed), m = est(R), B = Array.from({ length: nb }, () => est(Array.from({ length: D.length }, () => D[Math.floor(r() * D.length)]).flat()));
  return KINDS.map(([nm], g) => { const v = B.map(b => b[g]).filter(Number.isFinite).sort((a, b) => a - b); return { nm, n: R.filter(x => x.g === g).length, m: Math.exp(m[g]), lo: Math.exp(v[Math.floor(v.length * .0025)]), hi: Math.exp(v[Math.min(v.length - 1, Math.floor(v.length * .9975))]) }; });
}
export const off = (a, b) => a.n < LEAST || b.n < LEAST ? null : a.hi < 1 && b.hi < 1 && a.m <= 1 - AWAY && b.m <= 1 - AWAY ? 'less' : a.lo > 1 && b.lo > 1 && a.m >= 1 + AWAY && b.m >= 1 + AWAY ? 'more' : null;

function selftest() {
  let ok = 0, n = 0; const t = (m, c, x) => { n++; if (c) ok++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${x == null ? '' : `  (${x})`}`); };
  t('kinds by age on the day: 23.9 is up to 23, 24.0 isn\'t', kindOf({ pos: 'RB', a: 23.9 }) === 3 && kindOf({ pos: 'RB', a: 24 }) === 4 && kindOf({ pos: 'WR', a: 28 }) === 8 && kindOf({ pos: 'K', a: 28 }) === -1);
  const world = (F, seed) => { const r = rng(seed), z = () => (r() + r() + r() + r() - 2) * .5, o = []; for (let i = 0; i < 2600; i++) { const g = Math.floor(r() * 11), v = 1500 + 7500 * r() ** 1.6, k = 1 + Math.floor(r() * 3); o.push({ d: i, k, v, g, S: Math.exp(Math.log(v * (F[g] || 1)) * .85 + 1.1 + .15 * k + z()) }); } return o; }, go = F => { const a = kinds(world(F, 3), 1, 600), b = kinds(world(F, 4), 2, 600); return KINDS.map((_, g) => off(a[g], b[g])); };
  const A = go({ 5: .8, 6: 1.2 }), B = go({}); t('made-up: RBs 27 and up at 0.80 and young WRs at 1.20 are found, nobody else', A[5] === 'less' && A[6] === 'more' && A.filter(Boolean).length === 2, JSON.stringify(A)); t('made-up: with everyone at KTC\'s price nobody is off', !B.some(Boolean)); t('off in one half only isn\'t off; too few deals isn\'t either', off({ n: 99, m: .8, lo: .7, hi: .9 }, { n: 99, m: .97, lo: .9, hi: 1.04 }) === null && off({ n: 30, m: .8, lo: .7, hi: .9 }, { n: 99, m: .8, lo: .7, hi: .9 }) === null);
  console.log(`${ok} of ${n} passed`); process.exit(ok === n ? 0 : 1);
}
const MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);
if (MAIN && DIR === '--selftest') selftest();
if (MAIN) {
  const PJ = JSON.parse(fs.readFileSync(PF, 'utf8')), born = Object.fromEntries(Object.entries(PJ).filter(([, p]) => p && p.birth_date).map(([i, p]) => [i, Date.parse(p.birth_date) / 1000])), ids = new Map(), all = rowsOf(read(ROOT), lists(DIR)).filter(r => r.yr == null), R = all.filter(r => born[r.who]).map(r => { if (!ids.has(r.id)) ids.set(r.id, ids.size); const q = { t: r.t, d: ids.get(r.id), k: r.k, v: r.v, S: r.S, pos: r.pos, a: (r.t - born[r.who]) / (365.25 * 86400) }; q.g = kindOf(q); return q; }).filter(r => r.g >= 0), H = [R.filter(r => r.t < JUL), R.filter(r => r.t >= JUL)].map((h, i) => kinds(h, 61 + i));
  console.log(`WHO GOES FOR LESS THAN KTC SAYS. ${ids.size} deals of 2026 for players alone, ${R.length} prices (${all.length - R.length} without a birth date). Price in real trades against KTC's, 99.5% ranges`);
  const f = q => `${q.m.toFixed(2)} [${q.lo.toFixed(2)}, ${q.hi.toFixed(2)}] (${q.n})`; let hit = 0; KINDS.forEach(([nm], g) => { const o = off(H[0][g], H[1][g]); hit += !!o; console.log(`  ${nm.padEnd(13)} before July ${f(H[0][g]).padEnd(27)} after ${f(H[1][g]).padEnd(27)}${o ? ` -> OFF: ${o} than KTC says` : ''}`); }); console.log(`  RULE -> ${hit ? `${hit} of 11 off` : 'none off: KTC\'s prices are fair by kind'}`);
}
