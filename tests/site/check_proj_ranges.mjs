// Stats -> Projections range drawer (post-Week 18 bundle, staged Dec 18; scripts/proj/ranges.py, proj.json "r" / "r_info").
// Serves the repo, loads the site in headless Chromium on the made-up league (fixture.mjs), and checks the page's own
// projRangeHtml / renderProj with made-up ranges:
//   1. full PPR shows Floor P20 / Median P50 / Ceiling P80 and the mean-vs-median line;
//   2. a league that also scores K and D/ST keys still counts as full PPR (failure injection: the first version's exact
//      key match hid ranges in every synced league, and the check must catch that rule);
//   3. (Dec 19) other scoring scales the full-PPR range by league Proj / full-PPR Proj (it was hidden before; half PPR,
//      a TE's premium, a QB's −1 INT), a near-0 full-PPR Proj can't be scaled and says why; no range, a ruled-out player and a moved Proj are explained;
//   4. K: the flat band in standard kicker scoring, hidden in other kicker scoring;
//   5. the build and weather badge;
//   6. a real click on a row's toggle opens and closes the drawer, at 1280 and 390;
//   7. (Dec 18) Schedule Edge -> D/ST: the page's dstRangeHtml (standard DEF scoring shows the next game's floor / median /
//      ceiling from r_info.kdst.DST, custom DEF scoring hides it with the reason, offensive keys don't count), and a real
//      click on a team at 1280 and 390 (the schedule made up from the stats file, as check_kdst.mjs does).
//   8. (Dec 18, R59) Matchups' muCall: QB vs QB on gap / 11.2, RB / WR / TE and mixed pairs unchanged; (Dec 28) the % stops at 90, or 80 for two QBs.
//   9. (Dec 19) the Range column: a bar per row on one scale (floor line, median tick, Proj diamond) from 768 px, a "—"
//      with the reason where the drawer would hide the range (failure injection: a QB in this league's −1 INT scoring),
//      hidden on phones, and the drawer's toggle still works beside it.
// Usage: node tests/site/check_proj_ranges.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8791).
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const PORT = +(process.env.PORT || 8791);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], passes = [];
const ok = (name, cond, detail = '') => (cond ? passes.push(name) : fails.push(`${name}${detail ? `  [${detail}]` : ''}`));

const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let body = fs.readFileSync(f);
  if (u === '/index.html') body = body.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'text/plain' }); r.end(body);
}).listen(PORT);

const { L, body: SL } = buildLeague(ROOT);
// a schedule from this season's stats file (as check_kdst.mjs): every (week, team, opponent) once; weeks to come: week 1's pairs
const IDX = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/stats/index.json'), 'utf8'));
const SFILE = JSON.parse(fs.readFileSync(path.join(ROOT, `data/stats/${IDX.current}.json`), 'utf8'));
const seen = new Set(), SCHED = [];
Object.values(SFILE.players).forEach(p => (p.rows || []).forEach(r => { const [w, a, b] = r; if (!a || !b) return; const [h, v] = [a, b].sort(), k = `${w}|${h}|${v}`;
  if (!seen.has(k)) { seen.add(k); SCHED.push({ week: w, home: h, away: v, date: '2026-09-10', status: 'complete' }); } }));
const lastW = Math.max(...SCHED.map(g => g.week));
for (let w = lastW + 1; w <= 18; w++) SCHED.filter(g => g.week === 1).forEach(g => SCHED.push({ ...g, week: w, status: 'pre_game' }));
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
async function open(width) {
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  const errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg]) => { try {
    localStorage.setItem('dtv_hub_active_league_v2', lg);
    localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
      slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }]));
  } catch (e) { /* */ } }, [L]);
  await page.route(/^https?:\/\/(?!localhost)/, route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' });
    if (/api\.sleeper\.app/.test(u.host) && /schedule\/nfl/.test(u.pathname)) return route.fulfill({ body: JSON.stringify(SCHED), contentType: 'application/json' });
    if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return route.fulfill({ status: 500, body: 'x' });
  });
  await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 });
  await page.waitForTimeout(1500);
  for (let i = 0; i < 50 && await page.evaluate(() => window.__ev('PROJ.loading')); i++) await page.waitForTimeout(200);   // the page's own projections first (it asks a busy Sleeper twice more), or they land on top of the ones set here
  return { page, errs };
}
const ev = (page, s) => page.evaluate(s => window.__ev(s), s);

