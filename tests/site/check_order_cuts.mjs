// The Dec 24 2026 check of every number on League and Trade Calc against Sleeper: each bug it found, made to happen again in a made-up league (moments.mjs), with the right answer worked out
// here from the league's own rosters and brackets. No network. Every part fails on the page as it was before (run it with that index.html in a copy of the repo).
//   A. the projected draft order once the playoffs are on: playoff teams in the order they go out, the champion last; nothing moves before the first result; a team that lost its Toilet Bowl
//      game can't show at 1.01 or 1.02; a bracket Sleeper doesn't send is said, and the order falls back to the standings
//   B. the trade card's roster line: a player sent from an IR or taxi slot frees no active spot; a player nobody has a value for, and a kicker or defense past the starting slots, is cut before
//      anyone with value. Scout's likely drop is the same man
//   C. the opened team's roster count is Sleeper's, and the ones with no value are named
//   D. Trade History's table says how many of a manager's trades are graded
//   E. the best-fit sweep grades every step at the strength it says (the step equal to Blend's own Auto value was graded at KTC's and FantasyCalc's instead)
//   F. the sell card says its points are full PPR; the header counts every starter Sleeper does, kicker and defense too; no chip offers a draft slot that's already in the deal; the
//      card counts games without an offensive snap and calls them that (a backup who dressed for special teams had "missed" them)
// Usage: PW_MODULE=<playwright> [CHROME_PATH=] OFFLINE=1 [TW_CSS=] [V=1] [SHOT=<folder>] node tests/site/check_order_cuts.mjs [root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment } from './moments.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8836), OFF = process.env.OFFLINE === '1';
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u); if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b); }).listen(PORT);
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms)), J = JSON.stringify, ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x != null ? ' :: ' + String(x).slice(0, 500) : ''}`); };
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
// M: the moment; edit(B): what's done to its rosters; saved: the league's saved settings; dead(url): what doesn't answer
async function open(M, { edit, saved = {}, dead = () => false, width = 1280 } = {}) {
  const B = buildMoment(ROOT, M); B.R = B.body[`/league/${B.L}/rosters`]; B.lg = B.body[`/league/${B.L}`]; if (edit) edit(B);
  const ctx = await browser.newContext({ viewport: { width, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200))); await page.clock.setFixedTime(new Date(M.now));
  await page.addInitScript(([lg, x]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto', ...x }])); } catch (e) { /* */ } }, [B.L, saved]);
  const js = (route, o) => route.fulfill({ body: J(o), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, route => { const url = route.request().url(), u = new URL(url); if (dead(url)) return route.fulfill({ status: 500, body: 'x' });
    if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1); return B.files[f] && fs.existsSync(path.join(ROOT, f)) ? js(route, B.files[f](JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')))) : route.continue(); }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(route, B.sleeperProj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) return js(route, B.schedOf(+u.pathname.split('/').pop())); const b = B.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
    return /fantasycalc|open-meteo/.test(u.host) ? route.fulfill({ status: 500, body: 'x' }) : route.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#league`); if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s), get = async s => JSON.parse(await ev(`JSON.stringify(${s})`)); for (let i = 0; i < 80; i++) { try { if (await ev(`owners.length >= 12 && P.length > 100 && Array.isArray(TRADE_HISTORY) && !!SL_YEAR`)) break; } catch (e) { /* */ } await sleep(300); } await sleep(700);
  return { B, ctx, page, errs, ev, get };
}
const orderOf = S => S.get(`Object.entries(SLOT_BY_RID).sort((a, b) => a[1] - b[1]).map(x => Number(x[0]))`), text = (S, id) => S.page.evaluate(i => ((document.getElementById(i) || {}).textContent || '').replace(/\s+/g, ' '), id);

