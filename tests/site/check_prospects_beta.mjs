// The Prospects page's "Prospects 2.0 Beta" tab (Dec 21-22, owner): the live QB, RB, WR and TE models retrained on B2S (QB
// unchanged), read from data/prospects-beta.json (built by scripts/backtests/prospects_v3/live_on_b2s.py, make_beta_json.py). Headless Chromium on the repo's
// files, no network. What it checks, for each of the four positions unless it says otherwise:
//   A. the file: no row and no result for the held class (2024), no result for any class after `done`, one row per pick,
//      every odds value inside its tier's cuts, top <= head <= second mark, any year >= Years 1-3, the matrix and the AUCs
//      at the tier mark recounted from the rows
//   L. against the live files, while they're the versions the tab was built from: the live odds and tier on every row, QB's own
//      odds and tiers, WR's and TE's any-year odds, the live projection, and the live inputs an opened row shows
//   B. the tab: third of three, opens the section, hides the board / tiers / 2028 list; the other two tabs still open their
//      own sections and hide this one; the choice survives a reload; the file is fetched only when the tab opens, and once
//   C. the menu: All classes, Pick classes, then every class. Each class: exactly the file's rows, each cell against the file (odds rounded down, tier, pick, projected
//      and actual result rounded down, the hit / starter / bust pill), 2024 disabled and none of its players on the tab
//   D. each sort in both directions, each tier filter, the search (an apostrophe, a name from another class or another
//      position, no match, a 2024 name), Show all / Show fewer
//   E. the opened row: every fact against the file; it closes again; focus stays on the button
//   F. the matrix cells and chips, and the AUC table, against the file; the words, and the top tier's record on the older classes
//   Q. (Dec 22, owner) All: the four positions in one list, for one class and for every class: every row of the file once, each cell and opened row by his own position's marks,
//      the sorts, tiers and search across positions, the short table of what counts as a hit, no matrix or model record, one tap to a whole class
//   P. the position switch: opens on All; keeps the classes, the search and the tier (where the position has it), clears the sort and the open rows
//   K. (Dec 22, owner) all classes at once and any set of them: every row of the file once and none of 2024, each tier across them, the sorts with the unfinished last, 50 more rows at a time, the year buttons and
//      the three beside them, no class picked, the words beside the menu, a search still reaching every class, the set kept for next time; the shared script missing
//   G. 390, 340 and 800 px: cards, nothing scrolls sideways, 44 px targets, the sort menu works; no "NaN" / "undefined" / "null"
//   H. injected: a 404 file shows a message and retries when the tab is opened again; a name with markup renders as text
//   I. the live board: its rows read the same with the beta file missing as with it there (the beta touches nothing live)
// Negative control: origin/main's prospects.html before this tab has no beta button, so B fails and the run stops.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [TW_CSS=<sheet>] node tests/site/check_prospects_beta.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8801), OFFLINE = process.env.OFFLINE === '1', FILE = '/data/prospects-beta.json';
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')), D = J(FILE), POS = ['QB', 'RB', 'WR', 'TE'];
const R = Object.fromEntries(POS.map(p => [p, D.pos[p].rows.map(x => Object.fromEntries(D.pos[p].fields.map((f, i) => [f, x[i]]))).map(r => ({ ...r, up: r.dk - r.us }))]));      // up: places above his draft spot
let pass = 0, fail = 0, override = null, asked = 0, noScript = false;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 400) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const fl = v => Math.floor(v), f1 = v => (Math.floor(v * 10 + 1e-6) / 10).toFixed(1), nn = s => s.toLowerCase().normalize('NFD').replace(/[^a-z0-9]/g, ''), key = r => `${r.yr}-${r.pk}`;
const WORDS = { QB: ['quarterbacks', 'quarterback', 'Best season, Years 1–3', 'Proj best season'], RB: ['running backs', 'running back', 'Best 2 seasons avg, Years 1–3', 'Proj best 2'], WR: ['receivers', 'receiver', 'Best 2 seasons avg, Years 1–3', 'Proj best 2'], TE: ['tight ends', 'tight end', 'Best 2 seasons avg, Years 1–3', 'Proj best 2'] };
const MARKS = { QB: [20, 16, 24], RB: [14, 12, 16], WR: [14, 12, 16], TE: [12, 10, 14] };   // the owner's tier marks (Dec 18), the second mark and the top one
const CUT = { QB: 50, RB: 50, WR: 35, TE: 25 }, LAB = J('scripts/backtests/prospects_v3/live_on_b2s.json');   // where Blue Chip starts (N162); the grades the builder wrote
const LIVE = { QB: ['ph', 'a'], RB: ['ph', 'a 15+ season ever'], WR: ['p14', 'a 14+ season ever'], TE: ['ph', 'a 12+ season ever'] };
const FACTS = {   // what an opened row says, from the file
  QB: r => [['Share of team’s rushing yards, final season', r.ru == null ? 'Unknown' : `${r.ru}%`], ['Type', r.ty || 'Unknown']],
  RB: r => [['Share of team’s catches, final season', r.rs == null ? 'Unknown' : `${r.rs}%`], ['Combine forty (counts on Day 3)', r.nf == null ? (r.yr < D.season ? 'Unknown' : 'Not yet') : r.nf ? 'Didn’t run' : 'Ran']],
  WR: r => [['Draft rank among receivers', `WR${r.rk}`], ['Short college career (3 seasons or fewer, or under 21.5)', r.ed ? 'Yes' : 'No'], ['Breakout age (20.0 or younger counts)', r.bo == null ? 'None found' : r.bo.toFixed(1)]],
  TE: r => [['Weight (over 258 counts against him)', r.wt == null ? (r.yr < D.season ? 'Unknown' : 'Not yet') : `${r.wt} lb`], ['Share of team’s receiving yards (counts for 14+)', r.ms == null ? 'Unknown' : `${r.ms}%`]] };

