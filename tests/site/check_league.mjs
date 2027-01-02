// Self-test of the League tab, from Gemini's League audit (Dec 14). Headless Chromium on the site checks' made-up league
// (fixture.mjs) plus a second made-up league, no network. Every fix in that audit is checked with the failure it fixes
// injected, and every case is able to fail (CLAUDE.md rule 4):
//   1. the league loads with an orphan roster (owner_id null) and a co-owned roster; a co-owner's username finds his team
//   2. the lottery: lotteryDist([1,2,3,4,5,7,9,11,13,15]) rows and columns each sum to 1, the 1-chip team's 1.01 is
//      52.68%, top 3 79.66%, 1.10 1.43% (a with-replacement draw, injected, fails the same check)
//   3. the draft order: standings (worst record first, lower PF breaks ties) and Max PF (teams outside the playoff field
//      by lowest Max PF, then the field worst record first), the two orders differ, and the strip's note says so
//   4. playoff odds on Week 14 (one week left): every team's numbers in 0-100, the card lists every team; the playoff
//      odds trend runs Weeks 3-13 and matches the standings (a changed record, injected, stops it with "mismatch")
//   5. a league's own playoff field (a 4-team division bracket, injected): the playoff model, the matchups' round count
//      and the champion's week use the same field size
//   6. Rankings: Win Now = the playoff model's winNowOf for every team, also a team with no QB (injected: the old column
//      left his QB slot empty), and Team timeline's Now = Win Now for every team (Dec 14, LG-C3); Young Core = sideModelStats' yHits; Fit is words only, who has what the other is short of (no 0-100 score, no sort: Dec 31 2026); all 5 filter pills
//   7. matchups: your game first, with a win chance between 0 and 1
//   7b. the pick grid: a traded 1st (injected) moves to its new team, marked *, and the old team has none
//   8. Trade History: a FAAB-only trade reads "Not graded · FAAB only"; a manager filter filters, and a switch to a
//      league without him shows that league's every trade (the old filter blanked it)
//   9. a league switch while the old league's trades load (delayed, injected): the new league's trades load after it
//  10. the sell card says "Players", not "Starters" (it scans the whole roster), its empty state too (Dec 14, LG-C1)
//  11. a finished regular season (state Week 15, Week 14 scored, injected): the simulation stops (left = 0) and the
//      card says so (this league has no bracket: Dec 21, title odds from it are check_moments.mjs's); on Week 14 it doesn't
//  12. phones (390): the 4 New look sub-tabs, nothing scrolls sideways
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_league.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8797);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);

// ---------------------------------------------------------------- the two made-up leagues
const { L, body: B1 } = buildLeague(ROOT);
const L2 = '900000000000000002';
const SL = JSON.parse(JSON.stringify(B1));
{
  const ro = SL[`/league/${L}/rosters`], us = SL[`/league/${L}/users`];
  ro[6].co_owners = ['u13']; us.push({ user_id: 'u13', display_name: 'CoBoss', metadata: {} });   // roster 7 is co-owned
  ro[11].owner_id = null; SL[`/league/${L}/users`] = us.filter(x => x.user_id !== 'u12');        // roster 12 is an orphan
  // Max PF not in record order, so the two draft orders differ (a fixed shuffle, not random)
  ro.forEach((r, i) => { r.settings.ppts = Math.floor(r.settings.fpts * (1 + ((i * 7) % 5) / 10)); });
  // Week 14: scheduled, not played (one week left); the week-13 pairings with no points
  SL[`/league/${L}/matchups/14`] = B1[`/league/${L}/matchups/13`].map(m => ({ ...m, points: 0, starters_points: m.starters_points.map(() => 0), players_points: {} }));
  // a FAAB-only trade: roster 2 gets roster 3's 14th player, roster 3 gets only $10 of FAAB
  const p3 = ro[2].players[14];
  SL[`/league/${L}/transactions/2`] = [{ type: 'trade', status: 'complete', transaction_id: 'tf1', roster_ids: [2, 3], adds: { [p3]: 2 }, drops: { [p3]: 3 },
    draft_picks: [], waiver_budget: [{ sender: 2, receiver: 3, amount: 10 }], created: Date.now() - 5 * 864e5, status_updated: Date.now() - 5 * 864e5 }];
  // a traded pick: roster 5's 2027 1st now belongs to roster 1 (roster 1 holds two, roster 5 none)
  SL[`/league/${L}/traded_picks`] = [{ season: '2027', round: 1, roster_id: 5, previous_owner_id: 5, owner_id: 1 }];
  // the second league: the same rosters and trades under other managers' names
  Object.entries(B1).forEach(([k, v]) => { if (k.startsWith(`/league/${L}`)) SL[k.replace(L, L2)] = JSON.parse(JSON.stringify(v)); });
  SL[`/league/${L2}`] = { ...SL[`/league/${L2}`], league_id: L2, name: 'Second League' };
  SL[`/league/${L2}/users`] = SL[`/league/${L2}/users`].map((x, i) => ({ ...x, display_name: `Mgr${i + 1}`, metadata: { team_name: `Mgr ${i + 1}` } }));
}
const OVER = JSON.parse(JSON.stringify(SL));   // the regular season over: Week 14 scored, Sleeper on Week 15
OVER[`/league/${L}/matchups/14`] = B1[`/league/${L}/matchups/13`];
OVER['/state/nfl'] = { ...OVER['/state/nfl'], week: 15, display_week: 15, leg: 15 };

