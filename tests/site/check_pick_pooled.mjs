// The hub's "What a rookie pick usually becomes" table (Dec 21, Fable review 8): build_pick_odds.py pools a later group
// that beats an earlier one, so pooled rows show the same numbers. The row now says so. Headless Chromium on a made-up
// 12-team league (fixture.mjs), using the page's own renderPickOddsGraph and the real data/pick-odds.json:
//   A. superflex: every run of equal rows says "pooled <lo>-<hi>, <n> players", n summed from the file's audit rows
//   B. rows that aren't pooled keep "rookie picks <lo>-<hi>" with no pooled tag
//   C. a pooled row's tooltip gives each group's own rate and count from the audit rows
//   D. failure injection: with the audit rows gone, pooled rows still say "pooled" (no count) and nothing breaks
//   E. 1QB (no pooled pair in today's file): no row says "pooled"
//   F. at 390 px the pooled label wraps inside its row (no sideways scroll in the grid). A guard only: it passes on
//      c2e9e81 too, and this harness has no Tailwind build, so the real phone layout isn't measured here.
//   G. the file itself: every row whose shown numbers differ from its raw audit group (it was pooled) sits in a run
//      sharing all three numbers, the only case the page tags. build_pick_odds.py pools Hit and Starter-or-better
//      separately, so a rebuild could pool only one. Checked on made-up files both ways; equal rounded numbers that
//      weren't pooled (1QB picks 9-12 and 13-18, 39% bust each) don't fire it. January: the build writes which rows
//      it pooled.
//   H. 1QB: the 9-12 / 13-18 pair isn't tagged (equal bust % by chance, not pooled)
// E uses the same equal-rows rule as the page, so it can't catch that rule being wrong; G is the independent check.
// Negative control: origin/main c2e9e81 shows two equal rows with no tag, so A, C, D fail there (5 fails on c2e9e81 with this file, Dec 21).
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_pick_pooled.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8798);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 400) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'pick-odds.json'), 'utf8'));

async function open(sf, width) {
  const n = 12, rounds = 4;
  const { L, body } = buildLeague(ROOT, { n, sf, rounds });
  const slots = ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'FLEX'].concat(sf ? ['SUPER_FLEX'] : []);
  const saved = [{ id: L, name: 'Test League', numTeams: n, isSf: sf, ppr: 1, tep: 0.5, rounds, slots, me: 'Team1', qbValMode: sf ? 'sf' : '1qb', playoffTeams: 6, playoffWeekStart: 15 }];
  const ctx = await browser.newContext({ viewport: { width, height: 900 } });
  const page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg, s]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', s); } catch (e) { /* */ } }, [L, JSON.stringify(saved)]);
  await page.route(/^https?:\/\/(?!localhost)/, async route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' });
    if (/api\.sleeper\.app/.test(u.host)) { const b = body[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return route.fulfill({ status: 500, body: 'x' });
  });
  await page.goto(`http://localhost:${PORT}/index.html`);
  const ev = s => page.evaluate(x => window.__ev(x), s);
  let ready = false;
  for (let i = 0; i < 150 && !ready; i++) { try { ready = await ev(`activeLeague.id === '${L}' && !!PICK_ODDS_META && !!document.getElementById('pickOddsGrid')`); } catch (e) { /* */ } if (!ready) await sleep(200); }
  return { ctx, page, ev, errs, ready };
}
const rows = ev => ev(`(renderPickOddsGraph(), [...document.querySelectorAll('#pickOddsGrid > div')].map(d => { const s = d.querySelector('span[title]'); return { t: d.querySelector('.text-\\\\[11px\\\\]').textContent, tip: s ? s.title : '' }; }))`);

// the runs of equal rows in the file itself (the expectation, not the page's code)
// G's rule: a row whose shown numbers differ from its raw group was pooled; it must sit in a run of rows that share all
// three numbers (the only case the page tags). Equal rounded numbers alone aren't pooling.
const partial = (T, RAW) => { const bad = []; for (let i = 0; i < Math.min(7, T.length); i++) {
  const moved = T[i][2] !== RAW[i].hit || Math.abs(T[i][2] + T[i][3] - RAW[i].hit - RAW[i].starter) > 1;   // raw starter rounds apart from hit
  const inRun = [i - 1, i + 1].some(j => T[j] && j < 7 && T[j][2] === T[i][2] && T[j][3] === T[i][3] && T[j][4] === T[i][4]);
  if (moved && !inRun) bad.push(i); } return bad; };
const runs = T => { const out = []; T.slice(0, 7).forEach((r, i) => { const p = out[out.length - 1]; if (p && T[p.z][2] === r[2] && T[p.z][3] === r[3] && T[p.z][4] === r[4]) p.z = i; else out.push({ a: i, z: i }); }); return out.filter(x => x.z > x.a); };

