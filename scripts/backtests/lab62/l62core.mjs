// Lab 62 core (PLAN.md): the page's own trade grading, read verbatim from index.html, plus the trade-log valuation and the
// page's Auto fit (calibrateAdj's objective) on a wider grid. Shared by lab62a.mjs (Part A, here), step0_fit.mjs (Step 0a,
// against the page itself) and l62b.mjs (Part B, GitHub Actions). Prints nothing and holds no league or trade id.
import fs from 'fs'; import path from 'path';

export function loadPage(ROOT) {
  const src = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8'), L = src.split('\n');
  const grab = s => { const i = src.indexOf(s); if (i < 0) throw new Error('index.html: missing ' + s); let d = 0, j = src.indexOf('{', i);
    for (; j < src.length; j++) { if (src[j] === '{') d++; else if (src[j] === '}' && !--d) break; } return src.slice(i, j + 1); };
  const ordAt = L.findIndex(l => l.startsWith('    const ORD = {')), tfAt = L.findIndex(l => l.startsWith('    const TIER_FRAC = {'));
  if (ordAt < 0 || tfAt < ordAt || tfAt - ordAt > 3) throw new Error('index.html: ORD / TIER_FRAC moved');
  const head = L.slice(ordAt, tfAt + 1).join('\n');
  const pickSrc = ['function cap(', 'function parsePickName(', 'function buildPickTable(', 'function anchorValue(', 'function pickValueFrom('].map(grab).join('\n');
  const pick = new Function(`const ORD_NAME = {}; ${head}\n${pickSrc}; return { buildPickTable, pickValueFrom };`)();   // the shipped decay, unchanged
  const adjI = src.indexOf('const KTC_ADJ'), adjJ = src.indexOf('let V_MAX', adjI);
  const evalValues = new Function('st', 'topValueOverall', src.slice(adjI, adjJ) + grab('function evalValues') + '; return evalValues;')({ adj: 1 }, () => 9999);
  // the page's Auto constants, read (not copied), so the lab follows the file it runs on
  const prior = JSON.parse(src.match(/const ADJ_PRIOR = (\{[^}]*\});/)[1].replace(/(\w+):/g, '"$1":'));
  const shrinkN = Number(src.match(/const ADJ_SHRINK_N = (\d+);/)[1]);
  const pageGridMax = Number(src.match(/for \(let k = 0; k <= (\d+\.\d+); k \+= 0\.05\)/)[1]);   // calibrateAdj's sweep (1.5001)
  const fcTe = (() => { const m = src.match(/const fMult = tep >= 1 \? ([\d.]+) : ([\d.]+);/); return { full: Number(m[1]), half: Number(m[2]) }; })();
  return { src, pick, evalValues, prior, shrinkN, pageGridMax, fcTe };
}

// The page's median (calibrateAdj's own helper)
export const median = arr => { const a = arr.slice().sort((x, y) => x - y); const m = a.length >> 1; return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2; };
// The same number without a full sort (exact order statistics), for the bootstrap
export function fastMedian(buf, n) {
  const sel = (lo, hi, k) => { while (lo < hi) { const p = buf[(lo + hi) >> 1]; let i = lo, j = hi;
      while (i <= j) { while (buf[i] < p) i++; while (buf[j] > p) j--; if (i <= j) { const t = buf[i]; buf[i] = buf[j]; buf[j] = t; i++; j--; } }
      if (k <= j) hi = j; else if (k >= i) lo = i; else return buf[k]; } return buf[k]; };
  const m = n >> 1;
  if (n % 2) return sel(0, n - 1, m);
  const hi = sel(0, n - 1, m); let lo = -Infinity; for (let i = 0; i < m; i++) if (buf[i] > lo) lo = buf[i];
  return (lo + hi) / 2;
}

// The page's sweep, k = 0, 0.05, ... (same float steps as calibrateAdj), up to kMax
export function grid(kMax) { const g = []; for (let k = 0; k <= kMax + 0.0001; k += 0.05) g.push(k); return g; }
// calibrateAdj's rule: the first k whose median is lower than the best so far by more than 1e-9; reported rounded to 0.01
export function bestOf(meds, g) { let b = -1; for (let i = 0; i < meds.length; i++) if (b < 0 || meds[i] < meds[b] - 1e-9) b = i; return { k: Math.round(g[b] * 100) / 100, i: b, med: meds[b] }; }

