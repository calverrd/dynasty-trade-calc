// The projected draft order's rule for the playoff teams, graded on every rookie draft the built-in leagues have held after a season on Sleeper (Dec 24 2026; README.md beside this).
// Runs the page's own playoffRun (lifted from index.html) on last season's bracket, cut off after each round, and compares with the order the league really drafted in (the draft's
// slot_to_roster_id). Beside it: worst record first for the whole playoff field, the rule the page had. Prints pooled numbers and League A-D only: no league id, league name or team name.
// Usage: node scripts/backtests/draft_order/backtest.mjs [index.html]
import fs from 'fs'; import path from 'path'; import { execFileSync } from 'child_process'; import { fileURLToPath } from 'url';
const ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '../../..'), HTML = fs.readFileSync(process.argv[2] || path.join(ROOT, 'index.html'), 'utf8');
const fn = n => { const i = HTML.indexOf(`    function ${n}(`), j = HTML.indexOf('\n    }\n', i); if (i < 0 || j < 0) throw new Error(`no ${n} in the page`); return HTML.slice(i, j + 6); };
const playoffRun = new Function(`${fn('brTitleGames')}\n${fn('playoffRun')}\nreturn playoffRun;`)();
const get = p => { for (let a = 0; a < 3; a++) { try { return JSON.parse(execFileSync('curl', ['-sS', '-f', '-m', '40', `https://api.sleeper.app/v1/${p}`], { stdio: ['ignore', 'pipe', 'ignore'] }).toString()); } catch (e) { /* again */ } } throw new Error('Sleeper kept failing'); };   // no path printed: it carries a league id
const L = HTML.slice(HTML.indexOf('const DEFAULT_LEAGUES = ['), HTML.indexOf('];', HTML.indexOf('const DEFAULT_LEAGUES = [')));
const LEAGUES = [...L.matchAll(/id: '(\d+)'[\s\S]*?draftOrder: '(\w+)'/g)].map((m, i) => ({ k: 'ABCD'[i], id: m[1], maxpf: m[2] === 'maxpf' }));
const pf = r => r.settings.fpts + (r.settings.fpts_decimal || 0) / 100, wins = r => r.settings.wins + 0.5 * (r.settings.ties || 0), mpf = r => (r.settings.ppts || 0) + (r.settings.ppts_decimal || 0) / 100;
// the bracket as it stood once round r was settled: no later results, and only the teams known by then (round r + 1's, and before any game the ones with a bye)
const cut = (B, r) => { const one = new Set(B.filter(e => Number(e.r) === 1).flatMap(e => [e.t1, e.t2])), t = (e, k) => (Number(e.r) <= r + 1 || (Number(e.r) === 2 && !one.has(e[k])) ? e[k] : null);
  return B.map(e => (Number(e.r) <= r ? { ...e } : { ...e, w: null, l: null, t1: t(e, 't1'), t2: t(e, 't2') })); };
