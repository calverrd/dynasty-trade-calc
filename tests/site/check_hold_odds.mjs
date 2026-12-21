// The Hold card's odds and the 12-team pick fallback's year discount (b18233a follow-up, Gemini Dec 20).
// Runs the page's own holdHitOdds and overallPickValue12T, cut out of index.html, with no browser:
//   HOLD   (0, 0) -> 50, (+25, 0) -> 70, (-25, 0) -> 30, and the clamp: (+80, +0.5) -> 85 and (-80, -0.5) -> 15
//   PICK   a pick with no year defaults to the league's next draft, with the season as a number or a string;
//          a season saved as a string ("2026") gives the same discounts as the number: 2027 -> 1.0, 2028 -> 0.90, 2029+ -> 0.82
// Usage: node tests/site/check_hold_odds.mjs [repo root]
import fs from 'fs'; import path from 'path';
const s = fs.readFileSync(path.join(path.resolve(process.argv[2] || '.'), 'index.html'), 'utf8');
const cut = (from, to) => { const i = s.indexOf(from); if (i < 0) throw new Error('not found: ' + from); const j = s.indexOf(to, i); return s.slice(i, j + to.length); };
const hold = cut('const HH_FIT', 'return Math.round(100 / (1 + Math.exp(-z)) / 5) * 5; };');
const pick = cut('function overallPickValue12T(', 'return Math.round(base * yrMult);\n    }');
const fails = [], passes = [];
const ok = (n, c, d) => (c ? passes : fails).push(`${n}  (${d})`);
const holdHitOdds = new Function(hold + '\nreturn holdHitOdds;')();
for (const [e, d, want] of [[0, 0, 50], [25, 0, 70], [-25, 0, 30], [80, 0.5, 85], [-80, -0.5, 15], [45, 0.5, 85]]) {
  const got = holdHitOdds(e, d); ok(`Hold odds at edge ${e}, Hit ${d}`, got === want, `got ${got}, want ${want}`);
}
ok('Hold odds: the clamp binds (edge 45 and 80 read the same)', holdHitOdds(45, 0) === holdHitOdds(80, 0), `${holdHitOdds(45, 0)} vs ${holdHitOdds(80, 0)}`);
ok('Hold odds: the clamp is not degenerate (edge 30 reads below edge 45)', holdHitOdds(30, 0) < holdHitOdds(45, 0), `${holdHitOdds(30, 0)} vs ${holdHitOdds(45, 0)}`);
const pickFor = season => new Function('activeLeague', pick + '\nreturn overallPickValue12T;')({ season });
const base = o => Math.round(8200 * Math.exp(-0.062 * Math.max(1, o - 1)) + 80);
for (const season of [2026, '2026']) {
  const f = pickFor(season);
  for (const [yr, m] of [[2027, 1.0], [2028, 0.90], [2029, 0.82], [2030, 0.82]]) {
    const got = f(6, yr), want = Math.round(base(6) * m);
    ok(`pick fallback, season ${JSON.stringify(season)}, ${yr}`, got === want, `got ${got}, want ${want} (x${m})`);
  }
}
// the default year when a pick has none (applyLeaguePickScaling): a string season once made it "20261"
const scaleSrc = cut('function applyLeaguePickScaling(', 'pickObj.k = Math.round(scaled * 1.04);\n    }');
for (const season of [2026, '2026']) {
  const lg = { season, numTeams: 10 }, scale = new Function('activeLeague', pick + '\n' + scaleSrc + '\nreturn applyLeaguePickScaling;')(lg);
  const po = { rd: 1, tier: 'Mid' }; scale(po);
  const want = pickFor(season)((Math.ceil(10 / 3) + 1 + Math.ceil(20 / 3)) / 2, 2027);
  ok(`pick with no year, season ${JSON.stringify(season)}, 10 teams: next draft's full value`, po.f === want, `got ${po.f}, want ${want}`);
}
const f27 = pickFor('2027');
ok('pick fallback rolls over: season "2027" gives 2028 the full value', f27(6, 2028) === Math.round(base(6)), `got ${f27(6, 2028)}`);
console.log('## Hold odds and pick fallback\n' + passes.map(p => '- ' + p).join('\n') + (fails.length ? '\n## FAIL\n' + fails.map(p => '- ' + p).join('\n') : ''));
process.exit(fails.length ? 1 : 0);
