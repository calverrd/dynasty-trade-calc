// Self-test of the Rookies tab (the hub's Year 2-3 odds cards, renderY2), from Gemini's Rookies audit (Dec 14). Headless
// Chromium on the site checks' made-up league (fixture.mjs), the repo's own data files, no network. What it checks
// (CLAUDE.md rule 4: each fix with the failure it fixes injected, and every case able to fail):
//   1. every position's card draws this season's class from data/rookie-y2.json, one row per player, no NaN / undefined
//   2. an empty class: its one row spans every column (it said colspan 10 on an 11-12 column table)
//   3. sorting a past class by "Actual Y2-3 best", then going back to this season's class, sorts by odds again
//   4. the owner pills: the card's owner lookup agrees with the site-wide index for every young player on a roster, and
//      finds him under a suffix V, an accented spelling and the board's nickname for him (boardKey; injected)
//   5. the track record: each tier's count is the card's own finished, settled, not-thin players in that band, and the
//      site-wide track record (Y2IDX.track) says the same
//   5b. (Dec 21) the highest-odds line: on every position's card, its counts are the file's own 75%+ players (all positions, settled, not
//      thin); with every one of them made a hit (injected) it drops "a little lower"; with none it isn't drawn
//   6. one number everywhere: a Year 2 player's live odds are the same in the tab's file and the site-wide index; QB
//      PPG and marks say 6-point passing TDs
//   7. the young-core count: a Years 1-3 player who already hit reads 100% (src 'hit'), and his card's Outlook still
//      shows his live odds of another one; the card's tier panel shows the "N of M already hit" line
//   8. the offseason (data/rookie-y2.json with last_done = season, injected): no "tiers lock after Week 18", no "(live)",
//      no movers strip; the class reads "rookie season over"
//      (Dec 14, RK-C2) and no "in progress" tier cell, no "now" on a player's chart, no "current odds" on the all-players chart
//   8b. (Dec 14, Gemini's Rookies confirmation) Week 17's blurb (16 team games, season not over) says "after 16 team games"
//      (RK-C1); a row under a big-board nickname is found by the list's name (RK-C3, injected)
//   9. the file missing (404, injected): the cards say so, with no page errors
//  10. phones (390): 12 cards then Show all, nothing scrolls sideways, a past class's Year 2 tile is labeled (no bare *)
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_rookies.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs'; import mf, { at } from './facts.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8796);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const TWO = mf.set('rookie') === 'two';   // the set in use (model-facts.js)
let MODE = 'normal';   // 'offseason' (last_done = season) / 'missing' (404) for the odds' file
const Y2RAW = Object.fromEntries(['data/rookie-y2.json', at('rookie')].map(f => [`/${f}`, JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'))]));   // the older cards' own file, and the one the rest of the site reads (the same one until the switch to 2.0)
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (Y2RAW[u] && MODE !== 'normal') {
    if (MODE === 'missing') { r.writeHead(404); r.end(); return; }
    if (MODE === 'nick') {   // (Dec 14, RK-C3) one of this season's RBs listed under a big-board nickname (BOARD_ALIAS)
      const d = JSON.parse(JSON.stringify(Y2RAW[u])), x = d.pos.RB.players.find(p => p.yr === d.season);
      x.n = 'Hollywood Smothers'; r.writeHead(200, { 'content-type': 'application/json' }); r.end(JSON.stringify(d)); return;
    }
    r.writeHead(200, { 'content-type': 'application/json' }); r.end(JSON.stringify({ ...Y2RAW[u], last_done: Y2RAW[u].season })); return;
  }
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const { L, body: SL } = buildLeague(ROOT);
const SAVED = [{ id: L, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
  slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }];
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 400) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function open(width) {
  const ctx = await browser.newContext({ viewport: { width, height: 900 } }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg, saved]) => { try {
    if (!sessionStorage.getItem('__seeded')) { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', saved); sessionStorage.setItem('__seeded', '1'); }
  } catch (e) { /* */ } }, [L, JSON.stringify(SAVED)]);
  await page.route(/^https?:\/\/(?!localhost)/, route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/index.html#rookies`);
  if (process.env.OFFLINE === '1' && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s);
  const J = async s => JSON.parse(await ev(`JSON.stringify(${s})`));
  const until = async (expr, ms) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await ev(expr)) return true; } catch (e) { /* */ } await sleep(400); } return false; };
  return { ctx, page, errs, ev, J, until };
}
const TABS = { QB: 'qbs', WR: 'rookies', RB: 'rbs', TE: 'tes' };

