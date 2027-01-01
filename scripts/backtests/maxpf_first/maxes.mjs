// J162 (PLAN.md): every team's best possible lineup each week, from what its players really scored (act.py), in saved league seasons whose lineups are only QB, RB, WR, TE and flexes. usage: node maxes.mjs LEAGUES.json.gz ACT.json OUT.json.gz
// Kept: the league as it was, without its players, with max: [week][team] beside weeks: [week][[team, game, points]] and squads [week][team] for the weeks a chance is asked after. Left out: a league where more than MISS of the team-weeks scored
// over the best lineup found here (bonuses, return yards and the like: its Max PF isn't this one).
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), { optimalLineup } = await import(path.join(HERE, '../../../redraft/assets/js/engines/lineup.js')), [A, B, O] = process.argv.slice(2), MISS = .02, CUTS = [1, 2, 3, 4, 6, 8, 10, 12];   // MISS: NUMBERS.md N350
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] }, IDLE = new Set(['BN', 'IR', 'TAXI']);
const LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), ACT = JSON.parse(fs.readFileSync(B)), out = [], why = { lineup: 0, scoring: 0, empty: 0 }; let over = 0, all = 0;
for (const L of LG) {
  if (L.slots.some(s => !EL[s] && !IDLE.has(s))) { why.lineup++; continue; }
  if (L.weeks.some(w => w.every(t => !t[2]))) { why.empty++; continue; }
  const c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const max = L.weeks.map((w, i) => { const a = ACT[`${L.season}-${i + 1}`], val = id => { const m = a[id]; return m ? { pos: m[0], value: m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3] } : null; }; return w.map(t => Math.round(100 * optimalLineup(t[3].filter(id => a[id]), val, slots).total) / 100); });
  const bad = L.weeks.flatMap((w, i) => w.map((t, j) => t[2] > max[i][j] + .1)), miss = bad.filter(Boolean).length / bad.length; all += bad.length; over += bad.filter(Boolean).length;
  if (miss > MISS) { why.scoring++; continue; }
  const { weeks, ...rest } = L; out.push({ ...rest, weeks: weeks.map(w => w.map(t => t.slice(0, 3))), squads: Object.fromEntries(CUTS.filter(k => k <= weeks.length).map(k => [k, weeks[k - 1].map(t => t[3])])), max });
}
fs.writeFileSync(O, zlib.gzipSync(JSON.stringify(out)), { mode: 0o600 }); console.log(`${LG.length} league seasons: ${out.length} kept, ${why.lineup} with other lineup spots, ${why.scoring} with other scoring, ${why.empty} with a week of nothing but zeros; of the offense-only ones ${(100 * over / all).toFixed(2)}% of team-weeks scored over the best lineup`);
