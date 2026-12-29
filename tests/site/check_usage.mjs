#!/usr/bin/env node
// Weekly Report -> Movers -> Usage 2.0 Beta (Dec 29 2026): the page against its own file, data/reports/usage/<edition>.json (scripts/report/build_usage.py), on the repo's
// newest edition that has one. Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] node tests/site/check_usage.mjs [repoRoot]
import http from 'node:http'; import fs from 'node:fs'; import path from 'node:path';
const { chromium } = await import(process.env.PW_MODULE || 'playwright'), ROOT = path.resolve(process.argv[2] || '.'), J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
const T = { '.html': 'text/html; charset=utf-8', '.js': 'application/javascript', '.css': 'text/css', '.json': 'application/json' }; let bad = 0, n = 0;
const ok = (t, c, d) => { n++; if (!c) bad++; console.log(`${c ? 'ok  ' : 'FAIL'} ${t}${!c && d !== undefined ? `  [${JSON.stringify(d).slice(0, 400)}]` : ''}`); };
const eds = J('data/reports/index.json').editions, at = eds.findIndex(e => fs.existsSync(path.join(ROOT, 'data/reports/usage', e.file))), ED = eds[at], U = J(`data/reports/usage/${ED.file}`), before = eds.findIndex((e, i) => i > at && !fs.existsSync(path.join(ROOT, 'data/reports/usage', e.file)));
const srv = http.createServer((q, r) => { const f = path.join(ROOT, decodeURIComponent(q.url.split('?')[0])); fs.readFile(f, (e, b) => { if (e) { r.writeHead(404); return r.end(); } r.writeHead(200, { 'content-type': T[path.extname(f)] || 'application/octet-stream' }); r.end(b); }); });
await new Promise(r => srv.listen(0, '127.0.0.1', r)); const URL0 = `http://127.0.0.1:${srv.address().port}`, br = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const mi = s => s.replace(/^-/, '−'), f1 = v => mi(Number(v).toFixed(1)), pc = v => (v == null ? '–' : mi(`${Math.round(v)}%`))   /* the page writes a true minus */, TM = t => (t === 'LA' ? 'LAR' : t), txt = async l => (await l.innerText()).replace(/\s+/g, ' ').trim();
async function open(w, { usage = true, tab = 'movers', route } = {}) {
  const ctx = await br.newContext({ viewport: { width: w, height: 900 } }), page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(e.message));
  await page.route(u => !u.href.startsWith(URL0), r => r.fulfill({ status: 200, contentType: 'text/css', body: '' })); if (route) await route(page);
  await page.addInitScript(([u, t]) => { if (!sessionStorage.getItem('set')) { sessionStorage.setItem('set', '1'); localStorage.setItem('dtc_rptsub', t); if (u) localStorage.setItem('dtc_mvview', 'usage'); } }, [usage, tab]);
  await page.goto(`${URL0}/report.html`, { waitUntil: 'load' }); await page.waitForFunction(() => document.querySelector('#nlPane')); if (at > 0) await page.selectOption('#ed', String(at)); return { ctx, page, errs };
}
const wide = p => p.evaluate(() => document.documentElement.scrollWidth - innerWidth);

