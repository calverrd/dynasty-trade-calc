// The hub's "What a rookie pick usually becomes" table (Dec 21, Fable review 8; reworked after review 8b the same day):
// build_pick_odds.py pools a later group that beats an earlier one, so pooled rows show the same numbers, and the row
// says so. Headless Chromium on a made-up 12-team league (fixture.mjs), using the page's own renderPickOddsGraph.
// Expectations come from the file, not from today's numbers, so a January rebuild that pools different rows doesn't
// fail CI for nothing:
//   A. each format (superflex and 1QB, real data/pick-odds.json): exactly the rows the file's own pooling implies are
//      tagged "pooled <lo>-<hi>, <n> players", n summed from the audit rows; every other row keeps "rookie picks lo-hi"
//   B. a made-up file with known pooled runs (so A can never pass on zero pooled rows): its runs are tagged, and an
//      equal pair that wasn't pooled (equal by rounding only) isn't
//   C. a pooled row's tooltip gives each group's own rate and count; "about" only for groups over 100 players
//   D. failure injection: with the audit rows gone, or out of line with the table (a range that doesn't match its row),
//      pooled rows still say "pooled" with no count, and nothing breaks
//   E. the file: every audit row's pick range matches its table row, in both formats
//   F. at 390 px the pooled label wraps inside its row. A guard only: it passes on c2e9e81 too, and this harness has
//      no Tailwind build, so the real phone layout isn't measured here
//   G. the file: every row whose numbers differ from its raw audit group (it was pooled) sits in a run sharing all three
//      numbers, the only case the page tags. build_pick_odds.py pools Hit and Starter-or-better separately, so a
//      rebuild could pool only one. Checked on made-up files both ways.
// Known blind spot (Fable 8b): G and the page share the "moved" rule (hit exact, Starter or better within 1 point), so
// a starter-only pool that moves a number by exactly 1 is invisible to both. January §11: the build writes its groups.
// Negative control: origin/main c2e9e81 has no pooled tag, so A, B, C, D fail there.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_pick_pooled.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs'; import { at } from './facts.mjs';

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
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, at('pick')), 'utf8'));   // the table of the set in use (model-facts.js)
const NR = 7;   // the table's 7 rows (PICK_ODDS_LABELS)

// --- the expectation, from the file (written here, not copied from the page) ---
const moved = (t, r) => t[2] !== r.hit || Math.abs(t[2] + t[3] - r.hit - r.starter) > 1;   // raw starter rounds apart from hit
const eq3 = (p, q) => p && q && p[2] === q[2] && p[3] === q[3] && p[4] === q[4];
function expectTags(T, RAW) {   // {row: {lo, hi, n, a, z}} for rows the page should tag
  const out = {};
  for (let i = 0; i < NR; i++) {
    let a = i, z = i; while (a > 0 && eq3(T[a - 1], T[i])) a--; while (z < NR - 1 && eq3(T[z + 1], T[i])) z++;
    if (z === a) continue;
    const anyMoved = RAW ? RAW.slice(a, z + 1).some((r, k) => moved(T[a + k], r)) : true;
    if (anyMoved) out[i] = { lo: T[a][0], hi: T[z][1], n: RAW ? RAW.slice(a, z + 1).reduce((t, r) => t + r.n, 0) : 0, a, z };
  }
  return out;
}
// (Dec 31) a hit-only pool that moved no group by more than a point is let be: the row is off by less than the rounding of a tag's own numbers (the 2.0 table: 13-18 and 19-24 came out 13 and 14 of 78, both shown as 17%)
const partial = (T, RAW) => { const bad = [], far = i => { let a = i, z = i; while (a > 0 && T[a - 1][2] === T[i][2]) a--; while (z < NR - 1 && T[z + 1][2] === T[i][2]) z++;
    return T.slice(a, z + 1).some((t, k) => Math.abs(t[2] - RAW[a + k].hit) > 1 || Math.abs(t[2] + t[3] - RAW[a + k].hit - RAW[a + k].starter) > 1); };
  for (let i = 0; i < NR; i++) { const inRun = [i - 1, i + 1].some(j => j >= 0 && j < NR && eq3(T[j], T[i])); if (moved(T[i], RAW[i]) && !inRun && far(i)) bad.push(i); } return bad; };
