// D/ST and K in every league (swarm Pass 2, Dec 17; the owner: "it's not showing defense on schedule edge on desktop
// either"). Headless Chromium on the hub with two made-up leagues (fixture.mjs): A starts no K or DEF (the fixture's own
// slots), B adds a K and a DEF slot. At 1280 and 390, for each:
//   - Stats -> Schedule Edge has the D/ST and K pills, and each lists teams
//   - the D/ST and K scoring labels say "your league doesn't start ..." in A only, and A is scored on Sleeper's standard keys
//     (DEF_STD_SC / K_STD_SC) even when its settings carry its own (A gets made-up DEF / K keys to prove it)
//   - Stats -> Projections has the K pill
//   - the header search lists a D/ST
//   - (Dec 22) the page's kicker and D/ST projections, every team, this week through Week 18, equal scripts/proj/kdst_log.py ours() in standard scoring (Dec 23: this week's kickers by the weather in proj.json, as the script's own log has them)
//     (the number the live record grades), to the two decimals the script keeps; and in a league that pays kickers 1.5x, the kicker number is 1.5x
//   - (Dec 22) a league that pays for fourth-down stops (B: 2 each) gets them: every past D/ST game against the season file's rows by hand, a file with no stop4
//     column scored as before, every team's projection up and the league average up by 2 x the stops a game
//   - League -> Matchups reads exactly as it did on the page before the change (served as /before.html): starter totals
//     still count the league's own slots only (Week 13, a played week with scores: not an empty state)
// The schedule is made up from the stats file's own week / team / opponent rows (offline there is no Sleeper schedule).
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [TW_CSS=<sheet>] node tests/site/check_kdst.mjs [repo root] [--before <index.html>]
// (--before: the page to compare Matchups against; default git's HEAD copy while index.html has uncommitted changes, else
// that part is skipped with a note. Run with --index <old index.html> as the page
// under test for the negative control: the page before Dec 17 fails the pill, label and search checks in league A)
import http from 'http'; import fs from 'fs'; import path from 'path'; import { execSync, execFileSync } from 'child_process';
import { buildLeague } from './fixture.mjs';

const args = process.argv.slice(2), opt = k => (args.includes(k) ? path.resolve(args[args.indexOf(k) + 1]) : null);
const ROOT = path.resolve(args.find((a, i) => !a.startsWith('--') && !['--before', '--index'].includes(args[i - 1])) || '.');
const INDEX = opt('--index') || path.join(ROOT, 'index.html');
// the Matchups comparison needs a copy that differs: --before, else git's HEAD copy while the page has uncommitted changes.
// On a clean checkout (CI) the two are the same file, so that part is skipped with a note rather than passed for nothing.
let BEFORE = opt('--before') ? fs.readFileSync(opt('--before'), 'utf8') : null;
if (!BEFORE) { try { BEFORE = execSync('git show HEAD:index.html', { cwd: ROOT, maxBuffer: 64 << 20 }).toString('utf8'); } catch (e) { BEFORE = null; } }
if (BEFORE != null && BEFORE === fs.readFileSync(INDEX, 'utf8')) BEFORE = null;
const PORT = +(process.env.PORT || 8798), OFFLINE = !!process.env.OFFLINE;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const hook = s => s.replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);

// a schedule from the stats file: every (week, team, opponent) once, the alphabetically first team at home
const SF = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'stats', JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'stats', 'index.json'), 'utf8')).current + '.json'), 'utf8'));
const seen = new Set(), SCHED = [];
Object.values(SF.players).forEach(p => (p.rows || []).forEach(r => { const [w, a, b] = r; if (!a || !b) return; const [h, v] = [a, b].sort(), k = `${w}|${h}|${v}`; if (!seen.has(k)) { seen.add(k); SCHED.push({ week: w, home: h, away: v, date: '2026-09-10', status: 'complete' }); } }));
const lastW = Math.max(...SCHED.map(g => g.week));
for (let w = lastW + 1; w <= 18; w++) SCHED.filter(g => g.week === 1).forEach(g => SCHED.push({ ...g, week: w, status: 'pre_game' }));   // weeks to come: week 1's pairs

const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/' || u === '/index.html') { r.writeHead(200, { 'content-type': 'text/html' }); r.end(hook(fs.readFileSync(INDEX, 'utf8'))); return; }
  if (u === '/before.html' && BEFORE != null) { r.writeHead(200, { 'content-type': 'text/html' }); r.end(hook(BEFORE)); return; }
  const f = path.join(ROOT, u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : f.endsWith('.html') ? 'text/html' : 'text/javascript' }); r.end(fs.readFileSync(f));
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(x).slice(0, 300) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));

