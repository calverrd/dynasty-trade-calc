#!/usr/bin/env node
// Weekly prediction log + page check (Dec 10 2026, patch 101; Fable's two build items).
//
// Opens the live site headless with the owner's leagues (the link in MY_LEAGUES: scripts/my_leagues.mjs), and for each league writes down the
// calls the site makes that have no history to be graded against yet:
//   - every C: / R: strategy tag (the untested R:BUY? rule included), with the rule key behind it, and the untagged
//     players (HOLD / HOLD) with the same fields, the group each tag is graded against
//   - the Waiver Scanner's top 10 in each mode (Balanced / Compete / Rebuild by value) and by Trending and Usage, and
//     the league's free agents with a value that day (the pool the top 10s are graded against)
//   - the playoff odds table (Playoffs / Bye / Title per roster number)
//   - the calculator's value for every rookie pick
//   - (Dec 13, Lab 61 R43) the trade card's call, for both teams, on every two-team trade of the league's last 14 days
//     (scripts/log/card_log.mjs; graded from June 2027)
// to data/pred-log/<date>.json. In a year each can be graded the way the signals were (NOTES section 8, "Prediction
// log"). Run weekly by .github/workflows/pred-log.yml.
// Then it opens every tab (New look; Classic retired Dec 10) and fails the run if any visible text shows "${", "NaN", "undefined" or
// "[object Object]", or the page throws. The log is written first, so a failed check never loses it.
//
// Privacy (CLAUDE.md): no league ids, league names, team names or usernames are written. Leagues are L1..L4 with their
// format; rosters are Sleeper roster numbers only, with no record, points or owner flag (Fable R22-07: those would let
// a league-mate recognise the league and the owner's team). Every message that is written or printed has long numbers
// taken out first (noId): one of Playwright's can quote a page address.
//
// Usage: node scripts/log/page_log.mjs <repo dir> <out dir>
//   PW_MODULE  path to Playwright's index.mjs if 'playwright' isn't installed next to the repo (local runs)
//   PL_SETUP   a module exporting setup(page) that installs request routes (local runs without network only)
//   CARDS_ONLY 1 = log only the trade cards (pred-log.yml sets it February to August, when the in-season calls above
//              have nothing to say but leagues still trade; Lab 61 R43 wants every trade)
import fs from 'fs';
import http from 'http';
import os from 'os';
import path from 'path';
import { logCards, moveOver, CARD_FIELDS } from './card_log.mjs';
import { linkPart, linkText, myLeagues, MISSING } from '../my_leagues.mjs';

const [REPO, OUT] = [process.argv[2] || '.', process.argv[3] || 'data/pred-log'];
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const setup = process.env.PL_SETUP ? (await import(path.resolve(process.env.PL_SETUP))).setup : null;
const CARDS_ONLY = process.env.CARDS_ONLY === '1';
const MY = linkPart(linkText()), WANT = myLeagues().length, noId = t => (MY ? String(t).split(MY).join('#') : String(t)).replace(/\d{12,}/g, '#').replace(/my=[\w-]+/g, 'my=#').replace(/"[^"\n]*"?/g, q => (q.includes('my=#') ? q : '"#"'));      // what an error quotes can be a piece of what it was reading, a league's name in it
// GitHub hides only the secret's own text, and an error of Playwright's quotes the address it was opening, link and all: whatever ends this run goes through noId first (Dec 30, Fable)
for (const k of ['uncaughtException', 'unhandledRejection']) process.on(k, e => { console.error(`page_log: stopped: ${noId((e && e.stack) || e)}`); process.exit(1); });

