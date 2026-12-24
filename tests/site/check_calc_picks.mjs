// The calculator's draft-pick values across league shapes (Dec 14, Gemini's trade calculator confirmation pass: TC-C1, and
// the pass-2 fixes in 8d64fd9 that had no test). Headless Chromium on the hub with a made-up league (fixture.mjs) of each
// size: 8, 10, 12, 14, 24 and 32 teams, superflex and 1QB values (set, not auto: a 24-team 1QB league starts 24 QBs and
// auto prices it as superflex), 5 draft rounds (rounds 1-4 are the same at 4 rounds). It reads
// the hub's own pick rows (P), so every number is the page's. Two rules, no tuned number in either:
//   A. within a draft year, a later pick is never worth more: each half (KTC, FantasyCalc on KTC's scale) and their sum
//      fall or stay level in pick order (the next draft by round and slot, a future year by round); 1 point of slack
//      for rounding
//   B. past the rounds both sources price (rounds 1-4 on the 12-team curve: overall pick 48), both halves decay the same
//      way from their own anchor, so every such pick in a year carries one FantasyCalc / KTC ratio (within 1%, the
//      rounding of picks worth a few hundred). Decaying raw FantasyCalc values and mapping them after breaks it.
//      An 8-team league has no pick past overall 48 at 5 rounds: the test says so for those two shapes.
//   C. (12-team superflex) the Consolidation line at Blend x0.00, x1.00 and on a near-total blowout (TC-C2)
//   D. the 1.01 (Dec 24 2026, NOTES J56): KTC's half is 1.30 x its Early 1st in every shape, the 1.02 stays on the line through Early and Mid, FantasyCalc's half is untouched; a list that prices single
//      slots prices the 1.01 itself; a lottery league averages the new price in
// Negative controls: on b09f236 (before TC-C1 and TC-C2) A and B fail in the 14-32 team shapes (a 14-team 5.01 above the 4.14);
// on 514e1c2 (before 8d64fd9) B fails in the 24- and 32-team shapes (rounds 3-4's FantasyCalc half 1.8x-6.4x KTC).
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_calc_picks.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8794);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {', MODE = { slots: false, lottery: false };
const KTC = JSON.parse(fs.readFileSync(path.join(ROOT, 'ktc.json'), 'utf8')), rdp = (nm, sf) => { const p = KTC.players.find(x => x.position === 'RDP' && x.playerName === nm); return p ? (sf ? p.superflexValues : p.oneQBValues).value : 0; };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`).replace('const LEAGUE_RULES = { ', () => `const LEAGUE_RULES = { ${MODE.lottery ? `'900000000000000001': QUOTA_LOTTERY_RULES, ` : ''}`);
  if (u === '/ktc.json' && MODE.slots) b = Buffer.from(JSON.stringify({ ...KTC, players: KTC.players.concat(Array.from({ length: 12 }, (_, i) => { const v = 9000 - 400 * i; return { playerName: `2027 Pick 1.${String(i + 1).padStart(2, '0')}`, position: 'RDP', superflexValues: { value: v }, oneQBValues: { value: v } }; })) }));
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 400) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function picksFor(n, sf, rounds, extra, more = {}) {
  const { L, body } = buildLeague(ROOT, { n, sf, rounds });
  const slots = ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', sf ? 'SUPER_FLEX' : 'FLEX'];
  const saved = [{ id: L, name: 'Test League', numTeams: n, isSf: sf, ppr: 1, tep: 0, rounds, slots, me: 'Team1', qbValMode: sf ? 'sf' : '1qb', playoffTeams: 6, playoffWeekStart: 15, ...more }];
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg, s]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', s); } catch (e) { /* */ } }, [L, JSON.stringify(saved)]);
  await page.route(/^https?:\/\/(?!localhost)/, async route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' });
    if (/api\.sleeper\.app/.test(u.host)) { const b = body[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/index.html#calc`);
  const ev = s => page.evaluate(x => window.__ev(x), s);
  let ready = false;
  for (let i = 0; i < 150 && !ready; i++) { try { ready = await ev(`activeLeague.id === '${L}' && owners.length === ${n} && P.filter(p => p.pick).length >= ${n * rounds}`); } catch (e) { /* */ } if (!ready) await sleep(400); }
  const out = ready ? JSON.parse(await ev(`JSON.stringify({ y0: (activeLeague.season || 2026) + 1, maxRd: Math.max(...P.filter(p => p.pick).map(p => p.rd)),
      picks: P.filter(p => p.pick && !p.alt).map(p => ({ y: p.year, rd: p.rd, s: p.slot, k: p.k, f: p.f, fr: p.fRaw, name: p.name })) })`)) : null;
  const ex = ready && extra ? await extra(ev) : null;
  await ctx.close();
  return { ready, out, errs, ex };
}

