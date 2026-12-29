// A league's new year (Dec 24 2026). Sleeper gives a renewed league a new ID; its rookie draft is about four months later. Before this, a page on the old league kept showing last season's
// rosters as live, and one on the new league had lost every pick of the draft still to come. Made-up league (fixture.mjs, moments.mjs) and its made-up renewal, no network.
//   A. the old league, its season complete: found among your leagues for the next season, offered on every page, asked for again by a later Sync, "Not now"
//   B. the switch: its place in the list, username, QB setting and draft order stay; the old ID isn't put back, also in the owner's browser (the built-in leagues)
//   C. the new league before its draft: every pick of this season's draft is owned as Sleeper has it, and each team is worth exactly what it was in the old league
//   D. the order: last season's finals until it's set on Sleeper, then the set one (Sleeper's slot table without a set order is only its numbering); the Draft Board too
//   E. house rules (lottery, Toilet Bowl) carry over; a lottery whose order is set isn't averaged any more
//   F. while the draft is on, picks already made are gone; once it's held, or in September, or in a league before its startup draft, the next draft is the year after
//   G. last season's standings don't load: the page says so
//   H. + League with the new league's link; My Players' line; January, with the 2026 NFL season still on: no junk on any tab; phones
//   L. the same day in the old league and the renewed one: the pages read the same, but for the lines that say what season they're about
//   I. injury lists stop counting once the 18 weeks are played, and count again in August
//   K. the coming rookie class, on both price lists from mid-February, isn't a free agent anywhere until the league's own rookie draft is held
//   W. the weekly trade-card log opens the built-in IDs: it moves over to a renewed league and reads the trades made there
// Usage: PW_MODULE=<playwright> [CHROME_PATH=] OFFLINE=1 [TW_CSS=] [V=1] [ONLY=<letters of the parts below>] node tests/site/check_new_year.mjs [root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment, forecast } from './moments.mjs';
import { logCards, moveOver } from '../../scripts/log/card_log.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8799), OFF = process.env.OFFLINE === '1', FIX = path.resolve(path.dirname(new URL(import.meta.url).pathname), '../..');
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const L = '900000000000000001', N = '900000000000000002', O = '900000000000000003', O2 = '900000000000000004', D = '900000000000000099', H = { rules: '' };   // O: another league of yours, not renewed
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {').replace('const LEAGUE_RULES = { ', () => `const LEAGUE_RULES = { ${H.rules}`);
  if (u === '/draft-board.html') b = b.toString('utf8').replace('    function render() {', '    window.__ev = s => eval(s);\n    function render() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const part = k => !process.env.ONLY || process.env.ONLY.includes(k);
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x != null ? ' :: ' + String(x).slice(0, 420) : ''}`); return c; };
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const TRADED = [{ season: '2027', round: 1, roster_id: 3, owner_id: 1 }, { season: '2027', round: 2, roster_id: 5, owner_id: 1 }, { season: '2027', round: 1, roster_id: 9, owner_id: 7 }, { season: '2028', round: 1, roster_id: 1, owner_id: 4 }];
const JAN = { now: '2027-01-20T18:00Z', week: 2, type: 'post' };
// o: now / week / type (the NFL's), status of the new league, order (user -> slot, set on Sleeper), made (picks of its draft already made), old: false = no last season, empty: nobody on a
// roster yet, kind: the draft's player_type, done: that draft is complete on Sleeper, mine: false = the new league isn't among your own, com: false = no commissioner is flagged, both: the other league has renewed as well, div: two divisions of six, renewed: false = it hasn't
function world(o = {}) {
  const B = buildMoment(FIX, { ...JAN, ...(o.M || {}) }), b = B.body, copy = structuredClone, lg = b[`/league/${L}`], R = b[`/league/${L}/rosters`];
  if (o.div) R.forEach((r, i) => { r.settings.division = i < 6 ? 1 : 2; });
  b[`/league/${L}/traded_picks`] = TRADED; lg.draft_id = '1';
  const zero = r => ({ ...copy(r), players: o.empty ? null : r.players, starters: o.empty ? null : r.starters, settings: { wins: 0, losses: 0, ties: 0, fpts: 0, ...(o.div ? { division: r.settings.division } : {}) } });
  if (o.renewed !== false) {
    b[`/league/${N}`] = { ...copy(lg), league_id: N, season: '2027', status: o.status || 'pre_draft', previous_league_id: o.old === false ? null : L, draft_id: D };
    b[`/league/${N}/users`] = copy(b[`/league/${L}/users`]); b[`/league/${N}/rosters`] = R.map(zero); b[`/league/${N}/traded_picks`] = TRADED;
    const slots = Object.fromEntries(R.map(r => [r.roster_id, r.roster_id]));   // no order set: roster 1 first
    if (o.order) R.forEach(r => { slots[o.order[r.owner_id]] = r.roster_id; });
    b[`/draft/${D}`] = { draft_id: D, league_id: N, season: '2027', status: o.done || o.status === 'in_season' ? 'complete' : o.status || 'pre_draft', type: 'linear', settings: { rounds: 4, teams: 12, player_type: o.kind == null ? 1 : o.kind }, draft_order: o.order || null, slot_to_roster_id: slots };
    b[`/draft/${D}/picks`] = o.made || []; b[`/league/${N}/drafts`] = [b[`/draft/${D}`]];
  }
  b[`/league/${O}`] = { ...copy(lg), league_id: O, name: 'Other League' }; ['users', 'rosters', 'traded_picks'].forEach(k => { b[`/league/${O}/${k}`] = b[`/league/${L}/${k}`]; });
  const list = has => [{ league_id: '5', previous_league_id: '4', name: 'Another one' }, ...(has && o.renewed !== false ? [copy(b[`/league/${N}`])] : []), ...(o.both ? [{ league_id: O2, previous_league_id: O, name: 'Other League' }] : [])];   // Team2 is the commissioner
  b['/user/u1/leagues/nfl/2027'] = list(o.mine !== false); b['/user/u2/leagues/nfl/2027'] = b['/user/u3/leagues/nfl/2027'] = list(true); if (o.com !== false) b[`/league/${L}/users`][1].is_owner = true;
  if (o.edit) o.edit(B);
  return B;
}
const lgOf = (id, x = {}) => ({ id, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto', ...x });
async function open(o, { id = L, saved, dead, slow, width = 1280, hash = 'calc', tw = 0 } = {}) {
  const B = world(o), S = { dead: dead || (() => false), n: {} }, ctx = await browser.newContext({ viewport: { width, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = [];
  await page.clock.setFixedTime(new Date((o.M || JAN).now || JAN.now)); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([a, s]) => { try { if (!localStorage.getItem('dtv_hub_leagues_v2')) { localStorage.setItem('dtv_hub_active_league_v2', a); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify(s)); } } catch (e) { /* */ } }, [id, saved || [lgOf(id)]]);
  const js = (route, x) => route.fulfill({ body: JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, async route => {
    const url = route.request().url(); if (slow && slow.test(url)) await sleep(6000); const u = new URL(url), p = u.pathname.replace('/v1', ''); S.n[p] = (S.n[p] || 0) + 1;
    if (S.dead(url)) return u.host.startsWith('localhost') ? route.fulfill({ status: 404, body: '' }) : route.fulfill({ status: 503, body: '', headers: { 'access-control-allow-origin': '*' } });
    if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1); return B.files[f] && fs.existsSync(path.join(ROOT, f)) ? js(route, B.files[f](JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')))) : route.continue(); }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(route, B.sleeperProj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) { const y = +u.pathname.split('/').pop(); return js(route, y === 2027 && ((o.M || JAN).now || JAN.now) < '2027-05-13' ? [] : B.schedOf(y)); }   // the NFL posts its schedule in May: Sleeper's 2027 list was empty on Dec 24 2026
      return js(route, B.body[p] !== undefined ? B.body[p] : []); }
    if (/open-meteo/.test(u.host)) return js(route, forecast(url));
    if (/fantasycalc/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  const ev = s => page.evaluate(x => window.__ev(x), s), css = async () => { if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') }); };
  const ready = async (n = 12) => { for (let i = 0; i < 40; i++) { try { if (await ev(`owners.length >= ${n} && !!V`)) break; } catch (e) { /* */ } await sleep(300); } await sleep(700); };
  await page.goto(`http://localhost:${PORT}/index.html#${hash}`); await css(); await ready();
  return { B, S, ctx, page, errs, ev, ready, css, bar: () => page.evaluate(() => { const e = document.getElementById('renewBar'); return e && !e.classList.contains('hidden') ? e.innerText.replace(/\s+/g, ' ').trim() : ''; }) };
}
const TEAMS = `Object.fromEntries(owners.map(o => [T[o].rid, { v: T[o].ids.concat(T[o].pk.map(x => x[0])).reduce((s, i) => s + (V[i] || 0), 0), slot: T[o].slot, pk: T[o].pk.map(x => P[x[0]].name).sort() }]))`;
const J = x => JSON.stringify(x), own = (y, rds = 4) => { const by = {}; for (let r = 1; r <= 12; r++) by[r] = 0; for (let rd = 1; rd <= rds; rd++) for (let r = 1; r <= 12; r++) { const t = TRADED.find(z => z.season === String(y) && z.round === rd && z.roster_id === r); by[t ? t.owner_id : r]++; } return by; };
const count = (T, y) => Object.fromEntries(Object.entries(T).map(([r, t]) => [r, t.pk.filter(n => n.startsWith(`${y} `)).length]));
const strip = page => page.evaluate(() => ({ t: document.getElementById('draftOrderStrip').closest('#view-league > *').querySelector('h2').textContent.replace(/\s+/g, ' ').trim(), from: (e => (e.classList.contains('hidden') ? '' : e.textContent))(document.getElementById('draftOrderFrom')), by: !document.getElementById('draftOrderBy').classList.contains('hidden'), sub: document.getElementById('draftOrderSub').textContent, cells: [...document.getElementById('draftOrderStrip').children].map(c => [...c.children].map(z => z.textContent.replace(/\s+/g, ' ').trim())) }));

// ---- A, B: the old league, then the switch
let before = null;
if (part('A')) {
  const S = await open({}), { page, ev } = S; { await ev(`switchTab('league')`); await sleep(600); const st = await strip(page); ok('D the old league\'s strip says nothing about last season', st.t === 'Projected 2027 Draft Order' && !st.from && st.by && !/hasn't been held/.test(st.sub), J([st.t, st.from, st.sub])); } before = JSON.parse(await ev(`JSON.stringify(${TEAMS})`));
  const t = await S.bar(); ok('A the renewed league is offered: its name, the new season, what this page still has', /Test League has renewed for 2027\./.test(t) && /still has the 2026 rosters/.test(t) && /Switch to 2027/.test(t) && /Not now/.test(t), t);
  let on = true; for (const tab of ['league', 'mine', 'scout', 'weather', 'about', 'chart']) { await ev(`switchTab('${tab}')`); await sleep(250); on = on && !!(await S.bar()); } ok('A it stays up from page to page', on);
  ok('A your leagues are asked for once, however many leagues ask, and nobody else\'s when it\'s there', S.S.n['/user/u1/leagues/nfl/2027'] === 1 && !S.S.n['/user/u2/leagues/nfl/2027'], J([S.S.n['/user/u1/leagues/nfl/2027'], S.S.n['/user/u2/leagues/nfl/2027']]));
  const mine = async () => { await ev(`switchTab('mine')`); await sleep(900); return page.evaluate(() => document.getElementById('mypRoot').innerText.replace(/\s+/g, ' ')); }, line = /Test League has renewed for 2027, so what's here is last season's roster\. Switch to 2027/;
  ok('H My Players doesn\'t repeat the bar', !line.test(await mine())); await page.click('button[data-renew="no"]'); ok('A "Not now" puts it away', !(await S.bar())); { const m = await mine(); ok('H then My Players still says it', line.test(m), m.slice(0, 500)); } await ev(`syncLiveSleeperAndFC(true)`); await sleep(1500); ok('A and it stays away after another sync', !(await S.bar()));
  await ev(`RENEW.no = {}; renewDraw(); savedLeagues[0].draftOrder = 'maxpf'; savedLeagues[0].qbValMode = '1qb'; savedLeagues.push({ ...savedLeagues[0], id: '7', name: 'Second' }); saveLeaguesToStorage(); 1`);
  await page.click('button[data-renew="go"]'); await sleep(400); await S.ready(); await sleep(900);
  const sv = JSON.parse(await page.evaluate(() => localStorage.getItem('dtv_hub_leagues_v2'))), a = sv[0];
  ok('B the switch: the new ID in the old one\'s place, your username, QB setting and draft order kept', sv.length === 2 && a.id === N && sv[1].id === '7' && a.me === 'Team1' && a.qbValMode === '1qb' && a.draftOrder === 'maxpf' && J(a.was) === J([L]), J(sv.map(l => [l.id, l.me, l.qbValMode, l.draftOrder, l.was])));
  const now = JSON.parse(await ev(`JSON.stringify([activeLeague.id, activeLeague.season, owners.length, document.getElementById('leagueSel').value, localStorage.getItem('dtv_hub_active_league_v2')])`)); ok('B the page is on the new league', now[0] === N && now[1] === 2027 && now[2] === 12 && now[3] === N && now[4] === N, J(now));
  ok('B and the offer is gone', !(await S.bar()));
  await page.reload(); await S.css(); await S.ready(); ok('B still so after a reload', await ev('activeLeague.id') === N && await ev('savedLeagues.length') === 2 && await ev('DRAFT_YEARS[0]') === 2027, await ev('JSON.stringify(savedLeagues.map(l => l.id))'));
  ok('A B no page errors', !S.errs.length, S.errs.join(' | ')); await S.ctx.close();
}
if (part('B')) { // the owner's browser: built-in leagues are put back when missing, but not one that is already in its new year
  const S = await open({}, { id: N, saved: [lgOf(N)] }), defs = JSON.parse(await S.ev('JSON.stringify(DEFAULT_LEAGUES.map(d => [d.id, d.me]))'));
  const run = (list, url = '') => S.ev(`(() => { localStorage.setItem(LEAGUES_KEY, ${J(J(list))}); history.replaceState(null, '', ${J(`/index.html${url}`)}); loadSavedLeagues(); return JSON.stringify(savedLeagues.map(l => l.id)); })()`).then(JSON.parse);
  const a = await run([lgOf(N, { me: defs[0][1], was: [defs[0][0]] }), lgOf(defs[1][0], { me: defs[1][1] })]); ok('B a built-in league in its new year isn\'t put back beside itself; the missing ones still are', !a.includes(defs[0][0]) && a.includes(N) && defs.slice(1).every(d => a.includes(d[0])) && a.length === defs.length, J(a));
  const b = await run([lgOf(N, { me: defs[0][1], was: [defs[0][0]] })], `?me=${defs[0][1]}`); ok('B nor by the ?me= link', !b.includes(defs[0][0]) && b.length === defs.length, J(b));
  await run([lgOf(N, { me: '', was: [defs[0][0]] })], `?me=${defs[0][1]}`); const c = JSON.parse(await S.ev('JSON.stringify(savedLeagues.filter(l => l.id === ACTIVE_ID).map(l => l.me))'.replace('ACTIVE_ID', `'${N}'`))); ok('B and that link gives the renewed league its username', J(c) === J([defs[0][1]]), J(c)); await S.ctx.close();
}
if (part('N')) for (const [nm, o, x] of [['the league hasn\'t renewed', { renewed: false }], ['its season isn\'t complete', { M: { now: '2026-12-27T19:30Z', week: 16, type: 'regular' } }], ['there\'s no username and no commissioner to ask', { com: false }, { saved: [lgOf(L, { me: '' })] }], ['Sleeper doesn\'t answer about your leagues', {}, { dead: u => /\/user\//.test(u) }]]) {
  const S = await open(o, x); ok(`A nothing is offered when ${nm}`, !(await S.bar()) && await S.ev('activeLeague.id') === L, await S.bar());
  if (/hasn't/.test(nm)) { await S.ev('syncLiveSleeperAndFC(true)'); await sleep(1800); ok('A and a second sync seconds later uses the same answer, found or not', S.S.n['/user/u1/leagues/nfl/2027'] === 1 && S.S.n['/user/u2/leagues/nfl/2027'] === 1, J([S.S.n['/user/u1/leagues/nfl/2027'], S.S.n['/user/u2/leagues/nfl/2027']]));
    // it renews while the page is open: a Sync two minutes later finds it, and so does coming back to the tab after an hour (the page loads itself again)
    S.B.body['/user/u1/leagues/nfl/2027'].push({ league_id: N, previous_league_id: L, name: 'Test League' }); await S.page.clock.setFixedTime(new Date('2027-01-20T18:02Z'));
    await S.ev('syncAll(false)'); await sleep(1800); ok('A renewed just now, on this very page: Sync finds it', /Test League has renewed for 2027/.test(await S.bar()), J([S.S.n['/user/u1/leagues/nfl/2027'], await S.bar()])); }
  if (/hasn't/.test(nm)) { const S2 = await open(o, x); S2.B.body['/user/u1/leagues/nfl/2027'].push({ league_id: N, previous_league_id: L, name: 'Test League' }); await S2.page.clock.setFixedTime(new Date('2027-01-20T19:05Z'));
    await S2.ev(`(() => { AWAY_AT = Date.now() - 36e5; document.dispatchEvent(new Event('visibilitychange')); return 1; })()`); for (let i = 0; i < 40 && !/has renewed/.test(await S2.bar()); i++) await sleep(250); ok('A and a page left open finds it when you come back to it', /Test League has renewed for 2027/.test(await S2.bar()), await S2.bar()); await S2.ctx.close(); }
  if (/complete/.test(nm)) ok('A and nothing is asked for during a season', !S.S.n['/user/u1/leagues/nfl/2027']);
  if (/answer/.test(nm)) { for (let i = 0; i < 40 && (S.S.n['/user/u2/leagues/nfl/2027'] || 0) < 3; i++) await sleep(300); await sleep(500);   // newlook.js asks three times
    S.S.dead = () => false; await S.ev('syncLiveSleeperAndFC(true)'); await sleep(2200); ok('A the next sync asks again', /renewed for 2027/.test(await S.bar())); } await S.ctx.close();
}
if (part('N')) for (const [nm, o, x] of [['your team there is under another username, or somebody else\'s', { mine: false }, {}], ['there\'s no username (a visitor)', {}, { saved: [lgOf(L, { me: '' })] }]]) {
  const S = await open(o, x); ok(`A found through a commissioner when ${nm}`, /renewed for 2027/.test(await S.bar()), J(Object.keys(S.S.n).filter(k => /user/.test(k)))); await S.ctx.close(); }
if (part('M')) { // two of yours have renewed: one list tells about both, and one tap moves both
  const S = await open({ both: true }, { saved: [lgOf(O, { name: 'Other League', draftOrder: 'maxpf' }), lgOf(L), lgOf('7', { name: 'Third' })], id: L }), t = await S.bar(); ok('A two of yours have renewed: the bar says so, from one request', /Another of your leagues has renewed too\. Switch to 2027 ?Switch all 2 ?Not now$/.test(t) && S.S.n['/user/u1/leagues/nfl/2027'] === 1, t);
  await S.page.click('button[data-renew="all"]'); await sleep(500); const asked = Object.keys(S.S.n).filter(k => /rosters/.test(k) && !k.includes(L) && !k.includes(N)); await S.ready(); const sv = JSON.parse(await S.page.evaluate(() => localStorage.getItem('dtv_hub_leagues_v2'))); ok('B "Switch all" moves both, each in its place with its settings, and opens this one', J(sv.map(l => [l.id, l.draftOrder || '', (l.was || []).join()])) === J([[O2, 'maxpf', O], [N, '', L], ['7', '', '']]) && await S.ev('activeLeague.id') === N && !(await S.bar()), J(sv.map(l => [l.id, l.draftOrder, l.was]))); ok('B and only the open one is read', !asked.length, J(asked)); await S.ctx.close();
}
if (part('M')) { // the new league was already on the list, added by hand before this existed: one entry after the switch, and nothing you'd set is lost
  const S = await open({}, { saved: [lgOf('7', { name: 'Third' }), lgOf(L, { draftOrder: 'maxpf', qbValMode: 'sf' }), lgOf(N, { name: 'Test League', me: '', prevId: L })], id: L }); await S.bar(); await S.page.click('button[data-renew="go"]'); await sleep(500); await S.ready(); const sv = JSON.parse(await S.page.evaluate(() => localStorage.getItem('dtv_hub_leagues_v2')));
  ok('B both years were saved: one entry, in the old one\'s place, with the username and settings only the old one had', J(sv.map(l => [l.id, l.me, l.draftOrder || '', l.qbValMode, (l.was || []).join()])) === J([['7', 'Team1', '', 'auto', ''], [N, 'Team1', 'maxpf', 'sf', L]]) && await S.ev('activeLeague.id + activeLeague.me') === N + 'Team1', J(sv.map(l => [l.id, l.me, l.draftOrder, l.qbValMode, l.was]))); await S.ctx.close();
  const Z = await open({}, { saved: [lgOf(L, { draftOrder: 'maxpf', qbValMode: 'sf' }), lgOf(N, { me: 'Team2', draftOrder: 'standings', qbValMode: '1qb', prevId: L })], id: L }); await Z.bar(); await Z.page.click('button[data-renew="go"]'); await sleep(500); await Z.ready(); const z = JSON.parse(await Z.page.evaluate(() => localStorage.getItem('dtv_hub_leagues_v2')));
  ok('B what you had set on the new one stays', J(z.map(l => [l.id, l.me, l.draftOrder, l.qbValMode])) === J([[N, 'Team2', 'standings', '1qb']]), J(z.map(l => [l.id, l.me, l.draftOrder, l.qbValMode]))); await Z.ctx.close();
}
if (part('T')) { // two tabs: one still on last season's league when the other switches
  const S = await open({}, { saved: [lgOf(L), lgOf('7', { name: 'Third' })] }), { ev } = S, st = () => S.page.evaluate(() => JSON.parse(localStorage.getItem('dtv_hub_leagues_v2')).map(l => l.id));
  await S.page.evaluate(([a, n]) => { const x = JSON.parse(localStorage.getItem('dtv_hub_leagues_v2')); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify(x.map(l => (l.id === a ? { ...l, id: n, was: [a] } : l)))); }, [L, N]);   // the other tab
  await ev('saveLeaguesToStorage()'); const a = await st(); ok('B a tab still showing last season\'s league keeps it for itself', J(a.slice().sort()) === J(['7', L, N].sort()), J(a));
  await ev(`(activeLeague = { ...savedLeagues.find(l => l.id === '7') }, saveLeaguesToStorage(), 1)`); const b = await st(); ok('B and it goes once that tab moves on: one entry a league', J(b.slice().sort()) === J(['7', N].sort()), J(b));
  const c = JSON.parse(await ev(`(() => { localStorage.setItem(LEAGUES_KEY, ${J(J([lgOf(L), lgOf(N, { was: [L] }), lgOf('7')]))}); localStorage.setItem(ACTIVE_LG_KEY, '${L}'); loadSavedLeagues(); return JSON.stringify([savedLeagues.map(l => l.id), activeLeague.id]); })()`)); ok('B a page opened on the old one lands on the new one', J(c) === J([[N, '7'], N]), J(c));
  const d = JSON.parse(await ev(`(() => { localStorage.setItem(LEAGUES_KEY, ${J(J([lgOf(N, { was: [L] }), lgOf(L, { keep: true })]))}); loadSavedLeagues(); saveLeaguesToStorage(); return JSON.stringify(savedLeagues.map(l => l.id)); })()`)); ok('B last season\'s league added back by hand stays', J(d) === J([N, L]), J(d)); await S.ctx.close();
}
if (part('M')) { // a team of yours under another username: the open league's lists don't know about it, so My Players asks for itself
  const S = await open({ mine: false, com: false }, { id: O, saved: [lgOf(O, { name: 'Other League' }), lgOf(L, { me: 'Team3' })] }); await S.ev(`switchTab('mine')`); await sleep(1800);
  const t = await S.page.evaluate(() => document.getElementById('mypRoot').innerText.replace(/\s+/g, ' ')); ok('H My Players asks for each league under its own username', /Test League has renewed for 2027/.test(t), J(Object.keys(S.S.n).filter(k => /user/.test(k)))); await S.ctx.close();
}
if (part('M')) { // a league that isn't the open one: My Players finds it and switches it, and the open one stays
  const S = await open({}, { id: O, saved: [lgOf(O, { name: 'Other League' }), lgOf(L, { qbValMode: '1qb' })] }), { page, ev } = S, txt = () => page.evaluate(() => document.getElementById('mypRoot').innerText.replace(/\s+/g, ' '));
  await ev(`switchTab('mine')`); await sleep(1500); const t = await txt(); ok('H My Players says a league that isn\'t open has renewed', /Test League has renewed for 2027/.test(t) && !/Other League has renewed/.test(t) && !(await S.bar()), t.slice(0, 500));
  await page.click('#mypRoot button[data-myp="renew"]'); await sleep(1800); const sv = JSON.parse(await page.evaluate(() => localStorage.getItem('dtv_hub_leagues_v2'))), u = await txt();
  ok('H its switch is saved at once and the open league stays open', J(sv.map(l => [l.id, l.qbValMode])) === J([[O, 'auto'], [N, '1qb']]) && await ev('activeLeague.id') === O, J(sv.map(l => [l.id, l.qbValMode]))); ok('H and the page has the new league', !/has renewed/.test(u) && /2 of 2|On more than one of your teams \(24\)/.test(u), u.slice(0, 600)); await S.ctx.close();
}
// ---- C, D: the new league before its draft
if (part('C')) {
  if (!before) { const O = await open({}); before = JSON.parse(await O.ev(`JSON.stringify(${TEAMS})`)); await O.ctx.close(); }
  const S = await open({}, { id: N }), { page, ev } = S, T = JSON.parse(await ev(`JSON.stringify(${TEAMS})`)), yrs = JSON.parse(await ev('JSON.stringify([DRAFT_YEARS, DRAFT_DUE])'));
  ok('C the next draft is this season\'s own, still to come', J(yrs) === J([[2027, 2028, 2029], { set: false, last: 2026 }]), J(yrs));
  ok('C every 2027 pick is with the team Sleeper has it with', J(count(T, 2027)) === J(own(2027)) && Object.values(count(T, 2027)).reduce((a, b) => a + b) === 48, J(count(T, 2027)));
  ok('C each team is worth exactly what it was in the old league, to the pick', J(T) === J(before), Object.keys(T).filter(r => J(T[r]) !== J(before[r])).map(r => `${r}: ${T[r].v} / ${before[r].v} slot ${T[r].slot} / ${before[r].slot}`).join('; '));
  await page.evaluate(() => { try { localStorage.setItem('dtc_lgsub', 'draft'); } catch (e) { /* */ } }); await ev(`switchTab('league')`); await sleep(900);
  const st = await strip(page), R = S.B.body[`/league/${L}/rosters`], rec = r => `${R[r - 1].settings.wins}-${R[r - 1].settings.losses}`;
  ok('D the strip: projected, and why', st.t === 'Projected 2027 Draft Order' && st.by && st.from === 'By last season\'s finish, until your league sets the order on Sleeper.' && /^The 2027 draft hasn't been held yet, so its picks are still in play\. Worst record picks first/.test(st.sub), J([st.t, st.from, st.sub]));
  // (Dec 24) worst record first among the teams that missed the playoffs, then the playoff teams in the order last season's bracket put them out, the champion last
  const out = {}; S.B.body[`/league/${L}/winners_bracket`].filter(g => g.p == null || g.p === 1).forEach(g => { out[g.l] = g.r; if (g.p === 1) out[g.w] = 9; }); const up = S.B.order.slice().reverse(), want = [...up.filter(r => !out[r]), ...up.filter(r => out[r]).sort((a, b) => out[a] - out[b])];
  ok('D worst record of last season first, then the playoff teams as they went out, with that record', st.cells.length === 12 && st.cells.every((c, i) => { const r = want[i]; return c[1] === `Team ${r}` && c[2].startsWith(`${rec(r)} · `) && !/ 0 PF$/.test(c[2]); }), J(st.cells));
  // Sleeper has no schedule for a league before its draft (every week comes back empty): no games, no odds. The old card gave half the league 100% and the rest 0%
  { const po = await page.evaluate(() => document.getElementById('playoffCard').textContent.replace(/\s+/g, ' ')), tr = await ev(`(() => { st.A = [{ id: T.team1.ids[2] }]; st.B = [{ id: T.team2.ids[2] }]; st.tA = 'team1'; st.tB = 'team2'; const x = [!!playoffData(), playoffModel(), tradeOddsStrip(new Set([T.team1.ids[2]]), new Set([T.team2.ids[2]]))]; st.A = []; st.B = []; return JSON.stringify(x); })()`);
    ok('C no schedule yet: the playoff card says so, with no odds, and a trade\'s strip is empty', /hasn't posted this league's 2027 schedule yet/.test(po) && !/%/.test(po) && tr === '[true,null,""]', `${po.slice(0, 200)} | ${tr}`); }
  ok('C nor if a schedule were up before the draft: the records are still last season\'s', await ev(`(() => { const w = PLAYOFF.data.weeks; PLAYOFF.data.weeks = w.map(() => owners.map((o, j) => ({ roster_id: T[o].rid, matchup_id: 1 + (j >> 1), points: 0 }))); const m = playoffModel(); PLAYOFF.data.weeks = w; return m === null; })()`));
  ok('C a 2027 pick can be put in a trade', await ev(`(() => { const id = T.team1.pk.find(x => P[x[0]].year === 2027 && P[x[0]].rd === 1)[0]; return V[id] > 0 && !!P[id].slot; })()`));
  ok('C no page errors', !S.errs.length, S.errs.join(' | ')); await ev(`switchTab('draft')`); await sleep(3500);
  const fr = page.frames().find(f => f.url().includes('draft-board.html')), M = await fr.evaluate(() => { const m = window.__ev('model()'); return { season: m.season, src: m.orderSrc, slots: m.slotRid, own: m.rows.flatMap(r => r.cells.filter(Boolean).map(c => `${c.r}.${c.s}:${c.owner}`)), pk: window.__ev('CTX.pk && CTX.pk.year') }; });
  ok('D the Draft Board: the same order, called projected, with this draft\'s values', M.season === 2027 && M.pk === 2027 && /^projected order/.test(M.src) && Object.entries(M.slots).every(([s, r]) => T[r].slot === Number(s)), J([M.season, M.pk, M.src, M.slots])); await S.ctx.close();
}
if (part('D')) { // the order set on Sleeper
  const order = Object.fromEntries(Array.from({ length: 12 }, (_, i) => [`u${i + 1}`, ((i * 5) % 12) + 1])), S = await open({ order }, { id: N }), { page, ev } = S, T = JSON.parse(await ev(`JSON.stringify(${TEAMS})`));
  ok('D the order set on Sleeper wins', Object.entries(T).every(([r, t]) => t.slot === order[`u${r}`]) && await ev('DRAFT_DUE.set') === true, J(Object.entries(T).map(([r, t]) => [r, t.slot, order[`u${r}`]])));
  const p = `2027 1.${String(order.u3).padStart(2, '0')}`; ok('D and each pick is named and priced by it', T[1].pk.includes(p) && T[1].pk.includes(`2027 1.${String(order.u1).padStart(2, '0')}`), J(T[1].pk));
  await page.evaluate(() => { try { localStorage.setItem('dtc_lgsub', 'draft'); } catch (e) { /* */ } }); await ev(`switchTab('league')`); await sleep(900); const st = await strip(page);
  ok('D the strip says whose order it is', st.t === 'The 2027 Draft Order' && !st.by && st.from === 'Your league set this order on Sleeper.' && /^The 2027 draft hasn't been held yet, so its picks are still in play, each at its real slot\.$/.test(st.sub.trim()), J([st.t, st.by, st.from, st.sub]));
  await ev(`switchTab('draft')`); await sleep(3500); const fr = page.frames().find(f => f.url().includes('draft-board.html')), M = await fr.evaluate(() => { const m = window.__ev('model()'); return { src: m.orderSrc, slots: m.slotRid }; });
  ok('D the Draft Board: Sleeper\'s order', M.src === 'Sleeper draft order' && Object.entries(M.slots).every(([s, r]) => T[r].slot === Number(s)), J(M)); await S.ctx.close();
}
// ---- E: house rules
if (part('E')) {
  H.rules = `'${L}': QUOTA_LOTTERY_RULES, `; const lot = { draftOrder: 'standings', draftLottery: true }, LV = `JSON.stringify([!!rulesOf(activeLeague), [1, 5, 10, 11].map(s => !!P[PICK_LOOKUP['2027_1_' + s]].lot), SLOT_BY_RID])`;
  const A = await open({ div: true }, { saved: [lgOf(L, lot)] }), a = JSON.parse(await A.ev(LV)); await A.ctx.close();
  const Q = await open({ div: true }, { id: N, saved: [lgOf(N, lot)] }), q = JSON.parse(await Q.ev(LV)); ok('E the lottery and the division quotas carry over by last year\'s ID', a[0] && J(a) === J(q) && J(q[1]) === J([true, true, true, false]), `${J(a)} | ${J(q)}`); await Q.ctx.close();
  const order = Object.fromEntries(Array.from({ length: 12 }, (_, i) => [`u${i + 1}`, 12 - i])), W = await open({ div: true, order }, { id: N, saved: [lgOf(N, lot)] }), w = JSON.parse(await W.ev(LV)); ok('E once the lottery\'s order is set, no pick is an average of the draw', w[0] && w[1].every(x => !x), J(w)); await W.ctx.close();
  ok('E and by the IDs a saved league had before', await (async () => { const Z = await open({}, { id: N, saved: [lgOf(N)] }), r = await Z.ev(`[rulesOf({ id: 'x', was: ['y', '${L}'], prevId: 'z' }), rulesOf({ id: 'x', was: ['y'], prevId: 'z' }), rulesOf(null)].map(x => (x ? 1 : 0)).join('')`); await Z.ctx.close(); return r === '100'; })());
  H.rules = `'${L}': DIV_BRACKET_RULES, `;   // the Toilet Bowl's picks come from last season's brackets
  const C1 = await open({ M: { ...JAN, field: 8, div: true } }, { saved: [lgOf(L)] }), c1 = await C1.ev('JSON.stringify([SLOT_BY_RID, BRACKET_NOTE])'); await C1.ctx.close();
  const C2 = await open({ M: { ...JAN, field: 8, div: true } }, { id: N }), c2 = await C2.ev('JSON.stringify([SLOT_BY_RID, BRACKET_NOTE])'); ok('E Toilet Bowl and final results of last season still pin their picks', c1 === c2 && /set by Sleeper's Toilet Bowl/.test(c2), `${c1} | ${c2}`); await C2.ctx.close(); H.rules = '';
}
// ---- F: the draft on, held, or elsewhere
if (part('F')) {
  const made = [[1, 1], [1, 2], [1, 3], [2, 1]].map(([round, draft_slot], i) => ({ round, draft_slot, pick_no: i + 1, roster_id: 1, player_id: String(i), is_keeper: null })), S = await open({ status: 'drafting', made }, { id: N }), T = JSON.parse(await S.ev(`JSON.stringify(${TEAMS})`)), all = Object.values(T).flatMap(t => t.pk);
  ok('F while the draft is on, picks already made are gone and the rest are still there', !['2027 1.01', '2027 1.02', '2027 1.03', '2027 2.01'].some(n => all.includes(n)) && all.filter(n => n.startsWith('2027 ')).length === 44, all.filter(n => n.startsWith('2027 ')).length); await S.ctx.close();
}
if (part('F')) for (const [nm, o, x, y0] of [['the draft is held (August)', { status: 'in_season', M: { now: '2027-08-20T18:00Z', week: 1, type: 'pre' } }, {}, 2028], ['September comes and it was never held on Sleeper', { M: { now: '2027-09-02T18:00Z', week: 4, type: 'pre' } }, {}, 2028], ['August 31, not held yet', { M: { now: '2027-08-31T18:00Z', week: 4, type: 'pre' } }, {}, 2027],
  ['the rookie draft is complete but the league is still marked as before it', { done: true }, {}, 2028], ['another kind of draft is complete, the rookie draft isn\'t', { done: true, kind: 0 }, {}, 2027],
  ['a first-year league with players and a rookie draft to come', { old: false }, {}, 2027], ['a first-year league drafting from everyone', { old: false, kind: 0 }, {}, 2028], ['a league before its startup draft', { old: false, empty: true }, {}, 2028]]) {
  const S = await open(o, { id: N, ...x }); const g = await S.ev('DRAFT_YEARS[0]'); ok(`F ${nm}: the next draft is ${y0}`, g === y0, g);
  if (/August\)/.test(nm)) { await S.ev(`switchTab('league')`); await sleep(900); const z = await S.ev(`JSON.stringify([!!playoffData(), playoffModel(), document.getElementById('playoffCard').textContent.replace(/\\s+/g, ' '), T.team1.r, DRAFT_DUE])`).then(JSON.parse); ok('F after the draft, with no schedule up yet: still no odds, and the records are this season\'s', z[0] && z[1] === null && /hasn't posted this league's 2027 schedule yet/.test(z[2]) && z[3] === '0-0' && z[4] === null, J(z)); }
  await S.ctx.close();
}
// ---- G: last season's standings don't come
if (part('G')) { const S = await open({}, { id: N, dead: u => new RegExp(`league/${L}/rosters`).test(u) }), x = JSON.parse(await S.ev(`JSON.stringify([document.getElementById('syncPill').textContent, document.getElementById('syncStatus').textContent, DRAFT_YEARS[0]])`)); ok('G last season\'s standings don\'t load: the page says so, the picks stay', x[0] === 'Sleeper unavailable' && /last season's standings/.test(x[1]) && x[2] === 2027, J(x)); await S.ctx.close(); }
// ---- H: + League with the new link; J: January's and February's tabs; P: phones
if (part('H')) {
  const S = await open({}, { saved: [lgOf(L, { qbValMode: '1qb', draftOrder: 'maxpf' }), lgOf('7')] }), { page, ev } = S, add = id => page.evaluate(id => { document.getElementById('btnOpenLeagueModal').click(); document.getElementById('newLeagueInput').value = `https://sleeper.com/leagues/${id}/team`; document.getElementById('newLeagueUser').value = ''; document.getElementById('btnAddLeague').click(); }, id); await add(N); await sleep(2500);
  const sv = JSON.parse(await ev('JSON.stringify(savedLeagues.map(l => [l.id, l.me, l.qbValMode, l.draftOrder, l.was || null]))')); ok('H + League with the new link takes last season\'s place', sv.length === 2 && J(sv[0]) === J([N, 'Team1', '1qb', 'maxpf', [L]]) && sv[1][0] === '7', J(sv)); await add(L); await sleep(2500); const s2 = JSON.parse(await ev('JSON.stringify([savedLeagues.map(l => [l.id, !!l.keep]), activeLeague.id])')); ok('H and last season\'s can be added back to look at', J(s2) === J([[[N, false], ['7', false], [L, true]], L]), J(s2)); await S.page.click('button[data-renew="go"]').catch(() => {}); await sleep(1500); const s3 = JSON.parse(await ev('JSON.stringify([savedLeagues.map(l => [l.id, l.me, l.qbValMode, !!l.keep]), activeLeague.id])')); ok('H and switching from there leaves one entry, with the new league\'s settings', J(s3) === J([[['7', 'Team1', 'auto', false], [N, 'Team1', '1qb', false]], N]), J(s3)); await S.ctx.close();
}
// ---- L: what a renewal changes on the pages, on the same day
if (part('L')) {
  const TR = `(() => { const k = r => owners.find(o => T[o].rid === r), a = k(1), b = k(3), top = o => T[o].ids.slice().sort((x, y) => V[y] - V[x]); st.tA = a; st.tB = b; st.A = [{ id: top(a)[0], via: '' }]; st.B = [{ id: top(b)[1], via: '' }, { id: top(b)[4], via: '' }, { id: T[b].pk[0][0], via: '' }]; renderCalc(); return true; })()`, got = {};
  for (const id of [L, N]) { const S = await open({}, { id, saved: [lgOf(id, id === N ? { was: [L] } : {})] }), { page, ev } = S, X = got[id] = {}, main = () => page.evaluate(() => document.querySelector('main').innerText.split('\n').map(x => x.trim()).filter(Boolean)); await ev('muEnsureNames()');
    X.arch = await ev(`JSON.stringify(owners.map(o => teamArchetype(o).label))`); X.line = await ev(`JSON.stringify((() => { const s = owners.map(o => solveLineup(T[o].ids, id => P[id].rdv || 0, waiverFill('rdv')).total), r = s.map(x => s.filter(y => y > x).length / (s.length - 1)); return r.map(x => (x <= 0.33 ? 'Contender' : x >= 0.67 ? 'Rebuild' : 'Retool')); })())`);
    X.scale = await ev(`[lineupScale().weeks >= 3, lineupScale().k].join()`); await ev(`lineupScale = () => ({ k: 1, cv: null, weeks: 0 })`); /* so does the lineup scale, and with it the order of a trade's reasons (Dec 24: that day's prices put two of them close enough to swap) */
    await ev(`teamArchetype = o => ({ archetype: 'retool', label: 'Retool', team: T[o] || { r: '0-0' } }); recompute();`); /* team types are checked by themselves: they do change (below) */ await ev(TR); await sleep(2500); X['a trade'] = await main();
    for (const [t, sub] of [['chart'], ['league', 'rankings'], ['league', 'draft'], ['scout', 'signals'], ['scout', 'waivers'], ['scout', 'cheat']]) { await ev(`switchTab('${t}')`);
      if (t === 'league') await page.click(`#lgTabs [data-lgsub="${sub}"]`); if (t === 'scout') await page.evaluate(k => { document.querySelector(`#scTabs [data-scsub="${k === 'cheat' ? 'waivers' : k}"]`).click(); if (k !== 'signals') document.querySelector(`[data-wview="${k === 'cheat' ? 'cheat' : 'list'}"]`).click(); }, sub); await sleep(1500); X[`${t} ${sub || ''}`.trim()] = await main(); }
    X.errs = S.errs; X.season = await ev('scoutSeason()'); await S.ctx.close(); }
  const A = got[L], B = got[N], plain = (k, x) => (/^league/.test(k) ? x.map(l => l.replace(/ in 2026$/, '').replace(/2026 (?=(RECORD|MAX PF)\b)/g, '')).filter(l => !/^(Season over|Wk \d+: [WLT] [\d.–]+|Not started|By last season's finish.*)$/.test(l)) : x);
  for (const k of Object.keys(A).filter(k => Array.isArray(A[k]) && k !== 'errs')) { const a = plain(k, A[k]), b = plain(k, B[k]), i = a.findIndex((l, j) => l !== b[j]); ok(`L ${k}: the same after the renewal as before it, line for line (${a.length})`, a.length > 20 && a.length === b.length && i < 0, i < 0 ? `${a.length} / ${b.length}` : `${a[i]} -> ${b[i]}`); }
  ok('L team types: by the record in the old league, by the lineup in the new one (its season has no games; the record shown is last season\'s)', B.arch === B.line && A.arch !== A.line && A.line === B.line && new Set(JSON.parse(B.arch)).size === 3, `${A.arch} | ${B.arch} | ${B.line}`);
  ok('L the lineup scale: from the season\'s scores in the old league, from the number of starters in the renewed one until it has three weeks', /^true,/.test(A.scale) && /^false,/.test(B.scale), `${A.scale} | ${B.scale}`);
  ok('L and the renewed league says which season its records and Max PF are from', B['league rankings'].some(l => /^\d+-\d+ · Max PF [\d,]+ in 2026$/.test(l)) && B['league rankings'].some(l => /2026 RECORD\s+2026 MAX PF/.test(l)) && !A['league rankings'].some(l => /in 2026$|2026 RECORD/.test(l)), J(B['league rankings'].filter(l => /Max PF|RECORD/i.test(l)).slice(0, 3)));
  ok('L the NFL season in view is the one just played', A.season === 2026 && B.season === 2026 && !A.errs.length && !B.errs.length, J([A.season, B.season, A.errs, B.errs]));
}
// ---- I: injury lists
if (part('I')) {
  const S = await open({ renewed: false, M: { now: '2026-12-27T19:30Z', week: 16, type: 'regular' } }), { page, ev } = S, at = async iso => { await page.clock.setFixedTime(new Date(iso)); return JSON.parse(await ev(`(() => { recompute(); const full = solveLineup(T.team1.ids, id => P[id].rdv || 0, waiverFill('rdv')).total; return JSON.stringify([seasonDone(), longOut(${hurt}, 'team1'), longOut(${slot}, 'team1'), Math.round(winNowOf(T.team1.ids)) === Math.round(full)]); })()`)); };
  const [hurt, slot] = JSON.parse(await ev(`(() => { const a = T.team1.ids.slice().sort((x, y) => (P[y].rdv || 0) - (P[x].rdv || 0)); DEPTH = { teams: {}, inj: {}, out: { [sidOf(P[a[0]])]: 'IR' } }; T.team1.res = [a[1]]; return JSON.stringify([a[0], a[1]]); })()`));
  const last = S.B.schedOf(2026).filter(g => g.week === 18).map(g => g.date).sort().pop(), sun = JSON.parse(await ev(`JSON.stringify([weekSunday(2026, 1), weekSunday(2026, 18), weekSunday(2027, 1)].map(d => d.toISOString().slice(0, 10)))`)); ok('I Week 1 and Week 18 by the calendar, and the season\'s last game', J(sun) === J(['2026-09-13', '2027-01-10', '2027-09-12']) && last <= '2027-01-10', J([sun, last]));
  const wk16 = await at('2026-12-27T19:30Z'), wk18 = await at('2027-01-11T05:00Z'), over = await at('2027-01-11T14:00Z'), feb = await at('2027-02-20T18:00Z'), jul = await at('2027-07-31T18:00Z');
  ok('I during the season, through Week 18\'s Sunday night: a man on IR and one in an IR slot are out of Win Now', J(wk16) === J([false, 'on IR', 'currently in an IR slot', false]) && J(wk18) === J(wk16), J([wk16, wk18]));
  ok('I from the Monday after, all winter: both count at what they\'re worth', [over, feb, jul].every(x => J(x) === J([true, null, null, true])), J([over, feb, jul])); await S.ctx.close();
  const A = await open({ status: 'in_season', M: { now: '2027-08-20T18:00Z', week: 1, type: 'pre' } }, { id: N }), x = JSON.parse(await A.ev(`(() => { const a = T.team1.ids[0]; DEPTH = { teams: {}, inj: {}, out: { [sidOf(P[a])]: 'PUP' } }; return JSON.stringify([scoutSeason(), seasonDone(), longOut(a, 'team1')]); })()`)); ok('I in August, with a new season in view, they\'re out again', J(x) === J([2027, false, 'on PUP']), J(x)); await A.ctx.close();
}
// ---- K: the coming rookie class
if (part('K')) {
  const board = pos => { const d = JSON.parse(fs.readFileSync(path.join(ROOT, `data/predraft-${pos}.json`), 'utf8')), i = d.fields.indexOf('n'), y = d.fields.indexOf('yr'), on = new Set(JSON.parse(fs.readFileSync(path.join(ROOT, 'ktc.json'), 'utf8')).players.map(p => p.playerName)); return d.rows.find(r => r[y] === 2027 && !on.has(r[i]))[i]; };
  const wr = board('wr'), qb = board('qb'), vet = board('rb'), all = [['Prospect Alpha', 'RB', '99001', 6300, 4600, [0, 2027]], [wr, 'WR', '', 6100, 0, null], [qb, 'QB', '99003', 5600, 3100, [0]], [vet, 'RB', '99004', 4100, 1500, [5]], ['Undrafted Echo', 'WR', '99005', 3900, 900, [0, 2026]]], names = all.slice(0, 3).map(x => x[0]);   // his class from Sleeper; from our board, without a Sleeper ID; from our board; a veteran nobody has, with a prospect's name; one of last year's rookies nobody has
  H.teams = null; const edit = B => {
    const was = B.files['ktc.json'] || (d => d), n0 = B.files['data/sleeper-names.json'] || (d => d), f = 'data/fc/fc-sf-ppr1-none.json', f0 = B.files[f] || (d => d);
    B.files['ktc.json'] = d => { const x = was(d), t = v => ({ value: v, tep: { value: v }, tepp: { value: v }, teppp: { value: v } }); return { ...x, players: x.players.concat(all.map(([n, pos, sid, v]) => ({ playerName: n, position: pos, team: 'FA', superflexValues: t(v), oneQBValues: t(v), age: 21.5, ...(sid ? { sleeperId: sid } : {}) }))) }; };
    B.files['data/sleeper-names.json'] = d => { const x = n0(d); if (H.teams) H.teams.forEach(([sid, tm]) => { if (x.p[sid]) x.p[sid] = [...x.p[sid].slice(0, 2), tm === 'FA' ? '' : tm, ...x.p[sid].slice(3)]; }); return { ...x, p: { ...x.p, ...Object.fromEntries(all.filter(a => a[2]).map(([n, pos, sid, , , c]) => [sid, [n, pos, '', ...c]])) } }; };
    B.files[f] = d => { const x = f0(d); return { ...x, players: x.players.concat(all.filter(a => a[2]).map(([n, pos, sid, v, r]) => [sid, n, pos, 'FA', 21.5, v, r, 0])) }; };
    [N, O].forEach(id => { const R = B.body[`/league/${id}/rosters`]; if (id === O && R) B.body[`/league/${id}/rosters`] = R.map((r, i) => (i ? r : { ...r, players: r.players.concat('99001') })); });   // the other league has held its draft: he's on your team there
  };
  const Q = `JSON.stringify((() => { const id = n => P.findIndex(p => p.name === n), C = ${J(all.map(a => a[0]))}.map(id), lv = (kind, pos, skip) => { const x = P.filter(p => p && !p.pick && p.pos === pos && !OWN[p.id] && !skip.includes(p.id) && !longOut(p.id, null)).map(p => (kind === 'rdv' ? p.rdv || 0 : V[p.id] || 0)).filter(v => v > 0).sort((a, b) => b - a); return x.length >= 3 ? x[1] : -1; }, no = C.slice(0, 3);
    return { C, not: C.map(i => i >= 0 && notYet(P[i])), free: C.map(i => i >= 0 && isFree(P[i])), fas: topFreeAgents('retool', 6).map(i => P[i].name), lvl: ['QB', 'RB', 'WR'].map(pos => [waiverLevel('dyn')[pos], lv('dyn', pos, no), lv('dyn', pos, [])]), own: C.map(ownTxt), tags: (m => m && C.map(i => m.has(i)))(strategyTagMap()), room: (r => r && [r.last, r.cap])(rosterRoom()), V: C.map(i => V[i]) }; })())`;
  const room = (S, skip) => S.ev(`JSON.stringify((() => { const R = rosterRoom(), a = P.filter(p => !p.pick && !/^(K|DEF|DST)$/.test(p.pos) && !${J(skip)}.includes(p.name)).map(p => V[p.id] || 0).concat(owners.flatMap(o => { const k = T[o].pk.filter(x => P[x[0]].year === R.y && P[x[0]].rd <= 4).map(x => V[x[0]] || 0); while (k.length < T[o].nextPicks) k.push(0); return k; })).sort((x, y) => y - x); return [R.last, a[R.cap - 1]]; })())`).then(JSON.parse);
  for (const [nm, o, x] of [['March, a league that hasn\'t renewed', { renewed: false }, {}], ['March, the renewed league', {}, { id: N }]]) {
    const S = await open({ ...o, edit, M: { now: '2027-03-10T18:00Z', week: 0, type: 'off' } }, x), { page, ev } = S; await ev('muEnsureNames()'); await sleep(900); const q = JSON.parse(await ev(Q));
    ok(`K ${nm}: next year's rookies are on the price list, and they aren't free agents; a veteran and last year's rookie are`, q.C.every(i => i >= 0) && q.V.every(v => v > 3000) && J(q.not) === J([true, true, true, false, false]) && J(q.free) === J([false, false, false, true, true]), J(q));
    ok(`K ${nm}: nor among the best adds, nor in the waiver level that fills an empty spot`, q.fas.slice(0, 2).join() === `${vet},Undrafted Echo` && !q.fas.some(n => names.includes(n)) && q.lvl.every(([got, want, wrong]) => got === want || want < 0) && q.lvl.some(([got, , wrong]) => got !== wrong), J([q.fas, q.lvl]));
    ok(`K ${nm}: the chart and the player card say what he is`, J(q.own) === J(['2027 rookie', '2027 rookie', '2027 rookie', 'Free Agent', 'Free Agent']), J(q.own)); ok(`K ${nm}: no buy or sell tag on a man nobody can have`, J(q.tags) === J([false, false, false, true, true]), J(q.tags)); const r = await room(S, names); ok(`K ${nm}: the league's last spot isn't pushed up by them (each pick is already a rookie)`, r[0] === r[1] && r[0] > 0, J(r));
    await ev(`switchTab('scout')`); await page.evaluate(() => { document.querySelector('#scTabs [data-scsub="waivers"]').click(); document.querySelector('[data-wview="list"]').click(); }); await sleep(1500); const w = await page.evaluate(() => document.getElementById('waiverBody').innerText); ok(`K ${nm}: Waivers doesn't list them`, w.includes(vet) && /Undrafted Echo/.test(w) && !names.some(n => w.includes(n)), w.slice(0, 300));
    const tr = await ev(`(() => { const a = 'team1', b = 'team3', top = o => T[o].ids.slice().sort((x, y) => V[y] - V[x]); activeLeague.rosterCap = T[a].nAct; st.tA = a; st.tB = b; st.A = [{ id: top(a)[2], via: '' }, { id: top(a)[6], via: '' }]; st.B = [{ id: top(b)[0], via: '' }]; switchTab('calc'); renderCalc(); return true; })()`); await sleep(1500); const t = await page.evaluate(() => document.getElementById('tradeTake').textContent.replace(/\s+/g, ' ')); ok(`K ${nm}: a trade that opens a spot counts the veteran for it, not a rookie`, tr && new RegExp(`top free agents? for a [^:]*: ${vet}`).test(t) && !names.some(n => t.includes(n)), (t.match(/Opens a roster spot[^.]*\./) || [t.slice(0, 200)])[0]);
    // for a rebuilder the sentence doesn't make the lines shown, and which kind Team 1 is goes by the day's prices (Dec 29); the read above it is there for every team
    ok(`K ${nm}: and its lineup line is about next season`, /Next season[+−]?\d+%your starting lineup/.test(t) && (/(Stronger|Weaker) next-season lineup/.test(t) || /Team 1Rebuild/.test(t)) && !/this-season lineup|This season[+−]?\d+%your starting lineup/.test(t), t.slice(0, 400));
    ok(`K ${nm}: no page errors`, !S.errs.length, S.errs.join(' | ')); await S.ctx.close();
  }
  { const S = await open({ edit, status: 'in_season', done: true, M: { now: '2027-05-20T18:00Z', week: 0, type: 'off' } }, { id: N }), q = JSON.parse(await S.ev(Q)); ok('K once the league has held its draft, one nobody took is a free agent', J(q.free) === J([true, true, true, true, true]) && names.includes(q.fas[0]), J([q.free, q.fas]));
    const none = async iso => { await S.page.clock.setFixedTime(new Date(iso)); return JSON.parse(await S.ev(`(() => { const o = owners; owners = []; const r = ${J(all.map(a => a[0]))}.map(n => notYet(P.find(p => p.name === n))); owners = o; return JSON.stringify(r); })()`)); }, a = await none('2027-05-20T18:00Z'), b = await none('2027-09-05T18:00Z'); ok('K with no league in: next year\'s until September, then theirs has been held', J(a) === J([true, true, true, false, false]) && J(b) === J([false, false, false, false, false]), J([a, b])); await S.ctx.close(); }
  { const S = await open({ edit, M: { now: '2027-03-10T18:00Z', week: 0, type: 'off' } }, { id: N, dead: u => /sleeper-names/.test(u) }), q = JSON.parse(await S.ev(Q)); ok('K without the names file our own board still knows most of them', J(q.not.filter((x, i) => i !== 3)) === J([false, true, true, false]) && !S.errs.length, J([q.not, S.errs])); await S.ctx.close(); }
  { const S = await open({ edit, M: { now: '2027-03-10T18:00Z', week: 0, type: 'off' } }, { id: N, slow: /sleeper-names/ }), a = JSON.parse(await S.ev(Q)); H.teams = JSON.parse(await S.ev('JSON.stringify(P.filter(p => p.sleeperId).map(p => [p.sleeperId, p.team]))')); for (let i = 0; i < 40 && !(await S.ev('!!SL_YEAR')); i++) await sleep(300); await sleep(600); const b = JSON.parse(await S.ev(Q)); ok('K when the names file comes late, the lists made without it are made again', a.fas[0] === 'Prospect Alpha' && b.fas[0] === vet && b.lvl.every(([got, want]) => got === want || want < 0), J([a.fas.slice(0, 2), b.fas.slice(0, 2)])); H.teams = null; await S.ctx.close(); }   // the teams in it are the ones on the page already, so nothing else makes the lists again
  { // My Players: on your team where the draft has been held, still to be drafted in the renewed one
    const mk = held => ({ edit: B => { edit(B); if (held) { B.body[`/league/${N}`].status = 'in_season'; } B.body[`/league/${O}`] = { ...B.body[`/league/${O}`], season: '2027', status: 'in_season' }; }, M: { now: '2027-05-20T18:00Z', week: 0, type: 'off' } }), free = async (held, id = N) => { const S = await open(mk(held), { id, saved: [lgOf(N, { name: 'Late Draft' }), lgOf(O, { name: 'Early Draft' })] }); await S.ev(`switchTab('mine')`); await sleep(2200); const t = await S.page.evaluate(() => (document.querySelector('[data-mypsec="free"]') || { innerText: '' }).innerText); await S.ctx.close(); return t; };
    const a = await free(false), b = await free(true), c = await free(false, O); ok('K My Players: a rookie of yours isn\'t "free" in a league whose draft is still to come, whichever league is open, and is once it\'s held', [a, c].every(x => /free in another/i.test(x) && !/Prospect Alpha/.test(x)) && /Prospect Alpha/.test(b), [a, b, c].map(x => x.slice(0, 160)).join(' | ')); }
}
const JUNK = /\bNaN\b|\bundefined\b|\[object |\bInfinity\b|Invalid Date|\bnull\b/;
if (part('J')) for (const [nm, M] of [['Jan 6, Week 18 still to play', { now: '2027-01-06T18:00Z', week: 18, type: 'regular' }], ['February', { now: '2027-02-20T18:00Z', week: 0, type: 'off' }]]) for (const width of [1280, 390]) {
  const S = await open({ M }, { id: N, width }), { page, ev } = S, junk = [], wide = []; await ev('muEnsureNames()');
  for (const tab of ['calc', 'chart', 'league', 'mine', 'scout', 'stats', 'weather', 'trades', 'draft', 'about']) {
    for (const sub of tab === 'league' ? ['rankings', 'season', 'draft', 'history'] : ['']) { if (sub) await page.evaluate(k => { try { localStorage.setItem('dtc_lgsub', k); } catch (e) { /* */ } }, sub); await ev(`switchTab('${tab}')`); await sleep(tab === 'draft' ? 2500 : 700);
      const t = await page.evaluate(() => document.querySelector('main').innerText), m = JUNK.exec(t); if (m) junk.push(`${tab}/${sub}: ${t.slice(Math.max(0, m.index - 60), m.index + 40).replace(/\s+/g, ' ')}`);
      if (await page.evaluate(() => document.documentElement.scrollWidth > window.innerWidth + 1)) wide.push(`${tab}/${sub}`); } }
  ok(`H ${nm}, the new league at ${width}: no junk on any tab, nothing scrolls sideways, no page errors`, !junk.length && !wide.length && !S.errs.length, [...junk, ...wide, ...S.errs].join(' | ')); await S.ctx.close();
}
if (part('W')) for (const [nm, o, want] of [['renewed', {}, true], ['not renewed', { renewed: false }, null], ['still in its season', { M: { now: '2026-12-27T19:30Z', week: 16, type: 'regular' } }, null]]) {
  const S = await open({ ...o, edit: B => { const R = B.body[`/league/${N}/rosters`] || B.body[`/league/${L}/rosters`], [x, y] = [R[0].players[0], R[1].players[0]], id = o.renewed === false || o.M ? L : N, at = Date.parse((o.M || JAN).now) - 864e5;
    B.body[`/league/${id}/transactions/1`] = [{ transaction_id: '777', type: 'trade', status: 'complete', leg: 1, created: at, status_updated: at, roster_ids: [1, 2], adds: { [x]: 1, [y]: 2 }, drops: { [x]: 2, [y]: 1 }, draft_picks: [], waiver_budget: [] }]; } });
  const until = async (x, ms) => { for (const t0 = Date.now(); Date.now() - t0 < Math.min(ms, 15000);) { try { if (await S.ev(x)) return true; } catch (e) { /* */ } await sleep(250); } return false; };
  const t0 = Date.now(), got = await moveOver(S.ev, until), id = await S.ev('activeLeague.id'); ok(`W ${nm}: the log ${want ? 'moves over' : 'stays where it is'}`, got === want && id === (want ? N : L) && await S.ev('owners.length') === 12, J([got, id]));
  if (/season/.test(nm)) ok('W and during a season it doesn\'t wait', Date.now() - t0 < 2000, Date.now() - t0);
  const c = await logCards(S.ev, until, Date.parse((o.M || JAN).now), 3000); ok(`W ${nm}: the trade there is on the log, both sides read`, (c.trades || []).length === 1 && c.trades[0].A.call && c.trades[0].B.call && c.trades[0].teams === true, J(c).slice(0, 400)); ok(`W ${nm}: no page errors`, !S.errs.length, S.errs.join(' | ')); await S.ctx.close();
}
if (part('P')) { const S = await open({}, { width: 390, hash: 'league' }), z = await S.page.evaluate(() => { const e = document.getElementById('renewBar'), r = e.getBoundingClientRect(); return { w: r.width, r: r.right, b: [...e.querySelectorAll('button')].map(b => Math.round(b.getBoundingClientRect().height)) }; }); ok('H the bar on a phone: inside the screen, buttons a thumb can hit', z.r <= 390 && z.b.length === 2 && z.b.every(h => h >= 44), J(z)); await S.ctx.close(); }
await browser.close(); srv.close(); console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
