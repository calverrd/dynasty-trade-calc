// Self-test of the Value chart (the Trades tab's chart view, #view-chart), from Gemini's audit (Dec 13). Headless Chromium
// on the site checks' made-up league (fixture.mjs) and a second made-up league, the repo's own data files, no network.
// What it checks (CLAUDE.md rule 4: every filter and band non-empty, every fix with a failure injected):
//   1. filters: each position, the search (suffix-insensitive), every owner choice (free agents, mine, contenders,
//      rebuilders, one team) and every strategy-tag choice give a non-empty list in which every row passes, and the count
//      matches the page's own pool
//   2. sorts: value, the two market spreads, the 7-day move and the Picks view's draft order put the rows in order
//      (read with the page's own mktSpread / trendWindow); Show more adds 150 and a filter change starts again at 150
//   3. the Tier Grid on KTC, FantasyCalc and Blend: every asset over the floor is in exactly one cell, the band and column
//      its own value says, each chip prints that source's number, band labels are in the source's terms, the "left out"
//      count is right, and an empty FantasyCalc grid names the floor in FantasyCalc terms
//   4. strategy tags: each tag's rule key fits its call; the chart's pills show the same calls with the rule's record and
//      caveats; the young BUY's pre-draft tier check (QBs Blue Chip only, Dec 14; injected: a young Cornerstone QB priced on his
//      future is no BUY with the rule and a BUY without it); the tags rebuild when the prospect models change (injected: models taken away and put back); the
//      Strategy menu's tooltip comes back after redraft values go missing and return (injected)
//   5. a league switch: an owner choice the new league doesn't have goes back to All, and the chart isn't empty
//   6. the player card's Career view, opened by its own tab and pill and redrawn by the page, with one season's file failing
//      (injected 404) and players.json missing: the seasons that loaded show, the failed one is named, nothing waits for
//      good; the failed season on its own says so too; SELL flags show on the chart (badge or R: SELL tag) and on the card
//   7. rows that ppg.json and bf.json file under the other spelling ("kenny gainwell") are found by KTC's (Kenneth Gainwell)
//   8. phones (390): rows in the two-line list, the filter sheet opens and closes, nothing scrolls sideways
//  10. (Dec 29, the owner) no count of hit seasons ("7× 20+") on any row, table or phone list, and nothing in its place on a phone; every other badge is
//      still there, and the shared badge still has the count for the pages that keep it. Put back on purpose, it has to be found
//   9. the chart writes nothing to localStorage but its list / grid choice; page state is put back after the test
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_chart.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8795);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const DENY = new Set(['/data/stats/2019.json']);   // injected: one season's file fails (players.json isn't in the repo yet either)
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (DENY.has(u) || !f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);

// the made-up league, and a second one with other managers (for the league switch)
const { L, body: SL } = buildLeague(ROOT);
const L2 = '900000000000000002';
for (const [k, v] of Object.entries({ ...SL })) if (k.startsWith(`/league/${L}`)) SL[k.replace(`/league/${L}`, `/league/${L2}`)] = JSON.parse(JSON.stringify(v).replaceAll(`"${L}"`, `"${L2}"`));
SL[`/league/${L2}/users`] = SL[`/league/${L2}/users`].map((u, i) => ({ ...u, user_id: `v${i + 1}`, display_name: `Other${i + 1}`, metadata: { team_name: `Other ${i + 1}` } }));
SL[`/league/${L2}/rosters`] = SL[`/league/${L2}/rosters`].map((r, i) => ({ ...r, owner_id: `v${i + 1}` }));
const SAVED = [L, L2].map((id, i) => ({ id, name: i ? 'Test League 2' : 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
  slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: i ? 'Other1' : 'Team1', qbValMode: 'auto' }));

const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
await page.addInitScript(([lg, saved]) => { try {
  if (!sessionStorage.getItem('__seeded')) { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', saved); sessionStorage.setItem('__seeded', '1'); }
} catch (e) { /* */ } }, [L, JSON.stringify(SAVED)]);
await page.route(/^https?:\/\/(?!localhost)/, route => {
  const u = new URL(route.request().url());
  // as check_site.mjs: the Tailwind CDN live in Actions; offline, a stub and the local sheet (TW_CSS) added after load
  if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
  if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
  if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
  return route.fulfill({ body: '' });
});
await page.goto(`http://localhost:${PORT}/index.html#chart`);
if (process.env.OFFLINE === '1' && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
const ev = s => page.evaluate(x => window.__ev(x), s);
const J = async s => JSON.parse(await ev(`JSON.stringify(${s})`));
const sleep = ms => new Promise(r => setTimeout(r, ms));
const until = async (expr, ms) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await ev(expr)) return true; } catch (e) { /* not ready */ } await sleep(400); } return false; };
await until('owners.length >= 12 && P.length > 100 && !!strategyTagMap() && Object.keys(MODEL).length === 4 && Y2IDX.rev > 0 && !!STRAT_EXP', 90000);
await ev(`switchTab('chart')`); await sleep(1500);
const LS0 = await J('Object.keys(localStorage).sort()');

// in-page helpers: set the chart's controls, render, and read the visible rows (ids from the table body, one per row)
await ev(`window.__set = o => { Object.assign(st, o); renderChart(); if (o.chartShow) { st.chartShow = o.chartShow; renderChart(); } return [...document.querySelectorAll('#chartBody > tr')].map(tr => { const b = tr.querySelector('[data-player]'); return b ? Number(b.dataset.player) : null; }).filter(x => x != null); }`);
const rowsFor = o => J(`window.__set(${JSON.stringify(o)})`);
const countTxt = () => J(`document.getElementById('chartCount').textContent`);
const BASE = { pos: 'ALL', q: '', ownerFilter: 'ALL', chartStrat: 'ALL', chartSort: 'value', chartView: 'table', chartShowSig: '' };

