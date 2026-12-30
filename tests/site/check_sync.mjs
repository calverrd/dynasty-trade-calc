// What the page says and does while a league loads, when it doesn't, and when another one is picked (Dec 22 2026, owner: the League tab said "No league synced yet" while his league
// was loading). Two made-up leagues, Alpha and Bravo, on a Sleeper that can be slow, silent, down, or missing one answer. No live league, no network.
//   L. loading: the League tab names the league and shows nothing else; no tab says to sync or add a league; once it's in, no tab still says "Loading"
//   F. seven ways to fail (Sleeper down, an error on the league or on the rosters, not JSON, a league Sleeper doesn't have, the values file missing): the League tab says why, opened
//      before the failure or after it; the other tabs say it didn't load; Try again loads it
//   S. another league picked: "Loading Bravo" at once, with none of Alpha's teams on the League tab; when it's in, or when it fails, none of Alpha's teams on any tab, in any menu or
//      in the Weekly Report and Profile Buckets
//      (Dec 26) or the rosters, managers or traded picks missing on their own: a re-sync keeps the teams, a first load keeps the values
//   O. a league picked while another is loading, whichever answers first: the page ends on the picked one and every saved league keeps its own username, draft order and QB setting
//   T. a trade, the Finder's player and an open card stay on the same players when the list is rebuilt; a pick the new list doesn't have leaves the trade and is named
//   N. no league saved, a wrong ID under + League, 390 px
// Usage: [OFFLINE=1 TW_CSS=<sheet>] node tests/site/check_sync.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8829), V=1, PART=F or PART=L,S: those parts alone.
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment } from './moments.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8829), OFF = process.env.OFFLINE === '1', STYLED = !OFF || !!process.env.TW_CSS;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const want = k => !process.env.PART || process.env.PART.split(',').includes(k); let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 420) : ''}`); return c; };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const M = { now: '2026-12-22T23:30Z', week: 16, type: 'regular' }, LB = '900000000000000002', NAME = { A: 'Alpha', B: 'Bravo' };

