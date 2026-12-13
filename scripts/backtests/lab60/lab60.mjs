// Lab 60 (PLAN.md, filed before this ran): what real trades say picks are worth. Page functions read verbatim from
// index.html; trade log from data/trades; trade-date KTC values from ktc-history.json. No league or trade id is printed.
// Usage: node scripts/backtests/lab60/lab60.mjs [repo root]
import fs from 'fs'; import path from 'path'; import crypto from 'crypto';
const ROOT = path.resolve(process.argv[2] || '.'), J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const src = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8'), L = src.split('\n');
const grab = s => { const i = src.indexOf(s); let d = 0, j = src.indexOf('{', i); for (; j < src.length; j++) { if (src[j] === '{') d++; else if (src[j] === '}' && !--d) break; } return src.slice(i, j + 1); };
const head = L.slice(2828, 2831).join('\n');   // ORD, comment, TIER_FRAC
const pickSrc = ['function cap(', 'function parsePickName(', 'function buildPickTable(', 'function anchorValue(', 'function pickValueFrom('].map(grab).join('\n');
// the decay constant is swapped in per scheme, so this runs on index.html before (x0.6) or after (x0.83) Lab 60's change
const DECAY_RE = /Math\.pow\((0\.6|0\.83), rd12 - last\)/;
if (!DECAY_RE.test(pickSrc)) throw new Error('index.html decay line changed: update lab60');
const mkPick = decay => new Function(`const ORD_NAME = {}; ${head}\n${pickSrc.replace(DECAY_RE, `Math.pow(${decay}, rd12 - last)`)}; return { buildPickTable, pickValueFrom };`)();
const P06 = mkPick(0.6), P083 = mkPick(0.83);
const adjI = src.indexOf('const KTC_ADJ'), adjJ = src.indexOf('let V_MAX', adjI), evI = src.indexOf('function evalValues');
const evalValues = new Function('st', 'topValueOverall', src.slice(adjI, adjJ) + grab('function evalValues') + '; return evalValues;')({ adj: 1 }, () => 9999);
const scale = { sf: J('scripts/backtests/lab60/fc_scale_sf.json').toKtc, '1qb': J('scripts/backtests/lab60/fc_scale_1qb.json').toKtc };
const toKtc = fmt => x => { const t = scale[fmt], i = Math.floor(x); if (x >= t.length - 1) return t[t.length - 1] * x / (t.length - 1); return t[i] + (t[i + 1] - t[i]) * (x - i); };
const fcPicks = { sf: J('data/fc/fc-sf-ppr1-none.json').picks.map(r => [r[0], r[1]]), '1qb': J('data/fc/fc-1qb-ppr1-none.json').picks.map(r => [r[0], r[1]]) };

// KTC at the trade date
const kh = J('ktc-history.json'), days = Object.keys(kh.days).sort();
const ktcNow = J('ktc.json').players, sidKey = new Map(ktcNow.filter(p => p.sleeperId && p.position !== 'RDP').map(p => [String(p.sleeperId), `${p.playerName}|${p.position}`]));
const dayOf = t => { const d = new Date(t * 1000).toISOString().slice(0, 10); let k = days[0]; for (const x of days) if (x <= d) k = x; return d < days[0] ? null : k; };
const ktcTables = {};
const ktcTable = (day, fmt) => { const key = day + fmt; if (!ktcTables[key]) { const snap = kh.days[day]; ktcTables[key] = P06.buildPickTable(Object.entries(snap).filter(([k]) => k.endsWith('|RDP')).map(([k, v]) => [k.slice(0, -4), fmt === 'sf' ? v[0] : v[1]])); } return ktcTables[key]; };
const playerVal = (day, fmt, tep, sid) => { const k = sidKey.get(String(sid)); if (!k) return 0; const row = kh.days[day][k]; if (!row) return 0;
  let v = fmt === 'sf' ? row[0] : row[1]; if (k.endsWith('|TE') && tep >= 0.5 && row.length >= 8) v = fmt === 'sf' ? row[tep >= 1.5 ? 4 : tep >= 1 ? 3 : 2] : row[tep >= 1.5 ? 7 : tep >= 1 ? 6 : 5]; return v || 0; };