// ---------------------------------------------------------------- A. the file
const NAMES24 = {};
ok('A. four positions, the held class is 2024', Object.keys(D.pos).sort().join() === 'QB,RB,TE,WR' && D.held.join() === '2024', [Object.keys(D.pos), D.held]);
ok('A. the board date is a real day, not after the live board\'s (the beta keeps the board it was built on)', /^\d{4}-\d\d-\d\d$/.test(D.board) && !isNaN(new Date(D.board)) && D.board <= J('data/wr-board.json').updated, D.board);
for (const p of POS) {
  const V = D.pos[p], Rp = R[p], F = Rp.filter(r => r.yr <= D.done), T = Object.fromEntries(V.tiers.map(t => [t.name, t])), M = V.marks, L = J(`data/predraft-${p.toLowerCase()}.json`), at = k => L.fields.indexOf(k);
  NAMES24[p] = L.rows.filter(r => D.held.includes(r[at('yr')])).map(r => r[at('n')]);   // the held class, from the live model's file
  ok(`A. ${p}: marks ${MARKS[p].join('/')}, all in the matrix`, [V.head, V.second, V.top].join() === MARKS[p].join() && MARKS[p].every(m => M.includes(m)), [V.head, V.second, V.top, M]);
  ok(`A. ${p}: the top tier starts at ${CUT[p]}%, and the grades are the builder's`, V.tiers[0].min === CUT[p] && JSON.stringify(V.grade.older) === JSON.stringify(LAB[p].older) && JSON.stringify(V.grade.auc) === JSON.stringify(LAB[p].auc) && V.grade.older.hits <= V.grade.older.n && V.live === LAB[p].live, [V.tiers[0], V.grade, LAB[p]]);
  ok(`A. ${p}: no row for the held class`, !Rp.some(r => D.held.includes(r.yr)) && NAMES24[p].length > 5, NAMES24[p].length);
  const late = Rp.filter(r => r.yr > D.done && (r.b2s != null || r.bs != null || r.bsy != null)); ok(`A. ${p}: no result for a class after ${D.done}`, !late.length, late.slice(0, 3));
  ok(`A. ${p}: every finished player has a result (${F.length})`, F.every(r => r.b2s != null) && F.length === V.grade.n);
  ok(`A. ${p}: one row per pick`, new Set(Rp.map(key)).size === Rp.length);
  const out = Rp.filter(r => !(r.h >= T[r.tier].min && (r.h < T[r.tier].max || T[r.tier].max >= 100))); ok(`A. ${p}: every ${V.head}+ chance sits inside its tier's cuts`, !out.length, out.slice(0, 3));
  ok(`A. ${p}: ${V.top}+ never above ${V.head}+, ${V.head}+ never above ${V.second}+, any year never below Years 1-3`, Rp.every(r => r.t <= r.h && r.h <= r.s && r.any >= r.h), Rp.filter(r => !(r.t <= r.h && r.h <= r.s && r.any >= r.h)).slice(0, 2));
  V.matrix.forEach(m => { const g = F.filter(r => r.tier === m.tier), c = k => M.map(x => g.filter(r => (r[k] || 0) >= x).length);
    ok(`A. ${p} ${m.tier}: ${m.n} players and both rows of the matrix recount from the rows`, g.length === m.n && c('b2s').join() === m.b2s.join() && c('bs').join() === m.any.join(), [g.length, c('b2s'), c('bs'), m]);
    const now = Object.fromEntries([...new Set(Rp.map(r => r.yr))].filter(y => y > D.done).sort().map(y => [y, Rp.filter(r => r.yr === y && r.tier === m.tier).length])); ok(`A. ${p} ${m.tier}: the newer classes' counts recount, and the closed class has none`, JSON.stringify(m.now) === JSON.stringify(now) && !D.held.some(y => y in m.now), [now, m.now]); });      // (Dec 22, Gemini) 2024's tier counts were in the file
  // AUC = share of hit / non-hit pairs in the right order (ties half), from the printed odds: 0.003 for their rounding
  F.forEach(r => { r.order = -(p === 'WR' ? r.rk : r.pk); });      // draft order with no fit, as How it works does since Dec 9: a receiver's slot among receivers, else his pick
  const auc = (k, mark) => { const h = F.filter(r => r.b2s >= mark), z = F.filter(r => r.b2s < mark); let s = 0; h.forEach(a => z.forEach(b => { s += a[k] > b[k] ? 1 : a[k] === b[k] ? 0.5 : 0; })); return s / (h.length * z.length); };
  [['b2s', 'h', V.head], ...(p === 'QB' ? [] : [['now', 'now', V.head], ['now', 'now', V.second]]), ['b2s', 's', V.second], ['slot', 'order', V.head], ['slot', 'order', V.second]].forEach(([g, k, m]) => { const a = auc(k, m), w = V.grade.auc[g][m === V.head ? 0 : 1]; ok(`A. ${p}: ${g} AUC at ${m}+ recounts to ${w}`, Math.abs(a - w) <= 0.003, a); });
  // (Dec 28, owner) our order: x, his odds at the six marks added up in points; his place by it (us) and by pick (dk); against draft order, recounted
  const by = (f, r) => 1 + Rp.filter(z => z.yr === r.yr && f(z) > f(r)).length, off = Rp.filter(r => by(z => z.x, r) > r.us || Rp.some(z => z.yr === r.yr && z.us < r.us && z.x < r.x) || by(z => -z.pk, r) !== r.dk || !(r.x >= 0 && r.x <= M[M.length - 1])); ok(`A. ${p}: his place in our order goes by x, and his place in the draft by pick`, !off.length && [...new Set(Rp.map(r => r.yr))].every(y => { const c = Rp.filter(r => r.yr === y).map(r => r.us).sort((a, b) => a - b); return c.every((z, i) => z === i + 1); }), off.slice(0, 2));
  const pr = f => { let a = 0, b = 0; for (const x of F) for (const y of F) { if (x.yr !== y.yr || !(x.b2s > y.b2s)) continue; const w = x.b2s - y.b2s; b += w; a += w * (f(x) > f(y) ? 1 : f(x) === f(y) ? .5 : 0); } return a / b; }, o = V.grade.order, us = pr(r => -r.us), dr = pr(r => -r.pk), top = f => { const s = [...F].sort((a, b) => f(b) - f(a)), cut = f(s[o.hits - 1]), hit = q => q.filter(r => r.b2s >= V.head).length, sure = s.filter(r => f(r) > cut), tie = s.filter(r => f(r) === cut), left = o.hits - sure.length; return [hit(sure) + Math.max(0, left - (tie.length - hit(tie))), hit(sure) + Math.min(left, hit(tie))]; }, both = [top(r => r.x), top(r => -r.pk)];      // lowest and highest count, when the last place is a tie between classes
  ok(`A. ${p}: our order against the draft's recounts (${(100 * us).toFixed(1)}% and ${(100 * dr).toFixed(1)}%; of the first ${o.hits}, ${both.map(z => [...new Set(z)].join('-')).join(' and ')} hit)`, Math.abs(us - o.ours) < .003 && Math.abs(dr - o.draft) < .003 && F.filter(r => r.b2s >= V.head).length === o.hits && [o.top, o.first].every((z, i) => z >= both[i][0] && z <= both[i][1]), [us, dr, both, o]);
}

// ---------------------------------------------------------------- L. against the live files
for (const p of POS) {
  const V = D.pos[p], L = J(`data/predraft-${p.toLowerCase()}.json`); if (L.version !== V.live) { console.log(`note L. ${p}: the live file is ${L.version} and the tab was built from ${V.live}; not compared`); continue; }
  const k = (r, f) => r[L.fields.indexOf(f)], M = new Map(L.rows.map(r => [`${k(r, 'yr')}-${k(r, 'pk') ?? k(r, 'bd')}`, r])), bad = [], c = LIVE[p][0], B = new Map(J('data/predraft-b2s.json').pos[p].rows.map(r => [`${r[0]}|${r[1]}`, r[2]])), same = (a, b) => (a ?? null) === (b ?? null);
  for (const r of R[p]) { const l = M.get(key(r)), e = []; if (!l) { bad.push(`${r.n} ${r.yr}: not in the live file`); continue; }
    if (k(l, 'n') !== r.n) e.push('name'); if (k(l, c) !== r.now || k(l, 'tier') !== r.nt) e.push(`live odds ${r.now} ${r.nt} not ${k(l, c)} ${k(l, 'tier')}`);
    if (p === 'QB' && !((r.h === k(l, 'ph') || (k(l, 'ph') === V.tiers.find(t => t.name === r.tier).max && r.h === +(k(l, 'ph') - 0.1).toFixed(1))) && r.s === Math.max(k(l, 'p2'), k(l, 'ph')) && r.t === Math.min(k(l, 'pe'), k(l, 'ph')) && r.tier === k(l, 'tier'))) e.push(`QB odds ${r.h} ${r.s} ${r.t} ${r.tier}`);
    if ((p === 'WR' || p === 'TE') && r.any !== Math.max(r.now, r.h)) e.push(`any year ${r.any}, live ${r.now}, B2S ${r.h}`); if (p !== 'QB' && r.pb !== B.get(`${r.n}|${r.yr}`)) e.push(`projection ${r.pb}`);
    const f = { QB: [['ru', 'cs'], ['ty', 'ty']], RB: [['rs', 'rs'], ['nf', 'nf']], WR: [['rk', 'rk'], ['ed', 'ed'], ['bo', 'bo']], TE: [['wt', 'wt']] }[p]; f.forEach(([a, b]) => { if (!same(r[a], k(l, b))) e.push(`${a} ${r[a]} not ${k(l, b)}`); }); if (e.length) bad.push(`${r.n} ${r.yr}: ${e.join('; ')}`); }
  ok(`L. ${p}: all ${R[p].length} rows carry the live file's odds, tier and inputs${p === 'QB' ? ', and its odds are the live ones' : ''}`, !bad.length, bad.slice(0, 4));
}

