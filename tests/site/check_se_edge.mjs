// Schedule Edge v2 (Dec 22 2026; index.html seEdges, scripts/backtests/sched_edge_v2): one fitted rating for every window but a single week with posted lines.
// Serves the repo, loads the site in headless Chromium on the made-up league (fixture.mjs), and checks the page's own functions and table:
//   1. seEdges equals the lab's fitted model for every offense, position and week (fixtures/sched_edge_v2.json: 2026 before Week 11, Weeks 11-14);
//   2. a defense's ratings leave out its games against the offense being rated (changing one such game moves nobody but that pair's own edge baseline);
//   3. each week's edges average 0; a team on bye has none; a lone early line doesn't switch a week to the line form;
//   4. the table: Edge (the default) is sorted by the edge, shows it as the big number, and the cells average to it; Raw FPA, PAE and Last 4 keep the plain
//      rating; This week with posted lines keeps the line formula (SE_LINE);
//   5. the waiver chip's next-4-weeks rank is the table's own order; Next 3, Next 4 and the chip stop at the league's last playoff week (Dec 23);
//   6. with last season's file or the lines missing, the edge rests on points allowed alone (the old order) and the note says so;
//   7. 1280 and 390, no page error, no sideways scroll.
// Usage: node tests/site/check_se_edge.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, TW_CSS, PORT (default 8796).
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const PORT = +(process.env.PORT || 8796);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], passes = [];
const ok = (name, cond, detail = '') => (cond ? passes.push(name) : fails.push(`${name}${detail !== '' ? `  [${detail}]` : ''}`));
const FX = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/sched_edge_v2.json'), 'utf8'));
const IDX = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/stats/index.json'), 'utf8')), CUR = IDX.current;
let block = null;   // a path to answer 404 on

const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory() || (block && u === block)) { r.writeHead(404); r.end(); return; }
  let body = fs.readFileSync(f);
  if (u === '/index.html') body = body.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : f.endsWith('.js') ? 'text/javascript' : 'text/plain' }); r.end(body);
}).listen(PORT);
const { L, body: SL } = buildLeague(ROOT);
// the season's own schedule (data/lines.json: every game, home and away), the last four weeks still to play whatever today's date is
const LN = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/lines.json'), 'utf8')), WK0 = 14;
const SCHED = LN.g.map(a => ({ week: a[0], home: a[1], away: a[2], date: a[0] < WK0 ? '2020-01-01' : '2099-01-01', status: a[0] < WK0 ? 'complete' : 'pre_game' }));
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
  if (process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 });
  await page.waitForTimeout(1500);
  return { page, errs };
}
const ev = (page, s) => page.evaluate(s => window.__ev(s), s);
const seOpen = async (page, pos, extra = '') => { await ev(page, `(() => { switchTab('stats'); STV.sub = 'stream'; SF.pos = '${pos}'; SF.preset = 'next4'; SF.metric = 'edge'; SF.form = 'full'; SF.dir = 'easy'; SF.all = true; SF.mine = false; ${extra}; renderStats(); return 1; })()`); };
const ready = (page, what) => page.waitForFunction(w => { try { return !!window.__ev(w); } catch (e) { return false; } }, what, { timeout: 30000, polling: 200 });
// the fixture as season files: one made-up player per team and position, his points as receiving yards
const mk = (rows, season, weeks) => { const by = {}; rows.forEach(([w, tm, opp, pos, pts]) => { (by[`${tm}|${pos}`] = by[`${tm}|${pos}`] || { gid: `${tm}${pos}`, n: `${tm} ${pos}`, pos, sl: '', rows: [] }).rows.push({ w, tm, opp, cy: pts * 10 }); }); return { season, weeks, players: Object.values(by) }; };