// a pick's price under a scheme: { leg: 'K' | 'F' | 'B', decay: P06 | P083, lm: bool }
const lmOf = (n, year, rd) => n >= 24 ? (rd === 1 ? 0.90 : rd === 2 ? 0.80 : 0.70) * [1, 0.95, 0.90][Math.max(0, Math.min(2, year - 2027))] : 1;
const pickPrice = (S, day, fmt, n, year, rd) => {
  const k = S.P.pickValueFrom(ktcTable(day, fmt), year, rd, null, n);
  const fcT = S.P.buildPickTable(fcPicks[fmt]), fRaw = S.P.pickValueFrom(fcT, year, rd, null, n);
  const yt = fcT[year], last = yt ? Math.max(...Object.keys(yt).map(Number)) : 0, past = Math.ceil(((rd - 1) * n + (n + 1) / 2) / 12) > last;
  const f = !fRaw ? 0 : past ? S.P.pickValueFrom(fcT, year, rd, null, n, toKtc(fmt)) : toKtc(fmt)(fRaw);
  const base = S.leg === 'K' ? k : S.leg === 'F' ? f : (k && f ? (k + f) / 2 : 0);
  return base * (S.lm ? lmOf(n, year, rd) : 1);
};

// trades
const rows = [];
for (const f of fs.readdirSync(path.join(ROOT, 'data/trades')).filter(x => /^\d{4}-\d{2}\.json$/.test(x)).sort()) {
  const r = J(`data/trades/${f}`), F = Object.fromEntries(r.fields.map((k, i) => [k, i]));
  for (const x of r.rows) rows.push({ id: x[F.id], t: x[F.t], qb: x[F.qb], tep: x[F.tep] || 0, n: x[F.teams], sides: x[F.sides] });
}
const fmtOf = x => (x.qb >= 2 || x.qb * x.n >= 20) ? 'sf' : '1qb';
const lg = x => String(x.id);   // cluster key: each trade is its own cluster (the log has no league ids; README). Was a hash of the id's first 6 characters, which gave the same singleton clusters on the log's random ids

function score(trades, scheme, pickFilter, mult, day0) {
  const out = [];
  for (const x of trades) {
    const day = day0 || dayOf(x.t); if (!day) continue;
    const fmt = fmtOf(x), sideVals = [], sidePick = [];
    let bad = false;
    for (const [pl, pk] of x.sides) {
      const vals = [], pv = [];
      for (const s of pl) { const v = playerVal(day, fmt, x.tep, s); if (!v) { bad = true; break; } vals.push(v); }
      for (const p of pk) { const [y, r] = p.split('.').map(Number); if (!(y >= 2027 && y <= 2029) || !(r >= 1 && r <= 4)) { bad = true; break; }
        let v = pickPrice(scheme, day, fmt, x.n, y, r); if (!v) { bad = true; break; } if (pickFilter(r)) v *= mult; vals.push(v); pv.push(pickFilter(r) ? v : 0); }
      if (bad) break; sideVals.push(vals); sidePick.push(pv.reduce((a, b) => a + b, 0));
    }
    if (bad || sideVals.length !== 2 || !sideVals[0].length || !sideVals[1].length) continue;
    const ev = evalValues(sideVals[0], sideVals[1], 1.0, 9999);
    const recv = sidePick[0] >= sidePick[1] ? 0 : 1, a = recv === 0 ? ev.effA : ev.effB, b = recv === 0 ? ev.effB : ev.effA;
    out.push({ g: (a - b) / Math.max(a, b, 1) * 100, lg: lg(x) });
  }
  return out;
}
const mean = a => a.reduce((s, v) => s + v, 0) / a.length;
let seed = 60; const rnd = () => (seed = (seed * 1664525 + 1013904223) >>> 0) / 2 ** 32;
function ci(res, byLeague) {
  const groups = byLeague ? Object.values(res.reduce((m, r) => ((m[r.lg] = m[r.lg] || []).push(r.g), m), {})) : res.map(r => [r.g]);
  const bs = []; for (let i = 0; i < 2000; i++) { const s = []; for (let j = 0; j < groups.length; j++) s.push(...groups[Math.floor(rnd() * groups.length)]); bs.push(mean(s)); }
  bs.sort((p, q) => p - q); return [bs[49], bs[1949], groups.length];
}
function implied(trades, scheme, filt, day0) { let lo = 0.2, hi = 3; for (let i = 0; i < 40; i++) { const m = (lo + hi) / 2, r = score(trades, scheme, filt, m, day0); if (mean(r.map(z => z.g)) > 0) hi = m; else lo = m; } return (lo + hi) / 2; }
function impliedCI(trades, scheme, filt, byLeague, day0) {
  const base = trades.filter(x => score([x], scheme, filt, 1, day0).length);
  const groups = byLeague ? Object.values(base.reduce((m, x) => ((m[lg(x)] = m[lg(x)] || []).push(x), m), {})) : base.map(x => [x]);
  const ms = []; for (let i = 0; i < 300; i++) { const s = []; for (let j = 0; j < groups.length; j++) s.push(...groups[Math.floor(rnd() * groups.length)]); ms.push(implied(s, scheme, filt, day0)); }
  ms.sort((p, q) => p - q); return [ms[7], ms[292]];
}
const fmtR = (lab, res, byLeague) => { const [l, h, n] = ci(res, byLeague); return `${lab}: ${res.length} trades${byLeague ? `, ${n} leagues` : ''}, mean g ${mean(res.map(r => r.g)).toFixed(2)}% (95% ${l.toFixed(2)} to ${h.toFixed(2)})`; };

