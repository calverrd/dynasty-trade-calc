// Do leagues lean toward one value source? Plan and pass rule: PLAN.md, filed with this script before any scored run. Prints pooled numbers only: no league, team or trade.
// usage: node source_fit.mjs REPO LEAGUE_DIR   (REPO: the page and its price history; LEAGUE_DIR: league_rate's leagues.json and t_<league>.json, private; not committed)
//        node source_fit.mjs REPO --selftest
import { loadPage, loadData, makeValuer } from '../lab62/l62core.mjs'; import { rowsOf } from '../league_rate/league_rate.mjs'; import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const T1 = Date.parse('2026-12-24T00:00Z') / 1000, T0 = T1 - 120 * 86400, NS = 4000, MIN = .05, LUCK = .05;
const rng = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const mean = a => a.reduce((s, x) => s + x, 0) / a.length;
export const shape = (a, b) => { const lo = Math.min(a, b), hi = Math.max(a, b); return hi <= 2 && lo >= 1 ? `${lo}-${hi}` : lo === hi ? 'even' : 'uneven'; };
// X: { lg, x: 1 when KTC is closer to even, s: shape and premium, ids: every asset in it }
export function look(X, seed = 1, ns = NS) {
  const S = {}; X.forEach((r, i) => (S[r.s] = S[r.s] || []).push(i)); const p = {}; for (const k in S) p[k] = mean(S[k].map(i => X[i].x));
  const by = {}; X.forEach((r, i) => (by[r.lg] = by[r.lg] || []).push(i)); const A = [], B = []; let shared = 0;
  for (const v of Object.values(by)) for (let i = 0; i < v.length; i++) for (let j = i + 1; j < v.length; j++) { if (X[v[i]].ids.some(q => X[v[j]].ids.includes(q))) { shared++; continue; } A.push(v[i]); B.push(v[j]); }
  const e = Float64Array.from(X, r => r.x - p[r.s]), sp = mean(X.map(r => p[r.s] * (1 - p[r.s]))), stat = z => { let s = 0; for (let i = 0; i < A.length; i++) s += z[A[i]] * z[B[i]]; return s / A.length / sp; };
  const r = rng(seed), z = Float64Array.from(e), N = []; for (let k = 0; k < ns; k++) { for (const v of Object.values(S)) for (let i = v.length - 1; i > 0; i--) { const j = Math.floor(r() * (i + 1)), t = z[v[i]]; z[v[i]] = z[v[j]]; z[v[j]] = t; } N.push(stat(z)); } N.sort((a, b) => a - b);
  const c = stat(e); return { c, hi: N[Math.floor(ns * .95)], pval: N.filter(q => q >= c).length / ns, pairs: A.length, shared, p, n: Object.fromEntries(Object.entries(S).map(([k, v]) => [k, v.length])), by, leagues: Object.keys(by).length };
}
export const lean = z => z.c > z.hi && z.c >= MIN;
// the exact two-sided chance of k or further out of n when each trade goes KTC's way with chance q (every count no likelier than k's)
export function binom(k, n, q) { const f = []; let c = Math.pow(1 - q, n); for (let i = 0; i <= n; i++) { f.push(c); c *= (n - i) / (i + 1) * q / (1 - q); } return Math.min(1, f.filter(v => v <= f[k] * (1 + 1e-9)).reduce((s, v) => s + v, 0)); }
export function verdicts(X, z, seed = 3) { const G = Object.values(z.by).filter(v => v.length >= 4), q = v => mean(v.map(i => z.p[X[i].s])), told = (k, n, p) => binom(k, n, p) < LUCK, r = rng(seed); let coin = 0, own = 0, cc = 0, co = 0; const NR = 200;
  for (const v of G) { const k = v.reduce((s, i) => s + X[i].x, 0), pp = q(v); coin += told(k, v.length, .5); own += told(k, v.length, pp); for (let t = 0; t < NR; t++) { const h = v.reduce((s, i) => s + (r() < z.p[X[i].s]), 0); cc += told(h, v.length, .5) / NR; co += told(h, v.length, pp) / NR; } } return { leagues: G.length, coin, own, byChanceCoin: cc, byChanceOwn: co }; }

export function trades(ROOT, LDIR) {
  const page = loadPage(ROOT), D = loadData(ROOT, page), val = makeValuer(D, page), kd = D.kdays[D.kdays.length - 1], fd = D.fdays[D.fdays.length - 1], LG = JSON.parse(fs.readFileSync(path.join(LDIR, 'leagues.json'), 'utf8')), X = [], why = { all: 0, 'no price on one source': 0, 'nothing on a side': 0, tie: 0, 'a week that didn\'t load': 0 };
  for (const [i, l] of Object.entries(LG)) { const f = path.join(LDIR, `t_${i}.json`); if (!fs.existsSync(f)) continue; const R = rowsOf(i, l, JSON.parse(fs.readFileSync(f, 'utf8'))); if (!R) { why['a week that didn\'t load']++; continue; }
    for (const r of R) { if (r.t < T0 || r.t >= T1) continue; why.all++; const k = val(r, 'ktc', kd), c = val(r, 'fc', fd); if (!k || !c) { why['no price on one source']++; continue; } if (k.pieces.some(q => !q)) { why['nothing on a side']++; continue; }
      const gk = page.evalValues(k.a, k.b, page.prior.ktc, k.vmax).gapPct, gf = page.evalValues(c.a, c.b, page.prior.fc, c.vmax).gapPct; if (Math.abs(gk - gf) < 1e-9) { why.tie++; continue; }
      X.push({ lg: i, x: gk < gf ? 1 : 0, s: `${shape(...k.pieces)}${r.tep >= .5 ? ' premium' : ''}`, ids: r.sides.flatMap(q => [...q[0], ...q[1]]) }); } }
  return { X, why, kd, fd, prior: page.prior };
}

