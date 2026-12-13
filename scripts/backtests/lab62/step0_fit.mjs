// Lab 62 Step 0(a) (PLAN.md): the lab's fit and values against the page itself. Loads index.html with the site checks' hook
// on a made-up 12-team superflex TE+ league (no real league or trade), builds made-up trades from the page's own assets,
// and compares: (1) each asset's KTC and FantasyCalc value, page vs l62core (players, and next-year generic picks);
// (2) calibrateAdj's best fits (bestK, bestF) vs l62core's fit on the page's grid. Pass = every number equal.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] node scripts/backtests/lab62/step0_fit.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { loadPage, loadData, makeValuer, grid, bestOf, median, gapsFor } from './l62core.mjs';
const ROOT = path.resolve(process.argv[2] || '.');
const SH = { n: 12, isSf: true, tep: 0.5, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'FLEX', 'SUPER_FLEX'] };
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let body = fs.readFileSync(f);
  if (u === '/index.html') body = body.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'text/javascript' }); r.end(body);
}).listen(8862);
const L = '900000000000000062', n = SH.n;
const ktc = JSON.parse(fs.readFileSync(`${ROOT}/ktc.json`, 'utf8')).players.filter(p => p.sleeperId && ['QB', 'RB', 'WR', 'TE'].includes(p.position))
  .sort((a, b) => (b.oneQBValues?.value || 0) - (a.oneQBValues?.value || 0));
