// Profile Buckets with only the new models (Dec 14, the owner: "yes. remove the legacy tab. everything should just be our new
// models"). Headless Chromium on the repo's own files, no network, at 1280 and 390:
//   1. no "legacy" / "bucket" words on any Profile Buckets view (text, titles, placeholders; "Profile Buckets", the tab's
//      name, is fine), in New look (Models / Classes / Compare) and Classic; no undefined / NaN; no page errors
//   2. the legacy drawer, bucket matrix and bucket popup are gone, and a saved "legacy" sub-tab opens Models
//   3. the header search finds a settled hit, a rookie and the upcoming class from the model files, with tier and status
//   4. a player's own card: his model tier, his seasons at the model's marks (the file's sc6), model odds and comps
//   5. Compare ranks two model players on Prospect Model odds, with no bucket rows
//   6. no legacy bucket name (the 48 Hit Rates sheet buckets) in any page, script or data file the site serves
//   7-13 (Dec 14, Gemini's Profile Buckets audit, checked on the page's own code; the page's internals through a test hook):
//   7. a TE with a 12+ season (his headline mark) reads Hit, not Bust (the TE's 17+ flag decided it)
//   8. a player from a class without 3 finished seasons never reads Bust / Miss: Year 3 / Pending / "so far"
//   9. (the same-tier hits and misses in Compare came out Dec 31)
//  10. Year 2-3 odds: the card and Compare show the live number the search shows (Matthew Golden 99%, not his rookie-end
//      7%), the 2024 class's Year 3 odds are found, and Compare's starter row names each position's own mark
//  11. three equal sub-tab columns; 12. the board's nickname list = the hub's
//  13. after the draft (tests/site/fixtures/postdraft/): the drafted class reads Drafted, every drafted row keeps its tier
//      and odds, "Hollywood Smothers" (the draft's spelling) keys to Daylan Smothers, no NaN, no page errors
//  14. (Dec 14, before Gemini's confirmation pass) Compare's ranked summary names the starter odds it ranks on (TE 10+,
//      QB 16+; it said "12+ ... one bar for every position"), the same with a veteran in the comparison, and with
//      data/rookie-y2.json missing (404) no empty brackets, NaN, undefined or page errors
//  15. (Dec 14, Gemini's confirmation pass PB-C1 to PB-C4) a live Year 2-3 player with 0 games this season reads "0
//      games" (never his rookie games beside a live number), a settled one "Hit N+ in Year 2"; Compare's career row keeps
//      "so far" for unfinished players; a Year 3 QB never ranks on pre-draft odds (a Year 1-2 player with no Year 2-3 odds
//      still does); QB near = a 16+ season in his career counts; the odds note and QB lines name what they are;
//      (PB-F1 to PB-F3) Year 3 QBs are veterans in Compare, a QB who sat as a rookie ranks on a number labeled live, and
//      live text has one level of brackets, the TE / QB unit, and the year from his class
//  16. (Dec 14, the owner) the QB tier popup's Type and Rush-yd share right after the pick (they had been off the right
//      edge in the hub), each row the file's type and share; WR / TE popups have neither
//  17. (J27) once the file marks a class's third season finished: results on the card, in the search and in Compare, no odds from his rookie year
//  18. (Jan 1 2027) the tier cards: every number on them from the files again, what opens what, the draft years, sizes, a
//      missing file
// Negative control: run it on a checkout from before the removal (git show 4ea5cf1) and it fails; 7-13 fail on 9674ead;
// 14 fails on 80a5551; 15 fails on b09f236; 16 fails on 4d7474e.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] node tests/site/check_buckets.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { finishY2, drafted } from './moments.mjs'; import mf, { at } from './facts.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8799);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_BE = '    function renderWRMClass() {';   // the page's script runs inside a closure: the test reaches it through this hook
const FX = path.join(ROOT, 'tests/site/fixtures/postdraft'), MODE = { post: false, drop: [], json: {} };   // drop: paths answered 404; json: { path: its JSON => another }
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]);
  const fx = MODE.post && /^\/(data\/predraft-(wr|rb|te|qb|b2s)\.json|draft_latest\.json)$/.test(u) ? path.join(FX, path.basename(u)) : null, f = fx || path.join(ROOT, u);
  if (MODE.drop.includes(u) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (MODE.json[u]) b = Buffer.from(JSON.stringify(MODE.json[u](JSON.parse(b.toString('utf8'))))); if (u === '/bucket-explorer.html') b = b.toString('utf8').replace(HOOK_BE, `    window.__ev = s => eval(s);\n${HOOK_BE}`);
  r.writeHead(200, { 'content-type': u.endsWith('.html') ? 'text/html' : u.endsWith('.js') ? 'text/javascript' : u.endsWith('.css') ? 'text/css' : 'application/json' }); r.end(b); }).listen(PORT);
