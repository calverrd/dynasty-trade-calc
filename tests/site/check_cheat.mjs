// Scout & Waivers -> Waivers -> Cheat sheet (Dec 22 2026, owner; from the redraft site). The made-up league (moments.mjs) with the page's clock set to moments of the
// real 2026 schedule, made-up injury tags put on real players, no network. What it checks:
//   A. the numbers, for every player and week: this week = Proj (projOf) for anyone with a game to come; a later week = data/ros.json's stat line scored here x the chance
//      of playing worked out here, 0 on a bye; K and D/ST = their own projection (projKRows, projDstRows, kProjector, dstProjector); rest of season = the sum; ranks in
//      order; the same in half PPR, a tight-end premium and 6-point passing touchdowns
//   B. the marks, against the rosters: yours, available, another team's; Hide others and a compared team change no rank; ten available players on every list; a league that
//      starts no K or D/ST leaves them out of All and marks nobody at those two; no league, no marks
//   C. injury tags: Out from last week's game keeps his projection on Tuesday and Wednesday (DNP) and counts from Wednesday night; on IR with a Sleeper projection he's
//      listed with the tag, without one he isn't; ruled out this week, the games he's expected to play fall in the weeks after; csAvail equals ros_model.py's tag_avail
//      (fixtures/ros_avail.json, written and checked by tests/proj/test_ros.py)
//   D. the clock: a game under way leaves the week, Sunday afternoon opens on next week with this one still on the menu, byes, a season that's over, next season's Week 1
//   E. missing files: the rest-of-season file, last year's file, the schedule, Sleeper's projections, the stats, the names: it says so, asks once, never sticks on Loading
//   F. the controls: focus stays on what was pressed, the choices are kept, a click inside Scout isn't a sub-tab click, opening a card, the free-agent list untouched
//   G. 1280, 800, 390 and 340 px: nothing scrolls sideways, 44 px targets on a phone, a phone's All shows the first ten and the five best available
// Planted faults (Dec 22, each run once on a changed copy): last week's tags read as this week's; byes ignored; a hidden row renumbering the list; the old Scout click rule.
// Usage: [OFFLINE=1 TW_CSS=<sheet>] node tests/site/check_cheat.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8817), V=1.
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment } from './moments.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8817), OFF = process.env.OFFLINE === '1', STYLED = !OFF || !!process.env.TW_CSS;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')), ROS = J('data/ros.json'), POS = ['QB', 'RB', 'WR', 'TE'], ALL6 = [...POS, 'K', 'DST'];
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 420) : ''}`); return c; };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});

// o: { width, tags: { sleeper id: tag }, noproj: [ids Sleeper has at 0], dead: url => bool, files, league: (league body) => void, sync, ros }
async function open(M, o = {}) {
  const B = buildMoment(ROOT, M), ctx = await browser.newContext({ viewport: { width: o.width || 1280, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = [], n = {}, dead = o.dead || (() => false), sync = o.sync !== false;
  if (o.league) o.league(B.body[`/league/${B.L}`], B);
  const files = { 'data/ros.json': b => ({ ...b, season: M.season || 2026, through: M.week - 1 }), ...(o.files || {}) };
  await page.clock.setFixedTime(new Date(M.now)); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 220)));
  await page.addInitScript(([lg, sync, saved]) => { try { if (saved) localStorage.setItem('dtc_cheat', saved);
    if (sync) { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }])); } } catch (e) { /* */ } }, [B.L, sync, o.saved || '']);
  const js = (route, x) => route.fulfill({ body: JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  const proj = url => B.sleeperProj(url).map(x => { const t = (o.tags || {})[x.player_id], z = (o.noproj || []).includes(x.player_id); return t === undefined && !z ? x : { ...x, stats: z ? { rec_yd: 0, pts_ppr: 0 } : x.stats, player: { ...x.player, ...(t !== undefined ? { injury_status: t } : {}) } }; });
  await page.route(/./, route => { const url = route.request().url(), u = new URL(url); n[u.host + u.pathname] = (n[u.host + u.pathname] || 0) + 1;
    if (dead(url)) return u.host.startsWith('localhost') ? route.fulfill({ status: 404, body: '' }) : route.abort();
    if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1), g = files[f] || B.files[f]; return g && fs.existsSync(path.join(ROOT, f)) ? js(route, g(J(f))) : route.continue(); }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(route, proj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) return js(route, B.schedOf(+u.pathname.split('/').pop())); const b = B.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
    if (/fantasycalc/.test(u.host)) return route.fulfill({ status: 500, body: 'x' }); return route.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#calc`); if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s); for (let i = 0; i < 30; i++) { try { if (!sync || await ev('owners.length') >= 12) break; } catch (e) { /* */ } await sleep(300); if (i > 12 && o.dead) break; }
  await sleep(700); const S = { B, ctx, page, errs, ev, n, M };
  S.go = async (view = 'cheat') => { await ev(`switchTab('scout')`); await sleep(250); await page.evaluate(() => document.querySelector('#scTabs [data-scsub="waivers"]').click()); await page.evaluate(v => document.querySelector(`[data-wview="${v}"]`).click(), view);
    for (let i = 0; i < 30; i++) { await sleep(200); if (!/Loading/.test(await S.text())) break; } await sleep(200); };
  S.text = () => page.evaluate(() => { const e = document.getElementById('scoutCheat'); return e && !e.classList.contains('hidden') ? e.innerText : ''; });
  S.press = async (k, v) => { await page.evaluate(([k, v]) => { const e = document.querySelector(`#scoutCheat button[data-cs="${k}"]${v ? `[data-v="${v}"]` : ''}`); e.focus(); e.click(); }, [k, v || '']); await sleep(80); };
  S.pick = async (k, v) => { await page.evaluate(([k, v]) => { const e = document.querySelector(`#scoutCheat select[data-cs="${k}"]`); e.value = v; e.dispatchEvent(new Event('change', { bubbles: true })); }, [k, v]); await sleep(80); };
  S.rows = () => page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#scoutCheat [data-cscol]')].map(c => [c.dataset.cscol, [...c.querySelectorAll('[data-csrow]')].map(r => { const s = r.children; return { sid: r.dataset.csrow, st: r.dataset.st, rank: +s[0].textContent, pts: +s[2].textContent, mark: s[3].textContent.trim(), txt: s[1].textContent, title: r.title }; })])));
  S.data = () => ev(`(() => { const D = csData(); return { w1: D.w1, w0: D.w0, weeks: D.weeks, end: D.end, ros: !!D.ros, rows: Object.fromEntries(CS_POS.map(p => [p, D.rows[p].map(r => ({ sid: r.sid, nm: r.nm, tm: r.tm, by: r.by, st: r.st, tag: r.tag, dnp: r.dnp, bye: r.bye, inRos: r.inRos }))])), dc: Object.fromEntries(SF_POS.flatMap(p => D.rows[p].filter(r => !(PROJ.sl || {})[r.sid] && r.pid != null).map(r => [r.sid, injNow(P[r.pid]) || '']))) }; })()`);
  return S;
}
const near = (a, b, e = 0.006) => Math.abs(a - b) <= e, ALIAS = { LA: 'LAR', JAC: 'JAX', WSH: 'WAS' }, key = t => ALIAS[t] || t;

