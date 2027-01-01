// The League tab's playoff odds as a standalone function (J8 prep, Dec 13 2026; lab code, the site is unchanged).
// The page's own functions (playoffModel, runPlayoffSim, playoffSeeds, mulberry32, hashStr, ptsOf) are
// read verbatim from index.html at run time and closed over explicit inputs instead of page globals, so this copy can't
// drift from the site: if a function changes in index.html, this runs the new one. po_core_step0.mjs checks that it
// reproduces the page's odds exactly (plain, division-quota and fixed-bracket leagues, and "as of" past weeks).
//
// Usage:
//   import { loadCore } from './po_core.mjs';
//   const playoffOdds = loadCore(fs.readFileSync('index.html', 'utf8'));
//   const m = playoffOdds({ league, owners, T, winNow, data, rules, asOf });
//     league  { id, season, playoffTeams, playoffType, playoffReseed, median, draftOrder }  (the page's activeLeague)
//     owners  team keys in the page's order;  T  { key: { r: 'w-l-t', pf, mpf, div, rid } }  (the page's T)
//     winNow  { key: lineup value } (the page's winNowOf). All 0 (or all equal) = no lineup term: each mean is points per game
//             pulled toward the league mean with weight G / (G + 8). Before Dec 20 all 0 meant raw points per game, which is
//             not the Dec 10 backtest (that shrank toward the league mean); J8 grades with all-equal or all-0 values now.
//     data    { weeks: [Sleeper matchups per week], regEnd, state }  (the page's playoffData())
//     rules   the league's LEAGUE_RULES entry or null;  asOf  { G, w, pf, N } or omitted (live)
//             (Jan 1 2027) asOf.mpf: each team's Max PF by then, for a league that drafts by it (without it: its points). asOf.X = { now, sc }: the strengths of the redraft engine (leagueMath.js withStrength), as the page uses them from Week 4 on; without it the older blend runs (P6 to P10)
//   m.base = { po, bye, title, last, poN, cond } (percent per team in owners order), plus the model's means and spread.
//   playoffOdds.records(inp, upto) = rebuildRecords below: { w, pf } as of week `upto` (for asOf). It was the page's until its
//     week-by-week trend came out (Dec 31 2026); the copy here is that code, unchanged.
//   playoffOdds.sim(inp, m, mu) = the page's runPlayoffSim(m, mu): the same seeded seasons with other scoring means.

// records and points through week `upto`, rebuilt from Sleeper's matchups (commissioner overrides and the median game included)
const REBUILD = `    function rebuildRecords(d, upto) {
      const keyByRid = {}; owners.forEach(k => { keyByRid[T[k].rid] = k; });
      const w = {}, pf = {}; owners.forEach(k => { w[k] = 0; pf[k] = 0; });
      for (let wk = 1; wk <= upto; wk++) {
        const ms = (d.weeks[wk - 1] || []).filter(m => keyByRid[m.roster_id] && m.points != null);
        const byM = {};
        ms.forEach(m => { pf[keyByRid[m.roster_id]] += ptsOf(m); if (m.matchup_id) (byM[m.matchup_id] = byM[m.matchup_id] || []).push(m); });
        Object.values(byM).forEach(pr => {
          if (pr.length !== 2) return;
          const ka = keyByRid[pr[0].roster_id], kb = keyByRid[pr[1].roster_id], sa = ptsOf(pr[0]), sb = ptsOf(pr[1]);
          if (sa > sb) w[ka]++; else if (sb > sa) w[kb]++; else { w[ka] += 0.5; w[kb] += 0.5; }
        });
        if (activeLeague.median && ms.length) {   // Sleeper's extra weekly game against the league median
          const v = ms.map(ptsOf).sort((x, y) => x - y);
          const mid = v.length % 2 ? v[(v.length - 1) / 2] : (v[v.length / 2 - 1] + v[v.length / 2]) / 2;
          ms.forEach(m => { const x = ptsOf(m), k = keyByRid[m.roster_id]; if (x > mid) w[k]++; else if (x === mid) w[k] += 0.5; });
        }
      }
      return { w, pf };
    }`;