const teams = Array.from({ length: n }, () => []);
ktc.slice(0, 14 * n).forEach((p, i) => { const rd = Math.floor(i / n), k = i % n; teams[rd % 2 ? n - 1 - k : k].push(String(p.sleeperId)); });
const SL = {
  [`/league/${L}`]: { league_id: L, name: 'Probe League', season: '2026', status: 'in_season', total_rosters: n, roster_positions: [...SH.slots, ...Array(10).fill('BN')],
    scoring_settings: { rec: 1, bonus_rec_te: SH.tep, pass_td: 4 }, settings: { playoff_teams: 6, playoff_week_start: 15, num_teams: n, type: 2, draft_rounds: SH.rounds, leg: 14 } },
  [`/league/${L}/rosters`]: teams.map((pl, i) => ({ roster_id: i + 1, owner_id: `u${i + 1}`, players: pl, reserve: [], taxi: [], starters: pl.slice(0, SH.slots.length),
    settings: { wins: i % 7, losses: 13 - (i % 7), ties: 0, fpts: 1500 + i, fpts_decimal: 0, ppts: 1600 + i, ppts_decimal: 0, fpts_against: 1500, fpts_against_decimal: 0 } })),
  [`/league/${L}/users`]: teams.map((_, i) => ({ user_id: `u${i + 1}`, display_name: `Team${i + 1}`, metadata: { team_name: `Team ${i + 1}` } })),
};
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
await page.addInitScript(([lg, sh]) => { localStorage.setItem('dtv_hub_active_league_v2', lg);
  localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Probe League', numTeams: sh.n, isSf: sh.isSf, ppr: 1, tep: sh.tep, rounds: sh.rounds, slots: sh.slots, me: 'Team1', qbValMode: 'auto', draftOrder: 'standings', draftLottery: false }])); }, [L, SH]);
await page.route(/^https?:\/\/(?!localhost)/, route => {
  const u = new URL(route.request().url());
  if (/cdn\.tailwindcss\.com/.test(u.host)) return route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' });
  if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
  if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
  return route.fulfill({ body: '' });
});
await page.goto('http://localhost:8862/index.html#chart');
for (let i = 0; i < 40; i++) { let k = 0; try { k = await page.evaluate(() => window.__ev ? window.__ev('owners.length') : 0); } catch (e) { /* */ } if (k >= n) break; await page.waitForTimeout(500); }
await page.waitForTimeout(1500);

// the page's assets with both sources' own values: players (sleeper id) and 2028 generic picks (the log's picks have no slot
// or tier, so they are the generic pick; the calculator's Early / Late tier chips are other assets, left out)
const assets = await page.evaluate(() => window.__ev(`(() => { const K = modeValues('ktc'), F = modeValues('fc');
  return { kMax: K.max, fMax: F.max, src: st.src, tep: activeLeague.tep, players: P.filter(p => p && !p.pick && p.sleeperId && p.k > 0 && p.fRaw > 0 && p.pos !== 'PICK')
    .map(p => ({ id: p.id, sid: p.sleeperId, pos: p.pos, k: K.vals[p.id], f: F.vals[p.id] })),
    picks: P.filter(p => p && p.pick && p.year === 2028 && !p.slot && !p.tier && p.rd <= 4).map(p => ({ id: p.id, rd: p.rd, k: K.vals[p.id], f: F.vals[p.id] })),
    tierChips: P.filter(p => p && p.pick && p.year === 2028 && !p.slot && p.tier).length }; })()`));

// (1) values: l62core on the same day's files (the page reads ktc.json and data/fc; l62core reads the histories' last day)
const core = loadPage(ROOT), D = loadData(ROOT, core), value = makeValuer(D, core);
const kDay = D.kdays[D.kdays.length - 1], fDay = D.fdays[D.fdays.length - 1];
const one = (pl, pk) => ({ qb: 2, n: 12, tep: SH.tep, sides: [[pl, pk, 0], [[], ['2029.4'], 0]] });
let vSame = 0, vDiff = [], pSame = 0, pDiff = [];
for (const p of assets.players) { const vk = value(one([p.sid], []), 'ktc', kDay), vf = value(one([p.sid], []), 'fc', fDay);
  const ck = vk ? vk.a[0] : 0, cf = vf ? vf.a[0] : 0; if (ck === p.k && cf === p.f) vSame++; else vDiff.push(`${p.pos} page ${p.k}/${p.f} lab ${ck}/${cf}`); }
for (const p of assets.picks) { const vk = value(one([], [`2028.${p.rd}`]), 'ktc', kDay), vf = value(one([], [`2028.${p.rd}`]), 'fc', fDay);
  const ck = vk ? vk.a[0] : 0, cf = vf ? vf.a[0] : 0; if (ck === p.k && cf === p.f) pSame++; else pDiff.push(`2028 rd ${p.rd} page ${p.k}/${p.f} lab ${ck}/${cf}`); }
const vmK = value(one([assets.players[0].sid], []), 'ktc', kDay).vmax, vmF = value(one([assets.players[0].sid], []), 'fc', fDay).vmax;
console.log(`Step 0(a), made-up 12-team superflex TE+0.5 league; page errors ${errs.length}; page source ${assets.src}.`);
console.log(`(1) values, page vs lab: players ${vSame} of ${assets.players.length} equal (KTC and FantasyCalc)${vDiff.length ? '; differ: ' + vDiff.slice(0, 5).join('; ') : ''}; ` +
  `2028 generic picks ${pSame} of ${assets.picks.length} equal${pDiff.length ? '; differ: ' + pDiff.join('; ') : ''} (${assets.tierChips} Early / Late tier chips not compared). Top value page ${assets.kMax} / ${assets.fMax}, lab ${vmK} / ${vmF}.`);

// (2) the fit: 20 made-up trade sets from the page's players (deterministic; shapes and value ranges vary so the best fits
// land in different places), each graded by the page's calibrateAdj and by l62core's fit on the page's grid
const pl = assets.players.slice().sort((a, b) => b.k - a.k); let s = 62; const rnd = () => (s = (s * 1664525 + 1013904223) >>> 0) / 2 ** 32;
const G = grid(core.pageGridMax);
const labFit = (trades, src) => { const un = trades.filter(([A, B]) => A.length !== B.length), key = src === 'ktc' ? 'k' : 'f', vm = src === 'ktc' ? vmK : vmF;
  const per = un.map(([A, B]) => gapsFor(core.evalValues, A.map(p => p[key]), B.map(p => p[key]), vm, G));
  return bestOf(G.map((_, j) => median(per.map(g => g[j]))), G).k; };
let same = 0; const seen = [];
for (let set = 0; set < 20; set++) {   // 20 sets of 40 trades: enough for the best fits to land on many different values (they did: 20)
  const top = 10 + 10 * (set % 5), depth = 1.2 + 0.25 * (set % 4), trades = [];
  const pickN = (k, lo, hi) => Array.from({ length: k }, () => pl[Math.min(pl.length - 1, lo + Math.floor(rnd() * (hi - lo)))]);
  for (let i = 0; i < 40; i++) { const shape = [[1, 2], [1, 3], [2, 3], [1, 1], [2, 2], [1, 2]][i % 6]; trades.push([pickN(shape[0], 0, top), pickN(shape[1], Math.round(top / 2), Math.round(top * depth * 2))]); }
  const ids = trades.map(([A, B]) => [A.map(p => p.id), B.map(p => p.id)]);
  const pf = await page.evaluate(ids => window.__ev(`(() => { const ids = ${JSON.stringify(ids)}; const now = new Date();
    const graded = ids.map(([a, b]) => ({ when: now, sides: [{ got: a.map(id => ({ id, v: V[id], pos: P[id].pos })) }, { got: b.map(id => ({ id, v: V[id], pos: P[id].pos })) }] }));
    const c = calibrateAdj(graded); return { n: c.n, uneven: c.uneven, bestK: c.bestK, bestF: c.bestF }; })()`), ids);
  const lk = labFit(trades, 'ktc'), lf = labFit(trades, 'fc');
  if (Math.abs(pf.bestK - lk) < 1e-9 && Math.abs(pf.bestF - lf) < 1e-9) same++; else console.log(`  set ${set}: page x${pf.bestK} / x${pf.bestF}, lab x${lk} / x${lf}`);
  seen.push(pf.bestK, pf.bestF);
}
console.log(`(2) fit: 20 made-up sets of 40 trades (about two thirds uneven): page and lab best fits equal in ${same} of 20 (KTC and FantasyCalc); ` +
  `page best fits ranged x${Math.min(...seen).toFixed(2)} to x${Math.max(...seen).toFixed(2)}, ${new Set(seen.map(String)).size} different values.`);
const pass = !errs.length && !vDiff.length && !pDiff.length && assets.kMax === vmK && assets.fMax === vmF && same === 20;
console.log(`Step 0(a): ${pass ? 'PASS' : 'FAIL'}`);
await browser.close(); srv.close();
if (!pass) process.exit(1);
