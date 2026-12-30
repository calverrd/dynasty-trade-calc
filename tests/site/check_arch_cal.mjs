// 493310f's two trade-calc / Value chart changes (Dec 17, swarm Pass 2), for Gemini's confirmation pass (Dec 18).
// Headless Chromium on the made-up league (fixture.mjs) at 1280 and 390:
//   ARCH  teamArchetype's lineup leg fills an empty starting slot at waiver level (waiverFill('rdv')), as the Power
//         Rankings' Win Now does: every team's lineup leg equals Win Now, and one team with its QBs taken away (failure
//         injection) reads higher with the fill than without it (the code before 493310f).
//   CAL   calibrateAdj's "How each source grades your league's trades" grades each source at its own adjustment (srcAdj(m)), as
//         the trade analysis does, on a set of made-up uneven trades from the league's rosters; on Auto, at least one
//         source's median differs from grading every source at the slider's adjustment (the code before).
// The made-up league has no FantasyCalc redraft values offline; when none are loaded the check gives each player a
// stand-in (0.6 x his dynasty value) so the redraft branch runs, and says so.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] [OFFLINE=1 TW_JS=<file>] node tests/site/check_arch_cal.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const INDEX = process.env.INDEX ? path.resolve(process.env.INDEX) : path.join(ROOT, 'index.html');   // INDEX=<page>: run on another copy (the pre-493310f check)
const PORT = +(process.env.PORT || 8798), OFFLINE = process.env.OFFLINE === '1', TW = OFFLINE && process.env.TW_JS ? fs.readFileSync(process.env.TW_JS, 'utf8') : null;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], passes = [], notes = [];
const ok = (name, cond, detail = '') => (cond ? passes.push(name + (detail ? `  (${detail})` : '')) : fails.push(`${name}${detail ? `  [${detail}]` : ''}`));

const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = u === '/' || u === '/index.html' ? INDEX : path.join(ROOT, u);
  if ((!f.startsWith(ROOT) && f !== INDEX) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let body = fs.readFileSync(f);
  if (f === INDEX) body = body.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'text/plain' }); r.end(body);
}).listen(PORT);

const { L, body: SL } = buildLeague(ROOT);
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
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFFLINE ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};' + (TW ? '\n' + TW : ''), contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return route.fulfill({ status: 500, body: 'x' });
  });
  await page.goto(`http://localhost:${PORT}/index.html`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => typeof window.__ev === 'function', null, { timeout: 30000 });
  await page.waitForFunction(() => window.__ev('owners.length >= 12 && P.length > 100'), null, { timeout: 60000 });
  return { page, errs };
}
const ev = (page, s) => page.evaluate(s => window.__ev(s), s);

for (const width of [1280, 390]) {
  const { page, errs } = await open(width);
  const stand = await ev(page, `(() => { if (HAS_RDV()) return false; P.forEach(p => { if (p && !p.pick && V[p.id] > 0) p.rdv = Math.round(0.6 * V[p.id]); }); return true; })()`);
  if (stand) notes.push(`${width}: no redraft values offline; stand-in rdv = 0.6 x dynasty value`);

  // ARCH: lineup leg = Win Now for every team
  const a = await ev(page, `(() => {
    const win = o => solveLineup((T[o].ids || []).filter(id => !longOut(id, o)), id => (P[id] && P[id].rdv) || 0, waiverFill('rdv')).total;
    ARCH_CACHE = {}; teamArchetype(owners[0]);
    const leg = ARCH_CACHE.starts.slice(), wn = owners.map(win).sort((x, y) => y - x);
    return { n: owners.length, same: leg.length === wn.length && leg.every((v, i) => Math.abs(v - wn[i]) < 1e-6) };
  })()`);
  ok(`ARCH ${width}: teamArchetype's lineup leg equals the Power Rankings' Win Now for every team`, a.same, `${a.n} teams`);
  // failure injection: one team loses its QBs; the fill must lift its lineup leg above the no-fill (pre-493310f) reading
  const inj = await ev(page, `(() => {
    const o = owners[1], keep = T[o].ids.slice();
    T[o].ids = keep.filter(id => !(P[id] && P[id].pos === 'QB'));
    const ids = T[o].ids.filter(id => !longOut(id, o)), rv = id => (P[id] && P[id].rdv) || 0;
    const withFill = solveLineup(ids, rv, waiverFill('rdv')).total, noFill = solveLineup(ids, rv).total;
    ARCH_CACHE = {}; teamArchetype(o); const inStarts = ARCH_CACHE.starts.some(v => Math.abs(v - withFill) < 1e-6);
    T[o].ids = keep; ARCH_CACHE = {};
    return { withFill, noFill, inStarts };
  })()`);
  ok(`ARCH ${width}: a team with no QB reads higher with the waiver fill than without (injected)`, inj.withFill > inj.noFill && inj.inStarts,
     `with ${inj.withFill.toFixed(0)}, without ${inj.noFill.toFixed(0)}`);

  // CAL: each source at its own adjustment, on made-up uneven trades
  const c = await ev(page, `(() => {
    const prevAuto = st.adjAuto; st.adjAuto = true;
    const pool = P.filter(p => p && !p.pick && V[p.id] > 500).sort((x, y) => V[y.id] - V[x.id]);
    const g = [];
    for (let i = 0; i + 2 < Math.min(pool.length, 60); i += 3)
      g.push({ when: new Date(), sides: [{ got: [{ id: pool[i].id, v: V[pool[i].id], pos: pool[i].pos }] },
                                         { got: [pool[i + 1], pool[i + 2]].map(p => ({ id: p.id, v: V[p.id], pos: p.pos })) }] });
    const cal = calibrateAdj(g);
    const med = arr => { const a = arr.slice().sort((x, y) => x - y), m = a.length >> 1; return a.length % 2 ? a[m] : (a[m - 1] + a[m]) / 2; };
    const at = (m, k) => med(g.map(t => evalIds(t.sides[0].got.map(x => x.id), t.sides[1].got.map(x => x.id), m, k).gapPct));
    const rows = (cal.sources || []).map(s => ({ m: s.m, med: s.med, own: at(s.m, srcAdj(s.m)), slider: at(s.m, st.adj), k: srcAdj(s.m) }));
    st.adjAuto = prevAuto;
    return { n: g.length, adj: st.adj, rows };
  })()`);
  ok(`CAL ${width}: every source's median is graded at its own adjustment`, c.rows.length === 3 && c.rows.every(r => Math.abs(r.med - r.own) < 1e-9),
     c.rows.map(r => `${r.m} x${r.k.toFixed(2)} ${r.med.toFixed(1)}`).join(', ') + `; ${c.n} trades`);
  ok(`CAL ${width}: on Auto, at least one source differs from grading at the slider's x${c.adj.toFixed(2)} (the code before)`,
     c.rows.some(r => Math.abs(r.own - r.slider) > 1e-9), c.rows.map(r => `${r.m} ${(r.own - r.slider).toFixed(3)} pts`).join(', '));
  ok(`${width}: no page errors`, !errs.length, errs.slice(0, 2).join(' | '));
  await page.close();
}
await browser.close(); srv.close();
console.log(`## 493310f calc / chart checks: ${fails.length ? fails.length + ' failed' : 'all passed'}`);
if (fails.length) console.log('### Failed\n' + fails.map(f => '- ' + f).join('\n'));
console.log('### Passed\n' + passes.map(p => '- ' + p).join('\n'));
if (notes.length) console.log('### Notes\n' + notes.map(n => '- ' + n).join('\n'));
process.exit(fails.length ? 1 : 0);
