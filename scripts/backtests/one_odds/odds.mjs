// J143 (PLAN.md): both sites' own playoff odds on the same public leagues. usage: [PART=0/3] REDRAFT=<that site's repo> node odds.mjs LEAGUES.json.gz MEN.json OUT.jsonl
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), E = process.env.REDRAFT.replace(/^~/, process.env.HOME) + '/assets/js/engines/', [A, B, OUT] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js');
const core = loadCore(fs.readFileSync(path.join(HERE, '../../../index.html'), 'utf8')), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), N = 2000, CUTS = [4, 6, 8, 10, 12];
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] }, out = fs.createWriteStream(OUT);
const [PART, OF] = (process.env.PART || '0/1').split('/').map(Number);      // a third of the leagues at a time
LG.forEach((L, li) => {
  if (li % OF !== PART) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const rows = (k, end) => L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k || end ? t[2] : 0 })));      // a later week's scores are blank
  const inp = (k, wn, end) => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: 0, playoffReseed: false, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: 0, div: 0, rid: Number(x.slice(1)) }])), winNow: wn, rules: null, data: { weeks: rows(k, end), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  const last = core.records(inp(regEnd, {}, true), regEnd), table = [...ks].sort((a, b) => last.w[b] - last.w[a] || last.pf[b] - last.pf[a]), made = new Set(table.slice(0, L.p));
  for (const k of CUTS) {
    const men = MEN[`${L.season}-${k}`]; if (!men || k >= regEnd) continue;
    const val = id => { const m = men[id]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; }, squad = Object.fromEntries(L.weeks[k - 1].map(t => [`t${t[0]}`, t[3]])), owned = new Set(Object.values(squad).flat());
    const line = {}; for (const p of EL.SUPER_FLEX) line[p] = Object.keys(men).filter(i => men[i][0] === p && !owned.has(i)).map(i => val(i).value).sort((a, b) => b - a)[2] || 0;
    const over = id => { const v = val(id); return v && { pos: v.pos, value: Math.max(0, v.value - line[v.pos]) }; }, best = f => Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], f, slots, null).total])), str = best(val), wn = best(over), rec = core.records(inp(k, {}), k), asOf = { G: k, w: rec.w, pf: rec.pf, N };
    const page = w => { const x = inp(k, w), m = core({ ...x, asOf }); return [x, m]; }, [x, D] = page(wn), [, D0] = page({}), even = core.sim(x, D, new Float64Array(ks.length).fill(D.mean)).po;
    const games = k * (L.median ? 2 : 1), state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })), matchups: inp(k, {}).data.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t.roster_id}`, matchupId: t.matchup_id, points: t.points }))) };
    const Nw = M.playoffOdds(state, { sims: N, strength: str }), Pw = M.playoffOdds(state, { sims: N }); if (Nw.status !== 'simulated' || !Nw.roster || Pw.roster) throw new Error(`league ${li} week ${k}: ${Nw.status}`);
    ks.forEach((t, i) => out.write(JSON.stringify({ lg: li, s: L.season, k, n: L.n, p: L.p, left: regEnd - k, D: D.base.po[i] / 100, D0: D0.base.po[i] / 100, R: even[i] / 100, N: Nw.odds[t].playoff, P: Pw.odds[t].playoff, str: +str[t].toFixed(1), made: +made.has(t) }) + '\n'));
  }
  if (li % 100 === PART) console.log(li + 1, 'of', LG.length);
});
out.end();
