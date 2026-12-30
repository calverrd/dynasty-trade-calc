// Self-test of My Team → My Players (every saved league at once). Headless Chromium, five made-up leagues, no network. Every number on the page is worked
// out again here from ktc.json and the made-up rosters, and the odd cases are put in on purpose (CLAUDE.md rule 4):
//   1. superflex, 1QB + TE premium: your total, rank and record in each league, at that league's own price; a username in the wrong case; a co-owner
//   2. on more than one team, value by player and by NFL team, free in another league, hurt (worst first) and the open IR slot
//   3. a league with no username, one you're not in, and one Sleeper won't send: each says so, the others still show; Try again brings it in
//   4. an older answer that lands late doesn't replace a newer one; a league that stops answering keeps its last copy and says so
//   5. one league only; no league; an undrafted team; prices that didn't load; injuries that didn't load
//   6. league names with markup in them; a tap on a league opens it, a tap on a player opens his card; the league list changing while the tab is open
//   7. phones (390): nothing scrolls sideways, the menu, sheet and search all reach it; #mine opens it directly
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [TW_CSS=<compiled css>] [SHOTS=<folder>] node tests/site/check_mine.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8831), HOOK_AT = '    function all() {';
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const KTC = JSON.parse(fs.readFileSync(`${ROOT}/ktc.json`, 'utf8')).players.filter(p => ['QB', 'RB', 'WR', 'TE'].includes(p.position) && p.sleeperId);
const NAMES = JSON.parse(fs.readFileSync(`${ROOT}/data/sleeper-names.json`, 'utf8')).p, by = new Map(KTC.map(p => [String(p.sleeperId), p]));

// ---------------------------------------------------------------- five made-up leagues
const id = n => `90000000000000000${n}`, [A, B, C, D, E] = [1, 2, 3, 4, 5].map(id), { body } = buildLeague(ROOT);
const league = (lid, { n, sf, tep, order, users, name }) => {   // a second shape: its own draft order, `n` teams of 20
  const pool = KTC.slice().sort((a, b) => order(b) - order(a)), T = Array.from({ length: n }, () => []);
  pool.slice(0, n * 20).forEach((p, i) => { const rd = Math.floor(i / n), k = i % n; T[rd % 2 ? n - 1 - k : k].push(String(p.sleeperId)); });
  const rosterPositions = ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', ...(sf ? ['SUPER_FLEX'] : []), ...Array(13).fill('BN')];
  body[`/league/${lid}`] = { ...structuredClone(body[`/league/${A}`]), league_id: lid, name, total_rosters: n, roster_positions: rosterPositions };
  body[`/league/${lid}`].scoring_settings.bonus_rec_te = tep || 0; body[`/league/${lid}`].settings.reserve_slots = 2;
  body[`/league/${lid}/users`] = T.map((_, i) => ({ user_id: `${lid}u${i}`, display_name: users(i), metadata: {} }));
  body[`/league/${lid}/rosters`] = T.map((pl, i) => ({ roster_id: i + 1, owner_id: `${lid}u${i}`, players: pl, reserve: [], taxi: [], starters: pl.slice(0, 8), settings: { wins: 13 - i, losses: i, ties: 0, fpts: 1500 - i } }));
  body[`/league/${lid}/traded_picks`] = []; for (let w = 1; w <= 18; w++) body[`/league/${lid}/matchups/${w}`] = [];
};
league(B, { n: 10, sf: false, tep: 0.5, order: p => p.oneQBValues?.value || 0, users: i => `Boss${i}`, name: 'Ten <b>teams</b> & "friends" with a very long name' });
league(C, { n: 8, sf: true, tep: 0, order: p => p.superflexValues?.value || 0, users: i => `Third${i}`, name: 'Third' });
league(D, { n: 8, sf: true, tep: 0, order: p => p.superflexValues?.value || 0, users: i => `Fourth${i}`, name: 'Fourth' });
league(E, { n: 12, sf: true, tep: 0, order: p => (p.superflexValues?.value || 0) * (p.position === 'WR' ? 1.2 : 1), users: i => `Fifth${i}`, name: 'Fifth' });
const ra = body[`/league/${A}/rosters`], rb = body[`/league/${B}/rosters`], mineA = ra[0].players, co = rb[4];
body[`/league/${B}`].settings.reserve_allow_out = 1;   // B lets an Out player sit in an IR slot; A doesn't say, so it doesn't
co.co_owners = ['coo']; body[`/league/${B}/users`].push({ user_id: 'coo', display_name: 'CoBoss', metadata: {} });
// three of A's best are free agents in B (their B team dropped them)
const DROPPED = mineA.filter(s => rb.some(r => r !== co && r.players.includes(s))).slice(0, 3); rb.forEach(r => { r.players = r.players.filter(s => !DROPPED.includes(s)); });
// (Dec 24) two players on both my teams whatever the day's prices: that day the two drafts left none. Two of A's that other B teams hold come over for two of mine there
{ const far = mineA.slice(7).filter(s => !co.players.includes(s) && rb.some(r => r !== co && r.players.includes(s))).slice(0, 2), give = co.players.filter(s => !mineA.includes(s)).slice(-far.length - 3, -3);
  if (far.length < 2) throw new Error('no two players to share'); far.forEach((s, i) => { const r = rb.find(x => x.players.includes(s)); r.players[r.players.indexOf(s)] = give[i]; co.players[co.players.indexOf(give[i])] = s; }); }
