// The Prospects page's 2028 watch list and look-back (Dec 21, owner; Fable reviews 10e-10f). Headless Chromium on the
// repo's data/prospects-2028.json, no network:
//   A. the section shows, with exactly the file's board rows (WR / RB / TE, watch and maybe only), each row's odds as
//      the file has them, rounded, and no QB anywhere in the list
//   B. the notes carry every filed line: draft-round chance not a hit chance, the tested rates from the file, the 2027
//      column, the receiver caveat, "too early to tell", QB after the April forward test, the tier lines, the data date
//   C. no position totals anywhere in the section (class strength failed its test)
//   D. the position filter shows only that position, and All brings every row back
//   E. the look-back lists every year in the file, opens on the latest year with results, shows that year's 12 rows
//      and its "x of the top 12" line, labels replayed years as replayed, and the pending forward year says results
//      come later
//   F. injected: a player name with <img onerror> and quotes renders as text; a file that fails to load (404) and a file
//      missing its tested rates keep the section hidden with no page error
//   G. at 390 px the section doesn't scroll sideways, the view and position buttons are 44 px targets, and the phone
//      subline under each name carries school and year (Gemini, Dec 21)
//   H. (Gemini, Dec 21) a player with a 2027 chance of exactly 0 (a sophomore) shows a dash, not "<1%"; the look-back
//      tally says early leavers and returners don't count; the new look's Tier track records tab hides the section;
//      an empty look-back throws nothing
// Negative control: today's prospects.html (origin/main) has no #w28, so A fails and the run stops (Dec 21: exit 1).
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [TW_CSS=<sheet>] node tests/site/check_watch_2028.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8799), OFFLINE = process.env.OFFLINE === '1';
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const DATA = JSON.parse(fs.readFileSync(path.join(ROOT, 'data', 'prospects-2028.json'), 'utf8'));
let override = null;   // a replacement body for data/prospects-2028.json ('404' for a missing file)
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/prospects.html' : u);
  if (u === '/data/prospects-2028.json' && override !== null) {
    if (override === '404') { r.writeHead(404); r.end(); return; }
    r.writeHead(200, { 'content-type': 'application/json' }); r.end(override); return;
  }
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' });
  r.end(fs.readFileSync(f));
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 400) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const pct = p => (p === 0 ? '–' : p < 0.005 ? '<1%' : Math.round(p * 100) + '%');   // exactly 0 = not eligible

async function open(width) {
  const ctx = await browser.newContext({ viewport: { width, height: 1000 } });
  const page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  // as check_chart.mjs: the Tailwind CDN live in Actions; offline, a stub and the local sheet (TW_CSS) added after load
  await page.route(/^https?:\/\/(?!localhost)/, route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFFLINE ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    return route.fulfill({ status: 404, body: '' });
  });
  await page.goto(`http://localhost:${PORT}/prospects.html`);
  if (OFFLINE && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  for (let i = 0; i < 50; i++) { if (await page.evaluate(() => !!document.getElementById('w28') && !document.getElementById('w28').hidden)) break; await sleep(200); }
  return { ctx, page, errs };
}
const listRows = page => page.$$eval('#w28Rows tr', trs => trs.map(t => [...t.querySelectorAll('td')].map(td => td.textContent.trim())));

