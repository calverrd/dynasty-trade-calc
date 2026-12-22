// Role Forecast v3 and the usage score (Dec 22 2026; index.html usageScore / rfInputs, "rf" in data/stats from scripts/build_stats.py).
// Serves the repo, loads the site in headless Chromium on the made-up league (fixture.mjs), and checks the page's own functions:
//   1. the forecast (≈ PPG) and the 0-100 score equal the lab's fitted model on 60 player-weeks (fixtures/role_v3.json, scikit-learn's own answers);
//   2. the score reads this season only: last season, NFL year and draft pick move the forecast, never the score;
//   3. a player with no "rf" (past seasons, or a file built before) keeps v2, to the digit;
//   4. the rest-of-season finish odds are read at the v2 forecast on games with a touch, as their table was built, not at the number shown;
//   5. a game row shows both as they stood after that game (later games never leak in);
//   6. Stats -> Players, the Usage Chart's role view and a player card draw at 1280 and 390 with no page error, on a stats file with "rf" and on one without.
// Usage: node tests/site/check_role.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, TW_CSS, PORT (default 8794).
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const PORT = +(process.env.PORT || 8794);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], passes = [];
const ok = (name, cond, detail = '') => (cond ? passes.push(name) : fails.push(`${name}${detail !== '' ? `  [${detail}]` : ''}`));
const IDX = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/stats/index.json'), 'utf8')), CUR = IDX.current;
const SF = JSON.parse(fs.readFileSync(path.join(ROOT, `data/stats/${CUR}.json`), 'utf8'));
// the current file with "rf" on every RB / WR / TE (its own when the build has it, made up otherwise), and with it taken out
const withRf = JSON.parse(JSON.stringify(SF)), noRf = JSON.parse(JSON.stringify(SF));
Object.values(withRf.players).forEach((p, i) => { if (['RB', 'WR', 'TE'].includes(p.pos) && !p.rf) p.rf = [i % 3 ? 4 + (i % 17) : null, 1 + (i % 9), 1 + ((i * 7) % 262)]; });
Object.values(noRf.players).forEach(p => { delete p.rf; });
let serve = withRf;

const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let body = u === `/data/stats/${CUR}.json` ? JSON.stringify(serve) : fs.readFileSync(f);
  if (u === '/index.html') body = body.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : f.endsWith('.js') ? 'text/javascript' : 'text/plain' }); r.end(body);
}).listen(PORT);
const { L, body: SL } = buildLeague(ROOT);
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
const statsReady = page => page.waitForFunction(() => window.__ev('!!(STATS.index ? STATS.files[STATS.index.current] || (statsLoad(STATS.index.current), 0) : (statsLoad(), 0))'), null, { timeout: 30000, polling: 200 });
const FX = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/role_v3.json'), 'utf8')).rows;
// a fixture game as a stats row: its points as receiving yards (0.1 each), one target when he touched the ball
const asRow = g => ({ w: g.w, snpp: g.snpp, rsh: g.rsh, tsh: g.tsh, aysh: g.aysh, cy: g.pts * 10, tgt: g.touch ? 1 : 0, car: 0, att: 0 });

