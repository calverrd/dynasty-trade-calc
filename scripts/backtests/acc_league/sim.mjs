// J98, test 1, step 2: the live page's own playoffModel / runPlayoffSim on the made-up leagues. node sim.mjs MAIN LEAGUES.json OUT.json [--scramble]
// MAIN: a checkout of origin/main (304e74c7): index.html and scripts/backtests/playoff_odds/po_core.mjs, which runs the page's functions as they are.
// Each league after Weeks 4, 6, 8, 10, 12, as the live card sees it: records, points and Max PF so far, no later score. Two versions: W with a Win Now stand-in, N with none (as the two earlier backtests ran).
// Beside each: the same simulated seasons with every team at the league's average (records only). --scramble: later weeks' scores replaced by noise first; the file must come out the same (no future week is read).
import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
const [MAIN, IN, OUT] = process.argv.slice(2), scr = process.argv.includes('--scramble');
const { loadCore } = await import(pathToFileURL(path.join(MAIN, 'scripts/backtests/playoff_odds/po_core.mjs')).href);
const odds = loadCore(fs.readFileSync(path.join(MAIN, 'index.html'), 'utf8')), rows = [], r3 = x => Math.round(x * 1000) / 1000, CUTS = [4, 6, 8, 10, 12];
const owners = Array.from({ length: 12 }, (_, i) => `t${i}`);
for (const L of JSON.parse(fs.readFileSync(IN, 'utf8'))) for (const c of CUTS) {
  if (c >= L.reg) continue;
  const pts = L.pts.map((p, t) => p.map((x, w) => (scr && w >= c ? 50 + (t * 37 + w * 91) % 100 : x))), T = {};
  const w = new Array(12).fill(0); for (let k = 0; k < c; k++) for (const [a, b] of L.sched[k]) w[pts[a][k] > pts[b][k] ? a : b]++;
  owners.forEach((o, i) => { const sum = a => a.slice(0, c).reduce((x, y) => x + y, 0); T[o] = { r: `${w[i]}-${c - w[i]}-0`, pf: sum(pts[i]), mpf: sum(L.best[i]), rid: i + 1, div: 0 }; });
  const weeks = L.sched.map((g, k) => g.flatMap(([a, b], m) => [a, b].map(t => ({ roster_id: t + 1, matchup_id: m + 1, points: k < c ? pts[t][k] : 0 }))));
  for (const v of ['W', 'N']) {
    const inp = { league: { id: L.id, season: String(L.y), playoffTeams: 6, playoffType: 0, playoffReseed: 0, median: 0, draftOrder: 'record' }, owners, T, winNow: v === 'W' ? Object.fromEntries(owners.map((o, i) => [o, L.wn[c][i]])) : {}, data: { weeks, regEnd: L.reg, state: { season: String(L.y), season_type: 'regular', week: c + 1 } }, rules: null };
    const m = odds(inp); if (m.G !== c || m.left !== L.reg - c) throw new Error('the model read another week');
    const flat = m.mu.map(() => m.mean), mg = m.mpg.reduce((a, b) => a + b, 0) / 12, mx = odds.sim(inp, { ...m, maxpf: true }, m.mu), b0 = odds.sim(inp, m, flat), b1 = odds.sim(inp, { ...m, maxpf: true, mpg: m.mpg.map(() => mg) }, flat);
    for (let i = 0; i < 12; i++) { const q = b => [b.cond.nW[i], b.cond.cW[i], b.cond.nL[i], b.cond.cL[i], b.cond.nA[i], b.cond.cA[i]];
      rows.push([L.id, c, v, i, w[i], r3(T[owners[i]].pf), r3(T[owners[i]].mpf), m.base.po[i], m.base.last[i], mx.last[i], b0.po[i], b0.last[i], b1.last[i], ...q(m.base), ...q(b0)]); }
  }
}
fs.writeFileSync(OUT, JSON.stringify(rows)); console.log(`${rows.length} team rows, 2,000 simulated seasons each${scr ? '; later weeks scrambled' : ''}`);