const aligned = (T, RAW) => Array.from({ length: NR }, (_, i) => i).every(i => RAW[i] && RAW[i].lo === T[i][0] && RAW[i].hi === T[i][1]);
const tipFor = r => `Picks ${r.lo}–${r.hi}: ${r.hit}% hit (${r.n > 100 ? 'about ' : ''}${Math.round(r.hit * r.n / 100)} of ${r.n})`;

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
// swap in a made-up table for the format on screen; the page reads PICK_ODDS (superflex) or PICK_ODDS_1QB
const inject = (ev, sf, T, RAW) => ev(`(() => { const T = ${JSON.stringify(T)}, R = ${JSON.stringify(RAW)};
  ${sf ? 'PICK_ODDS = T;' : 'PICK_ODDS_1QB = T;'}
  PICK_ODDS_META = Object.assign({}, PICK_ODDS_META, { audit: R === null ? undefined : Object.assign({}, PICK_ODDS_META.audit, { ${sf ? 'sfRaw' : 'oneQbRaw'}: R }) });
  return 1; })()`);

function checkFormat(tag, R, T, RAW) {
  const X = expectTags(T, RAW);
  console.log(`   (${tag}: ${Object.keys(X).length} pooled rows expected from the file)`);
  R.slice(0, NR).forEach((r, i) => {
    const x = X[i];
    if (x) {
      ok(`A. ${tag} row ${i} says pooled ${x.lo}-${x.hi}, ${x.n} players`, r.t === `rookie picks ${T[i][0]}–${T[i][1]} · pooled ${x.lo}–${x.hi}, ${x.n} players`, r.t);
      const want = RAW.slice(x.a, x.z + 1).map(tipFor);
      ok(`C. ${tag} row ${i} tooltip has each group's own rate`, want.every(w => r.tip.includes(w)), r.tip);
    } else ok(`A. ${tag} row ${i} not pooled keeps its own range`, r.t === `rookie picks ${T[i][0]}–${T[i][1]}` && !r.tip, r.t);
  });
}

// E and G on the real file, both formats
for (const [k, T, RAW] of [['sf', DATA.sf, DATA.audit.sfRaw], ['oneQb', DATA.oneQb, DATA.audit.oneQbRaw]]) {
  ok(`E. ${k}: every audit row's pick range matches its table row`, aligned(T, RAW), JSON.stringify(RAW.map(r => [r.lo, r.hi])) + ' vs ' + JSON.stringify(T.map(r => [r[0], r[1]])));
  ok(`G. ${k}: every pooled row is in a run the page tags`, partial(T, RAW).length === 0, JSON.stringify(partial(T, RAW)));
}
// G on made-up files, both ways
{ const T = [[1, 4, 83, 6, 11], [5, 8, 54, 14, 32], [9, 12, 54, 20, 26], [13, 18, 33, 23, 44], [19, 24, 28, 9, 63], [25, 36, 16, 9, 75], [37, 48, 6, 7, 87]];
  const R = [[83, 6], [53, 14], [56, 20], [33, 22], [28, 9], [16, 9], [6, 6]].map(([hit, starter]) => ({ hit, starter }));
  ok('G. fires on a made-up hit-only pool (5-8 and 9-12 share 54% hit, not starter)', partial(T, R).join() === '1,2', JSON.stringify(partial(T, R))); }
{ const T = [[1, 4, 75, 11, 14], [5, 8, 61, 14, 25], [9, 12, 47, 14, 39], [13, 18, 41, 20, 39], [19, 24, 26, 9, 65], [25, 36, 15, 10, 75], [37, 48, 8, 6, 86]];
  const R = T.map(t => ({ hit: t[2], starter: t[3] }));
  ok('G. quiet on equal rounded numbers that weren\'t pooled (39% bust twice)', partial(T, R).length === 0); }

{ const T = [[1, 4, 67, 14, 19], [5, 8, 33, 16, 51], [9, 12, 29, 20, 51], [13, 18, 17, 14, 69], [19, 24, 17, 6, 77], [25, 36, 8, 6, 86], [37, 48, 3, 3, 94]];
  const R = [[67, 13], [33, 15], [29, 21], [17, 14], [18, 5], [8, 6], [3, 3]].map(([hit, starter]) => ({ hit, starter }));
  ok('G. quiet on a hit-only pool that moved a group by one point (13-18 and 19-24), loud when it moved by two', partial(T, R).length === 0 && partial(T, R.map((r, i) => (i === 4 ? { hit: 19, starter: 4 } : r))).join() === '4', JSON.stringify(partial(T, R))); }

