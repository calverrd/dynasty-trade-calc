// Step 0 for J8: po_core.mjs's standalone playoffOdds must reproduce the page's own playoff odds exactly. Loads the
// site in headless Chromium with the made-up 12-team league (tests/site/fixture.mjs), reads the page's inputs and
// results through the same test hook check_site.mjs uses, and compares field by field. Scenarios: the league as it is;
// division quotas (League B's rules) and a fixed division bracket (League C's rules), with divisions set on the made-up
// teams; median game + two-week rounds + reseeding + Max PF draft order; and "as of" Weeks 3, 6 and 9
// (the labs' own records: right against the standings, and one win and one loss a game).
// Usage: PW_MODULE=<playwright index.mjs> CHROME_PATH=<chrome> OFFLINE=1 node scripts/backtests/playoff_odds/po_core_step0.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from '../../../tests/site/fixture.mjs';
import { loadCore } from './po_core.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8795), OFFLINE = !!process.env.OFFLINE;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HTML = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const playoffOdds = loadCore(HTML);
const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  const type = f.endsWith('.html') ? 'text/html' : f.endsWith('.css') ? 'text/css' : f.endsWith('.js') || f.endsWith('.mjs') ? 'text/javascript' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream';
  let body = fs.readFileSync(f);
  if (u === '/index.html') body = body.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': type }); r.end(body);
}).listen(PORT);
const { L, body: SL } = buildLeague(ROOT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
await page.addInitScript(([lg]) => { try {
  localStorage.setItem('dtv_hub_active_league_v2', lg);
  localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
    slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }]));
} catch (e) { /* */ } }, [L]);
await page.route(/^https?:\/\/(?!localhost)/, route => {
  const u = new URL(route.request().url());
  if (/cdn\.tailwindcss\.com/.test(u.host)) return route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' });
  if (/api\.sleeper\.app/.test(u.host)) {
    if (/schedule\/nfl/.test(u.pathname)) return route.fulfill({ body: '[]', contentType: 'application/json' });
    const p = u.pathname.replace('/v1', ''), b = SL[p];
    return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' });
  }
  if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
  return route.fulfill({ body: '' });
});
await page.goto(`http://localhost:${PORT}/index.html#league`);
const ev = s => page.evaluate(x => window.__ev(x), s);
for (let i = 0; i < 40; i++) { let ok = false; try { ok = await ev('owners.length >= 12 && !!playoffData()'); } catch (e) { /* */ } if (ok) break; await page.waitForTimeout(500); }

// the page's inputs and its own result, read in one go
const PICK = `m => m && ({ base: m.base, mu: Array.from(m.mu), sd: m.sd, G: m.G, left: m.left, pt: m.pt, byes: m.byes, quota: m.quota, bracket: m.bracket, reseed: m.reseed, maxpf: m.maxpf, median: m.median, hideLast: m.hideLast })`;
const READ = `(() => { PO_MODEL = { key: '', m: null };
  const pick = ${PICK};
  const lg = activeLeague, d = playoffData();
  const inp = { league: { id: lg.id, season: lg.season, playoffTeams: lg.playoffTeams, playoffType: lg.playoffType, playoffReseed: lg.playoffReseed, median: lg.median, draftOrder: lg.draftOrder },
    owners: owners.slice(), T: Object.fromEntries(owners.map(k => [k, { r: T[k].r, pf: T[k].pf, mpf: T[k].mpf, div: T[k].div, rid: T[k].rid }])),
    winNow: Object.fromEntries(owners.map(k => [k, winNowOf(T[k].ids)])), data: d, rules: LEAGUE_RULES[lg.id] || null };
  const live = pick(playoffModel());
  return JSON.parse(JSON.stringify({ inp, live })); })()`;