const SHAPES = [];
for (const n of [8, 10, 12, 14, 24, 32]) for (const sf of [true, false]) SHAPES.push([n, sf]);
let shapesWithPast = 0, reachable = SHAPES.length;
// C (12-team superflex only; Dec 14, TC-C2): the trade analysis' Consolidation line says what the totals carry. Blend at
// x0.00 has no value adjustment (the two sources' shares mixed); at x1.00 the KTC-style adjustment goes to the side with the
// best player; on a near-total blowout the totals are split by the graded share (one side down: a negative adjustment)
const consolidation = ev => ev(`JSON.stringify((() => { try { switchTab('calc'); } catch (e) { /* */ }
  const ids = P.map((p, i) => [i, p]).filter(([i, p]) => !p.pick && V[i] > 0).sort((a, b) => V[b[0]] - V[a[0]]).map(x => x[0]);
  const run = (A, B, adj) => { st.src = 'blend'; st.adjAuto = false; st.adj = adj; st.A = A.map(id => ({ id })); st.B = B.map(id => ({ id })); renderCalc();
    const t = ((document.getElementById('tradeAnalysis') || {}).textContent || '').replace(/\\s+/g, ' '), i = t.indexOf('Consolidation'), e = evalTrade(st.A, st.B);   // textContent: the tab may be hidden
    return { t: i >= 0 ? t.slice(i, i + 240).replace(/\\s+/g, ' ') : '', vaA: Math.round(e.vaA), vaB: Math.round(e.vaB) }; };
  const top = ids[0], mid = ids.slice(30, 32);
  let blow = null;
  for (let j = ids.length - 2; j > ids.length - 60 && !blow; j--) { const r = run([top], [ids[j], ids[j + 1]], 1); if (r.vaA < 0 || r.vaB < 0) blow = r; }
  return { mix: run([top], mid, 0), adj: run([top], mid, 1), blow };
})())`).then(JSON.parse);
for (const [n, sf] of SHAPES) {
  const tag = `${n}-team ${sf ? 'superflex' : '1QB'}, 5 rounds`;
  const { ready, out, errs, ex } = await picksFor(n, sf, 5, n === 12 && sf ? consolidation : null);
  if (ex) {
    ok(`C. Blend at x0.00: the Consolidation line says there is no value adjustment: ${ex.mix.t}`, /no value adjustment/.test(ex.mix.t) && !/KTC-style value adjustment/.test(ex.mix.t), JSON.stringify(ex.mix));
    ok(`C. Blend at x1.00: the KTC-style adjustment goes to the side with the best player: ${ex.adj.t}`, /KTC-style value adjustment of [\d,]+ credited/.test(ex.adj.t), JSON.stringify(ex.adj));
    ok(`C. a near-total blowout (one side's adjustment ${ex.blow ? Math.min(ex.blow.vaA, ex.blow.vaB) : 'none found'}): the line says the totals are split`, ex.blow && /split by the graded share/.test(ex.blow.t) && !/credited to the side/.test(ex.blow.t), JSON.stringify(ex.blow));
  }
  ok(`${tag}: the hub built its picks`, ready && out && out.maxRd === 5 && !errs.length, JSON.stringify({ ready, maxRd: out && out.maxRd, errs }));
  if (!out) continue;
  const years = [...new Set(out.picks.map(p => p.y))].sort();
  const badA = [], badB = [];
  let pastN = 0;
  for (const y of years) {
    const ps = out.picks.filter(p => p.y === y && (y === out.y0 ? p.s > 0 : p.s === 0)).sort((a, b) => a.rd - b.rd || a.s - b.s);
    // A: pick order
    for (let i = 1; i < ps.length; i++) for (const h of ['k', 'f', 'sum']) {
      const v = p => (h === 'sum' ? p.k + p.f : p[h]);
      if (v(ps[i]) > v(ps[i - 1]) + 1) badA.push(`${ps[i].name} ${h} ${v(ps[i])} > ${ps[i - 1].name} ${v(ps[i - 1])}`);
    }
    // B: one FantasyCalc / KTC ratio past overall pick 48 (the 12-team 4.12)
    const past = ps.filter(p => (p.rd - 1) * n + (p.s || (n + 1) / 2) > 48 && p.k > 0 && p.f > 0);
    pastN += past.length;
    if (past.length >= 2) {
      const r = past.map(p => p.f / p.k), med = [...r].sort((a, b) => a - b)[Math.floor(r.length / 2)];
      past.forEach((p, i) => { if (Math.abs(r[i] - med) > 0.01 * med) badB.push(`${p.name} f/k ${r[i].toFixed(3)} vs ${med.toFixed(3)}`); });
    }
  }
  { const y = out.y0, at = s0 => out.picks.find(p => p.y === y && p.rd === 1 && p.s === s0), E = rdp(`${y} Early 1st`, sf), M = rdp(`${y} Mid 1st`, sf), line = s0 => Math.round(E - (E - M) * ((s0 - .5) / 12 - 1 / 6) * 3), F = JSON.parse(fs.readFileSync(path.join(ROOT, `data/fc/fc-${sf ? 'sf' : '1qb'}-ppr1-none.json`), 'utf8')).picks, fe = t => F.find(r => r[0] === `${y} 1st (${t})`)[1], fc1 = Math.round(Math.min(fe('Early') + (fe('Early') - fe('Mid')) * .375, fe('Early') * 1.15)); ok(`${tag}: D. the 1.01 is KTC's Early 1st x 1.30 (${at(1).k}), the 1.02 on the line (${at(2).k})`, E > 0 && at(1).k === Math.round(1.3 * E) && Math.abs(at(2).k - line(2)) <= 1 && Math.abs(at(1).fr - fc1) <= 1, JSON.stringify([at(1), at(2), E, M, line(2), fc1])); }
  ok(`${tag}: A. no later pick worth more, in any year (${out.picks.length} picks)`, !badA.length, badA.slice(0, 4).join(' | '));
  // B can't apply where every pick is inside the priced rounds (n x 5 <= 48: 8 teams); said so, not skipped quietly
  if (n * 5 <= 48) { reachable--; ok(`${tag}: B. not reachable here (${n} x 5 = ${n * 5} picks, all inside overall 48), and none read past it`, pastN === 0, `${pastN} picks past 48`); continue; }
  if (pastN >= 2) shapesWithPast++;
  ok(`${tag}: B. one FantasyCalc / KTC ratio past the priced rounds (${pastN} picks)`, pastN >= 2 && !badB.length, pastN < 2 ? 'fewer than 2 picks past overall 48' : badB.slice(0, 4).join(' | '));
}
{ MODE.slots = true; const S = await picksFor(12, true, 4), a = S.out.picks.filter(p => p.y === S.out.y0 && p.rd === 1).map(p => p.k); ok('D. a list with single slots on it: each slot at its own price, the 1.01 too', a.length === 12 && a.every((v, i) => Math.abs(v - (9000 - 400 * i)) <= 1), JSON.stringify(a)); MODE.slots = false; }
{ MODE.lottery = true; const S = await picksFor(12, true, 4, ev => ev(`JSON.stringify(P.filter(p => p.lot && p.rd === 1).map(p => [p.slot, p.k, p.lot, p.ex.k, p.fRaw, p.ex.fRaw]))`).then(JSON.parse), { draftLottery: true, draftOrder: 'standings' }), X = S.ex || [], one = X.map(x => x[3]);
  ok(`D. a lottery league: each slot is the average of where it can land, the 1.01 at its new price (${X.length ? X[0][1] : '-'} for the first)`, X.length === 10 && one[0] === Math.round(1.3 * rdp(`${S.out.y0} Early 1st`, true)) && X.every(x => Math.abs(x[1] - x[2].reduce((t, q, j) => t + q * one[j], 0)) <= 1.5) && Math.abs(X.reduce((t, x) => t + x[1], 0) - one.reduce((t, v) => t + v, 0)) <= 10, JSON.stringify(X.slice(0, 2)).slice(0, 380)); MODE.lottery = false; }
ok(`every shape where rule B can apply had picks for it (${shapesWithPast} of ${reachable})`, reachable >= 8 && shapesWithPast === reachable);
console.log(`\n## Calculator picks: ${pass} of ${pass + fail} passed`);
await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
