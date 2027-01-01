// Every page at the moments of a season that break things (owner, Dec 21: "How do we still have so many bugs after these have
// been audited multiple times?" The audits ran on a normal week; these bugs only show while games are on, in the playoffs, or
// after the season). The site is loaded with its clock set to each moment (moments.mjs: made-up league, the real NFL
// schedule, every file and Sleeper answer as of then) and every tab is read. No network.
// Every moment, every tab: no page errors; no NaN / undefined / null / Infinity / Invalid Date on screen; nothing still "Loading";
// no file asked for more than 12 times (two parts of a page reloading over each other).
// League tab, by moment:
//   1. the week says Upcoming, In progress or Final as the NFL games stand   2. the lineup check never starts or benches a player
//   whose game has kicked off   3. win chances: each game's two add to 100, and a game with nobody left to play is won   4. byes,
//   knocked out and missed the playoffs are told apart   5. round-1 losers' round-2 games aren't "Playoffs R2"   6. title odds add to 100
//   and are there in every playoff week; after the final, the champion   7. a failed refresh keeps the scores
// Other pages, by moment: Scout stops weekly fill-ins after the league's last week; old projections and a finished schedule say
// so; Stats lists players from Week 2 on. DUMP the text and read it too: this only catches what it asks.
// One player card of each kind (owner, Dec 22 2026: this test never opened one): a current player, a draft pick, a past player, a prospect
// and a player with stats but no trade value, every tab of each, at every moment and with every failure. check_card.mjs checks their numbers.
// Failures: Sleeper down, matchups / schedule / brackets down, no projections file, last week's projections, each data file missing.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=] OFFLINE=1 [TW_CSS=] [ONLY=<moment,..>] [SHARD=1/2] [V=1: list passes too] [DUMP=<folder for each tab's text>] node tests/site/check_moments.mjs [root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment, forecast } from './moments.mjs';
import mf from './facts.mjs'; const TWO = mf.set('prospect') === 'two';   // the switch: the 2.0 pages are the pages, no longer called Beta
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8798), OFF = process.env.OFFLINE === '1', DUMP = process.env.DUMP || '', ONLY = (process.env.ONLY || '').split(',').filter(Boolean);
const FIX = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');   // the fixture's data come from this checkout, also when ROOT is an older one
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
// moments (Eastern = UTC - 5; weeks 2 and 8 are really UTC - 4, one hour doesn't change what's asked)
const MOMENTS = {
  'wk2-sun-mid': { now: '2026-09-20T19:30Z', week: 2, type: 'regular' }, 'wk8-thu-night': { now: '2026-10-30T02:30Z', week: 8, type: 'regular' },
  'wk10-sun-mid': { now: '2026-11-15T19:30Z', week: 10, type: 'regular' }, 'wk14-mon-night': { now: '2026-12-15T02:30Z', week: 14, type: 'regular' },
  'wk14-tue': { now: '2026-12-15T15:00Z', week: 14, type: 'regular' }, 'wk15-wed': { now: '2026-12-16T18:00Z', week: 15, type: 'regular' },
  'wk15-sun-mid': { now: '2026-12-20T19:30Z', week: 15, type: 'regular' }, 'wk15-mon-night': { now: '2026-12-22T02:30Z', week: 15, type: 'regular', field: 8 },
  'wk15-tue': { now: '2026-12-22T15:00Z', week: 15, type: 'regular' }, 'wk16-sun-mid': { now: '2026-12-27T19:30Z', week: 16, type: 'regular', field: 8 },
  'wk17-mon-night': { now: '2027-01-05T02:30Z', week: 17, type: 'regular' },
  // (Gemini, Dec 21) the last day of a championship week before its last game, and league shapes the ones above don't have
  'wk17-mon-noon': { now: '2027-01-04T21:00Z', week: 17, type: 'regular' }, 'wk18-sun-morn': { now: '2027-01-10T15:00Z', week: 18, type: 'regular', pws: 16 },
  'reseeded': { now: '2026-12-20T19:30Z', week: 15, type: 'regular', reseed: true }, 'two-week-rounds': { now: '2026-12-22T02:30Z', week: 15, type: 'regular', twoWeek: true },
  'toilet-bowl': { now: '2026-12-22T02:30Z', week: 15, type: 'regular', field: 8, div: true, rules: true, consol: true }, 'kicker-dst': { now: '2026-12-20T19:30Z', week: 15, type: 'regular', field: 8, kdef: true },
  'hurt-mid-game': { now: '2026-12-20T19:30Z', week: 15, type: 'regular', field: 8, hurt: true }, 'tied-playoff': { now: '2026-12-22T15:00Z', week: 15, type: 'regular', tie: true }, 'settled-playoff': { now: '2026-12-22T15:00Z', week: 15, type: 'regular', tie: 'settled' },
  'wk18-wed': { now: '2027-01-06T18:00Z', week: 18, type: 'regular' },
  'nfl-playoffs': { now: '2027-01-20T18:00Z', week: 2, type: 'post' }, 'february': { now: '2027-02-20T18:00Z', week: 0, type: 'off' },
  'may-new-league': { now: '2027-05-10T18:00Z', week: 0, type: 'off', season: 2027, fresh: true, noSched: true, projSeason: 2026, projWeek: 18 },
  'aug-preseason': { now: '2027-08-20T18:00Z', week: 2, type: 'pre', season: 2027, fresh: true, status: 'in_season', projSeason: 2026, projWeek: 18 },
  'new-season-wk1': { now: '2027-09-12T19:30Z', week: 1, type: 'regular', season: 2027, fresh: true, status: 'in_season' },
};
const bad = re => u => re.test(u);
const FAILS = { 'sleeper-down': { at: 'wk10-sun-mid', dead: bad(/api\.sleeper\./) }, 'matchups-down': { at: 'wk15-mon-night', dead: bad(/\/matchups\//) }, 'schedule-down': { at: 'wk15-mon-night', dead: bad(/\/schedule\//) },
  'brackets-down': { at: 'wk15-mon-night', dead: bad(/_bracket/) }, 'state-down': { at: 'wk15-mon-night', dead: bad(/\/state\/nfl/) }, 'no-proj-file': { at: 'wk15-mon-night', dead: bad(/data\/proj\.json/) },
  'proj-feed-down': { at: 'wk15-mon-night', dead: bad(/api\.sleeper\.com/), league: true }, 'stale-proj': { at: 'wk15-wed', M: { projWeek: 14 } }, 'no-stats': { at: 'wk15-wed', dead: bad(/data\/stats\//) }, 'no-lines': { at: 'wk15-wed', dead: bad(/data\/lines\.json/) },
  'no-depth-chart': { at: 'wk15-wed', dead: bad(/data\/(depth-chart|player-context|age-curves)\.json/) }, 'no-boards': { at: 'wk15-wed', dead: bad(/data\/(rookie-y2|pick-odds|board-consensus|[a-z]+-board|predraft-[a-z0-9]+|prospects-2028|prospects-beta|rookies-beta)\.json/) }, 'no-reports': { at: 'wk15-wed', dead: bad(/data\/(reports\/|streamers|stream-scorecard|proj-scorecard|kdst-scorecard|finish-ranges)/) },
  'forecast-down': { at: 'wk15-wed', dead: bad(/open-meteo/) }, 'no-venues': { at: 'wk15-wed', dead: bad(/data\/(venues|weather-effect)\.json/) } };
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x != null ? ' :: ' + String(x).slice(0, 420) : ''}`); return c; };
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
async function open(M, dead, width) {
  const B = buildMoment(FIX, M), ctx = await browser.newContext({ viewport: { width, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = [], D = { dead: dead || (() => false), n: {} };
  await page.clock.setFixedTime(new Date(M.now));
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 220)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load|net::ERR|ERR_FAILED|status of|CORS|access control/i.test(m.text())) errs.push('console: ' + m.text().slice(0, 200)); });
  await page.addInitScript(([lg]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }])); } catch (e) { /* */ } }, [B.L]);
  const js = (route, o) => route.fulfill({ body: JSON.stringify(o), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, route => {
    const url = route.request().url(), u = new URL(url); D.n[u.host + u.pathname] = (D.n[u.host + u.pathname] || 0) + 1;
    if (D.dead(url)) return u.host.startsWith('localhost') ? route.fulfill({ status: 404, body: '' }) : route.abort();
    if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1); return B.files[f] && fs.existsSync(path.join(ROOT, f)) ? js(route, B.files[f](JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')))) : route.continue(); }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(route, B.sleeperProj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) return js(route, B.schedOf(+u.pathname.split('/').pop())); const b = B.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
    if (/open-meteo/.test(u.host)) return js(route, forecast(url));   // the Weather tab's forecast (Dec 23)
    if (/fantasycalc/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/index.html#calc`);
  if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s);
  // Sleeper down: read the page once its sync has given up, not after a fixed wait (on a busy machine that came first, and the League tab still said "No league synced yet")
  const gone = !!dead && dead('https://api.sleeper.app/v1/league/1');
  for (let i = 0; i < (gone ? 75 : 30); i++) { try { if (await ev(gone ? 'SYNC_FAILED' : 'owners.length >= 12')) break; } catch (e) { /* */ } await sleep(400); if (i > 14 && dead && !gone) break; }
  await sleep(1200);
  return { B, D, ctx, page, errs, ev };
}
const FRAME = { trades: 'trades.html', draft: 'draft-board.html', buckets: 'bucket-explorer.html', report: 'report.html', pros: 'prospects.html', rbs: 'rookies-beta.html' };
async function text(page, tab) {
  const out = [await page.evaluate(() => (document.querySelector('main') || document.body).innerText)];
  if (FRAME[tab]) for (const fr of page.frames()) if (fr.url().includes(FRAME[tab])) { try { out.push(await fr.evaluate(() => document.body.innerText)); } catch (e) { /* gone */ } }
  return out.join('\n');
}
// what's inside a closed fold isn't in innerText, so a wrong word there went by every check ("undefined →" beside Weather on How it works, live from Dec 23, 10 p.m.; found by the weekly log's own page check, which reads every text node)
async function folds(page, tab) {
  const q = () => [...(document.querySelector('main') || document.body).querySelectorAll('details:not([open])')].filter(d => d.getClientRects().length && !d.parentElement.closest('details:not([open])') && !d.closest('[data-pagecheck="skip"]'))
    .map(d => { const c = d.cloneNode(true); c.querySelectorAll('script, style, [data-pagecheck="skip"]').forEach(e => e.remove()); return c.textContent.replace(/\s+/g, ' '); }).join('\n'), out = [await page.evaluate(q)];
  if (FRAME[tab]) for (const fr of page.frames()) if (fr.url().includes(FRAME[tab])) { try { out.push(await fr.evaluate(q)); } catch (e) { /* gone */ } }
  return out.join('\n');
}
const JUNK = /\bNaN\b|\bundefined\b|\[object |\bInfinity\b|Invalid Date|\bnull\b/, STUCK = /^.*\bLoading\b.*$/gm;
async function league(name, M, S) {
  const p0 = M.pws || 15, { B, page, ev } = S, live = M.type === 'regular', w = M.week, wk = B.sched.filter(g => g.week === w), all = live && wk.every(g => g.status === 'complete'), any = live && wk.some(g => g.status !== 'pre_game');
  await page.evaluate(() => { try { localStorage.setItem('dtc_lgsub', 'season'); } catch (e) { /* */ } }); await ev(`switchTab('league')`); await sleep(3200); for (let i = 0; i < 20 && await ev('PROJ.loading'); i++) await sleep(300);
  const T = async id => (await page.evaluate(i => { const e = document.getElementById(i); return e && !e.classList.contains('hidden') ? e.textContent.replace(/\s+/g, ' ') : ''; }, id)), mu = await T('matchupsCard'), po = await T('playoffCard'), snap = await T('lgSnap');
  if (M.type === 'pre') { ok(`${name}: preseason weeks aren't the league's weeks (Week 1 is up)`, /Wk 1(?!\d)/.test(snap) && /^Matchups.{0,60}Upcoming/.test(mu), `${snap.slice(80, 240)} || ${mu.slice(0, 90)}`); return; }
  if (M.fresh && !live) { ok(`${name}: a new league year reads "Not started"`, /Not started/.test(snap) && !/Season over/.test(snap) && !/Final/.test(mu.slice(0, 80)), `${snap.slice(80, 240)} || ${mu.slice(0, 90)}`); return; }
  if (live && w <= p0 + 2) {
    const want = all ? 'Final' : any ? 'In progress' : 'Upcoming'; ok(`${name}: the week reads ${want}`, new RegExp(`^Matchups.{0,60}${want}`).test(mu), mu.slice(0, 120));
    if (!all) {
      const pr = await page.evaluate(() => [...document.querySelectorAll('[data-mu-open]')].map(b => [...b.querySelectorAll('span.w-12')].map(x => x.textContent)).filter(x => x.length === 2)), num = x => (/^</.test(x) ? 0 : /^>/.test(x) ? 100 : parseInt(x, 10));
      ok(`${name}: every game's two win chances add to 100 (${pr.length} games)`, pr.length > 0 && pr.every(([a, b]) => Math.abs(num(a) + num(b) - 100) <= 1), JSON.stringify(pr));
    }
    if (any && !all) {   // a game where every starter is done is over: 100 / 0 to the leader
      const rows = B.body[`/league/${B.L}/matchups/${w}`], by = {}; rows.forEach(x => { if (x.matchup_id != null) (by[x.matchup_id] = by[x.matchup_id] || []).push(x); });
      const st = id => B.statusOf(w, B.tmOf(id)), shown = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('[data-mu-open]')].map(b => [b.dataset.muOpen.split('|')[1], [...b.querySelectorAll('span.w-12')].map(x => x.textContent)])));
      let seen = 0; const wrong = []; Object.entries(by).forEach(([id, [a, b]]) => { if (!b || !shown[id] || shown[id].length !== 2) return; if ([...a.starters, ...b.starters].some(x => /pre_game|in_game/.test(st(x)))) return; seen++; if (!(shown[id].includes('>99%') && shown[id].includes('<1%'))) wrong.push(`${id}: ${shown[id]}`); });
      ok(`${name}: a game with nobody left to play is decided (${seen} such games)`, !wrong.length, wrong.join('; '));
      const lead = []; const left = x => x.starters.filter(i => /pre_game|in_game/.test(st(i))).length; Object.entries(by).forEach(([id, p]) => { if (p.length === 2 && left(p[0]) + left(p[1]) === 0) lead.push(id); });
    }
    const names = await page.evaluate(() => [...document.querySelectorAll('#matchupsCard li')].map(li => li.textContent).filter(t => /^(Start|Bench) /.test(t)));
    const started = Object.keys(B.names).filter(id => B.body[`/league/${B.L}/rosters`][0].players.includes(id) && B.statusOf(w, B.tmOf(id)) && B.statusOf(w, B.tmOf(id)) !== 'pre_game').map(id => B.names[id][0]);
    ok(`${name}: the lineup check moves nobody whose game has started`, !names.some(t => started.some(n => t.includes(n))), names.join(' | '));
    if (!any && w <= 14) ok(`${name}: the lineup check has something to say before kickoff (the case can fail)`, names.length > 0, mu.slice(0, 200));
  }
  const wkData = `(MU.fresh['${B.L}|${w}'] || MU.cache['${B.L}|${w}'] || [])`;
  if (M.twoWeek) { ok(`${name}: two-week rounds say why there are no title odds`, /two-week rounds/.test(po) && !/NaN/.test(po), po.slice(0, 160)); return; }
  if (M.reseed) {   // every round 2 pair the odds can reach: the best seed left meets the worst (byes 1 and 2; 3 v 6 and 4 v 5 in round 1)
    const P2 = JSON.parse(await ev(`JSON.stringify((() => { const out = [], rk = ${JSON.stringify(B.order)}; bracketOdds(muBrackets('${B.L}').w, (r, a, b) => { if (r === 2) out.push([rk.indexOf(a) + 1, rk.indexOf(b) + 1].sort((x, y) => x - y)); return 0.5; }, t => rk.indexOf(t), true); return out; })())`));
    ok(`${name}: round 2 pairs the best seed with the worst one left (${P2.length} pairs)`, (z => z.length === 6 && ['1-4', '1-5', '1-6', '2-3', '2-4', '2-5'].every((k, i) => z[i] === k))([...new Set(P2.map(q => q.join('-')))].sort()), JSON.stringify(P2.slice(0, 12)));
  }
  if (M.rules) { const t = (po.match(/the winner picks 1\.01\): (.*)$/) || [])[1] || '', s = [...t.matchAll(/(<|>)?(\d+)%/g)].reduce((a, x) => a + (x[1] === '<' ? 0.25 : +x[2]), 0); ok(`${name}: the Toilet Bowl's chances at 1.01 add to 100`, Math.abs(s - 100) <= 3, t || po.slice(-160)); }
  if (M.kdef) { const r = JSON.parse(await ev(`JSON.stringify((() => { const pj = muProjFor(${w}); return ${wkData}.map(x => x.starters.slice(-2).map(id => (pj.v(id) || {}).v)); })())`)); ok(`${name}: every kicker and D/ST with a game carries a projection`, r.length === 12 && r.every(([k, d]) => k > 0 && d != null), JSON.stringify(r)); }
  if (M.hurt) { const h = B.hurt, r = h && JSON.parse(await ev(`JSON.stringify((() => { const pj = muProjFor(${w}), g = muGameOf(${w}), x = ${wkData}.find(z => z.roster_id === ${h.rid}), S = muSide(x, ${w}, pj, g), S0 = muSide({ ...x, starters: x.starters.filter(i => i !== '${h.id}') }, ${w}, pj, g); return { now: pj.v('${h.id}').v, set: pj.set('${h.id}').v, left: S.left - S0.left, share: S.share, share0: S0.share }; })())`)); ok(`${name}: a starter hurt in his game adds nothing more, and doesn't widen his team's spread`, r && r.now === 0 && r.set > 0 && Math.abs(r.left) < 1e-9 && r.share < r.share0, JSON.stringify(r)); }
  if (M.tie) { const c = await page.evaluate(() => Object.fromEntries([...document.querySelectorAll('#playoffCard tbody tr')].map(r => [r.cells[0].textContent.trim().replace(/ YOU$/, ''), r.lastElementChild.textContent]))), a = c[`Team ${B.order[3]}`], b = c[`Team ${B.order[4]}`]; const [win, lose] = M.tie === 'settled' ? [b, a] : [a, b]; ok(`${name}: ${M.tie === 'settled' ? 'a game Sleeper has settled goes by its result, not the score' : 'a level playoff game goes to the higher seed'}, 100 / 0`, /^100%/.test(win) && /^0%/.test(lose), `higher seed ${a} | lower seed ${b}`); }
  if (live && w >= p0 && w <= p0 + 2) {
    const f = M.field || 6, inn = new Set(B.order.slice(0, f)), nm = r => `Team ${r}`, idle = B.body[`/league/${B.L}/matchups/${w}`].filter(x => x.matchup_id == null).map(x => x.roster_id);
    const line = lab => { const m = mu.match(new RegExp(`${lab}: ((?:Team \\d+(?:, )?)+)`)); return m ? m[1].split(', ') : []; };
    if (idle.length) ok(`${name}: teams without a game are told apart (${idle.length})`, !/On bye \/ not playing/.test(mu) && idle.every(r => (w === p0 ? (inn.has(r) ? line('Playoff bye') : [...line('Toilet Bowl bye'), ...line('Missed the playoffs')]) : inn.has(r) ? [...line('Knocked out')] : [...line('Missed the playoffs'), ...line('Toilet Bowl bye')]).includes(nm(r))), mu.slice(-260));
    const nPo = (mu.match(new RegExp(`Playoffs R${w - p0 + 1}(?!\\d)`, 'g')) || []).length; if (w === 16) ok(`${name}: 2 semifinals read "Playoffs R2", placement games don't`, nPo === 2, nPo);
    const tt = await page.evaluate(() => [...document.querySelectorAll('#playoffCard tbody tr')].map(r => r.querySelector('[data-title]').textContent)), s = tt.reduce((a, x) => a + (/^</.test(x) ? 0.25 : /^>/.test(x) ? 99.75 : parseFloat(x)), 0);
    ok(`${name}: title odds are up and add to 100`, tt.length >= 2 && Math.abs(s - 100) <= 3, `${tt.length} teams, ${s} :: ${po.slice(0, 160)}`);
    if (w === p0 + 2 && !all) ok(`${name}: championship week shows two teams`, tt.length === 2, tt.length);
  }
  if (!live && !M.fresh || (live && w > p0 + 2)) { const fin = B.body[`/league/${B.L}/winners_bracket`].find(x => x.p === 1); ok(`${name}: the champion is named`, fin && fin.w && po.includes(`Champion: Team ${fin.w} `), po.slice(0, 200)); ok(`${name}: the snapshot says the season is over`, /Season over/.test(snap), snap.slice(0, 260)); }
  if (name === 'wk15-mon-night') {   // a refresh Sleeper doesn't answer keeps the scores
    const before = await page.evaluate(() => document.querySelectorAll('[data-mu-open]').length); S.D.dead = u => /matchups|schedule/.test(u); await page.evaluate(() => document.querySelector('[data-mu-refresh]').click()); await sleep(900);
    const after = await page.evaluate(() => document.querySelectorAll('[data-mu-open]').length); ok(`${name}: a failed refresh keeps the ${before} games`, before > 0 && after === before, after); S.D.dead = () => false;
  }
}
const ALL = { ...MOMENTS, ...Object.fromEntries(Object.entries(FAILS).filter(([k]) => k !== 'no-stats' && k !== 'sleeper-down').map(([k, F]) => [k, { ...MOMENTS[F.at], ...(F.M || {}) }])) };
const wk0 = iso => new Date(Date.parse(iso) - 5 * 36e5).toISOString().slice(0, 10);   // the date in Eastern time
const TABS = [['calc'], ['chart'], ['trades'], ['league', 'rankings'], ['league', 'season'], ['league', 'draft'], ['league', 'history'], ['mine'], ['rbs'], ['rbs', 'beta'], ['pros'], ['pros', 'beta'], ['draft'], ['buckets'], ['scout', 'signals'], ['scout', 'depth'], ['scout', 'waivers'], ['scout', 'cheat'], ['scout', 'movers'],
  ['stats', 'players'], ['stats', 'proj'], ['stats', 'stream'], ['stats', 'usage'], ['report'], ['weather'], ['about']];