// (Dec 24) on both teams the two least valuable are the ones in an IR slot and on the taxi squad, so "your lowest there" has to look past them
const [TAXI, STASH] = mineA.slice(-2); mineA.push('KICKER1', 'DEN'); ra[0].reserve = [STASH]; ra[0].taxi = [TAXI];
{ const w = s => ((by.get(s).oneQBValues || {}).tep || {}).value || 0, L = co.players.slice().sort((a, b) => w(a) - w(b)); co.reserve = [L[0]]; co.taxi = [L[1]]; }
// hurt: one of A's in his IR slot, one of A's on IR with a slot open, one of B's out, one of B's doubtful; a healthy team-mate's tag is Questionable
const HURT = { [STASH]: 'IR', [mineA[6]]: 'IR', [co.players[5]]: 'Out', [co.players[9]]: 'Doubtful', [co.players[12]]: 'Questionable' };
const DEPTH = JSON.parse(fs.readFileSync(`${ROOT}/depth.json`, 'utf8')); DEPTH.updatedAt = new Date().toISOString(); DEPTH.inj = {}; DEPTH.out = {};
Object.values(DEPTH.teams).forEach(l => l.forEach(z => { z.inj = ''; })); Object.entries(HURT).forEach(([s, t]) => { DEPTH.inj[s] = [t, 'Knee']; });

// ---------------------------------------------------------------- the page
const BLOCK = { ktc: false, depth: false, late: false };   // late: the depth-chart file takes 4 seconds
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if ((BLOCK.ktc && /^\/ktc(-history)?\.json$/.test(u)) || (BLOCK.depth && u === '/depth.json')) { r.writeHead(500); r.end(); return; }
  if (u === '/depth.json') { r.writeHead(200, { 'content-type': 'application/json' }); r.end(JSON.stringify(DEPTH)); return; }
  if (u === '/data/depth-chart.json') { const d = JSON.parse(fs.readFileSync(f, 'utf8')); Object.values(d.teams).forEach(l => l.forEach(z => { z[4] = z[0] === mineA[0] ? 'Questionable' : ''; })); if (!Object.values(d.teams).some(l => l.some(z => z[0] === mineA[0]))) d.teams.CIN.push([mineA[0], 'My best', 'WR', 9, 'Questionable', '']); setTimeout(() => { r.writeHead(200, { 'content-type': 'application/json' }); r.end(JSON.stringify(d)); }, BLOCK.late ? 4000 : 0); return; }   // Questionable is only in this file
  if (u === '/ktc.json') { const k = JSON.parse(fs.readFileSync(f, 'utf8')); k.players.find(p => String(p.sleeperId) === mineA[0]).team = 'ZZZ'; r.writeHead(200, { 'content-type': 'application/json' }); r.end(JSON.stringify(k)); return; }   // KTC still has my best player on another team: Sleeper's list knows better
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const cfg = (lid, name, me, o = {}) => ({ id: lid, name, numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me, qbValMode: 'auto', playoffTeams: 6, playoffWeekStart: 15, irSlots: 2, ...o });
const LA = cfg(A, 'Test League', 'team1'), LB = cfg(B, 'Ten <b>teams</b> & "friends" with a very long name', 'coboss', { numTeams: 10, isSf: false, tep: 0.5, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX'], irSlots: undefined }), LC = cfg(C, 'Third', '', { numTeams: 8 }), LD = cfg(D, 'Fourth', 'nobody<i>', { numTeams: 8 }), LE = cfg(E, 'Fifth', 'Fifth2');
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0; const ok = (m, c, x) => { c ? pass++ : fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 500) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms)), DOWN = new Set(), SLOW = new Map(), CALLS = [];