{
  const { page, errs } = await open(1280);
  // ---------------------------------------------------------------- 1-5: the functions
  const R = await page.evaluate(fx => { window.__fx = fx; return window.__ev(`window.__fx.map(x => { const us = usageScore(x.pos, x.h, x.h, x.rf), other = usageScore(x.pos, x.h, x.h, [x.rf[0] == null ? 12 : null, x.rf[1] <= 3 ? 9 : 1, x.rf[2] > 60 ? 3 : 262]);
    const v2 = usageScore(x.pos, x.h, x.h), B = UTIL_W2[x.pos], q = x.h.filter(r => r.tgt > 0 || r.cy !== 0);
    return { v: us.v, proj: us.proj, role: us.score * RF3_W[x.pos].top / 100, score: us.score, comp: us.comp, v2: v2.proj, v2v: v2.v, v2raw: Math.max(0, B.c + B.a * usagePred1(x.pos, x.h.slice(-4)) + B.b * usagePred1(x.pos, x.h)),
      want: q.length ? Math.max(0, B.c + B.a * usagePred1(x.pos, q.slice(-4)) + B.b * usagePred1(x.pos, q)) : null, oScore: other.score, oProj: other.proj }; })`); },
    FX.map(x => ({ ...x, h: x.h.map(asRow) })));
  const gap = k => Math.max(...R.map((r, i) => Math.abs(r[k] - FX[i][k])));
  ok(`forecast equals the lab's model on ${FX.length} player-weeks`, gap('proj') < 0.005, `largest gap ${gap('proj')}`);
  ok('score equals the lab\'s model', gap('role') < 0.005, `largest gap ${gap('role')}`);
  ok('v3 is used when he has "rf"', R.every(r => r.v === 3));
  ok('last season, year and pick never move the score', R.every(r => Math.abs(r.oScore - r.score) < 1e-9));
  ok('and do move the forecast', R.filter(r => Math.abs(r.oProj - r.proj) > 0.2).length > 40, R.filter(r => Math.abs(r.oProj - r.proj) > 0.2).length);
  ok('no "rf": v2, to the digit', R.every(r => r.v2v === 2 && Math.abs(r.v2 - r.v2raw) < 1e-9));
  ok('finish odds are read at v2 on games with a touch', R.every(r => (r.comp == null && r.want == null) || Math.abs(r.comp - r.want) < 1e-9));
  ok('which differs from v2 on every game for someone here (so the filter was tested)', R.some(r => r.comp != null && Math.abs(r.comp - r.v2raw) > 0.3));
  // 5. a game row = the forecast after that game
  await statsReady(page);
  const g = await ev(page, `(() => { const F = STATS.files[STATS.index.current]; const pl = F.players.filter(p => p.pos === 'WR' && p.rf && p.rows.length >= 8)[3], mid = pl.rows[4];
    const a = statsAgg(pl, [mid], STATS_STD_SC, 'WR'), b = usageScore('WR', pl.rows.slice(0, 5), pl.rows.slice(0, 5), pl.rf), full = statsAgg(pl, pl.rows, STATS_STD_SC, 'WR'); return { a: a.usageProj, b: b.proj, full: full.usageProj, tip: pmnUsageTip(a) }; })()`);
  ok('a game row stops at that game', Math.abs(g.a - g.b) < 1e-9 && Math.abs(g.a - g.full) > 1e-6, JSON.stringify(g));
  ok('its tip says it is the forecast after that game', /after this game/.test(g.tip), g.tip);
  // 6. the views, with and without rf
  const draw = async tag => {
    await ev(page, `(() => { switchTab('stats'); STV.sub = 'players'; STV.pos = 'WR'; STV.sort = 'usage'; renderStats(); return 1; })()`); await page.waitForTimeout(900);
    const n = await page.evaluate(() => (document.getElementById('tab-stats') || document.body).textContent.match(/≈\d+\.\d/g)?.length || 0);
    ok(`${tag}: Players shows a score and an ≈ PPG on each row`, n >= 20, n);
    await ev(page, `(() => { STV.sub = 'usage'; UV.view = 'role'; UV.pos = 'WR'; renderStats(); return 1; })()`); await page.waitForTimeout(700);
    const d = await ev(page, `(() => { const F = STATS.files[STATS.index.current], U = usageData(); const pts = (U.pts || U.rows || U.all || []); return pts.length; })()`).catch(() => -1);
    ok(`${tag}: the Usage Chart's role view draws`, await page.evaluate(() => document.querySelectorAll('svg circle, canvas').length > 10), d);
  };
  await draw('with rf');
  ok('no page error at 1280', !errs.length, errs.join(' | ')); await page.close();
}
for (const [tag, file, width] of [['390, with rf', withRf, 390], ['1280, a file with no rf', noRf, 1280], ['390, a file with no rf', noRf, 390]]) {
  serve = file; const { page, errs } = await open(width); await statsReady(page);
  await ev(page, `(() => { switchTab('stats'); STV.sub = 'players'; STV.pos = 'RB'; renderStats(); return 1; })()`); await page.waitForTimeout(1600);
  const v = await ev(page, `(() => { const F = STATS.files[STATS.index.current], pl = F.players.find(p => p.pos === 'RB' && p.rows.length >= 6); return usageScore('RB', pl.rows, pl.rows, pl.rf).v; })()`);
  ok(`${tag}: ${file === noRf ? 'v2' : 'v3'}`, v === (file === noRf ? 2 : 3), v);
  const n = await page.evaluate(() => document.body.textContent.match(/≈\d+\.\d/g)?.length || 0), over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  ok(`${tag}: forecasts drawn`, n >= 15, n); if (process.env.TW_CSS && width < 500) ok(`${tag}: no sideways scroll`, over <= 1, over);
  ok(`${tag}: no page error`, !errs.length, errs.join(' | ')); await page.close();
}
await browser.close(); srv.close();
console.log(`## Role Forecast v3 and the usage score\n\n${passes.map(p => `- ${p}`).join('\n')}\n${fails.length ? `\n**${fails.length} failed**\n\n${fails.map(f => `- ${f}`).join('\n')}` : `\nAll ${passes.length} checks passed.`}`);
process.exit(fails.length ? 1 : 0);