const cfg = (id, name, me) => ({ id, name, numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
  slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me, qbValMode: 'auto', playoffTeams: 6, playoffWeekStart: 15 });
const SAVED = [cfg(L, 'Test League', 'CoBoss'), cfg(L2, 'Second League', 'Mgr1')];
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 400) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const DELAY = { on: false };   // hold league 1's trade lists (the race in 9)

async function open(width, body = SL) {
  const ctx = await browser.newContext({ viewport: { width, height: 900 } }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg, saved]) => { try {
    if (!sessionStorage.getItem('__seeded')) { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', saved); sessionStorage.setItem('__seeded', '1'); }
  } catch (e) { /* */ } }, [L, JSON.stringify(SAVED)]);
  await page.route(/^https?:\/\/(?!localhost)/, async route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) {
      const p = u.pathname.replace('/v1', ''), b = body[p];
      if (DELAY.on && p.startsWith(`/league/${L}/transactions/`)) await sleep(3000);
      return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' });
    }
    if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/index.html#league`);
  if (process.env.OFFLINE === '1' && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s);
  const J = async s => JSON.parse(await ev(`JSON.stringify(${s})`));
  const until = async (expr, ms) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await ev(expr)) return true; } catch (e) { /* */ } await sleep(400); } return false; };
  return { ctx, page, errs, ev, J, until };
}
const switchTo = id => `(() => { const s = document.getElementById('leagueSel'); s.value = ${JSON.stringify(id)}; s.dispatchEvent(new Event('change')); return true; })()`;