{
  const { ctx, page, errs } = await open(1280);
  const shown = await page.evaluate(() => !!document.getElementById('w28') && !document.getElementById('w28').hidden);
  ok('A. the 2028 section shows', shown, errs.join('|'));
  const rows = await listRows(page);
  ok(`A. one row per board entry (${DATA.board.length})`, rows.length === DATA.board.length, rows.length);
  ok('A. the file has only WR / RB / TE in the watch and maybe tiers', DATA.board.every(b => ['WR', 'RB', 'TE'].includes(b.pos) && ['watch', 'maybe'].includes(b.tier)));
  ok('A. each row shows its name, position and the file\'s odds', DATA.board.every((b, i) => rows[i] && rows[i][0].startsWith(b.n) && rows[i][1] === b.pos
    && rows[i][5] === pct(b.p28) && rows[i][6] === pct(b.p27)), JSON.stringify(rows.slice(0, 2)));
  ok('A. no QB in the list', rows.every(r => r[1] !== 'QB'));
  const notes = await page.$eval('#w28Notes', e => e.textContent);
  const sub = await page.$eval('#w28Sub', e => e.textContent);
  const t = DATA.tested;
  for (const [m, re] of [['draft-round chance, not a hit chance', /draft-round chance, not a hit chance and not a talent ranking/],
    ['the tested rates from the file', new RegExp(`${t.top.went} of ${t.top.n} went in Rounds 1.3 \\(it predicted ${Math.round(t.top.predicted * 100)}%\\).*${t.mid.went} of ${t.mid.n} did \\(it predicted ${Math.round(t.mid.predicted * 100)}%\\)`)],
    ['the 2027 column', /Drafted in 2027 is his chance of leaving a year early/], ['the receiver caveat', /under-counted early-round receivers in each of the last five drafts/],
    ['too early to tell', /Class strength: too early to tell/], ['QB after the April forward test', /Quarterbacks come after the April 2027 forward test/],
    ['the tier lines', /Watch 25%\+, Maybe 10%.25%/]]) ok(`B. notes: ${m}`, re.test(notes), notes.slice(0, 300));
  const d0 = new Date(DATA.data_through + 'T12:00:00Z').toLocaleDateString('en-US', { month: 'short', day: 'numeric', year: 'numeric' });
  ok('B. the data date', sub.includes(`games through ${d0}`), sub);
  const all = await page.$eval('#w28', e => e.textContent);
  ok('C. no position totals in the section', !/expected (Round|picks)|total/i.test(all.replace(/Class totals didn.t track/, '')), all.slice(0, 200));
  for (const p of ['WR', 'RB', 'TE']) {
    await page.click(`.w28-pos[data-p="${p}"]`);
    const r = await listRows(page);
    const want = DATA.board.filter(b => b.pos === p).length;
    ok(`D. filter ${p}: ${want} rows, all ${p}`, (want === 0 ? r.length === 1 : r.length === want && r.every(x => x[1] === p)), JSON.stringify(r.slice(0, 2)));
  }
  await page.click('.w28-pos[data-p=""]');
  ok('D. All brings every row back', (await listRows(page)).length === DATA.board.length);
  await page.click('.w28-view[data-v="back"]');
  const opts = await page.$$eval('#w28Yr option', o => o.map(x => x.value));
  ok('E. the look-back lists every year in the file', opts.length === DATA.lookback.length && DATA.lookback.every(y => opts.includes(String(y.draft))), opts.join(','));
  const firstDone = DATA.lookback.find(y => y.top12_r13 != null);
  ok('E. it opens on the latest year with results', (await page.$eval('#w28Yr', s => s.value)) === String(firstDone.draft));
  const bn = await page.$eval('#w28BackNote', e => e.textContent);
  const br = await page.$$eval('#w28BackRows tr', t => t.length);
  ok(`E. ${firstDone.draft}: its ${firstDone.rows.length} rows and "${firstDone.top12_r13} of the model's top 12"`, br === firstDone.rows.length && bn.includes(`${firstDone.top12_r13} of the model's top 12 went in Rounds 1`), bn);
  const rep = DATA.lookback.find(y => String(y.label).startsWith('replayed'));
  await page.selectOption('#w28Yr', String(rep.draft));
  ok('E. a replayed year says it is replayed', /replayed/.test(await page.$eval('#w28BackNote', e => e.textContent)));
  const pend = DATA.lookback.find(y => y.top12_r13 == null);
  if (pend) {
    await page.selectOption('#w28Yr', String(pend.draft));
    ok('E. the pending forward year says results come later', /Results come after that draft/.test(await page.$eval('#w28BackNote', e => e.textContent)));
  } else ok('E. the file has a pending forward year', false);
  const soph = DATA.board.findIndex(b => b.p27 === 0);
  await page.click('.w28-view[data-v="list"]');
  const r2 = await listRows(page);
  ok('H. a sophomore (2027 chance exactly 0) shows a dash', soph >= 0 && r2[soph][6] === '–', soph >= 0 ? r2[soph][6] : 'no p27 0 in file');
  await page.click('.w28-view[data-v="back"]');
  await page.selectOption('#w28Yr', String(firstDone.draft));
  ok('H. the tally says early leavers and returners don\'t count', /left a year early or returned to school doesn.t count/.test(await page.$eval('#w28BackNote', e => e.textContent)));
  await page.evaluate(() => { const m = document.querySelector('main'); document.documentElement.classList.add('nl'); m.setAttribute('data-prsub', 'tiers'); });
  ok('H. new look, Tier track records tab: the section is hidden', await page.$eval('#w28', e => getComputedStyle(e).display === 'none'));
  await page.evaluate(() => { document.documentElement.classList.remove('nl'); document.querySelector('main').removeAttribute('data-prsub'); });
  ok('page errors: none', !errs.length, errs.join('|'));
  await ctx.close();
}
{
  override = JSON.stringify(Object.assign({}, DATA, { lookback: [] }));
  const { ctx, page, errs } = await open(1280);
  await sleep(400);
  ok('H. an empty look-back: no page error', !errs.length, errs.join('|'));
  await ctx.close();
  override = null;
}
{
  const bad = JSON.parse(JSON.stringify(DATA));
  bad.board[0].n = '<img src=x onerror="window.__xss=1">"quoted"';
  override = JSON.stringify(bad);
  const { ctx, page, errs } = await open(1280);
  const first = await page.$eval('#w28Rows tr td', td => td.textContent);
  ok('F. a name with markup renders as text', first.startsWith('<img src=x') && !(await page.evaluate(() => window.__xss)), first);
  await ctx.close();
  for (const [lab, body] of [['a 404', '404'], ['no tested rates', JSON.stringify(Object.assign({}, DATA, { tested: undefined }))]]) {
    override = body;
    const o = await open(1280);
    await sleep(600);
    const hid = await o.page.evaluate(() => document.getElementById('w28').hidden);
    ok(`F. ${lab}: the section stays hidden, no page error`, hid && !o.errs.length, o.errs.join('|'));
    await o.ctx.close();
  }
  override = null;
}
{
  const { ctx, page } = await open(390);
  const ov = await page.evaluate(() => { const s = document.getElementById('w28'); return [s.scrollWidth, s.clientWidth, document.documentElement.scrollWidth, window.innerWidth]; });
  ok('G. 390 px: the section doesn\'t scroll sideways', ov[0] <= ov[1] + 1, JSON.stringify(ov));
  await page.evaluate(() => document.documentElement.classList.add('nl'));
  const h = await page.$$eval('.w28-view, .w28-pos', bs => bs.map(b => b.getBoundingClientRect().height));
  ok('G. 390 px: view and position buttons are 44 px targets (new look)', h.every(x => x >= 43.5), h.join(','));
  const sub1 = await page.$eval('#w28Rows tr td div', d => d.textContent);
  const b0 = DATA.board[0];
  ok('G. 390 px: the subline carries school and year', sub1.includes(b0.team) && (!b0.cls || /\d(st|nd|rd|th) yr/.test(sub1)), sub1);
  await ctx.close();
}
await browser.close(); srv.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
