// J158, after the result (Jan 1 2027; a reading of the page as it's built now, no rule is picked from it): in leagues with divisions, the League tab's playoff chances with each division's best in and seeded first, and by the overall
// table, against who was in the real bracket. usage: [PART=0/2] node field.mjs LEAGUES.json.gz MEN.json OUT.jsonl; then python3 field.py OUT.jsonl,...
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), E = path.join(ROOT, 'redraft/assets/js/engines/'), [A, B, O] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js');
const core = loadCore(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8')), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), N = 2000, CUTS = [4, 8, 12], out = fs.createWriteStream(O), [PART, OF] = (process.env.PART || '0/1').split('/').map(Number);
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] };
LG.forEach((L, li) => {
  if (li % OF !== PART || !L.div || !L.field || L.field.length !== L.p) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), n = ks.length, id = x => Number(x.slice(1)), c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const inp = (k, div) => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: 0, playoffReseed: false, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: 0, div: div ? Number(L.div[id(x)]) || 0 : 0, rid: id(x) }])), winNow: {}, rules: null,
    data: { weeks: L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k ? t[2] : 0 }))), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  for (const k of CUTS) {
    const men = MEN[`${L.season}-${k}`]; if (k >= regEnd || !men) continue;
    const rec = core.records(inp(k), k), squad = Object.fromEntries(L.weeks[k - 1].map(t => [`t${t[0]}`, t[3]])), games = k * (L.median ? 2 : 1), val = i => { const m = men[i]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; };
    const state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })),
      matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: i < k ? t[2] : 0 }))) }, now = Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], val, slots, null).total])), X = { now, sc: M.withStrength(M.teamScoring(state), now) }, asOf = { G: k, w: rec.w, pf: rec.pf, N, X };
    const Y = core({ ...inp(k, true), asOf }), Z = core({ ...inp(k, false), asOf }); if (!Y.divLead || Z.divLead) throw new Error('the page did not take the divisions');
    ks.forEach((t, i) => out.write(JSON.stringify({ lg: li, s: L.season, kind: L.kind, k, win: Y.base.po[i] / 100, all: Z.base.po[i] / 100, made: +L.field.includes(id(t)) }) + '\n'));
  }
});
out.end(); console.log('done');
