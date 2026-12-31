// The 12-team pick fallback's year discount (b18233a follow-up, Gemini Dec 20). It also graded the Hold card's "ahead about X%" until that came out (Dec 31, the accuracy list).
// Runs the page's own overallPickValue12T, cut out of index.html, with no browser:
//   PICK   a pick with no year defaults to the league's next draft, with the season as a number or a string;
//          a season saved as a string ("2026") gives the same discounts as the number: 2027 -> 1.0, 2028 -> 0.90, 2029+ -> 0.82
// Usage: node tests/site/check_hold_odds.mjs [repo root]
import fs from 'fs'; import path from 'path';
const s = fs.readFileSync(path.join(path.resolve(process.argv[2] || '.'), 'index.html'), 'utf8');
const cut = (from, to) => { const i = s.indexOf(from); if (i < 0) throw new Error('not found: ' + from); const j = s.indexOf(to, i); return s.slice(i, j + to.length); };
const pick = cut('function overallPickValue12T(', 'return Math.round(base * yrMult);\n    }');
const fails = [], passes = [];
const ok = (n, c, d) => (c ? passes : fails).push(`${n}  (${d})`);
const pickFor = first => new Function('DRAFT_YEARS', pick + '\nreturn overallPickValue12T;')([first, first + 1, first + 2]);   // (Dec 24) by the next draft's year: in a renewed league that's its own season
const base = o => Math.round(8200 * Math.exp(-0.062 * Math.max(1, o - 1)) + 80);
for (const first of [2027, 2028]) {
  const f = pickFor(first);
  for (const [yr, m] of [[first, 1.0], [first + 1, 0.90], [first + 2, 0.82], [String(first + 3), 0.82]]) {
    const got = f(6, yr), want = Math.round(base(6) * m);
    ok(`pick fallback, next draft ${first}, ${yr}`, got === want, `got ${got}, want ${want} (x${m})`);
  }
}
// the default year when a pick has none (applyLeaguePickScaling): a string season once made it "20261"
const scaleSrc = cut('function applyLeaguePickScaling(', 'pickObj.k = Math.round(scaled * 1.04);\n    }');
for (const first of [2027, 2028]) {
  const scale = new Function('activeLeague', 'DRAFT_YEARS', pick + '\n' + scaleSrc + '\nreturn applyLeaguePickScaling;')({ season: '2026', numTeams: 10 }, [first, first + 1, first + 2]);
  const po = { rd: 1, tier: 'Mid' }; scale(po);
  const want = pickFor(first)((Math.ceil(10 / 3) + 1 + Math.ceil(20 / 3)) / 2, first);
  ok(`pick with no year, next draft ${first}, 10 teams: that draft's full value`, po.f === want, `got ${po.f}, want ${want}`);
}
console.log('## Pick fallback\n' + passes.map(p => '- ' + p).join('\n') + (fails.length ? '\n## FAIL\n' + fails.map(p => '- ' + p).join('\n') : ''));
process.exit(fails.length ? 1 : 0);
