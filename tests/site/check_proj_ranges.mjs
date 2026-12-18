// Stats -> Projections range drawer (post-Week 18 bundle, staged Dec 18; scripts/proj/ranges.py, proj.json "r" / "r_info").
// Serves the repo, loads the site in headless Chromium on the made-up league (fixture.mjs), and checks the page's own
// projRangeHtml / renderProj with made-up ranges:
//   1. full PPR shows Floor P20 / Median P50 / Ceiling P80 and the mean-vs-median line;
//   2. a league that also scores K and D/ST keys still counts as full PPR (failure injection: the first version's exact
//      key match hid ranges in every synced league, and the check must catch that rule);
//   3. half PPR hides them with the reason, a TE premium only for TEs (Dec 18, Gemini); no range, a ruled-out player and a moved Proj are explained;
//   4. K: the flat band in standard kicker scoring, hidden in other kicker scoring;
//   5. the build and weather badge;
//   6. a real click on a row's toggle opens and closes the drawer, at 1280 and 390.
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
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 });
  await page.waitForTimeout(1500);
  return { page, errs };
}
const ev = (page, s) => page.evaluate(s => window.__ev(s), s);

const DOC = `({ season: 2026, week: 15, built: '2026-12-18T12:00Z', blend: PROJ_BLEND, p: { '9001': [11.5], '9002': [7.2], '9003': [9.0] },
  r: { '9001': [6.0, 11.0, 18.0, 12.0], '9002': [3.1, 6.4, 10.2, 7.0] },
  r_info: { method: { QB: 'qgbm_swap', RB: 'qgbm_swap', WR: 'qgbm_swap', TE: 'flat' }, kdst: { K: { method: 'flat', q: [0.5, 1.0, 1.5] } } },
  wx: { built: '2026-12-18T11:30Z', applied: false } })`;

// ---------------------------------------------------------------- 1-5: the drawer's own text
{
  const { page, errs } = await open(1280);
  const R = await ev(page, `(() => { PROJ.doc = ${DOC};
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
      none: H({ ...r, sid: '9003' }, STATS_STD_SC), out: H({ ...r, inj: 'Out' }, STATS_STD_SC), moved: H({ ...r, v: 13.0 }, STATS_STD_SC),
      kStd: H(k, STATS_STD_SC, { sc: K_STD_SC }, true), kOther: H(k, STATS_STD_SC, { sc: { ...K_STD_SC, fgm_50p: 6 } }, true),
      kWithOff: H(k, STATS_STD_SC, { sc: { ...K_STD_SC, rec: 1, pass_td: 6 } }, true) };
  })()`);
  ok('full PPR: Floor / Median / Ceiling with the numbers', /Floor · P20 6\.0/.test(R.ppr) && /Median · P50 11\.0/.test(R.ppr) && /Ceiling · P80 18\.0/.test(R.ppr), R.ppr.slice(0, 200));
  ok('full PPR: mean above the median is explained', /Proj 12\.0 is the average week, so it sits above the median/.test(R.ppr), R.ppr.slice(0, 300));
  ok('full PPR league that also scores K and D/ST keys still shows the range', /Floor · P20 6\.0/.test(R.withKD), R.withKD.slice(0, 200));
  ok('failure injection: the old exact-match rule would hide it (the check catches that rule)', R.oldRuleWithKD === false);
  ok('half PPR hides the range and says why', /built in full PPR; this league scores rushing or receiving differently/.test(R.half) && !/Floor/.test(R.half), R.half.slice(0, 200));
  ok('a WR keeps his range when only passing scoring differs (-1 INT, 6-pt pass TD)', /Floor · P20 6\.0/.test(R.wrInt1), R.wrInt1.slice(0, 200));
  ok('a QB loses his range when passing scoring differs (-1 INT)', /QB ranges are built .* hidden here/.test(R.qbInt1) && !/Floor/.test(R.qbInt1), R.qbInt1.slice(0, 200));
  ok('a TE premium keeps a WR\'s range (the bonus only moves TEs)', /Floor · P20 6\.0/.test(R.tep) && /Floor · P20 6\.0/.test(R.wrTep), R.wrTep.slice(0, 160));
  ok('a TE / RB premium keeps a QB\'s range', /Floor · P20 6\.0/.test(R.qbTep), R.qbTep.slice(0, 160));
  ok('a TE premium hides a TE\'s range, with the reason', /hidden here/.test(R.teTep) && !/Floor/.test(R.teTep), R.teTep.slice(0, 160));
  ok('an RB premium keeps a TE\'s range', /Floor · P20 6\.0/.test(R.teRbBonus), R.teRbBonus.slice(0, 160));
  ok('no range for a player outside this run of our model', /No range: he isn't in this run/.test(R.none));
  ok('a ruled-out player gets no range', /is ruled out \(Out\)/.test(R.out) && !/Floor/.test(R.out));
  ok('Proj moved since the build is said', /built around 12\.0, and Proj has moved to 13\.0/.test(R.moved), R.moved.slice(-260));
  ok('K: flat band in standard kicker scoring', /Floor · P20 4\.0/.test(R.kStd) && /Median · P50 8\.0/.test(R.kStd) && /Ceiling · P80 12\.0/.test(R.kStd), R.kStd.slice(0, 200));
  ok('K: other kicker scoring hides it', /standard kicker scoring; this league scores kickers differently/.test(R.kOther));
  ok('K: offensive keys don\'t affect the kicker check', /Floor · P20 4\.0/.test(R.kWithOff));
  ok('badge: build time and weather checked, not applied', /Built .*Weather checked, not applied/.test(R.ppr), R.ppr.slice(-160));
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

await browser.close(); srv.close();
console.log('## Projections range drawer\n');
passes.forEach(p => console.log('ok   ' + p)); fails.forEach(f => console.log('FAIL ' + f));
console.log(`\n${fails.length ? `${fails.length} FAILED` : 'all passed'} (${passes.length} passed)`);
process.exit(fails.length ? 1 : 0);
