// The Draft list's own functions (dlRow, dlCurve, dlWorth, dlValue, dlRank, dlNote, dlNext) lifted out of draft-board.html as written and run in Node: no browser, no hub, no network, a second.
// Beside check_draft_list.mjs, not in place of it: that one drives the real page. This one covers what a made-up league in a browser can't reach cheaply. Each case is able to fail (the Dec 24
// page before Fable's second read fails the row cases (no list of what was read at the nearest), 3a, 4b, 4c and 5):
//   1. the maths: dlValue against the lab's numbers (fixtures/draft_list_cases.json)
//   2. the league's row: 14 odd leagues, and every lineup the page can be handed finds a row in the file
//   3. a rookie with no odds: (a) he sits at his market place exactly, (b) the others keep their order, (c) the browser check's own "again" gives the same order as the page, 18 cases
//   4. the note: (a) a league the file has reads as before, (b) one it doesn't says what was read at the nearest, (c) the count without odds is outside the fold
//   5. "Take next" gives his place on the list whether or not the live model has odds for him
//   6. January from the file: with no outcome on file the note says January; with one it gives PLAN.md's sentence, ahead or behind, outside the fold; a kind of league marked off has no list
//      and says why, and the other kind is untouched
//   7. the note's words follow the file's weight (0.5, 0.75, anything else)
// Usage: node tests/site/check_draft_list_maths.mjs [repo root]
import fs from 'fs'; import path from 'path';
const ROOT = path.resolve(process.argv[2] || '.'), html = fs.readFileSync(path.join(ROOT, 'draft-board.html'), 'utf8').split('\n'), J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const at = t => { const i = html.findIndex(l => l.includes(t)); if (i < 0) throw new Error('not in draft-board.html: ' + t); return i; };
const r0 = at('function dlRow() {'), k0 = at('function dlRank(M, order) {'), k1 = html.findIndex((l, n) => n > k0 && l === '    }'), n0 = at('function dlNote(M, PL) {'), n1 = at('function renderRail');
const src = [html.slice(r0, k0 - 1).join('\n'), html.slice(k0, k1 + 1).join('\n'), html[at('const byList =')], html.slice(n0, n1).join('\n')].join('\n');
const DLfile = J('data/draft-list.json'), BETA = J('data/prospects-beta.json'), CASES = J('tests/site/fixtures/draft_list_cases.json');
const P = new Function('env', `let { S, DL, DLO, POS, esc, byMarket } = env; ${src}\n return { dlRow, dlValue, dlRank, dlNote, dlNext, dlOff, DL_PTD, setDL: d => { DL = d; }, S, DLO };`)({ S: { league: null }, DL: DLfile, DLO: {}, POS: { QB: 1, RB: 1, WR: 1, TE: 1 }, esc: s => String(s), byMarket: (a, b) => a.pl - b.pl });
let pass = 0, fail = 0; const ok = (m, c, x) => { c ? pass++ : fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + JSON.stringify(x).slice(0, 500) : ''}`); };
// 1
let gap = 0, n = 0; for (const c of CASES) for (const [pos, place, t, h, s, v] of c.rows) { gap = Math.max(gap, Math.abs(P.dlValue(DLfile.rows[c.key], pos, place, [t, h, s]) / v - 1)); n++; }
ok(`1. maths: dlValue matches the lab on ${n} values (largest gap ${gap.toExponential(1)})`, gap < 1e-6 && n > 250, gap);
// 2
const row = (teams, spots, sc) => { P.S.league = { total_rosters: teams, roster_positions: spots, scoring_settings: sc }; return P.dlRow(); }, F = k => Array(k).fill('FLEX'), std = ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX'];
const T = [['12 superflex, 2 RB 3 WR 3 FLEX, TE +.5', 12, ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'TE', ...F(3), 'SUPER_FLEX'], { rec: 1, bonus_rec_te: .5 }, '12|1|0.5|1|2|3|3', 0], ['24 teams, one QB', 24, ['QB', 'RB', 'WR', 'WR', 'TE', ...F(2)], { rec: 1, bonus_rec_te: .5 }, '24|0|0.5|1|1|2|2', 0],
  ['20 teams, superflex', 20, [...std, 'SUPER_FLEX'], { rec: 1 }, '24|0|0|1|2|2|1', 2], ['16 teams, one QB', 16, std, { rec: 1 }, '14|0|0|1|2|2|1', 1], ['8 teams, no FLEX, half a point a catch', 8, std.slice(0, 6), { rec: .5 }, '10|0|0|0.5|2|2|1', 2], ['no points a catch', 12, std, { rec: 0 }, '12|0|0|0.5|2|2|1', 1],
  ['no rec setting', 12, std, {}, '12|0|0|1|2|2|1', 0], ['no scoring at all', 12, std, undefined, '12|0|0|1|2|2|1', 0], ['two QBs, a W/T flex', 12, ['QB', 'QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'REC_FLEX'], { rec: 1 }, '12|1|0|1|2|2|1', 0], ['TE +1.5, 4 WR, 5 FLEX', 12, ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'WR', 'TE', ...F(5), 'SUPER_FLEX'], { rec: 1, bonus_rec_te: 1.5 }, '12|1|1|1|2|3|3', 3],
  ['numbers as text', '12', std, { rec: '0.5', bonus_rec_te: '0.5' }, '12|0|0.5|0.5|2|2|1', 0], ['all FLEX, no RB or WR spots', 12, ['QB', 'TE', ...F(6)], { rec: 1 }, '12|0|0|1|1|2|3', 3], ['IDP, kicker and bench spots', 12, [...std, 'IDP_FLEX', 'DL', 'LB', 'DB', 'K', 'DEF', 'BN'], { rec: 1 }, '12|0|0|1|2|2|1', 0], ['a rec setting that isn\'t a number', 12, std, { rec: 'x' }, '12|0|0|1|2|2|1', 0],
  ['4 a passing TD (the file is built at 6)', 12, std, { rec: 1, pass_td: 4 }, '12|0|0|1|2|2|1', 1], ['6 a passing TD', 12, std, { rec: 1, pass_td: 6 }, '12|0|0|1|2|2|1', 0]];
for (const [name, teams, spots, sc, want, snaps] of T) { const r = row(teams, spots, sc), key = r && [r.v.teams, r.v.sf, r.v.tep, r.v.rec, r.v.rb, r.v.wr, r.v.fx].join('|'); const sn = (r && r.snap) || null; ok(`2. row: ${name} -> ${key}${sn && sn.length ? ' (yours has ' + sn.join(', ') + ')' : ''}`, key === want && !!DLfile.rows[key] && !!sn && sn.length === snaps && !/NaN|undefined/.test(sn.join()), { key, want, snap: sn }); }
ok('2. row: every lineup the page can be handed finds a row', (() => { for (const t of [4, 8, 10, 11, 12, 13, 14, 16, 18, 19, 20, 24, 32]) for (const sf of [0, 1]) for (const te of [0, .25, .5, .75, 1, 2]) for (const rc of [0, .25, .5, .75, 1, 2]) for (const rb of [0, 1, 2, 3]) for (const wr of [0, 1, 2, 3, 4]) for (const fx of [0, 1, 2, 3, 4]) if (!row(t, ['QB', ...Array(rb).fill('RB'), ...Array(wr).fill('WR'), 'TE', ...F(fx), ...(sf ? ['SUPER_FLEX'] : [])], { rec: rc, bonus_rec_te: te })) return false; return true; })());
// 3: a made-up market order from the beta file's own newest class
const cls = Math.max(...Object.values(BETA.pos).flatMap(v => v.rows.map(r => r[v.fields.indexOf('yr')]))), pool = [];
for (const [pos, v] of Object.entries(BETA.pos)) { const ix = k => v.fields.indexOf(k); v.rows.filter(r => r[ix('yr')] === cls && r[ix('h')] != null).forEach((r, i) => pool.push({ k: pos + '|' + r[ix('n')].toLowerCase(), pos, name: r[ix('n')], o: [r[ix('t')], r[ix('h')], r[ix('s')]], i })); }
pool.sort((a, b) => a.i - b.i); pool.forEach((e, i) => { e.pl = i + 1; e.mk = i + 1; });
const M = { season: cls }, LGS = [[12, ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'TE', ...F(3), 'SUPER_FLEX'], { rec: 1, bonus_rec_te: .5 }], [12, std, { rec: .5 }], [24, ['QB', 'RB', 'WR', 'WR', 'TE', ...F(2)], { rec: 1, bonus_rec_te: .5 }]];
const rank = (drop, lg = LGS[0]) => { Object.keys(P.DLO).forEach(k => delete P.DLO[k]); const keys = {}; pool.forEach((e, i) => { if (!drop.includes(i)) { P.DLO[`${cls}|${e.k}`] = e.o; keys[e.k] = e.o; } }); row(...lg); const order = pool.map(e => ({ ...e })), R = P.dlRank(M, order); return { order, R, keys }; };
const full = rank([]).order, by = o => o.slice().sort((a, b) => a.dl - b.dl).map(e => e.k), probes = [2, 5, 8, 11, 15, 20, 27, 34, 41].filter(j => j < pool.length), res = probes.map(j => { const o = rank([j]).order; return { mkt: j + 1, with: full[j].dl, without: o[j].dl, dn: o[j].dn, rest: JSON.stringify(by(o).filter(k => k !== o[j].k)) === JSON.stringify(by(full).filter(k => k !== o[j].k)) }; });
ok(`3a. no odds: he sits at his market place exactly (${pool.length} rookies of ${cls}; ${res.map(r => `market ${r.mkt}: ${r.with} with odds, ${r.without} without`).join('; ')})`, pool.length > 40 && res.every(r => r.without === r.mkt && r.dn) && res.some(r => r.with !== r.mkt), res);
ok('3b. no odds: the others keep the order they had among themselves', res.every(r => r.rest), res);
{ const cs = fs.readFileSync(path.join(ROOT, 'tests/site/check_draft_list.mjs'), 'utf8'), a = cs.indexOf('const again ='), b = cs.indexOf('\n', cs.indexOf('let j = 0; return all.map', a)), again = new Function('DL', cs.slice(a, b) + '\nreturn again;')(DLfile); let same = 0, runs = 0;
  for (const drop of [[], [0], [5], [2, 7, 11, 30], [1, 2, 3, 4, 5, 6], pool.map((_, i) => i).filter(i => i % 3 === 0)]) for (const lg of LGS) { const { order, R, keys } = rank(drop, lg); runs++; same += JSON.stringify(by(order)) === JSON.stringify(again({ row: R.v, order }, DLfile.w, keys)); }
  ok(`3c. the browser check's own "again" and the page give the same order in ${same} of ${runs} cases (0 to ${Math.ceil(pool.length / 3)} without odds, three leagues)`, same === runs && runs === 18); }
