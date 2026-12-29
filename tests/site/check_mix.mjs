// Stats -> Projections: the learned mix (Dec 22 2026; scripts/proj/mix.py, proj.json "m" = points to add to Sleeper's number).
// Serves the repo, loads the site in headless Chromium on the made-up league (fixture.mjs) and checks the page's own projOf / renderProj:
//   1. full PPR: Proj = Sleeper + m, for a QB (his -2 INT rule doesn't touch Sleeper's league number) and a WR;
//   2. other scoring: a WR in half PPR keeps the same points; a QB where a passing TD pays 6 gets m scaled by Sleeper's 6-point number over its
//      4-point one, held between 0.8 and 1.6;
//   3. late news: Sleeper's number moves after the build and Proj moves by the same amount (the old mix moved by its Sleeper share only);
//   4. Out / Doubtful still 0; a player with no m, and a file with no m at all, use the old fixed mix;
//   5. the note over the table is true in every state: mix with team context (Dec 24) and a file from before it, with the consensus, with it but no ranks yet, the consensus with team context (Dec 28) both ways, and no mix; and the tooltip of a player with no number of ours says he was moved toward the consensus only when he was;
//   6. Saturday's file, after a Thursday game: the played team's players keep the number they had, also when that run made no mix of its own, and the
//      note and the two-player comparison say which number it is (an outside review, Dec 22: the builder used to drop their m);
//   7. it draws at 1280 and 390 with no page error and no sideways scroll, and How it works says what the page does;
//   8. (Dec 22) a tag left over from last week: set aside only while Sleeper's own return date is on or before the game, it still projects him and, for Out and Doubtful,
//      the final injury report isn't due (every kickoff day of the week, minute by minute around midnight, and across the clock change); then Proj, the kicker number, the range, the table
//      and the comparison treat him as playing and say "was Out"; without a return date, with a later one or unprojected he stays at 0.
//   9. (Dec 23, Gemini) every tag that rules a player out does so for a receiver and a kicker alike: 0, no range, a dash under Ours, and the comparison says why.
//  10. (Dec 24) first downs, long plays and yardage bonuses: a projected line's come from his yards, catches, carries and touchdowns, the same numbers as the redraft site's
//      (fixtures/extras.json), this week and the rest of the season; in a finished game a touchdown isn't a first down as well, as Sleeper counts it; standard scoring doesn't move.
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
  const a = await note(doc()), b = await note(doc({ mix: { consensus: true, ranked: 300 } })), c = await note(doc({ mix: { consensus: true, ranked: 0 } })), e = await note(noM), tm = await note(doc({ mix: { consensus: false, ranked: 0, team: true } }));
  const tc = await note(doc({ mix: { consensus: true, ranked: 300, team: true } })), tc0 = await note(doc({ mix: { consensus: true, ranked: 0, team: true } }));   // (Dec 28) the consensus with team context: ranks in, and not out yet
  const mp = await note(doc({ mix: { consensus: true, ranked: 300, team: true, missed: ['1'] } })), mp0 = await note(doc({ mix: { consensus: true, ranked: 300, team: true, missed: [] } })), LINE_MP = 'missed the last practice loses 1 point';   // (Dec 29, N260)
  ok('the note says a Questionable man who missed the last practice loses a point, in a file built that way and in no older one', mp.includes(LINE_MP) && mp0.includes(LINE_MP) && !tc.includes(LINE_MP) && !e.includes(LINE_MP), mp.slice(0, 400));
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
  ok('note: with team context, its own words and numbers', /weighed by a model that also checks his team/.test(tm) && /57\.5%/.test(tm) && /56\.4%/.test(tm) && !/57\.0%|consensus/i.test(tm), tm.slice(0, 500));
  ok('note: a file from before it says nothing about the team', !/checks his team/.test(a) && /57\.0%/.test(a), a.slice(0, 500));
  ok('note: consensus on, ranks in', /plus the expert consensus rankings, weighed/.test(b) && /57\.5%/.test(b), b.slice(0, 400));
  ok('note: consensus on, no ranks yet this week', /once this week's are out/.test(c), c.slice(0, 400));
  // (Dec 28, Opus's check) team context failed and no ranks are in: the run used the Dec 22 model with no ranks, whose tested rate is 57.3%, not the 57.5% of the ranks-in version
  ok('note: consensus on, no ranks, no team context: the rate of the number it shows', /57\.3%/.test(c) && /56\.5%/.test(c) && /57\.0%/.test(c) && !/57\.5%/.test(c), c.slice(0, 500));
  ok('note: the lead over Sleeper is said where the ranks are in, and only there', /55\.9%, a lead of 1\.4 points where it was 1\.1 without the rankings/.test(tc) && ![a, b, c, e, tm, tc0].some(x => /a lead of/.test(x)), tc.slice(0, 500));
  // (Dec 28, Opus's check) a player with no number of ours: "moved toward the expert consensus" only when his own number was moved (he has a rank)
  const lone = (last) => ({ ...P('WR', { ...WR, pts_ppr: 17 }), player: { position: 'WR', injury_status: '', first_name: 'Lone', last_name: last } });
  const tips = async d => { await set(page, d, { ...SLP, 9101: lone('Ranked'), 9102: lone('Unranked') }); await ev(page, `(() => { switchTab('stats'); STV.sub = 'proj'; PROJ.err = ''; renderStats(); return 1; })()`); await page.waitForTimeout(500);
    return page.evaluate(() => Object.fromEntries([...document.querySelectorAll('[title^="No number of ours"]')].map(x => [((x.closest('tr') || x).textContent.match(/Lone \w+/) || ['?'])[0], x.getAttribute('title')]))); };
  const mv = { 9001: 1.5, 9002: -1.2, 9101: 0.7, 9102: 0 };
  const t1 = await tips(doc({ m: mv, mix: { consensus: true, ranked: 300, team: true } })), t0 = await tips(doc({ m: mv, mix: { consensus: true, ranked: 0, team: true } })), tOff = await tips(doc({ m: mv }));
  ok('tooltip: a ranked player with no number of ours was moved toward the consensus', /Sleeper's number, moved toward the expert consensus$/.test(t1['Lone Ranked'] || ''), JSON.stringify(t1));
  ok('tooltip: an unranked one is Sleeper\'s number alone, in the same build', /Sleeper's number alone$/.test(t1['Lone Unranked'] || ''), JSON.stringify(t1));
  ok('tooltip: no ranks in the build, or the consensus off: alone for both', [t0, tOff].every(t => /alone$/.test(t['Lone Ranked'] || '') && /alone$/.test(t['Lone Unranked'] || '')), JSON.stringify([t0, tOff]));
  ok('note: the consensus with team context, ranks in: both named, with that version\'s numbers', /plus the expert consensus rankings, weighed by a model that also checks his team/.test(tc) && /57\.3%/.test(tc) && /55\.9%/.test(tc) && !/57\.5%|56\.4%|57\.0%/.test(tc), tc.slice(0, 500));
  ok('note: the consensus with team context, no ranks yet: the number from before, and its numbers', /once this week's are out/.test(tc0) && /also checks his team/.test(tc0) && /57\.5%/.test(tc0) && /56\.4%/.test(tc0) && !/55\.9%/.test(tc0), tc0.slice(0, 500));
  ok('note: no mix in the file', /moved toward ours/.test(e) && !/weighed by a model/.test(e), e.slice(0, 400));
  ok('no page error at 1280', !errs.length, errs.join(' | '));
  // How it works
  await ev(page, `(() => { switchTab('about'); return 1; })()`); await page.waitForTimeout(500);
  const about = await ev(page, `JSON.stringify([(ABOUT_R.find(r => r.includes('Projections') && r.some(x => /^Proj = /.test(x))) || []).join(' '), AB_GRADES.find(g => g.live === 'proj')])`);
  // (Dec 28, the checker's second pass) the page gives one answer on when the week's rankings arrive: the note, the rule and What changed
  const html = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
  ok('when the rankings arrive: said the same way in all three places', (html.match(/usually by Wednesday/g) || []).length === 3 && !/Wednesday or Thursday/.test(html), `${(html.match(/usually by Wednesday/g) || []).length} of 3`);
  const srcOn = /^CONSENSUS_ON = True/m.test(fs.readFileSync(path.join(ROOT, 'scripts/proj/build_proj.py'), 'utf8'));
  ok('How it works: the rule and the report card describe the mix, with the numbers of the version the build makes', /points a model adds or takes off/.test(about) && about.includes('"metric":"57.3%"') && about.includes('Sleeper 55.9%') && !about.includes('"metric":"57.5%"') && /teammates are out or back/.test(about) && fs.existsSync(path.join(ROOT, 'scripts/proj/mix_model_team.json')) && fs.existsSync(path.join(ROOT, 'scripts/proj/mix_model_team_cons.json')) && /FantasyPros/.test(about) && /Edges Sleeper/.test(about), about.slice(0, 300));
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
  // (Dec 24) the note over the table: scoring and build date in view, the rest folded, and a fold he opened stays open when the table draws again
  const fold = () => page.evaluate(() => { const d = document.querySelector('#projPane details[data-projhow]'); return d && { open: d.open, h: d.parentElement.getBoundingClientRect().height, seen: d.parentElement.innerText.replace(/\s+/g, ' '), all: d.textContent }; });
  const f0 = await fold(); await page.evaluate(() => document.querySelector('#projPane details[data-projhow] > summary')?.click()); await page.waitForTimeout(200); await ev(page, 'renderProj(), 1'); await page.waitForTimeout(200); const f1 = await fold();
  ok('390: the note starts folded, with the scoring and the build date in view', !!f0 && !f0.open && f0.h < 90 && /Week 16 projections, .*(scoring|full PPR)/.test(f0.seen) && /Built Dec 22, \d+:48\s[AP]M [A-Z]+[^.]*\./.test(f0.seen) && !/weighed by a model/.test(f0.seen) && /weighed by a model/.test(f0.all), JSON.stringify(f0 && { ...f0, all: 0 }));
  ok('390: opened, it stays open when the table draws again', !!f1 && f1.open && /weighed by a model/.test(f1.seen), JSON.stringify(f1 && { ...f1, all: 0, seen: 0 }));
  await page.close();
}
{ // 8. last week's tags
  const page = await browser.newPage({ viewport: { width: 1280, height: 900 }, timezoneId: 'America/Chicago' }), errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.clock.setFixedTime(new Date('2026-12-22T18:00:00Z'));   // Tuesday noon
  await page.route(/^https?:\/\/(?!localhost)/, r => (/tailwindcss/.test(r.request().url()) ? r.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : r.fulfill({ status: 500, body: 'x' }))); await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 }); await page.waitForTimeout(1200);
  const row = (inj, back, x = {}) => { const r = P(x.pos || 'WR', { ...(x.stats || { ...WR, pts_ppr: 17 }) }, inj); r.player.last_name = x.name || 'Tagged'; r.player.metadata = back ? { injury_return_date: back } : null; r.date = x.date === undefined ? '2026-12-27' : x.date; return r; };
  // the last minute the tag is set aside, for a game on each day (Thursday Dec 24 to Wednesday Dec 30)
  const lastDay = (r, from) => page.evaluate(([r, from]) => { window.__r = r; let last = 'never', gap = false, on = true; const [y, m, d] = from.split('-').map(Number), end = new Date(`${r.date}T23:59:00`);
    for (let i = 0; i < 12; i++) for (const [h, k] of [[0, 1], [12, 0], [23, 59]]) { const t = new Date(y, m - 1, d + i, h, k); if (t > end) break; window.__t = t; const v = window.__ev('injLeft(window.__r, window.__t)'); if (v && !on) gap = true; on = v; if (v) last = `${t.getMonth() + 1}/${t.getDate()} ${t.getHours()}:${String(t.getMinutes()).padStart(2, '0')}`; }
    return gap ? 'comes back on' : last; }, [r, from]);
  const want = { '2026-12-24': '12/22 23:59', '2026-12-25': '12/23 23:59', '2026-12-26': '12/23 23:59', '2026-12-27': '12/24 23:59', '2026-12-28': '12/25 23:59', '2026-12-30': '12/28 23:59' }, got = {};
  for (const d of Object.keys(want)) got[d] = await lastDay(row('Out', d, { date: d }), '2026-12-22');
  ok('an old tag is set aside until the day the final injury report is due: two days before the game, one for a Wednesday, Thursday or Friday game', JSON.stringify(got) === JSON.stringify(want), JSON.stringify(got));
  ok('the same across the clock change (Monday, Nov 2: through Friday, Oct 30)', (await lastDay(row('Out', '2026-11-02', { date: '2026-11-02' }), '2026-10-27')) === '10/30 23:59');
  const never = { 'no return date': row('Out', ''), 'a later return date': row('Out', '2027-01-03'), 'not projected': row('Out', '2026-12-27', { stats: { pts_ppr: 0 } }), 'no points in the feed': row('Out', '2026-12-27', { stats: { rec: 1 } }), 'no game': row('Out', '2026-12-27', { date: null }), Questionable: row('Questionable', '2026-12-27'), 'no tag': row('', '2026-12-27') };
  const bad = []; for (const [k, r] of Object.entries(never)) { const v = await lastDay({ ...r, date: r.date || '2026-12-27', ...(k === 'no game' ? { date: '' } : {}) }, '2026-12-22'); if (v !== 'never') bad.push(`${k}: ${v}`); }
  ok('every other tag counts as before', !bad.length, bad.join(' · '));
  for (const [st, w] of [['Doubtful', '12/24 23:59'], ['IR', '12/27 23:59'], ['PUP', '12/27 23:59'], ['Sus', '12/27 23:59']]) { const v = await lastDay(row(st, '2026-12-27'), '2026-12-22'); if (v !== w) bad.push(`${st} ${v}`); }
  ok('Doubtful follows Out; IR, PUP and a suspension are set aside until he plays', !bad.length, bad.join(' · '));
  // the page: 9101 left over, 9102 IR and due back, 9103 out for this game too, 9104 healthy
  const S = { 9101: row('Out', '2026-12-27', { name: 'Leftover' }), 9102: row('IR', '2026-12-27', { name: 'Reserve' }), 9103: row('Out', '2027-01-03', { name: 'Stillout' }), 9104: row('', '', { name: 'Healthy' }) }, ids = Object.keys(S);
  const D = doc({ p: Object.fromEntries(ids.map(i => [i, [12]])), m: Object.fromEntries(ids.map(i => [i, -1.2])), r: Object.fromEntries(ids.map(i => [i, [8, 14, 22, 15.8]])), r_info: { method: { WR: 'flat' } } });
  const kick = (inj, back) => ({ ...row(inj, back, { pos: 'K', name: `Kicker${inj}`, stats: { fgm: 2, fgm_30_39: 2, xpm: 2, pts_ppr: 8 } }) });
  const load = async () => { await set(page, D, S); await page.evaluate(k => { window.__k = k; window.__ev('PROJ.slK = window.__k; PROJ.wk = 16; 1'); }, { 9201: kick('Out', '2026-12-27'), 9202: kick('Out', '2027-01-03') }); };
  const all = (sc = 'STATS_STD_SC') => ev(page, `JSON.stringify(${JSON.stringify(ids)}.map(i => { const r = projOf(i, ${sc}); return [r.v, r.inj, r.was, r.oursSc, !!projRangeQ({ ...r, sid: i, nm: 'x' }, STATS_STD_SC, null, false).q]; }))`).then(JSON.parse);
  await load(); const tue = await all(), half = await all(HALF);
  ok('Tuesday: he projects what a healthy player with his line does, range included, and keeps the tag as "was"', JSON.stringify(tue[0]) === JSON.stringify([15.8, '', 'Out', 12, true]) && JSON.stringify(tue[1]) === JSON.stringify([15.8, '', 'IR', 12, true]) && tue[3][0] === 15.8, JSON.stringify(tue));
  ok('Tuesday: out for this game too = 0', tue[2][0] === 0 && tue[2][1] === 'Out' && !tue[2][4], JSON.stringify(tue[2]));
  ok('half PPR: the same', half[0][0] === half[3][0] && half[0][0] > 0 && half[2][0] === 0, JSON.stringify(half));
  const ks = JSON.parse(await ev(page, `JSON.stringify(projKRows(K_STD_SC, () => {}).map(r => [r.sid, r.v > 0, r.inj, r.was]))`));
  ok('kickers: the same rule', JSON.stringify(ks) === JSON.stringify([['9201', true, '', 'Out']]), JSON.stringify(ks));   // the other projects 0 and isn't listed
  await ev(page, `(() => { switchTab('stats'); STV.sub = 'proj'; PROJ.pos = 'ALL'; PROJ.err = ''; renderStats(); return 1; })()`); await page.waitForTimeout(500);
  const rows = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#projPane tbody tr')].map(tr => [((tr.innerText.match(/Test (\w+)/) || [])[1]), tr.innerText.replace(/\s+/g, ' ')]))), tip = await page.evaluate(() => [...document.querySelectorAll('#projPane tbody [title]')].map(e => e.title).find(t => /tag still says Out/.test(t)) || '');
  ok('the table says so', / was Out /.test(rows.Leftover) && /due off IR/.test(rows.Reserve) && !/ was |due /.test(`${rows.Healthy}${rows.Stillout || ''}`) && /has him back for this game/.test(tip), JSON.stringify([rows, tip]));
  const cmp = async (x, y) => { await ev(page, `(() => { PROJ.cmp = ['${x}', '${y}']; return 1; })()`); return (await ev(page, 'projCmpHtml()')).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' '); };
  const c1 = await cmp(9101, 9104), c2 = await cmp(9103, 9104);
  ok('the comparison: an old tag is explained, one that counts projects 0', /Test Leftover \(Out\) still carries a tag from before; Sleeper has him back for this game/.test(c1) && !/projects 0/.test(c1) && /projects 0/.test(c2) && !/from before/.test(c2), c1.slice(0, 500));
  await page.clock.setFixedTime(new Date('2026-12-26T18:00:00Z')); await load(); const sat = await all();
  ok('Saturday, after the final report: the same Out tag counts and he projects 0; the player due off IR still projects', sat[0][0] === 0 && sat[0][1] === 'Out' && sat[0][2] === '' && sat[1][0] === 15.8 && sat[1][2] === 'IR' && sat[3][0] === 15.8, JSON.stringify(sat));
  ok('old tags: no page error', !errs.length, errs.join(' | ')); await page.close();
}
{   // 9. (Dec 23, Gemini) one list of tags, for every position and every line about them: a Doubtful kicker kept his full number, and a Doubtful receiver's 0 stood beside our healthy one
  const { page, errs } = await open(1280), OUT = ['Out', 'Doubtful', 'IR', 'PUP', 'Sus', 'NFI'], ALL = [...OUT, 'Questionable', ''], TM = ['KC', 'DEN', 'BUF', 'MIA', 'BAL', 'CIN', 'DAL', 'SEA'], nm = t => `Tag${t || 'None'}`;
  const row = (t, i, pos, stats) => ({ stats, player: { position: pos, injury_status: t, first_name: 'Test', last_name: nm(t) }, team: TM[i], opponent: 'NYG' }), W = Object.fromEntries(ALL.map((t, i) => [9301 + i, row(t, i, 'WR', { ...WR, pts_ppr: 17 })])), K = Object.fromEntries(ALL.map((t, i) => [9401 + i, row(t, i, 'K', { fgm: 2, fgm_30_39: 2, xpm: 2, pts_std: 8 })])), ids = Object.keys(W);
  await set(page, doc({ p: Object.fromEntries(ids.map(i => [i, [12]])), m: Object.fromEntries(ids.map(i => [i, -1.2])), r: Object.fromEntries(ids.map(i => [i, [8, 14, 22, 15.8]])), r_info: { method: { WR: 'flat' } } }), W); await page.evaluate(k => { window.__k = k; window.__ev('PROJ.slK = window.__k; PROJ.wk = 16; renderProj(); 1'); }, K);
  const v = await ev(page, `JSON.stringify(${JSON.stringify(ALL)}.map((t, i) => { const w = projOf(9301 + i, STATS_STD_SC), k = projKRows(K_STD_SC, () => {}).find(r => r.sid === String(9401 + i)), g = projRangeQ({ ...w, sid: String(9301 + i), nm: 'He' }, STATS_STD_SC, null, false); return { t, w: w.v, k: k ? k.v : 0, msg: g.msg || '', q: !!g.q }; }))`).then(JSON.parse), off = v.filter(x => OUT.includes(x.t)), on = v.filter(x => !OUT.includes(x.t));
  ok('every tag that rules a player out: 0 for a receiver and for a kicker', off.every(x => x.w === 0 && x.k === 0), JSON.stringify(off)); ok('Questionable and no tag: both keep their numbers', on.length === 2 && on.every(x => x.w > 10 && x.k > 3), JSON.stringify(on));
  ok('no range for a 0, and why', off.every(x => !x.q && (x.t === 'Doubtful' ? /^He is Doubtful and projects 0, so there's no range/ : /^He is ruled out \(/).test(x.msg)) && on.every(x => x.q), JSON.stringify(v.map(x => [x.t, x.msg])));
  const rows = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#projPane tbody tr')].map(tr => { const h = [...tr.closest('table').querySelectorAll('thead th')].findIndex(x => /ours/i.test(x.textContent)), c = [...tr.children]; return [((tr.innerText.match(/Test Tag(\w+)/) || [])[1]), (c[h] || {}).textContent]; })));
  ok('the Ours column has a dash beside a 0, our number beside the others', OUT.every(t => rows[t] === undefined || rows[t].trim() === '—') && Object.keys(rows).filter(t => OUT.includes(t)).length > 0 && ['Questionable', 'None'].every(t => /12\.0/.test(rows[t] || '')), JSON.stringify(rows));
  const cmp = async t => { await ev(page, `(() => { PROJ.cmp = ['${9301 + ALL.indexOf(t)}', '${9301 + ALL.indexOf('')}']; return 1; })()`); return (await ev(page, 'projCmpHtml()')).replace(/<[^>]*>/g, ' ').replace(/\s+/g, ' '); }, said = []; for (const t of ALL) said.push([t, /listed Out or Doubtful, on IR, PUP or suspended projects 0/.test(await cmp(t))]);
  ok('the comparison says why he projects 0', said.every(([t, x]) => x === OUT.includes(t)), JSON.stringify(said)); ok('tags: no page error', !errs.length, errs.join(' | ')); await page.close();
}
{
  const { page, errs } = await open(1280), FX = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/extras.json'), 'utf8')).rows;
  const got = JSON.parse(await ev(page, `JSON.stringify(${JSON.stringify(FX)}.map(x => [projOff(x.line, x.sc, x.pos), projOff(x.line, x.sc, x.pos, true), projPts(x.line, x.sc)]))`));
  const gap = i => Math.max(...FX.map((x, k) => Math.abs(got[k][i] - x[i ? 'ros' : 'week'])));
  ok(`extras: ${FX.length} lines score as on the redraft site, this week and rest of season`, gap(0) < 1e-4 && gap(1) < 1e-4, `${gap(0)} ${gap(1)}`);
  ok('failure injection: Sleeper\'s own first downs give other numbers', FX.filter((x, k) => Math.abs(got[k][2] - x.week) > 0.5).length >= 6);
  // through the page: a receiver Sleeper gives 10 first downs, in a league that pays a point for each (0.0236 a yard + 0.2079 a catch = 3.14), and one that pays 3 for 100 yards
  const sl = { ...SLP, 9002: P('WR', { ...WR, pts_ppr: 17, rec_fd: 10 }) }; await set(page, doc(), sl);
  const FD = '{ ...STATS_STD_SC, rec_fd: 1 }', a = await proj(page, 9002), b = await proj(page, 9002, FD), c = await proj(page, 9002, '{ ...STATS_STD_SC, bonus_rec_yd_100: 3 }');
  ok('extras: standard scoring is as it was', near(a.sl, 17) && near(a.v, 15.8), JSON.stringify(a));
  ok('extras: a point a first down adds 3.1, not Sleeper\'s 10', near(b.sl, 17 + 80 * 0.0236 + 6 * 0.2079) && near(b.v, b.sl - 1.2), JSON.stringify(b));
  ok('extras: 3 points for 100 yards count by his chance of getting there', near(c.sl, 17 + 3 / (1 + Math.exp(13.521 - 2.842 * Math.log(80)))), JSON.stringify(c));
  const ros = await ev(page, `[csRate({ pos: 'WR', pg: [6, 80, 0.5] }, ['rec', 'rec_yd', 'rec_td'], STATS_STD_SC), csRate({ pos: 'WR', pg: [6, 80, 0.5] }, ['rec', 'rec_yd', 'rec_td'], ${FD})]`);
  ok('extras: the Cheat Sheet\'s later weeks count first downs too', near(ros[0], 17) && near(ros[1], 20.14), JSON.stringify(ros));
  const g = await ev(page, `[statsPoints({ rec: 7, cy: 90, ctd: 2, cfd: 6 }, 'WR', { rec_fd: 1 }), statsPoints({ car: 18, ry: 70, rtd: 1, rfd: 5, rec: 2, cy: 12, cfd: 1 }, 'RB', { rush_fd: 0.5, rec_fd: 1 }), statsPoints({ py: 250, ptd: 3, pfd: 14 }, 'QB', { pass_fd: 0.5 }),
    statsPoints({ pfd: 14, ptd: 3, rfd: 2, rtd: 1 }, 'QB', { bonus_fd_qb: 1 }), statsPoints({ cfd: 6, ctd: 2, rfd: 1 }, 'WR', { bonus_fd_wr: 1, bonus_fd_te: 5 }), statsPoints({ cy: 205 }, 'WR', { bonus_rec_yd_100: 3 }), statsPoints({ cy: 205 }, 'WR', { bonus_rec_yd_100: 3, bonus_rec_yd_200: 5 }),
    statsPoints({ car: 20 }, 'RB', { bonus_rush_att_20: 2 }), statsPoints({ car: 19 }, 'RB', { bonus_rush_att_20: 2 }), statsPoints({ cmp: 25 }, 'QB', { bonus_pass_cmp_25: 1 }), statsPoints({ rtd: 2 }, 'QB', { bonus_rush_td_qb: 1 }), statsPoints({ rtd: 2 }, 'RB', { bonus_rush_td_qb: 1 })]`);
  ok('finished games: first downs, position and count bonuses as Sleeper scores them', JSON.stringify(g) === JSON.stringify([4, 3, 5.5, 12, 5, 0, 5, 2, 0, 1, 2, 0]), JSON.stringify(g));
  ok('extras: no page error', !errs.length, errs[0]); await page.close();
}
await browser.close(); srv.close();
console.log(`## Projections: the learned mix\n\n${passes.map(p => `- ${p}`).join('\n')}\n${fails.length ? `\n**${fails.length} failed**\n\n${fails.map(f => `- ${f}`).join('\n')}` : `\nAll ${passes.length} checks passed.`}`);
process.exit(fails.length ? 1 : 0);