for (const w of [1280, 390]) {
  // the current list is what opens, and it is the same list with the switch above it
  let { ctx, page, errs } = await open(w, { usage: false }); ok(`${w}: Movers opens on the current list`, await page.locator('.u-card').count() === 0 && /Role risers/.test(await txt(page.locator('#app'))) && await page.locator('[data-mvv="now"][aria-pressed="true"]').count() === 1);
  await page.click('[data-mvv="usage"]'); await page.waitForSelector('.u-card'); await page.reload({ waitUntil: 'load' }); if (at > 0) await page.selectOption('#ed', String(at)); await page.waitForSelector('.u-card'); ok(`${w}: the choice is kept`, true);
  ok(`${w}: nothing wider than the screen`, await wide(page) <= 0);
  for (const [k, head] of [['up', 6], ['down', 6], ['hurt', 4], ['qb_up', 5], ['qb_down', 5]]) {
    const L = U[k], s = page.locator(`[data-ulist="${k}"]`); if (!L.length) { ok(`${w} ${k}: an empty list is said or left out`, true); continue; }
    const names = async () => (await s.locator('.u-card .n-name').allInnerTexts()).map(x => x.trim()); ok(`${w} ${k}: the first ${head}, in the file's order`, JSON.stringify(await names()) === JSON.stringify(L.slice(0, head).map(m => m.n)), await names());
    if (L.length > head) { await s.locator('[data-uopen]').click(); ok(`${w} ${k}: all ${L.length} on "Show all"`, JSON.stringify(await names()) === JSON.stringify(L.map(m => m.n))); }
    const miss = []; for (let i = 0; i < L.length; i++) {
      const m = L[i], c = s.locator('.u-card').nth(i), t = await txt(c), rows = m.pos === 'QB' ? [m.win.pxf.map(f1), m.win.rxf.map(f1), m.win.carn.map(f1)] : [m.win.snap.map(pc), ...(m.pos === 'RB' ? [m.win.car.map(pc)] : []), m.win.tgt.map(pc), ...(m.win.fr && m.pos !== 'RB' ? [m.win.fr.map(pc)] : [])];
      const cells = await c.locator('.u-c b').allInnerTexts(); if (JSON.stringify(cells) !== JSON.stringify(rows.flat())) miss.push([m.n, cells, rows.flat()]); if (k !== 'hurt' && !t.includes(`${f1(m.avg)} → ${f1(m.exp)}`)) miss.push([m.n, 'forecast']); if (k === 'hurt' && t.includes('next 3')) miss.push([m.n, 'a forecast for a hurt player']);
      for (const x of (m.why ? [...m.why.out, ...m.why.back.filter(b => !m.why.other.includes(b)), ...m.why.other] : [])) if (!t.includes(x)) miss.push([m.n, x]); if (m.inj && !t.includes(m.inj)) miss.push([m.n, m.inj]); if (k === 'up' && m.ktc && !t.includes(`${m.ktc < 4100 ? 'Cheap' : 'Mostly priced'} · KTC ${m.ktc.toLocaleString('en-US')}`)) miss.push([m.n, 'price']);
    } ok(`${w} ${k}: every card shows its own numbers and reasons`, !miss.length, miss[0]);
  }
  for (const p of ['QB', 'RB', 'WR', 'TE']) { await page.click(`[data-upos="${p}"]`); const want = (p === 'QB' ? ['qb_up', 'qb_down'] : ['up', 'down', 'hurt']).flatMap(k => U[k].filter(m => m.pos === p)).length, got = await page.locator('.u-card').count(), tags = new Set(await page.locator('.u-card .n-pos').allInnerTexts()); ok(`${w}: ${p} only`, got === want && [...tags].every(x => x === p), [got, want]); }
  // a team
  await page.click('[data-upos="ALL"]'); const m0 = U.up.find(m => m.pos === 'RB') || U.up[0]; await page.locator('.u-card', { hasText: m0.n }).first().locator('[data-uteam]').click(); ok(`${w}: a card opens his team`, await page.inputValue('#uTeam') === m0.tm);
  for (const tm of [m0.tm, 'LA', Object.keys(U.teams)[7]]) { await page.selectOption('#uTeam', tm); const X = U.teams[tm]; for (const i of [0, 1, 2]) { await page.click(`[data-uwin="${i}"]`);
    const rows = await page.locator('.u-tbl tbody tr').evaluateAll(rs => rs.map(r => [r.querySelector('.n-name').textContent, ...[...r.querySelectorAll('td')].slice(1).map(d => d.firstChild.textContent)]));
    const i10 = X.rb.some(p => p.i10), ez = X.rec.some(p => p.ez), c0 = (v, g) => (v ? (v[i] == null ? '–' : g ? pc(v[i]) : String(Math.round(v[i]))) : '–'), want = [...X.rb.map(p => [p.n, c0(p.snap, 1), c0(p.car, 1), c0(p.tgt, 1), c0(p.bx, 1), ...(i10 ? [c0(p.i10)] : [])]), ...X.rec.map(p => [p.n, c0(p.snap, 1), c0(p.tgt, 1), ...(U.reads ? [c0(p.fr, 1)] : []), c0(p.air, 1), ...(ez ? [c0(p.ez)] : [])])];
    ok(`${w}: ${TM(tm)}, ${['season', 'last 3', 'newest week'][i]}: the table is the file's`, JSON.stringify(rows) === JSON.stringify(want), [rows[0], want[0]]); } }
  ok(`${w}: the team tables fit`, await wide(page) <= 0 && await page.locator('.n-log').evaluateAll(l => l.every(e => e.scrollWidth <= e.clientWidth + 1))); ok(`${w}: no errors on the page`, !errs.length, errs);
  const small = await page.locator('.u-tog button').evaluateAll(b => b.filter(e => e.getBoundingClientRect().height < 44).length); ok(`${w}: the switches are big enough to tap`, small === 0, small); await ctx.close();
}
{ // your league: a namesake at another position isn't him
  const { ctx, page } = await open(390), a = U.up[0], b = U.up[1], c = U.up[2], k = s => s.normalize('NFKD').toLowerCase().replace(/['’.]/g, '').replace(/\b(jr|sr|ii|iii|iv|v)\b/g, '').replace(/[^a-z0-9]+/g, ' ').trim(); await page.waitForSelector('.u-card');
  const other = c.pos === 'QB' ? 'RB' : 'QB'; await page.evaluate(m => setLeague(m), { type: 'dtc-league', league: 'x', teams: { 1: { n: 'Mine', me: true }, 2: { n: 'Them', me: false } }, players: { [k(a.n)]: 1, [k(b.n)]: 2, [k(c.n)]: 2 }, playersPos: { [`${a.pos}|${k(a.n)}`]: 1, [`${b.pos}|${k(b.n)}`]: 2, [`${other}|${k(c.n)}`]: 2 }, aliases: {} });
  const own = async m => txt(page.locator('.u-card', { hasText: m.n }).first().locator('.n-line').first()); ok('league: yours, theirs', /YOU/.test(await own(a)) && /Them/.test(await own(b)), [await own(a), await own(b)]);
  await page.click('[data-own="me"]'); ok('league: My roster keeps only yours', JSON.stringify(await page.locator('.u-card .n-name').allInnerTexts()) === JSON.stringify([a.n])); await page.click('[data-own="fa"]'); ok('league: Free agents leaves out both', !(await txt(page.locator('#app'))).includes(a.n) || U.up.length < 3); await ctx.close();
}
if (before > 0) { const { ctx, page } = await open(1280); await page.selectOption('#ed', String(before)); await page.waitForFunction(() => /No Usage 2\.0 list for this edition/.test(document.querySelector('#app').innerText)); ok('an edition from before it started says so', true); await page.click('[data-mvv="now"]'); ok('(and its own Movers list still opens)', /Role risers/.test(await txt(page.locator('#app')))); await ctx.close(); }
{ const { ctx, page, errs } = await open(1280, { route: p => p.route('**/data/reports/usage/**', r => r.fulfill({ status: 500, body: '' })) }); await page.waitForFunction(() => /Couldn’t load the Usage 2\.0 list/.test(document.querySelector('#app').innerText)); ok('a failed load says so', !errs.length); await ctx.close(); }
{ const { ctx, page, errs } = await open(1280, { route: p => p.route('**/data/reports/usage/**', async r => { const d = structuredClone(U); d.reads = false; for (const t of Object.values(d.teams)) { t.rec.forEach(p => { delete p.fr; delete p.ez; }); t.rb.forEach(p => delete p.i10); } for (const k of ['up', 'down', 'hurt']) d[k].forEach(m => delete m.win.fr); d.hurt = []; await r.fulfill({ json: d }); }) });
  await page.waitForSelector('.u-card'); const a = await txt(page.locator('#nlPane')); await page.click('[data-uview="teams"]'); const t = await txt(page.locator('#nlPane')), H = (await page.locator('.u-tbl th').allInnerTexts()).join(' ').toLowerCase(); ok('a week without charting: no first looks, and no empty Hurt section', !/First looks \d/.test(a) && !/Hurt or left early/.test(a) && !/1st look|ez|in 10/.test(H) && !errs.length, H); await ctx.close(); }
await br.close(); srv.close(); console.log(`\n## usage 2.0 page: ${n} checks, ${bad} failed`); process.exit(bad ? 1 : 0);