// ================================================================ 1-7: the real file, 1280
{
  const { ctx, page, errs, ev, J, until } = await open(1280);
  const ready = await until(`owners.length >= 12 && P.length > 100 && Object.keys(MODEL).length === 4 && Y2IDX.rev > 0`, 90000);
  ok('the hub, the league and the Year 2-3 file loaded', ready);
  for (const [pos, tab] of Object.entries(TABS)) {
    await ev(`switchTab(${JSON.stringify(tab)})`); await until(`!!(Y2.data && document.querySelector('.rok-y2[data-pos="${pos}"] [data-y2open]'))`, 20000); await sleep(300);
    const r = await J(`(() => { const D = Y2.data, P = D.pos['${pos}'], host = document.querySelector('.rok-y2[data-pos="${pos}"]');
      Y2.yr = D.season; Y2.own = 'all'; renderY2('${pos}');
      const want = P.players.filter(p => p.yr === D.season).map(p => p.gid).sort(), got = [...new Set([...host.querySelectorAll('[data-y2open]')].map(e => e.dataset.y2open))].sort();
      const ths = host.querySelectorAll('thead th').length;
      return { want: want.length, same: JSON.stringify(want) === JSON.stringify(got), bad: (host.innerText.match(/\\b(NaN|undefined)\\b/g) || []).length, ths, starter: !!P.starter }; })()`);
    ok(`${pos}: this season's class, one row per player (${r.want}), no NaN / undefined`, r.want > 0 && r.same && !r.bad, JSON.stringify(r));
    // 2. an empty class
    const e = await J(`(() => { const D = Y2.data, P = D.pos['${pos}'], keep = P.players; P.players = keep.filter(p => p.yr !== D.season); renderY2('${pos}');
      const host = document.querySelector('.rok-y2[data-pos="${pos}"]'), td = host.querySelector('tbody td[colspan]'), tb = td && td.closest('table'), ths = tb && tb.tHead ? tb.tHead.rows[tb.tHead.rows.length - 1].cells.length : -1;
      P.players = keep; renderY2('${pos}'); return { span: td ? +td.getAttribute('colspan') : null, ths, txt: td ? td.textContent : '' }; })()`);
    ok(`${pos}: an empty class's row spans every column (${e.span} of ${e.ths})`, e.span != null && e.span === e.ths && /No .*s in this class/.test(e.txt), JSON.stringify(e));
  }
  // 3. sort by "best" on a past class, then back to this season
  await ev(`switchTab('rookies')`); await sleep(300);
  const s3 = await J(`(() => { const D = Y2.data, host = document.querySelector('.rok-y2[data-pos="WR"]'), past = D.season - 2;
    const sel = host.querySelector('.y2-year'); sel.value = String(past); sel.dispatchEvent(new Event('change'));
    const b = document.querySelector('.rok-y2[data-pos="WR"] [data-y2sort="best"]'); if (b) b.click();
    const bests = [...new Set([...document.querySelectorAll('.rok-y2[data-pos="WR"] tbody [data-y2open]')].map(e => e.dataset.y2open))].map(g => D.pos.WR.players.find(p => p.gid === g && p.yr === past)).map(p => p && p.best != null ? p.best : -1);
    const sorted = bests.every((v, i) => i === 0 || bests[i - 1] >= v), s1 = Y2.sort;
    const sel2 = document.querySelector('.rok-y2[data-pos="WR"] .y2-year'); sel2.value = String(D.season); sel2.dispatchEvent(new Event('change'));
    return { hadBtn: !!b, s1, sorted, n: bests.length, s2: Y2.sort }; })()`);
  ok(`a past class sorted by Actual Y2-3 best (${s3.n} rows, highest first), then back to this season: sorted by odds again (${s3.s1} -> ${s3.s2})`, s3.hadBtn && s3.s1 === 'best' && s3.sorted && s3.n > 5 && s3.s2 === 'now', JSON.stringify(s3));
  // 4. owner lookup vs the site-wide index, then a suffix V and an accented spelling
  const o4 = await J(`(() => { let n = 0, bad = []; ['WR', 'RB', 'TE', 'QB'].forEach(pos => { const f = y2OwnerFn(pos);
      P.filter(p => p && !p.pick && !p.alt && p.pos === pos && OWN[p.id] != null).forEach(p => { const y = Y2IDX.by[pos + '|' + normName(p.name)] || Y2IDX.by[pos + '|' + aliasKey(p.name)]; if (!y) return;
        n++; const o = OWN[p.id], want = o === ME ? 'me' : T[o] ? T[o].n : 'fa', got = f(y); if (got !== want) bad.push(p.name + ': ' + got + ' vs ' + want); }); });
    const pos = 'WR', f = y2OwnerFn(pos), p = P.find(q => q && !q.pick && q.pos === pos && OWN[q.id] != null && /^[a-z]+ [a-z]+$/i.test(q.name) && /e/.test(q.name) && (Y2IDX.by[pos + '|' + normName(q.name)]));
    const want = p ? (OWN[p.id] === ME ? 'me' : T[OWN[p.id]].n) : null;
    // the board's nickname for him (injected into BOARD_ALIAS, as a nickname the consensus board uses): only boardKey finds it
    const nick = p ? 'zz nick ' + normName(p.name).split(' ').pop() : null; if (p) BOARD_ALIAS[nick] = normName(p.name);
    const viaBoard = p ? y2OwnerFn(pos)({ n: nick }) === want : false; if (p) delete BOARD_ALIAS[nick];
    return { n, bad: bad.slice(0, 4), name: p && p.name, v: p ? f({ n: p.name + ' V' }) === want : false, acc: p ? f({ n: p.name.replace('e', 'é') }) === want : false, viaBoard, nick }; })()`);
  ok(`owner lookup agrees with the site-wide index for every young rostered player (${o4.n})`, o4.n >= 15 && !o4.bad.length, JSON.stringify(o4.bad));
  ok(`owner lookup finds ${o4.name} under "${o4.name} V", with an accent, and under a board nickname ("${o4.nick}")`, o4.v && o4.acc && o4.viaBoard, JSON.stringify(o4));
  // 5. track record parity
  const t5 = await J(`(() => { const D = Y2.data, out = []; Object.entries(D.pos).forEach(([pos, P]) => {
      const past = P.players.filter(x => x.settled && x.fin && !x.thin && x.now != null && x.best != null);
      (P.tiers || []).forEach((t, i) => { const lo = D.tiers[i][1], hi = D.tiers[i][2] >= 100 ? 101 : D.tiers[i][2], n = past.filter(x => x.now >= lo && x.now < hi).length;
        const g = (Y2IDX.track[pos] || { G: [] }).G.find(z => z.lo === lo && !z.split); out.push({ pos, t: t.t, n: t.n, mine: n, track: g ? g.n : null }); }); });
    return { out, thinIn: Object.values(D.pos).some(P => P.players.some(x => x.thin && x.tier)) }; })()`);
  ok(`track record: every tier's count is its finished, settled, not-thin players, and the site-wide record agrees (${t5.out.length} tiers)`, t5.out.length >= 12 && t5.out.every(x => x.n === x.mine && x.track === x.n) && !t5.thinIn, JSON.stringify(t5.out.filter(x => x.n !== x.mine || x.track !== x.n)));
  // 5b. the highest-odds line
  const t5b = await J(`(() => { const D = Y2.data, L = []; Object.values(D.pos).forEach(P => P.players.forEach(x => { if (x.settled && x.fin && !x.thin && x.now != null && x.best != null && x.now >= 75) L.push([x.now, x.best >= P.mark]); }));
      const want = L.filter(x => x[1]).length + ' of ' + L.length + ' (', said = Math.round(L.reduce((a, x) => a + x[0], 0) / L.length) + '% on average';
      const txt = ['QB', 'WR', 'RB', 'TE'].map(pos => { renderY2(pos); const e = document.querySelector('.rok-y2[data-pos="' + pos + '"] [data-y2top]'); return e ? e.textContent : ''; });
      const div = h => { const d = document.createElement('div'); d.innerHTML = h; return d.textContent; }, C = JSON.parse(JSON.stringify(D)), E = JSON.parse(JSON.stringify(D));
      Object.values(C.pos).forEach(P => P.players.forEach(x => { if (x.now >= 75 && x.best != null) x.best = P.mark; })); Object.values(E.pos).forEach(P => { P.players = P.players.filter(x => !(x.now >= 75)); });
      return { n: L.length, want, said, txt, allHit: div(y2TopBand(C)), none: y2TopBand(E) }; })()`);
  ok(`highest-odds line: on all four cards, "${t5b.want.slice(0, -2)}", given ${t5b.said}`, t5b.n > 0 && t5b.txt.every(t => t.includes(t5b.want) && t.includes(t5b.said)), JSON.stringify(t5b).slice(0, 380));
  ok('highest-odds line, injected: all hits drops "a little lower", no such players draws nothing', /a little lower/.test(t5b.txt[1]) && !/a little lower/.test(t5b.allHit) && t5b.allHit.includes(`${t5b.n} of ${t5b.n}`) && t5b.none === '', JSON.stringify([t5b.allHit, t5b.none]));
  // 6. one number everywhere; QB units
  const n6 = await J(`(() => { const D = Y2.data, live = []; Object.entries(D.pos).forEach(([pos, P]) => P.players.forEach(x => { if (x.s2 != null && x.s2_stage && x.s2_stage !== 'hold') {
      const y = Y2IDX.by[pos + '|' + normName(x.n)]; live.push({ n: x.n, tab: x.s2, idx: y ? y.now : null, on: y ? y.s2on : null }); } }));
    const qbs = Object.entries(Y2IDX.by).filter(([k]) => k.startsWith('QB|')).map(([, y]) => y), qb = qbs.find(y => y.s2on) || qbs[0];
    return { live: live.length, bad: live.filter(x => x.idx !== x.tab || !x.on).slice(0, 3), qbUnit: qb ? qb.unit : null, qbLive: qb && qb.s2on ? y2Live(qb) : null }; })()`);
  ok(`a Year 2-3 player's live odds are the same in the tab's file and the site-wide index (${n6.live} players)`, n6.live > 5 && !n6.bad.length, JSON.stringify(n6.bad));
  ok(`QB marks and PPG say 6-point passing TDs (${n6.qbUnit}${n6.qbLive ? '; ' + n6.qbLive.slice(0, 60) : ''})`, n6.qbUnit === ' (6-pt passing TDs)' && (!n6.qbLive || /6-pt passing TDs/.test(n6.qbLive)), JSON.stringify(n6));
  // 7a. (Dec 22) the card's two columns say what they are: before the draft = any season ever (QB: Years 1-3, the model's own window), now = Year 2 or 3
  // (Dec 31) with 2.0 on, his draft-day odds are about the same years and mark, and both columns say them (Years 2-4)
  const now = `${mf.v('rookie.or')} only`, first = pos => (TWO ? mf.v('rookie.or') : mf.ever(pos) ? 'any season ever' : 'any of Years 1–3');
  for (const [pos, want] of ['WR', 'RB', 'TE', 'QB'].map(p => [p, first(p)])) { const t = await ev(`(() => { const x = Y2IDX.by, k = Object.keys(x).find(z => z.startsWith('${pos}|') && x[z].yr === Y2IDX.season && x[z].now != null); return pmnPriorTable({ pos: '${pos}', name: x[k].n }, x[k]); })()`); ok(`${pos} card: ${TWO ? 'on draft day' : 'before the draft'} reads "${want}", now "${now}"`, t.includes(`>${want}<`) && t.includes(`>${now}<`) && t.includes(TWO ? '>On draft day<' : '>Before the draft<'), t.slice(0, 900)); }
  // 7. the young-core count and the card
  // (Dec 31) with 2.0 on, a mark he reached as a rookie settles nothing: those men (had) keep their live odds
  const h7 = await J(`(() => { const E = P.filter(p => p && !p.pick && V[p.id] && (lifeStage(p) || {}).${TWO ? 'had' : 'early'}).map(p => { const y = youngOdds(p), L = lifeStage(p);
      return { n: p.name, odds: y && y.odds, src: y && y.src, now: L.y ? L.y.now : null, live: !!(L.y && L.y.s2on), panel: L.y && L.y.s2on ? (pmnLivePanel(p) || '').replace(/<[^>]+>/g, ' ').includes(L.y.s2_stage === 'settled' ? 'Year 2' : Math.round(L.y.now) + '%') : null }; });
    const w = P.find(p => p && !p.pick && p.pos === 'WR' && (lifeStage(p) || {}).stage === '${TWO ? 'y2' : 'pre'}' && modelRow(p) && ['Blue Chip', 'Contributor', 'Upside'].includes(modelRow(p).r.tier));
    const tp = w ? pmnTierPanel(w) : ''; return { E, tierLine: (tp.match(/\\d+ of \\d+ in '\\d\\d(–'\\d\\d)? already hit \\d+\\+/) || [null])[0], w: w && w.name }; })()`);
  if (TWO) ok(`a second-year player who reached the mark as a rookie keeps his own odds in the young-core count (${h7.E.map(x => `${x.n} ${Math.round(x.odds)}%`).join(', ')})`, h7.E.length >= 3 && h7.E.every(x => x.src === 'y2' && x.odds === x.now) && h7.E.some(x => x.odds < 100), JSON.stringify(h7.E));
  else ok(`every Years 1-3 player who already hit reads 100% in the young-core count (${h7.E.map(x => x.n).join(', ')})`, h7.E.length >= 3 && h7.E.every(x => x.odds === 100 && x.src === 'hit'), JSON.stringify(h7.E.filter(x => x.odds !== 100)));
  ok('their cards still show the live Year 2-3 panel (his odds of another one, or his Year 2 hit)', h7.E.filter(x => x.live).every(x => x.panel) && h7.E.some(x => x.live), JSON.stringify(h7.E));
  ok(`the card's tier panel ${TWO ? 'has no early-hit line: his best two are known after Year 3' : 'shows the early-hit line'} (${h7.w}: ${h7.tierLine})`, !!h7.w && !!h7.tierLine === !TWO, JSON.stringify(h7));
  ok('no page errors (1280)', !errs.length, errs.join(' | '));
  await ctx.close();
}