// ================================================================ 1-10: Week 14, 1280
{
  const { ctx, errs, ev, J, until } = await open(1280);
  const ready = await until(`owners.length === 12 && P.length > 100 && activeLeague.id === '${L}' && !!playoffData() && !PLAYOFF.loading && Array.isArray(TRADE_HISTORY)`, 90000);
  ok('the hub, the league, its matchups and its trades loaded', ready);
  await ev(`switchTab('league')`); await sleep(800);

  // 1. orphan and co-owner
  const own = await J(`({ owners: owners.slice(), me: ME, rid7: RID_TO_KEY[7], rid12: RID_TO_KEY[12], n12: T[RID_TO_KEY[12]] && T[RID_TO_KEY[12]].n })`);
  ok(`the orphan roster is a team of its own (${own.rid12}, "${own.n12}")`, own.owners.length === 12 && own.rid12 && own.owners.includes(own.rid12) && own.rid12 !== own.rid7, JSON.stringify(own));
  ok(`the co-owner's username finds his team (ME = ${own.me}, roster 7 = ${own.rid7}), not the first team (${own.owners[0]})`,
    own.me === own.rid7 && own.owners[0] !== own.rid7, JSON.stringify(own));

  // 2. the lottery
  const lot = await J(`(() => { const chips = [1, 2, 3, 4, 5, 7, 9, 11, 13, 15];
    const chk = D => { const rows = D.map(r => r.reduce((a, b) => a + b, 0)), cols = D[0].map((_, j) => D.reduce((a, r) => a + r[j], 0));
      return { sums: rows.concat(cols).every(x => Math.abs(x - 1) < 1e-9), p01: D[0][0], top3: D[0][0] + D[0][1] + D[0][2], p10: D[0][9] }; };
    const wrong = c => { const t = c.reduce((a, b) => a + b, 0); return c.map(x => c.map(() => x / t)); };   // with replacement
    return { real: chk(lotteryDist(chips)), wrong: chk(wrong(chips)) }; })()`);
  ok(`lottery: every row and column sums to 1; the 1-chip team 1.01 ${(lot.real.p01 * 100).toFixed(2)}%, top 3 ${(lot.real.top3 * 100).toFixed(2)}%, 1.10 ${(lot.real.p10 * 100).toFixed(2)}%`,
    lot.real.sums && Math.abs(lot.real.p01 - 0.5268) < 5e-5 && Math.abs(lot.real.top3 - 0.7966) < 5e-5 && Math.abs(lot.real.p10 - 0.0143) < 5e-5, JSON.stringify(lot.real));
  ok('lottery negative control: a with-replacement draw fails the column sums', !lot.wrong.sums, JSON.stringify(lot.wrong));

  // 3. the draft order
  const raw = SL[`/league/${L}/rosters`].map(r => ({ rid: r.roster_id, w: r.settings.wins, pf: r.settings.fpts, mpf: r.settings.ppts }));
  const stand = raw.slice().sort((a, b) => a.w - b.w || a.pf - b.pf).map(r => r.rid);
  const best = raw.slice().sort((a, b) => b.w - a.w || b.pf - a.pf), field = new Set(best.slice(0, 6).map(r => r.rid));
  const maxpf = [...raw.filter(r => !field.has(r.rid)).sort((a, b) => a.mpf - b.mpf || a.w - b.w || a.pf - b.pf).map(r => r.rid), ...best.filter(r => field.has(r.rid)).reverse().map(r => r.rid)];
  const orderNow = () => J(`Object.entries(SLOT_BY_RID).sort((a, b) => a[1] - b[1]).map(x => Number(x[0]))`);
  const o1 = await orderNow();
  ok('draft order (standings): worst record first, lower PF breaks ties', JSON.stringify(o1) === JSON.stringify(stand), `${o1} vs ${stand}`);
  ok('draft order negative control: best record first is a different order', JSON.stringify(o1) !== JSON.stringify(stand.slice().reverse()));
  await ev(`(activeLeague.draftOrder = 'maxpf', syncLiveSleeperAndFC(true), true)`); await sleep(300);
  await until(`activeLeague.draftOrder === 'maxpf' && SLOT_BY_RID && Object.keys(SLOT_BY_RID).length === 12 && !document.getElementById('syncPill')?.textContent.includes('Syncing')`, 20000); await sleep(1500);
  const o2 = await orderNow(), sub = await ev(`(all(), document.getElementById('draftOrderSub').textContent)`);
  ok('draft order (Max PF): the teams outside the playoff field by lowest Max PF, then the field worst record first', JSON.stringify(o2) === JSON.stringify(maxpf), `${o2} vs ${maxpf}`);
  ok('draft order: the Max PF order differs from the standings order (the injected Max PF bites)', JSON.stringify(o2) !== JSON.stringify(o1));
  ok('draft order note (Max PF): says the playoff teams pick after the rest', /playoff teams pick after/.test(sub), sub);
  await ev(`(activeLeague.draftOrder = 'standings', syncLiveSleeperAndFC(true), true)`); await sleep(300);
  await until(`JSON.stringify(Object.entries(SLOT_BY_RID).sort((a, b) => a[1] - b[1]).map(x => Number(x[0]))) === ${JSON.stringify(JSON.stringify(stand))}`, 20000);
  await until(`!!playoffData() && !PLAYOFF.loading && Array.isArray(TRADE_HISTORY)`, 30000); await sleep(500);

  // 4. playoff odds, Week 14
  const po = await J(`(() => { const s = simulatePlayoffs(); renderPlayoffCard(); const el = document.getElementById('playoffCard');
    const fields = Object.values(s.res).flatMap(r => ['po', 'bye', 'title'].filter(f => r[f] != null).map(f => r[f]));
    return { left: s.left, n: Object.keys(s.res).length, inRange: fields.length >= 24 && fields.every(x => Number.isFinite(x) && x >= 0 && x <= 100),
      named: owners.filter(k => el.textContent.includes(T[k].n)).length, bad: (el.innerText.match(/\\b(NaN|undefined)\\b/g) || []).length, over: /regular season is over/.test(el.textContent) }; })()`);
  ok(`playoff odds, Week 14: one week left, all 12 teams' odds in 0-100, the card names every team, no NaN`, po.left === 1 && po.n === 12 && po.inRange && po.named === 12 && !po.bad && !po.over, JSON.stringify(po));

  // (Neon, Jan 2 2027) a league nobody has said the draft order of: read as by standings, said so, and pressing Standings settles it without another sync
  const words = () => J(`(renderLeague(), renderPlayoffCard(), { card: document.getElementById('playoffCard').textContent, sub: document.getElementById('draftOrderSub').textContent, saved: savedLeagues[0].draftOrder || null, pill: document.getElementById('syncPill')?.textContent || '' })`);
  await ev(`(delete activeLeague.draftOrder, delete savedLeagues[0].draftOrder, true)`); const w0 = await words(), link0 = await J(`myLinkRead(new URL(myLink()).searchParams.get('my'))[0].set`);
  await ev(`(document.querySelector('.dorder-btn[data-dorder="standings"]').click(), true)`); const own1 = await ev(`document.getElementById('playoffCard').textContent`), w1 = await words(), link1 = await J(`myLinkRead(new URL(myLink()).searchParams.get('my'))[0].set`);
  ok('draft order not chosen: the odds and the order say how it is read, and pressing Standings settles it', /if the worst record picks first/.test(w0.card) && /^.*Nobody has said how this league drafts/.test(w0.sub) && w1.saved === 'standings' && /under your draft-order setting/.test(own1) && /under your draft-order setting/.test(w1.card) && !/Nobody has said/.test(w1.sub) && !/Syncing/.test(w1.pill), JSON.stringify([w0.sub.slice(0, 120), w1.saved, w1.sub.slice(0, 120)]));
  ok('draft order not chosen: your own link carries that, and the choice once made', !('draftOrder' in link0) && link1.draftOrder === 'standings', JSON.stringify([link0, link1]));

  // 5. one playoff field size
  const fs5 = await J(`(() => { const had = LEAGUE_RULES[activeLeague.id], div = owners.map(k => T[k].div);
    const before = { size: typeof playoffFieldSize === 'function' ? playoffFieldSize() : null, champ: leagueChampWeek().end };
    LEAGUE_RULES[activeLeague.id] = { bracket: [[1, 1], [2, 1], [1, 2], [2, 2]] }; owners.forEach((k, i) => { T[k].div = 1 + (i % 2); });
    PO_MODEL = { key: '', m: null };
    const m = playoffModel(), after = { size: typeof playoffFieldSize === 'function' ? playoffFieldSize() : null, pt: m && m.pt, champ: leagueChampWeek().end };
    if (had) LEAGUE_RULES[activeLeague.id] = had; else delete LEAGUE_RULES[activeLeague.id]; owners.forEach((k, i) => { T[k].div = div[i]; }); PO_MODEL = { key: '', m: null };
    return { before, after }; })()`);
  ok(`playoff field: 6 teams from Sleeper end in Week ${fs5.before.champ}; a 4-team bracket (injected) is 4 for the model and ends in Week ${fs5.after.champ}`,
    fs5.before.size === 6 && fs5.before.champ === 17 && fs5.after.size === 4 && fs5.after.pt === 4 && fs5.after.champ === 16, JSON.stringify(fs5));

  // 6. Rankings
  const rk = await J(`(() => { const { rows } = getLeaguePartnerProfiles();
    const wn = rows.map(r => ({ o: r.o, a: r.winNow, b: winNowOf(T[r.o].ids) })), yc = rows.map(r => ({ o: r.o, a: r.yHits, b: sideModelStats([...(T[r.o].ids || []), ...(T[r.o].pk || []).map(x => x[0])].map(id => ({ id }))).yHits }));
    return { n: rows.length, wnOk: wn.every(x => Math.abs(x.a - x.b) < 0.5), wnBad: wn.filter(x => Math.abs(x.a - x.b) >= 0.5).slice(0, 3), ycOk: yc.every(x => Math.abs(x.a - x.b) < 1e-9), anyY: yc.some(x => x.a > 0) }; })()`);
  ok('Rankings: Win Now = winNowOf for all 12 teams', rk.n === 12 && rk.wnOk, JSON.stringify(rk));
  ok('Rankings: Young Core = sideModelStats yHits for all 12 teams (and some team has young players)', rk.ycOk && rk.anyY, JSON.stringify(rk));
  const noQb = await J(`(() => { const k = owners[2], ids0 = T[k].ids; T[k].ids = ids0.filter(id => P[id] && P[id].pos !== 'QB');
    const r = getLeaguePartnerProfiles().rows.find(x => x.o === k), want = winNowOf(T[k].ids);
    const bare = solveLineup(T[k].ids.filter(id => !longOut(id, k)), id => (P[id] && P[id].rdv) || 0).total;   // no waiver fill: the old column
    T[k].ids = ids0; return { got: r.winNow, want, bare }; })()`);
  ok(`Rankings: a team with no QB (injected) reads ${Math.round(noQb.got)} = winNowOf ${Math.round(noQb.want)}`, Math.abs(noQb.got - noQb.want) < 0.5, JSON.stringify(noQb));
  ok('Rankings negative control: without the waiver fill that team reads lower', noQb.want - noQb.bare > 1, JSON.stringify(noQb));
  // (Dec 14, Gemini's League confirmation LG-C3) Team timeline's Now = Win Now for every team, the team with no QB too
  const tl = await J(`(() => { const k = owners[2], ids0 = T[k].ids; T[k].ids = ids0.filter(id => P[id] && P[id].pos !== 'QB');
    const rows = typeof timelineRows === 'function' ? timelineRows() : [], d = rows.map(r => Math.abs(r.s[0] - winNowOf(T[r.o].ids)));
    const nq = rows.find(r => r.o === k), bare = solveLineup(T[k].ids.filter(id => !longOut(id, k)), id => projWinNow(id, 0)).total, want = winNowOf(T[k].ids); T[k].ids = ids0;
    return { n: rows.length, worst: d.length ? Math.max(...d) : null, noQb: nq ? Math.round(nq.s[0]) : null, want: Math.round(want), bare: Math.round(bare) }; })()`);
  ok(`Team timeline: Now = Win Now (winNowOf) for all ${tl.n} teams, the team with no QB too (${tl.noQb})`, tl.n === 12 && tl.worst != null && tl.worst < 0.5, JSON.stringify(tl));
  ok('Team timeline negative control: the old lineup (no waiver fill) reads that team lower', tl.want - tl.bare > 1, JSON.stringify(tl));
  ok('the sell card\'s empty state says "players", as its header (it scans the whole roster)', !/No starters on your roster/.test(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8')));
  const fit = await J(`(() => { const rows = getLeaguePartnerProfiles().rows, f = computeFit(rows), v = Object.values(f).map(x => typeof x === 'number' ? x : x && (x.score ?? x.fit)).filter(x => x != null);
    return { n: v.length, max: v.length ? Math.max(...v) : null, min: v.length ? Math.min(...v) : null, sample: JSON.stringify(Object.values(f)[0]).slice(0, 200) }; })()`);
  ok(`Fit: the best partner scores 100 (${fit.n} partners, lowest ${fit.min})`, fit.n === 11 && fit.max === 100 && fit.min < 100, JSON.stringify(fit));
  const fw = await J(`(() => { const rows = getLeaguePartnerProfiles().rows, f = computeFit(rows); return [...document.querySelectorAll('#leagueBody tr[data-openrow]')].map(t => { const o = t.dataset.openrow, z = f[o] || {}; return { o, me: o === ME, got: t.children[10].textContent.trim(), want: o === ME ? 'you' : [z.send ? 'you→' + z.send : '', z.recv ? z.recv + '→you' : ''].join('') || '—' }; }); })()`);
  ok(`Fit's column: words, right for all ${fw.length} teams, and no number`, fw.length === 12 && fw.every(x => x.got === x.want && !/\d/.test(x.got)) && fw.some(x => /→you/.test(x.got)), JSON.stringify(fw.filter(x => x.got !== x.want).slice(0, 3)));
  const pills = await J(`(() => { const out = {}; const { rows } = getLeaguePartnerProfiles();
    ['ALL', 'contender', 'retool', 'rebuild', 'has27'].forEach(f => { const b = document.querySelector('[data-lfilter="' + f + '"]'); b.click();
      const want = rows.filter(r => f === 'ALL' || (f === 'has27' ? r.count27First > 0 : r.arch.archetype === f)).map(r => r.o).sort();
      const got = [...document.querySelectorAll('#leagueBody tr[data-openrow]')].map(e => e.dataset.openrow).sort();
      out[f] = { want: want.length, same: JSON.stringify(want) === JSON.stringify(got) }; });
    document.querySelector('[data-lfilter="ALL"]').click(); return out; })()`);
  const pillN = Object.values(pills).map(x => x.want);
  ok(`Rankings pills: All / Contenders / Retool / Rebuild / Owns 1st each show their teams (${pillN.join(' / ')})`,
    Object.values(pills).every(x => x.same) && pills.ALL.want === 12 && pillN.slice(1, 4).reduce((a, b) => a + b, 0) === 12 && pills.has27.want === 11, JSON.stringify(pills));
  const pg = await J(`(() => { renderPickGrid(); const tb = document.querySelector('#pickGridCard table'), hs = [...tb.querySelectorAll('thead th')].map(h => h.textContent.trim());
    const col = hs.findIndex(h => /^'27 1st/.test(h)), cell = rid => { const n = T[RID_TO_KEY[rid]].n, tr = [...tb.querySelectorAll('tbody tr')].find(r => r.cells[0].textContent.trim().startsWith(n)); return tr ? tr.cells[col].innerHTML : null; };
    return { col, r1: cell(1), r5: cell(5), r2: cell(2) }; })()`);
  ok('pick grid: the traded 2027 1st (injected) counts 2 for its new team, marked *, and none for the old one',
    pg.col > 0 && /^2<sup>\*<\/sup>/.test(pg.r1 || '') && /^–/.test(pg.r5 || '') && /^1(?!<sup>)/.test(pg.r2 || ''), JSON.stringify(pg));

  // 7. matchups
  await until(`MU.mine && MU.mine.lid === activeLeague.id && !MU.mine.loading`, 20000);
  const mu = await J(`(() => { const el = document.getElementById('matchupsCard'), wk = 14, rows = (playoffData().weeks[13] || []);
    const mine = rows.find(m => RID_TO_KEY[m.roster_id] === ME), opp = mine && rows.find(m => m.matchup_id === mine.matchup_id && m.roster_id !== mine.roster_id);
    const firstYou = (() => { const t = el.innerText, iy = t.indexOf('YOU'), io = owners.filter(k => k !== ME).map(k => t.indexOf(T[k].n)).filter(i => i >= 0); return iy >= 0 && iy < Math.min(...io) + 400; })();
    return { w: MU.mine.w, opp: MU.mine.opp, want: opp ? RID_TO_KEY[opp.roster_id] : null, pa: MU.mine.pa, bad: (el.innerText.match(/\\b(NaN|undefined)\\b/g) || []).length, firstYou }; })()`);
  ok(`matchups: your Week ${mu.w} game against ${mu.want}, win chance ${(mu.pa * 100).toFixed(0)}%, no NaN`, mu.w === 14 && mu.opp && mu.opp === mu.want && mu.pa > 0 && mu.pa < 1 && !mu.bad, JSON.stringify(mu));

  // 8. Trade History
  const th = await J(`(() => { renderTradeHistory(); const box = document.getElementById('tradeHistoryBox'), t = box.textContent;
    return { n: TRADE_HISTORY.length, faab: /Not graded · FAAB only/.test(t), all: (t.match(/(\\d+) trades(?! closer to even)/) || [])[1] }; })()`);
  ok(`Trade History: ${th.n} trades, the FAAB-only one reads "Not graded · FAAB only"`, th.n === 7 && th.faab && th.all === '7', JSON.stringify(th));
  const k1 = await ev(`RID_TO_KEY[1]`);
  const f1 = await J(`(() => { document.querySelector('#tradeHistoryBox [data-thfilter="${k1}"]').click(); const t = document.getElementById('tradeHistoryBox').textContent;
    return { filt: st.thFilter, line: (t.match(/\\d+ trades involving [^·]*/) || [''])[0].trim() }; })()`);
  ok(`Trade History: the ${k1} filter shows his trades only (${f1.line})`, f1.filt === k1 && /^1 trades involving/.test(f1.line), JSON.stringify(f1));
  await ev(switchTo(L2));
  const sw = await until(`activeLeague.id === '${L2}' && owners.length === 12 && Array.isArray(TRADE_HISTORY) && TRADE_HISTORY.length === 6 && !TRADE_HISTORY_LOADING`, 30000); await sleep(800);
  const f2 = await J(`(() => { renderTradeHistory(); const t = document.getElementById('tradeHistoryBox').textContent; return { filt: st.thFilter, all: (t.match(/(\\d+) trades(?! involving)/) || [])[1] || null, inv: /trades involving/.test(t), me: ME }; })()`);
  ok(`Trade History: after a switch to a league without ${k1}, every trade shows (filter ${f2.filt}, ${f2.all} trades)`, sw && f2.filt === 'ALL' && f2.all === '6' && !f2.inv, JSON.stringify(f2));

  // 9. a switch while the old league's trades load
  DELAY.on = true;
  await ev(switchTo(L));
  const held = await until(`activeLeague.id === '${L}' && TRADE_HISTORY_LOADING`, 20000);
  await ev(switchTo(L2));
  const back = await until(`activeLeague.id === '${L2}' && owners.length === 12 && Array.isArray(TRADE_HISTORY) && TRADE_HISTORY.length === 6 && !TRADE_HISTORY_LOADING`, 20000);
  DELAY.on = false;
  const f3 = await J(`({ n: Array.isArray(TRADE_HISTORY) ? TRADE_HISTORY.length : TRADE_HISTORY, loading: TRADE_HISTORY_LOADING, lid: activeLeague.id, text: (document.getElementById('tradeHistoryBox').textContent.match(/Loading[^.]*/) || [''])[0] })`);
  ok(`Trade History: a switch while the old league's trades load (held 3 s, injected) loads the new league's (${f3.n} trades)`, held && back && f3.n === 6 && !f3.text, JSON.stringify({ held, back, ...f3 }));

  // 10. the sell card
  await ev(switchTo(L)); await until(`activeLeague.id === '${L}' && owners.length === 12 && T[ME]`, 20000); await sleep(800);
  const sell = await J(`(() => { renderSellCard(); const el = document.getElementById('sellCard') || document.querySelector('[id*="ell"][id*="ard"]'); const t = (el && el.textContent) || '', h = document.getElementById('view-league').textContent;
    return { players: /Players on your roster at the age/.test(t + h), starters: /Starters at the age/.test(t + h) }; })()`);
  ok('sell card: "Players on your roster", not "Starters"', sell.players && !sell.starters, JSON.stringify(sell));

  ok('no page errors at 1280', !errs.length, errs.join(' | '));
  await ctx.close();
}

// ================================================================ 11: the regular season over
{
  const { ctx, errs, ev, J, until } = await open(1280, OVER);
  const ready = await until(`owners.length === 12 && P.length > 100 && !!playoffData() && !PLAYOFF.loading`, 90000);
  await ev(`switchTab('league')`); await sleep(800);
  const r = await J(`(() => { const s = simulatePlayoffs(); renderPlayoffCard(); const t = document.getElementById('playoffCard').textContent; return { left: s && s.left, G: s && s.G, over: /regular season is over\\. Sleeper hasn't posted this league's bracket yet/.test(t) }; })()`);
  ok(`the regular season over (Week 14 scored, Sleeper on 15, injected): left ${r.left}, the card says so`, ready && r.left === 0 && r.G === 14 && r.over, JSON.stringify(r));
  ok('no page errors (season over)', !errs.length, errs.join(' | '));
  await ctx.close();
}

// ================================================================ 12: phones
{
  const { ctx, page, errs, ev, J, until } = await open(390);
  const ready = await until(`owners.length === 12 && P.length > 100 && !!playoffData() && !PLAYOFF.loading`, 90000);
  await ev(`switchTab('league')`); await sleep(1200);
  const subs = await J(`[...document.querySelectorAll('#lgTabs [data-lgsub]')].map(b => b.dataset.lgsub)`);
  const wide = {};
  for (const s of subs) {
    await ev(`(document.querySelector('#lgTabs [data-lgsub="${s}"]').click(), true)`); await sleep(900);
    wide[s] = await page.evaluate(() => Math.max(document.documentElement.scrollWidth, document.body.scrollWidth));
  }
  ok(`phones (390): the ${subs.length} sub-tabs (${subs.join(', ')}) don't scroll sideways`, ready && subs.length === 4 && Object.values(wide).every(x => x <= 390), JSON.stringify(wide));
  ok('no page errors at 390', !errs.length, errs.join(' | '));
  await ctx.close();
}

await browser.close(); srv.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