// One trade under one source: side value lists (assets with no value already removed by the caller) -> gap% for each k
export function gapsFor(evalValues, a, b, vmax, g) { return g.map(k => evalValues(a, b, k, vmax).gapPct); }
// Signed gap for the side taking more pieces (Lab 60's control measure)
export function signedMore(evalValues, a, b, vmax, k, moreIsA) { const e = evalValues(a, b, k, vmax), x = moreIsA ? e.effA - e.effB : e.effB - e.effA; return x / Math.max(e.effA, e.effB, 1) * 100; }

// ---------------------------------------------------------------- the trade log and its values
export function loadData(ROOT, page) {
  const J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
  const kh = J('ktc-history.json'), kdays = Object.keys(kh.days).sort();
  const fh = J('fc-history.json'), fdays = Object.keys(fh.days).sort();
  if (JSON.stringify(fh.formats) !== JSON.stringify(['sf12', 'sf16', '1qb12'])) throw new Error('fc-history formats changed');
  const ktcNow = J('ktc.json');
  const sidKey = new Map(ktcNow.players.filter(p => p.sleeperId && p.position !== 'RDP').map(p => [String(p.sleeperId), `${p.playerName}|${p.position}`]));
  const fcFile = { sf: J('data/fc/fc-sf-ppr1-none.json'), '1qb': J('data/fc/fc-1qb-ppr1-none.json') };
  const fcPos = new Map(); for (const f of Object.values(fcFile)) for (const r of f.players) fcPos.set(String(r[0]), r[2]);
  const fcPickT = Object.fromEntries(Object.entries(fcFile).map(([k, f]) => [k, page.pick.buildPickTable(f.picks.map(r => [r[0], r[1]]))]));
  const rows = [];
  for (const f of fs.readdirSync(path.join(ROOT, 'data/trades')).filter(x => /^\d{4}-\d{2}\.json$/.test(x)).sort()) {
    const r = J(`data/trades/${f}`), F = Object.fromEntries(r.fields.map((k, i) => [k, i]));
    for (const x of r.rows) rows.push({ t: x[F.t], qb: x[F.qb], tep: x[F.tep] || 0, n: x[F.teams], ppr: x[F.ppr], sides: x[F.sides] });
  }
  const dayIn = days => t => { const d = new Date(t * 1000).toISOString().slice(0, 10); if (d < days[0]) return null; let k = days[0]; for (const x of days) if (x <= d) k = x; return k; };
  const stamp = { ktcUpdated: ktcNow.updatedAt, ktcDays: [kdays[0], kdays[kdays.length - 1], kdays.length], fcDays: [fdays[0], fdays[fdays.length - 1], fdays.length],
    fcUpdated: J('data/fc/manifest.json').updated, trades: rows.length, first: new Date(Math.min(...rows.map(r => r.t)) * 1000).toISOString().slice(0, 10),
    last: new Date(Math.max(...rows.map(r => r.t)) * 1000).toISOString().slice(0, 10) };
  return { kh, kdays, fh, fdays, sidKey, fcPos, fcPickT, rows, ktcDayOf: dayIn(kdays), fcDayOf: dayIn(fdays), stamp };
}

export const fmtOf = x => (x.qb >= 2 || x.qb * x.n >= 20) ? 'sf' : '1qb';   // the page's useSfValues (Lab 60)

