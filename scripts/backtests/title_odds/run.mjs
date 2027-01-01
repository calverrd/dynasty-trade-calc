// J159 (PLAN.md): the League tab's bye and title chances after Weeks 4 to 12, by the code the page runs. usage: [PART=0/3] node run.mjs LEAGUES.json.gz MEN.json OUT.jsonl
// As in big_leagues/run.mjs: N the League tab itself from Week 4 on (asOf.X, the redraft engine's strengths), D its older weights fed the same lineups, R records alone (every team as good as the next from here on).
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), E = path.join(ROOT, 'redraft/assets/js/engines/'), [A, B, O1] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js');
const core = loadCore(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8')), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), N = 2000, CUTS = [4, 6, 8, 10, 12], out = fs.createWriteStream(O1);
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] }, [PART, OF] = (process.env.PART || '0/1').split('/').map(Number);
LG.forEach((L, li) => {
  if (li % OF !== PART) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), n = ks.length, c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const rows = (k, end) => L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k || end ? t[2] : 0 })));
  const inp = (k, wn, end) => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: L.type || 0, playoffReseed: !!L.reseed, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: 0, div: 0, rid: Number(x.slice(1)) }])), winNow: wn, rules: null, data: { weeks: rows(k, end), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  const end = core.records(inp(regEnd, {}, true), regEnd), table = [...ks].sort((a, b) => end.w[b] - end.w[a] || end.pf[b] - end.pf[a]);
  for (const k of CUTS) {
    const men = MEN[`${L.season}-${k}`]; if (k >= regEnd || !men) continue;
    const rec = core.records(inp(k, {}), k), squad = Object.fromEntries(L.weeks[k - 1].map(t => [`t${t[0]}`, t[3]])), games = k * (L.median ? 2 : 1);
    const state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })),
      matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: i < k ? t[2] : 0 }))) };
    const val = id => { const m = men[id]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; }, owned = new Set(Object.values(squad).flat()), line = {};
    for (const p of EL.SUPER_FLEX) line[p] = Object.keys(men).filter(i => men[i][0] === p && !owned.has(i)).map(i => val(i).value).sort((a, b) => b - a)[2] || 0;
    const over = id => { const v = val(id); return v && { pos: v.pos, value: Math.max(0, v.value - line[v.pos]) }; }, best = f => Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], f, slots, null).total])), now = best(val), asOf = { G: k, w: rec.w, pf: rec.pf, N }, x = inp(k, best(over));
    const T = core({ ...x, asOf: { ...asOf, X: { now, sc: M.withStrength(M.teamScoring(state), now) } } }), D = core({ ...x, asOf }), R = core.sim(x, D, new Float64Array(n).fill(D.mean)); if (!T.X || D.X) throw new Error('the page did not take the strengths');
    ks.forEach((t, i) => { const p = v => v[i] / 100; out.write(JSON.stringify({ lg: li, s: L.season, n, p: L.p, byes: T.byes, type: L.type || 0, reseed: !!L.reseed, k, t: i, seed: table.indexOf(t) + 1, tN: p(T.base.title), tD: p(D.base.title), tR: p(R.title), bN: p(T.base.bye), bD: p(D.base.bye), bR: p(R.bye),
      champ: L.champ === undefined ? null : +(L.champ === Number(t.slice(1))), inb: L.field ? +L.field.includes(Number(t.slice(1))) : null, rest: L.byes ? +L.byes.includes(Number(t.slice(1))) : null }) + '\n'); });
  }
});
out.end(); console.log('done');