const AS_OF = (g, r) => `(() => { PO_MODEL = { key: '', m: null }; const m = playoffModel({ G: ${g}, w: ${JSON.stringify(r.w)}, pf: ${JSON.stringify(r.pf)}, N: 500 }), pick = ${PICK}; return JSON.parse(JSON.stringify(pick(m))); })()`;
const SETUP = {
  'as is': `(() => { delete LEAGUE_RULES[activeLeague.id]; owners.forEach(k => { T[k].div = 0; }); })()`,
  'division quotas (League B rules)': `(() => { LEAGUE_RULES[activeLeague.id] = QUOTA_LOTTERY_RULES; owners.forEach((k, i) => { T[k].div = i < 6 ? 2 : 1; }); })()`,
  'fixed division bracket (League C rules)': `(() => { LEAGUE_RULES[activeLeague.id] = DIV_BRACKET_RULES; owners.forEach((k, i) => { T[k].div = 1 + Math.floor(i / 3); }); })()`,
  'median game, two-week rounds, reseed, Max PF order': `(() => { delete LEAGUE_RULES[activeLeague.id]; owners.forEach(k => { T[k].div = 0; });
    activeLeague.median = true; activeLeague.playoffType = 2; activeLeague.playoffReseed = 1; activeLeague.draftOrder = 'maxpf'; })()`,
};
const pick = m => m && ({ base: m.base, mu: Array.from(m.mu), sd: m.sd, G: m.G, left: m.left, pt: m.pt, byes: m.byes, quota: m.quota, bracket: m.bracket, reseed: m.reseed, maxpf: m.maxpf, median: m.median, hideLast: m.hideLast });
let bad = 0;
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
console.log(`J8 step 0: po_core.mjs (functions read from index.html) vs the page's own playoff odds. Made-up 12-team league, ${new Date().toISOString().slice(0, 10)}.`);
for (const [name, setup] of Object.entries(SETUP)) {
  await ev(setup);
  const P = await ev(READ);
  const live = pick(playoffOdds(P.inp));
  const okLive = same(JSON.parse(JSON.stringify(live)), P.live);
  // the labs' records: at the live week they are the standings (a median league's made-up standings don't count that game), and every game gives out one win
  const teams = P.inp.owners, live0 = playoffOdds.records(P.inp, P.live.G), won = r => teams.reduce((a, k) => a + r.w[k], 0), stand = P.inp.league.median || teams.every(k => { const [w = 0, , t = 0] = String(P.inp.T[k].r).split('-').map(Number); return Math.abs(live0.w[k] - (w + 0.5 * t)) < 1e-9; });
  P.asOf = []; for (const g of [3, 6, 9]) P.asOf.push({ g, m: await ev(AS_OF(g, playoffOdds.records(P.inp, g))) });
  const rows = P.asOf.map(a => {
    const r = playoffOdds.records(P.inp, a.g), m = pick(playoffOdds({ ...P.inp, asOf: { G: a.g, w: r.w, pf: r.pf, N: 500 } }));
    return { g: a.g, rec: stand && Math.abs(won(r) - teams.length * a.g * (P.inp.league.median ? 1 : 0.5)) < 1e-9, odds: same(JSON.parse(JSON.stringify(m)), a.m) };
  });
  // negative control: the same week-6 run with the Win Now term zeroed must NOT match (else the comparison is blind)
  const r6 = playoffOdds.records(P.inp, 6), ctl = pick(playoffOdds({ ...P.inp, winNow: {}, asOf: { G: 6, w: r6.w, pf: r6.pf, N: 500 } }));
  const ctlDiffers = !same(JSON.parse(JSON.stringify(ctl)), P.asOf[1].m);
  // (Dec 20, Fable review 7) with no Win Now values the prior is the league mean: all 0 must equal all equal (gap term 0),
  // and must differ from raw points per game (each team's mean = its own PPG, the pre-Dec 20 path)
  const eq = pick(playoffOdds({ ...P.inp, winNow: Object.fromEntries(Object.keys(P.inp.T).map(k => [k, 5000])), asOf: { G: 6, w: r6.w, pf: r6.pf, N: 500 } }));
  const zeroIsShrink = same(JSON.parse(JSON.stringify(ctl)), JSON.parse(JSON.stringify(eq)));
  const m6 = playoffOdds({ ...P.inp, winNow: {}, asOf: { G: 6, w: r6.w, pf: r6.pf, N: 500 } });
  const rawMu = Float64Array.from(P.inp.owners.map(k => r6.pf[k] / 6));
  const rawDiffers = rawMu.every(Number.isFinite) && !same(JSON.parse(JSON.stringify(playoffOdds.sim(P.inp, m6, rawMu))), JSON.parse(JSON.stringify(m6.base)));
  const ok = okLive && rows.every(x => x.rec && x.odds) && ctlDiffers && zeroIsShrink && rawDiffers; if (!ok) bad++;
  const div = [...new Set(Object.values(P.inp.T).map(t => t.div))].join('/');
  console.log(`  ${name}: live (week ${P.live.G}, ${P.live.left} weeks left, ${P.live.pt} playoff teams, divisions ${div}) ${okLive ? 'MATCH' : 'MISMATCH'}; as of `
    + rows.map(x => `week ${x.g} records ${x.rec ? 'MATCH' : 'MISMATCH'} odds ${x.odds ? 'MATCH' : 'MISMATCH'}`).join(', ')
    + `; control (Win Now zeroed) ${ctlDiffers ? 'differs, as it should' : 'MATCHES: the check is blind'}`
    + `; no Win Now = all equal ${zeroIsShrink ? 'yes' : 'NO'}, differs from raw PPG ${rawDiffers ? 'yes' : 'NO'}`);
  if (!okLive) console.log('    page', JSON.stringify(P.live.base.po), '\n    core', JSON.stringify(live.base.po));
}
console.log(bad ? `STEP 0: ${bad} scenario(s) differ -> stop` : 'STEP 0: every scenario matches exactly');
await browser.close(); srv.close();
process.exit(bad ? 1 : 0);
