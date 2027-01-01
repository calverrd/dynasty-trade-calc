// One made-up league season in a browser, for the checks that open the page in the middle of a season: check_firsts.mjs and check_odds.mjs (Jan 1 2027; taken out of check_firsts.mjs).
//   const { open, state, points, chances, close, J, LM } = await seasonPages(ROOT, { port, offline });
//   open(M, o)      the page with moments.mjs's league at moment M, no network; o: { set: what the saved league says about its draft, league: (league body, B) => void, dead: url => bool,
//                   late: url => ms to wait, width }. Gives { B, M, ctx, page, errs, ev, firsts, wait }; ev(code) runs in the page
//   state(S)        the league as the redraft engine reads it, built from Sleeper's rows (not from the page's own state)
//   points(S)       every player's points in the weeks left, from the Cheat Sheet's own rows
//   chances(S, yes) the redraft simulator run on them here, with the lineups or without
import http from 'http'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
import { buildMoment } from './moments.mjs';

const sleep = ms => new Promise(r => setTimeout(r, ms));
export const SLOTS = ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'];
export const KO = { w3: { now: '2026-09-22T18:00:00Z', week: 3 }, w10: { now: '2026-11-10T18:00:00Z', week: 10 }, w10f: { now: '2026-11-13T18:00:00Z', week: 10 }, w15: { now: '2026-12-15T18:00:00Z', week: 15 } };
const ELIG = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] };

export async function seasonPages(ROOT, { port, offline: OFF = false }) {
  const PORT = port, FILE = 'redraft/data/projections_ros.json';
  const { chromium } = await import(process.env.PW_MODULE || 'playwright'), LM = await import(pathToFileURL(path.join(ROOT, 'redraft/assets/js/engines/leagueMath.js')).href);
  const J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')), ROS = J('tests/site/fixtures/ros_w15.json');
  const srv = http.createServer((q, r) => {
    const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
    if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
    let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
    r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
  }).listen(PORT);
  const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});

  async function open(M, o = {}) {
    const B = buildMoment(ROOT, { type: 'regular', ...M }), ctx = await browser.newContext({ viewport: { width: o.width || 1280, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = [], dead = o.dead || (() => false);
    if (o.league) o.league(B.body[`/league/${B.L}`], B);
    const files = { [FILE]: () => ({ ...ROS, season: 2026, statsThroughWeek: M.week - 1 }) };
    await page.clock.setFixedTime(new Date(M.now)); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 220))); page.on('console', m => { if (m.type() === 'error' && !/Failed to load resource|net::ERR/.test(m.text())) errs.push(m.text().slice(0, 220)); });
    await page.addInitScript(([lg, set, slots]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots, me: 'Team1', qbValMode: 'auto', ...set }])); } catch (e) { /* */ } }, [B.L, o.set || {}, SLOTS]);
    const js = (route, x) => route.fulfill({ body: JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
    await page.route(/./, async route => { const url = route.request().url(), u = new URL(url), wait = o.late ? o.late(url) : 0;
      if (wait) await sleep(wait); if (dead(url)) return u.host.startsWith('localhost') ? route.fulfill({ status: 404, body: '' }) : route.abort();
      if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1), g = files[f] || B.files[f]; return g && fs.existsSync(path.join(ROOT, f)) ? js(route, g(J(f))) : route.continue(); }
      if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
      if (/api\.sleeper\.com/.test(u.host)) return js(route, B.sleeperProj(url));
      if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) return js(route, B.schedOf(+u.pathname.split('/').pop())); const b = B.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
      if (/fantasycalc/.test(u.host)) return route.fulfill({ status: 500, body: 'x' }); return route.fulfill({ body: '' }); });
    await page.goto(`http://localhost:${PORT}/index.html#calc`); const ev = s => page.evaluate(x => window.__ev(x), s);
    for (let i = 0; i < 40; i++) { try { if (await ev('owners.length') >= 12) break; } catch (e) { /* */ } await sleep(300); }
    const S = { B, M, ctx, page, errs, ev };
    /** This draft year's firsts by slot, as the page prices them. */
    S.firsts = () => ev(`Array.from({ length: owners.length }, (_, i) => { const p = P[PICK_LOOKUP[DRAFT_YEARS[0] + '_1_' + (i + 1)]]; return p && { id: p.id, k: p.k, f: p.f, line: p.line, end: p.end, ch: p.ch || null, rid: +Object.entries(SLOT_BY_RID).find(e => e[1] === i + 1)[0], v: V[p.id] }; })`);
    S.wait = async (want = true, ms = 20000) => { let f = null; for (const t = Date.now(); Date.now() - t < ms;) { f = await S.firsts(); if (f.every(p => p && (!!p.ch) === want)) break; await sleep(250); } await sleep(400); return S.firsts(); };
    return S;
  }

  /** The league as the redraft pages read it, from Sleeper's rows, its teams in the page's order (the simulator deals its luck in that order). */
  async function state(S) {
    const { B, M } = S, L = B.L, ros = B.body[`/league/${L}/rosters`], lg = B.body[`/league/${L}`], end = lg.settings.playoff_week_start - 1, G = M.week - 1, count = {}; SLOTS.forEach(s => { count[s] = (count[s] || 0) + 1; });
    const ids = (await S.ev('owners.map(k => T[k].rid)')).map(Number), by = Object.fromEntries(ros.map(r => [r.roster_id, r])), pt = lg.settings.playoff_teams;
    return { syncedAt: 'x', currentWeek: G + 1, settings: { playoffs: { teams: pt, startWeek: end + 1, byes: 2 ** Math.ceil(Math.log2(pt)) - pt, weeks: 0 }, divisions: [], median: !!lg.settings.league_average_match, starterSlots: Object.entries(count).map(([slot, count]) => ({ slot, count, eligible: ELIG[slot] })) },
      teams: ids.map(id => ({ teamId: String(id), name: String(id), pf: by[id].settings.fpts, record: { wins: by[id].settings.wins, losses: by[id].settings.losses, ties: 0 }, roster: by[id].players, ir: [] })),
      matchups: Array.from({ length: end }, (_, i) => B.body[`/league/${L}/matchups/${i + 1}`].map(m => ({ week: i + 1, teamId: String(m.roster_id), matchupId: m.matchup_id, points: i < G ? m.points : 0 }))).flat() };
  }
  /** Every player's points in the weeks left, from the Cheat Sheet's own rows, as the redraft engine takes them. */
  const points = S => S.ev(`(() => { const D = csData(); return { inSeason: true, weeks: D.weeks, players: Object.fromEntries(['QB','RB','WR','TE'].flatMap(pos => D.rows[pos].map(r => [r.sid, { pos, weekly: r.by, had: r.had }]))) }; })()`);
  /** The chances worked out here, with or without the lineups: {roster id: [chance of slot 1, 2, …]}. draft: the order a final table leads to, first pick first (the table turned over, if none is given). */
  async function chances(S, lineups, draft = t => [...t].reverse()) {
    const st = await state(S); let strength = null; if (lineups) strength = LM.projectedStrength(st, S.D = await points(S));
    const r = LM.playoffOdds(st, { sims: await S.ev('PO_N'), strength, draft }); return { status: r.status, strength, at: Object.fromEntries(st.teams.map(t => [t.teamId, r.odds[t.teamId].slot || null])), place: Object.fromEntries(st.teams.map(t => [t.teamId, r.odds[t.teamId].at || null])) };
  }
  return { open, state, points, chances, J, LM, close: async () => { await browser.close(); srv.close(); } };
}
