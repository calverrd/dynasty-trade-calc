// The offer check's line. Plan and pass rule: PLAN.md, filed with this script before any scored run. Prints counts and shares only: no league, team or trade.
// usage: node offer_line.mjs REPO KTC_WEEKLY_DIR     (ktc_<date>.csv: name, position, player_id, ktc_value; not committed)
//        node offer_line.mjs REPO --both FC_DIR     (revision 1; d_<date>.json: FantasyCalc's superflex dynasty answers from a public archive, not committed)
//        node offer_line.mjs REPO --selftest
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { loadPage, fmtOf } from '../lab62/l62core.mjs';
const [ROOT, DIR, DIR2] = process.argv.slice(2), page = loadPage(ROOT), SPLIT = Date.UTC(2026, 6, 1) / 1000, LINES = Array.from({ length: 60 }, (_, i) => i + 1), NR = 5, NB = 2000, MAXAGE = 8;
const rng = a => () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; };
const pct = x => `${(100 * x).toFixed(0)}%`;

function csv(f) { const [h, ...L] = fs.readFileSync(f, 'utf8').trim().split(/\r?\n/), split = l => { const o = []; let c = '', q = false; for (const ch of l) { if (ch === '"') q = !q; else if (ch === ',' && !q) { o.push(c); c = ''; } else c += ch; } o.push(c); return o; }, H = split(h); return L.map(l => Object.fromEntries(split(l).map((v, i) => [H[i], v]))); }
// one list -> { sid -> [value, position], pick table, the top player's value }
export function lists(dir) {
  return fs.readdirSync(dir).filter(f => /^ktc_\d{4}-\d\d-\d\d\.csv$/.test(f)).sort().map(f => { const R = csv(path.join(dir, f)), v = new Map(), picks = []; let top = 0;
    for (const r of R) { const x = Number(r.ktc_value) || 0; if (!(x > 0)) continue; if (/^(QB|RB|WR|TE)$/.test(r.position)) { top = Math.max(top, x); if (r.player_id && r.player_id !== 'NA') v.set(String(r.player_id), [x, r.position]); } else if (/^20\d\d (Early|Mid|Late) /.test(r.name)) picks.push([r.name, x]); }
    return { day: f.slice(4, 14), t: Date.parse(f.slice(4, 14) + 'T00:00Z') / 1000, v, table: page.pick.buildPickTable(picks), top }; });
}
const listOf = (L, t) => { let k = null; for (const l of L) if (l.t <= t) k = l; return k && t - k.t <= (MAXAGE + 1) * 86400 ? k : null; };
const pickVal = (l, p, n) => { const [y, r] = String(p).split('.').map(Number); if (!(r >= 1 && r <= 4)) return 0; const v = page.pick.pickValueFrom(l.table, y, r, null, n); return v > 0 ? Math.round(v) : 0; };
const gap = (a, b, top) => page.evalValues(a, b, 1, top).gapPct;

export function read(root) { const rows = []; for (const f of fs.readdirSync(path.join(root, 'data/trades')).filter(x => /^\d{4}-\d{2}\.json$/.test(x)).sort()) { const d = JSON.parse(fs.readFileSync(path.join(root, 'data/trades', f), 'utf8')), F = Object.fromEntries(d.fields.map((k, i) => [k, i])); for (const x of d.rows) rows.push({ t: x[F.t], qb: x[F.qb], tep: x[F.tep] || 0, n: x[F.teams], sides: x[F.sides] }); } return rows; }