// ---- the reference: a later week worked out here, from the file, the schedule and the league's scoring
const stat = p => Object.fromEntries(ROS.stats.map((k, i) => [k, p.pg[i]]));
const rate = (p, sc) => { const s = stat(p), pr = sc.pass_2pt ?? 2, v = (k, d = 0) => Number(sc[k] ?? d) || 0;
  return s.pass_att * v('pass_att') + s.pass_yd * v('pass_yd') + s.pass_td * v('pass_td') + s.pass_int * v('pass_int') + s.carries * v('rush_att') + s.rush_yd * v('rush_yd') + s.rush_td * v('rush_td') + s.rec * (v('rec') + v(`bonus_rec_${p.pos.toLowerCase()}`)) + s.rec_yd * v('rec_yd') + s.rec_td * v('rec_td') + s.fum_lost * v('fum_lost') + s.two_pt * (p.pos === 'QB' ? pr : p.pos === 'RB' ? v('rush_2pt') : v('rec_2pt')); };
const chance = (p, tag, left) => { const w = ROS.inj[p.pos], ir = /^(IR|PUP|NFI)/.test(tag) ? 1 : 0, out = /^(Out|Doubtful|Sus)/.test(tag) ? 1 : 0, q = /^Questionable/.test(tag) ? 1 : 0; return Math.max(0.01, Math.min(1, [p.avail, ir, ir * left, out, out * left, q, 1].reduce((a, x, i) => a + x * w[i], 0))); };
// fresh: this week's reports are in. back: on IR, but Sleeper projects him. D.dc: the tag of anyone not in Sleeper's list, from the depth charts
function want(S, D, sc, { tags = {}, noproj = [], fresh = false } = {}) {
  const g = S.B.sched, today = new Date(Date.parse(S.M.now) - 6 * 36e5).toISOString().slice(0, 10), open = (t, w) => g.some(x => x.week === w && (key(x.home) === t || key(x.away) === t) && x.status === 'pre_game' && x.date >= today), out = {};
  POS.forEach(pos => D.rows[pos].forEach(r => { const p = ROS.players[r.sid]; if (!p) return; const t = tags[r.sid] || D.dc[r.sid] || '', here = open(r.tm, D.w1), game = /^(Out|Doubtful|Questionable)/.test(t), back = /^(IR|PUP|Sus)/.test(t) && !(r.sid in D.dc) && !noproj.includes(r.sid), counts = t && !back && !(game && (!fresh || !here));
    let left = 0; for (let w = D.w1; w <= 17; w++) if (open(r.tm, w)) left++; let a = left ? chance(p, counts ? t : '', left) : 0; if (counts && !/^Questionable/.test(t) && here && left > 1) a = Math.min(1, a * left / (left - 1));
    out[r.sid] = Object.fromEntries(D.weeks.filter(w => w > D.w1).map(w => [w, open(r.tm, w) ? Math.max(0, rate(p, sc)) * a : 0])); }));
  return { out, open };
}