function selftest() {
  let ok = 0, n = 0; const t = (m, c, x) => { n++; if (c) ok++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${x == null ? '' : `  (${x})`}`); };
  const world = (seed, sd, { fmt = 0, share = 0, per = 6, nl = 300 } = {}) => { const r = rng(seed), X = []; let u = 0; for (let g = 0; g < nl; g++) { const l = Math.max(-.4, Math.min(.5, sd * (r() + r() + r() + r() - 2) * Math.sqrt(3))), prem = r() < .5, m = 1 + Math.floor(r() * (2 * per - 1)), star = `star${g}`; for (let j = 0; j < m; j++) { const s = ['1-1', '1-2', '2-2'][Math.floor(r() * 3)], hot = r() < share, q = { '1-1': .43, '1-2': .48, '2-2': .39 }[s] + l + (prem ? fmt : 0); X.push({ lg: g, x: hot ? 1 : r() < q ? 1 : 0, s: s + (prem ? ' premium' : ''), ids: hot ? [star, `p${u++}`] : [`p${u++}`, `p${u++}`] }); } } return X; };
  const rate = (f, k = 100) => { let c = 0; for (let i = 0; i < k; i++) c += lean(look(f(i + 1), i + 7, 300)); return c / k; };
  const none = rate(i => world(i, 0)), line = rate(i => world(i, .11)), some = rate(i => world(i, .16)), big = rate(i => world(i, .2)), fm = rate(i => world(i, 0, { fmt: .2 })), one = rate(i => world(i, 0, { share: .15 }));
  t('leagues that don\'t lean are said to lean 1 time in 20 or fewer', none <= .08, none); t('leagues whose own share differs by 11 points, the filed line, pass about half the time', line >= .3 && line <= .7, line); t('by 16 points, most of the time', some >= .8, some); t('by 20 points, nearly always', big >= .95, big); t('a difference between premium and plain leagues isn\'t a lean', fm <= .08, fm); t('nor is one player who comes up again and again', one <= .08, one);
  const Xs = world(5, 0, { share: .15 }), Z = look(Xs, 1, 300); t('pairs that share a player are left out', Z.shared > 20, Z.shared); t('shapes named right', shape(1, 1) === '1-1' && shape(2, 1) === '1-2' && shape(3, 3) === 'even' && shape(1, 3) === 'uneven');
  t('the exact chance is a coin flip\'s at one half', Math.abs(binom(2, 12, .5) - .0386) < 5e-4 && Math.abs(binom(0, 6, .5) - .03125) < 1e-9); t('and follows the average elsewhere', binom(5, 20, .25) > .9 && binom(5, 20, .5) < .05, `${binom(5, 20, .25).toFixed(3)}, ${binom(5, 20, .5).toFixed(3)}`);
  const v = verdicts(world(9, 0, { per: 20 }), look(world(9, 0, { per: 20 }), 1, 100)); t('in leagues that don\'t lean, the average gives about 1 in 20 or fewer, the coin flip more', v.byChanceOwn / v.leagues <= .05 && v.byChanceCoin > v.byChanceOwn * 1.5, `${v.leagues}: ${v.byChanceOwn.toFixed(1)}, ${v.byChanceCoin.toFixed(1)}`);
  console.log(`${ok} of ${n} passed`); process.exit(ok === n ? 0 : 1);
}
if (process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url)) {
  if (process.argv[3] === '--selftest') selftest();
  const { X, why, kd, fd, prior } = trades(process.argv[2], process.argv[3]), z = look(X), v = verdicts(X, z), pc = q => `${(100 * q).toFixed(1)}%`;
  console.log(`WHICH SOURCE FITS A LEAGUE? Two-team trades of Aug 26 to Dec 23 2026 in public 12-team superflex dynasty leagues: ${why.all}; left out: ${Object.entries(why).filter(([k]) => k !== 'all').map(([k, q]) => `${k} ${q}`).join(', ')}\n  graded ${X.length} trades in ${z.leagues} leagues, KTC at x${prior.ktc} on ${kd}'s prices, FantasyCalc at x${prior.fc} on ${fd}'s; ${z.pairs} pairs in one league (${z.shared} more share a player or pick)`);
  console.log(`LOOK. Alike within a league: ${z.c.toFixed(3)}; 95% of shuffles are under ${z.hi.toFixed(3)}; ${pc(z.pval)} of shuffles are as high\n  RULE -> ${lean(z) ? 'leagues lean' : 'they don\'t, or too little to name'}`);
  console.log(`REPORTED. KTC is closer to even in ${pc(mean(X.map(r => r.x)))}: ${Object.keys(z.p).sort().map(k => `${k} ${pc(z.p[k])} (${z.n[k]})`).join(', ')}\n  leagues with 4 or more: ${v.leagues}. Told one source fits better: by the coin flip ${v.coin} (chance alone gives ${v.byChanceCoin.toFixed(1)}), against the average ${v.own} (chance ${v.byChanceOwn.toFixed(1)})`);
}
