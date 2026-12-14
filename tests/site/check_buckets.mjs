// Profile Buckets with only the new models (Dec 14, the owner: "yes. remove the legacy tab. everything should just be our new
// models"). Headless Chromium on the repo's own files, no network, at 1280 and 390:
//   1. no "legacy" / "bucket" words on any Profile Buckets view (text, titles, placeholders; "Profile Buckets", the tab's
//      name, is fine), in New look (Models / Classes / Compare) and Classic; no undefined / NaN; no page errors
//   2. the legacy drawer, bucket matrix and bucket popup are gone, and a saved "legacy" sub-tab opens Models
//   3. the header search finds a settled hit, a rookie and the upcoming class from the model files, with tier and status
//   4. a player's own card: his model tier, his seasons at the model's marks (the file's sc6), model odds and comps
//   5. Compare ranks two model players on Prospect Model odds, with no bucket rows
//   6. no legacy bucket name (the 48 Hit Rates sheet buckets) in any page, script or data file the site serves
// Negative control: run it on a checkout from before the removal (git show 4ea5cf1) and it fails.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] node tests/site/check_buckets.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8799);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]); const f = path.join(ROOT, u);
  if (!fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': u.endsWith('.html') ? 'text/html' : u.endsWith('.js') ? 'text/javascript' : u.endsWith('.css') ? 'text/css' : 'application/json' }); r.end(fs.readFileSync(f)); }).listen(PORT);
const br = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0; const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 300) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const files = Object.fromEntries(['wr', 'rb', 'te', 'qb'].map(p => [p, JSON.parse(fs.readFileSync(path.join(ROOT, `data/predraft-${p}.json`)))]));
// 6. the 48 legacy bucket names (the old RAW_BUCKETS list), nowhere in what the site serves
const LEGACY = ["Clogger Alpha Hog", "Clogger Alpha Runt", "Clogger Bellcow", "Clogger Beta Hog", "Clogger Beta Runt", "Clogger Committee", "Clogger Freak", "Clogger Gifted", "Clogger Konami", "Clogger Pocket", "Clogger Scramble", "Clogger Workhorse", "Cornerstone Alpha Hog", "Cornerstone Bellcow", "Cornerstone Konami", "Depth Alpha Hog", "Depth Alpha Runt", "Depth Beta Hog", "Depth Beta Runt", "Depth Committee", "Depth Freak", "Depth Gifted", "Depth Konami", "Depth Pocket", "Depth Scramble", "Depth Workhorse", "Elite Alpha Hog", "Elite Bellcow", "Elite Beta Hog", "Elite Beta Runt", "Elite Freak", "Elite Gifted", "Elite Konami", "Elite Pocket", "Elite Scramble", "Elite Workhorse", "Upside Alpha Hog", "Upside Alpha Runt", "Upside Bellcow", "Upside Beta Hog", "Upside Beta Runt", "Upside Committee", "Upside Freak", "Upside Gifted", "Upside Konami", "Upside Pocket", "Upside Scramble", "Upside Workhorse"];
{
  const walk = d => fs.readdirSync(path.join(ROOT, d), { withFileTypes: true }).flatMap(e => e.isDirectory() ? (d === '' && !['data'].includes(e.name) ? [] : walk(path.join(d, e.name))) : [path.join(d, e.name)]);
  const served = walk('').filter(f => /\.(html|js|json|css)$/.test(f) && !f.startsWith('data/snapshots') && !f.startsWith('data/archive'));
  const found = [];
  for (const f of served) { const t = fs.readFileSync(path.join(ROOT, f), 'utf8'); for (const n of LEGACY) if (t.includes(n)) { found.push(`${f}: ${n}`); break; } }
  ok(`no legacy bucket name in the ${served.length} pages, scripts and data files the site serves`, served.length > 20 && !found.length, found.slice(0, 6).join(' | '));
}
for (const W of [1280, 390]) {
  const pg = await br.newPage({ viewport: { width: W, height: 900 } }); const errs = []; pg.on('pageerror', e => errs.push(e.message.slice(0, 200)));
  await pg.route(/^https?:\/\/(?!localhost)/, rt => /cdn\.tailwindcss/.test(rt.request().url()) ? rt.fulfill({ body: 'window.tailwind={};', contentType: 'text/javascript' }) : rt.fulfill({ body: '' }));
  await pg.addInitScript(() => { try { localStorage.setItem('dtc_bksub', 'legacy'); } catch (e) {} });
  await pg.goto(`http://localhost:${PORT}/bucket-explorer.html`); await sleep(2500);
  const words = () => pg.evaluate(() => { const t = document.body.innerText + ' ' + [...document.querySelectorAll('[title],[placeholder],[aria-label]')].map(e => [e.title, e.placeholder, e.getAttribute('aria-label')].join(' ')).join(' ');
    return { hits: (t.match(/[^\n]{0,40}\b(legacy|buckets?)\b[^\n]{0,40}/gi) || []).filter(x => !/Profile Buckets/.test(x)), bad: (document.body.innerText.match(/[^\n]{0,30}\b(undefined|NaN)\b[^\n]{0,30}/g) || []) }; });
  const sub0 = await pg.evaluate(() => document.querySelector('main').dataset.bksub || null);
  ok(`${W}: a saved "legacy" sub-tab opens Models (${sub0})`, sub0 === 'models');
  let w = await words();
  ok(`${W}: no "legacy" / "bucket" anywhere on the page (text, titles, placeholders)`, !w.hits.length, w.hits.join(' | '));
  ok(`${W}: no undefined / NaN on the page`, !w.bad.length, w.bad.join(' | '));
  ok(`${W}: the legacy drawer, matrix and bucket popup are gone`, await pg.evaluate(() => !document.querySelector('#legacyMatrixDetails, #matrixSection, #bucketModal, #modalLegacy, #mxOut')));
  // search: a settled hit, a rookie, a prospect
  const search = async q => { await pg.fill('#globalSearch', q); await sleep(400); return pg.evaluate(() => [...document.querySelectorAll('#searchDropdown [data-search-pid]')].map(b => b.innerText.replace(/\s+/g, ' ').trim())); };
  const wrRows = files.wr.rows.map(a => Object.fromEntries(files.wr.fields.map((f, i) => [f, a[i]])));
  const hitWr = wrRows.find(r => r.up === 1 && r.yr === 2020 && r.tier), rook = wrRows.find(r => r.yr === 2026 && r.tier), pros = wrRows.find(r => r.st === 'proj' && r.tier);
  for (const [lab, r, want, tier] of [['a settled hit', hitWr, /\bHit\b/, true], ['a rookie', rook, /Yr 1$/, false], ['the upcoming class', pros, new RegExp(`${pros.yr} class$`), true]]) {
    const res = await search(r.n), row = res.find(x => x.includes(r.n) && x.includes(`(${r.yr})`));
    ok(`${W}: search finds ${lab} (${r.n} ${r.yr}) with ${tier ? 'his tier and ' : 'his Year 2-3 odds and '}status`, row && (tier ? row.includes(r.tier) : /% to hit/.test(row)) && want.test(row), JSON.stringify(res.slice(0, 3)));
  }
  // his own card (standalone page): tier badge, seasons at the model's marks, model odds, comps
  await search(hitWr.n); await pg.evaluate(() => document.querySelector('#searchDropdown [data-search-pid]').click()); await sleep(1200);
  const card = await pg.evaluate(() => ({ open: document.getElementById('outcomeModal').classList.contains('modal-open'), tier: document.getElementById('modalTierBadge').textContent,
    seasons: document.getElementById('modalPlayerSeasons').innerText.replace(/\s+/g, ' '), model: document.getElementById('modalModel').innerText.replace(/\s+/g, ' ').slice(0, 200), comps: document.getElementById('modalStatComps').innerText.length }));
  const sc = hitWr.sc6, mk = [10, 12, 14, 16, 18, 20];
  ok(`${W}: ${hitWr.n}'s card: "${hitWr.tier} tier", seasons at 12 / 14 / 16 from the file (${sc[1]} / ${sc[2]} / ${sc[3]}), model odds and comps drawn`,
    card.open && card.tier === `${hitWr.tier} tier` && card.seasons.includes(`12+ PPG: ${sc[1]}`) && card.seasons.includes(`14+ PPG: ${sc[2]}`) && card.seasons.includes(`16+ PPG: ${sc[3]}`) && /Model odds/i.test(card.model) && card.comps > 20, JSON.stringify(card));
  w = await words(); ok(`${W}: the open card has no "legacy" / "bucket" either`, !w.hits.length, w.hits.join(' | '));
  await pg.keyboard.press('Escape'); await sleep(300);
  // Compare two players by their datalist labels (New look: on its own sub-tab)
  await pg.evaluate(() => document.querySelector('#bkNlTabs [data-bksub="compare"]')?.click()); await sleep(300);
  const lab = r => `${r.n} (WR ${r.yr})`;
  for (const [id, r] of [['cmpA', hitWr], ['cmpB', rook]]) { await pg.fill('#' + id, lab(r)); await pg.dispatchEvent('#' + id, 'change'); }
  await sleep(2500);
  const cmp = await pg.evaluate(() => document.getElementById('cmpOut').innerText.replace(/\s+/g, ' '));
  ok(`${W}: Compare ranks ${hitWr.n} and ${rook.n} on Prospect Model odds, with no bucket rows`, /Prospect Model odds/.test(cmp) && cmp.includes(hitWr.n) && cmp.includes(rook.n) && !/bucket/i.test(cmp), cmp.slice(0, 300));
  // New look (on by default): three sub-tabs
  const nl = await pg.evaluate(() => ({ tabs: [...document.querySelectorAll('#bkNlTabs [data-bksub]')].map(b => b.textContent), sub: document.querySelector('main').dataset.bksub }));
  ok(`${W}: New look sub-tabs are Models / Classes / Compare`, nl.tabs.join('|') === 'Models|Classes|Compare', JSON.stringify(nl));
  for (const k of ['models', 'classes', 'compare']) { await pg.evaluate(k => document.querySelector(`#bkNlTabs [data-bksub="${k}"]`).click(), k); await sleep(500);
    w = await words(); ok(`${W}: New look ${k}: no "legacy" / "bucket"`, !w.hits.length, w.hits.join(' | ')); }
  // Classic look: no sub-tabs, every section shown, still no legacy words
  await pg.evaluate(() => document.documentElement.classList.remove('nl')); await sleep(800);
  const cl = await pg.evaluate(() => ({ tabs: !!document.getElementById('bkNlTabs'), sub: document.querySelector('main').dataset.bksub || null, cmp: document.getElementById('cmpSection').getBoundingClientRect().height }));
  w = await words(); ok(`${W}: Classic look: no sub-tabs, Compare shown, no "legacy" / "bucket"`, !cl.tabs && !cl.sub && cl.cmp > 0 && !w.hits.length, JSON.stringify(cl) + ' ' + w.hits.join(' | '));
  ok(`${W}: no page errors`, !errs.length, errs.join(' | '));
  await pg.close();
}
console.log(`\n## Profile Buckets without the legacy buckets: ${pass} of ${pass + fail} passed`);
await br.close(); srv.close(); process.exit(fail ? 1 : 0);