// o: { tab, width, only: one league saved }. S.net.A / S.net.B: ms to wait, 'hang', or a failure: 'down', 'e503', 'rosters', 'json' (every answer a web page, as a hotel's Wi-Fi gives), 'lone' (an error on the league's settings alone), 'gone', 'null'; S.net.values = false: no values file; S.net.late: ms more for Alpha's teams, after its league has answered
async function open(net, o = {}) {
  const B = buildMoment(ROOT, M), LA = B.L, ctx = await browser.newContext({ viewport: { width: o.width || 1280, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = [], held = [], S = { net, page, ctx, errs, LA };
  await page.clock.setFixedTime(new Date(M.now)); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 220)));
  const lg = (id, k) => ({ id, name: NAME[k], numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: k === 'A' ? 'Team1' : 'Team2', qbValMode: k === 'A' ? 'auto' : 'sf', draftOrder: k === 'A' ? 'standings' : 'maxpf' });
  await page.addInitScript(x => { if (!localStorage.getItem('dtv_hub_leagues_v2')) { localStorage.setItem('dtv_dorder_v1', '1'); localStorage.setItem('dtv_hub_active_league_v2', x[0].id); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify(x)); } }, o.only ? [lg(LA, 'A')] : [lg(LA, 'A'), lg(LB, 'B')]);
  const js = (r, x, st = 200) => r.fulfill({ status: st, body: typeof x === 'string' ? x : JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } }).catch(() => 0);
  S.free = () => held.splice(0).forEach(f => f());   // answers whatever was hanging
  await page.route(/./, async r => { const url = r.request().url(), u = new URL(url), p = u.pathname.replace('/v1', '');
    if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1); if (/^data\/fc\//.test(f) && S.net.values === false) return r.fulfill({ status: 404, body: '' }); return B.files[f] && fs.existsSync(path.join(ROOT, f)) ? js(r, B.files[f](JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')))) : r.continue(); }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? r.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : r.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(r, B.sleeperProj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(p)) return js(r, B.schedOf(+p.split('/').pop())); const m = /^\/league\/(\d+)(\/.*)?$/.exec(p); if (!m) { const x = B.body[p]; return js(r, x !== undefined ? x : []); }
      const k = m[1] === LA ? 'A' : m[1] === LB ? 'B' : null, n = k ? S.net[k] : 'gone', sub = m[2] || '';
      if (n === 'hang') await new Promise(z => held.push(z)); else if (typeof n === 'number' && n) await sleep(n); if (k === 'A' && sub && S.net.late) await sleep(S.net.late);
      const w = k ? S.net[k] : 'gone'; const drop = k === 'A' && S.net.drop, e5 = k === 'A' && S.net.e5; if (drop && drop.includes(sub)) return r.abort().catch(() => 0); if (e5 && e5.includes(sub)) return js(r, {}, 503); if (w === 'down') return r.abort().catch(() => 0); if (w === 'e503' || (w === 'rosters' && sub === '/rosters')) return js(r, {}, 503); if (w === 'json') return js(r, '<html>busy</html>'); if (w === 'lone' && !sub) return js(r, {}, 503); if (w === 'gone') return js(r, 'null', 404); if (w === 'null' && !sub) return js(r, 'null');
      let x = B.body[`/league/${LA}${sub}`]; x = x === undefined ? [] : JSON.parse(JSON.stringify(x)); if (!sub) { x.league_id = m[1]; x.name = NAME[k]; } if (sub === '/users') x.forEach((z, i) => { z.metadata = { ...(z.metadata || {}), team_name: `${NAME[k]} ${i + 1}` }; }); return js(r, x); }
    if (/fantasycalc/.test(u.host)) return r.fulfill({ status: 500, body: 'x' }); return r.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#${o.tab || 'league'}`); if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  S.ev = x => page.evaluate(x => window.__ev(x), x);
  S.until = async (f, ms = 15000) => { for (const t = Date.now(); Date.now() - t < ms; await sleep(120)) { try { if (await S.ev(f)) return true; } catch (e) { /* not yet */ } } return false; };
  S.in = k => S.until(`owners.length === 12 && activeLeague.id === '${k === 'A' ? LA : LB}' && T[owners[0]].n.startsWith('${NAME[k]}')`); S.failed = () => S.until('!!SYNC_FAILED');
  S.pick = k => page.evaluate(id => { const e = document.getElementById('leagueSel'); e.value = id; e.dispatchEvent(new Event('change', { bubbles: true })); }, k === 'A' ? LA : LB);
  S.league = () => page.evaluate(() => { const v = document.getElementById('view-league'); return v.innerText.replace(/\s+/g, ' ').trim(); });
  // every tab and sub-tab as he'd read it: its text and what its open menus offer
  S.tabs = async () => { const out = {}; for (const [t, sub] of [['calc'], ['chart'], ['league'], ['stats'], ['stats', 'proj'], ['scout', 'signals'], ['scout', 'waivers'], ['scout', 'cheat'], ['scout', 'depth'], ['scout', 'movers'], ['rookies']]) {
      await S.ev(`switchTab('${t}')`); await sleep(200); if (t === 'scout') { await page.evaluate(x => { const e = document.querySelector(`#scTabs [data-scsub="${x === 'cheat' ? 'waivers' : x}"]`); if (e) e.click(); }, sub); await sleep(200); if (sub === 'cheat' || sub === 'waivers') { await page.evaluate(x => { const e = document.querySelector(`[data-wview="${x === 'cheat' ? 'cheat' : 'list'}"]`); if (e) e.click(); }, sub); await sleep(500); } }
      if (sub === 'proj') { await page.evaluate(() => { const e = document.querySelector('[data-statsub="proj"], [data-stsub="proj"]'); if (e) e.click(); }); await sleep(400); }
      out[sub ? `${t}/${sub}` : t] = await page.evaluate(() => { const m = document.querySelector('main') || document.body; return m.innerText + '\n' + [...m.querySelectorAll('select')].filter(e => e.getClientRects().length).flatMap(e => [...e.options].map(o => o.text)).join('\n'); }); }
    return out; };
  S.saved = () => page.evaluate(() => ({ on: localStorage.getItem('dtv_hub_active_league_v2'), all: JSON.parse(localStorage.getItem('dtv_hub_leagues_v2')).map(l => [l.name, l.me, l.draftOrder, l.qbValMode].join(' ')).join(' | ') }));
  return S;
}
const SAVED = 'Alpha Team1 standings auto | Bravo Team2 maxpf sf', ASK = /no league synced|sync a (sleeper )?league|sync league rosters|add your (sleeper )?league/i;
const lines = (T, re) => Object.entries(T).flatMap(([t, x]) => x.split('\n').filter(l => re.test(l)).map(l => `${t}: ${l.trim().slice(0, 90)}`));
const done = async (S, m) => { ok(`${m}: no page errors`, !S.errs.length, S.errs.slice(0, 2)); await S.ctx.close(); };