function extract(html, startPat) {
  const i = html.indexOf(startPat);
  if (i < 0) throw new Error(`index.html no longer contains "${startPat}"`);
  let j = html.indexOf('{', i), depth = 0, q = null;
  for (; j < html.length; j++) {
    const c = html[j];
    if (q) { if (c === '\\') { j++; continue; } if (c === q) q = null; continue; }
    if (c === "'" || c === '"' || c === '`') { q = c; continue; }
    if (c === '/' && html[j + 1] === '/') { j = html.indexOf('\n', j); continue; }
    if (c === '{') depth++;
    else if (c === '}' && --depth === 0) return html.slice(i, j + 1);
  }
  throw new Error(`unbalanced braces after "${startPat}"`);
}

export function coreSource(html) {
  const PO_N = Number((html.match(/const PO_N = (\d+);/) || [])[1]);
  if (!PO_N) throw new Error('index.html no longer sets PO_N');
  const ptsOf = (html.match(/^\s*const ptsOf = m => [^\n]+$/m) || [])[0];
  if (!ptsOf) throw new Error('index.html no longer defines ptsOf');
  const noGames = (html.match(/^\s*const poNoGames = d => [^\n]+$/m) || [])[0];   // (Dec 24) no schedule, no odds
  if (!noGames) throw new Error('index.html no longer defines poNoGames');
  // (Dec 20) playoffFieldSize too: playoffModel calls it since 982eaa0 (Dec 14), and step 0 failed without it
  const fns = ['mulberry32', 'hashStr', 'playoffFieldSize', 'playoffSeeds', 'benchLeft', 'runPlayoffSim', 'poWeeksIn', 'playoffModel'].filter(n => !['poWeeksIn', 'benchLeft'].includes(n) || html.includes(`function ${n}(`)).map(n => extract(html, `function ${n}(`));
  const rules = { QUOTA_LOTTERY_RULES: extract(html, 'const QUOTA_LOTTERY_RULES = '), DIV_BRACKET_RULES: extract(html, 'const DIV_BRACKET_RULES = ') };
  return { PO_N, ptsOf: ptsOf.trim(), noGames: noGames.trim(), fns, rules };
}

export function builtInRules(html) {
  const { rules } = coreSource(html);
  return Object.fromEntries(Object.entries(rules).map(([k, src]) => [k, new Function(`${src}; return ${k};`)()]));
}

export function loadCore(html) {
  const { PO_N, ptsOf, noGames, fns } = coreSource(html);
  const factory = new Function('env', `
    const { owners, T, activeLeague } = env;
    const LEAGUE_RULES = { [activeLeague.id]: env.rules || undefined }, rulesOf = l => LEAGUE_RULES[l.id] || null;   // (Dec 24) the page asks for them through rulesOf
    const PLAYOFF = { key: env.dataKey || 'lab' };
    let PO_MODEL = { key: '', m: null }, PO_WAIT = false;
    const lgStrength = () => null;   // (Jan 1 2027) the page's strengths from Week 4 on are asked for by a live league only; a lab gives its own in asOf.X, or runs the older blend
    const PO_N = ${PO_N};
    const DRAFT_DUE = null;   // a renewed league before its draft has no odds; the labs' leagues are in season
    const winNowOf = ids => env.winNow[ids] || 0;
    const playoffData = () => env.data;
    ${ptsOf}
    ${noGames}
    ${fns.join('\n')}
    ${REBUILD}
    return { playoffModel, rebuildRecords, runPlayoffSim };`);
  const run = inp => {
    const T = {}; inp.owners.forEach(k => { T[k] = { ...inp.T[k], ids: k }; });   // winNowOf(T[k].ids) -> winNow[k]
    const env = { owners: inp.owners, T, activeLeague: inp.league, rules: inp.rules, data: inp.data, winNow: inp.winNow || {} };
    return factory(env);
  };
  const playoffOdds = inp => run(inp).playoffModel(inp.asOf || undefined);
  playoffOdds.records = (inp, upto) => run(inp).rebuildRecords(inp.data, upto);
  // the page's simulation with other scoring means on the same seeded seasons (e.g. every team at the league mean: the
  // records-only baseline the Dec 10 backtest graded against)
  playoffOdds.sim = (inp, m, mu) => run(inp).runPlayoffSim(m, mu);
  return playoffOdds;
}
