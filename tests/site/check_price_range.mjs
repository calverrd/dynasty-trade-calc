// Player card → Value: "A year from now", the likely range of his KTC price (Dec 24 2026; data/price-range.json). A made-up league (fixture.mjs), no network. For every player on KTC's top 200 the five numbers are
// worked out again here from the file, the page's age curve and ktc.json, and compared with the page's; the panel's words with its numbers; and nobody it wasn't tested on gets one.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=] OFFLINE=1 [TW_CSS=] [V=1] [SHOT=<folder>] node tests/site/check_price_range.mjs [root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';
const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8796), OFF = process.env.OFFLINE === '1', V = process.env.V;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const KTC = JSON.parse(fs.readFileSync(`${ROOT}/ktc.json`, 'utf8')).players, F = JSON.parse(fs.readFileSync(`${ROOT}/data/price-range.json`, 'utf8')), BAD = { file: false };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u); if ((BAD.file && /price-range/.test(u)) || !f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b); }).listen(PORT);
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms)), J = JSON.stringify, ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x != null ? ' :: ' + String(x).slice(0, 500) : ''}`); };
// the age curve, read from the page's source and worked out as age2y() describes it
const src = fs.readFileSync(`${ROOT}/index.html`, 'utf8'), AGE = Object.fromEntries([...src.match(/const AGE_2Y = \{([\s\S]*?)\};/)[1].matchAll(/(QB|RB|WR|TE): \[([^\]]+)\]/g)].map(m => [m[1], m[2].split(',').map(Number)]));
const keep = (pos, a) => { const t = AGE[pos], x = Math.max(0, Math.min(14, a - 21.5)), i = Math.min(13, Math.floor(x)); return (t[i] + (t[i + 1] - t[i]) * (x - i)) * (a > 35 ? 0.85 ** (a - 35) : 1); };
const five = (pos, age, v) => F.b.map(b => Math.min(9999, v * Math.exp(b[F.pos.indexOf(pos)] + b[4] * Math.log(keep(pos, age)) + b[5] * (Math.log(v) - F.m)))).sort((x, y) => x - y);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}), { L, body } = buildLeague(ROOT);
async function open({ width = 1280, sf = true, tep = 0 } = {}) {
  const lg = structuredClone(body[`/league/${L}`]); if (!sf) lg.roster_positions = lg.roster_positions.map(x => (x === 'SUPER_FLEX' ? 'FLEX' : x)); if (tep) lg.scoring_settings = { ...lg.scoring_settings, bonus_rec_te: tep };
  const ctx = await browser.newContext({ viewport: { width, height: 900 } }), page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([id, isSf]) => { try { localStorage.setItem('dtv_hub_active_league_v2', id); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id, name: 'Test League', numTeams: 12, isSf, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX'].concat(isSf ? ['SUPER_FLEX'] : []), me: 'Team1', qbValMode: 'auto' }])); } catch (e) { /* */ } }, [L, sf]);
  await page.route(/^https?:\/\/(?!localhost)/, route => { const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const p = u.pathname.replace('/v1', ''), b = p === `/league/${L}` ? lg : body[p]; return route.fulfill({ body: J(b !== undefined ? b : []), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } }); }
    return /fantasycalc|sleeper\.com/.test(u.host) ? route.fulfill({ status: 500, body: 'x' }) : route.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#chart`); if (OFF && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  const ev = s => page.evaluate(x => window.__ev(x), s); for (let i = 0; i < 60; i++) { try { if (await ev(`owners.length >= 12 && !!V && P.some(p => p.kSf > 0) && !!SL_YEAR`)) break; } catch (e) { /* */ } await sleep(300); } await sleep(700);
  const card = async n => { await ev(`(() => { const i = P.findIndex(p => p.name === ${J(n)}); openPlayerModal(i); st.pm.nlTab = 'value'; renderPmNl(); })()`); for (let i = 0; i < 20 && !(await ev('!!PRANGE')) && !BAD.file; i++) await sleep(150); await sleep(250); return page.evaluate(() => { const e = document.querySelector('#pmnValue [data-pmnyear]'); return e ? e.innerText.replace(/\s+/g, ' ').trim() : ''; }); };
  return { ctx, page, errs, ev, card };
}
const top = KTC.filter(p => F.pos.includes(p.position)).sort((a, b) => b.superflexValues.value - a.superflexValues.value);
{
  const S = await open(), first = await S.card(top[4].playerName), G = JSON.parse(await S.ev(`JSON.stringify(P.filter(p => !p.pick && p.kSf > 0).map(p => [p.name, p.pos, Number(p.age) || 0, p.kSf, priceYear(p), notYet(p)]))`)), least = top[199].superflexValues.value;
  const T = G.filter(g => F.pos.includes(g[1]) && g[3] >= least), bad = T.filter(g => g[2] && !g[5] && !(g[4] && g[4].every((x, i) => Math.abs(x - five(g[1], g[2], g[3])[i]) < 0.5)));
  ok(`every one of KTC's top 200 on the page: the file's five numbers at his position, age and price (${T.length})`, T.length >= 198 && !bad.length, J(bad.slice(0, 2)));
  ok('in order, the middle half inside the middle 80%, nothing over 9,999', T.every(g => !g[4] || (g[4].every((x, i) => !i || x >= g[4][i - 1]) && g[4][4] <= 9999)) && T.some(g => g[4] && g[4][4] === 9999), J(T[0]));
  const out = G.filter(g => g[4] && g[3] < least); ok('nobody past the top 200 has one', !out.length && G.filter(g => !g[4]).length > 100, J(out.slice(0, 2)));
  const p = T.find(g => g[0] === top[4].playerName), r = v => (Math.round(v / 50) * 50).toLocaleString(), q = five(p[1], p[2], p[3]);
  ok('the card says it: half, 8 in 10, today, and how it was checked', first.includes(`Half of players like him are worth ${r(q[1])} to ${r(q[3])}.`) && first.includes(`8 in 10: ${r(q[0])} to ${r(q[4])}`) && first.includes(`today's ${p[3].toLocaleString()}`) && first.includes(`held ${F.held.half}% of ${F.held.players} players, the second ${F.held.eight}%`), first);
  const geo = await S.page.evaluate(() => { const b = document.querySelector('#pmnValue [data-pmnyear] .relative'), w = b.getBoundingClientRect(), k = [...b.children].map(e => e.getBoundingClientRect()); return { in: k.every(x => x.left >= w.left - 1 && x.right <= w.right + 1), nest: k[1].left >= k[0].left - 1 && k[1].right <= k[0].right + 1 }; }); ok('the bar: the half inside the 8 in 10, all of it inside the card', geo.in && geo.nest, J(geo));
  if (process.env.SHOT) await S.page.locator('#pmnValue').screenshot({ path: `${process.env.SHOT}/price_range.png` });
  ok('a pick has none', await S.ev(`(() => { const i = P.findIndex(p => p.pick); return priceYear(P[i]) === null; })()`)); const late = top[260]; ok('a player past the top 200: no panel', (await S.card(late.playerName)) === '', late.playerName);
  ok('no page errors', !S.errs.length, S.errs.join(' | ')); await S.ctx.close();
}
{ const S = await open({ sf: false }); ok('a one-quarterback league: no panel, the prices it was learned from are superflex', (await S.card(top[4].playerName)) === '' && !S.errs.length, S.errs.join()); await S.ctx.close(); }
{ const te = top.find(p => p.position === 'TE'), S = await open({ tep: 1 }), t = await S.card(te.playerName); ok('a tight end premium: his plain superflex price, and it says which', t.includes(`today's ${te.superflexValues.value.toLocaleString()}`) && /KTC, superflex/i.test(t), t); await S.ctx.close(); }
{ BAD.file = true; const S = await open(), t = await S.card(top[4].playerName); ok('the file missing: no panel, the rest of the card is there', t === '' && !S.errs.length && /Calculator value/i.test(await S.page.evaluate(() => document.getElementById('pmnValue').innerText)), S.errs.join()); BAD.file = false; await S.ctx.close(); }
{ const S = await open({ width: 390 }); await S.card(top[4].playerName); const z = await S.page.evaluate(() => { const e = document.querySelector('#pmnValue [data-pmnyear]').getBoundingClientRect(); return [e.left, e.right, document.documentElement.scrollWidth]; }); ok('on a phone it stays inside the screen', z[0] >= 0 && z[1] <= 390 && z[2] <= 391, J(z)); if (process.env.SHOT) await S.page.locator('#pmnValue [data-pmnyear]').screenshot({ path: `${process.env.SHOT}/price_range_390.png` }); await S.ctx.close(); }
await browser.close(); srv.close(); console.log(`\n${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
