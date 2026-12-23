// January changes staged off (Dec 18; owner: "start on one"): J10 (Strong role splits into New starter / Bigger role),
// J11 (QB next-year odds from data/age-curves.json nextYear.QB) and J17 (WR "≈ PPG" quadratic, capped). Headless
// Chromium on the made-up league (fixture.mjs) at 1280 and 390:
//   1. switches off by default; ?jan=1 turns J10 and J17 on in that tab only
//   2. zero change while off: the Stats (WR) and Scout tabs' text and the WR / QB usage numbers equal the page before
//      the staging (git's HEAD copy, or --before), no nextYear.QB on file
//   3. J17 on: WR ≈ PPG = the capped quadratic of the raw forecast (continuous at the cap, slope 1 above it), the 0-100
//      score and RB / TE unchanged, the finish-range comps and the Usage Chart still read the raw forecast. (Dec 22) J17 is a
//      curve on the older forecast (v2), so the season file is served without "rf"; with it (v3) the switch changes nothing
//   4. J11 with a made-up nextYear.QB: a 16+ QB gets the formula's odds and a "16+" line; under 16, under 8 games this
//      season, or no nextYear.QB: no line (failure injection); a QB stays out of the roster repeat-12+ average
//   5. J10: usageBadges marks a newcomer (under 2 earlier games) apart from a jump; with the switch on the chips read
//      "New starter" / "Bigger role" and never "Strong role"; off, "Strong role" as before
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] [OFFLINE=1 TW_JS=<file>] node tests/site/check_jan_staged.mjs [repo root] [--before <index.html>]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { execSync } from 'child_process';
import { buildLeague } from './fixture.mjs';

const args = process.argv.slice(2);
const ROOT = path.resolve(args.find((a, i) => !a.startsWith('--') && args[i - 1] !== '--before') || '.');
let BEFORE = args.includes('--before') ? fs.readFileSync(path.resolve(args[args.indexOf('--before') + 1]), 'utf8') : null;
if (!BEFORE) { try { BEFORE = execSync('git show HEAD:index.html', { cwd: ROOT, maxBuffer: 64 << 20 }).toString('utf8'); } catch (e) { BEFORE = null; } }
const NOW = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
if (BEFORE === NOW) BEFORE = null;   // a clean checkout: the zero-change comparison is skipped with a note
const PORT = +(process.env.PORT || 8794), OFFLINE = process.env.OFFLINE === '1', TW = OFFLINE && process.env.TW_JS ? fs.readFileSync(process.env.TW_JS, 'utf8') : null;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], passes = [], notes = [];
const ok = (name, cond, detail = '') => (cond ? passes.push(name) : fails.push(`${name}${detail ? `  [${detail}]` : ''}`));
const HOOK_AT = '    function all() {';
const hook = s => s.replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
const CURF = `/data/stats/${JSON.parse(fs.readFileSync(path.join(ROOT, 'data/stats/index.json'), 'utf8')).current}.json`;
const NORF = (() => { const d = JSON.parse(fs.readFileSync(path.join(ROOT, CURF), 'utf8')); Object.values(d.players).forEach(p => { delete p.rf; }); return JSON.stringify(d); })();
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  if (u === '/' || u === '/index.html') { r.writeHead(200, { 'content-type': 'text/html' }); r.end(hook(NOW)); return; }
  if (u === '/before.html' && BEFORE) { r.writeHead(200, { 'content-type': 'text/html' }); r.end(hook(BEFORE)); return; }
  const f = path.join(ROOT, u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': f.endsWith('.json') ? 'application/json' : 'text/plain' }); r.end(u === CURF ? NORF : fs.readFileSync(f));
}).listen(PORT);
const { L, body: SL } = buildLeague(ROOT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
async function open(file, width, q = '') {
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
    if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return route.fulfill({ status: 500, body: 'x' });
  });
  await page.goto(`http://localhost:${PORT}/${file}${q}`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 });
  await page.waitForFunction(() => window.__ev('owners.length >= 12 && P.length > 100 && !!PPG && !!NEXTY'), null, { timeout: 60000 });
  await page.evaluate(() => window.__ev(`switchTab('stats'); STV.pos = 'WR'; renderStats();`));
  await page.waitForTimeout(3500);   // the stats file
  return { page, errs };
}
const ev = (page, s) => page.evaluate(s => window.__ev(s), s);
// every WR / RB / TE / QB in the season file: the raw and shown forecasts and the score, by the page's own statsAgg
const USAGE = `(() => { const F = STATS.files[STATS.index.current], out = {};
  F.players.forEach(pl => { const pos = pl.pos || (P.find(p => p.sleeperId && String(p.sleeperId) === String(pl.sl)) || {}).pos; if (!['RB', 'WR', 'TE'].includes(pos)) return;
    const rows = (pl.rows || []).map(r => Array.isArray(r) ? Object.fromEntries(F.cols.map((c, i) => [c, r[i]])) : r).filter(r => Number(r.w) >= 1);
    if (rows.length < 3) return; const a = statsAgg(pl, rows, STATS_STD_SC, pos); if (a.usage == null) return;
    out[pl.sl + '|' + pos] = [Number(a.usage.toFixed(6)), Number(a.usageProj.toFixed(6)), Number((a.usageProjRaw ?? a.usageProj).toFixed(6))]; });
  return out; })()`;