// ================================================================ 8. the offseason (injected last_done = season)
{
  MODE = 'offseason';
  const { ctx, errs, ev, J, until } = await open(1280);
  await until(`owners.length >= 12 && Y2IDX.rev > 0`, 90000); await ev(`switchTab('rookies')`); await until(`!!(Y2.data && document.querySelector('.rok-y2[data-pos="WR"] [data-y2open]'))`, 20000); await sleep(400);
  const o = await J(`(() => { const host = document.querySelector('.rok-y2[data-pos="WR"]'), t = host.innerText, opts = [...host.querySelectorAll('.y2-year option')].map(x => x.textContent);
    return { lastDone: Y2.data.last_done, season: Y2.data.season, lock: /tiers lock after Week/.test(t), liveOpt: opts.some(x => /\\(live\\)/.test(x)), over: /rookie season over/.test(t), movers: /Biggest (rise|drop)/.test(t) }; })()`);
  ok(`offseason (last_done ${o.lastDone} = season ${o.season}): no "tiers lock after Week 18", no "(live)", no movers, "rookie season over"`, o.lastDone === o.season && !o.lock && !o.liveOpt && !o.movers && o.over, JSON.stringify(o));
  // (Dec 14, Gemini's Rookies confirmation RK-C2) the tier cell, a player's chart and the all-players chart read the season as over
  const o2 = await J(`(() => { const D = Y2.data, rows = D.pos.WR.players.filter(p => p.yr === D.season), t = document.querySelector('.rok-y2[data-pos="WR"]').innerText;
      const p = rows.find(q => q.v && q.v.filter(x => x != null).length >= 2);
      y2Chart(p, 'WR', D); const c = (document.getElementById('y2ChartPop') || {}).innerText || ''; document.getElementById('y2ChartPop')?.remove();
      y2Grid(rows, 'WR', D); const g = (document.getElementById('y2ChartPop') || {}).innerText || ''; document.getElementById('y2ChartPop')?.remove();
      return { untiered: rows.filter(q => !q.tier && q.now != null && !q.thin).length, prog: (t.match(/in progress/g) || []).length,
        chart: /end of rookie year/.test(c) && !/· now /.test(c), grid: /odds at the end of the rookie year/.test(g) && !/current odds/.test(g), c: c.slice(0, 160), g: g.slice(0, 160) }; })()`);
  ok(`offseason: no "in progress" in the tier column (${o2.untiered} untiered players), a player's chart says "end of rookie year", the all-players chart "odds at the end of the rookie year"`, o2.untiered > 0 && o2.prog === 0 && o2.chart && o2.grid, JSON.stringify(o2));
  ok('no page errors (offseason)', !errs.length, errs.join(' | '));
  await ctx.close();
}

