// Look H4 (KTC_PLAN.md, revision 2): at a fair price, one player or more pieces? Graded with the page's own KTC code.
// usage: node shape.mjs REPO PANEL_JSON            (PANEL_JSON from: python3 -I ktc_check.py REPO RAW KTC --panel PANEL_JSON)
//        node shape.mjs REPO --selftest
import fs from 'fs';
const [ROOT, IN] = process.argv.slice(2), html = fs.readFileSync(`${ROOT}/index.html`, 'utf8');
const N = 3000, SHAPES = [2, 3];

// ---- the page's grading, verbatim ----
const block = (from) => { const i = html.indexOf(from); if (i < 0 || html.indexOf(from, i + 1) >= 0) throw new Error(`not found once: ${from}`); let d = 0, j = html.indexOf('{', i); for (let k = j; ; k++) { if (html[k] === '{') d++; if (html[k] === '}' && !--d) return html.slice(i, k + 1); } };
const evalValues = new Function(`${block('const KTC_ADJ = {')};\n${block('function ktcRaw(p, t, v)')}\nconst st = { adj: 1 }; const topValueOverall = () => 9999;\n${block('function evalValues(aVals, bVals, strength, vmax)')}\nreturn evalValues;`)();
const edge = (one, pcs, top) => { const e = evalValues([one], pcs, 1, top); return (e.effA - e.effB) / Math.max(e.effA, e.effB, 1); };   // above 0: the one-player side is worth more

function rng(a) { return () => { a |= 0; a = a + 0x6D2B79F5 | 0; let t = Math.imul(a ^ a >>> 15, 1 | a); t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t; return ((t ^ t >>> 14) >>> 0) / 4294967296; }; }

export function simulate(P, top, seed = 41, n = N) {
  const out = []; const years = [...new Set(P.map(p => p.season))].sort();
  for (const y of years) {
    const S = P.filter(p => p.season === y), r = rng(seed * 1000 + y);
    for (const k of SHAPES) {
      let got = 0;
      for (let t = 0; got < n && t < n * 400; t++) {
        const ix = new Set(); while (ix.size < k + 1) ix.add(Math.floor(r() * S.length));
        const L = [...ix].map(i => S[i]).sort((a, b) => b.v - a.v), one = L[0], pcs = L.slice(1); if (!(one.v > pcs[0].v)) continue;
        if (Math.abs(edge(one.v, pcs.map(p => p.v), top)) > 0.05) continue;
        const m = (one.v - pcs.reduce((s, p) => s + p.v, 0)) / Math.max(one.v, pcs.reduce((s, p) => s + p.v, 0)), a1 = one.v * one.a2, a2 = pcs.reduce((s, p) => s + p.v * p.a2, 0), h = (a1 - a2) / Math.max(a1, a2) - m;
        const later = (f) => f(one) == null ? null : edge(f(one), pcs.map(f), top);
        out.push({ y, k, one, h, e12: later(p => p.w12), e24: later(p => p.w24), z12: later(p => p.w12 == null ? null : p.off12 ? 0 : p.w12), z24: later(p => p.w24 == null ? null : p.off24 ? 0 : p.w24), raw: pcs.reduce((s, p) => s + p.v, 0) / one.v }); got++;
      }
      if (got < n) throw new Error(`${y}, one for ${k}: only ${got} fair trades found`);
    }
  }
  return out;
}
const share = (T, f) => { const x = T.map(t => t[f]).filter(v => v != null && v !== 0); return x.length ? 100 * x.filter(v => v > 0).length / x.length : NaN; };
export function verdict(T) {
  const yrs = f => [...new Set(T.filter(t => t[f] != null).map(t => t.y))], ok = {};
  for (const side of [1, -1]) {
    const win = (X, f) => side > 0 ? share(X, f) : 100 - share(X, f);
    const each = (X, f12, f24) => win(X, f12) >= 55 && win(X, f24) >= 55 && yrs(f12).filter(y => win(X.filter(t => t.y === y), f12) > 50).length >= 5 && yrs(f24).every(y => win(X.filter(t => t.y === y), f24) > 50);
    ok[side > 0 ? 'one' : 'pieces'] = SHAPES.every(k => each(T.filter(t => t.k === k), 'e12', 'e24') && each(T.filter(t => t.k === k), 'z12', 'z24'));
  }
  return ok.one ? 'the best player' : ok.pieces ? 'more pieces' : 'no lean';
}