const DOC = `({ season: 2026, week: 15, built: '2026-12-18T12:00Z', blend: PROJ_BLEND, p: { '9001': [11.5], '9002': [7.2], '9003': [9.0] },
  r: { '9001': [6.0, 11.0, 18.0, 12.0], '9002': [3.1, 6.4, 10.2, 7.0] },
  r_info: { method: { QB: 'qgbm_swap', RB: 'qgbm_swap', WR: 'qgbm_swap', TE: 'qgbm_swap' }, kdst: { K: { method: 'flat', q: [0.5, 1.0, 1.5] },
    DST: { method: 'scaled', q: [-1.7, -0.3, 1.7], rows: 12219, seasons: [1999, 2025] } } },
  wx: { built: '2026-12-18T11:30Z', games: { 'NE@KC': { lead: 12, roof: 'open', parts: [] } }, adj: {} } })`;

// ---------------------------------------------------------------- 1-5: the drawer's own text
{
  const { page, errs } = await open(1280);
  const R = await ev(page, `(() => { PROJ.doc = ${DOC};
    PROJ.sl = { '9001': { player: { position: 'WR', first_name: 'Test', last_name: 'Wideout', team: 'PHI' }, stats: { rec: 6, rec_yd: 70, rec_td: 0.5 } },
                '9005': { player: { position: 'WR', first_name: 'Test', last_name: 'Tiny', team: 'PHI' }, stats: { rec: 0.2, rec_yd: 1 } } };
    PROJ.doc.r['9005'] = [0.0, 0.2, 1.0, 0.3];
    const vp = projOf('9001', STATS_STD_SC).v;
    const r = { sid: '9001', nm: 'Test Wideout', pos: 'WR', v: 12.0, inj: '' }, k = { sid: 'K1', nm: 'Test Kicker', pos: 'K', v: 8.0, inj: '' };
    const H = (x, sc, ksc, isKP) => projRangeHtml(x, sc, ksc || { sc: K_STD_SC }, !!isKP).replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ');
    const full = { ...STATS_STD_SC, fgm_0_19: 3, fgm_50p: 5, xpm: 1, sack: 1, int: 2, pts_allow_0: 10, def_td: 6 };
    const old = (sc, std) => { const ks = new Set([...Object.keys(std), ...Object.keys(sc || {})]); return [...ks].every(k => Math.abs((Number((sc || {})[k]) || 0) - (Number(std[k]) || 0)) < 1e-9); };
    return {
      ppr: H(r, STATS_STD_SC), withKD: H(r, full), oldRuleWithKD: old(full, STATS_STD_SC),
      half: H(r, { ...STATS_STD_SC, rec: 0.5 }), tep: H(r, { ...STATS_STD_SC, bonus_rec_te: 0.5 }),
      wrInt1: H(r, { ...STATS_STD_SC, pass_int: -1, pass_td: 6 }), qbInt1: H({ ...r, pos: 'QB' }, { ...STATS_STD_SC, pass_int: -1 }),
      wrTep: H(r, { ...STATS_STD_SC, bonus_rec_te: 0.5 }), qbTep: H({ ...r, pos: 'QB' }, { ...STATS_STD_SC, bonus_rec_te: 0.5, bonus_rec_rb: 0.25 }),
      teTep: H({ ...r, pos: 'TE' }, { ...STATS_STD_SC, bonus_rec_te: 0.5 }), teRbBonus: H({ ...r, pos: 'TE' }, { ...STATS_STD_SC, bonus_rec_rb: 0.5 }),
      vp, tiny: H({ ...r, sid: '9005', v: 0.4 }, { ...STATS_STD_SC, rec: 0.5 }),
      lowRb: H({ ...r, pos: 'RB', v: 4.9 }, STATS_STD_SC), lowWr: H({ ...r, pos: 'WR', v: 4.9 }, STATS_STD_SC), lowTe: H({ ...r, pos: 'TE', v: 4.9 }, STATS_STD_SC), lowQb: H({ ...r, pos: 'QB', v: 4.9 }, STATS_STD_SC), five: H({ ...r, v: 5 }, STATS_STD_SC),
      none: H({ ...r, sid: '9003' }, STATS_STD_SC), out: H({ ...r, inj: 'Out' }, STATS_STD_SC), moved: H({ ...r, v: 13.0 }, STATS_STD_SC),
      kStd: H(k, STATS_STD_SC, { sc: K_STD_SC }, true), kOther: H(k, STATS_STD_SC, { sc: { ...K_STD_SC, fgm_50p: 6 } }, true),
      kWithOff: H(k, STATS_STD_SC, { sc: { ...K_STD_SC, rec: 1, pass_td: 6 } }, true),
      wx: [{ built: '2026-12-18T11:30Z', games: {}, adj: {} }, null].map(w => { const w0 = PROJ.doc.wx; PROJ.doc.wx = w; try { return H(r, STATS_STD_SC); } finally { PROJ.doc.wx = w0; } }) };
  })()`);
  ok('full PPR: Floor / Median / Ceiling with the numbers', /Floor · P20 6\.0/.test(R.ppr) && /Median · P50 11\.0/.test(R.ppr) && /Ceiling · P80 18\.0/.test(R.ppr), R.ppr.slice(0, 200));
  ok('full PPR: mean above the median is explained', /Proj 12\.0 is the average week, so it sits above the median/.test(R.ppr), R.ppr.slice(0, 300));
  ok('(Dec 24) shown under 5 points: the floor leaves out weeks without the ball, and says so; not for a QB, not at 5', /Shown this low, a back finishes under it about 1 week in 3\./.test(R.lowRb) && /a receiver finishes under it nearly 1 week in 2, mostly by getting nothing\./.test(R.lowWr) && /a tight end finishes under it nearly 1 week in 2/.test(R.lowTe) && ![R.lowQb, R.five, R.ppr, R.kStd].some(x => /Shown this low/.test(x)), [R.lowRb.slice(-300), R.lowWr.slice(-300), R.lowTe.slice(-300), R.lowQb.slice(-160), R.five.slice(-160)].join(' || '));
  ok('full PPR league that also scores K and D/ST keys still shows the range', /Floor · P20 6\.0/.test(R.withKD), R.withKD.slice(0, 200));
  ok('failure injection: the old exact-match rule would hide it (the check catches that rule)', R.oldRuleWithKD === false);
  const sc6 = x => (Math.round(x * 12.0 / R.vp * 10) / 10).toFixed(1);   // the full-PPR range × league Proj (12.0) / full-PPR Proj
  ok('half PPR scales the range to this league (it used to hide it)', new RegExp(`Floor · P20 ${sc6(6)}`).test(R.half) && new RegExp(`Ceiling · P80 ${sc6(18)}`).test(R.half) && /This league's scoring; .*scaled to this league/.test(R.half) && R.vp > 12.5, `vp ${R.vp}; ${R.half.slice(0, 260)}`);
  ok('failure injection: a full-PPR Proj under 0.5 can\'t be scaled and says why', /too small to scale/.test(R.tiny) && !/Floor/.test(R.tiny), R.tiny.slice(0, 200));
  ok('a WR keeps his range when only passing scoring differs (-1 INT, 6-pt pass TD)', /Floor · P20 6\.0/.test(R.wrInt1), R.wrInt1.slice(0, 200));
  ok('a QB in -1 INT scoring gets a scaled range', new RegExp(`Floor · P20 ${sc6(6)}`).test(R.qbInt1) && /scaled to this league/.test(R.qbInt1), R.qbInt1.slice(0, 200));
  ok('a TE premium keeps a WR\'s range (the bonus only moves TEs)', /Floor · P20 6\.0/.test(R.tep) && /Floor · P20 6\.0/.test(R.wrTep), R.wrTep.slice(0, 160));
  ok('a TE / RB premium keeps a QB\'s range', /Floor · P20 6\.0/.test(R.qbTep), R.qbTep.slice(0, 160));
  ok('a TE premium scales a TE\'s range', new RegExp(`Floor · P20 ${sc6(6)}`).test(R.teTep) && /scaled to this league/.test(R.teTep), R.teTep.slice(0, 200));
  ok('an RB premium keeps a TE\'s range', /Floor · P20 6\.0/.test(R.teRbBonus), R.teRbBonus.slice(0, 160));
  ok('no range for a player outside this run of our model', /No range: he isn't in this run/.test(R.none));
  ok('a ruled-out player gets no range', /is ruled out \(Out\)/.test(R.out) && !/Floor/.test(R.out));
  ok('Proj moved since the build is said', /built around 12\.0, and Proj has moved to 13\.0/.test(R.moved), R.moved.slice(-260));
  ok('K: flat band in standard kicker scoring', /Floor · P20 4\.0/.test(R.kStd) && /Median · P50 8\.0/.test(R.kStd) && /Ceiling · P80 12\.0/.test(R.kStd), R.kStd.slice(0, 200));
  ok('K: other kicker scoring hides it', /standard kicker scoring; this league scores kickers differently/.test(R.kOther));
  ok('K: offensive keys don\'t affect the kicker check', /Floor · P20 4\.0/.test(R.kWithOff));
  ok('badge: build time, and the forecast Proj has in it', /Built .*Weather in Proj: forecast of Fri, Dec 18, 5:30/.test(R.ppr), R.ppr.slice(-160));
  ok('badge: no game inside 36 hours of that run, and a run with no forecast', /Weather goes into Proj 36 hours before kickoff/.test(R.wx[0]) && !/forecast of/.test(R.wx[0]) && /No forecast in this build/.test(R.wx[1]), R.wx.map(x => x.slice(-120)));
  ok('no page errors (1280)', !errs.length, errs.join(' | '));
  await page.close();
}

// ---------------------------------------------------------------- 6: the toggle on the real list
for (const width of [1280, 390]) {
  const { page, errs } = await open(width);
  const setup = `(() => { PROJ.doc = ${DOC}; PROJ.wk = 15; PROJ.loading = false; PROJ.pos = 'ALL'; PROJ.owner = 'all'; PROJ.q = ''; PROJ.open = new Set();
    const pl = (pos, f, l) => ({ position: pos, first_name: f, last_name: l, team: 'PHI' });
    PROJ.sl = { '9001': { player: pl('WR', 'Test', 'Wideout'), stats: { rec: 6, rec_yd: 70, rec_td: 0.5 } },
                '9002': { player: pl('TE', 'Test', 'Tightend'), stats: { rec: 4, rec_yd: 40, rec_td: 0.3 } },
                '9003': { player: pl('RB', 'Test', 'Back'), stats: { rush_yd: 60, rush_td: 0.4, rec: 2, rec_yd: 15 } } };
    switchTab('stats'); STV.sub = 'proj'; renderStats(); renderProj(); return document.querySelectorAll('#projPane [data-projrange]').length; })()`;
  const nBtn = await ev(page, setup);
  ok(`${width}: a toggle on each player row`, nBtn >= 3, `${nBtn} toggles`);
  const vis = `[...document.querySelectorAll('#projPane [data-projrange="9001"]')].find(b => b.offsetParent !== null)`;
  const clicked = await ev(page, `(() => { const b = ${vis}; if (!b) return 'no visible toggle'; b.click(); return 'ok'; })()`);
  await page.waitForTimeout(200);
  const opened = await ev(page, `(() => ({ text: document.getElementById('projPane').innerText, exp: (${vis} || {}).getAttribute && (${vis}).getAttribute('aria-expanded') }))()`);
  // the made-up league scores -1 interceptions (not full PPR for QBs only), so the WR's drawer shows his range
  ok(`${width}: clicking opens the drawer with the range`, clicked === 'ok' && /Floor · P20/i.test(opened.text) && /6\.0/.test(opened.text) && opened.exp === 'true', `${clicked}; expanded ${opened.exp}; ${opened.text.slice(0, 160)}`);
  await ev(page, `(() => { const b = ${vis}; b && b.click(); })()`);
  await page.waitForTimeout(200);
  const closed = await ev(page, `document.getElementById('projPane').innerText`);
  ok(`${width}: clicking again closes it`, !/Floor · P20/.test(closed));
  ok(`${width}: no page errors`, !errs.length, errs.join(' | '));
  await page.close();
}

// ---------------------------------------------------------------- 7: Schedule Edge D/ST
{
  const { page, errs } = await open(1280);
  const R = await ev(page, `(() => { PROJ.doc = ${DOC};
    const H = (c, sc) => dstRangeHtml(c, { sc }).replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ');
    const c = { w: 15, opp: 'NYJ', away: false, pj: 8.0 };
    return { std: H(c, DEF_STD_SC), custom: H(c, { ...DEF_STD_SC, pts_allow_0: 5 }), withOff: H(c, { ...DEF_STD_SC, pass_td: 6, rec: 1, fgm_50p: 5 }),
      low: H({ ...c, pj: 1.0 }, DEF_STD_SC), none: H(null, DEF_STD_SC), nobuild: (() => { const d = PROJ.doc; PROJ.doc = { ...d, r_info: {} }; const x = H(c, DEF_STD_SC); PROJ.doc = d; return x; })() };
  })()`);
  const q = [-1.7, -0.3, 1.7].map(z => 8 + Math.sqrt(9) * z).map(x => x.toFixed(1));
  ok('D/ST: standard DEF scoring shows the next game\'s floor / median / ceiling', new RegExp(`Floor · P20 ${q[0]}.*Median · P50 ${q[1]}.*Ceiling · P80 ${q[2]}`).test(R.std) && /Week 15 vs NYJ/.test(R.std), R.std.slice(0, 200));
  ok('D/ST: the mean-vs-median line and the band\'s window', /Proj 8\.0 is the average game, so it sits above the median/.test(R.std) && /1999–2025 \(12219 team-games\)/.test(R.std), R.std.slice(-220));
  ok('D/ST: custom DEF scoring hides it with the reason', /standard DEF scoring; this league scores D\/STs differently/.test(R.custom) && !/Floor/.test(R.custom), R.custom.slice(0, 160));
  ok('D/ST: offensive and kicker keys don\'t hide it', /Floor · P20/.test(R.withOff));
  ok('D/ST: no floor at 0 (a D/ST can score below 0)', /Floor · P20 -1\.4/.test(R.low), R.low.slice(0, 160));
  ok('D/ST: no projected game, and no band in the build, are explained', /no range/.test(R.none) && /No D\/ST range in this week/.test(R.nobuild));
  ok('D/ST: no page errors', !errs.length, errs.join(' | '));
  await page.close();
}
for (const width of [1280, 390]) {
  const { page, errs } = await open(width);
  await ev(page, `(() => { PROJ.doc = ${DOC}; switchTab('stats'); STV.sub = 'stream'; SF.pos = 'DST'; SF.open = null; renderStats(); })()`);
  await page.waitForTimeout(2500);
  const st = await ev(page, `(() => { renderStream(); const b = [...document.querySelectorAll('#streamPane [data-sfteam]')].find(x => x.offsetParent !== null);
    if (!b) return { err: 'no team button: ' + document.getElementById('streamPane').innerText.slice(0, 200) }; const tm = b.dataset.sfteam; b.click();
    return { tm }; })()`);
  await page.waitForTimeout(300);
  const txt = await ev(page, `document.getElementById('streamPane').innerText`);
  ok(`${width}: Schedule Edge D/ST, clicking a team opens its range`, !st.err && /Floor · P20/i.test(txt) && /Ceiling · P80/i.test(txt), st.err || txt.slice(0, 200));
  await ev(page, `(() => { const b = [...document.querySelectorAll('#streamPane [data-sfteam="${st.tm}"]')].find(x => x.offsetParent !== null); b && b.click(); })()`);
  await page.waitForTimeout(300);
  ok(`${width}: clicking the team again closes it`, !/Floor · P20/i.test(await ev(page, `document.getElementById('streamPane').innerText`)));
  ok(`${width}: Schedule Edge D/ST, no page errors`, !errs.length, errs.join(' | '));
  await page.close();
}

// (Dec 18, Gemini) a team opened before proj.json arrives: projLoad's callback (projRerender) redraws D/ST too
{
  const { page, errs } = await open(1280);
  await ev(page, `(() => { PROJ.doc = null; PROJ.loading = true; switchTab('stats'); STV.sub = 'stream'; SF.pos = 'DST'; SF.open = null; renderStats(); })()`);
  await page.waitForTimeout(2500);   // the stats file and schedule, as in the clicks above
  const r = await ev(page, `(() => { PROJ.doc = null; PROJ.loading = true; renderStream();
    const b = [...document.querySelectorAll('#streamPane [data-sfteam]')].find(x => x.offsetParent !== null); if (!b) return { err: 'no team button' };
    b.click(); const before = document.getElementById('streamPane').innerText;
    PROJ.doc = ${DOC}; PROJ.loading = false; projRerender();
    return { before, after: document.getElementById('streamPane').innerText }; })()`);
  ok('D/ST: opened while loading, it says so', !r.err && /Loading the range/.test(r.before), r.err || r.before.slice(0, 160));
  ok('D/ST: the load finishing redraws the open drawer (no second click)', !r.err && /Floor · P20/.test(r.after) && !/Loading the range/.test(r.after), r.err || r.after.slice(0, 200));
  ok('D/ST: load-then-redraw, no page errors', !errs.length, errs.join(' | '));
  await page.close();
}

// 9 (Dec 18; owner: League C's D/ST projections) Stats -> Projections -> D/ST: a real click on the pill at 1280 and 390;
// one row per team playing that week; every row's number is the Matchups card's own (muTeamProjFor, the production
// helper, in the same scoring); a row's toggle opens the D/ST drawer; roster tags only where the league starts a D/ST;
// failure injection: a schedule that didn't load says so instead of an empty list
for (const width of [1280, 390]) {
  const { page, errs } = await open(width);
  await ev(page, `(() => { PROJ.doc = ${DOC}; PROJ.sl = {}; PROJ.slK = {}; PROJ.wk = 15; PROJ.pos = 'ALL'; PROJ.owner = 'all'; PROJ.q = ''; PROJ.open = new Set();
    activeLeague.startSlots = [...(activeLeague.startSlots || []).filter(x => x !== 'DEF'), 'DEF']; switchTab('stats'); STV.sub = 'proj'; renderStats(); })()`);
  await page.waitForTimeout(800);
  await ev(page, `(() => { const b = [...document.querySelectorAll('#projPane [data-projpos="DST"]')].find(x => x.offsetParent !== null); b && b.click(); })()`);
  await page.waitForTimeout(3000);   // the stats file, lines and schedule
  const R = await ev(page, `(() => { renderProj(); const pane = document.getElementById('projPane');
    const pill = [...pane.querySelectorAll('[data-projpos="DST"]')].find(x => x.offsetParent !== null);
    const rows = projDstRows(defScoringNow(), () => {}), f = muTeamProjFor(15);
    const playing = new Set((SCHED.data || []).filter(g => Number(g.week) === 15).flatMap(g => [teamKey(g.home), teamKey(g.away)]));
    const bad = rows.filter(r => { const m = f(r.sid); return !m || Math.abs(m.v - r.v) > 1e-9; }).map(r => r.sid);
    const vis = [...pane.querySelectorAll(${width < 640 ? "'.pj-rows [data-projrange]'" : "'table [data-projrange]'"})].filter(x => x.offsetParent !== null);
    const pr = pill && pill.getBoundingClientRect(), qr = pane.getBoundingClientRect();
    return { inside: !!pr && pr.left >= qr.left - 0.5 && pr.right <= qr.right + 0.5 && pr.width >= 44, label: pill && pill.innerText, on: PROJ.pos, n: rows.length, playing: playing.size, uniq: new Set(rows.map(r => r.sid)).size, bad, vis: vis.length,
      txt: pane.innerText.slice(0, 600), first: vis[0] && vis[0].dataset.projrange }; })()`);
  ok(`${width}: Projections has a D/ST pill and clicking it opens the D/ST view`, R.label === 'D/ST' && R.on === 'DST', JSON.stringify([R.label, R.on]));
  ok(`${width}: the D/ST pill sits fully inside the pane, at least 44 px wide (eight pills clipped the last one on a phone)`, R.inside);
  ok(`${width}: Projections D/ST, one row per team playing Week 15`, R.n > 20 && R.n === R.playing && R.uniq === R.n, `${R.n} rows, ${R.playing} teams playing`);
  ok(`${width}: Projections D/ST, every number is the Matchups card's (muTeamProjFor)`, R.n > 0 && !R.bad.length, R.bad.join(','));
  ok(`${width}: Projections D/ST, rows on screen and the note names the D/ST projection`, R.vis > 0 && /our D\/ST projection, the same number as Schedule Edge and Matchups/.test(R.txt), R.txt.slice(0, 300));
  await ev(page, `(() => { const b = [...document.querySelectorAll('#projPane [data-projrange="${R.first}"]')].find(x => x.offsetParent !== null); b && b.click(); })()`);
  await page.waitForTimeout(300);
  const open1 = await ev(page, `document.getElementById('projPane').innerText`);
  ok(`${width}: Projections D/ST, a row's toggle opens the D/ST range`, /Floor · P20/.test(open1) && /Standard DEF scoring; scaled band/.test(open1), open1.slice(0, 300));
  await ev(page, `(() => { const b = [...document.querySelectorAll('#projPane [data-projrange="${R.first}"]')].find(x => x.offsetParent !== null); b && b.click(); })()`);
  await page.waitForTimeout(300);
  ok(`${width}: Projections D/ST, a second click closes it`, !/Floor · P20/.test(await ev(page, `document.getElementById('projPane').innerText`)));
  const T2 = await ev(page, `(() => { activeLeague.startSlots = activeLeague.startSlots.filter(x => x !== 'DEF'); renderProj(); const a = document.getElementById('projPane').innerText;
    const keep = SCHED.data; SCHED.data = null; renderProj(); const b = document.getElementById('projPane').innerText; SCHED.data = keep;
    PROJ.pos = 'WR'; renderProj(); const c = document.getElementById('projPane').innerText; return { a, b, c }; })()`);
  ok(`${width}: Projections D/ST in a league that starts one shows roster tags (so the no-slot check below isn't empty)`, /\bFA\b/.test(R.txt + open1), R.txt.slice(0, 200));
  ok(`${width}: Projections D/ST in a league with no D/ST slot: standard scoring said, no FA tags`, /Standard DEF scoring \(your league doesn't start a D\/ST\)/.test(T2.a) && /Roster tags are off/.test(T2.a) && !/\bFA\b/.test(T2.a), T2.a.slice(0, 300));
  ok(`${width}: failure injection: a schedule that didn't load says so`, /The NFL schedule didn't load/.test(T2.b), T2.b.slice(0, 200));
  ok(`${width}: Projections D/ST, other position pills unchanged (no D/ST rows under WR)`, !/[A-Z]{2,3} D\/ST/.test(T2.c), T2.c.slice(0, 200));
  ok(`${width}: Projections D/ST, no page errors`, !errs.length, errs.join(' | '));
  await page.close();
}

// 8 (Dec 18, R59): Matchups' start / sit call words read QB-vs-QB gaps on 11.2, every other pair as before
{
  const { page, errs } = await open(1280);
  const R = await ev(page, `(() => { const c = (pa, pb, g) => muCall({ pos: pa, v: 10 + g }, { pos: pb, v: 10 });
    return { qb1: c('QB', 'QB', 1.0), wr1: c('WR', 'WR', 1.0), rbwr1: c('RB', 'WR', 1.0), qbrb1: c('QB', 'RB', 1.0), qb3: c('QB', 'QB', 3.0), qb09: c('QB', 'QB', 0.9), wr09: c('WR', 'WR', 0.9), qb7: c('QB', 'QB', 7.0), wr6: c('WR', 'WR', 6.0),
      qb9: c('QB', 'QB', 9.0), qb10: c('QB', 'QB', 10.0), te12: c('TE', 'TE', 12.0), wr13: c('WR', 'WR', 13.0), rbwr13: c('RB', 'WR', 13.0), qbrb10: c('QB', 'RB', 10.0), rbqb14: c('RB', 'QB', 14.0) }; })()`);
  const P = (g, d) => Math.round(100 * (0.5 * (1 + erf(g / d / Math.SQRT2))));
  function erf(x) { const t = 1 / (1 + 0.3275911 * Math.abs(x)), y = 1 - (((((1.061405429 * t - 1.453152027) * t) + 1.421413741) * t - 0.284496736) * t + 0.254829592) * t * Math.exp(-x * x); return x >= 0 ? y : -y; }
  ok('start / sit: QB vs QB reads gap / 11.2', R.qb1.pct === P(1, 11.2) && R.qb3.pct === P(3, 11.2), JSON.stringify([R.qb1, R.qb3]));
  ok('start / sit: a 0.9-point QB gap is a coin flip, the same WR gap a slight lean', R.qb09.word === 'coin flip' && R.wr09.word === 'slight lean', `${R.qb09.word} / ${R.wr09.word}`);
  ok('start / sit: WR, RB-WR and QB-RB keep 9.6 / 9.6 / 9.8', R.wr1.pct === P(1, 9.6) && R.rbwr1.pct === P(1, 9.6) && R.qbrb1.pct === P(1, 9.8), JSON.stringify([R.wr1.pct, R.rbwr1.pct, R.qbrb1.pct]));
  ok('start / sit: past the old 70% stop the formula shows', R.qb7.pct === P(7, 11.2) && R.wr6.pct === P(6, 9.6) && R.qb7.pct > 70 && R.wr6.pct > 70 && !R.qb7.more && !R.wr6.more && R.wr6.word === 'clear call', JSON.stringify([R.qb7, R.wr6]));
  ok('start / sit: two QBs stop at 80%+', R.qb9.pct === P(9, 11.2) && !R.qb9.more && R.qb10.pct === 80 && R.qb10.more, JSON.stringify([R.qb9, R.qb10]));
  ok('start / sit: every other pair stops at 90%+', R.te12.pct === P(12, 9.6) && !R.te12.more && R.qbrb10.pct === P(10, 9.8) && [R.wr13, R.rbwr13, R.rbqb14].every(x => x.pct === 90 && x.more), JSON.stringify([R.te12, R.qbrb10, R.wr13, R.rbwr13, R.rbqb14]));
  ok('start / sit: no page errors', !errs.length, errs.join(' | '));
  await page.close();
}

// ---------------------------------------------------------------- 9: the Range column (Dec 19)
for (const width of [1280, 390]) {
  const { page, errs } = await open(width);
  const R = await ev(page, `(() => { PROJ.doc = ${DOC}; PROJ.doc.r['9004'] = [10.0, 16.0, 24.0, 17.0]; PROJ.doc.p['9004'] = [17.0];
    PROJ.wk = 15; PROJ.loading = false; PROJ.pos = 'ALL'; PROJ.owner = 'all'; PROJ.q = ''; PROJ.open = new Set();
    const pl = (pos, f, l) => ({ position: pos, first_name: f, last_name: l, team: 'PHI' });
    PROJ.sl = { '9001': { player: pl('WR', 'Test', 'Wideout'), stats: { rec: 6, rec_yd: 70, rec_td: 0.5 } },
                '9002': { player: pl('TE', 'Test', 'Tightend'), stats: { rec: 4, rec_yd: 40, rec_td: 0.3 } },
                '9003': { player: pl('RB', 'Test', 'Back'), stats: { rush_yd: 60, rush_td: 0.4, rec: 2, rec_yd: 15 } },
                '9004': { player: pl('QB', 'Test', 'Passer'), stats: { pass_yd: 250, pass_td: 1.6, pass_int: 0.8 } },
                '9005': { player: pl('QB', 'Test', 'Tiny'), stats: { pass_yd: 5 } } };   // a QB: this league's −1 INT makes QB ranges scale
    PROJ.doc.r['9005'] = [0.0, 0.2, 1.0, 0.3]; PROJ.doc.p['9005'] = [0.3];
    switchTab('stats'); STV.sub = 'proj'; renderStats(); renderProj();
    const cell = id => document.querySelector('#projPane [data-projrng="' + id + '"]');
    const rowOf = nm => [...document.querySelectorAll('#projPane table tbody tr')].find(tr => tr.innerText.includes(nm));
    const c1 = cell('9001'), lines = c1 ? [...c1.querySelectorAll('line')].filter(l => !l.getAttribute('stroke-dasharray')) : [];
    const hdr = [...document.querySelectorAll('#projPane th')].find(t => /Range/.test(t.innerText));
    const qbRow = rowOf('Test Passer'), rbRow = rowOf('Test Back');
    const dash = tr => tr && [...tr.querySelectorAll('td')].map(td => td.querySelector('span[title]')).find(x => x && x.innerText === '—');
    return { has1: !!c1, has2: !!cell('9002'), vis: c1 ? c1.offsetParent !== null : null, hdrVis: hdr ? hdr.offsetParent !== null : null,
      ticks: hdr ? [...hdr.querySelectorAll('span.absolute')].map(x => x.textContent).join(' ') : '', top: hdr ? Math.max(...[...hdr.querySelectorAll('span.absolute')].map(x => +x.textContent)) : 0, x: lines.map(l => [l.getAttribute('x1'), l.getAttribute('x2')]), tip: c1 ? c1.getAttribute('title') : '',
      qbDash: (dash(qbRow) || {}).title || '', rbDash: (dash(rbRow) || {}).title || '', qbCell: !!cell('9004'), qbTip: cell('9004') ? cell('9004').getAttribute('title') : '',
      tinyDash: (dash(rowOf('Test Tiny')) || {}).title || '',
      k: (() => { const x = projRangeQ({ sid: '9001', nm: 'Test Wideout', pos: 'WR', v: projOf('9001', statsScoringNow().sc).v, inj: '' }, statsScoringNow().sc, kScoringNow(), false); return x.scaled || 1; })(),
      diamond: c1 ? (c1.querySelector('span.absolute') || { style: {} }).style.left : '' }; })()`);
  if (width === 1280) {
    ok('range column: a bar for each row with a range, visible from 768 px', R.has1 && R.has2 && R.vis === true && R.hdrVis === true, JSON.stringify(R).slice(0, 200));
    // one scale from 0 to the top label (a multiple of 5 at or above every ceiling and Proj shown); 200 units wide. The WR's
    // range in this league's scoring: full PPR [6, 11, 18] × his league Proj / full-PPR Proj (R.k, read from the page)
    const X = v => (200 * v / R.top).toFixed(1), W = [6, 11, 18].map(v => v * R.k);
    ok('range column: floor line, caps and median tick sit where the numbers put them on the shared scale', R.top % 5 === 0 && R.top >= 20 && JSON.stringify(R.x) === JSON.stringify([[X(W[0]), X(W[2])], [X(W[0]), X(W[0])], [X(W[2]), X(W[2])], [X(W[1]), X(W[1])]]), `top ${R.top}, k ${R.k}: ${JSON.stringify(R.x)}`);
    ok('range column: the scale labels run 0 to the top in steps', /^0 5 10 15 20/.test(R.ticks) || /^0 10 20/.test(R.ticks), R.ticks);
    ok('range column: the diamond sits at Proj and the tooltip gives all four numbers', /^\d+(\.\d)?%$/.test(R.diamond) && /Floor \d+\.\d · median \d+\.\d · ceiling \d+\.\d/.test(R.tip) && /Proj \d+\.\d/.test(R.tip), `${R.diamond}; ${R.tip}`);
    ok('range column: a QB in this league\'s −1 INT scoring gets a scaled bar (hidden before Dec 19)', R.qbCell && /scaled to this league/.test(R.qbTip), R.qbTip);
    ok('range column: a full-PPR Proj under 0.5 shows — with the reason (failure injection)', /too small to scale/.test(R.tinyDash), R.tinyDash);
    ok('range column: a player with no range shows — with the reason', /No range: he isn't in this run/.test(R.rbDash), R.rbDash);
  } else {
    ok('390: the range column is hidden on phones', R.vis !== true && R.hdrVis !== true, JSON.stringify({ vis: R.vis, hdr: R.hdrVis }));
  }
  ok(`${width}: range column, no page errors`, !errs.length, errs.join(' | '));
  await page.close();
}

await browser.close(); srv.close();
console.log('## Projections range drawer\n');
passes.forEach(p => console.log('ok   ' + p)); fails.forEach(f => console.log('FAIL ' + f));
console.log(`\n${fails.length ? `${fails.length} FAILED` : 'all passed'} (${passes.length} passed)`);
process.exit(fails.length ? 1 : 0);