export function grade(rows, L, seed = 5) {
  const why = {}, no = k => { why[k] = (why[k] || 0) + 1; }, T = [];
  for (const x of rows) {
    if (x.sides.length !== 2) { no('more than two sides'); continue; } if (x.n !== 12 || fmtOf(x) !== 'sf') { no('not 12-team superflex'); continue; } if (x.sides.some(s => s[2] > 0) || x.sides.some(s => !s[0].length && !s[1].length)) { no('FAAB, or nothing on a side'); continue; }
    const l = listOf(L, x.t); if (!l) { no('no list within 8 days'); continue; }
    const P = x.sides.map(s => s[0].map(p => l.v.get(String(p)))); if (P.flat().some(p => !p)) { no('a player KTC didn\'t price'); continue; } if (x.tep >= 0.5 && P.flat().some(p => p[1] === 'TE')) { no('a tight end in a premium league'); continue; }
    const K = x.sides.map(s => s[1].map(p => pickVal(l, p, 12))); if (K.flat().some(v => !v)) { no('a pick KTC didn\'t price'); continue; }
    T.push({ t: x.t, lg: x.lg, m: new Date(x.t * 1000).toISOString().slice(0, 7), l, pl: x.sides.map(s => s[0].map(String)), pk: x.sides.map(s => s[1].map(String)), g: gap(P[0].map(p => p[0]).concat(K[0]), P[1].map(p => p[0]).concat(K[1]), l.top) });
  }
  // random swaps of the same shape, drawn from what was traded that month and priced on the same list
  const r = rng(seed), pool = {}; for (const x of T) { const p = pool[x.m] = pool[x.m] || { pl: [], pk: [] }; p.pl.push(...x.pl.flat()); p.pk.push(...x.pk.flat()); }
  for (const x of T) { const { pl, pk } = pool[x.m], l = x.l; x.r = [];
    for (let k = 0; k < NR; k++) { const used = new Set(), one = () => { for (let i = 0; i < 200; i++) { const s = pl[Math.floor(r() * pl.length)], v = l.v.get(s); if (v && !used.has(s)) { used.add(s); return v[0]; } } return null; }, side = i => [...x.pl[i].map(one), ...x.pk[i].map(() => { for (let j = 0; j < 200; j++) { const v = pickVal(l, pk[Math.floor(r() * pk.length)], 12); if (v) return v; } return null; })], a = side(0), b = side(1); if (![...a, ...b].includes(null)) x.r.push(gap(a, b, l.top)); } }
  return { T: T.filter(x => x.r.length === NR), why };
}
// J(x): share of real trades within x minus share of random swaps within x
export const J = (T, x) => { let a = 0, b = 0, n = 0; for (const t of T) { a += t.g <= x; for (const q of t.r) { b += q <= x; n++; } } return a / T.length - b / n; };
export const best = T => LINES.reduce((m, x) => { const j = J(T, x); return j > m.j + 1e-12 ? { x, j } : m; }, { x: 0, j: -9 });
export function check(H, x, seed = 9) { const d = H.map(t => ((t.g <= x) - (t.g <= 12)) - t.r.reduce((s, q) => s + ((q <= x) - (q <= 12)), 0) / t.r.length), r = rng(seed), B = []; for (let b = 0; b < NB; b++) { let s = 0; for (let i = 0; i < d.length; i++) s += d[Math.floor(r() * d.length)]; B.push(s / d.length); } B.sort((a, b) => a - b); return { d: d.reduce((s, v) => s + v, 0) / d.length, lo: B[Math.floor(NB * .05)], hi: B[Math.floor(NB * .95)] }; }