// ================================================================ 8b. Week 17 and the board's nicknames (Dec 14, Gemini's Rookies confirmation)
{
  MODE = 'nick';
  const { ctx, errs, ev, J, until } = await open(1280);
  await until(`owners.length >= 12 && Y2IDX.rev > 0`, 90000); await ev(`switchTab('rookies')`); await until(`!!(Y2.data && document.querySelector('.rok-y2[data-pos="WR"] [data-y2open]'))`, 20000); await sleep(400);
  // RK-C1: after Week 17 every team has 16 games with Week 18 to come; only fin (every game played) is the season's end
  const b = await J(`(() => { const D = Y2.data, P = D.pos.WR, p = P.players.find(q => q.yr === D.season && q.bl && q.bl.k);
      const txt = h => { const d = document.createElement('div'); d.innerHTML = h; return d.innerText; };
      return { n: p && p.n, w17: txt(y2Blurb({ ...p, fin: false, bl: { ...p.bl, k: 16 } }, P, 'WR')), end: txt(y2Blurb({ ...p, fin: true, bl: { ...p.bl, k: 17 } }, P, 'WR')) }; })()`);
  ok(`Week 17 (16 team games, the season not over): the blurb says "after 16 team games", at the end "at season end" (${b.n})`, /after 16 team games/.test(b.w17) && !/at season end/.test(b.w17) && /at season end/.test(b.end), JSON.stringify(b).slice(0, 300));
  // RK-C3: a row under a board nickname is found by the list's name (the index carries boardKey)
  const k = await J(`({ hit: !!Y2IDX.by['RB|daylan smothers'], n: (Y2IDX.by['RB|daylan smothers'] || {}).n })`);
  ok(`a Year 2-3 row listed as "Hollywood Smothers" is found as Daylan Smothers (the big board's nickname, boardKey)`, k.hit && k.n === 'Hollywood Smothers', JSON.stringify(k));
  ok('no page errors (Week 17, nicknames)', !errs.length, errs.join(' | '));
  await ctx.close();
}