const br = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0; const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 300) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const TWO = mf.set('prospect') === 'two', Y2FILE = at('rookie');   // the set in use and its files (model-facts.js)
const files = Object.fromEntries(['wr', 'rb', 'te', 'qb'].map(p => [p, JSON.parse(fs.readFileSync(path.join(ROOT, at('prospect', p))))]));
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
// ================================================================ 7-13: Gemini's Profile Buckets audit (Dec 14)
async function openBe(width) {
  const pg = await br.newPage({ viewport: { width, height: 900 } }), errs = []; pg.on('pageerror', e => errs.push(e.message.slice(0, 200)));
  await pg.route(/^https?:\/\/(?!localhost)/, rt => /cdn\.tailwindcss/.test(rt.request().url()) ? rt.fulfill({ body: 'window.tailwind={};', contentType: 'text/javascript' }) : rt.fulfill({ body: '' }));
  await pg.goto(`http://localhost:${PORT}/bucket-explorer.html`);
  const ev = x => pg.evaluate(s => window.__ev(s), x), J = async x => JSON.parse(await ev(`JSON.stringify(${x})`));
  for (let i = 0; i < 60; i++) { try { if (await ev(`['WR','RB','TE','QB'].every(p => wrmS(p).data) && ALL_PLAYERS.length > 1000`)) break; } catch (e) { /* */ } await sleep(500); }
  await ev(`y2Load()`); await sleep(600);
  return { pg, errs, ev, J };
}
{
  const { pg, errs, ev, J } = await openBe(1280);
  // 7. TEs
  // (2.0: a hit is his best two seasons of Years 1-3 averaging 12+, so the same is asked of that)
  const te = await J(`(() => { const T = ALL_PLAYERS.filter(p => p.pos === 'TE' && p.row && p.row.rated);
    const w12 = T.filter(p => ${TWO ? 'p.row.b2s >= 12' : 'wrmCounts(p.row)[1] >= 1'}), no17 = ${TWO ? '(p => T.filter(p))(p => ((p.row.sc6 || [])[wrmCfg(p.pos).marks.indexOf(12)] || 0) >= 1 && p.row.b2s != null && p.row.b2s < 12)' : 'w12.filter(p => p.row.up === 0)'};
    const g = ALL_PLAYERS.find(p => p.name === 'Dallas Goedert' && p.row);
    return { w12: w12.length, no17: no17.length, no17Hit: no17.filter(p => p.status === 'hit').map(p => p.name), notHit: w12.filter(p => p.status !== 'hit').map(p => p.name), goedert: g && [g.status, statusMeta(g.status, g).label] }; })()`);
  ok(`7. every finished TE ${TWO ? 'whose best two averaged 12+' : 'with a 12+ season'} (${te.w12}) reads Hit (Dallas Goedert: ${te.goedert && te.goedert[1]})`, te.w12 > (TWO ? 10 : 30) && !te.notHit.length && te.goedert && te.goedert[0] === 'hit', te.notHit.slice(0, 5).join(', '));
  if (TWO) ok(`7. and the ${te.no17} with a 12+ season whose best two didn't average it don't`, te.no17 >= 5 && !te.no17Hit.length, te.no17Hit.join(', '));
  else ok(`7. negative control: ${te.no17} of them never had a 17+ season (the flag the card used to read)`, te.no17 >= 10);
  // 8. unfinished classes
  const un = await J(`(() => { const out = { n: 0, bad: [] }; ['WR','RB','TE','QB'].forEach(pos => wrmS(pos).rows.filter(r => !r.rated && r.played && r.st !== 'proj').forEach(r => { out.n++;
      const p = ALL_PLAYERS.find(x => x.row === r), o = wrmOutcome(r)[0];
      if ((p && p.status === 'bust') || o === 'Miss') out.bad.push(r.n + ' ' + r.yr + ' ' + (p && p.status) + ' ' + o); }));
    const mhj = ALL_PLAYERS.find(p => p.name === 'Marvin Harrison Jr.' && p.row); out.mhj = mhj && [statusMeta(mhj.status, mhj).label, wrmOutcome(mhj.row)[0]]; return out; })()`);
  ok(`8. no player from a class without 3 finished seasons (${un.n}) reads Bust or Miss (Marvin Harrison Jr.: ${un.mhj && un.mhj.join(' / ')})`, un.n > 50 && !un.bad.length, un.bad.slice(0, 4).join(' | '));
  // 10. Year 2-3
  const y2 = await J(`(() => { const one = n => { const p = ALL_PLAYERS.find(x => x.name === n && x.row); const y = p && y2Find(p); return p ? { yr: p.year, y: y ? { now: Math.round(y.now), s2: y.s2 != null ? Math.round(y.s2) : null, live: !!y.s2on } : null, meta: liveMeta(p) } : null; };
    return { golden: one('Matthew Golden'), nabers: one('Malik Nabers') }; })()`);
  ok(`10. Matthew Golden's Year 2–3 odds read his live ${y2.golden && y2.golden.y && y2.golden.y.s2}% everywhere (card and Compare read y.now)`, y2.golden && y2.golden.y && y2.golden.y.live && y2.golden.y.now === y2.golden.y.s2 && y2.golden.y.s2 > 50, JSON.stringify(y2.golden));
  // (Dec 23, J27) until the file marks their third season finished, the Tuesday after Week 18; from then on his result (17 below has both, whatever the date)
  const Y2D = JSON.parse(fs.readFileSync(path.join(ROOT, Y2FILE))), over24 = Y2D.last_done >= 2026;
  if (Y2D.season === 2026) ok(over24 ? `10. the 2024 class is done: Malik Nabers reads what he did (${y2.nabers && y2.nabers.meta && y2.nabers.meta.line})` : `10. the 2024 class's Year 3 odds are found (Malik Nabers ${y2.nabers && y2.nabers.y && y2.nabers.y.now}%)`, y2.nabers && y2.nabers.yr === 2024 && y2.nabers.y && (over24 ? !y2.nabers.y.live && !/%/.test((y2.nabers.meta || {}).line || '') : y2.nabers.y.live), JSON.stringify(y2.nabers));
  // the card line and Compare's starter row, drawn
  await pg.evaluate(() => window.__ev(`openPlayerModal(ALL_PLAYERS.find(x => x.name === 'Matthew Golden' && x.row).id)`)); await sleep(1500);
  const card = await pg.evaluate(() => document.getElementById('modalModel').innerText.replace(/\s+/g, ' '));
  ok(`10. his card says ${y2.golden && y2.golden.y && y2.golden.y.s2}% and what it rests on`, new RegExp(`Year 2–3 odds: ${y2.golden && y2.golden.y && y2.golden.y.s2}%`).test(card) && /Year 2: .*games|Hit \d+\+ in Year 2 \(/.test(card), card.slice(0, 300));
  await pg.keyboard.press('Escape'); await sleep(300);
  await pg.evaluate(() => document.querySelector('#bkNlTabs [data-bksub="compare"]')?.click()); await sleep(300);
  const tr = await J(`(() => { const t = ALL_PLAYERS.find(x => x.pos === 'TE' && x.row && x.year === Y2C.data.season - 1 && y2Find(x) && y2Find(x).now12 != null), q = ALL_PLAYERS.find(x => x.pos === 'QB' && x.row && x.year === Y2C.data.season - 1 && y2Find(x) && y2Find(x).now12 != null);
    return { te: t && t.name + ' (TE ' + t.year + ')', qb: q && q.name + ' (QB ' + q.year + ')' }; })()`);
  for (const [id, lab] of [['cmpA', tr.te], ['cmpB', tr.qb]]) { await pg.fill('#' + id, lab); await pg.dispatchEvent('#' + id, 'change'); }
  await sleep(2500);
  const cmp = await pg.evaluate(() => { const t = document.getElementById('cmpOut').innerText.replace(/\s+/g, ' '); const i = t.search(/Starter season in Year 2 or 3|Starter odds \(/); return { row: i >= 0 ? t.slice(i, i + 160) : null, two: /Hit odds/.test(t), head: /TE 12\+ · QB 20\+/.test(t), stale: /12\+ in Year 2 or 3|WR \/ TE from draft pick/.test(t) }; });
  ok(`10. Compare's starter row names each position's own mark (TE 10+, QB 16+) and the headline lists QB 20+: ${cmp.row}`, cmp.row && /10\+/.test(cmp.row) && /16\+/.test(cmp.row) && (TWO ? cmp.two : cmp.head) && !cmp.stale, JSON.stringify(cmp));
  // 14. the ranked summary above the strip: what it ranks on, in words and in each row's tag title
  const rsum = () => pg.evaluate(() => { const o = document.getElementById('cmpOut'), t = o.innerText.replace(/\s+/g, ' ');
    const k = Math.max(t.indexOf('Ranked by'), t.indexOf('Rookies / second-years'));
    return { t: k >= 0 ? t.slice(k, k + 240) : null, old: /odds at 12\+|one bar for every position/.test(t), bad: /\(\s*\)|\bNaN\b|\bundefined\b/.test(t),
      titles: [...o.querySelectorAll('span[title]')].map(e => e.title).filter(x => /PPG in Year 2 or 3/.test(x)) }; });
  const r14 = await rsum();
  ok(`14. Compare ranks a TE and a QB on their own starter odds and says so: ${r14.t}`, r14.t && /starter odds/.test(r14.t) && /TE 10\+/.test(r14.t) && /QB 16\+/.test(r14.t) && !r14.old && !r14.bad
    && r14.titles.some(x => /^10\+ PPG/.test(x)) && r14.titles.some(x => /^16\+ PPG/.test(x)) && r14.titles.every(x => /end of his rookie year/.test(x)), JSON.stringify(r14));
  const vet = await J(`(() => { const v = ALL_PLAYERS.find(x => x.name === 'Justin Jefferson' && x.row); return v && v.name + ' (' + v.pos + ' ' + v.year + ')'; })()`);
  await pg.fill('#cmpB', vet); await pg.dispatchEvent('#cmpB', 'change'); await sleep(2500);
  const r14b = await rsum();
  ok(`14. with a veteran (${vet}) the rookie list's heading names the starter odds: ${r14b.t}`, r14b.t && (TWO ? /Rookies \/ second-years: starter odds \(WR \/ RB 12\+ · TE 10\+ · QB 16\+\)/ : /Rookies \/ second-years: Year 2–3 starter odds \(WR \/ RB 12\+ · TE 10\+ · QB 16\+\)/).test(r14b.t) && !r14b.old && !r14b.bad, JSON.stringify(r14b));
  // 15. Gemini's confirmation pass (players picked from today's files by rule, not by name)
  const c15 = await J(`(() => { const L = ALL_PLAYERS.map(p => ({ p, y: p.row ? y2Find(p) : null })).filter(x => x.y && x.y.s2on);
      const zero = L.filter(x => !x.y.s2_g), set = L.filter(x => x.y.s2_stage === 'settled');
      return { zero: zero.length, zeroBad: zero.filter(x => !/0 games/.test(y2Live(x.y))).map(x => x.p.name + ': ' + y2Live(x.y)),
        set: set.length, setBad: set.filter(x => !/^Hit \\d+\\+ in Year 2/.test(y2Live(x.y))).map(x => x.p.name + ': ' + y2Live(x.y)),
        ...(z => ({ zid: z && z.p.id, zname: z && z.p.name }))(zero.find(x => x.p.row.tier && !x.y.thin) || zero[0]) }; })()`);
  ok(`15. every live Year 2-3 player with 0 games this season (${c15.zero}) reads "0 games"`, c15.zero >= 5 && !c15.zeroBad.length, c15.zeroBad.slice(0, 3).join(' | '));
  ok(`15. every settled Year 2-3 player (${c15.set}) reads "Hit N+ in Year 2"`, c15.set >= 1 && !c15.setBad.length, c15.setBad.slice(0, 3).join(' | '));
  await pg.evaluate(id => window.__ev(`openPlayerModal(${JSON.stringify(id)})`), c15.zid); await sleep(1500);
  const card15 = await pg.evaluate(() => document.getElementById('modalModel').innerText.replace(/\s+/g, ' '));
  ok(`15. ${c15.zname}'s card shows his 0 games this season, not his rookie games, beside his live odds`, /Year 2–3 odds:/.test(card15) && /0 games/.test(card15) && !/rookie games/.test(card15), card15.slice(0, 300));
  await pg.keyboard.press('Escape'); await sleep(300);
  await pg.evaluate(() => window.__ev('cmpLoadExtras()'));   // awaited here: J's JSON.stringify can't wait on a promise
  const r15 = await J(`(() => { const ex = CMP.extra, S = Y2C.data.season;
      const qb3 = ALL_PLAYERS.filter(p => p.pos === 'QB' && p.row && p.year === S - 2 && p.row.played);
      const pre3 = qb3.map(p => ({ n: p.name, o: rankOdds(cmpPlayerData(p, ex), ex) })).filter(x => x.o.pre).map(x => x.n);
      const young = ALL_PLAYERS.filter(p => p.row && p.year >= S - 1 && p.row.st !== 'proj').map(p => ({ n: p.name, o: rankOdds(cmpPlayerData(p, ex), ex) })).filter(x => x.o.pre);
      const R = wrmS('QB').rows.filter(r => r.rated && wrmCounts(r)[1] < 1 && wrmCounts(r)[0] >= 1);
      const nearBad = R.map(r => ALL_PLAYERS.find(p => p.row === r)).filter(p => p && p.status !== 'near').map(p => p.name);
      return { qb3: qb3.length, pre3, young: young.length, nearN: R.length, nearBad, oldRuleMiss: R.filter(r => r.safe !== 1).length }; })()`);
  ok(`15. no Year 3 QB (${r15.qb3}) ranks on his pre-draft odds in Compare`, r15.qb3 >= 3 && !r15.pre3.length, r15.pre3.join(', '));
  ok(`15. control: Year 1-2 players with no Year 2-3 odds yet still rank on the Prospect Model (${r15.young})`, r15.young >= (TWO ? 1 : 3));
  ok(`15. every finished QB with a 16+ season and no 20+ one (${r15.nearN}) reads near, ${r15.oldRuleMiss} of them only after Year 3`, r15.nearN >= 5 && !r15.nearBad.length && (TWO || r15.oldRuleMiss >= 3), r15.nearBad.join(', '));
  // (Dec 14, Gemini's follow-up PB-F1 to PB-F3)
  const f15 = await J(`(() => { const ex = CMP.extra, S = Y2C.data.season;
      const qb3 = ALL_PLAYERS.filter(p => p.pos === 'QB' && p.row && p.year === S - 2 && p.row.played).map(p => ({ n: p.name, o: rankOdds(cmpPlayerData(p, ex), ex) }));
      const side = ALL_PLAYERS.filter(p => ['WR', 'RB', 'TE'].includes(p.pos) && p.row && p.year < S - 1).map(p => cmpPlayerData(p, ex)).filter(d => d.early || d.sg).map(d => d.p.name);
      const sit = ALL_PLAYERS.filter(p => p.pos === 'QB' && p.row && p.year === S - 1).map(p => ({ p, y: y2Find(p) })).filter(x => x.y && x.y.now12 == null && x.y.s2on)
        .map(x => ({ n: x.p.name, o: rankOdds(cmpPlayerData(x.p, ex), ex) }));
      const L = ALL_PLAYERS.map(p => ({ p, y: p.row ? y2Find(p) : null })).filter(x => x.y && x.y.s2on);
      const txt = L.map(x => ({ n: x.p.name, yr: x.p.year, pos: x.p.pos, g: x.y.s2_g, st: x.y.s2_stage, t: y2Live(x.y) }));
      return { qb3: qb3.length, qb3Bad: qb3.filter(x => !(x.o.cohort === 'vet' && x.o.why === 'not modeled for QBs')).map(x => x.n + ': ' + x.o.cohort + ' ' + x.o.why),
        side, sit: sit.length, sitBad: sit.filter(x => !(/· live/.test(x.o.tag) && /, live$/.test(x.o.view))).map(x => x.n + ': ' + x.o.tag + ' / ' + x.o.view),
        nested: txt.filter(x => /\\([^()]*\\(/.test(x.t)).map(x => x.n + ': ' + x.t),
        unit: txt.filter(x => ['TE', 'QB'].includes(x.pos) && x.g && x.st !== 'settled' && !/(TEP|6-pt passing TDs)\\) in/.test(x.t)).map(x => x.n + ': ' + x.t),
        year: txt.filter(x => x.st !== 'settled' && !new RegExp('^Year ' + (S - x.yr >= 2 ? 3 : 2) + ':').test(x.t)).map(x => x.n + ': ' + x.t) }; })()`);
  ok(`15. every Year 3 QB (${f15.qb3}) is a veteran in Compare ("not modeled for QBs"), not "no rookie model"`, f15.qb3 >= 3 && !f15.qb3Bad.length, f15.qb3Bad.slice(0, 3).join(' | '));
  ok(`15. the Years 1-2 gate moves no WR / RB / TE: none from Year 3 on has the early-season data`, !f15.side.length, f15.side.slice(0, 5).join(', '));
  ok(`15. a QB who sat as a rookie (${f15.sit}) ranks on a number labeled live, not "0g" or "as of the end of his rookie year"`, f15.sit >= 1 && !f15.sitBad.length, f15.sitBad.slice(0, 3).join(' | '));
  ok('15. live Year 2-3 text: one level of brackets, the TE / QB unit on live PPG, and the year from his class', !f15.nested.length && !f15.unit.length && !f15.year.length, JSON.stringify({ nested: f15.nested.slice(0, 2), unit: f15.unit.slice(0, 2), year: f15.year.slice(0, 2) }));
  const un15 = await J(`(() => { const p = ALL_PLAYERS.find(x => ['WR', 'RB', 'TE'].includes(x.pos) && x.row && x.row.played && !x.row.rated && x.row.settled && x.row.st !== 'proj'); return p && p.name + ' (' + p.pos + ' ' + p.year + ')'; })()`);
  await pg.fill('#cmpA', un15); await pg.dispatchEvent('#cmpA', 'change'); await sleep(2500);
  const t15 = await pg.evaluate(() => document.getElementById('cmpOut').innerText.replace(/\s+/g, ' '));
  const row15 = (() => { const i = t15.indexOf('Seasons by PPG tier'), j = t15.indexOf('This season', i); return i >= 0 ? t15.slice(i, j > i ? j : i + 300) : ''; })();
  ok(`15. Compare's career row keeps "so far" for ${un15}: ${row15}`, /so far/.test(row15), row15);
  ok('15. the Year 2-3 odds note says the odds move in Years 2 and 3 (not "final once the season ends")', !/final once the season ends/.test(t15) && (TWO ? /move with this season's games/ : /each game of Years 2 and 3/).test(t15), t15.slice(0, 200));
  await pg.fill('#cmpB', tr.qb); await pg.dispatchEvent('#cmpB', 'change'); await sleep(2500);
  const q15 = await pg.evaluate(() => document.getElementById('cmpOut').innerText.replace(/\s+/g, ' '));
  ok(`15. a QB's rookie PPG and projection in Compare say 6-pt passing TDs (${tr.qb})`, (q15.match(/6-pt passing TDs/g) || []).length >= 2, q15.slice(q15.indexOf('rookie PPG') - 40, q15.indexOf('rookie PPG') + 80));
  // 16. (Dec 14, the owner: "the qbs have lost their column that says pocket, scramble, konami") the QB tier popup's Type and
  // Rush-yd share sit right after the pick, before the outcome and season counts. At the end of the row they were off the
  // right edge in the hub, where each name also carries its owner, Offer, value and + Calc. Every row's Type cell is the
  // file's `ty`, its share the file's `cs`; the other positions have no Type column. (No width test here: the test stubs
  // Tailwind, so layout isn't real: the order, and Type off the fit-to-window drop list (WRM_FIT_DROP), keep them in view.)
  const c16 = JSON.parse(await ev(`(async () => { const wait = ms => new Promise(r => setTimeout(r, ms)), out = {};
    for (const [pos, tier] of [['QB', 'Blue Chip'], ['QB', 'Upside'], ['WR', 'Cornerstone'], ['TE', 'Cornerstone']]) {
      WRC.mode = 'tier'; WRC.pos = pos; WRC.tier = tier; renderWRMClass(); await wait(200);
      const td = document.querySelector('#wrmClass td[data-trec="' + pos + '|' + tier + '"]'); if (!td) { out[pos + tier] = { missing: true }; continue; }
      td.closest('tr').click(); await wait(500);
      const tbl = [...document.querySelectorAll('#wrmModalBody table')].pop(), heads = tbl ? [...tbl.querySelectorAll('thead th')].map(th => th.textContent.replace(/[▼▲]/g, '').trim()) : [];
      const iT = heads.indexOf('Type'), iC = heads.indexOf('Rush-yd share'), iP = heads.findIndex(h => h.startsWith('Pick')), iO = heads.indexOf('Outcome');
      const S = wrmS(pos), bad = []; let n = 0;
      if (pos === 'QB' && tbl) tbl.querySelectorAll('tbody tr[data-wrm-row]').forEach(tr => { const r = S.rows[Number(tr.dataset.wrmRow) - 30000], c = [...tr.children].map(x => x.textContent.trim()); n++;
        const ty = r && r.ty ? r.ty : '—', cs = r && r.cs != null ? (+r.cs).toFixed(1) + '%' : '—';
        if (c[iT] !== ty || c[iC] !== cs) bad.push((r ? r.n : '?') + ': ' + c[iT] + ' / ' + c[iC] + ', file ' + ty + ' / ' + cs); });
      out[pos + '|' + tier] = { heads, iT, iC, iP, iO, n, bad: bad.slice(0, 3), drop: typeof WRM_FIT_DROP === 'undefined' ? null : (WRM_FIT_DROP[pos] || []).slice() };
      closeWRMModal(false); await wait(100);
    }
    WRC.mode = 'class'; WRC.pos = 'ALL'; renderWRMClass(); return JSON.stringify(out); })()`));   // ev awaits; J can't (its stringify sees the promise)
  const q16 = ['QB|Blue Chip', 'QB|Upside'].map(k => c16[k] || {}), o16 = ['WR|Cornerstone', 'TE|Cornerstone'].map(k => c16[k] || {});
  ok(`16. QB tier popup: Type, then Rush-yd share, right after the pick and before the outcome; each row the file's type and share (${q16.map(x => x.n).join(' + ')} rows)`,
    q16.every(x => x.heads && x.iT === x.iP + 1 && x.iC === x.iP + 2 && x.iO === x.iP + 3 && x.n > 5 && !x.bad.length), JSON.stringify(c16));
ok('16. the fit-to-window step never drops QB Type or Rush-yd share (it drops only Best 2-yr for QBs)', q16.every(x => x.drop && x.drop.length && !x.drop.includes('ty') && !x.drop.includes('cs')), JSON.stringify(q16.map(x => x.drop)));
  ok('16. control: the WR and TE popups have no Type or Rush-yd share column', o16.every(x => x.heads && x.heads.length > 5 && x.iT < 0 && x.iC < 0), JSON.stringify(o16.map(x => x.heads)));

  // 11. tabs, 12. nicknames
  const tabs = await pg.evaluate(() => getComputedStyle(document.getElementById('bkNlTabs')).gridTemplateColumns.split(' ').length);
  ok(`11. three sub-tab columns for three sub-tabs (${tabs})`, tabs === 3);
  const hubA = JSON.parse(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8').match(/const BOARD_ALIAS = (\{[^}]*\})/)[1].replace(/'/g, '"'));
  const beA = await J(`typeof BOARD_ALIAS === 'undefined' ? null : BOARD_ALIAS`);
  ok(`12. the board's nickname list is the hub's (${Object.keys(hubA).length} names)`, beA && JSON.stringify(beA) === JSON.stringify(hubA), JSON.stringify(beA));
  ok('7-12: no page errors', !errs.length, errs.join(' | '));
  await pg.close();
}
{ // 14. the Year 2-3 file missing (404): Compare still reads cleanly
  MODE.drop = [`/${Y2FILE}`];
  const { pg, errs, J } = await openBe(1280);
  await pg.evaluate(() => document.querySelector('#bkNlTabs [data-bksub="compare"]')?.click()); await sleep(300);
  const two = await J(`ALL_PLAYERS.filter(x => x.pos === 'WR' && x.row && x.year === wrmS('WR').lcs).slice(0, 2).map(v => v.name + ' (WR ' + v.year + ')')`);
  for (const [id, lab] of [['cmpA', two[0]], ['cmpB', two[1]]]) { await pg.fill('#' + id, lab); await pg.dispatchEvent('#' + id, 'change'); }
  await sleep(2500);
  const t = await pg.evaluate(() => document.getElementById('cmpOut').innerText.replace(/\s+/g, ' '));
  ok(`14. no Year 2-3 file: Compare of ${two.join(' and ')} shows no empty brackets, dangling colon, NaN or undefined`, two.length === 2 && /Ranked by/.test(t) && !/\(\s*\)|:\s*;|\bNaN\b|\bundefined\b/.test(t), t.slice(0, 300));
  ok('14. no Year 2-3 file: no page errors', !errs.length, errs.join(' | '));
  MODE.drop = []; await pg.close();
}
{ // 13. after the draft
  MODE.post = true; if (TWO) ['WR', 'RB', 'TE', 'QB'].forEach(p => { MODE.json[`/${at('prospect', p)}`] = drafted; });      // the saved files after a draft are the original model's: 2.0's are today's, drafted where the board has them
  const { pg, errs, J } = await openBe(1280);
  const fxRb = JSON.parse(fs.readFileSync(path.join(FX, 'predraft-rb.json'), 'utf8')), cls = fxRb.current.season;
  const a = await J(`(() => { const out = { drafted: {}, lost: [] }; ['WR','RB','TE','QB'].forEach(pos => { const R = wrmS(pos).rows.filter(r => r.yr === ${cls});
      out.drafted[pos] = R.length; R.forEach(r => { if (r.st !== 'final' || !r.tier || r.p14 == null) out.lost.push(r.n); }); });
    out.chip = wrmRangeChip(${cls}, ${cls}, wrmS('RB')); out.keys = nameKeys('Hollywood Smothers'); out.dkey = letterKey('Daylan Smothers');
    renderWRM(); out.bad = /\bNaN\b|\bundefined\b/.test(document.body.innerText); return out; })()`);
  ok(`13. after the draft: the ${cls} class reads "${a.chip}", every drafted row (${Object.entries(a.drafted).map(([k, v]) => `${k} ${v}`).join(', ')}) keeps its tier and odds`,
    a.chip === `Drafted ${cls}` && Object.values(a.drafted).every(n => n > 0) && !a.lost.length && !a.bad, JSON.stringify(a));
  ok(`13. after the draft: "Hollywood Smothers" (the draft's spelling) keys to Daylan Smothers too`, a.keys.includes(a.dkey), JSON.stringify(a.keys));
  ok('13. no page errors after the draft', !errs.length, errs.join(' | '));
  MODE.post = false; MODE.json = {}; await pg.close();
}

{ // 17. (Dec 23, J27) the Tuesday after Week 18 the file marks the class two years back finished: the page says what each man did. It would have shown the odds
  // from the end of their rookie years again (Marvin Harrison Jr. "Yr 3 · 79% to hit 14+")
  MODE.json[`/${Y2FILE}`] = finishY2;
  const { pg, errs, J } = await openBe(1280);
  await pg.evaluate(() => window.__ev(`Promise.all([y2Load(), ...['WR', 'RB', 'TE', 'QB'].map(p => wrmLoad(p))]).then(() => 1)`)); await sleep(1000);
  const a = await J(`(() => { const S = Y2C.data.season, L = ALL_PLAYERS.filter(p => p.row && !p.prospect && p.year === S - 2), Y = L.map(p => [p, y2Find(p)]).filter(x => x[1]), tx = p => { const m = liveMeta(p) || statusMeta(p.status, p); return m.label + ' · ' + (m.line || formatSeasonLine(p)); };
      const miss = Y.find(([p, y]) => y.now >= 50 && y.best > 0 && y.best < y.mark && p.status !== 'hit'), hit = Y.find(([p, y]) => y.best >= y.mark && p.status !== 'hit');
      return { n: L.length, odds: L.filter(p => /%/.test(tx(p))).map(p => p.name + ': ' + tx(p)), miss: miss && [miss[0].name, miss[0].pos, miss[0].year, miss[1].best, tx(miss[0])], hit: hit && [hit[0].name, hit[1].mark, tx(hit[0])], early: L.filter(p => p.status === 'hit' && !/^Hit · /.test(tx(p))).map(p => p.name) }; })()`);
  ok(`17. a finished class reads by what each man did, with no odds left (${a.n} men; ${a.miss && a.miss[0]}: ${a.miss && a.miss[4]})`, a.n > 60 && !a.odds.length && a.miss && a.miss[4] === `Yr 3 · best Year 2–3 season ${a.miss[3].toFixed(1)} PPG${{ TE: ' (1.5 TEP)', QB: ' (6-pt passing TDs)' }[a.miss[1]] || ''}`, `${a.odds.length}: ${a.odds.slice(0, 3).join(' | ')}`);
  ok(`17. a first hit in his third year is a Hit (${a.hit && a.hit[0]}: ${a.hit && a.hit[2]}), and so are the men who had already hit`, a.hit && /^Hit · best Year 2–3 season/.test(a.hit[2]) && !a.early.length, JSON.stringify([a.hit, a.early.slice(0, 4)]));
  await pg.evaluate(n => window.__ev(`openPlayerModal(ALL_PLAYERS.find(x => x.name === ${JSON.stringify(n)} && x.row).id)`), a.miss[0]); await sleep(1200);
  const card = await pg.evaluate(() => document.getElementById('modalModel').innerText.replace(/\s+/g, ' '));
  ok('17. his card on this page: his result, and what his odds had been', /Years 2–3: best season [\d.]+ PPG.*, no \d+\+ season · his odds were \d+% after his rookie year/.test(card) && !/Year 2–3 odds:/.test(card), card.slice(-300));
  await pg.keyboard.press('Escape'); await sleep(300); await pg.evaluate(() => document.querySelector('#bkNlTabs [data-bksub="compare"]')?.click()); await sleep(300);
  for (const [id, v] of [['cmpA', `${a.miss[0]} (${a.miss[1]} ${a.miss[2]})`], ['cmpB', '']]) { await pg.fill('#' + id, v); await pg.dispatchEvent('#' + id, 'change'); } await sleep(2500);
  const cmp = await pg.evaluate(() => document.getElementById('cmpOut').innerText.replace(/\s+/g, ' '));
  ok("17. Compare: the same, and no odds bar for him", cmp.includes(a.miss[0]) && /Best Year 2–3 season [\d.]+ PPG/.test(cmp) && /was \d+% after his rookie year/.test(cmp) && !/Year 2–3 odds \d+%/.test(cmp), cmp.slice(0, 700));
  ok('17. no page errors', !errs.length, errs.join(' | ')); MODE.json = {}; await pg.close();
}

{ // 18. (Jan 1 2027, the owner: "Your new profile bucket mock up looks way better. Go with that.") a card for each tier. Every number is worked out here again from the files
  const { pg, errs, J } = await openBe(390), rowsOf = p => files[p].rows.map((a, i) => ({ ...Object.fromEntries(files[p].fields.map((f, k) => [f, a[k]])), i }));
  const HEAD = TWO ? { WR: 14, RB: 14, TE: 12, QB: 20 } : { WR: 14, RB: 15, TE: 12, QB: 20 }, at2 = Object.fromEntries(['WR', 'RB', 'TE', 'QB'].map(p => [p, mf.own('prospect', p, 'b2m')])); for (const p in HEAD) files[p.toLowerCase()].marks ||= [10, 12, 14, 16, 18, 20];      // the old receivers' file doesn't name its marks
  const pct = (k, n) => `${k && k < n ? Math.min(99, Math.max(1, Math.round(100 * k / n))) : 100 * k / n}%`, two = p => (TWO && p === 'QB' ? 'Best season, Years 1–3' : 'Best 2 seasons avg, Years 1–3'), any = 'Career: a season at each mark, any year', range = t => t.max >= 100 ? `${t.min}% or better` : t.min === 0 ? `under ${t.max}%` : `${t.min} to ${t.max}%`;
  // what a card must say, from the file alone. settled: three finished seasons (the file's own season count)
  const want = (p, t, lo = 0, hi = 9999) => { const F = files[p.toLowerCase()], M = F.marks, R = rowsOf(p.toLowerCase()).filter(r => r.tier === t.name && r.yr >= lo && r.yr <= hi), done = r => r.yr <= F.lcs - 2 || (p === 'QB' && r.up != null), D = R.filter(done), h = M.indexOf(HEAD[p]);
    const B = D.filter(r => r.b2s != null), hits = D.filter(r => (TWO ? r.b2s != null && r.b2s >= HEAD[p] - 1e-9 : ((r.sc6 || [])[h] || 0) >= 1)).length, yrs = [...new Set(R.filter(r => !done(r)).map(r => r.yr))].sort((a, b) => b - a), names = y => R.filter(r => !done(r) && r.yr === y).sort((a, b) => (b.p14 ?? b.ph) - (a.p14 ?? a.ph)).map(r => r.n);
    return { hit: D.length ? `${hits} of ${D.length} hit` : R.length ? 'none finished yet' : 'nobody', range: range(t), few: D.length > 0 && D.length < 15, b2: D.length ? at2[p].map(m => `${m}+ ${B.length ? pct(B.filter(r => r.b2s >= m - 1e-9).length, B.length) : '—'}`) : null, sc: D.length ? M.map((m, i) => `${m}+ ${pct(D.filter(r => ((r.sc6 || [])[i] || 0) >= 1).length, D.length)}`) : null,
      best: B.sort((a, b) => b.b2s - a.b2s).slice(0, 3).map(r => `${r.n} ${r.b2s.toFixed(1)}`), yrs, names: Object.fromEntries(yrs.map(y => [y, names(y)])), all: R.length }; };
  const seen = () => pg.evaluate(() => { const tx = e => e.textContent.replace(/\s+/g, ' ').trim(), vis = e => e.checkVisibility(); return [...document.querySelectorAll('#wrmOut .tc')].map(c => ({ tier: c.dataset.tc, head: tx(c.querySelector('.tc-h')), open: c.querySelector('.tc-h').getAttribute('aria-expanded'), says: tx(c.querySelector('.tc-s')),
    strips: [...c.querySelectorAll('.tc-six')].filter(vis).map(s => [s.getAttribute('aria-label'), tx(s.previousElementSibling), [...s.children].map(b => `${tx(b.querySelector('i'))} ${tx(b.querySelector('b'))}`), [...s.children].filter(b => b.classList.contains('on')).map(b => tx(b.querySelector('i'))).join()]), rows: [...c.querySelectorAll('.tc-row')].filter(vis).map(r => [...r.children].map(tx)), all: c.querySelector('.tc-all') ? tx(c.querySelector('.tc-all')) : '' })); });
  const load = p => pg.evaluate(p => window.__ev(`Promise.resolve(wrmSetPos('${p}')).then(() => 1)`), p), bad = [], J2 = JSON.stringify; let n = 0, few = 0;
  const cmp = (p, c, w, open) => { const miss = [], is = (k, g, x) => { n++; if (J2(g) !== J2(x)) miss.push(`${k}: ${J2(g)}, not ${J2(x)}`); }; is('head', c.head, `${c.tier}${w.hit}`); is('range', c.says.startsWith(`Hit odds ${w.range}`), true); is('few', /only \d+ player/.test(c.says), w.few); if (w.few) few++;
    const s2 = [two(p), two(p), w.b2, `${HEAD[p]}+`], s1 = [any, any, w.sc, `${HEAD[p]}+`], lead = TWO ? s2 : s1, rest = TWO ? s1 : s2; if (!at2[p].includes(HEAD[p])) s2[3] = ''; is('strips', c.strips, !w.sc ? [] : open ? [lead, rest] : [lead]); is('all', c.all, !w.all ? '' : `${w.all === 1 ? 'The 1 player' : `All ${w.all} players`} ›`);
    const y = w.yrs[0], L = y ? w.names[y] : [], row = y ? [[`${y} class`, L.slice(0, 4).join(', ') + (L.length > 4 ? ` and ${L.length - 4} more` : '')]] : []; is('rows', c.rows, open ? [...(w.sc ? [[TWO && p === 'QB' ? 'Best season' : 'Best 2 avg', w.best.join(', ')]] : []), ...w.yrs.map(y => [`${y} class`, w.names[y].join(', ')])] : row); if (miss.length) bad.push(`${p} ${c.tier}: ${miss.join('; ')}`); };
  for (const p of ['WR', 'RB', 'TE', 'QB']) { await load(p); const T = files[p.toLowerCase()].tiers, c = await seen(); if (c.map(x => x.tier).join() !== T.map(x => x.name).join()) bad.push(`${p}: cards ${c.map(x => x.tier)}`); T.forEach((t, i) => cmp(p, c[i], want(p, t), false));
    await pg.evaluate(() => { for (let i = 0; i < 9; i++) document.querySelector('#wrmOut [data-tc-open][aria-expanded="false"]')?.click(); }); const o = await seen(); T.forEach((t, i) => cmp(p, o[i], want(p, t), true)); }
  ok(`18. every tier's card, closed and open, says what the files say (${n} looks; ${few / 2} tiers of fewer than 15 say so)`, n > 200 && few > 0 && !bad.length, bad.slice(0, 3).join(' | '));
  // opening and closing: by a real click, by the keyboard, by a tap beside the words; and it stays open from one position to another
  await pg.reload(); await sleep(2500); await load('WR'); const H = t => `#wrmOut [data-tc="${t}"] [data-tc-open]`, state = t => pg.evaluate(s => { const b = document.querySelector(s); return [b.getAttribute('aria-expanded'), document.activeElement === b, b.matches(':focus-visible')].join(); }, H(t));
  await pg.click(H('Cornerstone')); const s1 = await state('Cornerstone'); await pg.keyboard.press('Enter'); const s2 = await state('Cornerstone'); await pg.click('#wrmOut [data-tc="Cornerstone"] .tc-s'); const s3 = await state('Cornerstone');
  await load('RB'); const s4 = await state('Cornerstone'); await load('WR'); const s5 = await state('Cornerstone');
  ok('18. a click opens a card with no ring round it, Enter closes it and keeps its place, a tap beside the words opens it, each position keeps its own', s1 === 'true,true,false' && /^false,true/.test(s2) && /^true/.test(s3) && /^false/.test(s4) && /^true/.test(s5), [s1, s2, s3, s4, s5].join(' | '));
  // a number opens its own players; "All" the whole tier; a name his card
  const pop = () => pg.evaluate(() => { const b = document.getElementById('wrmModalBody'); return { open: document.getElementById('wrmModal').classList.contains('modal-open'), rows: [...b.querySelectorAll('tbody tr[data-wrm-row]')].filter(e => e.checkVisibility()).length, text: b.textContent.replace(/\s+/g, ' ').slice(0, 400) }; }), shut = async () => { await pg.evaluate(() => document.getElementById('wrmModalClose').click()); await sleep(250); };
  const miss = []; let m = 0; for (const p of ['WR', 'RB', 'TE', 'QB']) { await load(p); const F = files[p.toLowerCase()], t = F.tiers[1], R = rowsOf(p.toLowerCase()).filter(r => r.tier === t.name), D = R.filter(r => r.yr <= F.lcs - 2 || (p === 'QB' && r.up != null)); if (!await pg.evaluate(t => document.querySelector(`[data-tc="${t}"] [data-tc-open]`).getAttribute('aria-expanded') === 'true', t.name)) await pg.evaluate(s => document.querySelector(s).click(), H(t.name));
    for (const [k, V, f] of [[0, 'two', null], [1, 'any', null]]) for (const i of [0, 2, 4]) { const isTwo = TWO ? k === 0 : k === 1, mark = isTwo ? at2[p][i] : F.marks[i], w = R.filter(r => (isTwo ? r.b2s != null && r.b2s >= mark - 1e-9 : ((r.sc6 || [])[i] || 0) >= 1)), settled = w.filter(r => D.includes(r)).length;
      await pg.evaluate(([t, k, i]) => document.querySelectorAll(`[data-tc="${t}"] .tc-six`)[k].children[i].querySelector('button').click(), [t.name, k, i]); await sleep(250); const g = await pop(); m++; if (!g.open || g.rows !== settled) miss.push(`${p} ${t.name} ${mark}+ ${isTwo ? 'two' : 'career'}: ${g.rows} listed, ${settled} counted, ${w.length} in all`); await shut(); }
    await pg.evaluate(t => document.querySelector(`[data-tc="${t}"] .tc-all`).click(), t.name); await sleep(250); const g = await pop(); m++; if (g.rows !== R.length) miss.push(`${p} ${t.name} all: ${g.rows} of ${R.length}`); await shut();
    const who = await pg.evaluate(t => { const b = document.querySelector(`[data-tc="${t}"] .tc-row button`); b.click(); return b.textContent; }, t.name); await sleep(700); m++; const card = await pg.evaluate(() => [document.getElementById('outcomeModal').classList.contains('modal-open'), document.getElementById('outcomeModal').innerText.slice(0, 200)]); if (!card[0] || !card[1].includes(who)) miss.push(`${p}: ${who}'s card ${card[1].slice(0, 60)}`); await pg.keyboard.press('Escape'); await sleep(250); }
  ok(`18. a number lists the players behind it, "All" the tier, a name opens his card (${m} taps)`, m === 32 && !miss.length, miss.slice(0, 4).join(' | '));
  // the years, on one button
  await load('WR'); const yb = () => pg.evaluate(() => [document.getElementById('wrmYrBtn').textContent.trim(), !document.getElementById('wrmYrs').hidden, document.getElementById('wrmYrBtn').getAttribute('aria-expanded'), (document.querySelector('#wrmOut > .tc-s') || {}).textContent || ''].join(' / ')), yrs = rowsOf('wr').map(r => r.yr), lo = Math.min(...yrs), hi = Math.max(...yrs), y0 = await yb();
  await pg.click('#wrmYrBtn'); const y1 = await yb(); await pg.selectOption('#wrmYlo', '2019'); await pg.selectOption('#wrmYhi', '2021'); const y2 = await yb(), c19 = await seen(), off = files.wr.tiers.filter((t, i) => c19[i].head !== `${t.name}${want('WR', t, 2019, 2021).hit}`).map(t => t.name); await pg.selectOption('#wrmYlo', String(hi)); const y3 = await yb(), c27 = await seen(); await pg.click('#wrmYreset'); const y4 = await yb(); await pg.click('#wrmYrBtn'); const y5 = await yb();
  ok('18. the draft years: one button, its menus under it, the cards count only those classes, "All years" puts them back', y0 === `${lo} to ${hi} / false / false / ` && y1 === `${lo} to ${hi} / true / true / ` && /^2019 to 2021 \/ true \/ true \/ The classes of 2019 to 2021 only\. Small groups swing a lot\.$/.test(y2) && !off.length && y3.startsWith(`Class of ${hi} / true / true / `) && /The class of \d{4} only\. Nobody here has three finished seasons yet, so there is nothing to count\.$/.test(y3) && c27.every((c, i) => c.head === `${files.wr.tiers[i].name}${want('WR', files.wr.tiers[i], hi, hi).hit}` && !c.strips.length) && y4 === y1 && y5 === y0, J2([y0, y1, y2, off, y3, c27[0], y4, y5]));
  // (check 46) the sentence under the cards counts the men the cards count
  const say = []; for (const p of ['WR', 'RB', 'TE', 'QB']) { await load(p); const w = files[p.toLowerCase()].tiers.reduce((a, t) => a + (+(want(p, t).hit.match(/of (\d+) hit/) || [0, 0])[1]), 0), t = await pg.evaluate(() => document.getElementById('wrmHow').textContent.replace(/\s+/g, ' ')); if (!t.includes(`${w} ${p}s with three finished NFL seasons are counted`) || /classes of \d{4} are|class of \d{4}, |\(aggregates|position pages/.test(t)) say.push(`${p} ${w}: ${t.match(/\d+ \w+s with three.{0,160}/)}`); }
  ok('18. "How this works" counts the men the cards count, all four positions', !say.length, say.join(' | '));
  // a class with nobody in any tier says why, and offers no empty list
  const held = TWO ? rowsOf('wr').filter(r => !r.tier && r.st !== 'proj').map(r => r.yr).sort().pop() : null; if (held) { await load('WR'); await pg.evaluate(() => { document.getElementById('wrmYrs').hidden = false; }); await pg.selectOption('#wrmYlo', String(held)); await pg.selectOption('#wrmYhi', String(held)); const c24 = await seen(), y24 = await yb(); ok(`18. the class of ${held}, kept out of the tiers: says when it gets them, no "All 0 players"`, c24.every(c => /nobody$/.test(c.head) && c.all === '') && new RegExp(`The class of ${held} gets its tiers once its third season is in\\.$`).test(y24), J2([y24, c24[0]])); await pg.click('#wrmYreset'); }
  // selected words don't stop a card's button; the keyboard keeps its place through a redraw, on a card, in the menus, and behind an open window
  await load('WR'); await pg.evaluate(() => { document.getElementById('wrmYrs').hidden = true; }); const first = files.wr.tiers[0].name, isOpen = () => pg.evaluate(s => document.querySelector(s).getAttribute('aria-expanded'), H(first)), words = () => pg.evaluate(() => { const r = document.createRange(); r.selectNodeContents(document.getElementById('wrmTitle')); const s = getSelection(); s.removeAllRanges(); s.addRange(r); return String(s).length; });
  const a0 = await isOpen(), w0 = await words(); await pg.focus(H(first)); await words(); await pg.keyboard.press('Enter'); const a1 = await isOpen(); await words(); await pg.evaluate(s => document.querySelector(s).click(), H(first)); const a2 = await isOpen(); await words(); await pg.evaluate(t => document.querySelector(`[data-tc="${t}"] .tc-s`).click(), first); const a3 = await isOpen(); await pg.evaluate(() => getSelection().removeAllRanges());
  ok('18. with words selected on the page a card still opens and closes by its button; a tap beside the words leaves it', w0 > 0 && a1 !== a0 && a2 === a0 && a3 === a2, [w0, a0, a1, a2, a3].join());
  const here = () => pg.evaluate(() => { const e = document.activeElement; return e === document.body ? 'page' : e.id || `${(e.closest('[data-tc]') || { dataset: {} }).dataset.tc} ${e.textContent.trim().slice(0, 24)}`; }), draw = () => pg.evaluate(() => window.__ev('(renderWRM(), 1)'));
  await pg.focus(`[data-tc="${first}"] .tc-row button`); const f0 = await here(); await draw(); const f1 = await here(); await pg.focus(`[data-tc="${first}"] .tc-all`); const f2 = await here(); await pg.keyboard.press('Enter'); await sleep(300); await draw(); await pg.keyboard.press('Escape'); await sleep(300); const f3 = await here();
  await pg.click('#wrmYrBtn'); await pg.focus('#wrmYlo'); await pg.selectOption('#wrmYlo', '2019'); const f4 = await here(); await pg.click('#wrmYreset'); await pg.click('#wrmYrBtn');
  ok('18. the keyboard keeps its place when the cards are drawn again: a name, "All" behind its window, the years', f0 !== 'page' && f1 === f0 && f2.includes('All ') && f3 === f2 && f4 === 'wrmYlo', J2([f0, f1, f2, f3, f4]));
  const pend = await pg.evaluate(() => { const d = document.querySelector('[data-tc-pend]'); if (d) d.open = true; return !!d; }); await pg.evaluate(s => document.querySelector(s).click(), H(first)); const pend2 = await pg.evaluate(() => { const d = document.querySelector('[data-tc-pend]'); return d ? d.open : null; }); await pg.evaluate(s => document.querySelector(s).click(), H(first)); ok('18. the fold of men without odds stays open when a card opens', pend && pend2 === true, `${pend} ${pend2}`);
  const size = await pg.evaluate(() => [...document.querySelectorAll('.tc-pos button, #wrmYrBtn, #globalSearch, .tc-h, .tc-six button, .tc-all')].filter(e => e.checkVisibility() && e.getBoundingClientRect().height < 43.5).map(e => `${e.className || e.id || e.parentNode.className} ${e.getBoundingClientRect().height}`));
  ok('18. everything to press on the cards is 44 px tall', !size.length, size.slice(0, 5).join(' | '));
  await pg.fill('#globalSearch', 'Jer'); await sleep(400); const found = await pg.evaluate(() => { const d = document.getElementById('searchDropdown').getBoundingClientRect(), r = document.querySelector('.tc-find').getBoundingClientRect(), i = document.getElementById('globalSearch').getBoundingClientRect(); return [Math.round(d.width - r.width), Math.round(d.left - r.left), d.top >= i.bottom && d.top < i.bottom + 12, document.querySelectorAll('#searchDropdown [data-search-pid]').length]; }); await pg.fill('#globalSearch', ''); await sleep(200);
  ok('18. the names the box finds get the whole row', found[0] === 0 && found[1] === 0 && found[2] && found[3] > 2, J2(found));
  const fold = await pg.evaluate(() => { const d = document.getElementById('wrmHow'); return [d.open, d.textContent.replace(/\s+/g, ' ')]; }); ok('18. "How this works" is shut at first, and has the record against draft order', fold[0] === false && /How this works/.test(fold[1]) && /hadn't seen them/.test(fold[1]) && /draft/i.test(fold[1]) && /\b0\.\d{3}\b/.test(fold[1]) && !/NaN|undefined/.test(fold[1]), fold[1].slice(-500));
  ok('18. no page errors', !errs.length, errs.join(' | ')); await pg.close();
  // a position's file that doesn't come: said so, with no cards and no numbers
  MODE.drop = [`/${at('prospect', 'rb')}`]; const q = await openBe(390); await q.pg.evaluate(() => window.__ev("Promise.resolve(wrmSetPos('RB')).then(() => 1)")); await sleep(600);
  const gone = await q.pg.evaluate(() => [document.querySelectorAll('#wrmOut .tc').length, document.getElementById('wrmOut').innerText.trim(), document.getElementById('wrmHow').hidden].join(' / ')); ok("18. without the running backs' file: no cards, and it says so", gone === "0 / The RB model data didn't load. Refresh to try again. / true", gone); ok('18. no page errors without it', !q.errs.length, q.errs.join(' | ')); MODE.drop = []; await q.pg.close();
}

console.log(`\n## Profile Buckets without the legacy buckets: ${pass} of ${pass + fail} passed`);
await br.close(); srv.close(); process.exit(fail ? 1 : 0);