async function open(saved, { width = 1280, hash = 'mine', active = saved[0] && saved[0].id } = {}) {
  const ctx = await browser.newContext({ viewport: { width, height: 900 }, hasTouch: width < 500, isMobile: width < 500 }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg, sv]) => { try { if (!sessionStorage.getItem('__seeded')) { if (lg) localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', sv); sessionStorage.setItem('__seeded', '1'); } } catch (e) { /* */ } }, [active, JSON.stringify(saved)]);
  await page.route(/^https?:\/\/(?!localhost)/, async route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) {
      const p = u.pathname.replace('/v1', ''), lid = (p.match(/^\/league\/(\d+)/) || [])[1]; CALLS.push(p); let b = body[p];
      if (SLOW.has(p)) { const [ms, was] = SLOW.get(p); SLOW.delete(p); b = was; await sleep(ms); }
      if (DOWN.has(lid)) return route.fulfill({ status: 503, body: 'x' });
      return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' });
    }
    return /fantasycalc|sleeper\.com/.test(u.host) ? route.fulfill({ status: 500, body: 'x' }) : route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/index.html#${hash}`);
  if (process.env.OFFLINE === '1' && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s), J = async s => JSON.parse(await ev(`JSON.stringify(${s})`)), txt = async s => (await page.locator(s).first().innerText().catch(() => '')).replace(/\s+/g, ' ').trim();
  const until = async (e, ms = 30000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await ev(e)) return true; } catch (x) { /* */ } await sleep(200); } return false; };
  return { ctx, page, errs, ev, J, txt, until };
}
const READY = `st.tab === 'mine' && !!LIVE_KTC_ARRAY && !!MYP.rows && MYP.busy === '' && TEAMS_LID && !!DEPTH && !!SL_TEAM`;
const shot = async (page, n) => { if (process.env.SHOTS) await page.screenshot({ path: `${process.env.SHOTS}/${n}.png`, fullPage: true }); };

// ---------------------------------------------------------------- worked out here
const price = { [A]: p => p.superflexValues?.value || 0, [B]: p => (p.position === 'TE' ? p.oneQBValues?.tep?.value : p.oneQBValues?.value) || 0 };
const val = (lid, s) => (by.has(s) ? price[lid](by.get(s)) : 0), sum = (lid, r) => r.players.reduce((a, s) => a + val(lid, s), 0), rank = (lid, me) => 1 + body[`/league/${lid}/rosters`].filter(r => sum(lid, r) > sum(lid, me)).length;
const hurtOn = r => r.players.filter(s => HURT[s] && HURT[s] !== 'Questionable').length, own = new Map(); [[A, ra[0]], [B, co]].forEach(([lid, r]) => r.players.forEach(s => { if (val(lid, s) > 0) { const o = own.get(s) || []; o.push([lid, val(lid, s)]); own.set(s, o); } }));
const tot = [...own.values()].flat().reduce((a, x) => a + x[1], 0), v = s => own.get(s).reduce((a, x) => a + x[1], 0), nm = s => by.get(s).playerName, pct = x => { const q = x / tot; return q >= 0.005 ? `${Math.round(100 * q)}%` : '<1%'; };

