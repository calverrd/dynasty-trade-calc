// J100 part 5: the live page's Schedule Edge (sfModel, seEdges), cut out of index.html and run as it stood after a given week. Nothing is retyped: only STATS, LINES and the list of names around it are stand-ins.
// node edge_page.mjs index.html STATS_DIR LINES_DIR SEASON "2,3,.."  -> rows [t, w, pos, team, opp, line form?, edge, six inputs (week-centred), points allowed (raw, against the league), group points, group's average so far]
// t = the first week still to play: every game from week t on is unknown to the page (its line only for week t itself). Points come from the page's statsPoints, full PPR.
import fs from 'node:fs';
const [, , HTML, SD, LD, YS, TS] = process.argv, y = Number(YS);
const src = fs.readFileSync(HTML, 'utf8');
const cut = (a, b) => { const i = src.indexOf(a); if (i < 0) throw new Error('missing: ' + a); const j = src.indexOf(b, i + a.length); if (j < 0) throw new Error('missing end: ' + b); return src.slice(i, j); };
const line = a => { const i = src.indexOf(a); if (i < 0) throw new Error('missing: ' + a); return src.slice(i, src.indexOf('\n', i)); };
const parts = [cut('    const STATS_LINEAR =', '    function statsScoringOf('), cut('    function statsPoints(', '\n    }\n') + '\n    }', line('    const STATS_STD_SC ='), line('    const SF_POS ='),
  line('    const TEAM_ALIAS ='), line('    const teamKey = t =>'), cut('    function sfModel(', '    // (Dec 22) Schedule Edge v2'), cut('    const SE2_W = {', '    const SE2_PULL'), line('    const SE2_PULL'), line('    const SE2_CACHE'), cut('    function seEdges(', '    const wksTxt')];
const mk = new Function('P', 'STATS', 'LINES', 'SF', 'linesLoad', 'statsLoad', 'statsPid', `${[...new Set(parts)].join('\n')}\nreturn { sfModel, seEdges, statsPoints, STATS_STD_SC, SE2_W, SE2_CACHE, SF_POS, teamKey };`);
const load = s => { const d = JSON.parse(fs.readFileSync(`${SD}/${s}.json`, 'utf8')), o = r => Object.fromEntries(d.cols.map((c, i) => [c, r[i]])); return { season: s, weeks: d.weeks, players: Object.values(d.players).map(p => ({ sl: p.sl, pos: p.pos, rows: p.rows.map(o) })) }; };
const full = load(y), prev = load(y - 1), LN = JSON.parse(fs.readFileSync(`${LD}/${y}.json`, 'utf8'));
const STATS = { files: { [y - 1]: prev } }, LINES = { data: null }, SF = { cache: {}, metric: 'edge' }, no = () => { throw new Error('the page asked for a file'); };
const pg = mk({}, STATS, LINES, SF, no, no, () => null), sc = pg.STATS_STD_SC, out = [];
const real = {}; for (const pl of full.players) if (pg.SF_POS.includes(pl.pos)) for (const r of pl.rows) { const k = `${pg.teamKey(r.tm)}|${r.w}`; (real[k] ||= { QB: 0, RB: 0, WR: 0, TE: 0, opp: pg.teamKey(r.opp) })[pl.pos] += pg.statsPoints(r, pl.pos, sc); }
const W0 = JSON.parse(JSON.stringify(pg.SE2_W)), setW = (none, ln) => { for (const p of pg.SF_POS) { pg.SE2_W.none[p] = none || W0.none[p]; pg.SE2_W.line[p] = ln || W0.line[p]; } for (const k in pg.SE2_CACHE) delete pg.SE2_CACHE[k]; };
for (const t of TS.split(',').map(Number)) {
  const F = { season: y, weeks: t - 1, players: full.players.map(p => ({ ...p, rows: p.rows.filter(r => r.w < t) })).filter(p => p.rows.length) };
  if (F.players.some(p => p.rows.some(r => r.w >= t))) throw new Error('a future week');
  LINES.data = { season: y, built: `t${t}`, g: LN.map(g => (g[0] > t ? [g[0], g[1], g[2], null, null, g[5]] : g)) };
  SF.cache = { [y - 1]: SF.cache[y - 1] }; if (!SF.cache[y - 1]) delete SF.cache[y - 1];
  const E = {}, M = pg.sfModel(F, sc);
  setW(); for (const p of pg.SF_POS) E[p] = [pg.seEdges(F, sc, p, t).by];
  for (let i = 0; i < 6; i++) { const u = [0, 0, 0, 0, 0, 0]; u[i] = 1; setW(u, u); for (const p of pg.SF_POS) E[p].push(pg.seEdges(F, sc, p, t).by); }
  for (const p of pg.SF_POS) {
    const fpa = {}, off = {};
    for (const d in M.def) { const L = M.def[d][p] || []; if (L.length) fpa[d] = L.reduce((a, e) => a + e.fpa, 0) / L.length - M.lgAvg[p]; }
    for (const k in real) { const [tm, w] = k.split('|'); if (Number(w) < t) { const o = (off[tm] ||= [0, 0]); o[0] += real[k][p]; o[1]++; } }
    for (const k in E[p][0]) { const [tm, ws] = k.split('|'), w = Number(ws), r = real[k]; if (w < t || !r || !off[tm]) continue; out.push([t, w, p, tm, r.opp, E[p][0][k].line ? 1 : 0, ...E[p].map(b => +b[k].e.toFixed(5)), +(fpa[r.opp] ?? 0).toFixed(5), +r[p].toFixed(3), +(off[tm][0] / off[tm][1]).toFixed(5)]); }
  }
}
process.stdout.write(JSON.stringify(out));