async function open(file, kd, width) {
  const { L, body } = buildLeague(ROOT);
  const lg = body[`/league/${L}`];
  if (kd) lg.roster_positions = [...lg.roster_positions.filter(s => s !== 'BN' && s !== 'IR'), 'K', 'DEF', ...lg.roster_positions.filter(s => s === 'BN' || s === 'IR')];
  // both leagues carry made-up DEF / K keys off Sleeper's standard, so the test can see whose keys score them
  Object.assign(lg.scoring_settings, { sack: 1.5, int: 3, pts_allow_0: 12, fgm_50p: 6, xpm: 1.5, def_4_and_stop: 2 });
  const slots = lg.roster_positions.filter(s => !['BN', 'IR', 'TAXI'].includes(s));
  const saved = [{ id: L, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots, me: 'Team1', qbValMode: 'sf', playoffTeams: 6, playoffWeekStart: 15 }];
  const ctx = await browser.newContext({ viewport: { width, height: 900 } }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([l, s]) => { try { localStorage.setItem('dtv_hub_active_league_v2', l); localStorage.setItem('dtv_hub_leagues_v2', s); } catch (e) { /* */ } }, [L, JSON.stringify(saved)]);
  await page.route(/^https?:\/\/(?!localhost)/, async route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFFLINE ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host) && /schedule\/nfl/.test(u.pathname)) return route.fulfill({ body: JSON.stringify(SCHED), contentType: 'application/json' });
    if (/api\.sleeper\.app/.test(u.host)) { const b = body[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/${file}#stats`);
  if (OFFLINE && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s);
  let ready = false;
  for (let i = 0; i < 150 && !ready; i++) { try { ready = await ev(`activeLeague.id === '${L}' && owners.length === 12 && !!STATS.index && !!STATS.files[STATS.index.current] && KDEF_SEARCH.length > 0`); } catch (e) { /* */ } if (!ready) await sleep(400); }
  return { page, ctx, ev, errs, ready };
}
// Schedule Edge at one position: its pills, team rows (table rows; on phones the cards, 12 before Show all) and caption
const edge = (ev, pos) => ev(`(async () => { switchTab('stats'); STV.sub = 'stream'; SF.pos = ${JSON.stringify(pos)}; renderStats();
  for (let i = 0; i < 60; i++) { const t = (document.getElementById('streamPane') || {}).innerText || ''; if (/Loading/.test(t) === false && t.length > 200) break; await new Promise(r => setTimeout(r, 250)); renderStats(); }
  const pane = document.getElementById('streamPane');
  return JSON.stringify({ pills: [...pane.querySelectorAll('[data-sfpos]')].map(b => b.dataset.sfpos), pos: SF.pos, text: pane.innerText.replace(/\\s+/g, ' ').slice(0, 4000),
    rows: pane.querySelectorAll('tbody tr').length || pane.querySelectorAll('[data-sfteam]').length, dsc: defScoringNow(), ksc: kScoringNow() }); })()`).then(JSON.parse);

for (const [kd, name] of [[false, 'A (no K / DEF slot)'], [true, 'B (starts a K and a DEF)']]) {
  for (const width of [1280, 390]) {
    const tag = `${name} at ${width}`;
    const { page, ctx, ev, errs, ready } = await open('index.html', kd, width);
    ok(`${tag}: page ready`, ready);
    if (!ready) { await ctx.close(); continue; }
    const d = await edge(ev, 'DST');
    ok(`${tag}: Schedule Edge has D/ST and K pills`, d.pills.includes('DST') && d.pills.includes('K'), d.pills.join(','));
    ok(`${tag}: the D/ST view stays on D/ST and lists teams`, d.pos === 'DST' && d.rows >= (width < 640 ? 12 : 28), `${d.pos} ${d.rows} rows`);
    ok(`${tag}: D/ST label ${kd ? 'has no' : 'says'} "doesn't start a D/ST"`, /doesn't start a D\/ST/.test(d.dsc.label) === !kd, d.dsc.label);
    ok(`${tag}: D/ST scored on ${kd ? "the league's own" : 'standard'} keys`, kd ? d.dsc.sc.sack === 1.5 : d.dsc.sc.sack === 1 && d.dsc.sc.int === 2, JSON.stringify(d.dsc.sc).slice(0, 120));
    if (kd && width === 1280) {   // fourth-down stops
      const F0 = SF.def, col = c => F0.cols.indexOf(c), hand = F0.rows.map(r => 1.5 * r[col('sack')] + 3 * r[col('int')] + (r[col('pa')] <= 0 ? 12 : 0) + 2 * r[col('stop4')]), per = F0.rows.reduce((a, r) => a + r[col('stop4')], 0) / F0.rows.length;
      const z = JSON.parse(await ev(`(async () => { linesLoad(); for (let i = 0; i < 60 && !LINES.data; i++) await new Promise(r => setTimeout(r, 200)); const F = STATS.files[STATS.index.current], sc = defScoringNow().sc, no = { ...sc, def_4_and_stop: 0 }, LX = linesIdx(), A = dstProjector(F, sc, false, LX), B = dstProjector(F, no, false, LX), d = [];
        (LINES.data.g || []).filter(a => a[0] >= ${lastW + 1}).forEach(a => [[teamKey(a[1]), teamKey(a[2])], [teamKey(a[2]), teamKey(a[1])]].forEach(([t, v]) => { const x = A.projOf(t, v, a[0]), y = B.projOf(t, v, a[0]); if (x && y) d.push(x.pj - y.pj); }));
        const strip = r => { const { stop4, ...x } = r; return x; }; return JSON.stringify({ key: sc.def_4_and_stop, pts: F.def.map(r => defPoints(r, sc)), old: F.def.every(r => defPoints(strip(r), sc) === defPoints(r, no)), lg: A.lgAvg - B.lgAvg, d }); })()`)), off = hand.filter((h, i) => Math.abs(h - z.pts[i]) > 1e-9).length;
      ok(`${tag}: fourth-down stops score in every past game, ${hand.length} by hand`, z.key === 2 && hand.length > 100 && per > 0.3 && !off, `key ${z.key}, ${per} a game, ${off} differ`);
      ok(`${tag}: a file with no stop4 column scores as before`, z.old);
      ok(`${tag}: every projection is higher, the league average by 2 x the stops a game (${z.lg.toFixed(2)})`, z.d.length >= 60 && z.d.every(x => x > 0) && Math.abs(z.lg - 2 * per) < 1e-9, `${z.d.length} ${Math.min(...z.d)} ${z.lg} ${2 * per}`);
    }
    const k = await edge(ev, 'K');
    ok(`${tag}: the K view stays on K and lists teams`, k.pos === 'K' && k.rows >= (width < 640 ? 12 : 28), `${k.pos} ${k.rows} rows`);
    ok(`${tag}: K label ${kd ? 'has no' : 'says'} "doesn't start a K"`, /doesn't start a K/.test(k.ksc.label) === !kd, k.ksc.label);
    ok(`${tag}: K scored on ${kd ? "the league's own" : 'standard'} keys`, kd ? k.ksc.sc.fgm_50p === 6 : k.ksc.sc.fgm_50p === 5, JSON.stringify(k.ksc.sc));
    const pj = await ev(`(async () => { switchTab('stats'); STV.sub = 'proj'; renderStats(); for (let i = 0; i < 40 && !PROJ.doc; i++) await new Promise(r => setTimeout(r, 250)); renderStats();
      return JSON.stringify({ doc: !!PROJ.doc, pills: [...document.querySelectorAll('[data-projpos]')].map(b => b.dataset.projpos) }); })()`).then(JSON.parse);
    ok(`${tag}: Projections has the K pill`, pj.doc ? pj.pills.includes('K') : false, JSON.stringify(pj));
    if (!kd && width === 1280) {   // the page against the script, all teams and weeks left
      const py = `import sys, json, importlib.util\nsys.argv=['kdst_log.py','/none','data']\ns=importlib.util.spec_from_file_location('m','scripts/proj/kdst_log.py'); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)\np=json.load(open('data/proj.json')); print(json.dumps({'wx':(p.get('wx') or {}).get('adj') or {},'s':int(p['season']),'w':int(p['week']),'o':{w:m.ours(int(p['season']),w) for w in range(int(p['week']),19)}}))`;
      const S = JSON.parse(execFileSync('python3', ['-c', py], { cwd: ROOT, maxBuffer: 16 << 20 }).toString());
      const P = await ev(`(async () => { linesLoad(); for (let i = 0; i < 60 && !LINES.data; i++) await new Promise(r => setTimeout(r, 200)); const F = STATS.files[STATS.index.current], LX = linesIdx(), K = kProjector(F, K_STD_SC, false), D = dstProjector(F, DEF_STD_SC, false, LX), x15 = Object.fromEntries(Object.entries(K_STD_SC).map(([a, b]) => [a, b * 1.5])), K15 = kProjector(F, x15, false), o = {};
        (LINES.data.g || []).forEach(a => [[teamKey(a[1]), teamKey(a[2])], [teamKey(a[2]), teamKey(a[1])]].forEach(([t, v]) => { const k = K.projOf(t, v, a[0]), d = D.projOf(t, v, a[0]), k15 = K15.projOf(t, v, a[0]); o[a[0] + '|' + t] = [k && k.pj, d && d.pj, k15 && k15.pj]; })); return JSON.stringify(o); })()`).then(JSON.parse);
      let n = 0, bk = 0, bd = 0, b15 = 0, worst = '';
      Object.entries(S.o).forEach(([w, T]) => Object.entries(T).forEach(([t, v]) => { const g = P[`${w}|${t === 'LA' ? 'LAR' : t}`], want = v[0] * (1 + (+w === S.w && S.wx[t] ? S.wx[t].K : 0) / 100); n++; if (!g || Math.abs(g[0] - want) > 0.00501) { bk++; worst = `K ${w} ${t} page ${g && g[0]} script ${want}`; } if (!g || Math.abs(g[1] - v[1]) > 0.00501) { bd++; worst = `D/ST ${w} ${t} page ${g && g[1]} script ${v[1]}`; } if (!g || Math.abs(g[2] - 1.5 * g[0]) > 1e-6) b15++; }));
      ok(`${tag}: kicker projections = the script's, ${n} team-games from Week ${S.w} on`, n >= 60 && !bk, `${bk} differ, ${worst}`);
      ok(`${tag}: D/ST projections = the script's, ${n} team-games`, n >= 60 && !bd, `${bd} differ, ${worst}`);
      ok(`${tag}: kickers paid 1.5x project 1.5x`, n >= 60 && !b15, b15);
    }
    const hs = await ev(`(async () => { const d = KDEF_SEARCH.find(x => x.pos !== 'K'); document.querySelector('[data-nlsearch]')?.click(); await new Promise(r => setTimeout(r, 300));
      const inp = document.getElementById('nlPalInput'); if (!inp) return JSON.stringify({ skip: 1 });
      const q = d.name.replace(' D/ST', ''); inp.value = q; inp.dispatchEvent(new Event('input', { bubbles: true })); await new Promise(r => setTimeout(r, 250));
      const res = [...document.querySelectorAll('#nlPalList [data-i]')].map(b => b.textContent.replace(/\\s+/g, ' ').trim());
      document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); return JSON.stringify({ q, res }); })()`).then(JSON.parse);
    if (hs.skip) console.log(`note ${tag}: header search box not found (Classic look), skipped`);
    else ok(`${tag}: the header search lists a D/ST ("${hs.q}")`, hs.res.some(t => /D\/ST|DEF/.test(t)), hs.res.slice(0, 4).join(' | '));
    const mu = await ev(`(async () => { switchTab('league'); MU.week = 13; MU.open = null; renderMatchups(); for (let i = 0; i < 40; i++) { const t = (document.getElementById('matchupsCard') || {}).innerText || ''; if (t.length > 100 && !/Loading/.test(t)) break; await new Promise(r => setTimeout(r, 250)); } return (document.getElementById('matchupsCard') || {}).innerText || ''; })()`);
    if (width === 1280 && !kd) console.log(`note Matchups text (${mu.length} characters): ${mu.replace(/\s+/g, ' ').slice(0, 300)}`);
    ok(`${tag}: no page errors`, !errs.length, errs.join(' | '));
    await ctx.close();
    if (BEFORE == null) { console.log(`note ${tag}: Matchups comparison skipped (no different copy to compare: pass --before <index.html>)`); continue; }
    const b = await open('before.html', kd, width);
    const muB = b.ready ? await b.ev(`(async () => { switchTab('league'); MU.week = 13; MU.open = null; renderMatchups(); for (let i = 0; i < 40; i++) { const t = (document.getElementById('matchupsCard') || {}).innerText || ''; if (t.length > 100 && !/Loading/.test(t)) break; await new Promise(r => setTimeout(r, 250)); } return (document.getElementById('matchupsCard') || {}).innerText || ''; })()`) : null;
    await b.ctx.close();
    ok(`${tag}: League -> Matchups (Week 13, played) text identical to the page before (${mu.length} characters)`, mu.length > 300 && /\d+\.\d/.test(mu) && !/No matchups/.test(mu) && mu === muB, mu === muB ? 'empty' : `${mu.slice(0, 120)} || ${String(muB).slice(0, 120)}`);
  }
}
await browser.close(); srv.close();
console.log(`${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
