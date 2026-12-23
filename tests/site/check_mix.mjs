// Stats -> Projections: the learned mix (Dec 22 2026; scripts/proj/mix.py, proj.json "m" = points to add to Sleeper's number).
// Serves the repo, loads the site in headless Chromium on the made-up league (fixture.mjs) and checks the page's own projOf / renderProj:
//   1. full PPR: Proj = Sleeper + m, for a QB (his -2 INT rule doesn't touch Sleeper's league number) and a WR;
//   2. other scoring: a WR in half PPR keeps the same points; a QB where a passing TD pays 6 gets m scaled by Sleeper's 6-point number over its
//      4-point one, held between 0.8 and 1.6;
//   3. late news: Sleeper's number moves after the build and Proj moves by the same amount (the old mix moved by its Sleeper share only);
//   4. Out / Doubtful still 0; a player with no m, and a file with no m at all, use the old fixed mix;
//   5. the note over the table is true in every state: mix without the consensus, with it, with it but no ranks yet, and no mix;
//   6. Saturday's file, after a Thursday game: the played team's players keep the number they had, also when that run made no mix of its own, and the
//      note and the two-player comparison say which number it is (an outside review, Dec 22: the builder used to drop their m);
//   7. it draws at 1280 and 390 with no page error and no sideways scroll, and How it works says what the page does.
// Failure injection: the old formula on the same players must fail 1 and 3.
// Usage: node tests/site/check_mix.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8793).
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const PORT = +(process.env.PORT || 8793);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], passes = [];
const ok = (name, cond, detail = '') => (cond ? passes.push(name) : fails.push(`${name}${detail !== '' ? `  [${detail}]` : ''}`));
const near = (a, b, e = 0.051) => a != null && Math.abs(a - b) <= e;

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
  if (process.env.TW_CSS) await page.addInitScript(css => { document.addEventListener('DOMContentLoaded', () => { const s = document.createElement('style'); s.textContent = css; document.head.appendChild(s); }); }, fs.readFileSync(process.env.TW_CSS, 'utf8'));
  await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 });
  await page.waitForTimeout(1500);
  for (let i = 0; i < 50 && await page.evaluate(() => window.__ev('PROJ.loading')); i++) await page.waitForTimeout(200);   // the page's own projections first (it asks a busy Sleeper twice more), or they land on top of the ones set here
  return { page, errs };
}
const ev = (page, s) => page.evaluate(s => window.__ev(s), s);

// five made-up players: Sleeper's stat lines, ours, and the mix's points
const P = (pos, stats, inj = '') => ({ stats, player: { position: pos, injury_status: inj, first_name: 'Test', last_name: `${pos}${inj}` }, team: 'KC', opponent: 'DEN' });
const QB = { pass_yd: 250, pass_td: 2, pass_int: 1, rush_yd: 10 };          // 4-pt TD, -2 INT: 10 + 8 - 2 + 1 = 17; Sleeper's pts_ppr counts the INT at -1: 18
const WR = { rec: 6, rec_yd: 80, rec_td: 0.5 };                              // 6 + 8 + 3 = 17; half PPR 14
const RUNQB = { pass_yd: 20, pass_td: 3, pass_int: 0, rush_yd: 1 };          // 6-point number far over the 4-point one: inside the 0.8-1.6 limits (12.9 -> 18.9, x 1.47)
const LOW = { pass_yd: 100, pass_td: 0, pass_int: 2, rush_yd: 40 };          // 4 - 4 + 4 = 4; 6-point: 4 - 8 + 4 = 0 -> the scale stops at 0.8
const SLP = { 9001: P('QB', { ...QB, pts_ppr: 18 }), 9002: P('WR', { ...WR, pts_ppr: 17 }), 9003: P('WR', { ...WR, pts_ppr: 17 }, 'Out'), 9004: P('WR', { ...WR, pts_ppr: 17 }),
  9005: P('QB', { ...RUNQB, pts_ppr: 12.9 }), 9006: P('QB', { ...LOW, pts_ppr: 6 }), 9007: P('WR', { ...WR, pts_ppr: 17 }, 'Doubtful') };
const doc = (extra = {}) => ({ season: 2026, week: 16, built: '2026-12-22T14:48Z', teams: ['KC', 'DEN'], blend: { QB: 0.6, RB: 0.25, WR: 0.3, TE: 0.45 },
  p: { 9001: [20, 22], 9002: [12], 9003: [12], 9004: [12], 9005: [14, 20], 9006: [8, 9], 9007: [12] }, m: { 9001: 1.5, 9002: -1.2, 9003: -1.2, 9005: 1, 9006: 1, 9007: -1.2 },
  mix: { form: 'test', trained: [2018, 2025], players: 6, consensus: false, ranked: 0 }, ...extra });