// ================================================================ A. the draft order
const worst = R => R.slice().sort((a, b) => a.settings.wins - b.settings.wins || a.settings.fpts - b.settings.fpts).map(r => r.roster_id), WED16 = { now: '2026-12-23T18:00Z', week: 16, type: 'regular' }, OVER = { now: '2027-01-13T18:00Z', week: 1, type: 'post' };
{ // the page's own reading of a bracket, on brackets written out by hand (teams are numbered by seed: 1 is the best)
  const S = await open({ now: '2026-12-16T18:00Z', week: 15, type: 'regular' }), run = (B, k = 'x') => S.get(`(${k} => { const r = playoffRun(${J(B)}, t => t - 1); return r && { out: [...r.out].sort((a, b) => a[1] - b[1] || a[0] - b[0]).map(x => x.join(':')).join(' '), d: r.decided, g: r.games }; })()`);
  const e = (r, m, t1, t2, w, x = {}) => ({ r, m, t1, t2, w: w || null, l: w ? (w === t1 ? t2 : t1) : null, ...x }), f = (a, b) => ({ t1_from: a ? { w: a } : undefined, t2_from: { w: b } });
  const six = (w1, w2, w3, w4, w6) => [e(1, 1, 4, 5, w1), e(1, 2, 3, 6, w2), e(2, 3, 1, w1 || null, w3, f(0, 1)), e(2, 4, 2, w2 || null, w4, f(0, 2)), e(2, 5, null, null, null, { p: 5, t1_from: { l: 1 }, t2_from: { l: 2 } }), e(3, 6, w3 || null, w4 || null, w6, { p: 1, ...f(3, 4) }), e(3, 7, null, null, null, { p: 3, t1_from: { l: 3 }, t2_from: { l: 4 } })];
  const at = async (nm, B, want) => { let r; try { r = await run(B); } catch (x) { r = String(x).slice(0, 80); } ok(`A ${nm}`, J(r) === J(want), J(r)); };
  await at('six teams, nothing played: the better seed goes on', six(), { out: '5:1 6:1 3:2 4:2 2:3 1:4', d: 0, g: 5 }); await at('round 1 in, two upsets', six(5, 6), { out: '3:1 4:1 5:2 6:2 2:3 1:4', d: 2, g: 5 });
  await at('round 2 in, 5 has beaten 1', six(5, 3, 5, 2), { out: '4:1 6:1 1:2 3:2 5:3 2:4', d: 4, g: 5 }); await at('all of it, 5 won it', six(5, 3, 5, 2, 5), { out: '4:1 6:1 1:2 3:2 2:3 5:4', d: 5, g: 5 });
  await at('a round 2 Sleeper hasn\'t paired yet: the best left meets the worst', [e(1, 1, 4, 5, 5), e(1, 2, 3, 6, 3), e(2, 3, 1, null), e(2, 4, 2, null), e(3, 6, null, null, null, { p: 1, ...f(3, 4) })], { out: '4:1 6:1 3:2 5:2 2:3 1:4', d: 2, g: 5 });
  await at('no bracket', [], null); await at('one that doesn\'t add up (a round short of a team)', six(5, 6).filter(x => x.m !== 4), null); await S.ctx.close();
}
for (const [nm, M, saved] of [['Week 16, by standings', WED16, {}], ['Week 16, by Max PF', WED16, { draftOrder: 'maxpf' }], ['Week 16, 8 playoff teams', { ...WED16, field: 8 }, {}], ['Week 16, saved before the playoffs', WED16, { status: 'in_season' }], ['the season over', OVER, {}], ['Week 15, nothing played', { now: '2026-12-16T18:00Z', week: 15, type: 'regular' }, {}]]) {
  const S = await open(M, { saved, edit: B => { if (saved.draftOrder) B.R.forEach((r, i) => { r.settings.ppts = Math.floor(r.settings.fpts * (1 + ((i * 7) % 5) / 10)); }); } }), { B } = S, W = B.body[`/league/${B.L}/winners_bracket`], rank = t => B.order.indexOf(t), o = await orderOf(S);
  // where each playoff team goes out, by hand: the loser of each game on the way to first place; games to come go to the better record
  const side = {}, out = {}, name = (g, k) => side[g[`${k}_from`]?.w] ?? g[k]; W.filter(g => g.p == null || g.p === 1).filter(g => !(g.t1_from && g.t1_from.l)).sort((a, b) => a.r - b.r).forEach(g => { const a = name(g, 't1'), b = name(g, 't2'), w = g.w ?? (rank(a) < rank(b) ? a : b); side[g.m] = w; out[w === a ? b : a] = g.r; out[w] = 99; });
  const inn = Object.keys(out).map(Number), lo = worst(B.R), any = W.some(g => g.w != null), rest = saved.draftOrder ? B.R.filter(r => !inn.includes(r.roster_id)).sort((a, b) => a.settings.ppts - b.settings.ppts).map(r => r.roster_id) : lo.filter(t => !inn.includes(t));
  const want = [...rest, ...lo.filter(t => inn.includes(t)).sort((a, b) => (any ? out[a] - out[b] : 0))];
  ok(`A ${nm}: ${any ? 'the playoff teams pick in the order they go out' : 'worst record first, as before'}`, J(o) === J(want), `${o} / ${want}`); if (any && !(M.type === 'regular' && M.field === 8 && J(want) === J(lo))) ok(`A ${nm}: and that isn't worst record first (the case can fail)`, saved.draftOrder || J(want) !== J(lo), J([want, lo]));
  if (nm === 'the season over') { const f = W.find(g => g.p === 1); ok('A the champion picks last, the team he beat next to last', o[11] === f.w && o[10] === f.l, J([o, f])); }
  if (nm === 'Week 16, by Max PF') { const t = await text(S, 'draftOrderSub'); ok('A the note says how the playoff teams pick', /playoff teams pick after them in the order they go out, the champion last/.test(t) && /games already played are counted/.test(t), t); }
  ok(`A ${nm}: no page errors`, !S.errs.length, S.errs.join(' | ')); await S.ctx.close();
}
{ // League C's kind: divisions, an 8-team bracket and a Toilet Bowl for 1.01 to 1.04
  const M = { ...WED16, field: 8, consol: true }, rules = `(LEAGUE_RULES[activeLeague.id] = DIV_BRACKET_RULES, syncLiveSleeperAndFC(true), true)`;
  const S = await open(M, { edit: B => B.R.forEach(r => { r.settings.division = [1, 5].includes(B.order.indexOf(r.roster_id)) ? 1 : (B.order.indexOf(r.roster_id) % 4) + 1; }) }), { B } = S, LB = B.body[`/league/${B.L}/losers_bracket`], r1 = LB.filter(g => g.r === 1); await S.ev(rules); await sleep(2500);
  const o = await orderOf(S), won = r1.map(g => g.w), lost = r1.map(g => g.l); ok('A Toilet Bowl: the two who won are in the final for 1.01 and 1.02, the two who lost play for 1.03 and 1.04', won.every(t => o.indexOf(t) < 2) && lost.every(t => [2, 3].includes(o.indexOf(t))), J([o, won, lost]));
  const t = await text(S, 'draftOrderStrip'), po = await text(S, 'playoffCard'); ok('A Toilet Bowl: the card beside it names the same two', won.every(x => po.slice(po.indexOf('1.01')).includes(`Team ${x} `)) || won.every(x => new RegExp(`Team ${x}\\b`).test(po.slice(po.indexOf('1.01')))), po.slice(-300) + t.slice(0, 40)); await S.ctx.close();
}
{ const S = await open(WED16, { dead: u => /winners_bracket/.test(u) }), o = await orderOf(S); ok('A a bracket that didn\'t come: worst record first, and the page says what\'s missing', J(o) === J(worst(S.B.R)) && /Sleeper didn't answer \(playoff bracket\)/.test(await S.page.evaluate(() => document.body.textContent)), J([o, worst(S.B.R)])); ok('A and no page errors', !S.errs.length, S.errs.join(' | ')); await S.ctx.close(); }

// ================================================================ B, C. roster spots and the roster count
const KTC = new Set(JSON.parse(fs.readFileSync(`${ROOT}/ktc.json`, 'utf8')).players.map(p => String(p.sleeperId)));
{ const cast = {}, S = await open({ now: '2026-12-01T18:00Z', week: 13, type: 'regular' }, { edit: B => {
  // you: a man on IR, one on the taxi squad, a quarterback nobody has a value for, two kickers and two defenses for one starting slot each; team 2: nothing odd, and full
  const used = new Set(B.R.flatMap(r => r.players)), fc = new Set(JSON.parse(fs.readFileSync(`${ROOT}/data/fc/fc-sf-ppr1-none.json`, 'utf8')).players.map(p => String(p[0]))), of = (pos, n) => Object.keys(B.names).filter(id => B.names[id][1] === pos && B.names[id][2] && !used.has(id) && !KTC.has(id) && !fc.has(id)).slice(0, n);
  const [qb] = of('QB', 1), ks = of('K', 3), ds = ['PHI', 'DAL', 'KC'], me = B.R[0], two = B.R[1]; Object.assign(cast, { qb, ks, ds, ir: me.players[10], tx: me.players[11] });
  me.players = [...me.players, qb, ks[0], ks[1], ds[0], ds[1]]; me.reserve = [cast.ir]; me.taxi = [cast.tx]; two.players = [...two.players, ks[2], ds[2]];
  B.lg.roster_positions = ['K', 'DEF', ...B.lg.roster_positions.filter(x => x !== 'BN'), ...Array(16).fill('BN')]; B.lg.settings.taxi_slots = 2; } }), { B, get, ev, page } = S, cap = B.lg.roster_positions.filter(x => x !== 'IR').length;
  const nm = id => B.names[id][0], full = `(activeLeague.rosterCap = ${B.R[0].players.length - 2}, true)`; await ev(full);   // your roster is exactly full
  // a trade between you and team 2, sent and got by Sleeper id: your side of the card, all but the wording worked out below
  const card = (send, recv) => get(`(() => { const id = s => (s === 'pick' ? T.team2.pk[0][0] : SLEEPER_TO_PID.get(s)); st.tA = ME; st.tB = 'team2'; st.A = ${J(send)}.map(s => ({ id: id(s) })); st.B = ${J(recv)}.map(s => ({ id: id(s) })); const e = evalTrade(st.A, st.B), t = renderTradeTake('a', 'b', e.gradeA ?? e.effA, e.gradeB ?? e.effB, true).take.A; return { cut: t.raw.cut, fa: t.raw.fa, why: t.why.map(x => x[1]) }; })()`);
  const mine = B.R[0].players, his = B.R[1].players, act = mine[14], low = await get(`(() => { const t = T[ME]; return benchCutOrder(ME, t.ids, archMode(teamArchetype(ME).archetype)).map(i => V[i]); })()`);
  let c = await card([act], [his[14]]); ok('B one for one, both active: no cut and no spot', c.cut === undefined && c.fa === undefined, J(c));
  c = await card([cast.ir], ['pick']); ok('B a man sent from IR opens no active spot', c.fa === undefined && !c.why.some(x => /Opens/.test(x)), J(c)); c = await card([cast.tx], ['pick']); ok('B nor does one from the taxi squad', c.fa === undefined && !c.why.some(x => /Opens/.test(x)), J(c)); c = await card([act], ['pick']); ok('B one from the bench does (the case can fail)', c.fa > 0, J(c));
  c = await card([cast.ir], [his[14]]); ok('B one for one, yours from IR: somebody has to go, and the first to go has no trade value', c.cut === 0, J(c)); c = await card([act], [his[14], his[15]]); ok('B two for one: the same', c.cut === 0, J(c));
  c = await card([cast.ir], [his[13], his[14], his[15]]); ok('B three in for one from IR: the quarterback nobody values, the second kicker and the second defense', c.cut === 0 && await get(`freeCuts(ME).map(x => x.n)`).then(x => J(x) === J([nm(cast.qb), 'a spare kicker', 'a spare defense'])).catch(() => false), J([c, await get('typeof freeCuts')]));
  c = await card([cast.ir, cast.tx], [his[12], his[13], his[14], his[15]]); ok('B a fourth is the least valuable man on the bench, and he alone costs anything', c.cut === low[0] && low[0] > 0, J([c, low.slice(0, 3)]));
  c = c.why.find(x => /Has to cut/.test(x)) || (await card([cast.ir, cast.tx], [his[20], his[21], his[22], his[23]])).why.find(x => /Has to cut/.test(x)); ok('B the line names all four', !!c && c.startsWith(`Has to cut ${nm(cast.qb)}, a spare kicker, a spare defense, `), c);
  await ev(`(switchTab('scout'), true)`); await sleep(900); await ev(`(renderWaiverDrop('balanced'), true)`); const d = await text(S, 'waiverDrop'); ok('B Scout\'s likely drop is the same man', d.includes(`Likely drop (Retool): ${nm(cast.qb)} (QB), who has no trade value`), d);
  await ev(`(switchTab('league'), st.open = ME, renderLeague(), true)`); await sleep(600); const t = await page.evaluate(() => { const e = [...document.querySelectorAll('#leaguePane, main')].find(x => /Roster \(\d+\)/.test(x.textContent)); return e ? e.textContent.replace(/\s+/g, ' ') : ''; }), n = Number((t.match(/Roster \((\d+)\)/) || [])[1]);
  ok('C the roster count is Sleeper\'s, IR and taxi included', n === mine.length, `${n} / ${mine.length}`); ok('C the ones with no trade value are named under the rest', [nm(cast.qb), nm(cast.ks[0]), nm(cast.ks[1])].every(x => new RegExp(`No trade value:[^.]*${x}`).test(t.replace(/([A-Z])\. /g, '$1 ')) || t.slice(t.indexOf('No trade value:')).includes(x)), t.slice(t.indexOf('No trade value:') - 20, t.indexOf('No trade value:') + 200));
  const hd = await text(S, 'headerSubtitle'); ok('F the header counts the kicker and the defense among the starters', / · Start 9 \+ K \+ D\/ST$/.test(hd), hd);
  if (process.env.SHOT) await page.screenshot({ path: `${process.env.SHOT}/roster.png`, fullPage: false }); ok('B, C no page errors', !S.errs.length, S.errs.join(' | ')); await S.ctx.close();
  ok('B the made-up roster is what it says (one IR, one taxi, five with no value)', cap === 27 && mine.length === 29, J([cap, mine.length]));
}
{ // the names file late: the cards drawn without it are drawn again
  let hold = true; const S = await open({ now: '2026-12-01T18:00Z', week: 13, type: 'regular' }, { edit: B => { const id = Object.keys(B.names).find(x => B.names[x][1] === 'QB' && B.names[x][2] && !KTC.has(x)); B.late = id; B.R[0].players = [...B.R[0].players, id]; } }); const r = await S.get(`[SL_WHO instanceof Map, freeCuts(ME).map(x => x.sid)]`).catch(() => null); ok('B the names are on the page from the start, whichever tab opens first', J(r) === J([true, [S.B.late]]), J(r)); hold = false; await S.ctx.close();
}

// ================================================================ D, E, F
{ const S = await open({ now: '2026-12-01T18:00Z', week: 13, type: 'regular' }, { edit: B => {   // a trade for a pick long used: it can't be graded
  const T = B.body[`/league/${B.L}/transactions/1`], now = Date.parse('2026-12-01T18:00Z'); T.forEach((t, i) => { t.created = t.status_updated = now - (i + 1) * 5 * 864e5; }); const a = B.R[0].players, b = B.R[1].players;
  T.push({ type: 'trade', status: 'complete', transaction_id: 'used', roster_ids: [1, 2], adds: { [b[20]]: 1 }, drops: { [b[20]]: 2 }, draft_picks: [{ season: '2025', round: 2, roster_id: 1, previous_owner_id: 1, owner_id: 2 }], waiver_budget: [], created: now - 9 * 864e5, status_updated: now - 9 * 864e5 }); void a; } }), { page, get, ev, B } = S;
  await ev(`(switchTab('league'), renderTradeHistory(), true)`); await sleep(500); const tr = B.body[`/league/${B.L}/transactions/1`], made = t => tr.filter(x => x.roster_ids.includes(t)).length, rows = await page.evaluate(() => [...document.querySelectorAll('#tradeHistoryBox tbody tr')].map(r => [r.dataset.thfilter, r.children[1].textContent.trim()])), head = await page.evaluate(() => (document.querySelector('#tradeHistoryBox thead') || {}).textContent || '');
  ok('D each manager: how many of his trades are graded, of how many he made', rows.length >= 10 && rows.every(([k, x]) => { const t = Number(k.replace(/\D/g, '')), m = made(t); return x === `${m - (t <= 2 ? 1 : 0)} of ${m}`; }) && /Trades graded/i.test(head), J([rows, head])); const box = await text(S, 'tradeHistoryBox'); ok('D and the count under the table', box.includes(`${tr.length} trades, ${tr.length - 1} graded`), (box.match(/\d+ trades[^:]*/) || [''])[0]);
  // E: every step of the sweep, at the strength it says, from the page's own KTC and FantasyCalc grades of the same trades
  const E = await get(`(() => { const g = TRADE_HISTORY.map(gradeTrade).filter(x => !x.incomplete && x.sides.length === 2 && x.sides[0].got.length !== x.sides[1].got.length), med = a => { a.sort((x, y) => x - y); const m = a.length >> 1; return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2; }, bl = srcAdj('blend'), step = Math.round(bl * 20) / 20;
    const was = AUTO_FIT; st.src = 'blend'; st.adjAuto = true; const by = k => med(g.map(t => { const a = t.sides[0].got.map(x => x.id), b = t.sides[1].got.map(x => x.id), K = evalIds(a, b, 'ktc', k), F = evalIds(a, b, 'fc', k); return blendOnRows(mixEvals(K, F), a, b).gapPct; }));
    const cal = calibrateAdj(TRADE_HISTORY.map(gradeTrade)); let best = null; for (let k = 0; k <= 1.5001; k += 0.05) { const m = by(k); if (!best || m < best[1] - 1e-9) best = [Math.round(k * 100) / 100, m]; } const a0 = g[0].sides[0].got.map(x => x.id), b0 = g[0].sides[1].got.map(x => x.id); void was;
    return { n: g.length, best, got: [cal.best, cal.bestMed], bB: cal.bestB, sw: evalIds(a0, b0, 'blend', bl, true).gapPct, hand: blendOnRows(mixEvals(evalIds(a0, b0, 'ktc', bl), evalIds(a0, b0, 'fc', bl)), a0, b0).gapPct, auto: evalIds(a0, b0, 'blend', bl).gapPct, step }; })()`);
  ok('E the step equal to Blend\'s Auto value is graded at that value, not at the two sources\' own', Math.abs(E.sw - E.hand) < 1e-9 && Math.abs(E.auto - E.hand) > 1e-6, J(E)); ok('E the best fit is the best step', E.got[0] === E.best[0] && Math.abs(E.got[1] - E.best[1]) < 1e-9 && E.bB === E.best[0] && E.n >= 3, J(E));
  // the same first-round slot twice would even this deal out best, and there's only one of it
  const ch = await get(`(() => { const all = P.filter(p => p && p.pick && !p.alt && V[p.id] > 0), who = P.filter(p => p && !p.pick && V[p.id] > 4000); let hit = null; for (let sl = 1; sl <= 12 && !hit; sl++) { const pk = PICK_LOOKUP['2027_1_' + sl]; for (const w of who) { const g = evalIds([pk, pk], [w.id]).gapPct; if (g < 5 && evalIds([pk], [w.id]).gapPct > 6 && all.every(x => x.id === pk || evalIds([pk, x.id], [w.id]).gapPct > g)) { hit = { pk, w: w.id, g }; break; } } }
    if (!hit) return null; st.tA = st.tB = ''; st.A = [{ id: hit.pk }]; st.B = [{ id: hit.w }]; switchTab('calc'); renderCalc(); return { ...hit, chips: [...document.querySelectorAll('#balanceChips button')].map(b => Number(b.dataset.id)) }; })()`);
  ok('F a slot already in the deal isn\'t offered again', ch && ch.chips.length > 0 && !ch.chips.includes(ch.pk), J(ch));
  { // the stats file has a row only for a week with an offensive snap or a stat: the card's count, from that file
    const st26 = B.files['data/stats/2026.json'](JSON.parse(fs.readFileSync(path.join(ROOT, 'data/stats/2026.json'), 'utf8'))), wks = {}, cand = []; Object.values(st26.players).forEach(p => p.rows.forEach(r => (wks[r[1]] = wks[r[1]] || new Set()).add(r[0])));
    const by = JSON.parse(await ev(`JSON.stringify(Object.fromEntries(P.filter(p => p && !p.pick && p.sleeperId && OWN[p.id] && OWN[p.id] !== ME && V[p.id] >= 1500 && !(DEPTH && DEPTH.out && DEPTH.out[p.sleeperId])).map(p => [p.name, [p.id, OWN[p.id], p.pos]])))`));
    Object.values(st26.players).forEach(p => { const w = p.rows.map(r => r[0]), tm = p.rows.length && p.rows[0][1], T1 = tm && [...wks[tm]].sort((a, b) => a - b); if (!T1 || !by[p.n] || p.rows.some(r => r[1] !== tm)) return; const miss = T1.length - w.length; if (miss >= 2 && T1.filter(x => x > Math.max(...w)).length < 2) cand.push([p.n, by[p.n][0], by[p.n][1], miss, tm === 'LA' ? 'LAR' : tm, T1.length]); });
    const [nm, id, own, miss, tm, n] = cand[0] || []; await ev(`(st.tA = ME, st.tB = ${J(own)}, st.A = [{ id: T[ME].ids[5] }], st.B = [{ id: ${id} }], switchTab('calc'), renderCalc(), true)`); for (let i = 0; i < 20 && !(await ev('!!TAKE_CTX.by')); i++) await sleep(300); await ev('(renderCalc(), true)'); const t = await text(S, 'tradeTake');
    ok('F a week without an offensive snap is called that, and counted right', cand.length > 5 && t.includes(`no offensive snaps in ${miss} of ${tm}'s ${n} games`), J([cand.length, nm, miss, tm, n, (t.match(/Worth knowing.{0,300}/) || [''])[0]])); }
  ok('F the sell card says its points are full PPR', /Every PPG here is full PPR/.test(await ev(`(renderSellCard(), document.getElementById('sellCard').textContent)`))); ok('D to F: no page errors', !S.errs.length, S.errs.join(' | ')); await S.ctx.close();
}
await browser.close(); srv.close(); console.log(`\ncheck_order_cuts: ${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