// the made-up file for B, C and D: picks 5-12 pooled from 19 of 36 and 20 of 36; 25-48 pooled from two groups of 108
// (so "about" shows); 13-18 and 19-24 equal by rounding only (not pooled)
const FT = [[1, 4, 83, 6, 11], [5, 8, 54, 17, 29], [9, 12, 54, 17, 29], [13, 18, 30, 20, 50], [19, 24, 30, 20, 50], [25, 36, 10, 9, 81], [37, 48, 10, 9, 81], [49, 9999, 5, 2, 93]];
const FR = [{ lo: 1, hi: 4, n: 36, hit: 83, starter: 6 }, { lo: 5, hi: 8, n: 36, hit: 53, starter: 14 }, { lo: 9, hi: 12, n: 36, hit: 56, starter: 19 },
  { lo: 13, hi: 18, n: 54, hit: 30, starter: 20 }, { lo: 19, hi: 24, n: 54, hit: 30, starter: 20 }, { lo: 25, hi: 36, n: 108, hit: 9, starter: 9 },
  { lo: 37, hi: 48, n: 108, hit: 11, starter: 9 }, { lo: 49, hi: 9999, n: 282, hit: 5, starter: 2 }];

{
  const { ctx, page, ev, errs, ready } = await open(true, 1280);
  ok('superflex page loaded with the pick-odds file', ready, errs.join(' | '));
  checkFormat('sf', await rows(ev), DATA.sf, DATA.audit.sfRaw);
  await inject(ev, true, FT, FR);
  const R = await rows(ev), X = expectTags(FT, FR);
  ok('B. made-up file: the expectation has the 5-12 run and the 25-48 run, not 13-24', Object.keys(X).join() === '1,2,5,6', JSON.stringify(X));
  checkFormat('made-up', R, FT, FR);
  ok('C. "about" only on groups over 100 players', /about 10 of 108/.test(R[5].tip) && /about 12 of 108/.test(R[6].tip) && !/about/.test(R[1].tip), R[5].tip + ' | ' + R[1].tip);
  await inject(ev, true, FT, null);
  const R2 = await rows(ev);
  ok('D. audit rows gone: equal rows tagged pooled, no count, no error', [1, 2, 5, 6].every(i => /· pooled \d+–\d+$/.test(R2[i].t) && R2[i].tip.length > 0) && !errs.length, JSON.stringify(R2) + errs.join('|'));
  await inject(ev, true, FT, FR.map((r, i) => i === 3 ? Object.assign({}, r, { lo: 14 }) : r));
  const R3 = await rows(ev);
  ok('D. audit rows out of line (a range that doesn\'t match its row): not used, so no counts', [1, 2].every(i => /· pooled 5–12$/.test(R3[i].t)) && !errs.length, JSON.stringify(R3.slice(0, 3)));
  await ctx.close();
}
{
  const { ctx, page, ev, errs, ready } = await open(false, 1280);
  ok('1QB page loaded', ready, errs.join(' | '));
  checkFormat('oneQb', await rows(ev), DATA.oneQb, DATA.audit.oneQbRaw);
  await inject(ev, false, FT, FR);
  checkFormat('oneQb made-up', await rows(ev), FT, FR);
  await ctx.close();
}
{
  const { ctx, page, ev, errs, ready } = await open(true, 390);
  ok('390 px page loaded', ready, errs.join(' | '));
  await inject(ev, true, FT, FR);
  await rows(ev);
  const ov = await ev(`(() => { const g = document.getElementById('pickOddsGrid'); const d = g.closest('details'); if (d) d.open = true; const rs = [...g.children].map(c => c.scrollWidth - c.clientWidth); return [g.scrollWidth, g.clientWidth, Math.max(...rs)]; })()`);
  ok('F. 390 px: the grid and each row fit (the pooled label wraps)', ov[0] <= ov[1] + 1 && ov[2] <= 1, JSON.stringify(ov));
  await ctx.close();
}
await browser.close(); srv.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
