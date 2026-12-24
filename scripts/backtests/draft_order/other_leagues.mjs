// The same question on other people's dynasty leagues (Dec 24 2026; README.md, "Other leagues"; written before the first run): the public leagues of the built-in leagues' managers, the built-in ones left out.
// A league-season counts when it's dynasty, its bracket is finished, and the next season's league (found by previous_league_id among the same managers' leagues) has held a rookie draft of 6 rounds or
// fewer. Two rules for the playoff teams' picks, graded on the slot each really drafted from: worst record first, and playoffRun's order (all results in). Also whether playoffRun reads every finished
// bracket and names Sleeper's own champion. Prints counts only: no league id, league, team or manager. Usage: node scripts/backtests/draft_order/other_leagues.mjs [seasons, default 2024,2025]
import fs from 'fs'; import path from 'path'; import { execFile } from 'child_process'; import { fileURLToPath } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..'), HTML = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const fn = n => { const i = HTML.indexOf(`    function ${n}(`), j = HTML.indexOf('\n    }\n', i); if (i < 0 || j < 0) throw new Error(`no ${n} in the page`); return HTML.slice(i, j + 6); };
const playoffRun = new Function(`${fn('brTitleGames')}\n${fn('playoffRun')}\nreturn playoffRun;`)();
const once = p => new Promise(r => execFile('curl', ['-sS', '-m', '30', '-w', '\n%{http_code}', `https://api.sleeper.app/v1/${p}`], { maxBuffer: 1 << 27 }, (e, o) => { const i = String(o).lastIndexOf('\n'), c = +String(o).slice(i + 1); if (c === 404) return r(null); try { r(c === 200 ? JSON.parse(String(o).slice(0, i)) : undefined); } catch (x) { r(undefined); } }));
const get = async p => { for (let a = 0; a < 3; a++) { const x = await once(p); if (x !== undefined) return x; await new Promise(r => setTimeout(r, 1500)); } return null; };
const pool = async (L, f, n = 8) => { const out = []; let i = 0; await Promise.all(Array.from({ length: n }, async () => { while (i < L.length) { const k = i++; out[k] = await f(L[k]); } })); return out; };
// the bracket as it stood once round r was settled: no later results, and only the teams known by then (round r + 1's, and before any game the ones with a bye)
const cut = (B, r) => { const one = new Set(B.filter(e => Number(e.r) === 1).flatMap(e => [e.t1, e.t2])), t = (e, k) => (Number(e.r) <= r + 1 || (Number(e.r) === 2 && !one.has(e[k])) ? e[k] : null);
  return B.map(e => (Number(e.r) <= r ? { ...e } : { ...e, w: null, l: null, t1: t(e, 't1'), t2: t(e, 't2') })); };