const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/prospects.html' : u); if (u === '/beta-classes.js' && noScript) { r.writeHead(404); r.end(); return; }
  if (u === FILE) { asked++; if (override === '404') { r.writeHead(404); r.end(); return; } if (override) { r.writeHead(200, { 'content-type': 'application/json' }); r.end(override); return; } }
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(fs.readFileSync(f));
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
async function open(width, beta = true) {
  const ctx = await browser.newContext({ viewport: { width, height: 900 } }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.route(/^https?:\/\/(?!localhost)/, rt => { const u = new URL(rt.request().url());   // as check_watch_2028.mjs
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFFLINE ? rt.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : rt.continue();
    return rt.fulfill({ status: 404, body: '' }); });
  await page.goto(`http://localhost:${PORT}/prospects.html`); await ready(page);
  if (beta) { await tab(page, 'beta'); await page.waitForSelector('#btRows tr', { timeout: 15000 }); }
  return { ctx, page, errs };
}
async function ready(page) {
  if (OFFLINE && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  await page.waitForFunction(() => document.querySelectorAll('#prNlTabs button').length > 0 && /\d+ prospects/.test(document.body.innerText), null, { timeout: 30000 }); await sleep(500);
}
const tab = (page, k) => page.evaluate(x => { const b = [...document.querySelectorAll('#prNlTabs button')].find(e => ({ board: /^Prospect board/, tiers: /^Tier track/, beta: /2\.0 Beta/ })[x].test(e.textContent.trim())); if (!b) throw new Error('no ' + x + ' tab'); b.click(); }, k);
const styled = () => sleep(OFFLINE ? 30 : 400);   // Tailwind's CDN script styles new markup a moment after it lands
const pick = async (page, p) => { await page.click(`#beta [data-btp="${p}"]`); await styled(); };
const shown = page => page.evaluate(() => [...document.querySelector('main').children].filter(e => e.getClientRects().length).map(e => e.id || e.tagName + (e.querySelector('#tierRec, #tierMatrix') ? ':tiers' : '')));
const set = (page, sel, v) => page.evaluate(([s, x]) => { const e = document.querySelector(s); e.value = x; e.dispatchEvent(new Event(e.tagName === 'SELECT' ? 'change' : 'input', { bubbles: true })); }, [sel, v]);
const all = page => page.evaluate(() => { const b = document.getElementById('btMore'); if (!b.hidden && /all/.test(b.textContent)) b.click(); });
const read = page => page.$$eval('#btRows tr.bt-row', trs => trs.map(t => { const c = k => { const e = t.querySelector(`[data-c="${k}"]`); return e ? e.innerText.replace(/\s+/g, ' ').trim() : ''; }, w = [...t.querySelectorAll('[data-c="odds"] [role="img"]')];
  return { id: t.dataset.id, name: t.querySelector('.bt-name').childNodes[1].textContent.trim(), sub: t.querySelector('.bt-name span:last-child').textContent, vs: t.querySelector('.bt-vs').innerText.replace(/\s+/g, ' ').trim(), pos: t.querySelector('[data-c="pos"]').textContent.trim(), tier: c('tier'), odds: c('odds'), label: w.map(e => e.getAttribute('aria-label') || '').join(' '), b2: c('b2'), pick: c('pick'), res: c('res') }; }));
const cellCheck = (p, r, g, mix) => { const V = D.pos[p], e = [], past = r.yr < D.season, lvl = r.b2s == null ? -1 : r.b2s >= V.head ? 2 : r.b2s >= V.second ? 1 : 0;
  if (g.name !== r.n) e.push('name'); if (g.tier !== r.tier) e.push('tier'); if (g.pos !== p) e.push('pos ' + g.pos); if (g.sub !== r.sc + (past || mix ? ` · ${r.yr} class` : '')) e.push('school ' + g.sub);
  { const w = `Ours ${p}${r.us} · ${past ? 'Draft' : 'Board'} ${p}${r.dk} ${r.up ? `${r.up > 0 ? '▲' : '▼'}${Math.abs(r.up)}` : 'same'}`; if (g.vs !== w) e.push(`order "${g.vs}" not "${w}"`); }
  if (!g.odds.includes(`Any year ${V.head}+ ${fl(r.any)}%`)) e.push('any ' + g.odds);
  const h = fl(r.h), s = Math.max(h, fl(r.s)), want = `Hit (${V.head}+ PPG) ${h}%, Starter only (${V.second}–${V.head} PPG) ${s - h}%, Bust (under ${V.second} PPG) ${100 - s}%`; if (g.label !== want) e.push(`bar "${g.label}" not "${want}"`);
  if (!g.b2.includes(r.pb.toFixed(1) + ' PPG')) e.push('projected ' + g.b2); if (!g.pick.startsWith('#' + r.pk + ' ') || !g.pick.includes(past ? `Rd ${r.rd} · ${r.yr}` : 'projected')) e.push('pick ' + g.pick);
  const pill = !past ? '' : lvl < 0 ? 'In progress' : `${['Bust', `Starter (${V.second}+)`, `Hit (${V.head}+)`][lvl]} · ${f1(r.b2s)} PPG`; if (!(pill ? g.res.startsWith(pill) : g.res === '')) e.push(`result "${g.res}" not "${pill}"`);
  if (lvl >= 0 && !(r.bs ? g.res.includes(`Best season ${f1(r.bs)} in ${r.bsy}`) : g.res.includes('No 8-game season'))) e.push('best season ' + g.res); return e; };

// ---------------------------------------------------------------- B. the tab
asked = 0;
{
  const { ctx, page, errs } = await open(1280, false);
  const tabs = await page.$$eval('#prNlTabs button', b => b.map(e => e.textContent.trim()));
  ok('B. three tabs, the beta last', tabs.length === 3 && /^Prospect board/.test(tabs[0]) && /^Tier track records/.test(tabs[1]) && tabs[2] === 'Prospects 2.0 Beta', tabs);
  if (!tabs.some(t => /2\.0 Beta/.test(t))) { console.log(`\n${pass} passed, ${fail + 1} failed`); process.exit(1); }
  ok('B. the file isn\'t fetched until the tab opens', asked === 0, asked);
  const board = await shown(page); await tab(page, 'tiers'); await sleep(200); const tiers = await shown(page);
  await tab(page, 'beta'); await page.waitForSelector('#btRows tr'); const beta = await shown(page);
  ok('B. the beta tab shows only the header, the tabs and its own section', beta.length === 3 && beta.includes('beta') && beta.includes('prNlTabs'), beta);
  ok('B. the other tabs don\'t show it', !board.includes('beta') && !tiers.includes('beta') && board.length > 2 && tiers.length > 2, [board, tiers]);
  await tab(page, 'board'); await sleep(200); ok('B. back on the board, the same sections as before', (await shown(page)).join() === board.join(), await shown(page));
  await tab(page, 'tiers'); await sleep(200); ok('B. and on Tier track records', (await shown(page)).join() === tiers.join(), await shown(page));
  await tab(page, 'beta'); await sleep(200); for (const p of POS) await pick(page, p); ok('B. fetched once, through four positions', asked === 1, asked);
  await page.reload(); await ready(page); await page.waitForSelector('#btRows tr', { timeout: 15000 }); ok('B. a reload opens on the beta again', (await shown(page)).includes('beta'));
  ok('B. no page errors', !errs.length, errs); await ctx.close();
}

// ---------------------------------------------------------------- C-F, one desktop page for each position
for (const p of POS) {
  const { ctx, page, errs } = await open(1280), V = D.pos[p], Rp = R[p], [many, one, two, proj] = WORDS[p]; await pick(page, p);
  ok(`C. ${p}: its button is the pressed one and has the focus`, await page.evaluate(x => { const b = [...document.querySelectorAll('#beta [data-btp]')]; return b.map(e => e.dataset.btp).join() === 'ALL,QB,RB,WR,TE' && b.filter(e => e.getAttribute('aria-pressed') === 'true').map(e => e.dataset.btp).join() === x && document.activeElement.dataset.btp === x; }, p));
  const menu = await page.$$eval('#btCls option', o => o.map(e => [e.value, e.disabled, e.textContent])), want = [...new Set([...Rp.map(r => r.yr), ...D.held])].sort((a, b) => b - a);
  ok(`C. ${p}: the menu: All classes, Pick classes, then ${want.length} classes, newest first, only 2024 disabled`, menu.map(m => m[0]).join() === ['all', 'pick', ...want].join() && menu[0][2] === 'All classes' && menu[1][2] === 'Pick classes…' && menu.filter(m => m[1]).map(m => m[0]).join() === '2024', menu);
  let seen = 0, bad = [];
  for (const y of want.filter(x => !D.held.includes(x))) { await set(page, '#btCls', String(y)); await all(page); const g = await read(page), rs = Rp.filter(r => r.yr === y), M = new Map(rs.map(r => [key(r), r]));
    if (g.length !== rs.length || g.some(x => !M.has(x.id))) bad.push(`${y}: ${g.length} rows, ${rs.length} in the file`); g.forEach(x => { seen++; const e = M.has(x.id) ? cellCheck(p, M.get(x.id), x) : ['unknown']; if (e.length) bad.push(`${x.id} ${e.join('; ')}`); }); }
  ok(`C. ${p}: all ${Rp.length} rows match the file, cell by cell`, seen === Rp.length && !bad.length, bad.slice(0, 4));
  if (p === 'WR') { await set(page, '#btCls', '2023'); await all(page); const add = (await read(page)).find(x => x.name === 'Jordan Addison'); ok('C. a 13.98 best two is a Starter shown as 13.9, not a Hit or a 14.0', add && add.res.startsWith('Starter (12+) · 13.9'), add); }
  const txt = await page.evaluate(() => document.getElementById('beta').textContent), mine = new Set(Rp.map(r => r.n));
  ok(`C. none of the ${NAMES24[p].length} ${many} of 2024 is on the tab`, !NAMES24[p].some(n => txt.includes(n) && !mine.has(n)), NAMES24[p].filter(n => txt.includes(n)));

  // D. sorts, filters, search, Show all
  const y0 = 2017, g0 = Rp.filter(r => r.yr === y0), first = {}; await set(page, '#btCls', String(y0)); await all(page);
  { const g = await read(page), v = g.map(x => g0.find(r => key(r) === x.id).x); ok(`D. ${p}: the list opens in our order, best first`, await page.$eval('#btSort', e => e.value === 'x' && e.options[0].value === 'x') && v.length === g0.length && v.every((x, i) => !i || v[i - 1] >= x), v.slice(0, 8)); }
  for (const k of ['x', 'up', 'pb', 'pk', 'b2s', 'h']) for (const turn of [0, 1]) { await page.click(`#beta [data-btk="${k}"]`); await sleep(40); const ids = (await read(page)).map(x => x.id), v = ids.map(i => g0.find(r => key(r) === i)[k]), up = v.every((x, i) => !i || v[i - 1] <= x), dn = v.every((x, i) => !i || v[i - 1] >= x);
    if (!turn) first[k] = up; ok(`D. ${p}: sort by ${k}, click ${turn + 1}: all ${ids.length} rows, ${up ? 'rising' : dn ? 'falling' : 'out of order'}${turn ? ', turned round' : ''}`, ids.length === g0.length && up !== dn && (!turn || up !== first[k]), v.slice(0, 8)); }
  for (const t of V.tiers) { const y = [...new Set(Rp.filter(r => r.tier === t.name).map(r => r.yr))].sort()[2]; await set(page, '#btCls', String(y)); await set(page, '#btTier', t.name); await all(page); const g = await read(page), n = Rp.filter(r => r.yr === y && r.tier === t.name).length; ok(`D. ${p}: ${t.name} filter, ${y}: ${n}`, g.length === n && g.every(x => x.tier === t.name) && n > 0, g.length); }
  await set(page, '#btTier', ''); await set(page, '#btCls', '2027');
  for (const q of { QB: ['Lamar', 'c.j. stroud'], RB: ["mccaffrey", "D'Andre"], WR: ["ja'marr", 'JAMARR CHASE', 'smith-njigba'], TE: ['kelce', "tre' mc"] }[p]) { await set(page, '#btQ', q); await all(page); const g = await read(page), n = Rp.filter(r => nn(r.n).includes(nn(q))); ok(`D. ${p}: search "${q}" reaches every class`, g.length === n.length && n.length > 0, g.map(x => x.name)); }
  await set(page, '#btQ', 'zzzz'); const none = await page.$eval('#btRows', e => e.textContent); ok(`D. ${p}: no match says so and mentions the held class`, none.startsWith(`No ${one} matches. The 2024 class`), none);
  const [q2, p2] = p === 'RB' ? ['Mahomes', 'QB'] : ['Bijan Robinson', 'RB']; await set(page, '#btQ', q2); const hint = await page.$eval('#btRows', e => e.textContent); ok(`D. ${p}: "${q2}" points to ${p2}`, hint.startsWith(`No ${one} matches, but there’s a match under ${p2}. The`), hint);
  const only24 = NAMES24[p].find(n => !POS.some(x => R[x].some(r => nn(r.n).includes(nn(n))))); await set(page, '#btQ', only24); const h24 = await page.$eval('#btRows', e => e.textContent); ok(`D. ${p}: a 2024 player isn't found`, !(await read(page)).length && /^No .* matches\. The/.test(h24), h24);
  const big = [...new Set(Rp.map(r => r.yr))].map(y => [y, Rp.filter(r => r.yr === y).length]).sort((a, b) => b[1] - a[1])[0]; await set(page, '#btQ', ''); await set(page, '#btCls', String(big[0])); let g = await read(page); const more = () => page.$eval('#btMore', e => [e.hidden, e.textContent]);
  ok(`D. ${p}: 12 of ${big[1]} in ${big[0]} until Show all`, big[1] > 12 && g.length === 12 && (await more())[1] === `Show all ${big[1]}`, [g.length, await more()]); await page.click('#btMore'); g = await read(page); ok(`D. ${p}: Show all, then Show fewer`, g.length === big[1] && (await more())[1] === 'Show fewer'); await page.click('#btMore'); ok(`D. ${p}: back to 12`, (await read(page)).length === 12);

  // E. the opened rows: a finished class and the 2027 board
  bad = []; let opened = 0;
  for (const y of [2023, 2025, 2027]) { await set(page, '#btCls', String(y)); await all(page);
    for (const r of Rp.filter(x => x.yr === y)) { const id = key(r); opened++; await page.click(`#btRows [data-bt="${id}"]`); const f = await page.$$eval('#btRows .bt-more dl > div', d => d.map(e => [e.querySelector('dt').textContent, e.querySelector('dd').textContent]));
      const w = [[`Draft slot alone, ${V.head}+`, `${fl(r.slot)}%`], ...(p === 'QB' ? [] : [[`Live board today, ${LIVE[p][1]}`, `${fl(r.now)}% · ${r.nt}`]]), [`Starter, ${V.second}+`, `${fl(Math.max(r.s, r.h))}%`], [`Top tier, ${V.top}+`, `${fl(r.t)}%`], ...FACTS[p](r)];
      if (JSON.stringify(f) !== JSON.stringify(w)) bad.push(`${r.n}: ${JSON.stringify(f)} not ${JSON.stringify(w)}`); const foc = await page.evaluate(() => document.activeElement && document.activeElement.dataset.bt); if (foc !== id) bad.push(`${r.n}: focus on ${foc}`); await page.click(`#btRows [data-bt="${id}"]`); } }
  ok(`E. ${p}: all ${opened} rows of 2023, 2025 and 2027 open to the file's facts and keep focus`, opened > 20 && !bad.length, bad.slice(0, 3)); ok(`E. ${p}: and close`, !(await page.$$('#btRows .bt-more')).length);

  // F. the matrix, the AUC table and the position's words
  const M = await page.$$eval('#btHeat tr', t => t.map(r => ({ tier: r.dataset.tier, cells: [...r.querySelectorAll('td[data-m]')].map(c => c.textContent), titles: [...r.querySelectorAll('td[data-m]')].map(c => c.title), marks: [...r.querySelectorAll('td[data-m]')].map(c => c.dataset.m), head: r.querySelector('.bt-t').innerText.replace(/\s+/g, ' ') })));
  const pct = (k, n) => { const x = 100 * k / n, r = Math.round(x); return `${x > 0 && r === 0 ? 1 : x < 100 && r === 100 ? 99 : r}%`; };
  V.matrix.forEach((m, i) => { const t = V.tiers[i], cut = t.max >= 100 ? `≥${t.min}%` : t.min === 0 ? `<${t.max}%` : `${t.min}–${t.max}%`; ok(`F. ${p} ${m.tier}: twelve cells, the cut and the counts match the file`, M[i].tier === m.tier && t.name === m.tier && M[i].cells.join() === [...m.b2s, ...m.any].map(k => pct(k, m.n)).join() && M[i].titles.join() === [...m.b2s, ...m.any].map(k => `${k} of ${m.n}`).join() && M[i].marks.join() === [...V.marks, ...V.marks].map(x => x + '+').join() && M[i].head.includes(cut) && M[i].head.includes(`${m.b2s[V.marks.indexOf(V.head)]}/${m.n}`) && /small sample/.test(M[i].head) === m.n < 15 && (M[i].head.match(/\d+ in '\d\d/g) || []).sort().join() === Object.entries(m.now).filter(x => x[1]).map(([y, n]) => `${n} in '${y.slice(2)}`).sort().join() && !D.held.some(y => M[i].head.includes(`in '${String(y).slice(2)}`)), M[i]); });
  const A = await page.$$eval('#btAuc tr', t => t.map(r => [...r.cells].map(c => c.textContent))); ok(`F. ${p}: the AUC table matches the file`, A.length === (p === 'QB' ? 3 : 4) && A[0].slice(1).join() === [V.head + '+', V.second + '+'].join() && (p === 'QB' ? ['b2s', 'slot'] : ['b2s', 'now', 'slot']).every((k, i) => A[i + 1].slice(1).join() === V.grade.auc[k].map(v => v.toFixed(3)).join())
    && A.slice(1).map(r => r[0]).join() === (p === 'QB' ? 'Live model,Draft slot alone' : 'Live model on B2S,Live odds as they are,Draft slot alone'), A);
  const good = await page.$eval('#btGood', e => e.textContent), old = V.grade.older;
  ok(`F. ${p}: says what the model is, and claims no win over the live one`, (p === 'QB' ? /^This is the live quarterback model\./ : /^Retrained on B2S, it puts prospects in about the same order as the live odds do/).test(good) && !/beats|better than the live|undefined|NaN/i.test(good), good);
  // (Dec 22, confirmation pass) it said "slightly better than draft slot alone"; that was against a fitted slot, and against plain draft order it is level (behind it at TE 12+ and WR 12+)
  const lead = V.grade.auc.b2s.map((x, i) => x - V.grade.auc.slot[i]); if (p !== 'QB') ok(`F. ${p}: says it orders prospects about as draft slot does, which the table bears out (${lead.map(x => (x > 0 ? '+' : '') + x.toFixed(3)).join(', ')})`, good.includes('about the same order as the live odds do, and as draft slot alone does.') && !/better one than draft slot/.test(good) && lead.every(x => Math.abs(x) < .02), [good, lead]);
  ok(`F. ${p}: and gives its top tier's record on the older classes (${old.hits} of ${old.n}, draft slot ${old.slot})`, good.endsWith(`From the 2005–2010 classes, which it never learned from, ${old.hits} of its ${old.n} ${V.tiers[0].name}s hit, against ${old.slot} of the top ${old.n} by draft slot.`), good);
  const say = await page.evaluate(() => document.getElementById('beta').innerText), heads = await page.$$eval('#beta table thead', t => t.map(e => e.textContent.replace(/\s+/g, ' ')).join(' | '));
  ok(`F. ${p}: its own words (${two}; ${proj}; ${V.grade.n} drafted ${many})`, heads.includes(two) && heads.includes(proj) && say.includes(`(${V.grade.n} drafted ${many})`) && say.includes(`Tier matrix: ${many}`) && say.includes(`How does the ${p} model do`) && (p === 'QB') === say.includes('6-point passing touchdowns') && (p === 'TE') === say.includes('1.5 points a catch'), heads);
  { const o = V.grade.order, d = await page.$eval('#btDraft', e => e.textContent), pc = x => `${(100 * x).toFixed(1)}%`; ok(`F. ${p}: our order against the draft's, from the file, and no lead is claimed`, d.includes(`Our order had the better one higher ${pc(o.ours)} of the time, and draft order ${pc(o.draft)}`) && d.includes(`Ours was ahead in ${o.better} of ${o.classes} classes.`) && d.includes(o.lo > 0 ? 'call it about level with the draft until a new class says otherwise' : 'call it level with the draft') && d.includes(`${o.hits} ${many} hit: our top ${o.hits} had ${o.top} of them, the first ${o.hits} drafted had ${o.first}.`) && say.includes(`The list opens in our order: his odds at every mark from ${V.marks[0]}+ to ${V.marks[5]}+, added up.`), d); }
  ok(`F. ${p}: says it's a side test, that the odds run lower, and whose rules score a result`, say.includes('This is a side test, not a preview of the board’s next update.') && say.includes('The other three run lower here') && say.includes('scored at the position he was drafted at'));
  if (p !== 'QB') { const cur = Rp.filter(r => r.yr >= 2025), low = Rp.filter(r => r.h < r.now); ok(`F. ${p}: and the odds do run lower: all ${cur.length} players of 2025 on, ${low.length} of ${Rp.length} overall`, cur.every(r => r.h < r.now) && low.length > .9 * Rp.length, cur.filter(r => r.h >= r.now).map(r => r.n)); }
  ok(`C-F. ${p}: no "NaN", "undefined" or "null" on the tab`, !/\bNaN\b|undefined|\bnull\b/.test(say)); ok(`C-F. ${p}: no page errors`, !errs.length, errs); await ctx.close();
}

// ---------------------------------------------------------------- Q. All: the four positions in one list (Dec 22, owner)
{
  const { ctx, page, errs } = await open(1280), A = POS.flatMap(p => R[p].map(r => ({ ...r, p }))), M = new Map(A.map(r => [key(r), r])), N = A.length, yrs = [...new Set(A.map(r => r.yr))].sort((a, b) => b - a), fin = yrs.filter(y => y <= D.done);
  const count = () => page.$eval('#btCount', e => e.textContent), more = () => page.$eval('#btMore', e => e.hidden ? '' : e.textContent), grow = async () => { for (let i = 0; i < 40 && /^Show (all|\d)/.test(await more()); i++) await page.click('#btMore'); }, of = y => A.filter(r => r.yr === y);
  const by = (x, mix) => { const r = M.get(x.id); return r ? cellCheck(r.p, r, x, mix).concat(x.b2.endsWith(r.p === 'QB' ? 'best season' : 'best 2') ? [] : ['b2 words ' + x.b2]) : ['unknown']; };
  ok('Q. no two players share a year and pick, so a mixed list can\'t open two rows at once', M.size === N, N - M.size);
  // one class at a time
  let seen = 0; const bad = [], taps = [];
  for (const y of yrs) { await set(page, '#btCls', String(y)); taps.push([of(y).length, await more()]); await grow(); const g = await read(page); seen += g.length; if (g.length !== of(y).length || new Set(g.map(x => x.id)).size !== g.length) bad.push(`${y}: ${g.length} rows`); g.forEach(x => { const e = by(x); if (e.length) bad.push(`${x.id} ${e.join('; ')}`); });
    const w = y === D.season ? `${g.length} of ${g.length} on the ${y} board` : `${g.length} of ${g.length} drafted prospects in ${y}`; if ((await count()) !== w) bad.push(`${y}: "${await count()}" not "${w}"`); }
  ok(`Q. every class: all ${N} rows once, cell by cell, by his own position's marks`, seen === N && !bad.length, bad.slice(0, 4));
  ok(`Q. a whole class is one tap away (${Math.min(...taps.map(t => t[0]))} to ${Math.max(...taps.map(t => t[0]))} players)`, taps.every(([n, t]) => t === `Show all ${n}`), taps.filter(([n, t]) => t !== `Show all ${n}`));
  // the board: best odds first whatever the position, and the other sorts
  await set(page, '#btCls', String(D.season)); await grow(); let g = await read(page); const best = of(D.season).sort((a, b) => b.h - a.h || a.pk - b.pk); ok(`Q. the ${D.season} board, best odds first, positions mixed (${g.slice(0, 6).map(x => x.pos).join(', ')})`, g.map(x => x.id).join() === best.map(key).join() && new Set(g.slice(0, 12).map(x => x.pos)).size === 4, g.slice(0, 6).map(x => x.name));
  await set(page, '#btSort', 'pk'); ok('Q. draft pick: the consensus order across positions', (await read(page)).map(x => x.id).join() === of(D.season).sort((a, b) => a.pk - b.pk).map(key).join());
  // every class
  await set(page, '#btCls', 'all'); const first = await more(); await grow(); g = await read(page); const b2 = g.map(x => by(x, true)).filter(e => e.length); ok(`Q. all classes: 50 more at a time to all ${N}, cell by cell`, first === `Show 50 more (12 of ${N} shown)` && g.length === N && new Set(g.map(x => x.id)).size === N && !b2.length && (await count()) === `${N} of ${N} prospects, all classes but 2024`, [first, g.length, b2.slice(0, 3)]);
  ok('Q. All has no "Our order": points don\'t compare across positions', !(await page.$('#beta [data-btk="x"]')) && !(await page.$('#btSort [value="x"]')) && /This list opens on the odds, because points don’t compare across positions\./.test(await page.$eval('#beta', e => e.textContent)));
  for (const k of ['up', 'pb', 'pk', 'b2s', 'h']) { const dirs = []; for (const turn of [0, 1]) { await page.click(`#beta [data-btk="${k}"]`); const v = (await read(page)).map(x => M.get(x.id)[k]), z = v.findIndex(x => x == null), a = z < 0 ? v : v.slice(0, z), up = a.every((x, i) => !i || a[i - 1] <= x), dn = a.every((x, i) => !i || a[i - 1] >= x); dirs.push(v.length === N && (z < 0 || v.slice(z).every(x => x == null)) && up !== dn ? (up ? 'up' : 'down') : 'broken'); } ok(`Q. sort by ${k} goes both ways across positions`, dirs.sort().join() === 'down,up', dirs); }
  const tiers = await page.$$eval('#btTier option', o => o.slice(1).map(e => e.textContent)); ok('Q. the tier menu is every position\'s tiers, best first', tiers.join() === 'Blue Chip,Cornerstone,Contributor,Upside,Longshot', tiers); await set(page, '#btSort', 'h');
  for (const t of tiers) { await set(page, '#btTier', t); await grow(); g = await read(page); const q = A.filter(r => r.tier === t); ok(`Q. ${t}: ${q.length}, from ${[...new Set(q.map(r => r.p))].join(', ')}`, g.length === q.length && g.every(x => x.tier === t) && new Set(g.map(x => x.pos)).size === POS.filter(p => D.pos[p].tiers.some(z => z.name === t)).length, g.length); } await set(page, '#btTier', '');
  await page.click('#btPick, #btCls', { trial: true }).catch(() => {}); await set(page, '#btCls', 'pick'); await page.click('#btPick [data-cp="done"]'); ok(`Q. With results: the ${fin.length} finished classes of every position`, (await count()) === `${A.filter(r => fin.includes(r.yr)).length} of ${A.filter(r => fin.includes(r.yr)).length} prospects, classes ${fin[fin.length - 1]}–${fin[0]}`, await count());
  await set(page, '#btQ', 'williams'); await grow(); g = await read(page); const wl = A.filter(r => nn(r.n).includes('williams')); ok(`Q. a search covers every position (${wl.length} named Williams, ${new Set(wl.map(r => r.p)).size} positions)`, g.length === wl.length && new Set(g.map(x => x.pos)).size === new Set(wl.map(r => r.p)).size && new Set(wl.map(r => r.p)).size > 1, g.map(x => x.name));
  await set(page, '#btQ', 'zzzz'); const none = await page.$eval('#btRows', e => e.textContent); ok('Q. no match says so', none.startsWith('No prospect matches. The 2024 class'), none); await set(page, '#btQ', '');
  // opened rows: his own position's facts
  const e2 = []; let opened = 0; for (const y of [2023, D.season]) { await set(page, '#btCls', String(y)); await grow(); for (const r of of(y)) { const V = D.pos[r.p], id = key(r); opened++; await page.click(`#btRows [data-bt="${id}"]`); const f = await page.$$eval('#btRows .bt-more dl > div', d => d.map(e => [e.querySelector('dt').textContent, e.querySelector('dd').textContent]));
    const w = [[`Draft slot alone, ${V.head}+`, `${fl(r.slot)}%`], ...(r.p === 'QB' ? [] : [[`Live board today, ${LIVE[r.p][1]}`, `${fl(r.now)}% · ${r.nt}`]]), [`Starter, ${V.second}+`, `${fl(Math.max(r.s, r.h))}%`], [`Top tier, ${V.top}+`, `${fl(r.t)}%`], ...FACTS[r.p](r)]; if (JSON.stringify(f) !== JSON.stringify(w)) e2.push(`${r.n}: ${JSON.stringify(f)}`); await page.click(`#btRows [data-bt="${id}"]`); } }
  ok(`Q. all ${opened} opened rows of 2023 and ${D.season} say what his own position's list says`, opened > 100 && !e2.length, e2.slice(0, 2));
  // the card under the list
  const tb = await page.$$eval('#btMarks tbody tr', t => t.map(r => [...r.cells].map(c => c.textContent.trim()))); const hitBy = p => { const L = A.filter(r => r.p === p && r.yr <= D.done && r.b2s != null), k = L.filter(r => r.b2s >= MARKS[p][0]).length; return `${Math.round(100 * k / L.length)}%${k} of ${L.length}`; };
  ok('Q. what counts as a hit: each position\'s mark, how many players have reached it (counted again from their results) and where Blue Chip starts', tb.length === 4 && POS.every((p, i) => tb[i][2] === hitBy(p) && tb[i][0] === p && tb[i][1].includes(`${MARKS[p][0]}+ points a game`) && (p === 'QB') === /^One season/.test(tb[i][1]) && (p === 'TE') === /1\.5 a catch/.test(tb[i][1]) && tb[i][3] === `${CUT[p]}%`), [tb, POS.map(hitBy)]);
  { const r = Object.fromEntries(POS.map(p => [p, parseInt(hitBy(p), 10)])), t25 = [...A].sort((a, b) => b.h - a.h).slice(0, 25).filter(r => r.p === 'QB' || r.p === 'RB').length; ok(`Q. and its sentence holds: quarterbacks and backs have hit more often, and are ${t25} of the top 25 by odds over every class`, Math.min(r.QB, r.RB) > Math.max(r.WR, r.TE) && t25 > 18 && /quarterbacks and running backs reached theirs more often/.test(await page.evaluate(() => document.getElementById('beta').innerText)), [r, t25]); }
  const say = await page.evaluate(() => document.getElementById('beta').innerText); ok('Q. no tier matrix, no model record and no single mark on All; the notes still say whose rules score a result', !/Tier matrix|How does the/.test(say) && !(await page.$('#btHeat, #btAuc')) && say.includes('his chance of a hit at his own position') && say.includes('scored at the position he was drafted at') && say.includes('receivers’ ages are estimated') && !/averaging \d+\+ PPR/.test(say));
  ok('Q. no "NaN", "undefined" or "null", no page errors', !/\bNaN\b|undefined|\bnull\b/.test(say) && !errs.length, errs); await ctx.close();
}

// ---------------------------------------------------------------- P. the position switch
{
  const { ctx, page, errs } = await open(1280); const state = () => page.evaluate(() => [document.getElementById('btCls').value, document.getElementById('btTier').value, document.getElementById('btSort').value, document.getElementById('btQ').value, document.querySelectorAll('.bt-more').length].join('|'));
  ok('P. opens on All, the 2027 class, best odds first', (await state()) === '2027||h||0' && await page.$eval('[data-btp="ALL"]', e => e.getAttribute('aria-pressed') === 'true' && e.textContent === 'All'), await state());
  await set(page, '#btTier', 'Contributor'); await pick(page, 'TE'); const lost = await state(); await pick(page, 'ALL'); await set(page, '#btTier', 'Upside'); await pick(page, 'QB'); ok('P. from All, a tier the position doesn\'t have goes back to All tiers and one it has stays', lost === '2027||x||0' && (await state()) === '2027|Upside|x||0', [lost, await state()]); await pick(page, 'WR'); await set(page, '#btTier', '');
  await set(page, '#btCls', '2020'); await set(page, '#btTier', 'Cornerstone'); await set(page, '#btSort', 'pk'); await page.click('#btRows [data-bt]'); const before = await state();
  await pick(page, 'RB'); ok('P. a switch keeps the class and the tier, and clears the sort and the open row', before === '2020|Cornerstone|pk||1' && (await state()) === '2020|Cornerstone|x||0' && (await read(page)).every(x => x.pos === 'RB' && x.tier === 'Cornerstone' && x.id.startsWith('2020-')), [before, await state()]);
  await set(page, '#btCls', 'all'); await set(page, '#btTier', 'Contributor'); const c1 = await state(); await pick(page, 'WR'); const c2 = await state(); await pick(page, 'TE'); ok('P. all classes stay picked; a tier the next position doesn\'t have goes back to All tiers', c1 === 'all|Contributor|x||0' && c2 === c1 && (await state()) === 'all||x||0' && (await page.$eval('#btCount', e => e.textContent)) === `${R.TE.length} of ${R.TE.length} tight ends, all classes but 2024` && !D.pos.TE.tiers.some(t => t.name === 'Contributor'), [c1, c2, await state(), await page.$eval('#btCount', e => e.textContent)]); await pick(page, 'RB');
  await set(page, '#btQ', 'williams'); const n = p => R[p].filter(r => nn(r.n).includes('williams')).length; for (const p of ['WR', 'TE', 'QB', 'RB']) { await pick(page, p); await all(page); const g = await read(page); ok(`P. the search follows to ${p}: ${n(p)} named Williams`, g.length === n(p) && g.every(x => x.pos === p && /williams/i.test(x.name)), g.map(x => x.name)); }
  await set(page, '#btQ', '<b>"x'); await pick(page, 'WR'); ok('P. a search with markup survives the switch as text', (await page.$eval('#btQ', e => e.value)) === '<b>"x' && !(await page.$('#beta b:not(.pr-dot)')), await page.$eval('#btQ', e => e.value));
  ok('P. no page errors', !errs.length, errs); await ctx.close();
}

// ---------------------------------------------------------------- K. all classes at once, and any set of them
for (const p of POS) {
  const { ctx, page, errs } = await open(1280), V = D.pos[p], Rp = R[p], N = Rp.length, many = WORDS[p][0], M = new Map(Rp.map(r => [key(r), r])), yrs = [...new Set(Rp.map(r => r.yr))].sort((a, b) => b - a), fin = yrs.filter(y => y <= D.done); await pick(page, p);
  const count = () => page.$eval('#btCount', e => e.textContent), more = () => page.$eval('#btMore', e => e.hidden ? '' : e.textContent), btn = async k => { await page.click(`#btPick [data-cp="${k}"]`); return page.evaluate(x => document.activeElement?.dataset.cp === x, String(k)); }, on = () => page.$$eval('#btPick [aria-pressed="true"]', b => b.map(e => +e.textContent)), label = () => page.$eval('#btCls', e => e.selectedOptions[0].textContent);
  const grow = async () => { const s = []; for (let i = 0; i < 30; i++) { s.push([await page.$$eval('#btRows tr.bt-row', t => t.length), await more()]); if (!/^Show (all|\d)/.test(s[s.length - 1][1])) break; await page.click('#btMore'); } return s; }, rowsOf = ys => Rp.filter(r => ys.includes(r.yr)), isSet = async ys => { await grow(); const g = await read(page), w = rowsOf(ys); return g.length === w.length && g.every(x => ys.includes(+x.id.slice(0, 4))) && new Set(g.map(x => x.id)).size === w.length; };
  // all of them
  await set(page, '#btQ', 'smith'); await set(page, '#btCls', 'all'); const s = await grow(), w = []; for (let n = 12; ; n = Math.min(n + 50, N)) { w.push([n, n < N ? `Show ${Math.min(50, N - n)} more (${n} of ${N} shown)` : 'Show fewer']); if (n >= N) break; }
  ok(`K. ${p}: All classes clears a search and draws 12 rows, then 50 more at a time (${s.map(x => x[0]).join(', ')})`, JSON.stringify(s) === JSON.stringify(w) && (await page.$eval('#btQ', e => e.value)) === '', s);
  let g = await read(page), bad = g.map(x => M.has(x.id) ? [x.id, ...cellCheck(p, M.get(x.id), x, true)] : [x.id, 'unknown']).filter(e => e.length > 1); ok(`K. ${p}: every row of the file once (${N}), none of 2024, cell by cell, each with his class`, g.length === N && new Set(g.map(x => x.id)).size === N && !g.some(x => D.held.includes(+x.id.slice(0, 4))) && !bad.length, bad.slice(0, 3)); ok(`K. ${p}: the count says so`, (await count()) === `${N} of ${N} ${many}, all classes but 2024`, await count());
  for (const k of ['x', 'up', 'pb', 'pk', 'b2s', 'h']) { const dirs = []; for (const turn of [0, 1]) { await page.click(`#beta [data-btk="${k}"]`); const v = (await read(page)).map(x => M.get(x.id)[k]), z = v.findIndex(x => x == null), a = z < 0 ? v : v.slice(0, z), up = a.every((x, i) => !i || a[i - 1] <= x), dn = a.every((x, i) => !i || a[i - 1] >= x); dirs.push(v.length === N && (z < 0 || v.slice(z).every(x => x == null)) && up !== dn ? (up ? 'up' : 'down') : 'broken'); } ok(`K. ${p}: across every class, sort by ${k} goes both ways${k === 'b2s' ? ', the unfinished last either way' : ''}`, dirs.sort().join() === 'down,up', dirs); }
  await set(page, '#btSort', 'h'); for (const t of V.tiers) { await set(page, '#btTier', t.name); await grow(); g = await read(page); const q = Rp.filter(r => r.tier === t.name).sort((a, b) => b.h - a.h || a.pk - b.pk); ok(`K. ${p}: every ${t.name} of every class, best odds first: ${q.length}, from ${new Set(q.map(r => r.yr)).size} classes`, q.length > 0 && g.every((x, i) => x.tier === t.name && M.get(x.id).h === q[i].h) && g.length === q.length && new Set(g.map(x => x.id)).size === q.length && (await count()) === `${q.length} of ${N} ${many}, all classes but 2024`, [g.length, await count()]); } await set(page, '#btTier', '');
  // any set of them
  await set(page, '#btCls', '2020'); await set(page, '#btCls', 'pick'); ok(`K. ${p}: Pick classes starts from the class on screen, with a button for every class and only 2024's dead`, (await on()).join() === '2020' && (await label()) === '1 class' && (await isSet([2020])) && (await count()) === `${rowsOf([2020]).length} of ${rowsOf([2020]).length} ${many}, class 2020` && await page.$$eval('#btPick [data-cp]', (b, y) => b.map(e => e.dataset.cp).join() === ['all', 'done', 'none', ...y].join() && b.filter(e => e.disabled).map(e => e.dataset.cp).join() === '2024' && !b.find(e => e.dataset.cp === '2024').hasAttribute('aria-pressed'), [...yrs, ...D.held].sort((a, b) => b - a)), [await on(), await label(), await count()]);
  const f1_ = await btn(2018), f2_ = await btn(2015); await page.evaluate(() => document.querySelector('#btPick [data-cp="2024"]').click()); ok(`K. ${p}: two more classes join it, the buttons keep focus, 2024's does nothing`, f1_ && f2_ && (await on()).join() === '2020,2018,2015' && (await label()) === '3 classes' && (await isSet([2015, 2018, 2020])) && (await count()).endsWith(` ${many}, classes 2015, 2018, 2020`), [f1_, f2_, await on(), await count()]);
  await btn(2018); ok(`K. ${p}: a second tap takes a class out`, (await on()).join() === '2020,2015' && (await isSet([2015, 2020])) && (await count()).endsWith(', classes 2015, 2020'), await count());
  const low = V.tiers[V.tiers.length - 1].name, both = rowsOf([2015, 2020]), tn = both.filter(r => r.tier === low).length; await set(page, '#btTier', low); await grow(); g = await read(page); ok(`K. ${p}: a tier filters the picked classes (${tn} ${low}s)`, tn > 0 && tn < both.length && g.length === tn && g.every(x => x.tier === low) && (await count()) === `${tn} of ${both.length} ${many}, classes 2015, 2020`, await count()); await set(page, '#btTier', '');
  await btn('done'); const d1 = (await on()).join() === fin.join() && (await isSet(fin)) && (await count()) === `${rowsOf(fin).length} of ${rowsOf(fin).length} ${many}, classes ${fin[fin.length - 1]}–${fin[0]}`; await btn(2015); ok(`K. ${p}: With results is the ${fin.length} finished classes, and one can come out again`, d1 && fin.length > 4 && (await isSet(fin.filter(y => y !== 2015))) && (await label()) === `${fin.length - 1} classes` && (await count()).endsWith(`, ${fin.length - 1} classes`), [await on(), await count()]);
  await btn('all'); const a1 = (await on()).join() === yrs.join() && (await isSet(yrs)) && (await count()).endsWith(`, ${yrs.length} classes`); await page.click('#beta [data-btk="b2s"]'); await btn('none'); const n1 = [await on(), (await read(page)).length, await count(), await label(), await more(), await page.$eval('#btRows', e => e.textContent), await page.$eval('#btSort', e => e.value + e.querySelector('[value="b2s"]').disabled)]; ok(`K. ${p}: All picks every class but 2024, and Clear leaves none and says what to do`, a1 && JSON.stringify(n1) === JSON.stringify([[], 0, 'No class picked', '0 classes', '', 'Pick a class above to see its prospects.', 'xtrue']), [a1, n1]);
  await btn(D.season); g = await read(page); ok(`K. ${p}: this board alone shows no Result column, each prospect with his class`, g.length > 5 && g.every(x => x.sub.endsWith(` · ${D.season} class`)) && await page.$eval('.bt-list', e => !e.hasAttribute('data-past') && e.querySelectorAll('thead th')[7].hidden)); await btn(2022); await set(page, '#btCls', '2019'); const one = (await page.$eval('#btPick', e => e.hidden && !e.innerHTML)) && (await isSet([2019])) && (await count()) === `${rowsOf([2019]).length} of ${rowsOf([2019]).length} drafted ${many} in 2019`; await set(page, '#btCls', 'pick'); ok(`K. ${p}: one class puts the buttons away, and Pick classes brings the last set back`, one && (await on()).join() === `${D.season},2022` && (await isSet([D.season, 2022])), [one, await on()]);
  const q0 = { QB: 'jones', RB: 'johnson', WR: 'brown', TE: 'smith' }[p], hit = Rp.filter(r => nn(r.n).includes(q0)); await set(page, '#btQ', q0); await grow(); g = await read(page); ok(`K. ${p}: a search still reaches every class (${hit.length} named ${q0})`, hit.length > 1 && new Set(hit.map(r => r.yr)).size > 1 && g.length === hit.length && g.every(x => x.sub.endsWith(` · ${x.id.slice(0, 4)} class`)) && (await count()) === `${hit.length} found`, g.map(x => x.name)); await btn(2021); ok(`K. ${p}: and changing the classes clears it`, (await page.$eval('#btQ', e => e.value)) === '' && (await isSet([D.season, 2022, 2021])));
  const other = p === 'WR' ? 'RB' : 'WR'; await pick(page, other); ok(`K. ${p}: the picked classes follow to ${other}`, (await on()).join() === `${D.season},2022,2021` && (await label()) === '3 classes' && (await read(page)).every(x => x.pos === other && [D.season, 2022, 2021].includes(+x.id.slice(0, 4))), await on());
  ok(`K. ${p}: no "NaN", "undefined" or "null", no page errors`, !/\bNaN\b|undefined|\bnull\b/.test(await page.$eval('#beta', e => e.innerText)) && !errs.length, errs); await ctx.close();
}

// ---------------------------------------------------------------- G. phones and tablets
for (const w of [390, 340, 800]) {
  const { ctx, page, errs } = await open(w); const wide = async () => { await styled(); return page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); };
  for (const p of POS) {
    await pick(page, p); await set(page, '#btCls', '2027'); await page.click('#btRows [data-bt]'); const a = await wide(); await set(page, '#btCls', '2018'); await all(page); await page.click('#btRows [data-bt]'); const b = await wide();
    ok(`G. ${w} px ${p}: nothing scrolls sideways, rows open or closed`, a <= 0 && b <= 0, [a, b]);
    if (process.env.TW_CSS || !OFFLINE) { const small = await page.$$eval('#beta select, #beta input, #beta button', e => e.filter(x => x.getClientRects().length).map(x => [x.id || x.textContent.slice(0, 20), x.getBoundingClientRect().height]).filter(x => x[1] < 43.5)); ok(`G. ${w} px ${p}: every control is a 44 px target`, !small.length, small.slice(0, 4));
      const cards = await page.$$eval('#btRows tr.bt-row', t => t.slice(0, 5).map(r => getComputedStyle(r).display)); ok(`G. ${w} px ${p}: rows are cards`, cards.length === 5 && cards.every(x => x === 'grid'), cards);
      const lab = await page.$eval('#btRows [data-c="b2"]', e => getComputedStyle(e, '::before').content); ok(`G. ${w} px ${p}: the card says "${WORDS[p][3]}"`, lab.includes(WORDS[p][3] + ' '), lab); }
    await set(page, '#btSort', 'b2s'); const ids = (await read(page)).map(x => R[p].find(r => key(r) === x.id).b2s); ok(`G. ${w} px ${p}: the sort menu sorts (${ids.length} rows by result)`, ids.length === R[p].filter(r => r.yr === 2018).length && ids.every((x, i) => !i || ids[i - 1] >= x));
    await set(page, '#btCls', '2027'); ok(`G. ${w} px ${p}: Result can't sort a class with no results`, await page.$eval('#btSort', (e, k) => e.value === k && e.querySelector('[value="b2s"]').disabled, p === 'ALL' ? 'h' : 'x'));
  }
  await set(page, '#btCls', 'pick'); await page.click('#btPick [data-cp="all"]'); const y = await wide(), B = await page.$$eval('#btPick button', b => b.map(e => [e.textContent, e.getBoundingClientRect().width, e.getBoundingClientRect().height, e.scrollWidth - e.clientWidth])); ok(`G. ${w} px: the year buttons fit, ${B.length} of them, nothing sideways`, y <= 0 && B.length === new Set(POS.flatMap(p => R[p].map(r => r.yr))).size + D.held.length + 3 && (!(process.env.TW_CSS || !OFFLINE) || B.every(b => b[1] >= 43.5 && b[2] >= 43.5 && b[3] <= 0)), [y, B.filter(b => b[1] < 43.5 || b[2] < 43.5 || b[3] > 0)]);
  if (w < 640) { await page.click('#btPick [data-cp="none"]'); for (const k of [D.season, 2022]) await page.click(`#btPick [data-cp="${k}"]`); await styled(); const gap = await page.$$eval('#btRows tr.bt-row', t => t.map(r => [+r.dataset.id.slice(0, 4), !!r.querySelector('[data-c="res"]').getClientRects().length])); ok(`G. ${w} px: among past prospects, one still on the board leaves no empty result line`, gap.some(x => x[0] === D.season) && gap.some(x => x[0] === 2022) && gap.every(x => x[1] === (x[0] === 2022)), gap.slice(0, 5)); }
  // All on a card: whose position he is, his projection's own words, and the five buttons
  await pick(page, 'ALL'); await set(page, '#btCls', '2027'); await page.click('#btRows [data-bt]'); const a5 = await wide(), C5 = await page.$$eval('#btRows tr.bt-row', t => t.map(r => ({ id: r.dataset.id, tag: r.querySelector('[data-c="tier"] span span')?.getClientRects().length ? r.querySelector('[data-c="tier"] span span').textContent : '', b2: getComputedStyle(r.querySelector('[data-c="b2"]'), '::before').content }))), M5 = new Map(POS.flatMap(p => R[p].map(r => [key(r), p])));
  ok(`G. ${w} px All: nothing scrolls sideways, and each card shows his position${process.env.TW_CSS || !OFFLINE ? ' and his projection\'s words' : ''}`, a5 <= 0 && C5.length === 12 && (!(process.env.TW_CSS || !OFFLINE) || C5.every(x => x.tag === M5.get(x.id) && x.b2.includes(WORDS[x.tag][3] + ' '))) && new Set(C5.map(x => M5.get(x.id))).size === 4, [a5, C5.slice(0, 3)]);
  if (process.env.TW_CSS || !OFFLINE) { const small = await page.$$eval('#beta select, #beta input, #beta button', e => e.filter(x => x.getClientRects().length).map(x => [x.id || x.textContent.slice(0, 20), x.getBoundingClientRect().height, x.scrollWidth - x.clientWidth]).filter(x => x[1] < 43.5 || x[2] > 0)); ok(`G. ${w} px All: every control is a 44 px target and none is cut off`, !small.length, small.slice(0, 4)); }
  ok(`G. ${w} px: no page errors`, !errs.length, errs); await ctx.close();
}

// ---------------------------------------------------------------- H. injected files; I. the live board with and without the file
{
  const board = async page => page.evaluate(() => [...document.querySelectorAll('main > section')].filter(s => s.id !== 'beta').map(s => s.innerHTML).join('\n'));
  const a = await open(1280, false), with0 = await board(a.page); await a.ctx.close();
  override = '404'; const { ctx, page, errs } = await open(1280, false); const w1 = await board(page); ok(`I. the live board and tiers are the same with the beta file missing (${with0.length} characters)`, w1 === with0 && with0.length > 50000, [w1.length, with0.length]);
  await tab(page, 'beta'); await sleep(500); const msg = await page.$eval('#beta', e => e.innerText); ok('H. a missing file says it didn\'t load', /didn’t load/.test(msg), msg); override = null;
  { noScript = true; const n = await open(1280, false), w2 = await board(n.page); await tab(n.page, 'beta'); await sleep(500); const m2 = await n.page.$eval('#beta', e => e.innerText); ok('H. without the class menu\'s script the beta says it didn\'t load, and the live board is the same', /didn’t load\. Reload the page to retry/.test(m2) && w2 === with0 && !n.errs.length, [m2, w2.length, with0.length, n.errs]); noScript = false; await n.ctx.close(); }
  await tab(page, 'board'); await tab(page, 'beta'); await page.waitForSelector('#btRows tr', { timeout: 8000 }).catch(() => {}); ok('H. opening the tab again retries', (await page.$$('#btRows tr.bt-row')).length === 12); ok('H. no page errors', !errs.length, errs); await ctx.close();
  const bad = JSON.parse(JSON.stringify(D)), i = bad.pos.WR.rows.findIndex(r => r[1] === D.season); bad.pos.WR.rows[i][0] = '<img src=x onerror="window.__xss=1">"Q\''; bad.pos.WR.rows[i][4] = '<b>School</b>'; override = JSON.stringify(bad);
  const x = await open(1280); await sleep(300); const inAll = await x.page.$eval('#btRows', e => e.innerText); await pick(x.page, 'WR'); const nm = await x.page.$eval('#btRows .bt-name', e => e.textContent); ok('H. a name with markup renders as text, on All too', nm.includes('<img src=x') && nm.includes('<b>School</b>') && inAll.includes('<img src=x') && !(await x.page.evaluate(() => window.__xss)), nm); await x.ctx.close(); override = null;
}
await browser.close(); srv.close(); console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