// ---------------------------------------------------------------- L. loading
if (want('L')) {
  const S = await open({ A: 'hang', B: 0 }); await sleep(900); ok('L. the League tab says which league is loading, and nothing else', /^Loading Alpha… Its teams are on the way from Sleeper\. On a slow connection this can take a few seconds\.$/.test(await S.league()), await S.league());
  let T = await S.tabs(); ok('L. no tab says to sync or add a league', !lines(T, ASK).length, lines(T, ASK)); ok('L. the places that did say it\'s loading', ['calc', 'stats', 'scout/signals', 'scout/cheat', 'scout/depth'].every(t => /Loading Alpha…/.test(T[t])), Object.entries(T).filter(([, x]) => /Loading Alpha…/.test(x)).map(([t]) => t));
  S.net.A = 0; S.free(); ok('L. then it\'s in', await S.in('A')); await sleep(1200); T = await S.tabs(); ok('L. and no tab still says so', !lines(T, /Loading Alpha|didn't load/).length && !lines(T, ASK).length, lines(T, /Loading Alpha|didn't load/)); ok('L. its teams are on the League tab', /Alpha 1\b/.test(T.league), T.league.slice(0, 200)); await done(S, 'L');
}
// ---------------------------------------------------------------- F. it doesn't load
if (want('F')) for (const [net, nm, want, again] of [[{ A: 'down' }, 'Sleeper down', /^Alpha didn't load Sleeper isn't answering right now\. The league is still saved here\. Try again$/, 1], [{ A: 'e503' }, 'an error on the league', /^Alpha didn't load Sleeper isn't answering right now\./, 1],
  [{ A: 'rosters' }, 'an error on the rosters alone', /^Alpha didn't load Sleeper isn't answering right now\./, 1], [{ A: 'json' }, 'an answer that isn\'t JSON', /^Alpha didn't load Sleeper isn't answering right now\./, 1],
  [{ A: 'gone' }, 'a league Sleeper doesn\'t have', /^Sleeper can't find Alpha No league has its ID any more\. Pick another league in the top bar, or add the new one with \+ League \(on a computer, in the settings beside Search\)\.$/, 0], [{ A: 'null' }, 'the same, as an empty answer', /^Sleeper can't find Alpha/, 0],
  [{ A: 0, values: false }, 'the values file missing', /^Alpha didn't load The site's player values didn't come through\. The league is still saved here\. Try again$/, 1]]) {
  for (const tab of ['league', 'calc']) { const S = await open({ B: 0, ...net }, { tab }); ok(`F. ${nm}: the load ends`, await S.failed()); await sleep(300); if (tab === 'calc') await S.ev(`switchTab('league')`); const x = await S.league(); ok(`F. ${nm}: the League tab says why${tab === 'calc' ? ', opened afterwards' : ''}`, want.test(x) && !ASK.test(x), x);
    if (tab === 'calc') { const T = await S.tabs(), re = again ? /Alpha didn't load\. Try Sync in the top bar\./ : /Sleeper can't find Alpha\./; ok(`F. ${nm}: the other tabs say so too, and none says it's loading or to add a league`, ['calc', 'scout/signals', 'scout/cheat', 'scout/depth'].every(t => re.test(T[t])) && !lines(T, ASK).length && !lines(T, /Loading Alpha/).length, [lines(T, ASK), lines(T, /Loading Alpha/), T.calc.slice(0, 80)]); await S.ev(`switchTab('league')`); }
    const btn = await S.page.$('[data-lgretry]'); ok(`F. ${nm}: ${again ? 'Try again is there' : 'no Try again, it wouldn\'t help'}`, !!btn === !!again);
    if (btn && tab === 'league') { S.net.A = 'hang'; S.net.values = true; await btn.click(); await sleep(250); ok(`F. ${nm}: Try again says it's loading, and the focus stays on the card`, /^Loading Alpha…/.test(await S.league()) && await S.page.evaluate(() => document.activeElement.id === 'lgEmpty'), await S.league()); S.net.A = 0; S.free(); ok(`F. ${nm}: and loads it`, await S.in('A')); await sleep(300); ok(`F. ${nm}: the card is gone`, !/didn't load|Loading Alpha/.test(await S.league()) && /Alpha 1\b/.test(await S.league())); }
    // (Dec 29, Gemini) with all of Sleeper down the page stopped before it asked for the values, and stayed on its dozen built-in players
    if (tab === 'calc') { const v = net.values !== false && again, n = await S.ev('P.length'), pill = await S.page.$eval('#syncPill', e => e.textContent); ok(`F. ${nm}: ${v ? "the players' values are up all the same, and the top bar says Sleeper isn't" : "no values either, and the top bar says so"}`, v ? n > 300 && pill === 'Sleeper unavailable' && await S.ev(`V[P.findIndex(p => p.name === "Ja'Marr Chase")] > 0`) : n < 100 && pill === 'Offline Snapshot', [n, pill]); }
    ok(`F. ${nm}: the saved leagues are as they were`, (await S.saved()).all === SAVED, await S.saved()); await done(S, `F. ${nm}`); }
}
if (want('F')) {
  // Sync pressed with nothing up: it doesn't claim it worked. A league saved without its settings has nothing to go on with, so it stops as before
  const S = await open({ A: 'down', B: 0 }); await S.failed(); await S.ev(`(window.__t = [], toast = m => window.__t.push(m))`); await S.ev('syncLiveSleeperAndFC(false)'); await sleep(1500); ok('F. Sync pressed, Sleeper still down: it says the league didn\'t load', /^Alpha didn't load\. Player values are up\.$/.test(await S.ev('window.__t.join("|")')), await S.ev('window.__t'));
  await S.ev(`(P = [], activeLeague = { id: activeLeague.id, name: 'Alpha' }, savedLeagues.length = 0)`); await S.ev('syncLiveSleeperAndFC(true)'); await sleep(800); ok('F. a league with no settings saved: it stops, and says so', await S.ev('SYNC_FAILED') === 'sleeper' && await S.page.$eval('#syncPill', e => e.textContent) === 'Offline Snapshot', await S.ev('SYNC_FAILED')); await done(S, 'F. Sync pressed');
  // the settings alone missing: its teams come, on the settings saved here, and the top bar still says something didn't
  const N = await open({ A: 'lone', B: 0 }); ok('F. only the league\'s settings missing: its teams load, on the saved ones', await N.in('A') && await N.ev('!SYNC_FAILED && P.length > 300'), await N.ev('SYNC_FAILED')); ok('F. and the top bar says Sleeper isn\'t all there', await N.page.$eval('#syncPill', e => e.textContent) === 'Sleeper unavailable'); ok('F. and the saved leagues are as they were', (await N.saved()).all === SAVED, await N.saved()); await done(N, 'F. only the settings');
}
// ---------------------------------------------------------------- S. another league
// the two embedded pages: opened, and listening for the league they're sent (got: its name, and how many teams)
const inner = S => S.page.frames().filter(f => /report\.html|bucket-explorer/.test(f.url())), frames = async S => { for (const t of ['report', 'buckets']) { await S.ev(`switchTab('${t}')`); await sleep(1500); } for (const f of inner(S)) await f.evaluate(() => { addEventListener('message', e => { if (e.data && e.data.type === 'dtc-league') window.__got = [e.data.league || '', Object.keys(e.data.teams || {}).length]; }); }); };
const got = S => Promise.all(inner(S).map(f => f.evaluate(() => window.__got || null))), inFrames = S => Promise.all(S.page.frames().filter(f => /report\.html|bucket-explorer/.test(f.url())).map(f => f.evaluate(() => document.body.innerText + [...document.querySelectorAll('[title]')].map(e => e.title).join(' '))));
if (want('S')) {
  const S = await open({ A: 0, B: 'hang' }); await S.in('A'); await frames(S); const f0 = await inFrames(S); await S.ev(`switchTab('league')`); await sleep(400); await S.pick('B'); await sleep(400);
  const x = await S.league(); ok('S. picked: the League tab says Bravo is loading, with none of Alpha\'s teams', /^Loading Bravo…/.test(x) && !/Alpha/.test(x), x); ok('S. and the top names it', (await S.page.$eval('#headerTitle', e => e.textContent)) === 'Bravo');
  S.net.B = 0; S.free(); ok('S. Bravo comes in', await S.in('B')); await sleep(1500); const T = await S.tabs(), left = lines(T, /\bAlpha \d/); ok('S. none of Alpha\'s teams on any tab or in any menu', !left.length, left.slice(0, 4)); ok('S. Bravo\'s are', /Bravo 2\b/.test(T.league) && /Bravo 3\b/.test(T.calc), T.league.slice(0, 160));
  const f = await inFrames(S); const had = f0.some(z => /Alpha \d/.test(z)); ok(`S. the Weekly Report and Profile Buckets follow${had ? '' : " (today nobody in the week's takeaways is on a roster, so no team was named before)"}`, f.length === 2 && !f.some(z => /Alpha \d/.test(z)) && (await got(S)).every(g => g && g.join() === 'Bravo,12'), [f0.map(z => /Alpha \d/.test(z)), await got(S)]); await done(S, 'S');
}
if (want('S')) {
  const S = await open({ A: 0, B: 'down' }); await S.in('A'); await frames(S); await S.ev(`(STV.owner = 'mine', st.ownerFilter = '__ME')`); await S.ev(`switchTab('league')`); await S.pick('B'); ok('S. Bravo fails', await S.failed()); await sleep(1200);
  const x = await S.league(), T = await S.tabs(), left = lines(T, /\bAlpha \d/), f = await inFrames(S); ok('S. the League tab says so', /^Bravo didn't load/.test(x), x); ok('S. none of Alpha\'s teams stay up under Bravo\'s name, on any tab or in any menu', !left.length, left.slice(0, 4)); ok('S. nor in the Weekly Report and Profile Buckets', f.length === 2 && !f.some(z => /Alpha \d/.test(z)) && (await got(S)).every(g => g && g.join() === ',0'), [f.map(z => (z.match(/.{20}Alpha \d.{20}/) || [])[0]), await got(S)]);
  ok('S. the Value chart lists everyone, not an empty "My team"', /Showing 150 of \d{3} assets/.test(T.chart), (T.chart.match(/Showing[^\n]*/) || [])[0]); await S.ev(`switchTab('league')`); await S.pick('A'); ok('S. back to Alpha: it loads', await S.in('A')); await sleep(500); ok('S. and shows', /Alpha 1\b/.test(await S.league())); ok('S. both leagues saved as they were', (await S.saved()).all === SAVED, await S.saved()); await done(S, 'S. Bravo down');
}
if (want('S')) {
  const S = await open({ A: 0, B: 0 }); await S.in('A'); S.net.A = 'down'; await S.ev('syncLiveSleeperAndFC(false)'); await S.failed(); await sleep(500); ok('S. Sync on the league that\'s up, and Sleeper is down: its teams stay', /Alpha 1\b/.test(await S.league()) && !/didn't load/.test(await S.league()), (await S.league()).slice(0, 90)); await done(S, 'S. re-sync');
}
// (Dec 26) the league answers, then the connection drops or errors partway: on a re-sync everything stays as it was; a first load still gets the values
if (want('S')) for (const [nm, bad, first] of [['all three', { drop: ['/users', '/rosters', '/traded_picks'] }, 0], ['the rosters', { drop: ['/rosters'] }, 0], ['the traded picks', { drop: ['/traded_picks'] }, 12], ['the managers', { drop: ['/users'] }, 12], ['the rosters, an error', { e5: ['/rosters'] }, 0], ['the traded picks, an error', { e5: ['/traded_picks'] }, 12]]) {
  const S = await open({ A: 0, B: 0 }), all = `JSON.stringify(owners.map(o => [T[o].n, T[o].ids.length, T[o].pk]))`; await S.in('A'); await sleep(500); const was = await S.ev(all); Object.assign(S.net, bad); await S.ev('syncLiveSleeperAndFC(false)'); await S.failed(); await sleep(500);
  ok(`S. re-sync, ${nm} missing: teams, names and picks stay`, await S.ev('owners.length') === 12 && await S.ev(all) === was, [await S.ev('owners.length'), (await S.ev(all)).slice(0, 80)]); ok(`S. re-sync, ${nm} missing: the top bar says so`, /Offline/.test(await S.page.$eval('#syncPill', e => e.textContent)), await S.page.$eval('#syncPill', e => e.textContent));
  S.net.drop = S.net.e5 = null; await S.ev('syncLiveSleeperAndFC(false)'); await S.until('!SYNC_FAILED'); await sleep(900); ok(`S. re-sync, ${nm} missing: the next Sync is clean`, await S.ev('owners.length') === 12 && !/Offline|unavailable/.test(await S.page.$eval('#syncPill', e => e.textContent)), await S.page.$eval('#syncPill', e => e.textContent)); await done(S, `S. re-sync, ${nm}`);
  const N = await open({ A: 0, B: 0, ...bad }); await N.until('P.length > 300'); await sleep(500); ok(`S. first load, ${nm} missing: player values are up, and the top bar says Sleeper isn't`, await N.ev('P.length') > 300 && await N.ev('owners.length') === first && /unavailable/.test(await N.page.$eval('#syncPill', e => e.textContent)), [await N.ev('P.length'), await N.ev('owners.length')]); await done(N, `S. first load, ${nm}`);
}
// ---------------------------------------------------------------- O. one picked while another is loading
if (want('O')) for (const [nm, net, act, end] of [['Bravo answers first', { A: 1500, B: 100 }, async S => { await S.pick('B'); }, 'B'], ['Alpha answers first', { A: 500, B: 1500 }, async S => { await S.pick('B'); }, 'B'], ['Alpha\'s teams answer after Bravo is in', { A: 0, B: 0, late: 2500 }, async S => { await S.pick('B'); }, 'B'], ['there and back', { A: 600, B: 300 }, async S => { await S.pick('B'); await sleep(150); await S.pick('A'); }, 'A'],
  ['Alpha fails after Bravo is in', { A: 'hang', B: 0 }, async S => { await S.pick('B'); await S.in('B'); S.net.A = 'down'; S.free(); }, 'B'], ['Alpha missing after Bravo is in', { A: 'hang', B: 0 }, async S => { await S.pick('B'); await S.in('B'); S.net.A = 'gone'; S.free(); }, 'B']]) {
  const S = await open(net); await sleep(350); await act(S); ok(`O. ${nm}: the picked league comes in`, await S.in(end)); await sleep(4200); const x = await S.saved(), L = end === 'A' ? S.LA : LB;
  ok(`O. ${nm}: and the page stays on it`, await S.in(end) && (await S.page.$eval('#headerTitle', e => e.textContent)) === NAME[end] && !(await S.ev('SYNC_FAILED')) && new RegExp(`${NAME[end]} \\d`).test(await S.league()), [await S.ev('activeLeague.name'), await S.ev('SYNC_FAILED')]);
  ok(`O. ${nm}: every league keeps its own settings, and this one is the one saved as open`, x.all === SAVED && x.on === L, x); ok(`O. ${nm}: the top bar isn't left on Syncing`, !/Syncing|Offline/.test(await S.page.$eval('#syncPill', e => e.textContent)), await S.page.$eval('#syncPill', e => e.textContent)); await done(S, `O. ${nm}`);
}
if (want('O')) {
  const S = await open({ A: 900, B: 0 }); await sleep(300); await S.page.evaluate(() => document.querySelector('.dorder-btn[data-dorder="maxpf"]').click()); ok('O. draft order changed while loading: it comes in', await S.in('A')); await sleep(2500); ok('O. and the change is kept', (await S.saved()).all === SAVED.replace('Team1 standings', 'Team1 maxpf') && await S.ev(`activeLeague.draftOrder`) === 'maxpf', await S.saved()); await done(S, 'O. draft order');
}
// ---------------------------------------------------------------- T. the same players
const trade = `JSON.stringify([st.A, st.B].map(x => x.map(a => (P[a.id] || {}).name)))`, set = (a, b) => `(st.A = [${a}].map(f => ({ id: P.findIndex(f) })), st.B = [${b}].map(f => ({ id: P.findIndex(f) })), all())`;
if (want('T')) {
  const S = await open({ A: 'hang', B: 0 }, { tab: 'calc' }); await sleep(700); await S.ev(set(`p => p.name === "Ja'Marr Chase"`, `p => /^Bijan/.test(p.name), p => p.pick`)); const pk = JSON.parse(await S.ev(trade))[1][1]; await S.ev(`openPlayerModal(P.findIndex(p => p.name === 'Josh Allen'))`); S.net.A = 0; S.free(); await S.in('A'); await sleep(400);
  const t = JSON.parse(await S.ev(trade)); ok('T. a trade built while loading keeps its players', t[0].join() === "Ja'Marr Chase" && t[1][0] === 'Bijan Robinson', t); ok('T. a pick this league doesn\'t list leaves it, and the page says which', t[1].length === 1 && (await S.page.evaluate(() => document.body.innerText)).includes(`${pk} isn't in this league's list, so it left the trade`), [t, pk]); ok('T. the open card is still his', await S.ev('pmCurrent().name') === 'Josh Allen' && await S.ev('pmIsOpen()'), await S.ev('pmCurrent().name')); await done(S, 'T');
}
if (want('T')) {
  const S = await open({ A: 0, B: 0 }, { tab: 'calc' }); await S.in('A'); await sleep(400); await S.ev(set(`p => p.name === 'Josh Allen', p => p.pick && p.rd === 2`, `p => p.name === "Ja'Marr Chase", p => p.pos === 'TE' && !p.pick`)); const a = await S.ev(trade), f0 = await S.ev(`(() => { const e = document.getElementById('ideaPlayerSel'); e.value = [...e.options][3].value; return P[Number(e.value)].name; })()`), i0 = await S.ev(`P.findIndex(p => p.name === 'Josh Allen')`);
  await S.ev(`(savedLeagues[0].qbValMode = '1qb', activeLeague = { ...savedLeagues[0] }, applyActiveLeagueConfig(), syncLiveSleeperAndFC(false))`); await S.until(`P.findIndex(p => p.name === 'Josh Allen') !== ${i0}`); await sleep(400); ok('T. the QB setting changed: the list is in another order now', await S.ev(`P.findIndex(p => p.name === 'Josh Allen')`) !== i0); ok('T. and the trade has the same players and pick', await S.ev(trade) === a, [a, await S.ev(trade)]); ok('T. and the Finder the same player', await S.ev(`P[Number(document.getElementById('ideaPlayerSel').value)].name`) === f0, [f0, await S.ev(`P[Number(document.getElementById('ideaPlayerSel').value)].name`)]);
  await S.ev('syncLiveSleeperAndFC(false)'); await sleep(2500); ok('T. a plain Sync changes nothing in it', await S.ev(trade) === a, await S.ev(trade)); await S.pick('B'); await S.in('B'); ok('T. another league starts with an empty trade', await S.ev(trade) === '[[],[]]', await S.ev(trade));
  // (Dec 23, Gemini) namesakes, on made-up lists: nobody turns into a man with his name
  const move = (from, to) => S.ev(`(() => { const L = (rows, z) => rows.map(([name, pos, sleeperId, pick], i) => ({ id: i, name, pos, sleeperId, pick: !!pick, z })), A = L(${JSON.stringify(from)}), B = L(${JSON.stringify(to)}), k = { A: st.A, B: st.B }; st.A = A.map((_, i) => ({ id: i })); st.B = []; const lost = movePids(A, B, true), r = JSON.stringify([st.A.map(a => a.id), lost]); st.A = k.A; st.B = k.B; return r; })()`);
  for (const [nm, from, to, want] of [
    ['his ID is there: he moves by it, past a namesake listed first', [['Josh Allen', 'QB', '17']], [['Josh Allen', 'QB', '99'], ['X', 'WR', '3'], ['Josh Allen', 'QB', '17']], [[2], []]],
    ['his ID is gone and a namesake has another: he leaves, and is named', [['Josh Allen', 'QB', '17']], [['X', 'WR', '3'], ['Josh Allen', 'QB', '99']], [[], ['Josh Allen']]],
    ['his ID is gone and one row with his name has none: that\'s him', [['Josh Allen', 'QB', '17']], [['Josh Allen', 'QB', ''], ['Josh Allen', 'QB', '99']], [[0], []]],
    ['no ID, from the built-in list, one man with his name: that\'s him', [['Josh Allen', 'QB', '']], [['X', 'WR', '3'], ['Josh Allen', 'QB', '17'], ['Josh Allen', 'LB', '5']], [[1], []]],
    ['no ID and two men with his name and position: he leaves, and is named', [['Mike Williams', 'WR', '']], [['Mike Williams', 'WR', '1'], ['Mike Williams', 'WR', '2']], [[], ['Mike Williams']]],
    ['a pick goes by its name', [['2027 1st (Mid)', 'PICK', '', 1]], [['X', 'WR', '3'], ['2027 1st (Mid)', 'PICK', '', 1], ['2027 1st (Mid)', 'PICK', '', 1]], [[1], []]],
  ]) { const r = await move(from, to); ok(`T. ${nm}`, r === JSON.stringify(want), r); }
  await done(S, 'T. QB setting');
}
// ---------------------------------------------------------------- N. none saved, a wrong ID, a phone
if (want('N')) {
  const S = await open({ A: 0, B: 0 }, { only: 1 }); await S.in('A'); await S.ev(`(savedLeagues = [], activeLeague = {}, applyActiveLeagueConfig(), syncLiveSleeperAndFC(false))`); await S.failed(); await sleep(500); ok('N. no league saved: that\'s when it says so', /^No league added yet Add your Sleeper league/.test(await S.league()), await S.league()); await S.ctx.close();
}
if (want('N')) {
  const S = await open({ A: 0, B: 0 }); await S.in('A'); await S.page.evaluate(() => { document.getElementById('btnOpenLeagueModal').click(); document.getElementById('newLeagueInput').value = '900000000000000009'; document.getElementById('btnAddLeague').click(); }); await sleep(900); const x = await S.page.$eval('#leagueModalStatus', e => e.textContent);
  ok('N. a wrong ID under + League: said plainly, and nothing changes', x === 'Could not load league: Sleeper has no league with that ID' && await S.in('A') && (await S.saved()).all === SAVED, [x, await S.saved()]); await done(S, 'N. wrong ID');
}
if (want('N')) for (const w of [390, 340]) { const S = await open({ A: 'down', B: 0 }, { width: w }); await S.failed(); await sleep(400); if (STYLED) { const b = await S.page.$eval('[data-lgretry]', e => { const r = e.getBoundingClientRect(); return [r.height, r.left, r.right]; }); ok(`N. ${w} px: Try again is a 44 px target, and nothing scrolls sideways`, b[0] >= 43.5 && b[1] >= 0 && b[2] <= w && await S.page.evaluate(() => document.documentElement.scrollWidth <= innerWidth), b); } await done(S, `N. ${w} px`); }

await browser.close(); srv.close(); if (!(pass + fail)) { console.log(`FAIL no part called ${process.env.PART}: nothing ran`); fail++; } console.log(`${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