const SEASONS = (process.argv[2] || '2024,2025').split(',').map(Number), D = HTML.slice(HTML.indexOf('const DEFAULT_LEAGUES = ['), HTML.indexOf('];', HTML.indexOf('const DEFAULT_LEAGUES = ['))), OWN = [...D.matchAll(/id: '(\d+)'/g)].map(m => m[1]);
const mine = new Set(); for (let id of OWN) for (let x = id; Number(x);) { mine.add(x); const l = await get(`league/${x}`); x = l && l.previous_league_id; }
const users = [...new Set((await pool(OWN, id => get(`league/${id}/users`))).flat().filter(Boolean).map(u => u.user_id))];
const byS = {}; for (const y of [...SEASONS, Math.max(...SEASONS) + 1]) { const L = new Map(); (await pool(users, u => get(`user/${u}/leagues/nfl/${y}`))).flat().filter(Boolean).forEach(l => { if (!mine.has(l.league_id)) L.set(l.league_id, l); }); byS[y] = L; }
const wins = r => r.settings.wins + 0.5 * (r.settings.ties || 0), pf = r => r.settings.fpts + (r.settings.fpts_decimal || 0) / 100, S = { read: 0, unread: 0, champ: 0, wrong: 0, leagues: 0, exact: 0, better: 0, worse: 0, same: 0, picks: 0, old: 0, now: 0, oldHit: 0, nowHit: 0, traded: 0 }, size = {};
for (const y of SEASONS) {
  const dyn = [...byS[y].values()].filter(l => l.settings && l.settings.type === 2 && l.status === 'complete'), next = new Map([...byS[y + 1].values()].filter(l => Number(l.previous_league_id)).map(l => [l.previous_league_id, l]));
  await pool(dyn, async l => {
    const [W, R] = [await get(`league/${l.league_id}/winners_bracket`), await get(`league/${l.league_id}/rosters`)]; if (!Array.isArray(W) || !W.length || !Array.isArray(R) || !R.length) return; const fin = W.find(e => Number(e.p) === 1); if (!fin || fin.w == null) return;
    const best = R.slice().sort((a, b) => wins(b) - wins(a) || pf(b) - pf(a)), fav = rid => best.findIndex(r => r.roster_id === rid), x = playoffRun(W, fav);
    if (!x) { S.unread++; const k = `${l.settings.playoff_teams} teams`; size[k] = (size[k] || 0) + 1; return; } S.read++;
    // part-way: the bracket cut off after each round still reads, and nobody already out moves
    for (let r = 0; r < x.R; r++) { const z = playoffRun(cut(W, r), fav); S.part = (S.part || 0) + 1; if (z && z.R === x.R && [...x.out].every(([t, o]) => (o <= r ? z.out.get(t) === o : z.out.get(t) > r))) S.partOk = (S.partOk || 0) + 1; }
    if (x.out.get(fin.w) === x.R + 1 && x.out.get(fin.l) === x.R) S.champ++; else S.wrong++;
    const n = next.get(l.league_id); if (!n) return; const d = (await get(`league/${n.league_id}/drafts`) || []).find(z => z.status === 'complete' && z.settings.rounds <= 6), dd = d && await get(`draft/${d.draft_id}`), sl = dd && dd.slot_to_roster_id; if (!sl) return;
    const real = new Map(Object.entries(sl).filter(([s, r]) => Number(s) && r).map(([s, r]) => [Number(r), Number(s)])), field = best.filter(r => x.out.has(r.roster_id)).reverse(), base = R.length - field.length; if (field.some(r => !real.has(r.roster_id))) return;
    const run = field.slice().sort((a, b) => x.out.get(a.roster_id) - x.out.get(b.roster_id)), miss = o => o.reduce((s, r, i) => s + Math.abs(base + 1 + i - real.get(r.roster_id)), 0), hit = o => o.filter((r, i) => base + 1 + i === real.get(r.roster_id)).length, a = miss(field), b = miss(run);
    S.leagues++; S.picks += field.length; S.old += a; S.now += b; S.oldHit += hit(field); S.nowHit += hit(run); if (b < a) S.better++; else if (b > a) S.worse++; else S.same++;
    // second look (filed after the first run's result): teams out in the same round, by their placement game (Sleeper's p 3, 5, 7: the loser picks first) against worst record first, where the two differ
    const plc = new Map(); W.filter(e => Number(e.p) > 1 && e.w != null).forEach(e => { plc.set(e.w, Number(e.p)); plc.set(e.l, Number(e.p) + 1); });
    field.forEach((r, i) => field.slice(i + 1).forEach(z => { if (x.out.get(r.roster_id) !== x.out.get(z.roster_id) || !plc.has(r.roster_id) || !plc.has(z.roster_id)) return; const byP = plc.get(r.roster_id) > plc.get(z.roster_id), k = real.get(r.roster_id) < real.get(z.roster_id); if (byP) return; S.pairs = (S.pairs || 0) + 1; S.pairRec = (S.pairRec || 0) + k; }));
    const run3 = run.slice().sort((a, b) => x.out.get(a.roster_id) - x.out.get(b.roster_id) || (plc.get(b.roster_id) || 0) - (plc.get(a.roster_id) || 0)), c = miss(run3); S.plc = (S.plc || 0) + c; S.plcHit = (S.plcHit || 0) + hit(run3); S.pb = (S.pb || 0) + (c < b); S.pw = (S.pw || 0) + (c > b);
    const g = {}; field.forEach(r => (g[x.out.get(r.roster_id)] = g[x.out.get(r.roster_id)] || []).push(real.get(r.roster_id))); const q = Object.keys(g).map(Number).sort((u, v) => u - v).map(k => g[k]); S.exact += q.every((z, i) => !i || Math.max(...q[i - 1]) < Math.min(...z));
  });
}
console.log(`${users.length} managers; dynasty league-seasons ${SEASONS.join(', ')} with a finished bracket: ${S.read + S.unread}. The page's reading: ${S.read} read, ${S.unread} not${S.unread ? ` (${Object.entries(size).map(([k, v]) => `${v} with ${k}`).join(', ')})` : ''}; champion and runner-up as Sleeper has them in ${S.champ} of ${S.read}. Cut off after each round: ${S.partOk} of ${S.part} read, everyone already out where he went out`);
console.log(`With a rookie draft the next year: ${S.leagues} leagues, ${S.picks} playoff-team picks`);
console.log(`worst record first:          ${S.oldHit} exact, average miss ${(S.old / S.picks).toFixed(2)}`);
console.log(`in the order they go out:    ${S.nowHit} exact, average miss ${(S.now / S.picks).toFixed(2)}`);
console.log(`Closer by the order they go out in ${S.better} leagues, by worst record in ${S.worse}, the same in ${S.same}; round by round exactly in ${S.exact}`);
console.log(`Second look, same round: placement game's loser first: ${S.plcHit} exact, average miss ${(S.plc / S.picks).toFixed(2)}; closer than worst record in ${S.pb} leagues, further in ${S.pw}. Pairs where the two rules differ: ${S.pairs}, worst record picked first in ${S.pairRec}`);