// ================================================================ 9. the file missing (404)
{
  MODE = 'missing';
  const { ctx, errs, ev, J, until } = await open(1280);
  await until(`owners.length >= 12 && P.length > 100`, 90000); await ev(`switchTab('rookies')`); await sleep(2500);
  const m = await J(`document.querySelector('.rok-y2[data-pos="WR"]').innerText`);
  ok(`the Year 2-3 file missing: the card says so ("${m.trim().slice(0, 50)}")`, /odds aren.t available yet/.test(m), m.slice(0, 200));
  ok('no page errors (file missing)', !errs.length, errs.join(' | '));
  await ctx.close();
}

// ================================================================ 10. phones
{
  MODE = 'normal';
  const { ctx, page, errs, ev, J, until } = await open(390);
  await until(`owners.length >= 12 && Y2IDX.rev > 0`, 90000); await ev(`switchTab('rookies')`); await until(`!!(Y2.data && document.querySelector('.rok-y2[data-pos="WR"] [data-y2open]'))`, 20000); await sleep(400);
  const p = await J(`(() => { const host = document.querySelector('.rok-y2[data-pos="WR"]'), D = Y2.data; Y2.all = false; Y2.yr = D.season; Y2.own = 'all'; renderY2('WR');
    const n = D.pos.WR.players.filter(x => x.yr === D.season).length, cards = new Set([...host.querySelectorAll('[data-y2open]')].map(e => e.dataset.y2open)).size;
    return { n, cards, more: !!host.querySelector('[data-y2more]'), sw: document.documentElement.scrollWidth, nl: NLON() }; })()`);
  ok(`phones: ${Math.min(12, p.n)} of ${p.n} cards, then Show all; nothing scrolls sideways (${p.sw}px)`, p.nl && p.cards === Math.min(12, p.n) && p.more === (p.n > 12) && p.sw <= 390, JSON.stringify(p));
  const y = await J(`(() => { const D = Y2.data; Y2.yr = D.season - 1; renderY2('WR'); const t = document.querySelector('.rok-y2[data-pos="WR"]').innerText;
    const withY2 = D.pos.WR.players.filter(x => x.yr === D.season - 1 && x.best == null && x.y2 != null).length;
    return { withY2, label: /Y2 so far/.test(t), star: /\\d\\.\\d\\*/.test(t) }; })()`);
  ok(`phones, last season's class: the Year 2 tile is labeled "Y2 so far" with no bare * (${y.withY2} players with a Year 2 number)`, y.withY2 > 0 && y.label && !y.star, JSON.stringify(y));
  ok('no page errors (390)', !errs.length, errs.join(' | '));
  await ctx.close();
}
console.log(`\n## Rookies tab: ${pass} of ${pass + fail} passed`);
await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