// ================================================================ 1-3, 6: four leagues on a computer
{
  DOWN.add(E); const { ctx, page, errs, ev, J, txt, until } = await open([LA, LB, LC, LD, LE]);
  ok('the tab opens by its own link and loads every league', await until(READY)); await sleep(600); await shot(page, 'mine_1280');
  ok('no price from a fallback: both formats are in ktc.json for everyone I own', mineA.concat(co.players).filter(s => by.has(s)).every(s => by.get(s).superflexValues?.value > 0 && by.get(s).oneQBValues?.value > 0));
  const cards = await page.locator('[data-mypsec="top"] .grid > *').allInnerTexts(), t = cards.map(x => x.replace(/\s+/g, ' ').trim());
  const sa = ra[0].settings, inA = mineA.filter(s => by.has(s)).length, inB = co.players.filter(s => by.has(s)).length;
  ok(`superflex league: #${rank(A, ra[0])} of 12 at superflex prices, with my record, ${inA} players and ${hurtOn(ra[0])} hurt`, t[0] === `Test League #${rank(A, ra[0])} of 12 in player value · ${sa.wins}–${sa.losses} ${inA} players · ${hurtOn(ra[0])} hurt Open ›`, t[0]);
  ok(`1QB league with a TE premium, as a co-owner: #${rank(B, co)} of 10 at its own prices`, t[1] === `Ten <b>teams</b> & "friends" with a very long name #${rank(B, co)} of 10 in player value · 9–4 ${inB} players · ${hurtOn(co)} hurt Open ›`, t[1]);
  ok('the two formats price a quarterback and a tight end differently, and each league gets its own', (() => { const q = KTC.find(p => p.position === 'QB' && p.superflexValues.value > 5000); return q.superflexValues.value !== q.oneQBValues.value; })() && await ev(`(() => { const D = mypData(), a = D.L[0], b = D.L[1], q = LIVE_KTC_ARRAY.find(p => p.position === 'TE' && p.oneQBValues.value > 2000); return a.val(q.sleeperId) === q.superflexValues.value && b.val(q.sleeperId) === q.oneQBValues.tep.value && b.val(q.sleeperId) > q.oneQBValues.value; })()`));
  ok('no username saved: it says so and offers to add one', /No username saved, so I can't tell which team is yours\. Add it/.test(t[2]), t[2]);
  ok("a username that isn't in the league: it says which", /“nobody<i>” isn't a team here\. Change it/.test(t[3]), t[3]);
  ok("a league Sleeper won't send: it says so, and the others still show", /Sleeper didn't answer\. Try again/.test(t[4]), t[4]);
  ok('markup in a league name stays text', await page.locator('#mypRoot b', { hasText: 'teams' }).count() === 0 && await page.locator('#mypRoot i').count() === 0);

  // more than one team
  const twice = [...own.keys()].filter(s => own.get(s).length > 1).sort((a, b) => v(b) - v(a)); const names = async sec => page.locator(`[data-mypsec="${sec}"] li`).evaluateAll(a => a.map(x => { const n = x.querySelector('.font-semibold'); return n ? n.textContent.trim() : ''; }));
  ok(`on more than one team: ${twice.length}, most valuable first`, twice.length > 1 && (await txt('[data-mypsec="twice"] h3')) === `On more than one of your teams (${twice.length})` && JSON.stringify((await names('twice')).slice(0, 10)) === JSON.stringify(twice.slice(0, 10).map(nm)), await names('twice'));
  const r0 = await txt('[data-mypsec="twice"] li'); ok(`his share is of all my value (${pct(v(twice[0]))}), and both leagues are named`, r0.includes(`2 of 2 ${pct(v(twice[0]))} of your value`) && r0.includes('Test League') && r0.includes('Ten <b>teams</b>'), r0);

  // where the value sits
  const big = [...own.keys()].sort((a, b) => v(b) - v(a) || nm(a).localeCompare(nm(b))).slice(0, 8), cols = page.locator('[data-mypsec="value"] ul'), P1 = await cols.nth(0).locator('li').allInnerTexts(), T1 = (await cols.nth(1).locator('li').allInnerTexts()).map(x => x.replace(/\s+/g, ' ').trim());
  ok('by player: the eight with the most value, with their share', P1.length === 8 && P1.every((x, i) => x.includes(nm(big[i])) && x.replace(/\s+/g, ' ').includes(pct(v(big[i])))), P1);
  const tm = {}; own.forEach((_, s) => { const k = (NAMES[s] || [])[2] || 'FA'; if (k !== 'FA') { (tm[k] = tm[k] || { v: 0, p: [] }).v += v(s); tm[k].p.push(s); } }); const best = Object.entries(tm).sort((a, b) => b[1].v - a[1].v).slice(0, 6);
  ok('by NFL team: the six with the most of it, by Sleeper\'s current teams, stars first', T1.length === 6 && best.every(([k, x], i) => T1[i].startsWith(`${k} ${pct(x.v)}`) && T1[i].includes(nm(x.p.sort((a, b) => v(b) - v(a))[0]))), [T1, best.map(b => [b[0], pct(b[1].v)])]);

  // free elsewhere
  const low = (lid, r) => Math.min(...r.players.filter(s => by.has(s) && !(r.reserve || []).includes(s) && !(r.taxi || []).includes(s)).map(s => val(lid, s))), has = lid => new Set(body[`/league/${lid}/rosters`].flatMap(r => r.players));
  const free = []; [[A, ra[0]], [B, co]].forEach(([lid, r]) => own.forEach((_, s) => { if (!has(lid).has(s) && val(lid, s) > low(lid, r)) free.push([s, lid, val(lid, s)]); })); free.sort((a, b) => b[2] - a[2]); const lowNm = (lid, r) => nm(r.players.filter(s => by.has(s) && !(r.reserve || []).includes(s) && !(r.taxi || []).includes(s) && val(lid, s) === low(lid, r))[0]);
  const F = (await page.locator('[data-mypsec="free"] li').allInnerTexts()).map(x => x.replace(/\s+/g, ' ').trim());
  ok(`yours in one league, free in another: ${free.length}, most valuable there first, above my lowest`, (await txt('[data-mypsec="free"] h3')).endsWith(`(${free.length})`) && free.length >= 3 && F.length === Math.min(free.length, free.length <= 12 ? 12 : 10) && F.every((x, i) => x.includes(nm(free[i][0])) && x.includes(free[i][2].toLocaleString()) && x.includes(`your lowest there: ${lowNm(free[i][1], free[i][1] === A ? ra[0] : co)}, ${low(free[i][1], free[i][1] === A ? ra[0] : co).toLocaleString()}`)), [F[0], free[0]]);
  ok('nobody listed as free is on a team there', free.every(([s, lid]) => !has(lid).has(s)) && F.length <= 12);

  ok('IR slots come from Sleeper, also for a league never opened in this browser', await ev(`mypData().L.map(x => x.irOpen).slice(0, 2).join() === '1,1'`), await ev(`mypData().L.map(x => x.irOpen).join()`));

  ok('a player who\'s only Questionable wears the tag without Scout being opened first, and isn\'t on the hurt list', /Questionable/.test((await page.locator('[data-mypsec="value"] li').allInnerTexts()).find(x => x.includes(nm(mineA[0]))) || '') && !(await txt('[data-mypsec="hurt"]')).includes(nm(mineA[0])), nm(mineA[0]));
  // hurt
  const H = (await page.locator('[data-mypsec="hurt"] li').allInnerTexts()).map(x => x.replace(/\s+/g, ' ').trim()), want = [STASH, mineA[6]].sort((a, b) => v(b) - v(a)).concat([co.players[5], co.players[9]]);
  ok('hurt: reserve lists first, then out, then doubtful; Questionable stays off it', H.length === 4 && H.every((x, i) => x.includes(nm(want[i]))), H);
  ok('hurt: the share riding on each is the one it\'s sorted by', H.every((x, i) => x.endsWith(`${pct(v(want[i]))} of your value`)), H);
  const slotRow = H.find(x => x.includes(nm(STASH))), openRow = H.find(x => x.includes(nm(mineA[6]))); ok('the one in an IR slot says so; the one who isn\'t, with a slot open, says which league', slotRow.includes('IR slot') && !slotRow.includes('Open IR slot') && openRow.includes('Open IR slot in Test League'), H);
  { const o = H.find(x => x.includes(nm(co.players[5]))), d = H.find(x => x.includes(nm(co.players[9]))); ok('Out with a slot open: offered it where the league allows that; Doubtful isn\'t', /Open IR slot in Ten <b>teams/.test(o) && !/Open IR slot/.test(d), [o, d]); }
  { const r = await J(`[[[], 'IR'], [[], 'PUP'], [[], 'Out'], [['out'], 'Out'], [['out'], 'Doubtful'], [['doubtful'], 'Doubtful'], [['sus'], 'suspended'], [['out'], 'Sus'], [['out', 'doubtful', 'sus'], 'Questionable'], [['out'], '']].map(([a, i]) => (irTakes({ irAlso: a }, i) ? 1 : 0)).join('')`); ok('who may go in an IR slot: IR and PUP anywhere, the rest by the league\'s own setting', r === '1101011000', r); }
  ok('kickers and defenses count for nothing and are said to', (await txt('#mypRoot details summary')) === 'How this works' && (await page.locator('#mypRoot details p').textContent()).includes('2 of yours aren\'t on it'));

  { await ev(`switchTab('scout')`); await sleep(900); const w = await ev(`document.getElementById('waiverDrop').textContent`), [a, b] = [await ev(`irWho({ irAlso: ['out', 'sus'] })`), await ev(`irWho({})`)]; await ev(`switchTab('mine')`); await sleep(400);
    ok('Scout says who the open IR slot is for, by this league\'s setting', /open IR slot/.test(w) && w.includes('a player on IR or PUP, not one who\'s only Out: this league doesn\'t allow it') && !/if Sleeper allows/.test(w) && a === 'a player on IR or PUP, or Out or suspended: this league allows it' && b === 'a player on IR or PUP', [w, a, b]); }
  ok('one row a player, however many leagues he is free in, and everyone on it is free there', await page.locator('[data-mypsec="free"] li').count() === new Set(free.map(f => f[0])).size);

  // try again
  DOWN.delete(E); await page.locator('[data-mypsec="top"] button[data-myp="again"]').last().click(); ok('Try again brings the missing league in', await until(`mypData().ok.length === 3`)); await sleep(200);
  { const p2 = own.size && [...own.keys()].find(s => own.get(s).length === 1 && own.get(s)[0][0] === B && val(A, s) > low(A, ra[0]) && body[`/league/${E}/rosters`].some(r => r.players.includes(s))), kA = structuredClone(ra), kE = structuredClone(body[`/league/${E}/rosters`]);
    [ra, body[`/league/${E}/rosters`]].forEach(R => R.forEach(r => { r.players = r.players.filter(s => s !== p2); })); await ev(`(mypLoad(true), true)`); await until(`MYP.busy === ''`); await sleep(300);
    const x = (await page.locator('[data-mypsec="free"] li').allInnerTexts()).map(y => y.replace(/\s+/g, ' ')).filter(y => y.includes(nm(p2))); ok('a player free in two leagues: one row that names both', p2 && x.length === 1 && (x[0].match(/Free in/g) || []).length === 2, [p2 && nm(p2), x]);
    ra.forEach((r, i) => { r.players = kA[i].players; }); body[`/league/${E}/rosters`] = kE; await ev(`(mypLoad(true), true)`); await until(`MYP.busy === ''`); await sleep(200); }
  ok('three teams now: the counts say so', (await txt('[data-mypsec="twice"] li')).match(/[23] of 3/) !== null);
  DOWN.add(E); await ev(`(MYP.at = 0, mypRedraw(), true)`); await until(`MYP.busy === ''`); await sleep(300); const five = (await page.locator('[data-mypsec="top"] .grid > *').nth(4).innerText()).replace(/\s+/g, ' ');
  ok('a league that stops answering keeps its last copy and says so', /^Fifth #\d+ of 12/.test(five) && five.includes('an older copy'), five); DOWN.delete(E);
  await ev(`(MYP.at = Date.now() - 61e3, mypRedraw(), true)`); ok('and it is asked again after a minute, not ten', await until(`!MYP.rows.some(x => x.bad)`));
  const c0 = CALLS.length; await ev(`(mypRedraw(), true)`); await sleep(300); ok('a redraw soon after asks Sleeper for nothing', !CALLS.slice(c0).some(p => /rosters|users/.test(p)));

  // last season's copy of a league that's here too (added back to look at, or both years added by hand): his team counts once
  { const n0 = await ev(`mypData().L.length`), k = `savedLeagues.push({ ...savedLeagues.find(l => l.id === '${B}'), id: 'old1', name: 'Last year' })`, seen = async (x, y) => ev(`(() => { const keep = savedLeagues.slice(), now = savedLeagues.find(l => l.id === '${B}'), was = now.was, prev = now.prevId; ${k}; ${x}; const r = [mypLeagues().length, mypLeagues().some(l => l.id === 'old1')].join(); savedLeagues.length = 0; savedLeagues.push(...keep); now.was = was; now.prevId = prev; return r; })()`);
    ok('last season\'s copy of a league isn\'t counted beside it, known by "was" or by Sleeper\'s own link; another league is', await seen(`now.was = ['old1']`) === `${n0},false` && await seen(`now.prevId = 'old1'`) === `${n0},false` && await seen('') === `${n0 + 1},true`, [n0, await seen(`now.was = ['old1']`), await seen('')]); }

  // an old answer landing late
  const now = structuredClone(ra), gone = mineA[0]; SLOW.set(`/league/${A}/rosters`, [1500, structuredClone(ra)]); await ev(`(mypLoad(true), true)`); await sleep(150);
  now[0].players = now[0].players.filter(s => s !== gone); body[`/league/${A}/rosters`] = now; await ev(`(MYP.busy = '', mypLoad(true), true)`); await sleep(2200);
  ok('an older read that lands late doesn\'t replace the newer one', await ev(`!mypData().P.some(p => p.sid === ${JSON.stringify(gone)} && p.on.some(o => o.row.l.id === '${A}'))`)); body[`/league/${A}/rosters`] = ra;

  // taps
  const tap = page.locator('[data-mypsec="value"] button[data-player]').first(), who = (await tap.innerText()).trim(); await tap.click(); await sleep(500); ok('a tap on a player opens his card', await ev(`pmIsOpen() && (pmnEl() || document.getElementById('playerModal')).textContent.includes(${JSON.stringify(who)})`), who); await ev(`(closePm(), true)`);
  await ev(`(switchTab('mine'), true)`); await page.locator(`[data-mypsec="top"] button[data-v="${B}"]`).click();
  ok('a tap on a league opens it on the League tab', await until(`st.tab === 'league' && activeLeague.id === '${B}' && TEAMS_LID === '${B}'`));
  await ev(`(switchTab('mine'), savedLeagues.splice(savedLeagues.findIndex(l => l.id === '${E}'), 1), saveLeaguesToStorage(), true)`); await sleep(400);
  ok('a league taken off the list leaves the page at once', await page.locator('[data-mypsec="top"] .grid > *').count() === 4 && await ev(`!mypData().P.some(p => p.on.some(o => o.row.l.id === '${E}'))`));
  ok('no page errors', errs.length === 0, errs); await ctx.close();
}

// ================================================================ 5: the thin cases
for (const [what, saved, want] of [['one league', [LA], /Add another league to see who you own twice/], ['the same league saved twice', [LA, { ...LA }], /Add another league/]]) {
  const { ctx, page, errs, until, txt } = await open(saved); await until(READY); await sleep(400);
  ok(`${what}: value and injuries, and no "more than one" or "free in another"`, want.test(await txt('[data-mypsec="top"]')) && await page.locator('[data-mypsec="twice"], [data-mypsec="free"]').count() === 0 && await page.locator('[data-mypsec="value"], [data-mypsec="hurt"]').count() === 2 && errs.length === 0, [await txt('[data-mypsec="top"]'), errs]);
  if (what === 'one league') ok('with one league no row repeats its name', !(await txt('[data-mypsec="hurt"] ul')).includes('Test League'), await txt('[data-mypsec="hurt"] ul')); await ctx.close();
}
{
  const { ctx, errs, until, txt, page } = await open([LC, LD]); await until(`st.tab === 'mine' && !!MYP.rows && !!LIVE_KTC_ARRAY`); await sleep(500);
  ok('no team of mine anywhere: the two leagues say why, and nothing else is drawn', await page.locator('#mypRoot > section').count() === 1 && /No username saved/.test(await txt('#mypRoot')) && errs.length === 0, [await txt('#mypRoot'), errs]); await ctx.close();
}
{
  const was = ra[0].players; ra[0].players = []; const r2 = ra[0].reserve; ra[0].reserve = null; const { ctx, errs, until, txt } = await open([LA]); await until(READY); await sleep(400);
  ok('a team with nobody on it yet: it says so', /haven't drafted yet/.test(await txt('#mypRoot')) && errs.length === 0, [await txt('#mypRoot'), errs]); ra[0].players = was; ra[0].reserve = r2; await ctx.close();
}
{
  BLOCK.ktc = true; const { ctx, errs, until, txt } = await open([LA, LB]); await until(`MYP.ktc === 2 && !!MYP.rows`); await sleep(600); const x = await txt('#mypRoot');
  ok('prices that didn\'t load: it says so, with no numbers made up', /prices didn't load/.test(x) && !/#\d/.test(x) && errs.length === 0, [x, errs]); BLOCK.ktc = false; await ctx.close();
}
{
  { BLOCK.late = true; const z = await open([LA, LB]), tag = async () => /Questionable/.test((await z.page.locator('[data-mypsec="value"] li').allInnerTexts()).find(x => x.includes(nm(mineA[0]))) || ''); await z.until(`st.tab === 'mine' && !!LIVE_KTC_ARRAY && !!MYP.rows && MYP.busy === '' && TEAMS_LID`); const a = await tag(); await z.until('!!DC.data'); await sleep(500); const b = await tag(); ok('a tag that comes late is put on when it comes', !a && b, [a, b]); BLOCK.late = false; await z.ctx.close(); }
  BLOCK.depth = true; const { ctx, errs, until, txt } = await open([LA, LB]); await until(`st.tab === 'mine' && !!LIVE_KTC_ARRAY && !!MYP.rows && MYP.busy === '' && TEAMS_LID`); await sleep(800); const x = await txt('[data-mypsec="hurt"]');
  ok('an injury report that didn\'t load isn\'t "nobody hurt"', /injury report didn't load/.test(x) && !/healthy/.test(x) && errs.length === 0, [x, errs]); BLOCK.depth = false; await ctx.close();
}
{
  DOWN.add(A); DOWN.add(B); const { ctx, errs, until, txt, page } = await open([LA, LB]); await until(`st.tab === 'mine' && !!MYP.rows && !!LIVE_KTC_ARRAY`); await sleep(500);
  ok('Sleeper down for every league: each says so and nothing is invented', (await txt('#mypRoot')).match(/Sleeper didn't answer/g)?.length === 2 && await page.locator('#mypRoot > section').count() === 1 && errs.length === 0, [await txt('#mypRoot'), errs]); DOWN.clear(); await ctx.close();
}

{
  DOWN.add(A); const { ctx, errs, until, txt } = await open([LA, LB]); ok('the open league won\'t load (its sync stops before the prices): the other league still works', await until(`!!MYP.rows && MYP.busy === '' && !!LIVE_KTC_ARRAY && mypData().ok.length === 1`)); await sleep(400);
  const x = await txt('#mypRoot'); ok('and one team of two is shown without "more than one"', /Sleeper didn't answer/.test(x) && /of 10 in player value/.test(x) && !/On more than one/.test(x) && errs.length === 0, [x, errs]); DOWN.clear(); await ctx.close();
}

// ================================================================ 7: a phone, the menus and the search
{
  const { ctx, page, errs, ev, until, txt } = await open([LA, LB, LC, LD, LE], { width: 390, hash: 'league' }); await until(`TEAMS_LID`); await sleep(500);
  await page.locator('#nlBar [data-nlsheet="team"]').click(); await sleep(200); await page.locator('#nlSheet a[data-tab="mine"]').click(); ok('phone: the My Team sheet has My Players and opens it', await until(READY) && await ev(`location.hash === '#mine'`)); await sleep(500); await shot(page, 'mine_390');
  ok('phone: its link in the row of tabs is the active one', await ev(`!!document.querySelector('.nl-pill[data-tab="mine"].active')`));
  const wide = await page.evaluate(() => ({ w: document.documentElement.scrollWidth, v: innerWidth, out: [...document.querySelectorAll('#mypRoot *')].filter(x => x.getBoundingClientRect().right > innerWidth + 1).map(x => x.className).slice(0, 3) })); ok('phone: nothing runs off the side', wide.w <= wide.v && !wide.out.length, wide);
  const small = await page.locator('#mypRoot button').evaluateAll(a => a.map(x => [x.textContent.trim().slice(0, 20), Math.round(x.getBoundingClientRect().height)]).filter(x => x[1] < 44)); ok('phone: every button and name is big enough to tap', !small.length, small);
  ok('phone: the league cards are big enough to tap', (await page.locator('[data-myp="open"]').evaluateAll(a => Math.min(...a.map(x => x.getBoundingClientRect().height)))) >= 44); ok('no page errors on the phone', errs.length === 0, errs); await ctx.close();
}
{
  const { ctx, page, until, ev } = await open([LA, LB], { hash: 'calc' }); await until(`TEAMS_LID`); await sleep(400); const c = CALLS.filter(p => p.startsWith(`/league/${B}`)).length;
  ok('another tab never asks for the other leagues', c === CALLS.filter(p => p.startsWith(`/league/${B}`)).length && await ev(`MYP.rows === null`)); await page.locator('.nl-trig[data-nlgroup="team"]').click(); await page.locator('[data-nlmenu="team"] a[data-tab="mine"]').click(); ok('computer: the My Team menu opens it', await until(`st.tab === 'mine'`));
  await ev(`(switchTab('calc'), true)`); await page.keyboard.press('/'); await page.keyboard.type('my pl'); await sleep(200); await page.keyboard.press('Enter'); ok('search finds it by name', await until(`st.tab === 'mine'`, 4000)); await ctx.close();
}
console.log(`\n${pass} passed, ${fail} failed`); await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