const checks = [], ok = (name, cond, detail = '') => checks.push([name, !!cond, detail]);

// ---------------------------------------------------------------- 1. filters
const pool = await J(`P.filter(p => !p.alt).map(p => p.id)`);
const posOf = await J(`Object.fromEntries(P.map(p => [p.id, p.pick ? 'PICK' : p.pos]))`);
const fBad = [];
for (const pos of ['QB', 'RB', 'WR', 'TE', 'PICK']) {
  await rowsFor({ ...BASE, pos }); const n = await J(`P.filter(p => !p.alt && p.pos === ${JSON.stringify(pos)}).length`);
  const ids = await rowsFor({ ...BASE, pos, chartShow: 99999 });
  if (!ids.length || ids.some(id => posOf[id] !== pos) || ids.length !== n) fBad.push(`${pos}: ${ids.length} rows of ${n}`);
}
ok('position filters: each non-empty, every row that position, every asset of it listed', !fBad.length, fBad.join('; '));
const sufP = await J(`(() => { const p = P.find(p => !p.pick && /\\b(jr|sr|ii|iii)\\.?$/i.test(p.name)); return p ? { id: p.id, q: p.name.replace(/\\s+(jr|sr|ii|iii)\\.?$/i, '').toLowerCase() } : null; })()`);
const sIds = sufP ? await rowsFor({ ...BASE, q: sufP.q }) : [];
ok('search: a name typed without its suffix (Jr. / II) finds him', sufP && sIds.includes(sufP.id), sufP ? `${sufP.q}: ${sIds.length} rows` : 'no suffixed name in the data');
const who = await J(`(() => { const w = chartOwners(); return Object.fromEntries(P.map(p => [p.id, w(p.id)])); })()`);
const arch = await J(`Object.fromEntries(owners.map(o => [o, teamArchetype(o).archetype]))`), ME0 = await J('ME'), team0 = await J('owners.find(o => o !== ME)');
const oBad = [];
for (const [of, test] of [['FA', id => posOf[id] !== 'PICK' && !who[id].length], ['__ME', id => who[id].includes(ME0)], [team0, id => who[id].includes(team0)],
  ['__CONT', id => who[id].some(o => arch[o] === 'contender')], ['__REB', id => who[id].some(o => arch[o] === 'rebuild')]]) {
  const ids = await rowsFor({ ...BASE, ownerFilter: of, chartShow: 99999 }), want = pool.filter(test);
  if (!ids.length || ids.length !== want.length || ids.some(id => !test(id))) oBad.push(`${of}: ${ids.length} rows, ${want.length} expected`);
}
ok('owner filters: free agents, mine, one team, contenders, rebuilders: each non-empty and exactly its assets', !oBad.length, oBad.join('; '));
const tags = await J(`[...strategyTagMap()].map(([id, t]) => [id, t.c, t.r, t.kc || '', t.kr || ''])`), tagOf = Object.fromEntries(tags.map(t => [t[0], t]));
// (Dec 18, J5) the prediction log reads each position's redraft median off the map; it must be the cut's own base
const rdm = await J(`(() => { const m = strategyTagMap(); return { med: m.rdvMed || null, n: [...m].length }; })()`);
ok('J5: strategyTagMap carries each position\'s redraft median for the prediction log', rdm.med && ['QB', 'RB', 'WR', 'TE'].every(p => typeof rdm.med[p] === 'number' && rdm.med[p] > 0), JSON.stringify(rdm.med));
const SF = { cBUY: t => t[1] === 'BUY', cSELL: t => t[1] === 'SELL', rBUY: t => t[2] === 'BUY', rSELL: t => t[2] === 'SELL', MATCH: t => t[1] === 'BUY' && t[2] === 'SELL' };
const opts = await J(`[...document.querySelectorAll('#chartStrat option')].map(o => o.value).filter(v => v !== 'ALL')`), sBad = [], sCount = {};
for (const v of opts) {
  const test = SF[v] || (t => t[1] === 'SELL' && t[2] === 'SELL'), ids = await rowsFor({ ...BASE, chartStrat: v, chartShow: 99999 }), want = pool.filter(id => tagOf[id] && test(tagOf[id]));
  sCount[v] = ids.length;
  if (ids.length !== want.length || ids.some(id => !tagOf[id] || !test(tagOf[id]))) sBad.push(`${v}: ${ids.length} rows, ${want.length} expected`);
}
const sEmpty = opts.filter(v => !sCount[v]);
ok(`strategy filters (${opts.length} choices): every row has that call, every tagged asset listed, each choice non-empty`, opts.length >= 5 && !sBad.length && !sEmpty.length,
  [...sBad, sEmpty.length ? `empty: ${sEmpty.join(', ')}` : ''].filter(Boolean).join('; '));

// ---------------------------------------------------------------- 2. sorts and Show more
const keyOf = await J(`(() => { const o = {}; P.forEach(p => { const sp = (p.k >= 1500 && p.f >= 1500) ? mktSpread(p) : null, t = p.pick ? null : trendWindow(p, 7, listMode());
  o[p.id] = { v: V[p.id] || 0, sp, mv: t && t.delta ? Math.abs(t.delta) : null, y: p.year || 0, rd: p.rd || 0, slot: p.slot || 99 }; }); return o; })()`);
