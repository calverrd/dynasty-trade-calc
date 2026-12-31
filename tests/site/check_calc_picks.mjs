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
//      slots prices the 1.01 itself; a lottery league averages the new price in. Only once the order is final (the season complete; set on Sleeper; last season's standings in a renewed league): while
//      a season is on, the 1.01 is only a projection and stays on the line
//   E. one setting a source, the same in every league (the accuracy list, Dec 31 2026; J54 before it): KTC x1.00, Blend's 2-year value x0.50, FantasyCalc x0.15; Blend grades each half at its source's own; a
//      strength set by hand counts for all, and "Back to standard" brings the three back; a fit an earlier version saved for the league is left alone
//   F. (J53) the offer check's line is 44% on KTC and 36% on FantasyCalc: between 12% and that it says nobody has you losing, past both it says lopsided, past one only it names the one; the Trade Finder's "may be
//      rejected" goes by the same lines and has none for Blend; twice the Fair setting where that's more
//   G. (J51) the pick grid's flag: thin lineups for the draft after next, thin or aging for the one after that, nobody for the next one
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

// when: 'on' (the season is being played, the fixture's own state), 'over' (Sleeper has it complete), 'renewed' (next season's league, its draft ahead, no order set yet), 'set' (the same with an order set on Sleeper)
async function picksFor(n, sf, rounds, extra, more = {}, when = 'on') {
  const { L, body } = buildLeague(ROOT, { n, sf, rounds }), lg = body[`/league/${L}`];
  if (when === 'over') lg.status = 'complete';
  if (when === 'renewed' || when === 'set') {
    const old = '900000000000000009', DR = '900000000000000010', R = body[`/league/${L}/rosters`]; body[`/league/${old}`] = { ...lg, league_id: old, status: 'complete' }; body[`/league/${old}/rosters`] = R; Object.assign(lg, { season: '2027', status: 'pre_draft', previous_league_id: old, draft_id: DR });
    body[`/league/${L}/rosters`] = R.map(r => ({ ...r, settings: { ...r.settings, wins: 0, losses: 0, ties: 0, fpts: 0, ppts: 0 } })); body[`/draft/${DR}`] = { draft_id: DR, status: 'pre_draft', season: '2027', settings: { player_type: 1, rounds, teams: n }, draft_order: when === 'set' ? Object.fromEntries(R.map((r, i) => [r.owner_id, i + 1])) : null, slot_to_roster_id: Object.fromEntries(R.map((r, i) => [i + 1, r.roster_id])) };
  }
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
const ONLY12 = process.env.ONLY12 === '1'; for (const n of [8, 10, 12, 14, 24, 32]) for (const sf of [true, false]) if (!ONLY12 || (n === 12 && sf)) SHAPES.push([n, sf]);   // ONLY12=1: the 12-team superflex league alone, to try one change quickly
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
  const { ready, out, errs, ex } = await picksFor(n, sf, 5, n === 12 && sf ? consolidation : null, {}, 'over');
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
  { const y = out.y0, at = s0 => out.picks.find(p => p.y === y && p.rd === 1 && p.s === s0), E = rdp(`${y} Early 1st`, sf), M = rdp(`${y} Mid 1st`, sf), line = s0 => Math.round(E - (E - M) * ((s0 - .5) / 12 - 1 / 6) * 3), F = JSON.parse(fs.readFileSync(path.join(ROOT, `data/fc/fc-${sf ? 'sf' : '1qb'}-ppr1-none.json`), 'utf8')).picks, fe = t => F.find(r => r[0] === `${y} 1st (${t})`)[1], fc1 = Math.round(Math.min(fe('Early') + (fe('Early') - fe('Mid')) * .375, fe('Early') * 1.15)); ok(`${tag}: D. the 1.01 is KTC's Early 1st x 1.30 (${at(1).k}), the 1.02 on the line (${at(2).k})`, E > 0 && at(1).k === Math.round(1.3 * E) && Math.abs(at(2).k - line(2)) <= 1 && Math.abs(at(1).fr - fc1) <= 1, JSON.stringify([at(1), at(2), E, M, line(2), fc1]));
    if (n === 12) for (const [when, want, words] of [['on', 'line', 'while the season is on the 1.01 is only projected: on the line'], ['renewed', 'own', "a renewed league goes by last season's final order: its own price"], ['set', 'own', 'an order set on Sleeper: its own price']]) {
      const W = await picksFor(n, sf, 5, null, {}, when), w = s0 => W.out && W.out.picks.find(p => p.y === y && p.rd === 1 && p.s === s0), o = W.out ? W.out.picks.filter(p => !(p.y === y && p.rd === 1 && p.s === 1)) : [], same = out.picks.filter(p => !(p.y === y && p.rd === 1 && p.s === 1));
      ok(`${tag}: D. ${words} (${w(1) ? w(1).k : 'no such pick'})`, W.ready && w(1) && (want === 'own' ? w(1).k === Math.round(1.3 * E) : Math.abs(w(1).k - line(1)) <= 1 && w(1).k < 1.2 * E) && Math.abs(w(1).fr - fc1) <= 1 && !W.errs.length, JSON.stringify([w(1), E, line(1), W.errs]));
      if (when === 'on') ok(`${tag}: D. no other pick moves when the season ends (${o.length})`, o.length === same.length && o.length > 30 && o.every((p, i) => p.k === same[i].k && p.f === same[i].f && p.s === same[i].s), JSON.stringify(o.filter((p, i) => !same[i] || p.k !== same[i].k).slice(0, 3)));
    } }
  ok(`${tag}: A. no later pick worth more, in any year (${out.picks.length} picks)`, !badA.length, badA.slice(0, 4).join(' | '));
  // B can't apply where every pick is inside the priced rounds (n x 5 <= 48: 8 teams); said so, not skipped quietly
  if (n * 5 <= 48) { reachable--; ok(`${tag}: B. not reachable here (${n} x 5 = ${n * 5} picks, all inside overall 48), and none read past it`, pastN === 0, `${pastN} picks past 48`); continue; }
  if (pastN >= 2) shapesWithPast++;
  ok(`${tag}: B. one FantasyCalc / KTC ratio past the priced rounds (${pastN} picks)`, pastN >= 2 && !badB.length, pastN < 2 ? 'fewer than 2 picks past overall 48' : badB.slice(0, 4).join(' | '));
}
{ MODE.slots = true; const S = await picksFor(12, true, 4, null, {}, 'over'), a = S.out.picks.filter(p => p.y === S.out.y0 && p.rd === 1).map(p => p.k); ok('D. a list with single slots on it: each slot at its own price, the 1.01 too', a.length === 12 && a.every((v, i) => Math.abs(v - (9000 - 400 * i)) <= 1), JSON.stringify(a)); MODE.slots = false; }
{ MODE.lottery = true; const lots = when => picksFor(12, true, 4, ev => ev(`JSON.stringify(P.filter(p => p.lot && p.rd === 1).map(p => [p.slot, p.k, p.lot, p.ex.k, p.fRaw, p.ex.fRaw]))`).then(JSON.parse), { draftLottery: true, draftOrder: 'standings' }, when), S = await lots('over'), X = S.ex || [], one = X.map(x => x[3]);
  ok(`D. a lottery league: each slot is the average of where it can land, the 1.01 at its new price (${X.length ? X[0][1] : '-'} for the first)`, X.length === 10 && one[0] === Math.round(1.3 * rdp(`${S.out.y0} Early 1st`, true)) && X.every(x => Math.abs(x[1] - x[2].reduce((t, q, j) => t + q * one[j], 0)) <= 1.5) && Math.abs(X.reduce((t, x) => t + x[1], 0) - one.reduce((t, v) => t + v, 0)) <= 10, JSON.stringify(X.slice(0, 2)).slice(0, 380));
  const N = await lots('on'), Y = N.ex || [], E1 = rdp(`${S.out.y0} Early 1st`, true), M1 = rdp(`${S.out.y0} Mid 1st`, true), l1 = E1 - (E1 - M1) * (.5 / 12 - 1 / 6) * 3; ok(`D. the same lottery league while the season is on: the average of the line (${Y.length ? Y[0][1] : '-'})`, Y.length === 10 && Math.abs(Y[0][3] - l1) <= 1 && Y.every(x => Math.abs(x[1] - x[2].reduce((t, q, j) => t + q * Y[j][3], 0)) <= 1.5) && Y[0][1] < X[0][1], JSON.stringify([Y[0] && Y[0].slice(0, 2), Y[0] && Y[0][3], l1])); MODE.lottery = false; }