function report(P, top) {
  const T = simulate(P, top), f0 = v => v.toFixed(0) + '%';
  console.log(`LOOK H4 (KTC_PLAN.md, revision 2). One player for two or three, called even within 5% by the page's KTC grade (strength 1.00). ${T.length} simulated trades, ${N} per start year and shape, top 200 of KTC's preseason superflex values, starts ${Math.min(...T.map(t => t.y))}-${Math.max(...T.map(t => t.y))}.`);
  console.log(`Statistic: how often the side that got the ONE player is ahead, graded the same way later. In a fair trade the pieces add up to ${T.filter(t => t.k === 2).reduce((s, t, _, a) => s + t.raw / a.length, 0).toFixed(2)}x (two) and ${T.filter(t => t.k === 3).reduce((s, t, _, a) => s + t.raw / a.length, 0).toFixed(2)}x (three) his value.`);
  for (const k of SHAPES) for (const [f, nm] of [['e12', '1 year '], ['e24', '2 years'], ['z12', '1 year , dropped = 0'], ['z24', '2 years, dropped = 0']]) {
    const X = T.filter(t => t.k === k && t[f] != null); console.log(`  one for ${k}, ${nm}: ${f0(share(X, f))} | by start year ${[...new Set(X.map(t => t.y))].map(y => `${y} ${f0(share(X.filter(t => t.y === y), f))}`).join(' ')}`);
  }
  console.log(`  RULE -> ${verdict(T)}`);
  console.log('  reported (both shapes, the one-player side ahead after 1 / 2 years, trades):');
  const cut = (nm, g) => { const X = T.filter(g); if (X.length) console.log(`    ${nm.padEnd(26)} ${f0(share(X, 'e12'))} / ${f0(share(X, 'e24'))} (${X.length})   dropped = 0: ${f0(share(X, 'z12'))} / ${f0(share(X, 'z24'))}`); };
  cut('Hold within 5 points', t => Math.abs(t.h) <= 0.05); cut('he is top 12', t => t.one.rank <= 12); cut('he is 13-36', t => t.one.rank > 12 && t.one.rank <= 36); cut('he is 37 or later', t => t.one.rank > 36);
  cut('he is 24 or under', t => t.one.age < 25); cut('he is 25-27', t => t.one.age >= 25 && t.one.age < 28); cut('he is 28 or over', t => t.one.age >= 28); for (const p of ['QB', 'RB', 'WR', 'TE']) cut(`he is a ${p}`, t => t.one.pos === p);
}

function selftest() {
  let ok = 0, n = 0; const t = (nm, c, note = '') => { n++; ok += !!c; console.log(`${c ? 'ok  ' : 'FAIL'} ${nm}${note ? `  (${note})` : ''}`); };
  const e = evalValues([6000], [6000], 1, 9999); t("the page's grade: equal players are even", e.gapPct === 0 && e.effA === 6000);
  const s = evalValues([8000], [4200, 4200], 1, 9999); t("the page's grade pays extra for the best player", s.vaA > 0 && s.vaB === 0, `+${s.vaA.toFixed(0)}`);
  const r = rng(3), base = []; for (let y = 2020; y < 2026; y++) for (let i = 0; i < 200; i++) base.push({ season: y, id: `p${i}`, pos: ['QB', 'RB', 'WR', 'TE'][i % 4], age: 21 + 11 * r(), a2: 1, rank: i + 1, v: 9999 * Math.exp(-i / 125), off12: false, off24: false });
  const w = (f) => base.map(p => ({ ...p, w12: f(p), w24: p.season <= 2024 ? f(p) : null })), run = (X) => simulate(X, 9999, 7, 400);
  t('stars who fall 30% and nobody else: more pieces', verdict(run(w(p => p.v * (p.rank <= 80 ? 0.7 : 1)))) === 'more pieces');
  t('pieces who fall 40% and stars who hold: the best player', verdict(run(w(p => p.v * (p.rank > 80 ? 0.6 : 1)))) === 'the best player');
  const same = run(w(p => p.v)); t('nothing changes: no lean', verdict(same) === 'no lean', `one ahead ${share(same, 'e24').toFixed(0)}%`);
  t('2025 starts have no 2-year result', same.filter(x => x.y === 2025).every(x => x.e24 === null && x.z24 === null) && same.some(x => x.y === 2024 && x.e24 !== null));
  const off = run(w(p => p.v).map(p => ({ ...p, off12: p.rank > 150, off24: p.rank > 150 }))); t('counting dropped players as 0 hurts the side that holds them', share(off, 'z12') > share(off, 'e12') + 5, `${share(off, 'e12').toFixed(0)}% -> ${share(off, 'z12').toFixed(0)}%`);
  t('every kept trade was even', same.every(x => Math.abs(x.e12) <= 0.0500001) && same.length === 400 * 2 * 6);
  console.log(`${ok} of ${n} passed`); process.exit(ok === n ? 0 : 1);
}
if (IN === '--selftest') selftest(); else { const d = JSON.parse(fs.readFileSync(IN, 'utf8')); report(d.players, d.top); }