// ---- revision 1: player-for-player trades, each source on its own values and at the page's own strength
const ST = page.prior, gapK = (a, b, k, top) => page.evalValues(a, b, k, top).gapPct;
export const flagged = (T, x, y) => { let a = 0, b = 0, n = 0; for (const t of T) { a += t.k > x && t.f > y; for (const q of t.r) { b += q[0] > x && q[1] > y; n++; } } return { real: a / T.length, random: b / n }; };
// L: lists of one or two sources: { t, src: { ktc: { v, top }, fc: { v, top } } }; v: sid -> [value, position]
export function players(rows, L, from, to, maxAge, seed = 7) {
  const listAt = t => { let k = null; for (const l of L) if (l.t <= t) k = l; return k && t - k.t <= (maxAge + 1) * 86400 ? k : null; }, T = [];
  for (const x of rows) { if (x.t < from || x.t >= to || x.sides.length !== 2 || x.n !== 12 || fmtOf(x) !== 'sf' || x.sides.some(s => s[2] > 0 || s[1].length || !s[0].length)) continue; const l = listAt(x.t); if (!l) continue; const S = Object.values(l.src), P = x.sides.map(s => s[0].map(String)); if (P.flat().some(p => S.some(z => !z.v.get(p)))) continue; if (x.tep >= 0.5 && P.flat().some(p => S[0].v.get(p)[1] === 'TE')) continue; T.push({ t: x.t, l, P }); }
  const r = rng(seed), pool = T.flatMap(x => x.P.flat()), g = (x, P) => Object.fromEntries(Object.entries(x.l.src).map(([m, z]) => [m, gapK(...P.map(s => s.map(p => z.v.get(p)[0])), ST[m], z.top)]));
  for (const x of T) { x.g = g(x, x.P); x.rg = []; for (let k = 0; k < NR; k++) { const used = new Set(), one = () => { for (let i = 0; i < 500; i++) { const s = pool[Math.floor(r() * pool.length)]; if (!used.has(s) && Object.values(x.l.src).every(z => z.v.get(s))) { used.add(s); return s; } } return null; }, P = x.P.map(s => s.map(one)); if (!P.flat().includes(null)) x.rg.push(g(x, P)); } }
  return T.filter(x => x.rg.length === NR);
}
const asOne = (T, m) => T.map(x => ({ g: x.g[m], r: x.rg.map(q => q[m]) })), asBoth = T => T.map(x => ({ k: x.g.ktc, f: x.g.fc, r: x.rg.map(q => [q.ktc, q.fc]) }));
export function pairCheck(T, a, b, seed = 13) { const w = (t, p) => t.r.reduce((s, q) => s + (q[0] > p[0] && q[1] > p[1]), 0) / t.r.length - (t.k > p[0] && t.f > p[1]), d = T.map(t => w(t, a) - w(t, b)), r = rng(seed), B = []; for (let i = 0; i < NB; i++) { let s = 0; for (let j = 0; j < d.length; j++) s += d[Math.floor(r() * d.length)]; B.push(s / d.length); } B.sort((x, y) => x - y); return { d: d.reduce((s, v) => s + v, 0) / d.length, lo: B[Math.floor(NB * .05)], hi: B[Math.floor(NB * .95)] }; }
function both(dir) {
  const rows = read(ROOT), day = f => Date.parse(f + 'T00:00Z') / 1000, J_ = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
  const spring = fs.readdirSync(dir).filter(f => /^d_\d{4}-\d\d-\d\d\.json$/.test(f)).sort().map(f => { const P = JSON.parse(fs.readFileSync(path.join(dir, f), 'utf8')).players.filter(p => p.value > 0); return { t: day(f.slice(2, 12)), src: { fc: { v: new Map(P.map(p => [String(p.sleeperId), [p.value, p.position]])), top: Math.max(...P.map(p => p.value)) } } }; });
  const kh = J_('ktc-history.json').days, fh = J_('fc-history.json').days, sid = new Map(J_('ktc.json').players.filter(p => p.sleeperId && p.position !== 'RDP').map(p => [`${p.playerName}|${p.position}`, [String(p.sleeperId), p.position]]));
  const winter = Object.keys(kh).filter(d => fh[d]).sort().map(d => { const k = new Map(Object.entries(kh[d]).filter(([n, v]) => sid.has(n) && v[0] > 0).map(([n, v]) => [sid.get(n)[0], [v[0], sid.get(n)[1]]])), f = new Map(Object.entries(fh[d]).filter(([n, v]) => n.startsWith('sid:') && v[0] > 0).map(([n, v]) => [n.slice(4), [v[0], '']])), top = m => Math.max(...[...m.values()].map(v => v[0])); return { t: day(d), src: { ktc: { v: k, top: top(k) }, fc: { v: f, top: top(f) } } }; });
  const A = players(rows, spring, day('2026-02-01'), day('2026-05-05'), 4), B = asBoth(players(rows, winter, day('2026-11-25'), day('2026-12-24'), 4)), y = best(asOne(A, 'fc')), X = 44, n = flagged(B, X, y.x), o = flagged(B, 12, 12), c = pairCheck(B, [X, y.x], [12, 12]);
  console.log(`OFFER LINE, BOTH SOURCES. FantasyCalc's line from ${A.length} player-for-player trades, Feb 1 to May 4 2026 (${spring.length} lists): ${y.x}% (tells real from random by ${(100 * y.j).toFixed(0)} points; 12% by ${(100 * J(asOne(A, 'fc'), 12)).toFixed(0)})`);
  console.log(`THE LOOK. ${B.length} player-for-player trades, Nov 25 to Dec 23 2026 (${winter.length} days with both sources). Too lopsided = past the line on both:\n  ${X}% on KTC and ${y.x}% on FantasyCalc: ${pct(n.real)} of accepted trades, ${pct(n.random)} of random swaps\n  12% on both (the page): ${pct(o.real)} and ${pct(o.random)}\n  difference in how well they tell them apart: ${(100 * c.d).toFixed(1)} points [${(100 * c.lo).toFixed(1)}, ${(100 * c.hi).toFixed(1)}] -> ${c.lo > 0 ? 'PASS' : 'no'}`);
  const R = [15, 20, 25, 30].map(f => { const z = flagged(B, X, f); return `${X} / ${f}: ${pct(z.real)}, ${pct(z.random)}`; }); console.log('REPORTED. KTC / FantasyCalc: accepted, random: ' + R.join('; ')); process.exit(0);
}