{
  const { page, errs } = await open(1280);
  // ---------------------------------------------------------------- 1-3: the rating itself, on the fixture
  await page.evaluate(([now, last, lines]) => { window.__now = now; window.__last = last; window.__lines = lines; }, [mk(FX.now, 2026, FX.t - 1), mk(FX.last, 2025, 18), { season: 2026, built: 'fixture', g: FX.lines }]);
  const run = (note = '') => ev(page, `(() => { const keepL = LINES.data, keepC = LINES.cache, keepF = STATS.files[2025]; LINES.data = window.__lines; LINES.cache = null; STATS.files[2025] = window.__last; SF.cache = {}; Object.keys(SE2_CACHE).forEach(k => delete SE2_CACHE[k]);
    const out = {}; ['QB', 'RB', 'WR', 'TE'].forEach(p => { out[p] = seEdges(window.__now, STATS_STD_SC, p, ${FX.t}).by; });
    LINES.data = keepL; LINES.cache = keepC; if (keepF) STATS.files[2025] = keepF; else delete STATS.files[2025]; SF.cache = {}; Object.keys(SE2_CACHE).forEach(k => delete SE2_CACHE[k]); return out; })()`);
  const tk = await ev(page, `Object.fromEntries(${JSON.stringify([...new Set(FX.want.map(x => x[1]))])}.map(t => [t, teamKey(t)]))`);   // the page's own team codes (LA -> LAR)
  FX.want.forEach(x => { x[1] = tk[x[1]] || x[1]; });
  const A = await run();
  const gaps = FX.want.map(([w, tm, pos, e]) => [Math.abs((A[pos][`${tm}|${w}`] || {}).e - e), `${pos} ${tm} W${w}`]).sort((a, b) => b[0] - a[0]);
  ok(`the rating equals the lab's model on ${FX.want.length} offense-games`, gaps[0][0] < 0.005, `largest gap ${gaps[0]}`);
  ok('Week 11 uses the posted lines, Weeks 12-14 don\'t', FX.want.every(([w, tm, pos]) => A[pos][`${tm}|${w}`].line === (w === FX.t)));
  const wkMean = (pos, w) => { const v = Object.entries(A[pos]).filter(([k]) => k.endsWith(`|${w}`)).map(([, x]) => x.e); return v.reduce((a, b) => a + b, 0) / v.length; };
  ok('each week averages 0', [11, 12, 13, 14].every(w => ['QB', 'RB', 'WR', 'TE'].every(p => Math.abs(wkMean(p, w)) < 1e-9)));
  const byes = new Set(FX.lines.filter(g => g[0] === 13).flatMap(g => [g[1], g[2]]).map(t => tk[t] || t)), offW13 = [...new Set(FX.lines.flatMap(g => [g[1], g[2]]).map(t => tk[t] || t))].filter(t => !byes.has(t));
  ok('a team on bye has no edge that week', offW13.every(t => !A.WR[`${t}|13`]), offW13.join());
  // 2. an offense's own games against a defense: +30 points there must not change how that offense sees that defense
  const [w0, tm0, opp0] = FX.now.find(r => r[3] === 'WR' && tk[r[1]] === r[1] && tk[r[2]] === r[2] && FX.lines.some(g => g[0] >= FX.t && ((g[1] === r[1] && g[2] === r[2]) || (g[2] === r[1] && g[1] === r[2])))) || [];
  if (tm0) {
    const same = FX.lines.find(g => g[0] >= FX.t && ((g[1] === tm0 && g[2] === opp0) || (g[2] === tm0 && g[1] === opp0)))[0];
    await page.evaluate(([w, tm]) => { const p = window.__now.players.find(x => x.gid === `${tm}WR`); p.rows.find(r => r.w === w).cy += 300; }, [w0, tm0]);
    const B = await run(), d = B.WR[`${tm0}|${same}`].e - A.WR[`${tm0}|${same}`].e;
    ok(`his team's own big game isn't counted as an easy defense (${tm0} vs ${opp0}, Week ${w0} then ${same})`, Math.abs(d) < 0.35, `edge moved ${d.toFixed(3)}; counted, it would be ~+${(0.273 * 30 / 14).toFixed(2)} or more`);
    await page.evaluate(([w, tm]) => { const p = window.__now.players.find(x => x.gid === `${tm}WR`); p.rows.find(r => r.w === w).cy -= 300; }, [w0, tm0]);
  }
  // 3. one early line in Week 12
  await page.evaluate(() => { window.__lines = JSON.parse(JSON.stringify(window.__lines)); const g = window.__lines.g.find(x => x[0] === 12); g[3] = 3; g[4] = 45; window.__lines.built = 'fixture2'; });
  const C = await run();
  ok('one early line doesn\'t switch a week to the line form', Object.entries(C.QB).filter(([k]) => k.endsWith('|12')).every(([, x]) => !x.line));

  // ---------------------------------------------------------------- 4-5: the table on the repo's own files
  await seOpen(page, 'WR'); await ready(page, `STATS.files[STATS.index.current] && STATS.files[STATS.index.current - 1] && LINES.data && SCHED.data && LX_READY()`.replace(' && LX_READY()', '')); await seOpen(page, 'WR'); await page.waitForTimeout(500);
  // (Dec 31) one week is a list by position now (check_se_week has the rest of it): read here as the table is, the position picked
  const table = async () => { const P0 = await ev(page, 'SF.pos'); return page.evaluate(P0 => { const num = s => (s == null ? null : Number(String(s).replace('−', '-').replace('+', '').replace(/[^\d.-]/g, '')));
    const wk = [...document.querySelectorAll(`#streamPane [data-swrow^="${P0}|"]`)], T0 = document.getElementById('streamPane').textContent; if (wk.length) return { head: ['list'], note: T0, rows: wk.map(r => { const e = r.querySelector('[data-swe]').textContent.trim(); return { tm: r.dataset.swrow.split('|')[1], rank: num(r.querySelector('.tabular-nums').textContent), big: num(e), bigTxt: e, small: '', cells: [num(e)] }; }) };
    const head = [...document.querySelectorAll('#streamPane thead th')].map(x => x.textContent.trim());
    return { head, note: document.getElementById('streamPane').textContent, rows: [...document.querySelectorAll('#streamPane tbody tr')].filter(r => r.querySelector('[data-sfteam]')).map(r => { const td = [...r.children]; const big = td[2].querySelector('span'), small = td[2].querySelector('div');
      return { tm: r.querySelector('[data-sfteam]').textContent.trim(), rank: num(td[1].textContent), big: num(big && big.textContent), bigTxt: big && big.textContent, small: small ? small.textContent : '', cells: td.slice(3).filter(x => /·/.test(x.textContent)).map(x => num(x.textContent.split('·').pop())) }; }) }; }, P0); };
  for (const pos of ['QB', 'RB', 'WR', 'TE']) {
    await seOpen(page, pos); await page.waitForTimeout(250);
    const T = await table(), v = T.rows.filter(r => r.cells.length);
    ok(`${pos}, next 4: header reads Edge and all 32 teams are listed`, T.head.includes('Edge') && T.rows.length === 32, `${T.head.slice(0, 4)} ${T.rows.length}`);
    ok(`${pos}, next 4: sorted by the number shown`, v.every((r, i) => !i || v[i - 1].big >= r.big - 1e-9), v.slice(0, 6).map(r => r.big).join());
    ok(`${pos}, next 4: each team's number is the average of its cells`, v.every(r => Math.abs(r.cells.reduce((a, b) => a + b, 0) / r.cells.length - r.big) <= 0.11), JSON.stringify(v.find(r => Math.abs(r.cells.reduce((a, b) => a + b, 0) / r.cells.length - r.big) > 0.11)));
    ok(`${pos}, next 4: signed points, with the opponents' average under it`, v.every(r => /^[+−]|^0\.0$/.test(r.bigTxt)) && v.every(r => /avg$/.test(r.small)), JSON.stringify(v[0]));
    // 5. the waiver chip
    const chip = await ev(page, `(() => { const m = schedEdgeNext4('${pos}'); return Object.fromEntries(Object.entries(m).map(([t, x]) => [t, x.rk])); })()`);
    ok(`${pos}: the waiver chip's rank is this table's`, v.every(r => chip[r.tm] === r.rank), v.filter(r => chip[r.tm] !== r.rank).slice(0, 3).map(r => `${r.tm} ${chip[r.tm]} vs ${r.rank}`).join());
  }
  for (const [lab, x] of [['Raw FPA', "SF.metric = 'fpa'"], ['Raw FPA, last 4', "SF.metric = 'fpa'; SF.form = 'last4'"]]) {
    await seOpen(page, 'RB', x); await page.waitForTimeout(250); const T = await table(), v = T.rows.filter(r => r.cells.length);
    ok(`${lab}: keeps the plain rating, sorted by it, edge underneath`, T.head.includes('Avg') && v.every((r, i) => !i || v[i - 1].big >= r.big - 1e-9) && v.every(r => /edge$/.test(r.small)), `${T.head.slice(0, 4)} ${JSON.stringify(v[0])}`);
  }
  // (Dec 23) Next 3 and Next 4 stop at the league's last playoff week, in the table and in the Sched # alike, and the words name the weeks counted. Week 14 is next here
  const span = async (end, pre) => { await ev(page, `(() => { const lg = activeLeague; window.__po = window.__po || { s: lg.playoffWeekStart, t: lg.playoffType }; lg.playoffType = 0; for (lg.playoffWeekStart = 1; leagueChampWeek().end < ${end}; lg.playoffWeekStart++); return 1; })()`);
    await seOpen(page, 'WR', `SF.preset = '${pre}'`); await page.waitForTimeout(250); const T = await table(), m = await ev(page, `JSON.stringify(Object.entries(schedEdgeNext4('WR')).map(([t, x]) => [t, x.rk, x.lo, x.hi]))`), c = JSON.parse(m), tip = await ev(page, `schedEdgeChip(P.find(p => p && p.pos === 'WR' && p.team))`);
    return { end: await ev(page, 'leagueChampWeek().end'), sel: await ev(page, '`${SF.from}-${SF.to}`'), chip: `${c[0][2]}-${c[0][3]}`, unlike: c.filter(([t, k]) => { const r = T.rows.find(r => r.tm === t); return r && r.cells.length && r.rank !== k; }).length, rows: T.rows.length, says: (/(Weeks? [\d–]+) (?:· WR|matchups)/.exec(T.note) || [])[1], tip: (/Schedule Edge, (Weeks? [\d–]+):/.exec(tip) || [])[1] }; };
  for (const [end, pre, want, says] of [[18, 'next4', '14-17', 'Weeks 14–17'], [17, 'next4', '14-17', 'Weeks 14–17'], [16, 'next4', '14-16', 'Weeks 14–16'], [16, 'next3', '14-16', 'Weeks 14–16'], [15, 'next3', '14-15', 'Weeks 14–15'], [15, 'next4', '14-15', 'Weeks 14–15'], [14, 'next4', '14-14', 'Week 14'], [13, 'next4', '14-14', 'Week 14']]) {
    const r = await span(end, pre); ok(`a final in Week ${end}, ${pre === 'next4' ? 'Next 4' : 'Next 3'}: the table counts ${says}, and says so`, r.end === end && r.rows >= 26 && r.sel === want && r.says === says, JSON.stringify(r));
    if (pre === 'next4') ok(`a final in Week ${end}: the Sched # counts the same weeks, says so, and gives the table's rank`, r.chip === want && r.tip === says && r.unlike === 0, JSON.stringify(r)); }
  const free = await ev(page, `(() => { const o = owners; owners = []; SF.preset = 'next4'; renderStream(); const x = SF.from + '-' + SF.to; owners = o; return x; })()`); ok('no league: Next 4 as it was, no further than Week 17', free === '14-17', free);
  await ev(page, '(() => { activeLeague.playoffWeekStart = window.__po.s; activeLeague.playoffType = window.__po.t; return 1; })()');
  // This week, lines posted for it (made up: this season's Week 13 lines on this week's games)
  await ev(page, `(() => { window.__keep = LINES.data; const d = JSON.parse(JSON.stringify(LINES.data)); let i = 0; d.g.forEach(g => { if (g[0] === ${WK0}) { g[3] = [3, -2.5, 6, -7, 1][i % 5]; g[4] = [44.5, 41, 48.5, 51][i++ % 4]; } }); d.built = 'posted'; LINES.data = d; LINES.cache = null; return 1; })()`);
  await seOpen(page, 'QB', "SF.preset = 'this'"); await page.waitForTimeout(300);
  const W = await table(), wantLine = await ev(page, `(() => { const F = STATS.files[STATS.index.current], M = sfModel(F, statsScoringNow().sc), LX = linesIdx(), out = {}; const lg = M.lgAvg.QB, rate = {}; Object.entries(M.def).forEach(([d, b]) => { const L = b.QB || []; if (L.length) rate[d] = L.reduce((a, e) => a + e.fpa, 0) / L.length; });
    SCHED.data.filter(g => Number(g.week) === ${WK0}).forEach(g => [[g.home, g.away], [g.away, g.home]].forEach(([t, o]) => { const tm = teamKey(t), v = []; for (let w = 1; w < ${WK0}; w++) { const x = LX.by[tm + '|' + w]; if (x && x.src === 'line') v.push(x.imp); } out[tm] = SE_LINE.QB[0] * (rate[teamKey(o)] - lg) + SE_LINE.QB[1] * (LX.by[tm + '|${WK0}'].imp - v.reduce((a, b) => a + b, 0) / v.length); })); return out; })()`);
  ok('This week with posted lines keeps the line formula', W.rows.length > 20 && W.rows.filter(r => r.cells.length).every(r => Math.abs(r.big - wantLine[r.tm]) <= 0.051), W.rows.filter(r => r.cells.length && Math.abs(r.big - wantLine[r.tm]) > 0.051).slice(0, 3).map(r => `${r.tm} ${r.big} vs ${wantLine[r.tm]}`).join());
  ok('and says the betting line is in it', /from what the defense allows and the betting line/.test(W.note));
  ok('the season / last-4 switch shows only for the plain ratings', !/Last 4/.test(W.note));
  const one = await span(14, 'next4'); ok('a final this week, lines posted: the Sched # follows the line formula too', one.chip === '14-14' && one.unlike === 0, JSON.stringify(one));
  await ev(page, '(() => { activeLeague.playoffWeekStart = window.__po.s; activeLeague.playoffType = window.__po.t; return 1; })()');
  await ev(page, '(() => { LINES.data = window.__keep; LINES.cache = null; return 1; })()');
  ok('no page error at 1280', !errs.length, errs.join(' | ')); await page.close();
}
// ---------------------------------------------------------------- 6: something missing
for (const [lab, p] of [['last season\'s file', `/data/stats/${CUR - 1}.json`], ['the lines file', '/data/lines.json']]) {
  block = p; const { page, errs } = await open(1280);
  await seOpen(page, 'WR'); await ready(page, 'STATS.files[STATS.index.current] && SCHED.data'); await page.waitForTimeout(1200); await seOpen(page, 'WR'); await page.waitForTimeout(400);
  const T = await page.evaluate(() => ({ head: [...document.querySelectorAll('#streamPane thead th')].map(x => x.textContent.trim()), n: document.querySelectorAll('#streamPane tbody [data-sfteam]').length, avg: [...document.querySelectorAll('#streamPane tbody tr')].map(r => r.children[2] && r.children[2].querySelector('div')).filter(Boolean).map(x => parseFloat(x.textContent)).filter(Number.isFinite), note: document.getElementById('streamPane').textContent }));
  ok(`${lab} missing: the edge rests on points allowed alone, in that order, and the note says why`, T.n === 32 && T.avg.length >= 28 && T.avg.every((v, i) => !i || T.avg[i - 1] >= v - 1e-9) && /haven't loaded/.test(T.note), `${T.n} ${T.avg.slice(0, 5)} ${T.note.slice(180, 420)}`);
  ok(`${lab} missing: no page error`, !errs.length, errs.join(' | ')); await page.close(); block = null;
}
// ---------------------------------------------------------------- 7: a phone
{
  const { page, errs } = await open(390);
  await seOpen(page, 'RB', 'SF.all = false'); await ready(page, 'STATS.files[STATS.index.current] && STATS.files[STATS.index.current - 1] && LINES.data && SCHED.data'); await seOpen(page, 'RB', 'SF.all = false'); await page.waitForTimeout(500);
  const T = await page.evaluate(() => ({ t: document.getElementById('streamPane').textContent, over: document.documentElement.scrollWidth - window.innerWidth, big: [...document.querySelectorAll('#streamPane [data-sfteam]')].map(b => b.lastElementChild.textContent.trim()) }));
  ok('390: signed points on each team, easiest first', T.big.length >= 10 && T.big.every(x => /^[+−]\d|^0\.0$/.test(x)), T.big.slice(0, 5).join());
  if (process.env.TW_CSS) ok('390: no sideways scroll', T.over <= 1, T.over);
  ok('390: no page error', !errs.length, errs.join(' | ')); await page.close();
}
await browser.close(); srv.close();
console.log(`## Schedule Edge v2\n\n${passes.map(p => `- ${p}`).join('\n')}\n${fails.length ? `\n**${fails.length} failed**\n\n${fails.map(f => `- ${f}`).join('\n')}` : `\nAll ${passes.length} checks passed.`}`);
process.exit(fails.length ? 1 : 0);