const inOrder = (ids, cmp) => ids.every((id, i) => !i || cmp(keyOf[ids[i - 1]], keyOf[id]) <= 0);
const nullLast = f => (a, b) => (f(a) == null) - (f(b) == null) || (f(a) != null && f(b) != null ? f(b) - f(a) : 0) || 0;
const soBad = [];
if (!inOrder(await rowsFor({ ...BASE, chartShow: 99999 }), (a, b) => b.v - a.v)) soBad.push('value');
for (const [s, f] of [['ktc', k => k.sp], ['fc', k => k.sp == null ? null : -k.sp], ['move', k => k.mv]]) {
  const ids = await rowsFor({ ...BASE, chartSort: s, chartShow: 99999 });
  if (!ids.filter(id => f(keyOf[id]) != null).length) soBad.push(`${s}: nothing has the number`);
  else if (!inOrder(ids, nullLast(f))) soBad.push(s);
}
if (!inOrder(await rowsFor({ ...BASE, pos: 'PICK', chartShow: 99999 }), (a, b) => a.y - b.y || a.rd - b.rd || a.slot - b.slot)) soBad.push('picks draft order');
ok('sorts: value, KTC over FC, FC over KTC, 7-day move (the ones without a number last) and the Picks view\'s draft order', !soBad.length, soBad.join('; '));
const r150 = await rowsFor({ ...BASE }), cnt150 = await countTxt();
await ev(`document.querySelector('[data-chartmore]')?.click()`); await sleep(300);
const r300 = await J(`document.querySelectorAll('#chartBody > tr').length`);
const rBack = await rowsFor({ pos: 'WR' }), rBack2 = await rowsFor({ pos: 'ALL' });
ok('Show more: 150 rows, then 300; a filter change starts again at 150', r150.length === 150 && r300 === 300 && rBack2.length === 150 && /Showing 150 of/.test(cnt150), `${r150.length} → ${r300} → ${rBack2.length}; "${cnt150}"`);

// ---------------------------------------------------------------- 3. the Tier Grid on each source
const grid = async src => J(`(() => { const keep = st.src; st.src = ${JSON.stringify(src)}; recompute(); Object.assign(st, ${JSON.stringify({ ...BASE, chartView: 'grid' })});
  const has0 = st.gridOpen; st.gridOpen = { has: () => true, add() {}, delete() {} };   // every cell and pick group open
  renderChart(); const box = document.getElementById('chartGrid'), desk = box.children[1], kids = [...desk.children], cols = ['QB', 'RB', 'WR', 'TE', 'PICK'];
  const cells = []; let tier = null;
  kids.slice(cols.length + 1).forEach((el, i) => { const j = i % (cols.length + 1); if (!j) { tier = { n: Number(/Tier (\\d+)/.exec(el.children[0].textContent)[1]), rng: el.children[1].textContent.trim() }; return; }
    [...el.querySelectorAll('[data-player]')].forEach(b => { const id = Number(b.dataset.player), chip = b.closest('span'), rest = chip ? chip.textContent.replace(b.textContent, '') : '';
      const num = (/([\\d,]+)/.exec(rest) || [])[1], rg = /([\\d,]+)(?:–([\\d,]+)|\\+)/.exec(tier.rng) || [];
      cells.push({ id, t: tier.n - 1, c: cols[j - 1], txt: chip ? chip.textContent : '', v: num ? Number(num.replace(/,/g, '')) : null, lo: rg[1] ? Number(rg[1].replace(/,/g, '')) : null, hi: rg[2] ? Number(rg[2].replace(/,/g, '')) : null }); }); });
  const fcMode = st.src === 'fc', edge = v => { let a = 0, b = 100000; while (a < b) { const m = (a + b) >> 1; if (FC_SCALE.toKtc(m) >= v) b = m; else a = m + 1; } return a; }, cv = v => fcMode ? edge(v) : v;
  const want = P.filter(p => !p.alt).map(p => ({ id: p.id, t: TIER_FLOORS.findIndex(f => tierScaleVal(p) >= f), c: p.pick ? 'PICK' : p.pos, v: fmt(V[p.id]) }));
  const lbls = [...new Set(cells.map(c => c.t))].map(t => { const lo = TIER_FLOORS[t], hi = t ? TIER_FLOORS[t - 1] : null; return [t, hi ? \`\${fmt(cv(lo))}–\${fmt(Math.max(cv(lo), cv(hi) - 1))}\` : \`\${fmt(cv(lo))}+\`]; });
  const lblTxt = kids.slice(cols.length + 1).filter((el, i) => !(i % (cols.length + 1))).map(el => [Number(/Tier (\\d+)/.exec(el.children[0].textContent)[1]) - 1, el.children[1].textContent.trim()]);
  const note = box.children[0].textContent;
  Object.assign(st, { q: 'zzqqxx' }); renderChart(); const empty = box.textContent;
  st.gridOpen = has0; st.src = keep; recompute(); Object.assign(st, ${JSON.stringify(BASE)}); renderChart();
  return { cells, want, lbls, lblTxt, note, empty, floorFc: fmt(edge(TIER_FLOORS[TIER_FLOORS.length - 1])) };
})()`);
const gBad = [];
for (const src of ['ktc', 'fc', 'blend']) {
  const g = await grid(src), seen = new Map();
  g.cells.forEach(c => seen.set(c.id, (seen.get(c.id) || 0) + 1));
  const over = g.want.filter(w => w.t >= 0), under = g.want.length - over.length;
  const dup = [...seen].filter(([, n]) => n > 1).length, miss = over.filter(w => !seen.has(w.id)).length;
  const wrong = g.cells.filter(c => { const w = g.want.find(x => x.id === c.id); return !w || w.t !== c.t || w.c !== c.c || !c.txt.includes(w.v); }).length;
  const lblBad = g.lbls.filter(([t, l]) => !g.lblTxt.some(([n, r]) => n === t && r === l)).length;
  const outBand = g.cells.filter(c => c.v == null || c.lo == null || c.v < c.lo || (c.hi != null && c.v > c.hi));   // the chip's number inside its band's printed range
  if (outBand.length) gBad.push(`${src}: ${outBand.length} chips print a number outside their band (${outBand.slice(0, 2).map(c => `${c.v} in ${c.lo}–${c.hi ?? '+'}`).join(', ')})`);
  const belowOk = under ? g.note.includes(`${under} assets under`) : !/assets under/.test(g.note);
  const emptyOk = src === 'fc' ? g.empty.includes(`No assets of ${g.floorFc}+ (FantasyCalc)`) : g.empty.includes('No assets of 1,000+');
  if (!g.cells.length || dup || miss || wrong || lblBad || !belowOk || !emptyOk) gBad.push(`${src}: ${g.cells.length} chips, ${dup} twice, ${miss} missing, ${wrong} misplaced or misprinted, ${lblBad} band labels off, left-out count ${belowOk ? 'ok' : 'off'}, empty text ${emptyOk ? 'ok' : 'off'}`);
}
ok('Tier Grid on KTC, FantasyCalc and Blend: every asset once, in its own band and column, its source\'s number inside the band\'s printed range, band labels and the left-out count right, the empty text in the source\'s terms', !gBad.length, gBad.join('; '));