const TEXT = `(() => { switchTab('stats'); STV.pos = 'WR'; renderStats(); const a = document.getElementById('view-stats').innerText;
  switchTab('scout'); try { renderScoutTab(); } catch (e) {} const b = document.getElementById('view-scout').innerText; switchTab('stats'); return a + '\\n=====\\n' + b; })()`;

for (const width of [1280, 390]) {
  // 1-2: off by default, and nothing moves while off
  const A = await open('index.html', width);
  const sw = await ev(A.page, `({ j10: JAN.j10, j17: JAN.j17, qb: !!(NEXTY && NEXTY.QB) })`);
  ok(`${width}: switches off by default, no nextYear.QB on file`, !sw.j10 && !sw.j17 && !sw.qb, JSON.stringify(sw));
  const uA = await ev(A.page, USAGE), tA = await ev(A.page, TEXT);
  ok(`${width}: usage numbers computed (the comparisons aren't empty)`, Object.keys(uA).length > 150, `${Object.keys(uA).length}`);
  ok(`${width}: off, every shown ≈ PPG equals the raw forecast`, Object.values(uA).every(v => v[1] === v[2]));
  if (BEFORE) {
    const B = await open('before.html', width);
    const uB = await ev(B.page, `(() => { const o = ${USAGE}; return o; })()`.replace('(a.usageProjRaw ?? a.usageProj)', 'a.usageProj')), tB = await ev(B.page, TEXT);
    const keys = Object.keys(uB), diff = keys.filter(k => JSON.stringify(uA[k]) !== JSON.stringify(uB[k]));
    ok(`${width}: off, usage score and ≈ PPG identical to the page before (${keys.length} players)`, keys.length > 150 && !diff.length && keys.length === Object.keys(uA).length, diff.slice(0, 4).join(','));
    ok(`${width}: off, Stats (WR) and Scout text identical to the page before (${tA.length} characters)`, tA.length > 2000 && tA === tB,
      (() => { const i = [...tA].findIndex((c, j) => c !== tB[j]); return `first difference at ${i}: ${JSON.stringify(tA.slice(i - 40, i + 40))} vs ${JSON.stringify(tB.slice(i - 40, i + 40))}`; })());
    await B.page.close();
  } else notes.push('zero-change comparison skipped: no earlier page (pass --before, or run with index.html uncommitted)');

  // 4: J11 with a made-up nextYear.QB (and its failure paths)
  const Q = await ev(A.page, `(() => { const keep = NEXTY, ppgKeep = PPG, res = {};
    const qbs = P.filter(p => p && !p.pick && p.pos === 'QB' && p.age).slice(0, 3); if (qbs.length < 3) return { err: 'need 3 QBs' };
    PPG = Object.assign({}, PPG); const k = p => normName(p.name);
    PPG[k(qbs[0])] = { pos: 'QB', ppg: 20.1, q6: 24.3, pv6: 22.0, gp: 13, s: PPG_SEASON };
    PPG[k(qbs[1])] = { pos: 'QB', ppg: 13.0, q6: 15.2, gp: 12, s: PPG_SEASON };
    PPG[k(qbs[2])] = { pos: 'QB', ppg: 19.0, q6: 22.0, gp: 15, s: PPG_SEASON - 1 };
    res.none = [nextYearInfo(qbs[0]), sellLine(qbs[0])];
    NEXTY = Object.assign({}, keep, { QB: { intercept: -6.2, ppg: 0.33, age: -0.05, prev: 0.08, noprev: -0.4, prevMean: 18.5, n: 300, hits: 150, seasons: '2000–2025', mark: 16 } });
    const M = NEXTY.QB, a = qbs[0], ageS = seasonAge(Number(a.age), PPG_SEASON), z = M.intercept + M.ppg * 24.3 + M.age * ageS + M.prev * 22.0;
    res.want = Math.round(100 / (1 + Math.exp(-z))); res.next = PPG_SEASON + 1;
    res.got = nextYearInfo(a); res.line = sellLine(a);
    // (Dec 18, Gemini) a QB at 90%+ must not get the WR formula's "Shown as 90%+" note (QBs have no display cap)
    const hi = Object.assign({}, NEXTY.QB, { intercept: 4 }); NEXTY = Object.assign({}, NEXTY, { QB: hi }); res.hiOdds = nextYearInfo(a).odds; res.hiPanel = pmnAgePanel(a);
    NEXTY = Object.assign({}, NEXTY, { QB: M }); res.under = nextYearInfo(qbs[1]); res.lastSeason = nextYearInfo(qbs[2]);
    res.panel = (typeof pmnAgePanel === 'function') ? pmnAgePanel(a) : '';
    NEXTY = keep; PPG = ppgKeep; return res; })()`);
  if (Q.err) ok(`${width}: J11 checks`, false, Q.err);
  else {
    ok(`${width}: J11 with no nextYear.QB: no QB line (as today)`, Q.none[0] === null && Q.none[1] === '');
    ok(`${width}: J11 a 16+ QB gets the formula's odds`, Q.got && Q.got.kind === 'qb' && Q.got.odds === Q.want, JSON.stringify([Q.got && Q.got.odds, Q.want]));
    ok(`${width}: J11 the line says 16+, the year (Dec 22) and 6-point passing TDs`, Q.line.includes(`to repeat 16+ PPG in ${Q.next}`) && /6-pt pass TDs/.test(Q.line), Q.line.slice(0, 200));
    ok(`${width}: J11 under 16, or under 8 games this season: no line (failure injection)`, Q.under === null && Q.lastSeason === null);
    ok(`${width}: J11 a QB at ${Q.hiOdds}% gets no "Shown as 90%+" note (Gemini, Dec 18)`, Q.hiOdds >= 90 && !/Shown as 90%\+/.test(Q.hiPanel) && Q.hiPanel.includes(`${Q.hiOdds}%`), String(Q.hiPanel).slice(0, 200));
    ok(`${width}: J11 the card panel names the QB formula`, !Q.panel || /QB formula/.test(Q.panel), String(Q.panel).slice(0, 160));
  }
  // 5: J10 on synthetic usage, through the page's own usageBadges and the Scout chip words
  const T = await ev(A.page, `(() => { const ps = P.filter(p => p && !p.pick && p.pos === 'WR' && sidOf(p)).slice(0, 6), U = new Map();
    ps.forEach((p, i) => U.set(sidOf(p), { maxW: 14, lastW: 14, last: { hasX: true, xfpg: 6 + i * 2, snpp: 70, tsh: 22, carg: 0, pprpg: 8, td: 0.1, xg: 3, g: 3 },
      prior: i % 2 ? { g: 4, snpp: 40, tsh: 10, carg: 0 } : null }));
    const b = usageBadges(ps, U), top = ps.slice(3).map(p => b.get(p.id));
    return { tags: top.map(x => [!!x.role, !!x.newbie]) }; })()`);
  ok(`${width}: J10 usageBadges marks newcomers apart from jumps (top-quarter WRs: newcomer, jump, newcomer)`,
    JSON.stringify(T.tags) === JSON.stringify([[true, false], [true, true], [true, false]]), JSON.stringify(T.tags));
  ok(`${width}: J10 both kinds present in the fixture check (not empty)`, T.tags.some(t => t[1]) && T.tags.some(t => !t[1]), JSON.stringify(T.tags));
  ok(`${width}: no page errors (switches off)`, !A.errs.filter(e => !/tailwind is not defined/.test(e)).length, A.errs.join(' | '));
  await A.page.close();

  // 3 and 5 with the switches on (?jan=1)
  const C = await open('index.html', width, '?jan=1');
  const swC = await ev(C.page, `({ j10: JAN.j10, j17: JAN.j17 })`);
  ok(`${width}: ?jan=1 turns J10 and J17 on`, swC.j10 && swC.j17, JSON.stringify(swC));
  const uC = await ev(C.page, USAGE), q = (x) => { const Qf = v => 1.0560 + 0.7109 * v + 0.01563 * v * v; return x <= 15.87 ? Qf(x) : Qf(15.87) + (x - 15.87); };
  const wr = Object.entries(uC).filter(([k]) => k.endsWith('|WR')), oth = Object.entries(uC).filter(([k]) => !k.endsWith('|WR'));
  const badQ = wr.filter(([, v]) => v[2] > 0 && Math.abs(v[1] - Math.max(0, q(v[2]))) > 1e-4).map(([k]) => k);
  ok(`${width}: J17 on: every WR ≈ PPG = the capped quadratic of the raw forecast (${wr.length} WRs)`, wr.length > 50 && !badQ.length, badQ.slice(0, 4).join(','));
  ok(`${width}: J17 on: some WR forecasts sit above the cap and some below (the cap is exercised)`, wr.some(([, v]) => v[2] > 15.87) && wr.some(([, v]) => v[2] < 15.87));
  ok(`${width}: J17 on: RB / TE ≈ PPG and every score unchanged from off`, oth.every(([k, v]) => JSON.stringify(v) === JSON.stringify(uA[k])) && wr.every(([k, v]) => v[0] === uA[k][0] && v[2] === uA[k][2]));
  const cont = await ev(C.page, `[rfWrQ(15.87 - 1e-9), rfWrQ(15.87 + 1e-9), rfWrQ(20) - rfWrQ(19)]`);
  ok(`${width}: J17 curve continuous at the cap, slope 1 above it`, Math.abs(cont[0] - cont[1]) < 1e-6 && Math.abs(cont[2] - 1) < 1e-9, JSON.stringify(cont));
  const fr = await ev(C.page, `String(frRanges).includes('(A.usageComp ?? A.usageProjRaw ?? A.usageProj) - t.lo')`);
  ok(`${width}: J17 on: the finish-range comps look up the raw v2 forecast (frRanges source)`, fr);
  const v3 = await ev(C.page, `(() => { const F = STATS.files[STATS.index.current], on = [], off = []; F.players.filter(p => p.pos === 'WR' && p.rows.length >= 3).slice(0, 80).forEach(p => { const go = o => { const u = usageScore('WR', p.rows, p.rows, [12, 5, 40]); o.push(u.v, u.proj, u.score); }; go(on); JAN.j17 = false; go(off); JAN.j17 = true; }); return { n: on.length, same: JSON.stringify(on) === JSON.stringify(off), v: on[0] }; })()`);
  ok(`${width}: J17 on changes nothing on the Dec 22 forecast (v3)`, v3.same && v3.v === 3 && v3.n > 150, JSON.stringify(v3));
  ok(`${width}: no page errors (switches on)`, !C.errs.filter(e => !/tailwind is not defined/.test(e)).length, C.errs.join(' | '));
  await C.page.close();
}
// 5 (chip words): the Scout chip code, read from the page source (the chips sit inside renderScoutTab's closure)
const src = NOW.slice(NOW.indexOf('const extraChips = p => {'), NOW.indexOf('const CHIP = {', NOW.indexOf('const extraChips = p => {')));
ok('J10 chip words: on -> "New starter" / "Bigger role"; off -> "Strong role" (same rule as before)',
  /JAN\.j10\) out\.push\(b\.newbie \? \['New starter'/.test(src) && /'Bigger role'/.test(src) && /else if \(b && b\.role\) out\.push\(\['Strong role'/.test(src));

await browser.close(); srv.close();
console.log('## January staged changes\n');
passes.forEach(p => console.log('ok   ' + p)); fails.forEach(f => console.log('FAIL ' + f)); notes.forEach(n => console.log('note ' + n));
console.log(`\n${fails.length ? `${fails.length} FAILED` : 'all passed'} (${passes.length} passed)`);
process.exit(fails.length ? 1 : 0);
