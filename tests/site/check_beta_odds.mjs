// beta-odds.js, the Prospects 2.0 odds worked out in the page at a moved pick, against export_fit.py's own answers (fixtures/beta_odds.json) and the page's file. No browser, no network.
//   node tests/site/check_beta_odds.mjs
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..'), J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const win = {}; new Function('window', fs.readFileSync(path.join(ROOT, 'beta-odds.js'), 'utf8'))(win);
const B = win.betaOdds, fit = J('data/prospects-beta-fit.json'), page = J('data/prospects-beta.json'), fx = J('tests/site/fixtures/beta_odds.json'), POS = ['WR', 'RB', 'TE', 'QB'];
let bad = 0, n = 0; const ok = (t, c, x = '') => { n++; bad += !c; console.log(`${c ? 'ok  ' : 'FAIL'} ${t}${c ? '' : `  [${typeof x === 'string' ? x : JSON.stringify(x)}]`}`); };
const rowsOf = (p, y = page.season) => { const v = page.pos[p]; return v.rows.map(r => ({ p, ...Object.fromEntries(v.fields.map((f, i) => [f, r[i]])) })).filter(r => r.yr === y); };
const far = (F, p) => Math.max(...fx.pos[p].map(a => { const q = Object.fromEntries(fx.cols.map((c, i) => [c, a[i]])), o = B.work(F.pos[p], F.pos[p].who[q.name], q.pick, q.rank, !!q.made); return Math.max(...['h', 's', 't', 'any', 'x', 'pb', 'slot'].map(k => Math.abs(o[k] - q[k]))); }));
ok('the weights, the page\'s file and the answers are one build', fit.of === page.version && fx.of === page.version && fit.board === page.board && fit.season === page.season, [fit.of, page.version, fx.of, fit.board, page.board]);
{ // the weights against the file they came with: refused when either was built again on the same board, and when anything in the name differs
  const g = fn => { const F = structuredClone(fit); fn(F); return B.fits(page, F); }, d = fn => { const D = structuredClone(page); fn(D); return B.fits(D, fit); }, row = (D, p) => D.pos[p].rows.find(r => r[D.pos[p].fields.indexOf('yr')] === page.season), at = (D, p, k) => D.pos[p].fields.indexOf(k);
  ok('the weights fit the file', B.fits(page, fit) === true); ok('no weights, or another name, board or class: refused', [null, {}, { ...fit, of: 'x' }, { ...fit, board: 'x' }, { ...fit, season: 2028 }, { ...fit, pos: { ...fit.pos, TE: undefined } }].every(w => !B.fits(page, w)) && !B.fits(null, fit));
  const off = POS.flatMap(p => [g(F => { const Q = F.pos[p].two; if (Q.score) Q.score.int += .02; else Object.values(Q.marks).forEach(m => { if (m) m.int += .02; }); }) && `${p} two`, g(F => { F.pos[p].b2.int += .2; }) && `${p} b2`, g(F => { delete F.pos[p].who[row(page, p)[at(page, p, 'n')]]; }) && `${p} who`, d(D => { row(D, p)[at(D, p, 'x')] += .02; }) && `${p} x`, d(D => { row(D, p)[at(D, p, 'h')] += p === 'QB' ? .4 : .2; }) && `${p} h`]).filter(Boolean);
  ok('the same name with weights or a row a little off: refused, at every position', !off.length, off); }
{ // a pick that isn't one: never worked out, whoever hands it in
  const bad = [0, -3, null, undefined, NaN, '', '10', 1.5, Infinity]; ok("a pick that isn't a whole number from 1 leaves him as he was", POS.every(p => { const R = rowsOf(p); return bad.every(x => B.move(fit.pos[p], R, r => (r === R[0] ? { pick: x, made: true } : null), p === 'WR' ? [x] : []).every((r, i) => r.h === R[i].h && r.pk === R[i].pk && r.mv === null)); })); }
