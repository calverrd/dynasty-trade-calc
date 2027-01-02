// Scout & Waivers audit fixes (Dec 18, Gemini SC-A1 to SC-A5). Headless Chromium on the made-up league (fixture.mjs) at
// 1280 and 390; each check fails on the page before its fix (14 failures on 7f10c3e's parent):
//   SC-A1 the injury fill-ins' retry counter counts and stops at 20
//   SC-A2 the Young players live-odds text: settled "hit", a QB who sat "from pre-draft odds", "another ... (hit as rookie)"
//   SC-A3 the fluke test's TD share doesn't move with league scoring
//   SC-A4 New look Depth Charts, By team: My teams / Available filter the teams shown
//   SC-A5 (page source) one inactive chip on a waiver row, not two
//   SC-B1 to SC-B6 (Dec 21) injuries at every position in "Starts for you", the injured-starters strip, waiver rows and riser cards
//   SC-C1 to SC-C7 (Dec 23) "Starts for you" needs this week's projections to agree (it went by redraft value alone); C1, C2, C4, C5 and C7 fail before the fix
//   SC-D1 to SC-D4 (Dec 23) a riser the Weekly Report wrote no note for is a BUY on Scout and the player card, however few points he's expected to score (WATCH under 8 until the accuracy list, Dec 31 2026)
//   SC-E1 (Dec 29) Depth Charts: a hurt player with a trade value or an owner is listed past the fourth name ("also out"); fails before the fix
//   SC-E2 (Dec 29, Gemini) ... and the hurt receivers Sleeper lists without a side (LWR / RWR / SWR), whom data/depth-chart.json left out: the builder's list `off`, and the page
// The server / league harness is check_se_roster.mjs's. Tailwind: live from the CDN in Actions; offline, OFFLINE=1 (and
// optionally TW_JS=<a Tailwind browser build>).
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] [OFFLINE=1 TW_JS=<file>] node tests/site/check_scout_audit.mjs [repo root] [--index <page>]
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