for (const [k, T, R] of [['sf', DATA.sf, DATA.audit.sfRaw], ['oneQb', DATA.oneQb, DATA.audit.oneQbRaw]]) ok(`G. ${k}: every pooled row is in a run the page tags`, partial(T, R).length === 0, JSON.stringify(partial(T, R)));
{ const T = [[1, 4, 83, 6, 11], [5, 8, 54, 14, 32], [9, 12, 54, 20, 26]], R = [{ hit: 83, starter: 6 }, { hit: 53, starter: 14 }, { hit: 56, starter: 20 }];
  ok('G. fires on a made-up hit-only pool (5-8 and 9-12 share 54% hit, not starter)', partial(T, R).join() === '1,2', JSON.stringify(partial(T, R))); }
{ const T = [[9, 12, 47, 14, 39], [13, 18, 41, 20, 39]], R = [{ hit: 47, starter: 14 }, { hit: 41, starter: 20 }];
  ok('G. quiet on equal rounded numbers that weren\'t pooled (1QB 39% bust twice)', partial(T, R).length === 0); }
{
  const { ctx, page, ev, errs, ready } = await open(true, 1280);
  ok('superflex page loaded with the pick-odds file', ready, errs.join(' | '));
  const R = await rows(ev), T = DATA.sf, RAW = DATA.audit.sfRaw, RU = runs(T);
  ok('today\'s superflex file has a pooled run (the case this fixes)', RU.length > 0, JSON.stringify(T));
  for (const { a, z } of RU) {
    const n = RAW.slice(a, z + 1).reduce((t, r) => t + r.n, 0);
    for (let i = a; i <= z; i++) {
      ok(`A. row ${i} says pooled ${T[a][0]}-${T[z][1]}, ${n} players`, R[i].t.includes(`pooled ${T[a][0]}–${T[z][1]}, ${n} players`), R[i].t);
      const want = RAW.slice(a, z + 1).map(r => `Picks ${r.lo}–${r.hi}: ${r.hit}% hit (${Math.round(r.hit * r.n / 100)} of ${r.n})`);
      ok(`C. row ${i} tooltip has each group's own rate`, want.every(w => R[i].tip.includes(w)), R[i].tip);
    }
  }
  const inRun = i => RU.some(({ a, z }) => i >= a && i <= z);
  R.forEach((r, i) => { if (!inRun(i)) ok(`B. row ${i} not pooled keeps its own range`, r.t === `rookie picks ${T[i][0]}–${T[i][1]}` && !r.tip, r.t); });
  const R2 = await ev(`(PICK_ODDS_META = Object.assign({}, PICK_ODDS_META, { audit: undefined }), 1)`).then(() => rows(ev));
  ok('D. audit rows gone: pooled rows still tagged, no count, no error', RU.every(({ a }) => R2[a].t.includes('pooled') && !/players/.test(R2[a].t) && R2[a].tip.length > 0) && !errs.length, JSON.stringify(R2) + errs.join('|'));
  await ctx.close();
}
{
  const { ctx, page, ev, errs, ready } = await open(false, 1280);
  ok('1QB page loaded', ready, errs.join(' | '));
  const R = await rows(ev);
  const RU = runs(DATA.oneQb);
  ok('H. 1QB: no row tagged pooled (no row differs from its raw group)', R.every(r => !/pooled/.test(r.t)), JSON.stringify(R));
  ok(`E. 1QB: pooled tags only on equal rows (${RU.length} runs in the file)`, R.filter(r => /pooled/.test(r.t)).length === RU.reduce((t, x) => t + x.z - x.a + 1, 0), JSON.stringify(R));
  await ctx.close();
}
{
  const { ctx, page, ev, errs, ready } = await open(true, 390);
  ok('390 px page loaded', ready, errs.join(' | '));
  await rows(ev);
  const ov = await ev(`(() => { const g = document.getElementById('pickOddsGrid'); const d = g.closest('details'); if (d) d.open = true; const rs = [...g.children].map(c => c.scrollWidth - c.clientWidth); return [g.scrollWidth, g.clientWidth, Math.max(...rs)]; })()`);
  // The page itself is 398 px wide at 390 in this harness on origin/main too (no Tailwind build here), so only the grid
  // and its rows are checked: the longer pooled label must wrap inside its row.
  ok('F. 390 px: the grid and each row fit (the pooled label wraps)', ov[0] <= ov[1] + 1 && ov[2] <= 1, JSON.stringify(ov));
  await ctx.close();
}
await browser.close(); srv.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
