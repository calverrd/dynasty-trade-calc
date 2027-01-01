// the bracket by hand: coins give a bye team 1/4 and the others 1/8 in a six-team field; a team that always wins is champion; reseeding changes who the best seed meets
import fs from 'node:fs'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const src = fs.readFileSync(path.join(path.dirname(fileURLToPath(import.meta.url)), 'run.mjs'), 'utf8'), a = src.indexOf('const order = '), b = src.indexOf('LG.forEach((L, li)'), { title } = await import('data:text/javascript,' + encodeURIComponent(src.slice(a, b)));
let bad = 0; const ok = (n, c, d) => { if (!c) { bad++; console.log('FAIL', n, JSON.stringify(d)); } }, near = (x, y) => Math.abs(x - y) < 1e-12, h = () => .5, T = ['a', 'b', 'c', 'd', 'e', 'f'];
let o = title(T, false, h, h); ok('coins', near(o.a, .25) && near(o.b, .25) && ['c', 'd', 'e', 'f'].every(t => near(o[t], .125)), o); ok('sums to 1', near(Object.values(o).reduce((x, y) => x + y), 1));
o = title(T, false, h, (x, y) => (x === 'f' ? 1 : y === 'f' ? 0 : .5)); ok('a sure winner after round 1', near(o.f, .5), o);
const low = (x, y) => (T.indexOf(x) < T.indexOf(y) ? 1 : 0), up = (x, y) => 1 - low(x, y), beat = (x, y) => (x === 'a' ? (y === 'f' ? 1 : 0) : y === 'a' ? (x === 'f' ? 0 : 1) : .5);      // a beats only f
o = title(T, false, up, beat); ok('fixed: a meets the 4/5 winner', near(o.a, 0), o); const r = title(T, true, up, beat); ok('reseeded: a meets f', r.a === 0 && near(r.f, 0), r);      // up: e and f win round 1; fixed a-e, b-f; reseeded a-f, b-e
ok('the two differ', !near(o.f, r.f), [o, r]); o = title(['a', 'b', 'c', 'd', 'e', 'f', 'g', 'h'], false, h, h); ok('eight teams', Object.values(o).every(v => near(v, .125)), o); o = title(['a', 'b', 'c', 'd'], false, low, low); ok('four teams, best seed', near(o.a, 1), o);
console.log(bad ? `${bad} failed` : 'bracket: 8 of 8'); process.exit(bad ? 1 : 0);