async function read(name, S, width) {
  const { page, ev, errs } = S;
  for (const [t, sub] of TABS) {
    S.D.n = {};
    const at = `${name} ${t}${sub ? ` → ${sub}` : ''}${width < 640 ? ' (phone)' : ''}`, n0 = errs.length;
    try {
      await ev(`switchTab(${JSON.stringify(t)})`);
      if (t === 'league') await page.evaluate(s => { const b = document.querySelector(`#lgTabs [data-lgsub="${s}"]`); if (b) b.click(); }, sub);
      // the two beta views (Dec 22): Rookies has a switch on the hub, Prospects a tab inside its own page
      if (t === 'rbs') await page.evaluate(b => { const x = document.querySelector(`[data-rookview="${b}"]`); if (x && x.offsetParent) x.click(); }, sub || 'y2');   // with Rookies 2.0 as the page's only view the two buttons are gone
      if (t === 'pros') { await sleep(900); for (const fr of page.frames()) if (fr.url().includes('prospects.html')) await fr.evaluate(b => { const x = document.querySelector(`#prNlTabs [data-prsub="${b}"]`); if (x) x.click(); }, sub || 'board').catch(() => {}); }
      // (Dec 22) Waivers has two views, its free agents and the Cheat sheet
      if (t === 'scout') await page.evaluate(s => { const b = document.querySelector(`#scTabs [data-scsub="${s === 'cheat' ? 'waivers' : s}"]`) || document.querySelector(`button[data-scsub="${s}"]`); if (b) b.click(); if (s === 'cheat' || s === 'waivers') document.querySelector(`[data-wview="${s === 'cheat' ? 'cheat' : 'list'}"]`)?.click(); }, sub);
      if (t === 'stats') await ev(`(STV.sub = ${JSON.stringify(sub)}, renderStats())`);
    } catch (e) { ok(`${at}: opens`, false, e.message); continue; }
    await sleep(t === 'stats' || FRAME[t] ? 1300 : 700); let x = await text(page, t);
    for (let i = 0; i < 5 && (STUCK.lastIndex = 0, STUCK.test(x)); i++) { await sleep(1500); x = await text(page, t); } STUCK.lastIndex = 0;   // an answer that's lost is asked for twice more, 0.7 and 2 seconds apart
    ok(`${at}: no page errors`, errs.length === n0, errs.slice(n0, n0 + 2).join(' | '));
    const j = x.match(JUNK); ok(`${at}: no junk values`, !j, j && x.slice(Math.max(0, j.index - 80), j.index + 60).replace(/\s+/g, ' '));
    const fo = await folds(page, t), jf = fo.match(JUNK); ok(`${at}: nor inside a closed fold`, !jf, jf && fo.slice(Math.max(0, jf.index - 80), jf.index + 60));
    // after the season, and in its first weeks (each of these was wrong before Dec 21)
    const T0 = ALL[name], end = T0 && !T0.fresh && (T0.type !== 'regular' || T0.week > (T0.pws || 15) + 2);
    if (end && t === 'scout' && sub === 'signals') ok(`${at}: no weekly fill-ins after the league's last week`, /Season over/i.test(x) && !/Injury fill-ins/.test(x), x.slice(0, 200));
    // the Cheat Sheet: full lists while a later week is left; in the league's last week (and Week 1, before the rest-of-season file) only teams still to play; then nobody
    if (t === 'scout' && sub === 'cheat' && T0 && (end || (T0.type === 'regular' && name in MOMENTS))) {
      const tms = await page.evaluate(() => [...document.querySelectorAll('#scoutCheat [data-csrow]')].map(r => (r.children[1].lastElementChild.textContent.match(/[A-Z]{2,3}/) || [''])[0])), later = !end && !T0.fresh && T0.week < (T0.pws || 15) + 2, key = z => ({ LA: 'LAR', JAC: 'JAX' }[z] || z);
      const left = new Set(end ? [] : S.B.sched.filter(g => g.week === T0.week && g.status === 'pre_game' && g.date >= wk0(T0.now)).flatMap(g => [key(g.home), key(g.away)]));
      if (later) ok(`${at}: the cheat sheet has full lists`, tms.length > 200, tms.length);
      else if (left.size) ok(`${at}: the cheat sheet lists the ${left.size} teams still to play this week, nobody else`, tms.length >= Math.min(200, 8 * left.size) && tms.every(z => left.has(z)), `${tms.length} rows; ${[...new Set(tms.filter(z => !left.has(z)))].join()}`);
      else ok(`${at}: the cheat sheet says the season is over`, /Season over/.test(x) && !tms.length, x.slice(0, 200)); }
    if ((name === 'wk17-mon-noon' || name === 'wk18-sun-morn') && t === 'scout' && sub === 'signals') ok(`${at}: Scout stays on the championship week until its last kickoff`, !/Season over/i.test(x) && new RegExp(`Week ${T0.week}\\b`).test(x.slice(0, 200)) && /Injury fill-ins|All healthy/.test(x), x.slice(0, 200).replace(/\n/g, ' | '));
    if (T0 && T0.type !== 'regular' && t === 'stats' && sub === 'proj') ok(`${at}: old projections say so`, /last season's Week \d+ projections/.test(x), x.slice(0, 200));
    if (T0 && T0.type !== 'regular' && !T0.fresh && t === 'stats' && sub === 'stream') ok(`${at}: a finished schedule says so`, /regular season is over/.test(x), x.slice(0, 200));
    if (T0 && t === 'stats' && sub === 'players') ok(`${at}: the season's players are listed`, !/No players match/.test(x) && !/· 0 players/.test(x), (x.match(/.{0,40}players · .{0,20}/) || [])[0]);
    // once games start: Scout's fill-ins leave out bench players and free agents whose game has kicked off, Projections marks them
    if (T0 && T0.type === 'regular' && T0.week < 17 && t === 'scout' && sub === 'signals') { const { B } = S, wk = B.sched.filter(g => g.week === T0.week);
      if (wk.some(g => g.status !== 'pre_game') && wk.some(g => g.status === 'pre_game' && g.date > wk0(T0.now))) { const card = await page.evaluate(() => { const e = document.getElementById('scoutInjury'); return e ? [...e.querySelectorAll('div')].filter(d => !d.querySelector('div')).map(d => d.textContent).filter(z => /^(Your bench|Best free agents):/.test(z)).join(' ') : ''; });
        const late = Object.values(B.names).filter(z => { const s1 = B.statusOf(T0.week, z[2]); return s1 && s1 !== 'pre_game' && card.includes(`${z[0]} `); }).map(z => z[0]); ok(`${at}: no fill-in whose game has started`, !late.length, late.join(', ')); } }
    if (T0 && T0.type === 'regular' && t === 'stats' && sub === 'proj' && S.B.sched.some(g => g.week === T0.week && g.status === 'complete') && name in MOMENTS) ok(`${at}: players who have played are marked`, / · played/.test(x), x.slice(400, 600));
    // (Dec 23) Weather: the week with a game still to finish, each game of it once: a card outdoors, a row under Indoors, or the line of games already played; after the last one, and until the next season's file is there, it says the season is over
    if (T0 && t === 'weather' && name !== 'no-venues') {
      const end4 = g => Date.parse(g.ko) + 4 * 36e5, V = S.B.files['data/venues.json'](), G = V.g.map(([w, h, a, ko]) => ({ w, h, a, ko })), key = z => ({ LA: 'LAR' }[z] || z), wk = Math.min(...G.filter(g => end4(g) > Date.parse(T0.now)).map(g => g.w)), now = Date.parse(T0.now);
      if (!isFinite(wk)) ok(`${at}: says the season is over`, /The regular season is over/.test(x) && /What weather has done to fantasy points/.test(x), x.slice(0, 200));
      else { const L = await page.evaluate(() => [[...document.querySelectorAll('#wxRoot [data-wxgame]')].map(e => e.dataset.wxgame), [...document.querySelectorAll('#wxRoot [data-wxin]')].map(e => e.dataset.wxin), ((document.querySelector('#wxRoot [data-wxdone]') || { textContent: '' }).textContent.match(/@ [A-Z]+/g) || []).map(z => z.slice(2)), [...document.querySelectorAll('#wxRoot [data-wxlevel]')].length]), W = G.filter(g => g.w === wk);
        ok(`${at}: Week ${wk}, every game once, the finished ones in their line`, new RegExp(`Weather · Week ${wk}\\b`).test(x) && JSON.stringify([...L[0], ...L[1], ...L[2]].sort()) === JSON.stringify(W.map(g => key(g.h)).sort()) && JSON.stringify(L[2].slice().sort()) === JSON.stringify(W.filter(g => end4(g) <= now).map(g => key(g.h)).sort()), L);
        if (name === 'forecast-down') ok(`${at}: says the forecast didn't load`, /The forecast didn't load\. Try again/.test(x) && !L[3], x.slice(0, 200)); else ok(`${at}: a level on every outdoor game within two weeks`, L[3] === (Math.min(...W.map(g => Date.parse(g.ko))) - now > 15 * 864e5 ? 0 : L[0].length), [L[3], L[0].length]); } }
    const s = x.match(STUCK); ok(`${at}: nothing stuck loading`, !s, s && [...new Set(s)].slice(0, 3).join(' | '));
    if (name === 'sleeper-down' && t === 'league') ok(`${at}: a saved league isn't "no league"`, /Sleeper isn't answering/.test(x) && !/No league (synced|added) yet/.test(x), x.slice(0, 160));
    const loop = Object.entries(S.D.n).filter(([, c]) => c > 12); ok(`${at}: no file asked for over and over`, !loop.length, loop.map(([u, c]) => `${u} ×${c}`).join(', '));
    if (width < 640 && t === 'league' && sub === 'season' && name === 'wk15-mon-night') { const v = await page.evaluate(() => [...document.querySelectorAll('#playoffCard [data-title]')].map(e => { const b = e.getBoundingClientRect(), w = e.closest('.overflow-x-auto').getBoundingClientRect(); return b.width > 0 && b.right <= w.right + 1; })); ok(`${at}: the title odds are on screen without scrolling`, v.length > 1 && v.every(Boolean), JSON.stringify(v)); }
    if (width < 640) { const o = await page.evaluate(() => document.documentElement.scrollWidth - innerWidth); ok(`${at}: no sideways scroll`, o <= 2, `${o} px`); }
    if (sub === 'beta' && name in MOMENTS) ok(`${at}: the beta view is up`, t === 'rbs' ? page.frames().some(f => f.url().includes('rookies-beta.html')) && await page.evaluate(() => !document.getElementById('rookBeta').classList.contains('hidden')) : /2\.0 Beta/.test(x) === !TWO && x.length > 800, x.slice(0, 160));
    if (DUMP) { fs.mkdirSync(DUMP, { recursive: true }); fs.writeFileSync(path.join(DUMP, `${name}${width < 640 ? '-phone' : ''}__${t}${sub ? '-' + sub : ''}.txt`), x); }
  }
}
// the five kinds of player card, every tab
const VAL = `(p => p && !p.pick && !p.alt && (V[p.id] || 0) > 0)`, CARDS = {
  player: `openPlayerModal(P.find(p => ${VAL}(p) && p.pos === 'RB').id)`, pick: `openPlayerModal(P.find(p => p && p.pick && !p.alt && (V[p.id] || 0) > 0).id)`,
  past: `openModelCard({ name: 'Todd Gurley', pos: 'RB', yr: 2015 })`, prospect: `openModelCard((r => ({ name: r.n, pos: 'WR', yr: r.yr }))(MODEL.WR.rows.filter(x => x.yr > (Y2IDX.season || 0)).sort((a, b) => (a.rk || 99) - (b.rk || 99))[0]))`,
  stats: `openStatsCard((x => ({ gid: x.gid, name: x.n, pos: x.pos, team: '' }))(STATS.files[STATS.index.current].players.find(x => x.pos === 'WR' && statsPid(x.sl, x) == null)))` };
async function cards(name, S, width) {
  const { page, ev, errs, B } = S, T0 = ALL[name], ph = width < 640 ? ' (phone)' : '', gone = k => (['past', 'prospect'].includes(k) && name === 'no-boards') || (k === 'stats' && name === 'no-stats');
  S.D.n = {}; await ev(`switchTab('chart')`); await sleep(500);
  for (const [k, js] of Object.entries(CARDS)) {
    if (gone(k)) continue; const at = `${name} card → ${k}${ph}`, n0 = errs.length;
    const up = await ev(`(async () => { try { ${js}; await new Promise(r => setTimeout(r, 60)); return pmIsOpen(); } catch (e) { return String(e.message || e); } })()`); if (!ok(`${at}: opens`, up === true, up)) continue;
    let all = '';
    for (const t of await page.evaluate(() => { const L = [...document.querySelectorAll('#pmnTabs [data-pmntab]')].filter(b => !b.classList.contains('hidden')).map(b => b.dataset.pmntab); return L.length ? L : ['']; })) {
      if (t) await page.evaluate(x => { const b = document.querySelector(`#pmnTabs [data-pmntab="${x}"]`); if (b && b.offsetParent) b.click(); }, t); await sleep(250);
      let x = await page.evaluate(() => document.getElementById('pmn').innerText); for (let i = 0; i < 12 && STUCK.test(x); i++) { STUCK.lastIndex = 0; await sleep(400); x = await page.evaluate(() => document.getElementById('pmn').innerText); } STUCK.lastIndex = 0;
      const j = x.match(JUNK), s = name === 'no-stats' ? null : x.match(STUCK), o = width < 640 ? await page.evaluate(() => Math.max(document.documentElement.scrollWidth - innerWidth, document.getElementById('pmnScroll').scrollWidth - document.getElementById('pmnScroll').clientWidth)) : 0;
      if (j) ok(`${at} ${t}: no junk values`, false, x.slice(Math.max(0, j.index - 80), j.index + 60).replace(/\s+/g, ' ')); if (s) ok(`${at} ${t}: nothing stuck loading`, false, s.slice(0, 2).join(' | ')); if (o > 2) ok(`${at} ${t}: no sideways scroll`, false, `${o} px`);
      all += `== ${t}\n${x}\n`;
    }
    ok(`${at}: reads clean (${all.length} characters)`, all.length > 150, all.slice(0, 200)); ok(`${at}: no page errors`, errs.length === n0, errs.slice(n0, n0 + 2).join(' | '));
    if (k === 'player' && T0 && name !== 'no-stats') {   // the season his points a game are from, and his game, as the season stands
      // (Dec 31) the "This season" line is gone from the card: his points a game are in the strip on top, and the week's game sits under his ranks
      const old = !!T0.fresh, tm = await ev(`(P[st.pm.id] || {}).team || ''`), g = T0.type === 'regular' ? B.statusOf(T0.projWeek || T0.week, { LAR: 'LA' }[tm] || tm) : '', gm = (all.match(/^Week \d+ (?:vs|at) .*$/m) || [''])[0], pg = (all.match(/^a game.*$/m) || [''])[0];
      ok(`${at}: ${old ? "last season's points a game say so" : 'his points a game are this season\'s'}`, pg === (old ? 'a game last season' : 'a game'), pg || all.slice(0, 300).replace(/\s+/g, ' '));
      if (T0.type !== 'regular') ok(`${at}: no game of a week when there's none`, !gm, gm);
      else if (gm) ok(`${at}: his game reads as the week stands`, name === 'schedule-down' || (/ · played$/.test(gm) ? 'complete' : / · playing now$/.test(gm) ? 'in_game' : 'pre_game') === (g || 'pre_game'), `${gm} (${tm}: ${g})`);
    }
    if (DUMP) { fs.mkdirSync(DUMP, { recursive: true }); fs.writeFileSync(path.join(DUMP, `${name}${width < 640 ? '-phone' : ''}__card-${k}.txt`), all); }
  }
  await page.evaluate(() => document.getElementById('pmnClose')?.click());
  const loop = Object.entries(S.D.n).filter(([, c]) => c > 12); ok(`${name} cards${ph}: no file asked for over and over`, !loop.length, loop.map(([u, c]) => `${u} ×${c}`).join(', '));
}
const [SI, SN] = (process.env.SHARD || '1/1').split('/').map(Number); let unit = 0;   // SHARD=1/2: every 2nd moment, for two jobs side by side
const skip = nm => (ONLY.length ? !ONLY.includes(nm) : unit++ % SN !== SI - 1);
try {
  for (const [name, M] of Object.entries(MOMENTS)) { if (skip(name)) continue;
    const S = await open(M, null, 1280); ok(`${name}: the league loads`, await ev12(S)); if (M.rules) { await S.ev(`(LEAGUE_RULES['${S.B.L}'] = DIV_BRACKET_RULES, syncLiveSleeperAndFC(true).then(() => 1))`); await sleep(1500); } await league(name, M, S); await read(name, S, 1280); await cards(name, S, 1280); await S.ctx.close(); console.log(`-- ${name} read (${pass} ok, ${fail} failed so far)`); }
  for (const name of ['wk15-mon-night', 'new-season-wk1']) { if (skip(name + '-phone')) continue; const S = await open(MOMENTS[name], null, 390); await read(name, S, 390); await cards(name, S, 390); await S.ctx.close(); }
  for (const [name, F] of Object.entries(FAILS)) { if (skip(name)) continue; const M = { ...MOMENTS[F.at], ...(F.M || {}) }, S = await open(M, F.dead, 1280); if (F.league) await league(name, M, S); await read(name, S, 1280); await cards(name, S, 1280); await S.ctx.close(); console.log(`-- ${name} read (${pass} ok, ${fail} failed so far)`); }
} finally { await browser.close(); srv.close(); }
async function ev12(S) { try { return (await S.ev('owners.length')) === 12; } catch (e) { return false; } }
console.log(`\n${pass} passed, ${fail} failed`); process.exitCode = fail ? 1 : 0;