const start = Date.UTC(2026, 10, 23) / 1000;
console.log(`Lab 60. Trade log: ${rows.length} trades. KTC history ${days[0]} to ${days[days.length - 1]}; ktc.json ${J('ktc.json').updatedAt}; FantasyCalc cache ${J('data/fc/manifest.json').updated}.`);
// Part A
const A = rows.filter(x => x.t >= start && x.n === 12 && x.sides.length === 2 && x.sides.some(s => s[1].some(p => /\.(3|4)$/.test(p))));
const r34 = r => r === 3 || r === 4;
console.log(`\nPart A: 12-team leagues, Nov 23-Dec 13, trades with a 2027-2029 3rd or 4th: ${A.length} in the log`);
for (const [lab, S] of [['K (KTC pick price)', { leg: 'K', P: P06, lm: false }], ['B (site Blend)', { leg: 'B', P: P06, lm: false }], ['F (FantasyCalc on KTC scale)', { leg: 'F', P: P06, lm: false }]]) {
  const res = score(A, S, r34, 1); console.log('  ' + fmtR(lab, res, false));
  const m = implied(A, S, r34), [ml, mh] = impliedCI(A, S, r34, false); console.log(`     implied multiplier on its 3rd/4th prices: ${m.toFixed(3)} (95% ${ml.toFixed(3)} to ${mh.toFixed(3)})`);
}
// Part B
const deep = x => x.n >= 24 && x.sides.length === 2 && x.sides.some(s => s[1].length);
const Bp = rows.filter(x => x.t >= start && deep(x)), Bs = rows.filter(x => x.t >= Date.UTC(2026, 8, 1) / 1000 && deep(x));
const all = () => true;
for (const [label, set, day0] of [['primary: Nov 23-Dec 13, trade-date KTC', Bp, null], ['sensitivity: Sep 1-Dec 13, today\'s values (labelled: values drift)', Bs, days[days.length - 1]]]) {
  console.log(`\nPart B ${label}: 24- and 32-team leagues, trades with any pick: ${set.length} in the log (24-team ${set.filter(x => x.n === 24).length}, 32-team ${set.filter(x => x.n === 32).length})`);
  for (const [lab, S] of [['S0 site today (x0.6, N82)', { leg: 'B', P: P06, lm: true }], ['S1 sources\' step (x0.83, N82)', { leg: 'B', P: P083, lm: true }], ['S2 sources\' step, no discount', { leg: 'B', P: P083, lm: false }]]) {
    const res = score(set, S, all, 1, day0); if (!res.length) { console.log(`  ${lab}: no usable trades`); continue; }
    console.log('  ' + fmtR(lab, res, true));
    const m = implied(set, S, all, day0), [ml, mh] = impliedCI(set, S, all, true, day0); console.log(`     implied multiplier on all its pick prices: ${m.toFixed(3)} (95% ${ml.toFixed(3)} to ${mh.toFixed(3)})`);
  }
}
