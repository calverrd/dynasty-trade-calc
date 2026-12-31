// Strategy-tag record lines (Fable review 6, Dec 20). Runs the page's own STRAT_TRACK / STRAT_ONCE / stratTrack, cut out
// of index.html, with no browser:
//   every rule but the young BUY (live) says its seasons are the ones its rules were chosen on; live says its rule was fixed first
//   csell_ir shows no percentage; cbuy_top12 says too few to grade; rbuy_ir and rsell_gap say not shown to beat a coin flip
//   the others show players counted once and "50% = no edge"; every line names the sources it was graded on
// Usage: node tests/site/check_strat_track.mjs [repo root]
import fs from 'fs'; import path from 'path'; import facts from './facts.mjs';
const s = fs.readFileSync(path.join(path.resolve(process.argv[2] || '.'), 'index.html'), 'utf8');
const a = s.indexOf('    const STRAT_TRACK = {'), b = s.indexOf('    const STRAT_INSAMPLE');
if (a < 0 || b < 0) throw new Error('STRAT_TRACK / STRAT_INSAMPLE not found');
const { stratTrack, STRAT_TRACK } = new Function('mf', s.slice(a, b) + '\nreturn { stratTrack, STRAT_TRACK };')(facts.v);   // the model's name comes from model-facts.js, as on the page
const fails = [], passes = [];
const ok = (n, c, d = '') => (c ? passes : fails).push(`${n}${d ? `  (${d})` : ''}`);
const keys = Object.keys(STRAT_TRACK);
ok('every rule has a line', keys.every(k => stratTrack(k).length > 0), keys.join(' '));
for (const k of keys) {
  const t = stratTrack(k);
  ok(`${k}: names the sources`, /DynastyProcess .*FantasyPros.*KTC \/ FantasyCalc/.test(t));
  ok(`${k}: says how its seasons were used`, k === 'live' ? /rule fixed before the test/.test(t) : /seasons its rules were chosen on/.test(t));
  if (k === 'csell_ir') ok('csell_ir: no percentage', !/\d%/.test(t), t.slice(0, 80));
  else if (k === 'cbuy_top12') ok('cbuy_top12: too few to grade', /too few to grade \(7 players\)/.test(t));
  else ok(`${k}: 50% = no edge`, /50% = no edge/.test(t));
  if (k === 'rbuy_ir' || k === 'rsell_gap') ok(`${k}: not shown to beat a coin flip`, /not shown to beat a coin flip/.test(t));
  else ok(`${k}: no coin-flip line`, !/coin flip;/.test(t) && !/not shown to beat/.test(t));
}
ok('no blank where the model is named', keys.every(k => !/undefined|\{|…/.test(stratTrack(k))) && stratTrack('live').includes(facts.v('rookie.name')));
ok('cbuy_gap counts 239 players once', /67% counting each of 239 players once/.test(stratTrack('cbuy_gap')));
ok('rbuy_bucket says players weren\'t counted', /players not counted/.test(stratTrack('rbuy_bucket')));
console.log('## Strategy-tag record lines\n' + passes.map(p => '- ' + p).join('\n') + (fails.length ? '\n## FAIL\n' + fails.map(p => '- ' + p).join('\n') : ''));
process.exit(fails.length ? 1 : 0);