// 1. a copy of the site with one hook added: the page's functions live inside one script scope, so the hook lets
//    this script call them (the same hook the local test harness uses)
const root = fs.mkdtempSync(path.join(os.tmpdir(), 'dtc-log-'));
fs.cpSync(REPO, root, { recursive: true, filter: s => !/[\\/](\.git|node_modules|\.cache)([\\/]|$)/.test(s) });
const MARK = '    function all() {';
let html = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
if (!html.includes(MARK)) { console.error('page_log: the hook marker is gone from index.html; update MARK'); process.exit(1); }
fs.writeFileSync(path.join(root, 'index.html'), html.replace(MARK, `    window.__ev = s => eval(s);\n${MARK}`));
const TYPES = { '.html': 'text/html', '.js': 'text/javascript', '.mjs': 'text/javascript', '.css': 'text/css', '.json': 'application/json', '.csv': 'text/csv', '.txt': 'text/plain', '.svg': 'image/svg+xml', '.png': 'image/png' };
const srv = http.createServer((q, r) => {
  const f = path.join(root, decodeURIComponent(q.url.split('?')[0]));
  if (!f.startsWith(root) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': TYPES[path.extname(f)] || 'application/octet-stream' }); r.end(fs.readFileSync(f));
}).listen(0);
const PORT = srv.address().port;

const br = await chromium.launch();
const page = await br.newPage({ viewport: { width: 1280, height: 900 } });
const errs = [];
page.on('pageerror', e => errs.push(noId(`page: ${e.message.slice(0, 200)}`)));
if (setup) await setup(page);
const ev = s => page.evaluate(x => window.__ev(x), s);
const sleep = ms => new Promise(r => setTimeout(r, ms));
async function until(expr, ms) {
  const t0 = Date.now();
  while (Date.now() - t0 < ms) { try { if (await ev(expr)) return true; } catch (e) { /* not ready */ } await sleep(1000); }
  return false;
}
async function open(leaguesJson, activeId, look) {
  await page.evaluate(([L, id, lk]) => {
    localStorage.setItem('dtv_hub_leagues_v2', L);
    if (id) localStorage.setItem('dtv_hub_active_league_v2', id);
    localStorage.setItem('dtc_look', lk);
  }, [leaguesJson, activeId, look]);
  await page.reload({ waitUntil: 'load' });
  await until('P.length > 100 && Object.keys(V).length > 100', 90000);
}

// the page takes the leagues in from the link, as it does on a new phone; with no link it is logged and checked with none, and the run ends red
await page.goto(`http://localhost:${PORT}/index.html${WANT ? `?my=${MY}` : ''}`, { waitUntil: 'load' });
await until(`savedLeagues.length >= ${WANT} && P.length > 100`, 90000);
const DL = await ev('JSON.stringify(savedLeagues)');
const leagues = JSON.parse(DL), short = leagues.length < WANT || !WANT;
await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'load' });   // the address without the link: nothing below can write it down
// the week the site's projections were built for (each league's own week can read null before Sleeper's state loads)
const pj = (() => { try { const d = JSON.parse(fs.readFileSync(path.join(REPO, 'data', 'proj.json'), 'utf8')); return { season: d.season ?? null, week: d.week ?? null }; } catch (e) { return { season: null, week: null }; } })();
const doc = { ...(short ? { note: WANT ? 'some leagues did not load' : 'no leagues to log' } : {}), built: new Date().toISOString().slice(0, 16) + 'Z', site: (process.env.GITHUB_SHA || '').slice(0, 7) || null, proj_season: pj.season, proj_week: pj.week, cards_only: CARDS_ONLY, leagues: [], smoke: {} };
doc.fields = {
  tags: ['sleeper_id', 'name', 'pos', 'value', 'C', 'R', 'C_rule', 'R_rule', 'dynasty_rank', 'redraft_rank', 'rdv (FantasyCalc redraft value)', 'rdv_med (his position\'s median, the 25% injury cut\'s base; Dec 18, J5)'],
  // (Fable R22-06a) the untagged players (HOLD / HOLD): the comparison group each tag is graded against
  hold: ['sleeper_id', 'pos', 'value', 'dynasty_rank', 'redraft_rank'],
  waivers: ['sleeper_id', 'name', 'pos', 'team', 'value', 'redraft_value'],
  // (R22-06b) the league's free agents with a value that day: the pool each waiver top 10 is graded against
  free: ['sleeper_id', 'pos', 'value', 'redraft_value'],
  // (R22-07) roster number and odds only: a record and points for would let a league-mate recognise the league
  // (R22-06 note) one decimal, from the unrounded odds: the page's ">99%" / "<1%" stay apart from 100 / 0
  playoffs: ['roster', 'playoffs_pct', 'bye_pct', 'title_pct'],
  picks: ['pick', 'value'],
  // (Lab 61 R43) the trade card on the league's recent trades; no team, roster or owner identifiers
  cards: CARD_FIELDS
};

