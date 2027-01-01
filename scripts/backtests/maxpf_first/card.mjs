// J162, a reading after the run (PLAN.md): the chance of the 1.01 on the League tab's playoff card ("Lowest Max PF") in a league that drafts by lowest Max PF. The card had its own guess at a team's Max PF
// (its weekly average so far again every week, with luck of its own); now it has the tested one. usage: [PART=0/2] node card.mjs OLD_INDEX.html MAXES.json.gz MEN.json OUT.jsonl
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), E = path.join(ROOT, 'redraft/assets/js/engines/'), [H, A, B, O] = process.argv.slice(2), { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js');
// the old page knew no Max PF of a past week; T holds it here
const was = fs.readFileSync(H, 'utf8'), HOLE = 'mp0[i] = asOf ? 0 :'; if (was.split(HOLE).length !== 2) throw new Error('not the page before J162'); const old = loadCore(was.replace(HOLE, 'mp0[i] =')), now = loadCore(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8'));
const LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), out = fs.createWriteStream(O), [PART, OF] = (process.env.PART || '0/1').split('/').map(Number), sum = a => a.reduce((x, y) => x + y, 0);
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] };
LG.forEach((L, li) => {
  if (li % OF !== PART) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] })), col = L.weeks.map(w => Object.fromEntries(w.map((t, j) => [`t${t[0]}`, j]))), maxTo = k => Object.fromEntries(ks.map(t => [t, sum(L.max.slice(0, k).map((m, i) => m[col[i][t]]))]));
  const inp = (k, mp) => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: 0, playoffReseed: false, median: !!L.median, draftOrder: 'maxpf' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: mp[x], div: L.div ? Number(L.div[x.slice(1)]) || 0 : 0, rid: Number(x.slice(1)) }])), winNow: {}, rules: null,
    data: { weeks: L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k ? t[2] : 0 }))), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  const end = now.records(inp(regEnd, maxTo(regEnd)), regEnd), mpE = maxTo(regEnd), table = [...ks].sort((a, b) => end.w[b] - end.w[a] || end.pf[b] - end.pf[a]);
  for (const k of [4, 6, 8, 10, 12]) {
    const men = MEN[`${L.season}-${k}`]; if (k >= regEnd || !men) continue; const mp = maxTo(k), x = inp(k, mp), rec = now.records(x, k), games = k * (L.median ? 2 : 1), val = i => { const m = men[i]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; };
    const st = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })),
      matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: i < k ? t[2] : 0 }))) }, team = Object.fromEntries(L.weeks[k - 1].map((t, j) => [`t${t[0]}`, teamWeek(L.squads[k][j], val, slots, null).total])), X = { now: team, sc: M.withStrength(M.teamScoring(st), team) };
    const asOf = { G: k, w: rec.w, pf: rec.pf, mpf: mp, N: 2000, X }, a = old({ ...x, asOf }), b = now({ ...x, asOf }), seeds = b.divLead ? null : new Set(table.slice(0, L.p)), lo = seeds ? table.filter(t => !seeds.has(t)).sort((p, q) => mpE[p] - mpE[q])[0] : null;
    if (!lo) continue;   // who makes a division league's bracket is the page's own rule: those leagues are left to run.mjs
    ks.forEach((t, i) => out.write(JSON.stringify({ lg: li, s: L.season, k, was: a.base.last[i] / 100, now: b.base.last[i] / 100, y: +(t === lo) }) + '\n'));
  }
});
out.end(); console.log('done');
