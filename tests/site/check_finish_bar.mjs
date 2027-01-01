// The player card's rest-of-season bar reads the right table of data/finish-ranges.json for the weeks left (J115, Dec 31 2026), whichever file is in: the one built Dec 9 (one table for
// 2 to 5 weeks left) or January's (one each for 3, 4 and 5, none for 2). No browser: the page's own frRanges, run on made-up seasons.   node tests/site/check_finish_bar.mjs
import fs from 'fs'; import path from 'path'; import { fileURLToPath } from 'url'; import { execFileSync } from 'child_process';
const ROOT = path.join(path.dirname(fileURLToPath(import.meta.url)), '..', '..'), src = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8'); let pass = 0, fail = 0; const ok = (n, c, d) => { c ? pass++ : fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${n}${c ? '' : ` :: ${JSON.stringify(d)}`}`); };
const m = src.match(/function frRanges\(pos, A, F, lastW\) \{[\s\S]*?\n    \}\n/); ok('the page has frRanges', !!m); const run = new Function('FR', `${m ? m[0] : 'function frRanges() {}'} return frRanges;`);
const live = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/finish-ranges.json'), 'utf8'));
// the builder's own tables from made-up rows, in January's shape: a table's shares give away which weeks left it was built for
const py = `import sys, json; sys.argv = ['x', '.']; sys.path.insert(0, 'scripts/report'); import build_ranges as B
rows = [(p, L, f / 10, (0 if f > 150 else 4) if L != 2 else 5, 2020) for p in ('RB', 'WR', 'TE') for L in range(2, 15) for f in range(0, 300)]
print(json.dumps(dict(seasons='2013-2026', step=B.STEP, bands={k: [a, b] for k, (a, b, _, _) in B.WEEKS.items()}, pos=B.build(rows), look=[[L, B.lookup(dict(step=B.STEP, bands={k: [a, b] for k, (a, b, _, _) in B.WEEKS.items()}, pos=B.build(rows)), 'RB', L, 12.0)] for L in range(1, 15)])))`;
const jan = JSON.parse(execFileSync('python3', ['-c', py], { cwd: ROOT, encoding: 'utf8' }));
const A = f => ({ g: 9, usageProj: f, usageComp: f }), F = left => ({ season: 2026, weeks: 18 - left }), at = (doc, left, f = 12) => run(doc)('RB', A(f), F(left), 18 - left);
const share = (doc, k, f) => { const t = doc.pos.RB[k]; return t.p[Math.max(0, Math.min(Math.round((f - t.lo) / doc.step), t.p.length - 1))]; };
const K = { old: L => (L >= 10 ? '10+' : L >= 6 ? '6-9' : '2-5'), jan: L => (L >= 10 ? '10+' : L >= 6 ? '6-9' : L >= 3 ? String(L) : null) }, weeks = [...Array(13)].map((_, i) => i + 2);
if (live.bands['2-5']) ok('the file of Dec 9: every number of weeks left from 2 to 14 reads its band, as before', weeks.every(L => [4, 12, 22].every(f => JSON.stringify((at(live, L, f) || {}).p) === JSON.stringify(share(live, K.old(L), f)))), weeks.map(L => (at(live, L) || {}).b));
ok("January's file: 3, 4 and 5 weeks left each read their own table, 2 has none", weeks.every(L => (K.jan(L) ? (at(jan, L) || {}).b === K.jan(L) && JSON.stringify(at(jan, L).p) === JSON.stringify(share(jan, K.jan(L), 12)) : at(jan, L) === null)), weeks.map(L => (at(jan, L) || {}).b));
ok("the builder's own lookup says the same", jan.look.every(([L, p]) => (K.jan(L) && L > 1 ? JSON.stringify(p) === JSON.stringify(at(jan, L).p) : p === null)), jan.look);
ok('comparisons come from one week either side: 3 weeks left holds rows of 2, and 4 does not', jan.pos.RB['3'].n === 900 && jan.pos.RB['4'].n === 900 && share(jan, '3', 12)[5] > 0 && share(jan, '4', 12)[5] === 0, [share(jan, '3', 12), share(jan, '4', 12)]);
ok('one week left, a season that is over, a man with 2 games: no bar', at(jan, 1) === null && at(live, 1) === null && run(live)('RB', A(12), { season: 2026, weeks: 12, final: true }, 12) === null && run(live)('RB', { ...A(12), g: 2 }, F(6), 12) === null);
ok("a man out three weeks: odds 'once he is playing again' only where a man who plays has a bar", weeks.every(L => { const gone = d => run(d)('RB', A(12), F(L), 18 - L - 3); return !!(gone(jan) || {}).out === !!K.jan(L) && (!live.bands['2-5'] || (gone(live) || {}).out === true); }));
ok('the seasons it names are the file\'s', /\$\{String\(FR\.seasons \|\| ''\)\.replace\('-', '–'\)\}/.test(src) && !/\(2016–2025\) whose role/.test(src));
console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
