// J100 part 4: the live Scout page's usageMap(), teamWeeks(), missedTeamGames() and SPOT_XFP, cut out of index.html and run as they stood after each week. Stand-ins only for the files and names around them.
// node scout_page.mjs index.html STATS_DIR SEASON "4,5,.."  -> { spot: SPOT_XFP, need: 1.25, rows: [[W, id, pos, team, last-3 expected points a game, has expected points, team games missed, all games' expected points a game, games]] }
import fs from 'node:fs';
const [, , HTML, SD, YS, WS] = process.argv, y = Number(YS), src = fs.readFileSync(HTML, 'utf8');
const cut = (a, b) => { const i = src.indexOf(a); if (i < 0) throw new Error('missing: ' + a); const j = src.indexOf(b, i + a.length); if (j < 0) throw new Error('missing end: ' + b); return src.slice(i, j); };
const line = a => { const i = src.indexOf(a); if (i < 0) throw new Error('missing: ' + a); return src.slice(i, src.indexOf('\n', i)); };
const need = src.match(/if \(weak\.has\(p\.pos\)\) \{ sc \*= ([\d.]+);/); if (!need) throw new Error('the need multiplier moved');
if (!src.includes('nL.hasX && !missedTeamGames(p, nu.u) && nL.xfpg >= SPOT_XFP[p.pos]')) throw new Error('the spot-start rule moved');
if (!src.includes('x * (g / (g + 1)) * (rate[p.pos] || 0)')) throw new Error('the usage value moved');
const body = [cut('    const STATS_LINEAR =', '    function statsScoringOf('), cut('    function statsScoringOf(', '    // Offensive keys'), cut('    function statsPoints(', '\n    }\n') + '\n    }', line('    const STATS_STD_SC ='), line('    const TEAM_ALIAS ='), line('    const teamKey = t =>'),
  line('    let USAGE ='), line('    const SPOT_XFP ='), cut('    function usageMap() {', '    // Strong role'), 'let TEAM_WEEKS = { key: "", m: null };', cut('    function teamWeeks() {', '\n    }\n') + '\n    }', cut('    function missedTeamGames(', '\n    }\n') + '\n    }'].join('\n').replace(/const STATS_OFF_RE = .*\n/, m => m);
const mk = new Function('STATS', 'activeLeague', 'owners', 'P', 'scoutSeason', 'statsScoringNow', 'statsPid', 'sidOf', 'statsLoad', 'st', `${body}\nreturn { usageMap, missedTeamGames, SPOT_XFP };`);
const d = JSON.parse(fs.readFileSync(`${SD}/${y}.json`, 'utf8')), STATS = { files: {}, loading: {} }, rows = [];
const all = Object.entries(d.players).filter(([, p]) => ['QB', 'RB', 'WR', 'TE'].includes(p.pos)).map(([id, p]) => ({ id, sl: id, pos: p.pos, rows: p.rows.map(r => { const o = Object.fromEntries(d.cols.map((c, i) => [c, r[i]])); if (o.xfp == null) o.noX = true; return o; }) }));   // noX as the page's loader marks it
const pg = mk(STATS, { id: 'x' }, [], {}, () => y, () => ({ sc: null }), () => null, p => p.sid, () => { throw new Error('the page asked for a file'); }, {});
for (const W of WS.split(',').map(Number)) {
  STATS.files[y] = { weeks: W, built: `w${W}`, players: all.map(p => ({ ...p, rows: p.rows.filter(r => r.w <= W) })).filter(p => p.rows.length) };
  const U = pg.usageMap(), tm = new Map(STATS.files[y].players.map(p => [p.id, p.rows.reduce((a, b) => (b.w > a.w ? b : a)).tm]));
  for (const [id, u] of U) { const a = u.last, b = u.prior, n = a.xg + (b ? b.xg : 0); if (u.lastW > W) throw new Error('a future week'); rows.push([W, id, u.pos, tm.get(id), a.xfpg, a.hasX ? 1 : 0, pg.missedTeamGames({ team: tm.get(id) }, u), n ? (a.xfpg * a.xg + (b ? b.xfpg * b.xg : 0)) / n : 0, a.g + (b ? b.g : 0)]); }
}
process.stdout.write(JSON.stringify({ spot: pg.SPOT_XFP, need: Number(need[1]), rows }));