// Values of one trade's sides under one source on one day. Returns null if any asset has no value of that source's own
// (the page would borrow the other source's number by rank; the lab drops the trade and counts it).
export function makeValuer(D, page) {
  const ktcTables = {}, vmaxK = {}, vmaxF = {};
  const ktcTable = (day, fmt) => { const key = day + fmt; if (!ktcTables[key]) ktcTables[key] = page.pick.buildPickTable(Object.entries(D.kh.days[day]).filter(([k]) => k.endsWith('|RDP')).map(([k, v]) => [k.slice(0, -4), fmt === 'sf' ? v[0] : v[1]])); return ktcTables[key]; };
  const tepCol = (fmt, tep) => fmt === 'sf' ? (tep >= 1.5 ? 4 : tep >= 1 ? 3 : 2) : (tep >= 1.5 ? 7 : tep >= 1 ? 6 : 5);   // Lab 60's playerVal
  const ktcRow = (row, k, fmt, tep) => { let v = fmt === 'sf' ? row[0] : row[1]; if (k.endsWith('|TE') && tep >= 0.5 && row.length >= 8) v = row[tepCol(fmt, tep)]; return v || 0; };
  const ktcPlayer = (day, fmt, tep, sid) => { const k = D.sidKey.get(String(sid)); if (!k) return 0; const row = D.kh.days[day][k]; return row ? ktcRow(row, k, fmt, tep) : 0; };
  const ktcMax = (day, fmt, tep) => { const key = day + fmt + tep; if (vmaxK[key] == null) { let m = 0; for (const [k, row] of Object.entries(D.kh.days[day])) if (!k.endsWith('|RDP')) m = Math.max(m, ktcRow(row, k, fmt, tep)); vmaxK[key] = m || 9999; } return vmaxK[key]; };
  const teMult = tep => tep >= 0.5 ? (tep >= 1 ? page.fcTe.full : page.fcTe.half) : 1;
  const fcPlayer = (day, fmt, tep, sid) => { const r = D.fh.days[day]['sid:' + sid]; if (!r) return 0; const v = r[fmt === 'sf' ? 0 : 2] || 0; return D.fcPos.get(String(sid)) === 'TE' ? Math.round(v * teMult(tep)) : v; };
  const fcMax = (day, fmt, tep) => { const key = day + fmt + tep; if (vmaxF[key] == null) { let m = 0; for (const [k, r] of Object.entries(D.fh.days[day])) { if (!k.startsWith('sid:')) continue; const v = r[fmt === 'sf' ? 0 : 2] || 0; m = Math.max(m, D.fcPos.get(k.slice(4)) === 'TE' ? Math.round(v * teMult(tep)) : v); } vmaxF[key] = m || 9999; } return vmaxF[key]; };
  // the picks Lab 60 priced (PLAN.md): the next three drafts, rounds 1-4; a trade with any other pick is dropped (the page values a
  // drafted pick at 0, and rounds 5+ use a separate estimate, N83)
  const pickOk = p => { const [y, r] = p.split('.').map(Number); return y >= 2027 && y <= 2029 && r >= 1 && r <= 4 ? [y, r] : null; };
  // src 'ktc' | 'fc'; day = the source's own day; returns { a, b, vmax, pieces: [nA, nB] } or null
  return function value(x, src, day) {
    if (!day || x.sides.length !== 2) return null;
    const fmt = fmtOf(x), out = [];
    for (const [pl, pk] of x.sides) {
      const vals = [];
      for (const s of pl) { const v = src === 'ktc' ? ktcPlayer(day, fmt, x.tep, s) : fcPlayer(day, fmt, x.tep, s); if (!(v > 0)) return null; vals.push(v); }
      for (const p of pk) { const yr = pickOk(p); if (!yr) return null;
        const v = src === 'ktc' ? page.pick.pickValueFrom(ktcTable(day, fmt), yr[0], yr[1], null, x.n) : page.pick.pickValueFrom(D.fcPickT[fmt], yr[0], yr[1], null, x.n);
        if (!(v > 0)) return null; vals.push(Math.round(v)); }
      out.push(vals);
    }
    // the page's usable filter: each side received something (a FAAB-only side counts, valued at 0)
    if (x.sides.some(s => !(s[0].length || s[1].length || s[2] > 0))) return null;
    return { a: out[0], b: out[1], vmax: src === 'ktc' ? ktcMax(day, fmt, x.tep) : fcMax(day, fmt, x.tep), pieces: x.sides.map(s => s[0].length + s[1].length) };
  };
}