const S = {}, add = (k, err) => { const s = S[k] = S[k] || { n: 0, hit: 0, off: 0, max: 0 }; s.n++; s.hit += err === 0; s.off += err; s.max = Math.max(s.max, err); };
let drafts = 0, inOrder = 0, outRight = 0, outN = 0; const by = {};
for (const lg of LEAGUES) {
  let cur = get(`league/${lg.id}`);
  while (Number(cur.previous_league_id)) {
    const prev = get(`league/${cur.previous_league_id}`), d = get(`league/${cur.league_id}/drafts`).find(x => x.status === 'complete' && x.settings.rounds <= 6);
    const slots = d && get(`draft/${d.draft_id}`).slot_to_roster_id, WB = get(`league/${prev.league_id}/winners_bracket`), R = get(`league/${prev.league_id}/rosters`); cur = prev;
    if (!slots || !WB || !WB.length || WB.some(e => Number(e.p) === 1 && e.w == null)) continue;   // a startup, or no bracket kept
    const real = new Map(Object.entries(slots).filter(([s, r]) => Number(s) && r).map(([s, r]) => [Number(r), Number(s)])), best = R.slice().sort((a, b) => wins(b) - wins(a) || pf(b) - pf(a)), fav = rid => best.findIndex(r => r.roster_id === rid);
    const whole = playoffRun(WB, fav); if (!whole) { console.log(`League ${lg.k}: a bracket that doesn't add up`); continue; }
    const field = best.filter(r => whole.out.has(r.roster_id)).reverse(), base = R.length - field.length, first = R.filter(r => !whole.out.has(r.roster_id));
    if (lg.k === 'C') {   // its own rule: 5-10 by record whichever round they went out in, the final decides 11 and 12, the Toilet Bowl 1-4
      const LB = get(`league/${prev.league_id}/losers_bracket`), t = playoffRun(LB, fav), p3 = LB.find(e => e.p === 3) || {}, inn = field.slice().sort((a, b) => Math.max(whole.R - 1, whole.out.get(a.roster_id)) - Math.max(whole.R - 1, whole.out.get(b.roster_id)));
      const out = best.filter(r => t.out.has(r.roster_id)).sort((a, b) => t.out.get(b.roster_id) - t.out.get(a.roster_id) || (b.roster_id === p3.w) - (a.roster_id === p3.w)), o = [...out, ...inn];
      by.C = by.C || []; by.C.push(`${o.filter((r, i) => real.get(r.roster_id) === i + 1).length} of ${o.length}`); continue;
    }
    drafts++;
    const groups = {}; field.forEach(r => { const k = whole.out.get(r.roster_id); (groups[k] = groups[k] || []).push(real.get(r.roster_id)); });
    const seq = Object.keys(groups).map(Number).sort((a, b) => a - b).map(k => groups[k]), ok = seq.every((g, i) => !i || Math.max(...seq[i - 1]) < Math.min(...g)); inOrder += ok;
    field.forEach((r, i) => add('worst record first (before)', Math.abs(base + 1 + i - real.get(r.roster_id))));
    for (let k = 0; k <= whole.R; k++) { const x = playoffRun(cut(WB, k), fav); if (!x) { console.log(`League ${lg.k}: round ${k} doesn't add up`); continue; }
      field.slice().sort((a, b) => x.out.get(a.roster_id) - x.out.get(b.roster_id)).forEach((r, i) => add(k === whole.R ? 'order they go out: all results in' : `order they go out: ${k ? `round ${k} in` : 'before any game'}`, Math.abs(base + 1 + i - real.get(r.roster_id)))); }
    if (lg.k !== 'B') first.sort((a, b) => (lg.maxpf ? mpf(a) - mpf(b) : 0) || wins(a) - wins(b) || pf(a) - pf(b)).forEach((r, i) => { outN++; outRight += real.get(r.roster_id) === i + 1; });   // League B draws its first ten
    (by[lg.k] = by[lg.k] || []).push(ok ? 'yes' : 'no');
  }
}
console.log(`Leagues A, B and D: ${drafts} rookie drafts held after a season with a finished bracket. Playoff teams' picks in the order they went out: ${inOrder} of ${drafts} (${['A', 'B', 'D'].map(k => `${k} ${by[k].filter(x => x === 'yes').length}/${by[k].length}`).join(', ')})`);
console.log('rule for the playoff teams                    picks  exact  average miss  worst');
Object.entries(S).sort((a, b) => (b[0] < a[0] ? 1 : -1)).sort((a, b) => b[1].off - a[1].off).forEach(([k, s]) => console.log(`${k.padEnd(44)} ${String(s.n).padStart(5)} ${String(s.hit).padStart(6)} ${(s.off / s.n).toFixed(2).padStart(13)} ${String(s.max).padStart(6)}`));
console.log(`Teams outside the playoffs, Leagues A and D, by the rule the page already had (Max PF, record): ${outRight} of ${outN} picks exact`);
console.log(`League C, by its own rule, every result in: ${(by.C || []).join('; ')} picks exact`);