// ---------------------------------------------------------------- 4. strategy tags
// rhold_ir: a HOLD with a reason (young and out for the season: no call while he's out), the one call that keeps a key
const RULE = { cbuy_gap: ['c', 'BUY'], cbuy_top8: ['c', 'BUY'], cbuy_top12: ['c', 'BUY'], csell_ir: ['c', 'SELL'], csell_gap: ['c', 'SELL'],
  rhold_ir: ['r', 'HOLD'], live: ['r', 'BUY'], rsell_age: ['r', 'SELL'], rsell_gate: ['r', 'SELL'] };
const kBad = tags.filter(([, c, r, kc, kr]) => (c !== 'HOLD') !== !!kc || ((r !== 'HOLD') !== !!kr && kr !== 'rhold_ir') || (kc && RULE[kc] && RULE[kc][1] !== c) || (kr && RULE[kr] && RULE[kr][1] !== r));
const unknownK = [...new Set(tags.flatMap(t => [t[3], t[4]]).filter(k => k && !RULE[k]))];
const gateOk = tags.filter(t => t[4] === 'rsell_gate').every(t => t[1] === 'SELL');
ok('each tag\'s rule key is one the page still has and fits its call (and the quality-gate SELL only on a contender SELL)', !kBad.length && gateOk && !unknownK.length, `${kBad.length} off; keys not in the list: ${unknownK.join(', ') || 'none'}`);
// (Dec 31, the accuracy list) the two rebuild calls that tested as coin flips: a young star put on IR with no redraft value left gets no call (he was a BUY), and a WR of 30 a contender should want gets no SELL
const flips = await J(`(() => { const out = {}, m0 = strategyTagMap(), keep = p => [p, p.rdv, p.age, p.inj], back = [], re = () => { STRAT_MEMO.key = ''; return strategyTagMap(); };
  const star = P.find(p => p && !p.pick && p.pos === 'WR' && Number(p.age) <= 25 && V[p.id] >= 5000 && (m0.get(p.id) || {}).c); const d0 = DEPTH.out, sid = String(star.sid || star.sleeperId); DEPTH.out = { ...(d0 || {}), [sid]: 'IR' }; const r0 = star.rdv; star.rdv = 0;
  const a = re().get(star.id) || {}; out.star = [a.c, a.r, a.kr, a.whyR]; DEPTH.out = d0; star.rdv = r0;
  const vet = P.find(p => p && !p.pick && p.pos === 'WR' && V[p.id] >= 1500 && V[p.id] < 3500 && !(sellInfo(p) || {}).flag && m0.get(p.id)); const ra = vet.age, rr = vet.rdv, top = Math.max(...P.filter(p => p && p.pos === 'WR').map(p => p.rdv || 0)); vet.age = 28.2; vet.rdv = top + 1;
  const b = re().get(vet.id) || {}, si = sellInfo(vet); out.vet = [b.c, b.r, b.kr || '', b.gap, !!(si && si.flag)]; vet.age = ra; vet.rdv = rr; const m1 = re(); out.same = [...m0].every(([k, v]) => { const w = m1.get(k); return w && w.c === v.c && w.r === v.r; }); return out; })()`);
