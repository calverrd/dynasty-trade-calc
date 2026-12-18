// (harness copied from check_se_roster.mjs) Schedule Edge Roster column (Dec 18; the owner: "in the schedule edge section you have to click on a player to see who
// owns them ... can we remove that and add a roster column"). Headless Chromium on the made-up league (fixture.mjs), with
// a K and a DEF slot added, at 1280 and 390:
//   1. RB, QB, WR, TE, D/ST and K: every listed player has a roster line, and each line names the fantasy team that the
//      page's own ownership maps say (OWN for valued players, SID_OWNER for D/ST, kickers and starters outside the value
//      pool), FA when nobody has him; at least one row is owned and one is FA (so the check isn't empty)
//   2. 1280: a Roster header at the right end (as on Projections); each name sits level with its roster line (same top,
//      within 1 px)
//   3. failure injection: with no synced league (owners cleared) the Roster column is gone and the old name list is back
// Tailwind: live from the CDN in Actions; offline (OFFLINE=1) pass TW_JS=<a Tailwind browser build> for the layout
// checks, or they are skipped with a note (the classes they measure need Tailwind).
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] [OFFLINE=1 TW_JS=<file>] node tests/site/check_se_roster.mjs [repo root] [--index <page>]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const args = process.argv.slice(2);
const ROOT = path.resolve(args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--index') || '.');
const INDEX = args.includes('--index') ? path.resolve(args[args.indexOf('--index') + 1]) : path.join(ROOT, 'index.html');
const PORT = +(process.env.PORT || 8797), OFFLINE = process.env.OFFLINE === '1', TW = OFFLINE && process.env.TW_JS ? fs.readFileSync(process.env.TW_JS, 'utf8') : null;
const LAYOUT = !OFFLINE || !!TW;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], passes = [], notes = [];
const ok = (name, cond, detail = '') => (cond ? passes.push(name) : fails.push(`${name}${detail ? `  [${detail}]` : ''}`));

const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' || u === '/index.html' ? INDEX : path.join(ROOT, u);
  if (!f.startsWith(ROOT) && f !== INDEX || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let body = fs.readFileSync(f);
  if (f === INDEX) body = body.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'text/plain' }); r.end(body);
}).listen(PORT);

// a schedule from this season's stats file (as check_kdst.mjs): every (week, team, opponent) once; weeks to come: week 1's pairs
const IDX = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/stats/index.json'), 'utf8'));
const SFILE = JSON.parse(fs.readFileSync(path.join(ROOT, `data/stats/${IDX.current}.json`), 'utf8'));
const seen = new Set(), SCHED = [];
Object.values(SFILE.players).forEach(p => (p.rows || []).forEach(r => { const [w, a, b] = r; if (!a || !b) return; const [h, v] = [a, b].sort(), k = `${w}|${h}|${v}`;
  if (!seen.has(k)) { seen.add(k); SCHED.push({ week: w, home: h, away: v, date: '2026-09-10', status: 'complete' }); } }));
const lastW = Math.max(...SCHED.map(g => g.week));
for (let w = lastW + 1; w <= 18; w++) SCHED.filter(g => g.week === 1).forEach(g => SCHED.push({ ...g, week: w, status: 'pre_game' }));

const { L, body: SL } = buildLeague(ROOT);
// (Dec 18, Gemini) a stray "</td></td>" was left in the Team cell when the column moved; browsers drop it silently, so
// the rendered checks below can't see it: check the page source
ok('page source: no doubled closing cell tags (</td></td>)', !/<\/td>\s*<\/td>/.test(fs.readFileSync(INDEX, 'utf8')));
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
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFFLINE ? route.fulfill({ body: TW || 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host) && /schedule\/nfl/.test(u.pathname)) return route.fulfill({ body: JSON.stringify(SCHED), contentType: 'application/json' });
    if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return route.fulfill({ status: 500, body: 'x' });
  });
  await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 });
  await page.waitForFunction(() => window.__ev('owners.length >= 12 && P.length > 100'), null, { timeout: 60000 });
  return { page, errs };
}
const ev = (page, s) => page.evaluate(s => window.__ev(s), s);