for (let i = 0; i < leagues.length; i++) {
  const L = leagues[i], out = { key: `L${i + 1}`, format: { teams: L.numTeams, superflex: !!L.isSf, ppr: L.ppr, te_premium: L.tep || 0, starters: (L.slots || []).length } };
  try {
    await open(DL, L.id, 'new');
    if (!(await until('owners.length > 0 && activeLeague && activeLeague.id', 60000))) { out.note = 'league did not load'; doc.leagues.push(out); continue; }
    if (await moveOver(ev, until) === false) { out.note = 'renewed league did not load'; doc.leagues.push(out); continue; }   // (Dec 24) a renewed league is read under its new ID; season says which
    Object.assign(out, JSON.parse(await ev(`JSON.stringify({ season: Number(activeLeague.season) || null, week: (() => { try { return activeWeekNow(); } catch (e) { return null; } })(), src: st.src, w: st.w })`)));
    if (!CARDS_ONLY) {   // the in-season calls (February to August the run logs the trade cards only)
    // strategy tags (the four data files they need load on their own; give them time)
    // (Gemini, Patch 101) wait for the Year 2-3 odds and all four prospect models too: strategyTagMap() returns a map
    // without them, and R:BUY? (the untested rule this log is for) reads them
    await until('!!strategyTagMap() && Y2IDX.rev > 0 && Object.keys(MODEL).length === 4', 60000);
    const tg = JSON.parse(await ev(`JSON.stringify((() => { const m = strategyTagMap(); if (!m) return null; const o = [], h = []; m.forEach((t, id) => { const p = P[id], sid = String(p.sid || p.sleeperId || ''); if (t.c === 'HOLD' && t.r === 'HOLD') { h.push([sid, p.pos, Math.round(V[id] || 0), t.dr ?? null, t.rr ?? null]); return; } o.push([sid, p.name, p.pos, Math.round(V[id] || 0), t.c, t.r, t.kc || '', t.kr || '', t.dr ?? null, t.rr ?? null, Math.round(p.rdv || 0), Math.round((m.rdvMed || {})[p.pos] || 0)]); }); return { o, h }; })())`));
    out.tags = tg ? tg.o : null; out.hold = tg ? tg.h : null;
    out.free = JSON.parse(await ev(`JSON.stringify(P.filter(p => p && !p.pick && !OWN[p.id] && (V[p.id] || 0) > 0).map(p => [String(p.sid || p.sleeperId || ''), p.pos, Math.round(V[p.id] || 0), Math.round(p.rdv || 0)]))`));
    // Waiver Scanner top 10, each mode by value, then Trending and Usage in Balanced; the owner's settings are put back
    out.waivers = {};
    const wkey = `dtc_wmode_${L.id}`;
    const saved = JSON.parse(await ev(`JSON.stringify({ m: localStorage.getItem('${wkey}'), sort: st.waiverSort, pos: st.waiverPos, q: st.waiverQ })`));
    await ev(`switchTab('scout')`); await sleep(1000);
    // the Usage and Trending sorts fall back to value until the stats file and Sleeper's add trends are in (soft waits)
    await until('!!(STATS.index && STATS.files[STATS.index.current])', 15000);
    await until('TRENDING.size > 0', 15000);
    try {
    for (const [mode, sort] of [['balanced', 'value'], ['compete', 'value'], ['rebuild', 'value'], ['balanced', 'trend'], ['balanced', 'usage']]) {
      out.waivers[`${mode}_${sort}`] = JSON.parse(await ev(`JSON.stringify((() => { localStorage.setItem('${wkey}', '${mode}'); st.waiverSort = '${sort}'; st.waiverPos = 'ALL'; st.waiverQ = ''; renderScout();
        const ids = [...document.querySelectorAll('#waiverBody tr [data-player]')].map(b => Number(b.dataset.player)).filter((x, j, a) => a.indexOf(x) === j).slice(0, 10);
        return ids.map(id => { const p = P[id]; return [String(p.sid || p.sleeperId || ''), p.name, p.pos, p.team || '', Math.round(V[id] || 0), Math.round(p.rdv || 0)]; }); })())`));
    }
    } finally {   // put the settings back even if a mode failed
    await ev(`(() => { const s = ${JSON.stringify(saved)}; if (s.m == null) localStorage.removeItem('${wkey}'); else localStorage.setItem('${wkey}', s.m); st.waiverSort = s.sort; st.waiverPos = s.pos; st.waiverQ = s.q; renderScout(); })()`);
    }
    // playoff odds (the League tab loads the season's matchups)
    await ev(`switchTab('league')`);
    if (await until('(() => { try { return !!playoffData() && !PLAYOFF.loading; } catch (e) { return false; } })()', 60000)) {
      out.playoffs = JSON.parse(await ev(`JSON.stringify((() => { const s = simulatePlayoffs(); if (!s || !s.res) return null; return { games_left: s.left ?? null, rows: owners.map(k => { const r = s.res[k] || {}, x = r.raw || r, d = v => (v == null ? null : Math.round(v * 10) / 10); return [T[k].rid, d(x.po), d(x.bye), d(x.title)]; }) }; })())`));
    } else out.playoffs = null;
    out.picks = JSON.parse(await ev(`JSON.stringify(P.filter(p => p && p.pick).map(p => [p.name, Math.round(V[p.id] || 0)]))`));
    }
    // trade cards last: the page is reloaded for the next league, so nothing the card reads lingers into another section
    try { out.cards = await logCards(ev, until); } catch (e) { out.cards = { error: 'card log failed' }; console.log(`page_log: card log failed in ${out.key}: ${noId(String(e.message || e).slice(0, 120))}`); }
  } catch (e) { out.error = noId(String(e.message || e).slice(0, 200)); }
  doc.leagues.push(out);
}