for (const p of POS) {
  const P = fit.pos[p], v = page.pos[p], R = rowsOf(p), at = L => r => L[r.n] || null, by = L => Object.fromEntries(L.map(r => [r.n, r]));
  ok(`${p}: the marks and tiers are the page's`, P.marks.join() === [v.second, v.head, v.top].join() && P.six.join() === v.marks.join() && v.tiers.every(t => P.tiers[t.name] === t.min), P.marks);
  { const d = far(fit, p); ok(`${p}: the Python sums, to five decimals, at ${fx.pos[p].length} picks`, d < 1.1e-5, d); }
  // the test can fail: any one weight a little off is seen (a receiver's draft-slot weights under the tier mark only cap that mark's odds, so they aren't asked)
  { const sets = [P.two, P.any, P.b2, ...(P.bywr ? [P.slot] : [])], ways = sets.flatMap((F, i) => (F.score ? [q => [q.score, 'coef', 0], q => [q.score, 'int']] : F.coef ? [q => [q, 'coef', 0], q => [q, 'int']] : Object.keys(F.marks).filter(k => F.marks[k] && (F !== P.slot || +k === v.head)).map(k => q => [q.marks[k], 'coef', 0])).map(w => [i, w]));
    const missed = ways.filter(([i, w]) => { const G = structuredClone(fit), Q = G.pos[p], S = [Q.two, Q.any, Q.b2, ...(P.bywr ? [Q.slot] : [])][i], [o, k, j] = w(S); if (j == null) o[k] += .01; else o[k][j] *= 1.05; return far(G, p) < 1.1e-5; });
    ok(`${p}: ${ways.length} weights, each moved a little, are all seen`, ways.length >= 6 && !missed.length, missed.map(([i, w]) => `${i} ${w}`)); }
  const same = B.move(P, R, () => null); ok(`${p}: no pick moved, nothing moves (${R.length} players)`, same.length === R.length && same.every((r, i) => Object.keys(R[i]).every(k => r[k] === R[i][k]) && r.mv === null));
  // each man set, as a guess, on the pick he already has: the file's numbers, but for odds the file copied from a live board kept to one decimal
  const slack = { h: p === 'QB' ? .2 : 0, s: p === 'QB' ? .2 : 0, t: p === 'QB' ? .2 : 0, any: p === 'WR' || p === 'TE' ? .1 : p === 'QB' ? .1 : 0, slot: 0, x: 0, pb: .1 };
  { const o = R.map(r => B.work(P, P.who[r.n], r.pk, r.rk, false)), dn = z => Math.floor((z + 1e-9) * 10) / 10, off = R.flatMap((r, i) => Object.keys(slack).filter(k => Math.abs((k === 'x' ? Math.round(100 * o[i][k]) / 100 : k === 'pb' ? Math.round(10 * o[i][k]) / 10 : dn(o[i][k])) - r[k]) > slack[k] + 1e-9).map(k => `${r.n} ${k} ${o[i][k]} for ${r[k]}`)); ok(`${p}: at the file's own picks, the file's own numbers`, !off.length, off.slice(0, 4)); }
  // an earlier pick never lowers a man's odds
  { const low = R.filter(r => { let was = 101; for (let k = 1; k <= 262; k++) { const h = B.work(P, P.who[r.n], k, P.bywr ? 5 : null, false).x; if (h > was + 1e-9) return true; was = h; } return false; }); if (!P.bywr) ok(`${p}: a later pick never raises his sum`, !low.length, low.map(r => r.n)); }
  // one man up to pick 2, the last on the board
  const S = [...R].sort((a, b) => a.pk - b.pk), last = S[S.length - 1], keep = JSON.stringify(R), M = B.move(P, R, at({ [last.n]: { pick: 2, made: false } })), m = by(M), me = m[last.n];
  ok(`${p}: the last man on the board, typed at 2: his odds, tier and place follow`, me.mv === 'pick' && me.pk === 2 && me.was === last.pk && me.h > last.h && me.x > last.x && me.h <= me.any && me.t <= me.h && me.s >= me.h && me.tier === Object.keys(P.tiers).find(k => me.h >= P.tiers[k]) && me.dk === S.filter(r => r.pk <= 2 && r.n !== last.n).length + 1, me);
  ok(`${p}: the rows handed in aren't touched`, JSON.stringify(R) === keep);
  ok(`${p}: every place is given once`, ['us', 'dk'].every(k => [...M].map(r => r[k]).sort((a, b) => a - b).every((x, i) => x === i + 1)) && M.every(r => r.up === r.dk - r.us));
  { const others = M.filter(r => r.n !== last.n), old = by(R); if (P.bywr) ok('WR: the men he passed move down one, the man ahead of him doesn\'t', others.every(r => r.rk === old[r.n].rk + (old[r.n].pk > 2 ? 1 : 0) && (r.rk === old[r.n].rk ? r.mv === null && r.h === old[r.n].h : r.mv === 'rank' && r.pk === old[r.n].pk && r.x < old[r.n].x)), others.slice(0, 3).map(r => [r.n, r.rk, r.mv])); else ok(`${p}: nobody else's odds move`, others.every(r => r.mv === null && r.h === old[r.n].h && r.x === old[r.n].x && r.pb === old[r.n].pb)); }
  { const a = S[3], t = by(B.move(P, R, at({ [last.n]: { pick: a.pk, made: false } }))); ok(`${p}: a tie: the man already there keeps his place`, t[a.n].dk === 4 && t[last.n].dk === 5 && (!P.bywr || (t[a.n].rk === a.rk && t[last.n].rk === a.rk + 1)), [t[a.n].dk, t[last.n].dk]); }
  { const a = S[2], t = by(B.move(P, R, at({ [a.n]: { pick: a.pk, made: true } }))); ok(`${p}: a real pick on the board's own number is marked as made`, t[a.n].mv === 'pick' && t[a.n].made && t[a.n].pk === a.pk, t[a.n]); }
  { const Q = structuredClone(P); delete Q.who[last.n]; const t = by(B.move(Q, R, at({ [last.n]: { pick: 2, made: false } }))); ok(`${p}: no inputs on file for him: his old numbers stay, and it's said`, t[last.n].lost === true && t[last.n].h === last.h && t[last.n].pk === last.pk, t[last.n]); }
}
{ // what only one position has
  const P = fit.pos.RB, W = fit.pos.WR, day3 = Object.keys(P.who).find(k => P.who[k].nf == null), g = (k, made) => B.work(P, P.who[day3], k, null, made).h;
  ok('RB: the Day 3 cut: a guess at 105 is half in, a real pick at 105 is not and at 106 is', g(105, true) > g(105, false) && g(106, true) < g(106, false) && g(89, true) === g(89, false) && g(121, true) === g(121, false), [g(105, true), g(105, false), g(106, true), g(106, false)]);
  const R = rowsOf('WR'), S = [...R].sort((a, b) => a.pk - b.pk), t = B.move(W, R, () => null, [S[4].pk - 1]), m = Object.fromEntries(t.map(r => [r.n, r])); ok('WR: a receiver taken who isn\'t on the list takes a place in the class', S.slice(0, 4).every(r => m[r.n].mv === null) && S.slice(4).every(r => m[r.n].rk === r.rk + 1 && m[r.n].mv === 'rank'), S.slice(3, 6).map(r => m[r.n].rk));
}
console.log(`\n${bad ? `${bad} FAILED of ${n}` : `all ${n} passed`}`); process.exit(bad ? 1 : 0);