const MAIN = process.argv[1] && path.resolve(process.argv[1]) === fileURLToPath(import.meta.url);   // adj_year.mjs imports the loaders
if (MAIN && DIR === '--selftest') {
  let ok = 0, n = 0; const t = (m, c, x) => { n++; if (c) ok++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${x == null ? '' : `  (${x})`}`); };
  const r = rng(1), v = new Map(Array.from({ length: 200 }, (_, i) => [String(i), [9999 * Math.exp(-i / 60), 'WR']])), mk = (day, w) => ({ day, t: Date.parse(day + 'T00:00Z') / 1000, v: w || v, table: page.pick.buildPickTable([['2027 Early 1st', 6000], ['2027 Mid 1st', 5000], ['2027 Late 1st', 4500]]), top: 9999 }), L = [mk('2026-03-01'), mk('2026-09-01')], at = d => Date.parse(d + 'T12:00Z') / 1000;
  t('the list on or before the day, no older than 8 days', listOf(L, at('2026-03-05')).day === '2026-03-01' && listOf(L, at('2026-02-20')) === null && listOf(L, at('2026-03-12')) === null); t('a pick at Mid; a fifth-rounder isn\'t priced', pickVal(L[0], '2027.1', 12) === 5000 && pickVal(L[0], '2027.5', 12) === 0, pickVal(L[0], '2027.1', 12));
  // made-up managers who trade within 25% on this grade, and ones who don't care
  const world = lim => { const o = []; while (o.length < 1500) { const d = r() < .5 ? '2026-03-03' : '2026-09-03', a = Math.floor(r() * 200), b = Math.floor(r() * 200); if (a === b || gap([v.get(String(a))[0]], [v.get(String(b))[0]], 9999) > lim) continue; o.push({ t: at(d), qb: 2, tep: 0, n: 12, sides: [[[String(a)], [], 0], [[String(b)], [], 0]] }); } return grade(o, L).T; };
  const A = world(25), h = A.filter(x => x.t < SPLIT), s = A.filter(x => x.t >= SPLIT), b = best(h), c = check(s, b.x); t('people who stop at 25%: the line is found near it, holds on the other half and beats 12', Math.abs(b.x - 25) <= 3 && c.lo > 0 && Math.abs(best(s).x - b.x) <= 5, `${b.x}, ${(100 * c.d).toFixed(0)} points`);
  const B = world(100), z = best(B); t('people who take anything: no line tells them from chance', z.j < .06, `${z.x}, ${z.j.toFixed(3)}`); const C = world(12), y = check(C.filter(x => x.t >= SPLIT), best(C.filter(x => x.t < SPLIT)).x); t('people who stop at 12%: nothing beats 12', !(y.lo > 0), `${(100 * y.d).toFixed(1)} points`);
  const w = grade([{ t: at('2026-03-03'), qb: 2, tep: 0, n: 12, sides: [[['1'], [], 5], [['2'], [], 0]] }, { t: at('2026-03-03'), qb: 1, tep: 0, n: 12, sides: [[['1'], [], 0], [['2'], [], 0]] }, { t: at('2026-03-03'), qb: 2, tep: 0, n: 12, sides: [[['999'], [], 0], [['2'], [], 0]] }], L).why; t('left out: FAAB, one-quarterback leagues, unpriced players', Object.values(w).join() === '1,1,1', JSON.stringify(w));
  { const F = new Map([...v].map(([k, x], i) => [k, [x[0] * (1 + .15 * Math.sin(i * 7.3)), 'WR']])), L2 = [{ t: L[0].t, src: { ktc: { v, top: 9999 }, fc: { v: F, top: 11499 } } }], g2 = (a, b) => [gapK([v.get(a)[0]], [v.get(b)[0]], ST.ktc, 9999), gapK([F.get(a)[0]], [F.get(b)[0]], ST.fc, 11499)], rows = []; while (rows.length < 900) { const a = String(Math.floor(r() * 200)), b = String(Math.floor(r() * 200)); if (a === b) continue; const [k, f] = g2(a, b); if (k > 40 && f > 18) continue; rows.push({ t: at('2026-03-03'), qb: 2, tep: 0, n: 12, sides: [[[a], [], 0], [[b], [], 0]] }); }
    const T = asBoth(players(rows, L2, 0, 9e9, 4)), c = pairCheck(T, [40, 18], [12, 12]); t('two sources: people who refuse only what is past 40 and 18 on both; that pair beats 12 and 12, and flags none of theirs', c.lo > 0 && flagged(T, 40, 18).real === 0 && flagged(T, 12, 12).real > .2, `${(100 * c.d).toFixed(0)} points`); t('the page\'s own strengths are used', ST.ktc === 1 && ST.fc === 0.15, JSON.stringify(ST)); }
  console.log(`${ok} of ${n} passed`); process.exit(ok === n ? 0 : 1);
}
if (MAIN && DIR === '--both') both(DIR2);
if (MAIN) {
const L = lists(DIR), rows = read(ROOT), { T, why } = grade(rows, L), H1 = T.filter(x => x.t < SPLIT), H2 = T.filter(x => x.t >= SPLIT), b1 = best(H1), b2 = best(H2), c = check(H2, b1.x), past = (X, x) => X.filter(t => t.g > x).length / X.length, rnd = (X, x) => X.flatMap(t => t.r).filter(q => q > x).length / (X.length * NR), q = (X, p) => { const s = X.map(t => t.g).sort((a, b) => a - b); return s[Math.floor(p * (s.length - 1))]; };
console.log(`OFFER LINE. ${T.length} accepted trades graded at KTC's prices of their own week (${H1.length} before July 1 2026, ${H2.length} after), ${NR} random swaps each; ${L.length} lists, ${L[0].day} to ${L[L.length - 1].day}\n  left out: ${Object.entries(why).sort((a, b) => b[1] - a[1]).map(([k, v]) => `${k} ${v}`).join(', ')}`);
console.log(`THE LOOK. Best line on the first half: ${b1.x}% (real within it ${pct(1 - past(H1, b1.x))}, random ${pct(1 - rnd(H1, b1.x))}); on the second half by itself: ${b2.x}%\n  second half, line ${b1.x} against 12: tells them apart by ${(100 * J(H2, b1.x)).toFixed(1)} points against ${(100 * J(H2, 12)).toFixed(1)}; difference ${(100 * c.d).toFixed(1)} [${(100 * c.lo).toFixed(1)}, ${(100 * c.hi).toFixed(1)}]`);
console.log(`  RULE: better than 12 ${c.lo > 0 ? 'ok' : 'NO'}; within 5 points of the second half's own ${Math.abs(b2.x - b1.x) <= 5 ? 'ok' : 'NO'} -> ${c.lo > 0 && Math.abs(b2.x - b1.x) <= 5 ? 'PASS' : 'no'}`);
console.log(`REPORTED. Accepted trades past a line (random swaps in brackets): ${[12, 15, 20, 25, 30, 40, 50].map(x => `${x}% ${pct(past(T, x))} (${pct(rnd(T, x))})`).join(', ')}; the middle trade ${q(T, .5).toFixed(0)}%, 8 in 10 within ${q(T, .8).toFixed(0)}%, 9 in 10 within ${q(T, .9).toFixed(0)}%`);
const cnt = x => x.pl.map((p, i) => p.length + x.pk[i].length), G = [['one for one', x => cnt(x).join() === '1,1'], ['uneven', x => cnt(x)[0] !== cnt(x)[1]], ['players only', x => !x.pk.flat().length], ['with picks', x => x.pk.flat().length > 0]]; console.log('  by kind: ' + G.map(([k, f]) => { const X = T.filter(f); return `${k} (${X.length}) past 12% ${pct(past(X, 12))}, best line ${best(X).x}%`; }).join('; '));
console.log('  by month, past 12%: ' + [...new Set(T.map(x => x.m))].map(m => { const X = T.filter(x => x.m === m); return `${m} ${pct(past(X, 12))} (${X.length})`; }).join(', '));
}