// SC-E2, the file: made-up men through the real builder (scripts/update-ktc.mjs; importing it runs nothing)
{ const { buildDepthChart } = await import('file://' + path.join(ROOT, 'scripts/update-ktc.mjs'));
  const m = (n, pos, slot, o, inj, more = {}) => ({ full_name: n, position: pos, team: 'AAA', active: true, depth_chart_position: slot, depth_chart_order: o, injury_status: inj, ...more });
  const c = buildDepthChart({ 1: m('On The Chart', 'WR', 'LWR', 1, null), 2: m('Hurt On It', 'WR', 'SWR', 5, 'IR'), 3: m('No Side', 'WR', null, 8, 'IR', { gsis_id: ' 00-1 ' }), 4: m('Returner', 'WR', 'KR', 9, 'Out'), 5: m('No Order', 'WR', null, null, 'Out'), 6: m('Healthy No Side', 'WR', null, 7, null), 7: m('Questionable', 'WR', null, 6, 'Questionable'),
    8: m('Listed IR', 'TE', null, 4, null, { status: 'Injured Reserve' }), 9: m('No Team', 'WR', null, 3, 'IR', { team: null }), 10: m('Not Active', 'WR', null, 3, 'IR', { active: false }), 11: m('A Kicker', 'K', null, 1, 'IR') }, new Map([['4', '00-4']]));
  ok('SC-E2 the file: the hurt men without a spot are in a list of their own, in order, with their position', JSON.stringify(c.off) === JSON.stringify({ AAA: [['8', 'Listed IR', 'TE', 4, 'IR', ''], ['3', 'No Side', 'WR', 8, 'IR', '00-1'], ['4', 'Returner', 'WR', 9, 'Out', '00-4'], ['5', 'No Order', 'WR', 99, 'Out', '']] }), JSON.stringify(c.off));
  ok('SC-E2 the file: the charts themselves are what they were', JSON.stringify(c.teams) === JSON.stringify({ AAA: [['1', 'On The Chart', 'LWR', 1, '', ''], ['2', 'Hurt On It', 'SWR', 5, 'IR', '']] }) && c.count === 2, JSON.stringify(c.teams)); }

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
// (Dec 21) weeks still to come are dated ahead of today, from Week 16 on at the latest: with every game in September the page rightly
// reads the season as over and drops the weekly fill-ins
{ const base = Math.min(lastW, 15); SCHED.forEach(g => { if (g.week > base) { g.date = new Date(Date.now() + (7 * (g.week - base) - 3) * 864e5).toISOString().slice(0, 10); g.status = 'pre_game'; } }); }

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
  // SC-E1 (Dec 29): a hurt player who matters isn't cut off at the fourth name. Made-up rooms: AAA three healthy backs, then six hurt ones as Sleeper drops them down its list;
  // BBB one back; CCC a starter past 26.5, a hurt backup, then a free healthy one (the handcuff); DDD four healthy backs of other teams' and a hurt free agent; EEE the same four and a hurt one of mine,
  // so each of the two filters has a team it can only find by the men also out
  const e1 = await ev(page, `(() => { const C0 = DC.data, F0 = { ...DC }, tab = st.tab; const rb = P.filter(p => p && !p.pick && p.pos === 'RB' && sidOf(p) && V[p.id] > 0).sort((a, b) => V[b.id] - V[a.id]);
    const free = rb.filter(p => !OWN[p.id] && !SID_OWNER[sidOf(p)]), mine = rb.filter(p => OWN[p.id] === ME), theirs = rb.filter(p => OWN[p.id] && OWN[p.id] !== ME).slice(0, 4), top = free[0], low = free[free.length - 1], held = mine.filter(p => top && V[p.id] !== V[top.id] && V[p.id] !== V[low.id]).pop();   // three different values: two men on the same one have no order
    if (!top || !low || !held || theirs.length < 4 || top === low) return { skip: 'players' };
    const row = (sid, n, o, inj) => ({ sid: String(sid), n, slot: 'RB', o, inj: inj || '', gid: 'g' + sid }), own0 = SID_OWNER.zz7, own8 = SID_OWNER.zz8;
    const old = P.find(p => p && !p.pick && p.pos === 'RB' && Number(p.age) >= 26.5 && sidOf(p)); if (!old) return { skip: 'an older back' };
    SID_OWNER.zz7 = SID_OWNER.zz8 = ME;   // on my roster, in no value list
    DC.data = { updatedAt: '', teams: { AAA: [row('zz1', 'Healthy One', 1), row('zz2', 'Healthy Two', 2), row('zz3', 'Healthy Three', 3), row('zz9', 'Nobody Listed', 4, 'IR'), row(sidOf(low), 'Low Value', 5, 'IR'), row(sidOf(held), 'On My Roster', 6, 'Out'), row(sidOf(top), 'Top Value', 7, 'Out'), row('zz7', 'Mine No Value', 8, 'PUP')],
      BBB: [row('zz4', 'Only Back', 1)], CCC: [row(sidOf(old), 'Old Starter', 1), row('zz5', 'Hurt Backup', 2, 'Out'), row('zz6', 'The Handcuff', 3)], DDD: [...theirs.map((p, i) => row(sidOf(p), 'Theirs ' + i, i + 1)), row(sidOf(free[1]), 'Hurt Free Agent', 5, 'IR')], EEE: [...theirs.map((p, i) => row(sidOf(p), 'Theirs ' + i, i + 1)), row('zz8', 'Mine At Five', 5, 'Out')] } };
    switchTab('scout'); scApply('depth'); DC.nlInit = true; DC.pos = 'RB'; const el = document.getElementById('stashList');
    const read = (view, f) => { DC.view = view; DC.team = 'ALL'; DC.f = f; renderDepthCharts(); return { t: el.innerText.replace(/\\s+/g, ' '), ns: [...el.querySelectorAll('button[title]')].map(b => b.textContent), mag: [...el.querySelectorAll('span')].filter(x => x.firstChild && x.firstChild.nodeType === 3 && x.firstChild.data.startsWith('🧲')).map(x => x.querySelector('button').textContent), w: el.clientWidth, wide: Math.max(document.documentElement.scrollWidth - innerWidth, el.scrollWidth - el.clientWidth) }; };
    const r = { pos: read('pos', 'all'), team: read('team', 'all'), mine: read('pos', 'mine'), mineTeam: read('team', 'mine'), avail: read('pos', 'avail'), availTeam: read('team', 'avail'), cuff: read('pos', 'cuff'), hv: V[held.id], lv: V[low.id], tv: V[top.id] };
    const ow = owners; owners = []; renderDepthCharts(); r.none = el.innerText.replace(/\\s+/g, ' '); owners = ow;
    if (own0 === undefined) delete SID_OWNER.zz7; else SID_OWNER.zz7 = own0; if (own8 === undefined) delete SID_OWNER.zz8; else SID_OWNER.zz8 = own8; Object.assign(DC, F0); DC.data = C0; renderDepthCharts(); switchTab(tab); return r; })()`);
  if (e1.skip) notes.push(`${width}: SC-E1 skipped (${e1.skip})`);
  else { const hurt = [['On My Roster', e1.hv], ['Low Value', e1.lv], ['Top Value', e1.tv]].sort((a, b) => b[1] - a[1]).map(x => x[0]), want = ['Healthy One', 'Healthy Two', 'Healthy Three', ...hurt, 'Mine No Value'], upTo = L => L.slice(0, L.indexOf('Only Back'));
    ok(`${width}: SC-E1 by position: healthy first, then the hurt by trade value, and nobody with a value or an owner cut off`, JSON.stringify(upTo(e1.pos.ns)) === JSON.stringify(want) && new Set([e1.hv, e1.lv, e1.tv]).size === 3, JSON.stringify([e1.pos.ns, want]));
    ok(`${width}: SC-E1 by team: the same players`, JSON.stringify([...e1.team.ns].sort()) === JSON.stringify([...e1.pos.ns].sort()) && /also out/i.test(e1.team.t), JSON.stringify(e1.team.ns));
    ok(`${width}: SC-E1 a hurt man worth nothing and on no roster stays off past the fourth`, !e1.pos.ns.includes('Nobody Listed') && /also out/i.test(e1.pos.t), JSON.stringify(e1.pos.ns));
    ok(`${width}: SC-E1 My teams finds the team by a hurt player past the fourth`, [e1.mine, e1.mineTeam].every(x => x.ns.includes('Mine At Five') && x.ns.includes('On My Roster') && !x.ns.includes('Only Back') && !x.ns.includes('Hurt Free Agent')), JSON.stringify([e1.mine.ns, e1.mineTeam.ns]));
    ok(`${width}: SC-E1 Available does too`, [e1.avail, e1.availTeam].every(x => x.ns.includes('Hurt Free Agent') && !x.ns.includes('Mine At Five')), JSON.stringify([e1.avail.ns, e1.availTeam.ns]));
    ok(`${width}: SC-E1 the magnet is on the first healthy back behind the starter, not on the hurt one between them`, JSON.stringify(e1.cuff.mag) === '["The Handcuff"]' && JSON.stringify(e1.pos.mag) === '["The Handcuff"]', JSON.stringify([e1.cuff.mag, e1.pos.mag]));
    ok(`${width}: SC-E1 on screen, and nothing runs off the side`, [e1.pos, e1.team].every(x => x.w > 200 && x.wide <= 0), JSON.stringify([e1.pos.w, e1.pos.wide, e1.team.w, e1.team.wide]));
    ok(`${width}: SC-E1 the footnote speaks of your league only when there is one`, /has a trade value or is on a roster in your league/.test(e1.pos.t) && /has a trade value\./.test(e1.none) && !/roster in your league/.test(e1.none), e1.none.slice(-420)); }
  // SC-E2, the page: the file is served with made-up rooms and read by the page's own loader. AAA has four healthy receivers, one hurt on the chart and four hurt men without a side (one worth the most, one on
  // my roster, one worth nothing, and a tight end); BBB one healthy receiver and one such man of mine
  const e2 = await ev(page, `(async () => { const F0 = { ...DC }, tab = st.tab, of = window.fetch; const wr = P.filter(p => p && !p.pick && p.pos === 'WR' && sidOf(p) && V[p.id] > 0).sort((a, b) => V[b.id] - V[a.id]), theirs = wr.filter(p => OWN[p.id] && OWN[p.id] !== ME), free = wr.filter(p => !OWN[p.id] && !SID_OWNER[sidOf(p)]);
    if (theirs.length < 6 || !free.length) return { skip: 'receivers' }; const own0 = SID_OWNER.zz7; SID_OWNER.zz7 = ME; const s = i => sidOf(theirs[i]);
    const file = { updatedAt: '2026-12-29T00:00:00Z', cols: ['sid', 'n', 'slot', 'o', 'inj', 'gid'], teams: { AAA: [[s(2), 'Left One', 'LWR', 1, '', 'g1'], [s(3), 'Right One', 'RWR', 2, '', 'g2'], [s(4), 'Slot One', 'SWR', 3, '', 'g3'], [s(5), 'Left Two', 'LWR', 4, '', 'g4'], [s(1), 'Hurt On The Chart', 'LWR', 7, 'IR', 'g5'], ['zzt', 'The Tight End', 'TE', 1, '', 'g6']], BBB: [['zz1', 'Only Receiver', 'LWR', 1, '', 'g7']], CCC: [['zz2', 'Another', 'SWR', 1, '', 'g8']] },
      off: { AAA: [['zz9', 'Worth Nothing', 'WR', 6, 'IR', 'g9'], [s(0), 'Worth The Most', 'WR', 8, 'IR', 'g10'], ['zzu', 'Hurt Tight End', 'TE', 9, 'Out', 'g12']], BBB: [['zz7', 'Mine No Side', 'WR', 9, 'IR', 'g11']] } };
    window.fetch = (u, o) => (/depth-chart\.json/.test(String(u)) ? Promise.resolve(new Response(JSON.stringify(file))) : of(u, o)); DC.data = null; DC.loading = false; DC.err = ''; switchTab('scout'); scApply('depth'); dcLoad(); for (let i = 0; i < 40 && !DC.data; i++) await new Promise(r => setTimeout(r, 50)); window.fetch = of;
    DC.nlInit = true; DC.pos = 'WR'; const el = document.getElementById('stashList'), read = (view, f) => { DC.view = view; DC.team = 'ALL'; DC.f = f; renderDepthCharts(); return { t: el.innerText.replace(/\\s+/g, ' '), ns: [...el.querySelectorAll('button[title]')].map(b => b.textContent), wr: [...el.querySelectorAll('td, span')].filter(x => x.textContent.trim() === 'WR').length, wide: Math.max(document.documentElement.scrollWidth - innerWidth, el.scrollWidth - el.clientWidth) }; };
    const r = { pos: read('pos', 'all'), team: read('team', 'all'), mine: read('pos', 'mine'), mineTeam: read('team', 'mine') }; DC.pos = 'TE'; r.te = read('pos', 'all'); DC.pos = 'WR'; read('team', 'all');
    let card = null; const keep = openStatsCard; openStatsCard = a => { card = a; }; const b = el.querySelector('[data-dcgid="g11"]'); if (b) b.click(); openStatsCard = keep; r.card = card; r.teams = JSON.stringify(Object.keys(DC.data.teams).map(t => DC.data.teams[t].length));
    if (own0 === undefined) delete SID_OWNER.zz7; else SID_OWNER.zz7 = own0; Object.assign(DC, F0); renderDepthCharts(); switchTab(tab); return r; })()`);
  if (e2.skip) notes.push(`${width}: SC-E2 skipped (${e2.skip})`);
  else {
    ok(`${width}: SC-E2 by position: the healthy four, then the hurt by trade value, with and without a side; one worth nothing stays off`, JSON.stringify(e2.pos.ns) === JSON.stringify(['Left One', 'Right One', 'Slot One', 'Left Two', 'Worth The Most', 'Hurt On The Chart', 'Only Receiver', 'Mine No Side', 'Another']), JSON.stringify(e2.pos.ns));
    ok(`${width}: SC-E2 by team: receivers without a side get a line of their own, a tight end his position's, and a team without any has no such line`, JSON.stringify(e2.team.ns) === JSON.stringify(['Left One', 'Left Two', 'Hurt On The Chart', 'Right One', 'Slot One', 'The Tight End', 'Hurt Tight End', 'Worth The Most', 'Only Receiver', 'Mine No Side', 'Another']) && e2.team.wr === 2, JSON.stringify([e2.team.ns, e2.team.t]));
    ok(`${width}: SC-E2 My teams finds a team by such a man, both ways`, [e2.mine, e2.mineTeam].every(x => x.ns.includes('Mine No Side') && !x.ns.includes('Left One') && !x.ns.includes('Another')), JSON.stringify([e2.mine.ns, e2.mineTeam.ns]));
    ok(`${width}: SC-E2 other positions keep their own (the hurt tight end behind the healthy one), his name opens his card, nothing runs off the side`, JSON.stringify(e2.te.ns) === '["The Tight End","Hurt Tight End"]' && e2.card && e2.card.gid === 'g11' && e2.card.pos === 'WR' && e2.card.team === 'BBB' && [e2.pos, e2.team].every(x => x.wide <= 0), JSON.stringify([e2.te.ns, e2.card, e2.pos.wide, e2.team.wide])); }
  // SC-B1 to SC-B6 (Dec 21): injuries and notes. Players come from the made-up league; statuses are set here
  const b1 = await ev(page, `(() => { const D0 = DEPTH, V0 = {}; DEPTH = { updatedAt: '', teams: {}, out: {}, inj: { 'w1': ['Out', '', ''], 'w2': ['Doubtful', '', ''], 'w3': 'Out' } };
    const r = ['w1', 'w2', 'w3', 'w4'].map(s => weeklyInj({ sid: s })); DEPTH = D0; return r; })()`);
  ok(`${width}: SC-B1 weeklyInj reads Out / Doubtful at every position`, JSON.stringify(b1) === JSON.stringify(['Out', 'Doubtful', 'Out', '']), JSON.stringify(b1));
  // SC-B2: a free agent who starts for you doesn't when he is ruled out
  // (Dec 24) on value alone, as when the projections don't load: with them in or still on their way, the first free agent on that day's list did or didn't make this week's lineup
  const b2 = await ev(page, `(() => { const D0 = DEPTH, J0 = { ...PROJ }, U = usageMap(); if (!U) return { skip: 1 }; DEPTH = { updatedAt: '', teams: {}, out: {}, inj: {} }; PROJ.doc = null; PROJ.err = 'down';
    const fa = P.filter(p => p && !p.pick && !OWN[p.id] && ['QB', 'WR', 'TE'].includes(p.pos) && sidOf(p)); const q = fa[0], r0 = q.rdv, t0 = q.team; q.rdv = 1e6; if (!q.team) q.team = 'KC';
    const u0 = U.get(sidOf(q)); U.set(sidOf(q), { pos: q.pos, last: { g: 3, xg: 3, xfpg: 20, hasX: true }, prior: null, lastW: 99, maxW: 99 });
    const lab = () => (lineupFit([q], U).get(q.id) || {}).label || ''; const a = lab(); DEPTH.inj[sidOf(q)] = ['Out', '', '']; const b = lab();
    q.rdv = r0; q.team = t0; u0 ? U.set(sidOf(q), u0) : U.delete(sidOf(q)); DEPTH = D0; Object.assign(PROJ, J0); return { a, b }; })()`);
  ok(`${width}: SC-B2 a free agent ruled out isn't "Starts for you"`, b2.skip || (/^Starts for you/.test(b2.a) && b2.b === 'Starts once healthy'), JSON.stringify(b2));
  // SC-B3: a starter hurt this week whose rest-of-season value went to 0 still shows in the strip; one gone since long ago doesn't
  // (Dec 24) the starter tested has someone of worth behind him at his position: a team's only quarterback stays its starter at 0 too, and is out there
  // (Dec 23) the depth-chart file's real tags are left out: Jalen Hurts, on this made-up team, went on IR at 0 value and took the QB slot of the starter being tested
  const b3 = await ev(page, `(() => { const D0 = DEPTH, C0 = DC.data, U = usageMap(), tab = st.tab; if (!U || !HAS_RDV()) return { skip: 1 }; DEPTH = { updatedAt: '', teams: {}, out: {}, inj: {} }; if (C0) DC.data = { ...C0, teams: {} };
    const on = solveLineup(ppActive(), ppVal).filled.map(f => f.id), s = on.find(i => P[i] && P[i].rdv > 0 && sidOf(P[i]) && ppActive().some(j => !on.includes(j) && P[j].pos === P[i].pos && P[j].rdv > 0)), p = P[s], r0 = p.rdv, u0 = U.get(sidOf(p)); st.tab = 'scout';
    const set = lastW => U.set(sidOf(p), { pos: p.pos, last: { g: 3, xg: 3, xfpg: 60, hasX: true }, prior: null, lastW, maxW: 15 });
    set(15); renderInjuryAlert(); const n0 = SC_NL.inj; p.rdv = 0; DEPTH.inj[sidOf(p)] = ['Out', '', '']; renderInjuryAlert(); const n1 = SC_NL.inj; set(5); renderInjuryAlert(); const n2 = SC_NL.inj;
    p.rdv = r0; u0 ? U.set(sidOf(p), u0) : U.delete(sidOf(p)); DEPTH = D0; DC.data = C0; st.tab = tab; return { n0, n1, n2 }; })()`);
  ok(`${width}: SC-B3 a starter just ruled out counts, even at 0 rest-of-season value; one out since Week 5 doesn't`, b3.skip || (b3.n1 === b3.n0 + 1 && b3.n2 === b3.n0), JSON.stringify(b3));
  // SC-B4: the waiver rows: status chip, the note, no role chip on IR
  const b4 = await ev(page, `(() => { const D0 = DEPTH, tab = st.tab; DEPTH = { updatedAt: '', teams: {}, out: {}, inj: {} }; switchTab('scout'); st.waiverPos = 'WR'; renderScout();
    const id = Number(document.querySelector('#waiverBody [data-player]').dataset.player), row = () => { const b = document.querySelector('#waiverBody [data-player="' + id + '"]'); return b ? b.closest('tr').textContent.replace(/\\s+/g, ' ') : ''; };
    const a = row(); INJ_SRC = null; DEPTH.out[sidOf(P[id])] = 'IR'; DEPTH.inj[sidOf(P[id])] = ['IR', '', '']; renderScout(); const b = row(), all = document.getElementById('waiverBody').textContent;
    DEPTH = D0; INJ_SRC = null; st.waiverPos = 'ALL'; renderScout(); switchTab(tab); return { a, b, flex: /Immediate flex/.test(all) }; })()`);
  ok(`${width}: SC-B4 a hurt free agent wears his status, and no role word`, / IR/.test(b4.b) && !/ IR/.test(b4.a) && !/Strong role|New starter|Bigger role/.test(b4.b), JSON.stringify(b4).slice(0, 400));
  ok(`${width}: SC-B4 nobody is an "Immediate flex" on dynasty value alone`, !b4.flex);
  // SC-B5: the riser card: Out has no points number, IR isn't a buy
  const b5 = await ev(page, `(() => { const D0 = DEPTH, R0 = SCOUT_RPT, T0 = SCOUT_RPT_TRIED, p = P.find(q => q && !q.pick && !q.alt && q.pos === 'WR' && OWN[q.id] && OWN[q.id] !== ME && V[q.id] > 0 && sidOf(q));
    DEPTH = { updatedAt: '', teams: {}, out: {}, inj: {} }; SCOUT_RPT_TRIED = true; const m = { n: p.name, pos: 'WR', tm: p.team, now: 80, was: 50, exp: 13.5, why: [], log: [] };
    SCOUT_RPT = { ed: { recap: 14, up: [m], hot: [], cold: [], graded: {} }, art: { notes: { [p.name]: { tag: 'BUY', t: 'Role score 50 to 80. Plan on about 13.5 a game.' } } } };
    const card = () => { renderBuySell(); return document.querySelector('[data-bscard="buy"]').textContent.replace(/\\s+/g, ' '); };
    const a = card(); DEPTH.inj[sidOf(p)] = ['Out', '', '']; const b = card(); DEPTH.out[sidOf(p)] = 'IR'; const c = card(); DEPTH = D0; SCOUT_RPT = R0; SCOUT_RPT_TRIED = T0; try { renderBuySell(); } catch (e) { /* */ } return { a, b, c }; })()`);
  ok(`${width}: SC-B5 healthy riser: expect 13.5, and his role score`, /Expect 13\.5 PPG next/.test(b5.a) && /Role score 50 → 80/.test(b5.a), b5.a.slice(-260));
  ok(`${width}: SC-B5 riser ruled out: no points number, still a buy`, /Out now/.test(b5.b) && !/13\.5/.test(b5.b) && /BUY/.test(b5.b), b5.b.slice(-260));
  ok(`${width}: SC-B5 riser on IR: INJURY, no Offer`, /INJURY/.test(b5.c) && !/Offer →/.test(b5.c) && !/13\.5/.test(b5.c), b5.c.slice(-260));
  // SC-B6: the next healthy back is never a Doubtful one (League's handcuffs, the Contender handcuff boost)
  const b6 = await ev(page, `(() => { const D0 = DEPTH, rb = P.filter(q => q && !q.pick && q.pos === 'RB' && sidOf(q)).slice(0, 3), e = (q, o, inj) => ({ sid: sidOf(q), n: q.name, o, inj });
    DEPTH = { updatedAt: '', out: {}, inj: {}, teams: { ZZZ: [e(rb[0], 1, ''), e(rb[1], 2, 'Doubtful'), e(rb[2], 3, '')] } }; const b = backfields(); DEPTH = D0; return [b[0] && b[0].rb2.sid, sidOf(rb[2])]; })()`);
  ok(`${width}: SC-B6 a Doubtful back is skipped`, b6[0] === b6[1], JSON.stringify(b6));
  // SC-C1 to SC-C7: one free agent, with a redraft value (rdv) and a projection made up here; everyone on the roster is projected 10
  const c = await ev(page, `(() => { const D0 = DEPTH, U = usageMap(); if (!U) return { skip: 1 }; DEPTH = { updatedAt: '', teams: {}, out: {}, inj: {} };
    const keep = { ...PROJ }, cs0 = csData, rs0 = renderScoutTab, r1 = { ...ROSP }, wk = waiverWeekInfo(), W = wk.week, tab = st.tab, okTm = [...new Set(P.filter(p => p && p.team).map(p => teamKey(p.team)))].find(x => x && x !== 'FA' && !wk.bye.has(x) && !wk.begun.has(x));
    const q = P.find(p => p && !p.pick && !OWN[p.id] && p.pos === 'WR' && sidOf(p)), r0 = q.rdv, t0 = q.team, u0 = U.get(sidOf(q)); q.team = okTm; U.set(sidOf(q), { pos: q.pos, last: { g: 3, xg: 3, xfpg: 20, hasX: true }, prior: null, lastW: 99, maxW: 99 });
    const row = (p, x) => ({ player: { position: p.pos }, team: okTm, stats: { rec_yd: 10 * x, pts_ppr: x } });
    const set = (rdv, x, w = W) => { q.rdv = rdv; PROJ.doc = { season: scoutSeason(), week: w, p: {}, blend: {} }; PROJ.wk = w; PROJ.err = ''; PROJ.loading = false; PROJ.sl = {}; (T[ME].ids || []).forEach(id => { if (P[id]) PROJ.sl[sidOf(P[id])] = row(P[id], 10); }); if (x != null) PROJ.sl[sidOf(q)] = row(q, x); };
    const lab = () => (lineupFit([q], U).get(q.id) || {}).label || ''; const o = { W };
    set(1e6, 1); o.c1 = lab(); set(1, 30); o.c2 = lab(); set(1e6, 30); o.c3 = lab(); set(1e6, null); o.c4 = lab();
    set(1e6, 30); const doc = PROJ.doc; PROJ.doc = null; PROJ.loading = true; o.c5 = lab(); let n = 0; renderScoutTab = () => { n++; }; st.tab = 'scout'; PROJ.doc = doc; PROJ.loading = false; projRerender(); projRerender(); o.c5n = n; renderScoutTab = rs0; st.tab = tab; o.c5b = lab();
    PROJ.doc = null; PROJ.err = 'down'; o.c6 = lab();
    const later = x => { csData = () => ({ weeks: [W - 1, W], rows: { QB: [], RB: [], TE: [], WR: [{ sid: sidOf(q), by: { [W - 1]: 30 - x, [W]: x } }].concat((T[ME].ids || []).filter(id => P[id]).map(id => ({ sid: sidOf(P[id]), by: { [W - 1]: 10, [W]: 10 } }))) } }); ROSP.doc = { players: {} }; set(1e6, 30 - x, W - 1); return lab(); };
    o.c7a = later(30); o.c7b = later(1);
    csData = cs0; Object.assign(ROSP, r1); Object.assign(PROJ, keep); q.rdv = r0; q.team = t0; u0 ? U.set(sidOf(q), u0) : U.delete(sidOf(q)); DEPTH = D0; return o; })()`), cs = JSON.stringify(c), starts = x => /^Starts for you/.test(x);
  ok(`${width}: SC-C1 the most valuable man on waivers, projected below everyone he'd replace: no tag`, c.skip || c.c1 === '', cs);
  ok(`${width}: SC-C2 little value, the best projection this week: this week's fill-in`, c.skip || new RegExp(`^Wk ${c.W} fill-in`).test(c.c2), cs);
  ok(`${width}: SC-C3 both: "Starts for you"`, c.skip || starts(c.c3), cs);
  ok(`${width}: SC-C4 no projection this week: no tag`, c.skip || c.c4 === '', cs);
  ok(`${width}: SC-C5 projections still loading: no tag yet, one redraw when they're in, then the tag`, c.skip || (c.c5 === '' && c.c5n === 1 && starts(c.c5b)), cs);
  ok(`${width}: SC-C6 projections that didn't load: by value, as before`, c.skip || starts(c.c6), cs);
  ok(`${width}: SC-C7 the projections are a week behind the pickup: the Cheat Sheet's number for the coming week decides`, c.skip || (starts(c.c7a) && c.c7b === ''), cs);
  // SC-D: one riser on another roster; expect next, the late check and the note made up here
  const d = await ev(page, `(() => { const D0 = DEPTH, R0 = SCOUT_RPT, T0 = SCOUT_RPT_TRIED, p = P.find(q => q && !q.pick && !q.alt && q.pos === 'WR' && OWN[q.id] && OWN[q.id] !== ME && V[q.id] > 0 && sidOf(q));
    DEPTH = { updatedAt: '', teams: {}, out: {}, inj: {} }; SCOUT_RPT_TRIED = true;
    const at = (exp, late, note) => { const m = { n: p.name, pos: 'WR', tm: p.team, now: 44, was: 20, exp, why: [], log: [], late }; SCOUT_RPT = { ed: { recap: 14, up: [m], hot: [], cold: [], graded: { late: { off_beat: 40, clean_beat: 70 } } }, art: { notes: note ? { [p.name]: note } : {} } };
      renderBuySell(); const c = document.querySelector('[data-bscard="buy"]'), b = c.querySelector('[data-player="' + p.id + '"]'); let r = b; while (r && !/items-start justify-between|items-center justify-between gap-2 min-h/.test(r.className)) r = r.parentElement;
      const t = r ? r.textContent.replace(/\\s+/g, ' ') : ''; return { tag: (t.match(/WAIT A GAME|WATCH|HOLD|BUY/) || ['BUY'])[0], offer: /Offer →/.test(t), call: riserCall(m, p), n: SC_NL.buy, badge: (pmnSignalList(p) || []).map(x => String(x[0])).filter(x => /^ROLE RISER/.test(x)) }; };
    const o = { small: at(5.1), none: at(null), at8: at(8), just: at(7.9), off: at(5.1, { off: true, w: 14, snap: 20, snap_was: 60, role: 10, role_was: 40 }), old: at(5.1, null, { tag: 'WATCH', t: 'Role score 20 to 44.' }), hold: at(5.1, null, { tag: 'HOLD', t: 'Borrowed.' }), buy: at(13.5, null, { tag: 'BUY', t: 'Role score 20 to 44.' }) };
    DEPTH = D0; SCOUT_RPT = R0; SCOUT_RPT_TRIED = T0; try { renderBuySell(); } catch (e) { /* */ } return o; })()`), ds = JSON.stringify(d);
  ok(`${width}: SC-D1 a riser with no note, expected under 8: BUY, with Offer, counted; an old edition's WATCH too`, ['small', 'none', 'just', 'old'].every(k => d[k].call === 'BUY' && d[k].tag === 'BUY' && d[k].offer && d[k].n === 1), ds);
  ok(`${width}: SC-D2 expected 8 or more: still BUY, with Offer`, ['at8', 'buy'].every(k => d[k].call === 'BUY' && d[k].tag === 'BUY' && d[k].offer && d[k].n === 1), ds);
  ok(`${width}: SC-D3 a newest game that fell off is WAIT A GAME, and the report's own HOLD wins`, d.off.call === 'WAIT A GAME' && d.hold.call === 'HOLD', ds);
  ok(`${width}: SC-D4 the player card says the same`, d.small.badge[0] === 'ROLE RISER · BUY' && d.old.badge[0] === 'ROLE RISER · BUY' && d.at8.badge[0] === 'ROLE RISER · BUY', ds);
  // (Jan 2 2027, Gemini) six weeks after an edition its calls are over: here too, not only on the player card
  const old = await ev(page, `(() => { const e = SCOUT_RPT.ed, b = e.built, see = k => { const c = document.querySelector('[data-bscard="' + k + '"]'); return [c.querySelectorAll('[data-player]').length, c.textContent.replace(/\\s+/g, ' ')]; }, ks = ['buy', 'cold', 'hot'];
    st.scoutView = 'all'; renderBuySell(); const now = ks.map(see); e.built = new Date(Date.now() - 43 * 864e5).toISOString(); renderBuySell(); const then = ks.map(see); e.built = b; renderBuySell(); return { now, then, back: ks.map(see) }; })()`);
  ok(`${width}: an edition more than six weeks old calls nobody, and says why`, old.now.some(x => x[0] > 0) && old.then.every(x => x[0] === 0 && /more than six weeks old/.test(x[1])) && JSON.stringify(old.back) === JSON.stringify(old.now), JSON.stringify(old.then).slice(0, 300));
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