// Scout & Waivers audit fixes (Dec 18, Gemini SC-A1 to SC-A5), each failing on the page before its fix:
//  SC-A1 the injury fill-ins' retry counter counts (it never rose, so a failed load retried forever)
//  SC-A2 the Young players live-odds text: settled "hit", "from pre-draft odds" for a QB who sat, "another ... (hit as rookie)"
//  SC-A3 the fluke test's TD share doesn't move with league scoring (TE premium, 6-pt passing TDs, half PPR)
//  SC-A4 New look Depth Charts, By team: My teams / Available filter the teams shown
//  SC-A5 one inactive chip on a waiver row, not two (page source: the filter is in the row builder)
for (const width of [1280, 390]) {
  const { page, errs } = await open(width);
  await ev(page, `(() => { switchTab('stats'); STV.pos = 'WR'; renderStats(); })()`);
  await page.waitForTimeout(3000);
  // SC-A1
  // a starter listed Out (so the card renders and reaches the retry), with the depth chart missing
  const a1 = await ev(page, `(() => { const keep = DC.data, keepInj = injNow, keepLoad = dcLoad; DC.data = null; dcLoad = () => {};
    injNow = p => 'Out'; PP.tries = 0; st.tab = 'scout'; renderInjuryAlert(); const t1 = PP.tries; renderInjuryAlert(); const t2 = PP.tries;
    PP.tries = 20; renderInjuryAlert(); const t3 = PP.tries; injNow = keepInj; dcLoad = keepLoad; DC.data = keep; st.tab = 'stats'; return [t1, t2, t3]; })()`);
  ok(`${width}: SC-A1 a failed load counts its retries and stops at 20`, a1[0] === 1 && a1[1] === 2 && a1[2] === 20, JSON.stringify(a1));
  // SC-A2
  const a2 = await ev(page, `typeof scLiveTxt !== 'function' ? ['', '', '', ''] : [scLiveTxt({ stage: 'settled', now: 100, was: 40, mark: 14 }), scLiveTxt({ stage: 'y2', now: 62, was: 30, mark: 20, sat: 1 }),
    scLiveTxt({ stage: 'y2', now: 55, was: 70, mark: 14, rky_hit: 1 }), scLiveTxt({ stage: 'y3', now: 33, was: 20, mark: 12 })]`);
  ok(`${width}: SC-A2 settled reads "hit", not 100%`, /^hit for 14\+ in Year 2 /.test(a2[0]) && !/100%/.test(a2[0]), a2[0]);
  ok(`${width}: SC-A2 a QB who sat: "from pre-draft odds"`, /was 30% from pre-draft odds$/.test(a2[1]), a2[1]);
  ok(`${width}: SC-A2 hit as a rookie: "for another ... (hit as rookie)"`, /^55% for another 14\+ in Year 2 or 3 \(hit as rookie\)/.test(a2[2]), a2[2]);
  ok(`${width}: SC-A2 an ordinary Year 3 row unchanged in shape`, a2[3] === '33% for 12+ this season · was 20% after his rookie year', a2[3]);
  // SC-A3: every player's TD share is the same in standard and in a TE-premium, 6-pt pass TD, half-PPR league
  const a3 = await ev(page, `(() => { const keepSc = activeLeague.sc, td = () => { USAGE.key = ''; const U = usageMap(), o = {}; if (U) U.forEach((u, k) => { if (u && u.last) o[k] = u.last.td; }); return o; };
    activeLeague.sc = null; const a = td(); activeLeague.sc = { ...STATS_STD_SC, rec: 0.5, bonus_rec_te: 1.0, pass_td: 6 }; const b = td(); activeLeague.sc = keepSc; USAGE.key = '';
    const ks = Object.keys(a), diff = ks.filter(k => Math.abs(a[k] - b[k]) > 1e-9); return { n: ks.length, diff: diff.length, some: ks.filter(k => a[k] > 0).length }; })()`);
  ok(`${width}: SC-A3 the fluke TD share is the same under any league scoring (${a3.n} players, ${a3.some} with TDs)`, a3.n > 100 && a3.some > 20 && a3.diff === 0, JSON.stringify(a3));
  // SC-A4 (New look only; the fixture page runs in the New look by default)
  await ev(page, `dcLoad()`); await page.waitForTimeout(1500);
  const a4 = await ev(page, `(() => { if (!DC.data) return { skip: 'no depth chart file' }; switchTab('scout'); DC.view = 'team'; DC.team = 'ALL';
    const count = f => { DC.f = f; renderDepthCharts(); const el = document.getElementById('stashList'), h = el ? el.innerHTML : '';
      const empty = /None of your players are on these depth charts|No unrostered players on these depth charts/.test(h);
      return { teams: empty ? 0 : (h.split('<div class="h-2"></div>').length), nl: NLON() }; };
    const all = count('all'), mine = count('mine'); DC.f = 'all'; DC.view = 'pos'; switchTab('stats'); return { all, mine }; })()`);
  if (a4.skip) notes.push(`${width}: SC-A4 skipped (${a4.skip})`);
  else ok(`${width}: SC-A4 By team, My teams shows fewer teams than All 32 (New look ${a4.all.nl})`, !a4.all.nl || (a4.mine.teams > 0 && a4.mine.teams < a4.all.teams), JSON.stringify(a4));
  ok(`${width}: no page errors`, !errs.filter(e => !/tailwind is not defined/.test(e)).length, errs.join(' | '));
  await page.close();
}
const SRC = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
ok('SC-A5 (source): the row builder drops "Missed last N team games" when "Hasn\'t played since" is already shown', /quiet && \/\^Missed last \\d\+ team games\$\//.test(SRC));
await browser.close(); srv.close();
console.log('## Scout & Waivers audit fixes\n');
passes.forEach(p => console.log('ok   ' + p)); fails.forEach(f => console.log('FAIL ' + f)); notes.forEach(n => console.log('note ' + n));
console.log(`\n${fails.length ? `${fails.length} FAILED` : 'all passed'} (${passes.length} passed)`);
process.exit(fails.length ? 1 : 0);