const set = (page, d, sl = SLP) => page.evaluate(([d, sl]) => { window.__d = d; window.__sl = sl; window.__ev('PROJ.doc = window.__d; PROJ.sl = window.__sl; 1'); }, [d, sl]);
const STD = '{ ...STATS_STD_SC, pass_int: -2 }', HALF = '{ ...STATS_STD_SC, rec: 0.5 }', SIX = '{ ...STATS_STD_SC, pass_td: 6, pass_int: -4 }';
const proj = (page, sid, sc = 'STATS_STD_SC') => ev(page, `(r => r && { v: r.v, sl: r.sl, ours: r.oursSc })(projOf('${sid}', ${sc}))`);

{
  const { page, errs } = await open(1280);
  await set(page, doc());
  const q = await proj(page, 9001, STD), w = await proj(page, 9002);
  ok('full PPR: QB = Sleeper + m', near(q.v, q.sl + 1.5) && near(q.sl, 17), JSON.stringify(q));
  ok('full PPR: WR = Sleeper + m', near(w.v, 17 - 1.2), JSON.stringify(w));
  ok('failure injection: the old mix gives another number for both', !near(17 + 0.6 * 3, q.v) && !near(17 + 0.3 * (12 - 17), w.v), `${q.v} ${w.v}`);
  const h = await proj(page, 9002, HALF);
  ok('half PPR: the same points on his half-PPR number', near(h.sl, 14) && near(h.v, 14 - 1.2), JSON.stringify(h));
  // 6-point league: Sleeper's 6-point number (10 + 12 - 4 + 1 = 19) over its 4-point one (17)
  const s = await proj(page, 9001, SIX);
  ok('6-point passing TDs: QB m scaled by 19 / 17', near(s.sl, 19) && near(s.v, 19 + 1.5 * 19 / 17), JSON.stringify(s));
  const r = await proj(page, 9005, SIX), l = await proj(page, 9006, SIX);
  ok('6-point: a passing-TD-heavy line scales up', near(r.v, r.sl + 18.9 / 12.9), JSON.stringify(r));
  ok('6-point: the scale stops at 0.8', near(l.v, Math.max(0, l.sl) + 0.8, 0.11), JSON.stringify(l));
  ok('6-point: a WR is not scaled', near((await proj(page, 9002, SIX)).v, 17 - 1.2));
  ok('Ours column: still our own number', near(w.ours, 12) && near(q.ours, 20), `${w.ours} ${q.ours}`);
  // late news: Sleeper drops the WR by 4 after the build
  const late = { ...SLP, 9002: P('WR', { rec: 4, rec_yd: 60, rec_td: 0.5, pts_ppr: 13 }) };
  await set(page, doc(), late);
  const n = await proj(page, 9002);
  ok('late news: Proj moves by all of Sleeper\'s move', near(w.v - n.v, 4), `${w.v} -> ${n.v}`);
  ok('failure injection: the old mix would have moved by 70% of it', !near(0.7 * 4, w.v - n.v));
  await set(page, doc());
  ok('Out = 0', (await proj(page, 9003)).v === 0); ok('Doubtful = 0', (await proj(page, 9007)).v === 0);
  ok('no m for him: the old fixed mix', near((await proj(page, 9004)).v, 17 + 0.3 * (12 - 17)));
  const noM = doc(); delete noM.m; delete noM.mix;
  await set(page, noM);
  ok('no m in the file: the old fixed mix for everyone', near((await proj(page, 9002)).v, 15.5) && near((await proj(page, 9001, STD)).v, 17 + 0.6 * 3));
  ok('no m in the file: the old 6-point rule', near((await proj(page, 9001, SIX)).v, 19 + 0.6 * (22 - 19)));

  // the note over the table, state by state
  const note = async d => { await set(page, d); await ev(page, `(() => { switchTab('stats'); STV.sub = 'proj'; PROJ.err = ''; renderStats(); return 1; })()`); await page.waitForTimeout(500);
    return page.evaluate(() => { const e = [...document.querySelectorAll('div')].filter(x => /Week \d+ projections/.test(x.textContent) && x.children.length < 12).pop(); return e ? e.textContent.replace(/\s+/g, ' ') : ''; }); };
  const a = await note(doc()), b = await note(doc({ mix: { consensus: true, ranked: 300 } })), c = await note(doc({ mix: { consensus: true, ranked: 0 } })), e = await note(noM);
  // Saturday: KC has played (carried p and m), DEN hasn't; then the same with no new mix in the run
  const two = { ...SLP, 9002: { ...P('WR', { ...WR, pts_ppr: 17 }), team: 'KC' }, 9004: { ...P('WR', { ...WR, pts_ppr: 17 }), team: 'DEN' } };
  await set(page, doc({ m: { 9002: -1.2, 9004: 0.6 } }), two); const before = [(await proj(page, 9002)).v, (await proj(page, 9004)).v];
  await set(page, doc({ teams: ['DEN'], carried: 1, m: { 9002: -1.2, 9004: 0.9 } }), two); const sat = [(await proj(page, 9002)).v, (await proj(page, 9004)).v];
  ok('Saturday: the played team keeps its number, the other takes the new one', sat[0] === before[0] && near(sat[1], 17.9), `${before} -> ${sat}`);
  const part = doc({ teams: ['DEN'], carried: 1, m: { 9002: -1.2 } }); delete part.mix; await set(page, part, two); const p2 = [(await proj(page, 9002)).v, (await proj(page, 9004)).v];
  ok('a run with no mix: the played team still keeps its number, the rest use the fixed mix', p2[0] === before[0] && near(p2[1], 17 + 0.3 * (12 - 17)), JSON.stringify(p2));
  const cmp = async (x, y) => { await ev(page, `(() => { PROJ.cmp = ['${x}', '${y}']; return 1; })()`); return (await ev(page, 'projCmpHtml()')).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' '); };
  const far = { ...two, 9001: { ...P('QB', { ...QB, pts_ppr: 18 }), team: 'DEN' } }, f = await note(part);
  await page.evaluate(([d, sl]) => { window.__d = d; window.__sl = sl; window.__ev('PROJ.doc = window.__d; PROJ.sl = window.__sl; 1'); }, [part, far]);
  const mixedFlags = await ev(page, `[projOf('9002').mixed, projOf('9004').mixed]`), c1 = await cmp(9002, 9001);
  ok('each number says what it is', mixedFlags[0] === true && mixedFlags[1] === false, JSON.stringify(mixedFlags));
  ok('comparison: a played player against one on the fixed mix quotes the fixed shares, not the mix', !/Proj weighs both/.test(c1), c1.slice(0, 300));
  ok('note: a run with no mix after a game has started', /moved toward ours/.test(f) && /this run made no new mix\. Players whose games have started keep the number they had/.test(f) && !/weighed by a model/.test(f), f.slice(0, 600));
  ok('note: no line about started games in the other states', ![a, b, c, e].some(x => /keep the number they had/.test(x)));
  ok('note: the mix, consensus off', /mixes Sleeper's projection and ours/.test(a) && /57\.3%/.test(a) && !/consensus/i.test(a), a.slice(0, 400));
  ok('note: consensus on, ranks in', /plus the expert consensus rankings, weighed/.test(b) && /57\.5%/.test(b), b.slice(0, 400));
  ok('note: consensus on, no ranks yet this week', /once this week's are out/.test(c), c.slice(0, 400));
  ok('note: no mix in the file', /moved toward ours/.test(e) && !/weighed by a model/.test(e), e.slice(0, 400));
  ok('no page error at 1280', !errs.length, errs.join(' | '));
  // How it works
  await ev(page, `(() => { switchTab('about'); return 1; })()`); await page.waitForTimeout(500);
  const about = await ev(page, `JSON.stringify([(ABOUT_R.find(r => r.includes('Projections') && r.some(x => /^Proj = /.test(x))) || []).join(' '), AB_GRADES.find(g => g.live === 'proj')])`);
  const srcOn = /^CONSENSUS_ON = True/m.test(fs.readFileSync(path.join(ROOT, 'scripts/proj/build_proj.py'), 'utf8'));
  ok('How it works: the rule and the report card describe the mix, with the numbers of the version the build makes', /points a model adds or takes off/.test(about) && about.includes(srcOn ? '57.5%' : '57.3%') && !about.includes(srcOn ? '57.3%' : '57.5%') && /Edges Sleeper/.test(about), about.slice(0, 300));
  ok('How it works mentions the consensus only when the build uses it', /consensus/i.test(about) === srcOn, `build ${srcOn}`);
  await page.close();
}
{
  const { page, errs } = await open(390);
  await set(page, doc());
  await ev(page, `(() => { switchTab('stats'); STV.sub = 'proj'; renderStats(); return 1; })()`); await page.waitForTimeout(600);
  const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
  ok('390: draws with no page error', !errs.length, errs.join(' | '));
  if (process.env.TW_CSS) ok('390: no sideways scroll', over <= 1, over);
  await page.close();
}
await browser.close(); srv.close();
console.log(`## Projections: the learned mix\n\n${passes.map(p => `- ${p}`).join('\n')}\n${fails.length ? `\n**${fails.length} failed**\n\n${fails.map(f => `- ${f}`).join('\n')}` : `\nAll ${passes.length} checks passed.`}`);
process.exit(fails.length ? 1 : 0);