// 4
const note = drop => { const { order, R } = rank(drop, [P.S.league.total_rosters, P.S.league.roster_positions, P.S.league.scoring_settings]); return P.dlNote(M, { dl: R, all: new Map(order.map(e => [e.k, e])) }); }, txt = s => s.replace(/<details.*$/s, '').replace(/<[^>]+>/g, '');
row(12, ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], { rec: 1 }); const a4 = note([]);
ok('4a. note: a league the file has reads as before, nothing about a nearest setting', /12 teams, superflex, 2 RB, 2 WR, 2 FLEX, full PPR, no TE premium\. <b>In testing\.<\/b> <details/.test(a4) && !/nearest/.test(a4) && /Expect less from a new class/.test(a4), a4);
row(16, ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'WR', 'TE'], { rec: 0, bonus_rec_te: 1.5 }); const b4 = note([]);
ok(`4b. note: a league it doesn't have says so ("${txt(b4).split('league: ')[1]}")`, /14 teams, one QB, 2 RB, 3 WR, 1 FLEX, half PPR, TE \+1 \(the nearest setting on file; yours has 16 teams, 4 WR, no FLEX, no points a catch, TE \+1\.5\)\. /.test(b4), b4);
const c4 = note([3, 9]), d4 = note([3]); ok('4c. note: how many have no odds is outside the fold, one or several', / 2 without odds sit at their market place\./.test(txt(c4)) && / 1 without odds sits at his market place\./.test(txt(d4)) && !/without odds/.test(txt(a4)), txt(c4));
ok('4. note: no NaN / undefined in any of them, or in the two notes for no list', ![a4, b4, c4, d4, P.dlNote({ season: 2024 }, { dl: null, all: new Map() }), P.dlNote({ season: cls }, { dl: null, all: new Map() })].some(s => /NaN|undefined|\[object/.test(s)));
// 5
const nx = P.dlNext({ avail: full.filter(e => e.dl > 2).map(e => ({ ...e, hit: null })) }); ok('5. "Take next" gives his place on the list when the live model has no odds for him', /Take next: <b>[^<]+<\/b>, (QB|RB|WR|TE) <span class="text-xs">\(3 on the list\)<\/span>/.test(nx), nx);
// 6, 7
{ const sfL = [12, ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], { rec: 1 }], qbL = [12, std, { rec: 1 }], clone = () => { const d = JSON.parse(JSON.stringify(DLfile)); Object.values(d.record.pairs).forEach(q => { delete q.tests; delete q.off; }); return d; }, fold = lg => { const { order, R } = rank([], lg); return R ? P.dlNote(M, { dl: R, all: new Map(order.map(e => [e.k, e])) }) : null; };
  const use = f => { const d = clone(); f(d.record.pairs, d); P.setDL(d); return d; };
  use(() => {}); ok('6. no outcome on file: the note says January, and nothing is off', /The 2024 class is its first clean test, in January\.<\/details>$/.test(fold(sfL)) && !/its first clean test, it was/.test(fold(sfL)) && !P.dlOff());
  use(p => { p.superflex.tests = [{ cls: 2024, pct: 4.24 }]; p.oneqb.tests = [{ cls: 2024, pct: -12.06 }]; }); const a6 = fold(sfL), b6 = fold(qbL);
  ok("6. an outcome on file: PLAN's sentence, outside the fold, ahead in one kind of league and behind in the other", /In testing\. On the 2024 class, its first clean test, it was 4\.2% ahead of the market\. 2025 is next\./.test(txt(a6)) && /In testing\. On the 2024 class, its first clean test, it was 12\.1% behind the market\. 2025 is next\./.test(txt(b6)) && !/in January/.test(a6 + b6), [txt(a6), txt(b6)]);
  ok("6. the 2024 class's own note changes once an outcome is on file", /held out as the list's first test/.test(P.dlNote({ season: 2024 }, { dl: null, all: new Map() })) && (use(() => {}), /held for January's test/.test(P.dlNote({ season: 2024 }, { dl: null, all: new Map() }))));
  use(p => { p.superflex.tests = [{ cls: 2024, pct: 0.04 }]; p.oneqb.tests = [{ cls: 2024, pct: 0 }]; }); ok('6. the edge of the rule: a hair above 0 is ahead, 0 itself is behind', /it was 0\.0% ahead of the market/.test(fold(sfL)) && /it was 0\.0% behind the market/.test(fold(qbL)));
  use(p => { p.oneqb.tests = [{ cls: 2024, pct: -41.3 }]; p.oneqb.off = true; p.superflex.tests = [{ cls: 2024, pct: 3 }]; }); const q = rank([], qbL), offNote = P.dlNote(M, { dl: q.R, all: new Map() }), offOn = (row(...qbL), P.dlOff()), sfOn = (row(...sfL), P.dlOff()), s6 = rank([], sfL);
  ok('6. a kind of league marked off: no list, every place blank, and a saved choice of the sort says why; the other kind keeps its list', q.R === null && q.order.every(e => e.dl === null) && offOn === true && /isn't offered in one-QB leagues: it fell under its floor on its first clean test\. This is the market order/.test(offNote) && sfOn === false && !!s6.R && s6.order.every(e => e.dl > 0), { offNote, offOn, sfOn });
  use(p => { p.superflex.off = true; }); ok('6. 24 teams go by the superflex record, off included', rank([], LGS[2]).R === null && rank([], qbL).R !== null);
  const words = w => { use((p, d) => { d.w = w; }); return txt(fold(sfL)).split(' for this league')[0]; }, w7 = [.5, .75, .6].map(words);
  ok("7. the note's words follow the file's weight: a half, three quarters, anything else in per cent", w7[0] === "Take the top name left. Half is the market's price, half is our value" && w7[1] === "Take the top name left. Three quarters is the market's price, a quarter is our value" && w7[2] === "Take the top name left. 60% is the market's price, 40% is our value", w7);
  P.setDL(DLfile); }
ok("2. the page's passing-TD figure is the file's, 6", P.DL_PTD === 6);
console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