// ---- E, F, G: how a trade is graded and what's said about it (12-team superflex)
const q1 = body => `JSON.stringify((() => { ${body} })())`;
{ const S = await picksFor(12, true, 4, async ev => {
    const E = JSON.parse(await ev(q1(`localStorage.setItem('dtc_autoadj_' + activeLeague.id, JSON.stringify({ league: activeLeague.id, w: st.w, n: 75, uneven: 75, fit: { ktc: 0.2, fc: 0.9, blend: 0.9 } }));
      const ids = P.map((p, i) => i).filter(i => !P[i].pick && V[i] > 0).sort((a, b) => V[b] - V[a]), A = [ids[0]], B = [ids[20], ids[24]], at = s => { st.src = s; applyAutoAdj(); return [srcAdj('ktc'), srcAdj('fc'), srcAdj('blend'), st.adj]; }; st.adjAuto = true; const o = { k: at('ktc'), f: at('fc'), b: at('blend') };
      o.legs = [evalIds(A, B, 'blend').gapPct, blendOnRows(mixEvals(evalIds(A, B, 'ktc', 1), evalIds(A, B, 'fc', 0.15)), A, B).gapPct, evalIds(A, B, 'ktc', 1).gapPct, evalIds(A, B, 'ktc', 0.4).gapPct]; o.note = document.getElementById('adjNote') ? document.getElementById('adjNote').textContent : [...document.querySelectorAll('span, div')].some(e => !e.children.length && e.textContent.trim() === '(standard)');
      st.adjAuto = false; st.adj = 0.6; o.hand = ['ktc', 'fc', 'blend'].map(srcAdj); all(); const b = document.getElementById('adjBackAuto'); o.say = b ? b.textContent : ''; if (b) b.click(); o.back = [st.adjAuto, ...['ktc', 'fc', 'blend'].map(srcAdj)]; return o;`)));
    const F = JSON.parse(await ev(q1(`st.adjAuto = true; st.src = 'blend'; st.fair = 5; applyAutoAdj(); switchTab('calc'); const mine = T[ME].ids.filter(i => P[i].k > 900 && P[i].fRaw > 0 && !P[i].est), out = {}, n = {}, want = { mid: (k, f) => k > 14 && k < 43 && f > 14 && f < 35, both: (k, f) => k > 46 && f > 38, k: (k, f) => k > 46 && f > 28 && f < 35 && k - f < 19, split: (k, f) => k > 46 && f > -4 && f < 20 };
      owners.filter(o => o !== ME).forEach(o => T[o].ids.filter(i => P[i].k > 900 && P[i].fRaw > 0 && !P[i].est).forEach(b => mine.forEach(a => { const g = m => { const e = evalIds([a], [b], m, srcAdj(m)); return (e.effB - e.effA) / Math.max(e.effA, e.effB, 1) * 100; }, k = g('ktc'), f = g('fc');
        Object.keys(want).forEach(w => { if (!want[w](k, f)) return; n[w] = (n[w] || 0) + 1; if (n[w] > 3) return; st.tA = ME; st.tB = o; st.A = [{ id: a, via: '' }]; st.B = [{ id: b, via: '' }]; renderConsensus('You', 'Them'); (out[w] = out[w] || []).push([Math.round(k), Math.round(f), document.getElementById('consensusBox').textContent.replace(/\\s+/g, ' ')]); }); })));
      st.fair = 15; const wide = [rejectAt('ktc'), rejectAt('fc')]; st.fair = 5; st.A = []; st.B = []; return { out, n, line: [rejectAt('ktc'), rejectAt('fc'), rejectAt('blend')], wide };`)));
    await ev(`(st.A = [], st.B = [], switchTab('calc'), 1)`);
    const idea = JSON.parse(await ev(q1(`const w = []; let n = 0; const was = st.ideaTol; st.ideaTol = 10; for (const src of ['fc', 'ktc']) { st.src = src; applyAutoAdj(); owners.filter(o => o !== ME).slice(0, 6).forEach(o => [null, ...T[ME].ids.filter(i => V[i] > 1500).slice(0, 8)].forEach(id => { const r = partnerIdeas(ME, o, 'ALL', 'balanced', id == null ? null : { id, side: 'send' }); (Array.isArray(r) ? r : r.ideas || []).forEach(x => { n++; const g = ['ktc', 'fc', 'blend'].map(m => { const e = evalIds(x.send.map(y => y.id), x.recv.map(y => y.id), m, srcAdj(m)); return (e.effB - e.effA) / Math.max(e.effA, e.effB, 1) * 100; }); w.push([x.warn.filter(t => /rejected/.test(t)), g]); }); })); } st.ideaTol = was; st.src = 'blend'; applyAutoAdj(); return { n, w };`)).catch(e => JSON.stringify({ err: String(e).slice(0, 120) })));
    const G = JSON.parse(await ev(q1(`renderPickGrid(); const pr = getLeaguePartnerProfiles().rows, q = Math.round(pr.length / 4), thin = pr.slice().sort((a, b) => a.startVal - b.startVal).slice(0, q).map(r => T[r.o].n), old = pr.filter(r => r.age != null).sort((a, b) => b.age - a.age).slice(0, q).map(r => T[r.o].n), t = document.querySelector('#pickGridCard table'), H = [...t.tHead.rows[0].cells].map(c => c.textContent), got = {};
      [...t.tBodies[0].rows].forEach(r => [...r.cells].forEach((c, i) => { const m = /could land early: (.*)$/.exec(c.title || ''); if (m) (got[H[i]] = got[H[i]] || []).push(...m[1].split(/, (?=Team|You)/)); })); return { thin, old, got, H, y: DRAFT_YEARS };`))); return { E, F, G, idea };
  }), { E, F, G, idea } = S.ex || {};
  ok('E. one setting a source, whatever an earlier version saved for the league: KTC x1.00, FantasyCalc x0.15, Blend x0.50', E && [E.k, E.f, E.b].every(x => x[0] === 1 && x[1] === 0.15 && x[2] === 0.5) && E.k[3] === 1 && E.f[3] === 0.15 && E.b[3] === 0.5 && E.note, JSON.stringify(E));
  ok('E. Blend grades each half at its own', E && Math.abs(E.legs[0] - E.legs[1]) < 1e-9 && Math.abs(E.legs[2] - E.legs[3]) > 1, JSON.stringify(E && E.legs)); ok('E. a strength set by hand counts for all, and Back to standard undoes it', E && E.hand.every(x => x === 0.6) && E.say === 'Back to standard' && JSON.stringify(E.back) === '[true,1,0.15,0.5]', JSON.stringify(E && [E.hand, E.say, E.back]));
  ok('F. the lines: 44% on KTC, 36% on FantasyCalc, none for Blend', F && F.line[0] === 44 && F.line[1] === 36 && F.line[2] == null, JSON.stringify(F && F.line)); ok('F. twice the Fair setting only where that is more', F && F.wide[0] === 44 && F.wide[1] === 36, JSON.stringify(F && F.wide));
  for (const [w, re, no, nm] of [['mid', /No value source says you lose this trade — KTC and FantasyCalc both say you win it/, /Lopsided|rejected|Split/, 'ahead by 14 to 35% on both: no warning'], ['both', /Lopsided your way.*about 1 in 8 of the accepted trades/, /No value source/, 'past both lines: lopsided'], ['k', /Might be rejected — KTC says you win by \d+% \(FantasyCalc \+\d+%\)/, /Lopsided/, "past KTC's only: named"], ['split', /Split market — KTC says you win by/, /Lopsided/, 'past KTC, level on FantasyCalc: a split market']]) {
    const L = (F && F.out[w]) || []; ok(`F. ${nm} (${L.length} of ${F ? F.n[w] || 0 : 0} such swaps read)`, L.length > 0 && L.every(x => re.test(x[2]) && !no.test(x[2])), JSON.stringify(L.slice(0, 1))); }
  { const w = (idea && idea.w) || [], bad = w.filter(([t, g]) => t.length !== (g[0] > 44) + (g[1] > 36) || t.some(x => /^Blend/.test(x))), mid = w.filter(([t, g]) => !t.length && (g[0] > 12.5 || g[2] > 12.5)).length; ok(`F. the Trade Finder's "may be rejected" goes by the same lines (${w.length} ideas, ${mid} past 12% and not marked)`, w.length > 20 && mid > 0 && !bad.length, JSON.stringify([idea && idea.err, bad.slice(0, 2)])); }
  if (G) { const o = x => x.map(z => z.replace(/ \(.*$/, '')).sort().join(), y = G.y.map(z => `'${String(z).slice(2)} 1st`), W = nm => [...new Set(nm)].sort().join(); ok('G. the next draft has no flag', !G.got[y[0]], JSON.stringify(G.got[y[0]])); ok('G. the one after: thin lineups only', o(G.got[y[1]] || []) === W(G.thin) && G.thin.length === 3 && (G.got[y[1]] || []).every(x => /\(thin lineup\)$/.test(x)), JSON.stringify([G.got[y[1]], G.thin])); ok('G. two on: thin or aging', o(G.got[y[2]] || []) === W([...G.thin, ...G.old]) && G.old.some(n => !G.thin.includes(n)), JSON.stringify([G.got[y[2]], G.thin, G.old])); }
  else ok('G. the pick grid was read', false);
  ok('E F G no page errors', !S.errs.length, S.errs.join(' | ')); }
if (!ONLY12) ok(`every shape where rule B can apply had picks for it (${shapesWithPast} of ${reachable})`, reachable >= 8 && shapesWithPast === reachable);
console.log(`\n## Calculator picks: ${pass} of ${pass + fail} passed`);
await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