// write the log before the page check, so a failed check never loses it
fs.mkdirSync(OUT, { recursive: true });
const file = path.join(OUT, `${doc.built.slice(0, 10)}.json`);
fs.writeFileSync(file, JSON.stringify(doc));
console.log(`page_log: wrote ${file} (${doc.leagues.map(l => `${l.key}: ${l.tags ? l.tags.length : 0} tags, ${l.hold ? l.hold.length : 0} untagged, ${l.free ? l.free.length : 0} free agents, ${l.playoffs ? 'playoffs' : 'no playoffs'}, ${l.cards && l.cards.trades ? l.cards.trades.length : 0} trade cards${l.note || l.error ? ' — ' + (l.note || l.error) : ''}`).join('; ')})`);

// 2. page check: every tab, first league; visible text only (the main page and its frames)
const BAD = /\$\{|\bNaN\b|\bundefined\b|\[object Object\]/g;
const TABS = ['calc', 'chart', 'trades', 'league', 'mine', 'stats', 'report', 'weather', 'scout', 'buckets', 'qbs', 'rookies', 'rbs', 'tes', 'pros', 'draft', 'about'];
const hits = [], detail = [], told = [];   // hits: committed (where + what); detail: the console of a run at home only (with the text around it); told: a page error's own words, through noId
for (const look of ['new']) {   // (Dec 10, patch 107) Classic is retired: one look to check
  errs.length = 0;
  await open(DL, leagues[0] && leagues[0].id, look);
  if (await until('owners.length > 0', 30000)) await moveOver(ev, until);   // the league people look at
  await sleep(5000);
  for (const t of TABS) {
    try { await ev(`switchTab('${t}')`); } catch (e) { hits.push(`${look} ${t}: switchTab failed`); continue; }
    await sleep(t === 'about' ? 1500 : 4000);
    for (const f of page.frames()) {
      const main = f === page.mainFrame();
      let txt = '';
      try {
        txt = await f.evaluate(([isMain, tab]) => {
          const rootEl = isMain ? document.getElementById('view-' + tab) : document.body;
          if (!rootEl) return '';
          const w = document.createTreeWalker(rootEl, NodeFilter.SHOW_TEXT, { acceptNode: n => (n.parentElement && !/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(n.parentElement.tagName) && !n.parentElement.closest('[data-pagecheck="skip"]') && n.parentElement.getClientRects().length) ? 1 : 2 });   // the changelog names fixed "NaN" bugs
          let n, o = ''; while ((n = w.nextNode())) o += n.nodeValue + ' '; return o;
        }, [main, t]);
      } catch (e) { continue; }
      let m; BAD.lastIndex = 0;
      // (Gemini, Patch 101) the committed log keeps only where and what (a manager's team name could sit next to a bad
      // value on League or Draft Board); the text around it goes to the console, and only of a run at home
      const where = `${look} ${t}${main ? '' : ' frame ' + f.url().split('/').pop().split('?')[0]}`;
      while ((m = BAD.exec(txt)) && hits.length < 50) { hits.push(`${where}: ${m[0]}`); detail.push(`${where}: …${txt.slice(Math.max(0, m.index - 50), m.index + 30).replace(/\s+/g, ' ')}…`); }
    }
  }
  errs.forEach(e => { hits.push(`${look}: page error`); told.push(`${look}: ${e}`); });
}
doc.smoke = { checked: new Date().toISOString().slice(0, 16) + 'Z', looks: ['new'], tabs: TABS, issues: [...new Set(hits)] };
fs.writeFileSync(file, JSON.stringify(doc));
await br.close(); srv.close();
fs.rmSync(root, { recursive: true, force: true });
if (short) { console.log(`page_log: ${WANT ? `${leagues.length} of ${WANT} leagues loaded` : MISSING}`); if (!doc.smoke.issues.length) process.exit(2); }
if (doc.smoke.issues.length) { console.log('page_log: page check found:\n' + [...new Set([...hits, ...told, ...(process.env.GITHUB_ACTIONS ? [] : detail)])].join('\n')); process.exit(2); }   // on GitHub, whose logs are public, without the words around it: they can name a league or a team
console.log('page_log: page check clean (every tab)');