ok('a young star out for the season: no rebuild call, and why', flips.star[0] === 'SELL' && flips.star[1] === 'HOLD' && flips.star[2] === 'rhold_ir' && /no call while he's out/.test(flips.star[3]), JSON.stringify(flips));
ok('a receiver of 28 dearer this season than in dynasty: a contender BUY and no rebuild SELL', flips.vet[0] === 'BUY' && flips.vet[3] >= 6 && (flips.vet[4] || flips.vet[1] === 'HOLD') && flips.same, JSON.stringify(flips.vet));
const pillRows = await J(`(() => { window.__set(${JSON.stringify({ ...BASE, chartShow: 99999 })}); const m = strategyTagMap(), out = [];
  document.querySelectorAll('#chartBody > tr').forEach(tr => { const b = tr.querySelector('[data-player]'); if (!b) return; const id = Number(b.dataset.player), t = m.get(id);
    const tips = [...tr.querySelectorAll('.strat-pill')].map(x => x.getAttribute('data-stratwhy'));
    out.push({ id, c: t ? t.c : null, r: t ? t.r : null, kc: t ? t.kc : null, kr: t ? t.kr : null, tips, trC: t && t.kc ? stratTrack(t.kc) : '', trR: t && t.kr ? stratTrack(t.kr) : '', cavR: t && t.kr ? stratCaveat(t.kr) : '' }); });
  return out; })()`);
const pBad = pillRows.filter(x => {
  const wantC = x.c && x.c !== 'HOLD', wantR = x.r && x.r !== 'HOLD';
  const tc = x.tips.find(t => t.startsWith('Contender ')), tr = x.tips.find(t => t.startsWith('Rebuild '));
  return !!tc !== !!wantC || !!tr !== !!wantR || (tc && (!tc.startsWith(`Contender ${x.c}`) || (x.trC && !tc.includes(x.trC))))
    || (tr && (!tr.startsWith(`Rebuild ${x.r}`) || (x.trR && !tr.includes(x.trR)) || (x.cavR && !tr.includes(x.cavR.replace(/^ · /, '')))));
});
const cavShown = pillRows.filter(x => x.cavR).length;
ok('the chart\'s pills: the same calls as the tags, each with its rule\'s record and caveats (partly in-sample; the live gate)', pillRows.length && !pBad.length && cavShown > 0,
  `${pBad.length} rows off of ${pillRows.length}; ${cavShown} with a caveat`);
const mdl = await J(`(() => { const a = [...strategyTagMap()].map(([id, t]) => id + t.c + t.r).sort().join(), keep = { ...MODEL };
  Object.keys(MODEL).forEach(k => { delete MODEL[k]; }); YS_CACHE.key = ''; const b = [...strategyTagMap()].map(([id, t]) => id + t.c + t.r).sort().join();
  Object.assign(MODEL, keep); YS_CACHE.key = ''; const c = [...strategyTagMap()].map(([id, t]) => id + t.c + t.r).sort().join();
  return { changed: a !== b, back: a === c }; })()`);
ok('injected: with the prospect models taken away the tags rebuild (and change), and put back they return to the same tags', mdl.changed && mdl.back, JSON.stringify(mdl));
// (Dec 14, QBs on TE's four tiers) the young BUY's pre-draft tier check: Blue Chip / Cornerstone, QBs Blue Chip only. Unit
// cases on the page's own helper (both sides of the QB rule, and the other positions), then every live tag that came
// through the pre-draft branch passes it, and no pre-draft Cornerstone QB is a BUY through it (today: the 2026 class's
// Cornerstone QBs who haven't played 2 games; the label says how many there are)
const preG = await J(`(() => { const U = [['QB', 'Blue Chip', true], ['QB', 'Cornerstone', false], ['QB', 'Upside', false], ['WR', 'Cornerstone', true], ['RB', 'Cornerstone', true],
    ['TE', 'Cornerstone', true], ['TE', 'Blue Chip', true], ['WR', 'Contributor', false], ['RB', 'Longshot', false]];
  const unit = U.filter(([p, t, w]) => stratPreOk(p, t) !== w).map(u => u.join(' ')), m = strategyTagMap();
  const pre = P.filter(p => p && !p.pick && ['QB', 'RB', 'WR', 'TE'].includes(p.pos)).map(p => ({ p, y: youngOdds(p), t: m.get(p.id) })).filter(x => x.y && x.y.src === 'pre');
  const via = pre.filter(x => x.t && x.t.kr === 'live'), wrong = via.filter(x => !stratPreOk(x.p.pos, x.y.L.m.r.tier));   // src 'pre' is never an early hit (youngOdds)
  const qbCs = pre.filter(x => x.p.pos === 'QB' && x.y.L.m.r.tier === 'Cornerstone');
  // injected: the QB rule taken away (QBs back on Blue Chip / Cornerstone), the tags rebuilt, then put back
  const keepQ = STRAT_PRE_TIERS.QB, sig = mm => [...mm].map(([id, t]) => id + t.c + t.r + (t.kr || '')).sort().join();
  const a0 = sig(m); delete STRAT_PRE_TIERS.QB; STRAT_MEMO.key = ''; const m1 = strategyTagMap();
  const opened = [...m1].filter(([id, t]) => { const t0 = m.get(id); return (t0 ? t0.r + (t0.kr || '') : '') !== t.r + (t.kr || ''); }).map(([id, t]) => (P.find(p => p.id === id) || {}).name + ' ' + t.r);
  STRAT_PRE_TIERS.QB = keepQ; STRAT_MEMO.key = '';
  // (Dec 14, Gemini QB4-C2) today no pre-draft Cornerstone QB is priced as a BUY, so taking the rule away changes no tag and
  // can't show the wiring. Injected: one young pre-draft QB at Cornerstone (Ty Simpson when he's one; else another young
  // pre-draft QB, his tier set to Cornerstone for the test) with his redraft value cut to 1, so the dynasty-over-redraft
  // gap is there. He must stay off the young BUY with the QB rule, and be a young BUY ('live') without it.
  const cand = pre.filter(x => x.p.pos === 'QB' && Number(x.p.age) <= 26.5 && (V[x.p.id] || 0) >= 1500);   // 26.5: YOUNG.QB inside strategyTagMap (N85); 1,500: its value floor
  // (Dec 31) with 2.0 on, a rookie has his draft-day odds on the Rookies tab from the start, so nobody is left on his pre-draft odds once the tab lists him: a rookie QB is taken off it for the test
  const off = []; if (!cand.length) { const q = P.find(p => p && !p.pick && p.pos === 'QB' && Number(p.age) <= 26.5 && (V[p.id] || 0) >= 1500 && (lifeStage(p) || {}).stage === 'y2' && lifeStage(p).y.yr === Y2IDX.season);
    if (q) { const y = y2By(q.pos, q.name); Object.keys(Y2IDX.by).filter(k => Y2IDX.by[k] === y).forEach(k => { off.push([k, y]); delete Y2IDX.by[k]; }); const yo = youngOdds(q); if (yo && yo.src === 'pre') cand.push({ p: q, y: yo }); } }
  const tgt = cand.find(x => x.y.L.m.r.tier === 'Cornerstone') || cand[0], inj = { who: tgt ? tgt.p.name : null };
  if (tgt) { const r = tgt.y.L.m.r, keepT = r.tier, keepR = tgt.p.rdv; r.tier = 'Cornerstone'; tgt.p.rdv = 1;
    STRAT_MEMO.key = ''; const tA = strategyTagMap().get(tgt.p.id) || {}; delete STRAT_PRE_TIERS.QB; STRAT_MEMO.key = ''; const tB = strategyTagMap().get(tgt.p.id) || {};
    STRAT_PRE_TIERS.QB = keepQ; r.tier = keepT; tgt.p.rdv = keepR; STRAT_MEMO.key = '';
    Object.assign(inj, { tier0: keepT, withRule: [tA.r, tA.kr || ''], without: [tB.r, tB.kr || ''] }); }
  off.forEach(([k, y]) => { Y2IDX.by[k] = y; }); STRAT_MEMO.key = ''; const back = sig(strategyTagMap()) === a0;
  return { inj, opened, back, unit, txt: [stratPreTxt('QB'), stratPreTxt('WR')], via: via.length, wrong: wrong.map(x => x.p.name), qbCs: qbCs.map(x => [x.p.name, x.t ? x.t.r : '-', x.t ? x.t.kr || '' : '']) }; })()`);
ok(`young BUY pre-draft check: QBs Blue Chip only, others Blue Chip / Cornerstone (${preG.via} live tags through it; pre-draft Cornerstone QBs: ${preG.qbCs.map(x => x[0]).join(', ') || 'none today'}; with the QB rule taken away: ${preG.opened.join(', ') || 'no tag changes'}; put back, the same tags)`,
  preG.back && !preG.unit.length && preG.txt[0] === 'Blue Chip' && preG.txt[1] === 'Blue Chip / Cornerstone' && !preG.wrong.length && preG.qbCs.every(x => x[2] !== 'live'), JSON.stringify(preG));
ok(`injected: a young pre-draft Cornerstone QB priced on his future (${preG.inj.who || 'none found'}${preG.inj.tier0 && preG.inj.tier0 !== 'Cornerstone' ? `, his ${preG.inj.tier0} set to Cornerstone` : ''}, redraft value cut to 1) is not a young BUY with the QB rule (${(preG.inj.withRule || []).join(' ')}) and is one without it (${(preG.inj.without || []).join(' ')}); put back, the same tags`,
  !!preG.inj.who && preG.inj.withRule[1] !== 'live' && preG.inj.without[0] === 'BUY' && preG.inj.without[1] === 'live' && preG.back, JSON.stringify(preG.inj));
const tip = await J(`(() => { const ss = document.getElementById('chartStrat'), t0 = ss.dataset.tip0 || ss.title, keep = P.map(p => p.rdv);
  P.forEach(p => { p.rdv = 0; }); STRAT_MEMO.key = ''; renderChart(); const off = ss.title, dis = ss.disabled;
  P.forEach((p, i) => { p.rdv = keep[i]; }); STRAT_MEMO.key = ''; renderChart(); return { t0, off, dis, back: ss.title, on: !ss.disabled }; })()`);
ok('injected: the Strategy menu says why it\'s off while redraft values are missing, and gets its own tooltip back after', tip.dis && /Needs FantasyCalc redraft/.test(tip.off) && tip.on && tip.back === tip.t0 && !/Needs/.test(tip.t0), JSON.stringify(tip).slice(0, 200));

// ---------------------------------------------------------------- 7. the other-spelling ppg.json row
// files keyed by the other spelling (ppg.json, bf.json): each such row is also under KTC's spelling once loaded (read here
// from the files on disk, so the pairs are the real ones), and a valued player under KTC's spelling finds it
const aliases = await J(`Object.entries(NAME_ALIASES).filter(([a, k]) => a !== k)`);
const ppgFile = JSON.parse(fs.readFileSync(path.join(ROOT, 'ppg.json'), 'utf8')).players, bfFile = JSON.parse(fs.readFileSync(path.join(ROOT, 'bf.json'), 'utf8')).players;
const ppgPairs = aliases.filter(([a, k]) => ppgFile[a] && !ppgFile[k]);
const bfPairs = Object.keys(bfFile).flatMap(key => { const [nm, tm] = key.split('|'); return aliases.filter(([a]) => a === nm).map(([a, k]) => [key, `${k}|${tm}`]); }).filter(([, kk]) => !bfFile[kk]);
const alias = await J(`(() => { const pp = ${JSON.stringify(ppgPairs)}, bp = ${JSON.stringify(bfPairs)};
  return { ppg: pp.map(([a, k]) => [a, k, PPG[k] === PPG[a]]), bf: bp.map(([a, k]) => [a, k, BFSH[k] === BFSH[a]]),
    found: pp.map(([a, k]) => { const p = P.find(q => !q.pick && (normName(q.name) === k || normName(q.name) === a)); return p ? [p.name, PPG[normName(p.name)] === PPG[a]] : null; }).filter(Boolean) }; })()`);
ok('aliases: rows filed under the other spelling (ppg.json, bf.json) are found under KTC\'s too, and by the player\'s own name', ppgPairs.length && bfPairs.length
  && alias.ppg.every(x => x[2]) && alias.bf.every(x => x[2]) && alias.found.length && alias.found.every(x => x[1]), JSON.stringify(alias).slice(0, 300));

// ---------------------------------------------------------------- 6. the player card's Career view with a failed season
const vet = await J(`(() => { const p = P.filter(q => !q.pick && q.pos === 'QB' && Number(q.age) >= 33).sort((a, b) => (V[b.id] || 0) - (V[a.id] || 0))[0]; return p ? p.id : null; })()`);
const statsBox = `document.getElementById(NLON() ? 'pmnStatsWrap' : 'pmStatsWrap')`;
await ev(`openPlayerModal(${vet})`); await sleep(400);
await ev(`(document.querySelector('#pmn [data-pmntab="stats"]') || document.querySelector('[data-pmtab="stats"]')).click()`);   // the user's tap
await until(`!!${statsBox}.querySelector('[data-pmseason="career"]')`, 30000);
await ev(`${statsBox}.querySelector('[data-pmseason="career"]').click()`);
await until(`(() => { const b = ${statsBox}; return b && !b.classList.contains('hidden') && b.querySelector('tbody tr') && !/Loading/.test(b.textContent); })()`, 60000);
const career = await J(`(() => { const b = ${statsBox}; return { txt: b.textContent.replace(/\\s+/g, ' ').slice(0, 4000), rows: b.querySelectorAll('tbody tr').length, shown: !b.classList.contains('hidden'), fail: !!STATS.fail[2019], span: !!STATS.span, nl: NLON() }; })()`);
ok('injected: Career (opened by its tab, redrawn by the page) with 2019\'s file failing and players.json missing shows the seasons that loaded and names 2019, not "Loading"',
  vet != null && career.shown && career.fail && career.span && career.rows >= 3 && /Couldn’t load 2019/.test(career.txt) && !/Loading/.test(career.txt), `${career.rows} rows, shown ${career.shown}, New look ${career.nl}; ${career.txt.slice(0, 160)}`);
await ev(`${statsBox}.querySelector('[data-pmseason="2019"]')?.click()`);
await until(`/Couldn’t load 2019 stats|Loading 2019/.test(${statsBox}.textContent)`, 10000); await sleep(600);
const one = await J(`${statsBox}.textContent.replace(/\\s+/g, ' ').slice(0, 400)`);
ok('injected: the single 2019 season view says its file failed, not "Loading"', /Couldn’t load 2019 stats/.test(one) && !/Loading 2019/.test(one), one.slice(0, 160));

// SELL flags: on the chart a flagged player shows the SELL badge, or (strategy tags on) an R: SELL pill that carries the
// same NOW / WINDOW; his player card shows the same flag
const sellRows = await J(`(() => { window.__set(${JSON.stringify({ ...BASE, chartShow: 99999 })}); const out = [];
  document.querySelectorAll('#chartBody > tr').forEach(tr => { const b = tr.querySelector('[data-player]'); if (!b) return; const id = Number(b.dataset.player), si = sellInfo(P[id]);
    if (!si || !si.flag) return; const word = si.flag === 'now' ? 'NOW' : 'WINDOW', txt = tr.textContent;
    const badge = new RegExp('SELL ' + word).test(txt), pill = [...tr.querySelectorAll('.strat-pill')].some(x => (x.getAttribute('data-stratwhy') || '').includes('Age cliff: SELL ' + word));
    out.push({ id, name: P[id].name, word, badge, pill }); });
  return out; })()`);
const sellOff = sellRows.filter(x => !x.badge && !x.pill);
ok(`SELL flags on the chart: every flagged player (${sellRows.length}) shows his SELL NOW / WINDOW, as a badge or in his R: SELL tag`, sellRows.length > 0 && !sellOff.length,
  sellOff.slice(0, 3).map(x => x.name).join(', '));
const cardSell = [];
for (const x of sellRows.slice(0, 3)) {
  await ev(`openPlayerModal(${x.id})`); await sleep(500);
  const t = await J(`(document.getElementById('pmn') && !document.getElementById('pmn').classList.contains('hidden') ? document.getElementById('pmn') : document.getElementById('playerModal')).textContent.replace(/\\s+/g, ' ')`);
  cardSell.push([x.name, x.word, new RegExp(`SELL ${x.word}`).test(t)]);
  await ev(`closePm()`);
}
ok('the player card shows the same SELL flag as the chart row (three flagged players)', cardSell.length && cardSell.every(c => c[2]), JSON.stringify(cardSell));
const closed = await J(`!pmIsOpen()`);
ok('the player card closes (closePm)', closed);

// ---------------------------------------------------------------- 8. phones
await page.setViewportSize({ width: 390, height: 844 }); await sleep(500);
const phone = await J(`(() => { window.__set(${JSON.stringify(BASE)}); const mob = document.getElementById('chartMobList'); const n = mob ? mob.querySelectorAll('[data-player]').length : 0;
  const sh = document.getElementById('chartFilterSheet'); let sheet = null;
  try { chartSheet(true); const open = !!sh && !sh.classList.contains('hidden') && sh.getBoundingClientRect().height > 0; chartSheet(false); sheet = { open, closed: !!sh && sh.classList.contains('hidden') }; } catch (e) { sheet = { err: String(e) }; }
  return { n, sheet, wide: document.documentElement.scrollWidth }; })()`);
ok('phones (390): the two-line list has rows, the filter sheet opens and closes without an error, nothing scrolls sideways', phone.n > 0 && phone.sheet && phone.sheet.open && phone.sheet.closed && phone.wide <= 390, JSON.stringify(phone));
await page.setViewportSize({ width: 1280, height: 900 }); await sleep(300);

// ---------------------------------------------------------------- 5. a league switch (last: the page reloads the league)
const of0 = await J(`(() => { const t = owners.find(o => o !== ME); st.ownerFilter = t; const cf = document.getElementById('chartOwnerFilter'); cf.value = t; renderChart(); return t; })()`);
const before5 = await J(`document.querySelectorAll('#chartBody > tr').length`);
await ev(`(() => { const s = document.getElementById('leagueSel'); s.value = '${L2}'; s.dispatchEvent(new Event('change')); })()`);
await until(`activeLeague.id === '${L2}' && owners.length >= 12 && owners.every(o => o.startsWith('other'))`, 60000); await sleep(1500);
const sw = await J(`(() => { switchTab('chart'); renderChart(); return { of: st.ownerFilter, rows: document.querySelectorAll('#chartBody > tr').length, chip: document.getElementById('chartActiveChips').textContent, cf: document.getElementById('chartOwnerFilter').value }; })()`);
ok('a league switch: a team from the last league goes back to All Owners, and the chart isn\'t empty', before5 > 0 && sw.of === 'ALL' && sw.cf === 'ALL' && sw.rows > 0 && !/Owner:/.test(sw.chip), `${of0} → ${JSON.stringify(sw)}`);

// ---------------------------------------------------------------- 9. storage, state, errors
// ---------------------------------------------------------------- 10. no count of hit seasons on the chart
const hits = await J(`(() => { const RE = /\\d+× \\d+\\+/, tx = h => { const d = document.createElement('div'); d.innerHTML = h || ''; return d.textContent.replace(/\\s+/g, ' ').trim(); };
  const read = () => { window.__set(${JSON.stringify({ ...BASE, chartShow: 99999 })}); const T = new Map(), M = new Map(); document.querySelectorAll('#chartBody > tr').forEach(r => { const b = r.querySelector('[data-player]'); if (b) T.set(Number(b.dataset.player), r); }); document.querySelectorAll('#chartMobList [data-cid]').forEach(r => M.set(Number(r.dataset.cid), r)); return { T, M }; };
  const { T, M } = read(), on = [...T.keys()].map(id => P.find(p => p.id === id)), vets = on.filter(p => RE.test(tx(bucketBadge(p)))), rest = on.filter(p => !p.pick && !vets.includes(p) && tx(bucketBadge(p))), line2 = r => r.querySelector('[data-cexp] > :nth-child(2)').textContent;
  const out = { rows: T.size, phone: M.size, vets: vets.length, rest: rest.length, left: [...T.values(), ...M.values()].filter(r => RE.test(r.textContent)).length, lost: rest.filter(p => !T.get(p.id).textContent.includes(tx(bucketBadge(p))) || !tx(M.get(p.id).innerHTML).includes(tx(bucketBadge(p)))).map(p => p.name), moves: vets.filter(p => / · (7d|30d|FC 30d|since )/.test(line2(M.get(p.id)))).map(p => p.name), could: vets.filter(p => tx(chartTrendTags(p))).length };
  const real = bucketBadge; bucketBadge = p => real(p); const x = read(); out.planted = [...x.T.values(), ...x.M.values()].filter(r => RE.test(r.textContent)).length; bucketBadge = real; window.__set(${JSON.stringify(BASE)}); return out; })()`);
ok(`no count of hit seasons on the chart (${hits.vets} players have one, ${hits.rows} rows and ${hits.phone} on the phone's list), and nothing in its place on a phone (${hits.could} of them have a price move that could be)`, hits.vets > 50 && hits.phone === hits.rows && !hits.left && hits.could > 9 && !hits.moves.length, JSON.stringify([hits.left, hits.could, hits.moves.slice(0, 4)]));
ok(`every other badge is still on both (${hits.rest}), and the count put back on purpose is found (${hits.planted})`, hits.rest > 50 && !hits.lost.length && hits.planted === 2 * hits.vets, JSON.stringify([hits.lost.slice(0, 5), hits.planted]));

const LS1 = await J('Object.keys(localStorage).sort()');
const newKeys = LS1.filter(k => !LS0.includes(k));
ok('the chart wrote nothing to localStorage but its list / grid choice (league-switch keys aside)', newKeys.every(k => k === 'dtc_chart_view' || /^dtv_hub_|^dtc_autoadj_|^dtc_wmode_/.test(k)), newKeys.join(', '));
ok('no page errors', !errs.length, errs.slice(0, 3).join(' | '));
await browser.close(); srv.close();

for (const [name, pass, detail] of checks) console.log(`${pass ? 'ok  ' : 'FAIL'} ${name}${!pass && detail ? ` (${detail})` : ''}`);
console.log(`\nRows under the other spelling, now also under KTC's: ppg.json ${ppgPairs.map(x => x[0]).join(', ')}; bf.json ${bfPairs.map(x => x[0]).join(', ')}; the page's names for them: ${alias.found.map(x => x[0]).join(', ')}`);
console.log(`Strategy filter rows: ${Object.entries(sCount).map(([k, n]) => `${k} ${n}`).join(', ')}; tags ${tags.length}; pills checked on ${pillRows.length} rows`);
const failed = checks.filter(c => !c[1]).length;
console.log(failed ? `\nchart self-test: ${failed} failed` : `\nchart self-test: all ${checks.length} passed`);
process.exit(failed ? 1 : 0);