const TUE = { now: '2026-12-22T22:30Z', week: 16, type: 'regular' };
// ---------------------------------------------------------------- A, B, C on a Tuesday, a league that starts a kicker and a D/ST
{
  const S0 = await open({ ...TUE, kdef: true }); await S0.go(); const D0 = await S0.data(), byProj = p => D0.rows[p].filter(r => r.by[16] > 6).sort((a, b) => b.by[16] - a.by[16]);
  const [q1, r1, r2, w1, w2, t1] = [byProj('QB')[4], byProj('RB')[3], byProj('RB')[9], byProj('WR')[5], byProj('WR')[8], byProj('TE')[2]].map(x => x.sid), [ir0] = byProj('WR').slice(20).map(x => x.sid);
  const tags = { [q1]: 'Out', [r1]: 'Doubtful', [r2]: 'IR', [w1]: 'Questionable', [w2]: 'Out', [t1]: 'PUP', [ir0]: 'IR' }, noproj = [ir0]; await S0.ctx.close();
  const S = await open({ ...TUE, kdef: true }, { tags, noproj }); await S.go(); let D = await S.data(), W = want(S, D, S.B.body[`/league/${S.B.L}`].scoring_settings, { tags, noproj });
  ok('A. Tuesday of Week 16: weeks 16 and 17, opens on 16', D.w1 === 16 && D.w0 === 16 && D.weeks.join() === '16,17' && D.ros, D.weeks);
  const n = Object.keys(W.out).length, bad = POS.flatMap(p => D.rows[p].filter(r => W.out[r.sid] && !near(r.by[17], W.out[r.sid][17])).map(r => `${r.nm} ${r.by[17]} not ${W.out[r.sid][17]}`)); ok(`A. Week 17 for all ${n} players in the file: stats × scoring × chance of playing`, n > 400 && !bad.length, bad.slice(0, 4));
  const pj = await S.ev(`(() => { const { sc } = statsScoringNow(), o = {}; csData(); SF_POS.forEach(p => csData().rows[p].forEach(r => { const a = projOf(r.sid, sc), b = projOf(r.sid, sc, true); o[r.sid] = a ? [a.v, b.v] : null; })); return o; })()`);
  const kept = s => (tags[s] === 'Out' || tags[s] === 'Doubtful' || (/^(IR|PUP)/.test(tags[s] || '') && !noproj.includes(s))), b16 = POS.flatMap(p => D.rows[p].filter(r => !near(r.by[16], !pj[r.sid] || !W.open(r.tm, 16) ? 0 : kept(r.sid) ? pj[r.sid][1] : pj[r.sid][0], 1e-9)).map(r => `${r.nm} ${r.by[16]} ${pj[r.sid]}`)); ok('A. Week 16 is Proj for every player', !b16.length, b16.slice(0, 4));
  const kd = await S.ev(`(() => { const k = {}, d = {}; projKRows(kScoringNow().sc, () => {}).forEach(r => { k[r.sid] = [r.v, r.team, r.ours]; }); projDstRows(defScoringNow(), () => {}).forEach(r => { d[r.sid] = r.v; }); const F = STATS.files[2026], KP = kProjector(F, kScoringNow().sc, false), DP = dstProjector(F, defScoringNow().sc, false, linesIdx()), g = {}; SCHED.data.filter(x => Number(x.week) === 17).forEach(x => { g[teamKey(x.home)] = teamKey(x.away); g[teamKey(x.away)] = teamKey(x.home); }); const one = o => Math.max(0, Math.round(o.pj * 10) / 10); return { k, d, k17: Object.fromEntries(Object.keys(g).map(t => [t, one(KP.projOf(t, g[t], 17))])), d17: Object.fromEntries(Object.keys(g).map(t => [t, one(DP.projOf(t, g[t], 17))])) }; })()`);
  ok(`A. kickers: Week 16 as on Stats → Projections, Week 17 the kicker model on that week's game (${D.rows.K.length})`, D.rows.K.length >= 30 && D.rows.K.every(r => !kd.k[r.sid] || near(r.by[16], kd.k[r.sid][0], 1e-9)) && D.rows.K.filter(r => r.inRos).length === 32 && D.rows.K.filter(r => r.inRos).every(r => near(r.by[17], kd.k17[r.tm], 1e-9)), D.rows.K.filter(r => r.inRos && !near(r.by[17], kd.k17[r.tm])).slice(0, 3));
  ok('A. D/ST: all 32, both weeks as Schedule Edge has them', D.rows.DST.length === 32 && D.rows.DST.every(r => near(r.by[16], kd.d[r.sid], 1e-9) && near(r.by[17], kd.d17[r.sid], 1e-9)));
  // the page: rest of season
  let R = await S.rows(); const all = p => D.rows[p].filter(r => r.inRos).map(r => ({ sid: r.sid, st: r.st, nm: r.nm, pts: r.by[16] + r.by[17] })).filter(r => r.pts > 0.05).sort((a, b) => b.pts - a.pts || a.nm.localeCompare(b.nm)), DEPTH = { QB: 40, RB: 80, WR: 100, TE: 40, K: 32, DST: 32 };
  ok('A. the top line says which weeks and whose scoring', /^Projected points for Weeks 16–17, Test League scoring\./.test(await S.page.$eval('#scoutCheat p', e => e.textContent)), await S.page.$eval('#scoutCheat p', e => e.textContent)); ok('A. opens on Rest of season, six positions', (await S.page.evaluate(() => document.querySelector('#scoutCheat [data-cs="mode"][data-v="ros"]').getAttribute('aria-pressed'))) === 'true' && ALL6.every(p => R[p] && R[p].length > 20) && Object.keys(R).length === 6, Object.keys(R));
  const wrong = ALL6.flatMap(p => R[p].filter((x, i) => { const w = all(p)[i]; return x.sid !== w.sid || x.rank !== i + 1 || !near(x.pts, w.pts, 0.0501); }).map(x => `${p} ${x.txt} ${x.pts}`)); ok('A. every row in order, numbered, with the sum of the weeks left', !wrong.length, wrong.slice(0, 4));
  ok('A. lists as long as they should be, and longer until ten available players are on them', ALL6.every(p => { const f = R[p].filter(x => x.st === 'free').length, t = all(p).filter(x => x.st === 'free').length; return R[p].length >= Math.min(DEPTH[p], all(p).length) && f >= Math.min(10, t); }), ALL6.map(p => `${p} ${R[p].length} ${R[p].filter(x => x.st === 'free').length}`));
  // B. marks against the rosters
  const own = {}; S.B.body[`/league/${S.B.L}/rosters`].forEach(r => r.players.forEach(id => { own[id] = r.roster_id; })); const st = s => (own[s] == null ? 'free' : own[s] === 1 ? 'mine' : 'other'), mk = { free: '+', mine: '✓', other: '' };
  ok('B. every mark matches the rosters, K and D/ST too', ALL6.every(p => R[p].every(x => x.st === st(x.sid) && x.mark === mk[x.st])) && ALL6.every(p => ['free', 'mine', 'other'].every(k => R[p].some(x => x.st === k))), ALL6.flatMap(p => R[p].filter(x => x.st !== st(x.sid))).slice(0, 3));
  ok('B. another team\'s player names his team on hover', R.RB.filter(x => x.st === 'other').every(x => x.title === `on Team ${own[x.sid]}`), R.RB.find(x => x.st === 'other'));
  const rank0 = Object.fromEntries(ALL6.flatMap(p => all(p).map((x, i) => [x.sid, i + 1]))); await S.press('hide'); const H = await S.rows(); ok('B. Hide others: only yours and the available, every rank unchanged, ten available at least', ALL6.every(p => H[p].every(x => x.st !== 'other' && x.rank === rank0[x.sid]) && H[p].filter(x => x.st === 'mine').length === all(p).slice(0, H[p][H[p].length - 1].rank).filter(x => x.st === 'mine').length && H[p].filter(x => x.st === 'free').length >= Math.min(10, all(p).filter(x => x.st === 'free').length)));
  const t5 = await S.ev(`owners.find(o => T[o].n === 'Team 5')`); await S.pick('vs', t5); const V = await S.rows(); ok('B. compared with a team, Hide others on: yours and theirs, theirs marked', ALL6.every(p => V[p].every(x => (own[x.sid] === 1 && x.st === 'mine') || (own[x.sid] === 5 && x.st === 'vs' && x.mark === '+')) && V[p].every(x => x.rank === rank0[x.sid])) && V.WR.some(x => x.st === 'vs'), V.WR.slice(0, 3));
  await S.press('hide'); const V2 = await S.rows(); ok('B. and off: free agents read FA', V2.QB.some(x => x.st === 'free' && x.mark === 'FA') && V2.QB.some(x => x.st === 'other')); await S.pick('vs', 'free');
  // C. the tags, Tuesday
  const f = (p, s) => D.rows[p].find(r => r.sid === s); ok('C. Tuesday: last week\'s Out and Doubtful keep their projection and read DNP', [['QB', q1], ['RB', r1], ['WR', w2]].every(([p, s]) => f(p, s).by[16] > 6 && f(p, s).dnp && !f(p, s).tag) && /DNP/.test(R.QB.find(x => x.sid === q1).txt));
  ok('C. their later weeks as if untagged; a Questionable left over changes nothing', [['QB', q1], ['WR', w1], ['WR', w2]].every(([p, s]) => near(f(p, s).by[17], Math.max(0, rate(ROS.players[s], S.B.body[`/league/${S.B.L}`].scoring_settings)) * chance(ROS.players[s], '', 2))));
  ok('C. on IR or PUP with a Sleeper projection: listed, with the tag', f('RB', r2).by[16] > 6 && f('RB', r2).tag === 'IR' && f('TE', t1).tag === 'PUP' && f('TE', t1).by[16] > 6 && / IR|IR /.test(R.RB.find(x => x.sid === r2).txt.replace(/([a-z.])IR/, '$1 IR ')));
  ok('C. on IR without one: 0 this week', f('WR', ir0).by[16] === 0 && f('WR', ir0).tag === 'IR');
  // the page: weekly
  await S.press('mode', 'week'); R = await S.rows(); const wk = (p, w) => D.rows[p].map(r => ({ sid: r.sid, nm: r.nm, pts: r.by[w] })).filter(r => r.pts > 0.05).sort((a, b) => b.pts - a.pts || a.nm.localeCompare(b.nm));
  ok('A. and in Weekly, that week', /^Projected points for Week 16, Test League scoring\./.test(await S.page.$eval('#scoutCheat p', e => e.textContent)), await S.page.$eval('#scoutCheat p', e => e.textContent)); ok('A. Weekly opens on Week 16, each list in order', ALL6.every(p => R[p].every((x, i) => x.sid === wk(p, 16)[i].sid && near(x.pts, wk(p, 16)[i].pts, 0.0501))) && (await S.page.$eval('#scoutCheat select[data-cs="week"]', e => e.value)) === '16' && !R.WR.some(x => x.sid === ir0));
  ok('A. and shows the opponent', R.QB.every(x => /[A-Z]{2,3} (@|v) [A-Z]{2,3}$/.test(x.txt)) && /Not listed: anyone ruled out/.test(await S.text()), R.QB[0].txt);
  await S.pick('week', '17'); R = await S.rows(); ok('A. Week 17 from the menu', ALL6.every(p => R[p].every((x, i) => x.sid === wk(p, 17)[i].sid && near(x.pts, wk(p, 17)[i].pts, 0.0501))) && /rest-of-season rate/.test(await S.text()));
  // F. controls
  ok('F. focus stays on the menu that was used', await S.page.evaluate(() => { const e = document.querySelector('#scoutCheat select[data-cs="week"]'); e.focus(); e.value = '16'; e.dispatchEvent(new Event('change', { bubbles: true })); return document.activeElement.dataset.cs === 'week' && document.activeElement.isConnected; }));
  await S.press('pos', 'TE'); ok('F. one position at a time, focus on its button', Object.keys(await S.rows()).join() === 'TE' && await S.page.evaluate(() => document.activeElement.dataset.v === 'TE')); await S.press('pos', 'ALL');
  ok('F. no page errors, no junk', !S.errs.length && !/\bNaN\b|undefined|\bnull\b/.test(await S.text()), S.errs); const nm = await S.page.evaluate(() => { const b = document.querySelector('#scoutCheat [data-cscol="WR"] button[data-player]'); b.click(); return b.textContent; }); await sleep(500); ok('F. a name opens his card', (await S.page.evaluate(() => { const e = [...document.querySelectorAll('[role="dialog"], #playerModal, #pmn')].find(x => x.getClientRects().length); return e ? e.innerText : ''; })).includes(nm.split(' ').pop()), nm);
  await S.page.reload(); await sleep(1500); await S.ev(`switchTab('scout')`); await sleep(1500); ok('F. a reload brings back the Cheat sheet and Weekly', /Cheat Sheet/.test(await S.text()) && await S.page.evaluate(() => document.querySelector('#scoutCheat [data-cs="mode"][data-v="week"]').getAttribute('aria-pressed') === 'true' && document.getElementById('scoutWaivers').classList.contains('hidden')), (await S.text()).slice(0, 120));
  await S.ctx.close();

  // C. the same tags on Thursday morning: this week's reports are in
  const T = await open({ now: '2026-12-24T15:00Z', week: 16, type: 'regular', kdef: true }, { tags, noproj }); await T.go(); D = await T.data(); W = want(T, D, T.B.body[`/league/${T.B.L}`].scoring_settings, { tags, noproj, fresh: true }); const g = (p, s) => D.rows[p].find(r => r.sid === s);
  ok('C. Thursday: Out and Doubtful are 0 this week, tagged', [['QB', q1], ['RB', r1], ['WR', w2]].every(([p, s]) => g(p, s).by[16] === 0 && g(p, s).tag && !g(p, s).dnp)); const b2 = POS.flatMap(p => D.rows[p].filter(r => W.out[r.sid] && !near(r.by[17], W.out[r.sid][17])).map(r => `${r.nm} ${r.by[17]} not ${W.out[r.sid][17]}`)); ok('C. and every Week 17 number has the tags in it, the games he misses moved to the week after', !b2.length, b2.slice(0, 4));
  const q0 = S0.B && rate(ROS.players[w1], T.B.body[`/league/${T.B.L}`].scoring_settings); ok('C. Questionable now costs a little', g('WR', w1).by[17] < q0 * chance(ROS.players[w1], '', 2) && g('WR', w1).by[16] > 6); R = await T.rows(); ok('C. a ruled-out player still in Rest of season wears O', /(^|[^A-Z])O[A-Z]{2,3}/.test((R.QB.find(x => x.sid === q1) || R.WR.find(x => x.sid === w2) || { txt: '' }).txt), [R.QB.find(x => x.sid === q1), R.WR.find(x => x.sid === w2)]);
  await T.press('mode', 'week'); R = await T.rows(); ok('C. and isn\'t in Weekly', !R.QB.some(x => x.sid === q1) && !R.RB.some(x => x.sid === r1)); await T.ctx.close();
  const E = await open({ now: '2026-12-24T01:00Z', week: 16, type: 'regular' }, { tags, noproj }); await E.go(); D = await E.data(); ok('C. the change comes Wednesday evening (7 p.m. Central)', D.rows.QB.find(r => r.sid === q1).by[16] === 0); await E.ctx.close();
  const N = await open({ now: '2026-12-23T23:30Z', week: 16, type: 'regular' }, { tags, noproj }); await N.go(); D = await N.data(); ok('C. and not before (5:30 p.m.)', D.rows.QB.find(r => r.sid === q1).dnp === 'Out'); await N.ctx.close();
  const fx = J('tests/site/fixtures/ros_avail.json'), S9 = await open(TUE); const av = await S9.ev(`(${JSON.stringify(fx.rows)}).map(r => csAvail({ avail: r[1] }, (${JSON.stringify(fx.inj)})[r[0]], r[2], r[3]))`); ok(`C. the chance of playing equals ros_model.py's on ${fx.rows.length} made-up players`, av.length > 50 && av.every((x, i) => near(x, fx.rows[i][4], 1e-6)), av.map((x, i) => [x, fx.rows[i]]).filter(([x, r]) => !near(x, r[4], 1e-6)).slice(0, 3)); await S9.ctx.close();
}
// ---------------------------------------------------------------- A. other scoring
for (const [lab, change] of [['half PPR', { rec: 0.5 }], ['tight-end premium', { bonus_rec_te: 0.5 }], ['6-point passing touchdowns', { pass_td: 6, pass_int: -4 }]]) {
  const S = await open(TUE, { league: l => Object.assign(l.scoring_settings, change) }); await S.go(); const D = await S.data(), sc = S.B.body[`/league/${S.B.L}`].scoring_settings, W = want(S, D, sc), std = want(S, D, { ...sc, rec: 1, bonus_rec_te: 0, pass_td: 4, pass_int: -2 });
  const bad = POS.flatMap(p => D.rows[p].filter(r => W.out[r.sid] && !near(r.by[17], W.out[r.sid][17])).map(r => `${r.nm} ${r.by[17]} not ${W.out[r.sid][17]}`)), moved = Object.keys(W.out).filter(s => !near(W.out[s][17], std.out[s][17], 0.05)).length; ok(`A. ${lab}: every later week in the league's own scoring (${moved} players' numbers differ from full PPR)`, !bad.length && moved > 20, bad.slice(0, 3)); await S.ctx.close();
}
// ---------------------------------------------------------------- B. a league with no K or D/ST, and no league
{
  const S = await open(TUE); await S.go(); let R = await S.rows(); ok('B. a league that starts no K or D/ST: All is the four positions, and says why', Object.keys(R).sort().join() === 'QB,RB,TE,WR' && /doesn't start a kicker or a D\/ST/.test(await S.text())); await S.press('pos', 'K'); R = await S.rows();
  ok('B. K still ranks when asked for, with no marks and standard scoring', R.K.length > 25 && R.K.every(x => x.st === 'none' && !x.mark) && /Standard K scoring/.test(await S.text())); await S.press('hide'); ok('B. Hide others hides nobody there', (await S.rows()).K.length === R.K.length); await S.ctx.close();
  const U = await open(TUE, { sync: false }); await U.go(); R = await U.rows(); ok('B. no league: six positions, nobody marked, a line to sync', Object.keys(R).length === 6 && ALL6.every(p => R[p].length > 20 && R[p].every(x => x.st === 'none' && !x.mark)) && /Sync a league/.test(await U.text()) && !(await U.page.$('#scoutCheat [data-cs="hide"], #scoutCheat select[data-cs="vs"]')) && !U.errs.length, U.errs); await U.ctx.close();
}
// ---------------------------------------------------------------- D. the clock
{
  const at = async (M, o) => { const S = await open(M, o); await S.go(); return S; };
  let S = await at({ now: '2026-12-27T19:30Z', week: 16, type: 'regular', kdef: true }), D = await S.data(); const begun = t => S.B.sched.some(g => g.week === 16 && (key(g.home) === t || key(g.away) === t) && g.status !== 'pre_game');
  ok('D. Sunday afternoon: opens on Week 17, with 16 still on the menu', D.w0 === 17 && D.weeks.join() === '16,17', [D.w0, D.weeks]); ok('D. nobody whose game has started counts for this week', ALL6.every(p => D.rows[p].every(r => !begun(r.tm) || r.by[16] === 0)) && D.rows.WR.some(r => r.by[16] > 5)); let R = await S.rows();
  ok('D. Rest of season is then Week 17 on', R.RB.every(x => near(x.pts, D.rows.RB.find(r => r.sid === x.sid).by[17], 0.0501)) && /over Week 17/.test(await S.text()), (await S.text()).slice(-500)); await S.press('mode', 'week'); ok('D. Weekly too', (await S.page.$eval('#scoutCheat select[data-cs="week"]', e => e.value)) === '17'); await S.pick('week', '16'); R = await S.rows(); ok('D. Week 16 on request: only who can still play', R.WR.length > 5 && R.WR.every(x => !begun(D.rows.WR.find(r => r.sid === x.sid).tm)));
  const left = n => S.n[Object.keys(S.n).find(k => k.endsWith(n))]; ok('D. each file asked for once', left('data/ros.json') === 1 && Object.entries(S.n).every(([, c]) => c <= 12), Object.entries(S.n).filter(([, c]) => c > 4)); await S.ctx.close();
  S = await at({ now: '2026-12-25T03:00Z', week: 16, type: 'regular' }); D = await S.data(); ok('D. Thursday night: still Week 16, that game\'s players out of it', D.w0 === 16 && D.rows.WR.filter(r => S.B.sched.some(g => g.week === 16 && g.status !== 'pre_game' && [key(g.home), key(g.away)].includes(r.tm))).every(r => r.by[16] === 0)); await S.ctx.close();
  // byes: Week 10's Tuesday
  S = await at({ now: '2026-11-10T22:30Z', week: 10, type: 'regular', kdef: true }); D = await S.data(); const tms = new Set(S.B.sched.flatMap(g => [key(g.home), key(g.away)])), off = [...tms].filter(t => !S.B.sched.some(g => g.week === 10 && [key(g.home), key(g.away)].includes(t)));
  ok(`D. byes (${off.join(', ')}): nobody on one scores in Week 10, and the sheet says so`, off.length > 1 && ALL6.every(p => D.rows[p].filter(r => off.includes(r.tm)).every(r => r.by[10] === 0 && r.bye === 10)) && (await S.rows()).WR.some(x => / · bye 10$/.test(x.txt)), off); const W = want(S, D, S.B.body[`/league/${S.B.L}`].scoring_settings), bad = POS.flatMap(p => D.rows[p].filter(r => W.out[r.sid] && D.weeks.some(w => w > 10 && !near(r.by[w], W.out[r.sid][w])))); ok(`D. eight weeks left, every one of ${Object.keys(W.out).length} players' right`, D.weeks.length === 8 && !bad.length, bad.slice(0, 2).map(r => [r.nm, r.by, W.out[r.sid]]));
  ok('D. all 32 kickers and defenses, the ones on a bye too', new Set(D.rows.K.filter(r => r.inRos && r.by[12] > 0).map(r => r.tm)).size >= 28 && off.every(t => D.rows.K.some(r => r.tm === t && r.by[11] > 0)) && D.rows.DST.length === 32); await S.ctx.close();
  // over, and before
  S = await at({ now: '2027-01-06T18:00Z', week: 18, type: 'regular' }); ok('D. after the league\'s last week it says so', /^.*Season over: Test League's last week was Week 17\./m.test(await S.text()) && !(await S.page.$('#scoutCheat [data-csrow]')), await S.text()); await S.ctx.close();
  S = await at({ now: '2027-02-20T18:00Z', week: 0, type: 'off' }); ok('D. in February', /Season over\. The cheat sheet is back with next season's Week 1/.test(await S.text()), await S.text()); await S.ctx.close();
  S = await at({ now: '2027-08-20T18:00Z', week: 2, type: 'pre', season: 2027, fresh: true, status: 'in_season', projSeason: 2026, projWeek: 18 }, { files: { 'data/ros.json': b => b } }); ok('D. next August: starts with Week 1', /No projections for the 2027 season yet\. The cheat sheet starts with Week 1\./.test(await S.text()), await S.text()); ok('D. and doesn\'t ask for the schedule over and over', Object.values(S.n).every(c => c <= 12)); await S.ctx.close();
  S = await at({ now: '2027-09-08T18:00Z', week: 1, type: 'regular', season: 2027, fresh: true, status: 'in_season' }, { files: { 'data/ros.json': b => ({ ...b, season: 2026 }) } }); R = await S.rows(); ok('D. next season\'s Week 1: Weekly, and Rest of season says when it starts', R.WR.length > 40 && /Rest of season starts once four weeks of the season are in, so this is Week 1\./.test(await S.text()) && await S.page.$eval('#scoutCheat [data-cs="mode"][data-v="ros"]', e => e.disabled) && !S.errs.length, [(await S.text()).slice(0, 200), S.errs]); await S.ctx.close();
}
// ---------------------------------------------------------------- E. missing files
{
  const bad = re => u => re.test(u), run = async (name, o, f) => { const S = await open({ ...TUE, kdef: true }, o); await S.go(); const t = await S.text(); f(S, t, await S.rows()); ok(`E. ${name}: nothing stuck, no page errors, nothing asked for over and over`, !/Loading/.test(t) && !S.errs.length && Object.values(S.n).every(c => c <= 12), [S.errs, (t.match(/.*Loading.*/) || [])[0], Object.entries(S.n).filter(([, c]) => c > 12)]); await S.ctx.close(); };
  await run('no rest-of-season file', { dead: bad(/data\/ros\.json/) }, (S, t, R) => { ok('E. no rest-of-season file: Weekly stands in and says so', /aren't available right now, so this is Week 16/.test(t) && R.WR.length > 60 && !/Weekly/.test(t.split('\n').slice(0, 6).join(' ').replace('only in Weekly', '')), t.slice(0, 200)); ok('E. and it is asked for once', S.n[`localhost:${PORT}/data/ros.json`] === 1); });
  await run('last season\'s file', { files: { 'data/ros.json': b => ({ ...b, season: 2025 }) } }, (S, t, R) => ok('E. last season\'s file isn\'t used', /aren't available right now/.test(t) && R.RB.length > 40));
  await run('a file with no weights', { files: { 'data/ros.json': b => { const c = { ...b }; delete c.inj; return c; } } }, (S, t, R) => ok('E. a file missing its injury weights isn\'t used', /aren't available right now/.test(t) && R.RB.length > 40));
  await run('no schedule', { dead: bad(/\/schedule\//) }, (S, t) => ok('E. no schedule: says so', /schedule didn't load/.test(t) && !/csrow/.test(t), t));
  await run('no Sleeper projections', { dead: bad(/api\.sleeper\.com/) }, (S, t, R) => ok('E. Sleeper\'s projections down: our own number stands in', R.WR.length > 60 && R.DST.length === 32, [R.WR.length, t.slice(0, 200)]));
  await run('no projections at all', { dead: bad(/data\/proj\.json|state\/nfl|api\.sleeper\.com/) }, (S, t) => ok('E. no projections at all: says so', /aren't available right now/.test(t), t));
  await run('no names file', { dead: bad(/sleeper-names\.json/) }, (S, t, R) => ok('E. no names file: still draws', R.RB.length > 60 && !/#\d/.test(t)));
  const S = await open({ ...TUE, kdef: true }, { dead: bad(/data\/stats\/2026/) }); await S.go(); await sleep(1500); const R = await S.rows(); ok('E. no stats file: the four positions draw, kickers on Sleeper\'s number, D/ST says it isn\'t in', R.WR.length > 60 && !S.errs.length && Object.values(S.n).every(c => c <= 12), [Object.keys(R).map(p => p + R[p].length), S.errs, Object.entries(S.n).filter(([, c]) => c > 12)]); await S.ctx.close();
}
// ---------------------------------------------------------------- F. the rest of Scout is as it was
{
  const S = await open(TUE); await S.go('list'); ok('F. Free agents is the first view, the cheat sheet empty and nothing fetched for it', await S.page.evaluate(() => !document.getElementById('scoutWaivers').classList.contains('hidden') && document.getElementById('scoutCheat').classList.contains('hidden') && !document.getElementById('scoutCheat').innerHTML) && !S.n[`localhost:${PORT}/data/ros.json`]);
  const c = await S.page.evaluate(() => { let n = 0; const v = document.getElementById('view-scout'), o = new MutationObserver(m => { n += m.length; }); o.observe(v, { attributes: true, attributeFilter: ['data-scsub'] }); localStorage.setItem('dtc_scsub', 'depth'); document.querySelector('#scoutWaivers h2').click(); return new Promise(r => setTimeout(() => { o.disconnect(); r([n, localStorage.getItem('dtc_scsub')]); }, 50)); }); ok('F. a click on the page inside Scout isn\'t a sub-tab click', c[0] === 0 && c[1] === 'depth', c);
  for (const s of ['signals', 'depth', 'movers', 'waivers']) { await S.page.evaluate(x => document.querySelector(`#scTabs [data-scsub="${x}"]`).click(), s); const v = await S.page.evaluate(() => ['scoutBuys', 'wvBar', 'scoutWaivers', 'scoutCheat', 'scoutStash', 'scoutMovers'].filter(id => document.getElementById(id).getClientRects().length)); ok(`F. ${s}: shows its own section only`, !STYLED || v.join() === { signals: 'scoutBuys', depth: 'scoutStash', movers: 'scoutMovers', waivers: 'wvBar,scoutWaivers' }[s], v); }
  await S.page.evaluate(() => document.querySelector('[data-wview="cheat"]').click()); await sleep(1800); await S.page.evaluate(() => document.querySelector('#scTabs [data-scsub="depth"]').click()); await S.page.evaluate(() => document.querySelector('#scTabs [data-scsub="waivers"]').click()); await sleep(200); ok('F. Depth and back: the cheat sheet is still up', (await S.rows()).QB.length > 30); await S.ctx.close();
}
// ---------------------------------------------------------------- G. widths
for (const width of [1280, 800, 390, 340]) {
  const S = await open({ ...TUE, kdef: true }, { width }); await S.go(); const side = () => S.page.evaluate(() => document.documentElement.scrollWidth - innerWidth); const a = await side(); await S.press('mode', 'week'); const b = await side(); await S.press('pos', 'WR'); const c = await side(); await S.press('pos', 'ALL'); await S.press('mode', 'ros'); ok(`G. ${width} px: nothing scrolls sideways`, a <= 0 && b <= 0 && c <= 0, [a, b, c]);
  if (STYLED) {
    const cut = await S.page.evaluate(() => [...document.querySelectorAll('#scoutCheat [data-csrow]')].filter(r => r.getClientRects().length && (r.lastElementChild.getBoundingClientRect().right > r.getBoundingClientRect().right + 1 || r.children[2].scrollWidth > r.children[2].clientWidth + 1)).length); ok(`G. ${width} px: no row spills over`, cut === 0, cut);
    if (width < 640) {
      const sm = await S.page.$$eval('#wvBar button, #scoutCheat button, #scoutCheat select', e => e.filter(x => x.getClientRects().length).map(x => [x.textContent.slice(0, 18), Math.round(x.getBoundingClientRect().height)]).filter(x => x[1] < 44)); ok(`G. ${width} px: every control is a 44 px target`, !sm.length, sm.slice(0, 4));
      const seen = await S.page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#scoutCheat [data-cscol]')].map(c => [c.dataset.cscol, [...c.querySelectorAll('[data-csrow]')].filter(r => r.getClientRects().length).map(r => [+r.children[0].textContent, r.dataset.st])])));
      const order = await S.page.evaluate(() => [...document.querySelectorAll('#scoutCheat [data-cscol]')].map(c => [c.dataset.cscol, c.getBoundingClientRect().top]).sort((a, b) => a[1] - b[1]).map(x => x[0]).join()); ok(`G. ${width} px: one column, QB to D/ST`, order === ALL6.join(), order);
      ok(`G. ${width} px: All shows each position's first ten, then the five best available`, POS.every(p => { const v = seen[p], far = v.slice(10); return v.slice(0, 10).every((x, i) => x[0] === i + 1) && far.length <= 5 && far.every(x => x[1] === 'free') && v.filter(x => x[1] === 'free').length >= 5; }), seen.RB);
      await S.page.evaluate(() => [...document.querySelectorAll('#scoutCheat [data-cscol="RB"] button[data-cs="pos"]')].pop().click()); await sleep(200); const o = await S.rows(), y = await S.page.evaluate(() => document.getElementById('scoutCheat').getBoundingClientRect().top); ok(`G. ${width} px: "All RBs" opens the whole list, from the top`, Object.keys(o).join() === 'RB' && o.RB.length >= 80 && y > -60 && y < 400, [Object.keys(o), y]);
    }
  }
  ok(`G. ${width} px: no page errors`, !S.errs.length, S.errs); await S.ctx.close();
}
await browser.close(); srv.close(); console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
