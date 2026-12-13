// R40 check (NUMBERS.md N81): past the last round a source prices, pickValueFrom decays the last round's Late anchor by
// x0.6 a round and -15% across the round. Hold out a priced round, predict it from the round before with the page's own
// functions (buildPickTable / pickValueFrom / anchorValue, read verbatim from index.html), and compare with the round's
// real Early / Mid / Late prices. KTC: superflex and 1QB, 2027-2029; FantasyCalc: superflex and 1QB cache, 2027 (its
// only tiered year). Usage: node scripts/backtests/pick_curve/decay_check.mjs [repo root]
import fs from 'fs'; import path from 'path';
const ROOT = path.resolve(process.argv[2] || '.'), src = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const grab = (s) => { const i = src.indexOf(s); let d = 0, j = src.indexOf('{', i); for (; j < src.length; j++) { if (src[j] === '{') d++; else if (src[j] === '}' && !--d) break; } return src.slice(i, j + 1); };
const lines = src.split('\n'), head = lines.slice(2828, 2831).join('\n');   // ORD, cap, TIER_FRAC (the lines above parsePickName)
const code = head + '\n' + ['function cap(', 'function parsePickName(', 'function buildPickTable(', 'function anchorValue(', 'function pickValueFrom('].map(grab).join('\n');
const fns = new Function(`const ORD_NAME = {1:'1st',2:'2nd',3:'3rd',4:'4th',5:'5th'}; ${code}; return { buildPickTable, pickValueFrom };`)();
const ktc = JSON.parse(fs.readFileSync(path.join(ROOT, 'ktc.json'), 'utf8'));
const fcf = f => JSON.parse(fs.readFileSync(path.join(ROOT, 'data/fc', f), 'utf8'));
const sources = [
  ['KTC SF', ktc.players.filter(p => p.position === 'RDP').map(p => [p.playerName, p.superflexValues.value])],
  ['KTC 1QB', ktc.players.filter(p => p.position === 'RDP').map(p => [p.playerName, p.oneQBValues.value])],
  ['FC SF', fcf('fc-sf-ppr1-none.json').picks.map(r => [r[0], r[1]])],
  ['FC 1QB', fcf('fc-1qb-ppr1-none.json').picks.map(r => [r[0], r[1]])],
];
console.log('ktc.json', ktc.updatedAt, '| FC cache', JSON.parse(fs.readFileSync(path.join(ROOT, 'data/fc/manifest.json'), 'utf8')).updated);
console.log('source   year  held-out round | real Early / Mid / Late | predicted (x0.6, -15%) | error | real ratio Mid(r) / Late(r-1)');
const all = [];
for (const [label, entries] of sources) {
  const full = fns.buildPickTable(entries);
  for (const year of Object.keys(full).map(Number)) {
    const yt = full[year];
    for (let r = 2; r <= 4; r++) {
      if (!yt[r] || yt[r].length < 3 || !yt[r - 1] || yt[r - 1].length < 3) continue;   // tiered rounds only
      const cut = { [year]: Object.fromEntries(Object.entries(yt).filter(([k]) => Number(k) < r)) };
      const slots = { Early: 2.5, Mid: 6.5, Late: 10.5 };
      const real = Object.fromEntries(Object.entries(slots).map(([k, s]) => [k, fns.pickValueFrom(full, year, r, s, 12)]));
      const pred = Object.fromEntries(Object.entries(slots).map(([k, s]) => [k, fns.pickValueFrom(cut, year, r, s, 12)]));
      const err = Object.keys(slots).map(k => (pred[k] - real[k]) / real[k]);
      const late0 = fns.pickValueFrom(full, year, r - 1, 10.5, 12), ratio = real.Mid / late0;
      all.push({ label, r, err, ratio });
      console.log(`${label.padEnd(8)} ${year}  ${r} | ${real.Early} / ${real.Mid} / ${real.Late} | ${pred.Early} / ${pred.Mid} / ${pred.Late} | ${err.map(e => `${e >= 0 ? '+' : ''}${(100 * e).toFixed(0)}%`).join(' ')} | ${ratio.toFixed(2)}`);
    }
  }
}
for (const r of [2, 3, 4]) { const x = all.filter(a => a.r === r); if (!x.length) continue;
  const me = x.flatMap(a => a.err), mid = x.map(a => a.ratio).sort((p, q) => p - q);
  console.log(`round ${r} held out: ${x.length} source-years, mean error ${(100 * me.reduce((s, e) => s + e, 0) / me.length).toFixed(0)}%, median real Mid(r)/Late(r-1) ${mid[mid.length >> 1].toFixed(2)} (range ${mid[0].toFixed(2)}-${mid[mid.length - 1].toFixed(2)})`); }
