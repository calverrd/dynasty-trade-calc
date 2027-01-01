// One place for the model numbers, in a browser (model-facts.js; the words themselves are held by check_facts.py). Six pages, four ways:
//   A. the file as it is: no page errors, and nothing on the pages says "undefined", "NaN" or shows a bare {path}
//   B. the file turned to 2.0 everywhere ("use": all "two"): no page still says "Year 2–3", a back's 15+ or an old tier line. What a page may keep is in KEEP with its reason. This is the switch, tried on every run
//   C. the file doesn't come (blocked): the pages still open, without errors. The marks go missing from the sentences, not the pages: "…" where they stood, a line at the top saying so, no "null", and no hit counted at another mark (Dec 31)
//   D. a phone holds yesterday's copy of the file, without a fact a page now asks for: "…" there, no error, everything else as it is
// Planted: a page that types "Year 2–3 odds" itself is found in B.
// Usage: [OFFLINE=1 TW_CSS=<sheet>] node tests/site/check_facts_pages.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8844), ONLY=two (is, two, gone, older), V=1.
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment, forecast } from './moments.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8844), OFF = process.env.OFFLINE === '1', ONLY = (process.env.ONLY || '').split(',').filter(Boolean);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + JSON.stringify(x).slice(0, 1500) : ''}`); return c; };
const FACTS = fs.readFileSync(path.join(ROOT, 'model-facts.js'), 'utf8'), TWO = FACTS.replace(/("use": \{)([^}]*)(\})/, (_, a, b, c) => a + b.replace(/"one"/g, '"two"') + c); if (TWO === FACTS) throw new Error('"use" has nothing left to turn');
const ONE = FACTS.replace(/("use": \{)([^}]*)(\})/, (_, a, b, c) => a + b.replace(/"two"/g, '"one"') + c), ON = ONE !== FACTS;      // ON: the switch to 2.0 has been made
const OLDER = FACTS.replace(/ "elite": 1[47], (?="(?:marks|top)")/g, ' '); if (OLDER === FACTS) throw new Error('no "elite" to take out'); const HOOK = { '/index.html': '    function all() {', '/bucket-explorer.html': '    function renderWRMClass() {' }, PLANT = ['/report.html', '<main', '<p>Year 2–3 odds</p><main'];
const TYPE = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json' };
const srv = http.createServer((q, r) => {
  const [, way, rest] = q.url.split('?')[0].match(/^\/(is|one|two|gone|older|plant)(\/.*)$/) || [, 'is', q.url.split('?')[0]], u = decodeURIComponent(rest), f = path.join(ROOT, u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory() || (way === 'gone' && u === '/model-facts.js')) { r.writeHead(404); return r.end(); }
  let b = fs.readFileSync(f); const put = (a, c) => { const s = b.toString('utf8'); if (!s.includes(a)) throw new Error(`${u}: no ${a}`); b = s.replace(a, c); };
  if (u === '/model-facts.js' && way !== 'is') b = way === 'older' ? OLDER : way === 'one' ? ONE : TWO; if (HOOK[u]) put(HOOK[u], `    window.__ev = s => eval(s);\n${HOOK[u]}`); if (way === 'plant' && u === PLANT[0]) put(PLANT[1], PLANT[2]);
  r.writeHead(200, { 'content-type': TYPE[f.split('.').pop()] || 'application/octet-stream' }); r.end(b);
}).listen(PORT);
const L = '900000000000000001', M = { now: '2026-12-30T18:00Z', week: 17, type: 'regular' }, br = await chromium.launch({ executablePath: process.env.CHROME_PATH || undefined });

// what's on the page and in its tooltips, a line each
const said = f => f.evaluate(() => { const out = []; const w = document.createTreeWalker(document.body, 1, { acceptNode: e => (/^(SCRIPT|STYLE|NOSCRIPT|TEMPLATE)$/.test(e.tagName) ? 2 : 1) });
  while (w.nextNode()) { const e = w.currentNode; for (const a of ['title', 'aria-label']) if (e.getAttribute(a)) out.push(e.getAttribute(a)); if ([...e.childNodes].some(n => n.nodeType === 3 && n.data.trim()) && !/^(B|STRONG|EM|I|SPAN|A|CODE|SUP|SMALL)$/.test(e.tagName)) out.push(e.textContent.replace(/\s+/g, ' ').trim()); else if ([...e.childNodes].some(n => n.nodeType === 3 && n.data.trim())) out.push(e.textContent.replace(/\s+/g, ' ').trim()); }
  return [...new Set(out)]; });

async function read(way) {
  const B = buildMoment(ROOT, M), ctx = await br.newContext({ viewport: { width: 1280, height: 900 }, timezoneId: 'America/Chicago', reducedMotion: 'reduce' }), errs = [], asks = [], out = {}, at = `http://localhost:${PORT}/${way}`;
  await ctx.clock.setFixedTime(new Date(M.now));
  await ctx.addInitScript(l => { localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: l, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }])); localStorage.setItem('dtv_hub_active_league_v2', l); }, L);
  const js = (r, x) => r.fulfill({ body: JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await ctx.route(/./, r => {
    const url = r.request().url(), u = new URL(url);
    if (u.host.startsWith('localhost')) { const f = u.pathname.replace(/^\/(is|one|two|gone|older|plant)\//, ''), g = B.files && B.files[f]; return g && fs.existsSync(path.join(ROOT, f)) ? js(r, g(JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')))) : r.continue(); }
    if (/cdn\.tailwindcss/.test(u.host)) return OFF ? r.fulfill({ body: '' }) : r.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = (B.body || B.sl || {})[u.pathname.replace('/v1', '')]; return js(r, b !== undefined ? b : []); }
    if (/open-meteo/.test(u.host)) return js(r, forecast(url));
    return /fantasycalc|sleeper\.com/.test(u.host) ? r.fulfill({ status: 500, body: 'x' }) : r.fulfill({ body: '' });
  });
  const open = async f => { const p = await ctx.newPage(); p.on('pageerror', e => errs.push(`${f}: ${e.message.slice(0, 200)}`)); p.on('console', m => { if (/model-facts\.js has no/.test(m.text())) asks.push(`${f}: ${m.text()}`); }); await p.goto(`${at}/${f}`); return p; }, lift = p => p.evaluate(() => document.querySelectorAll('details').forEach(d => { d.open = true; }));
  const hub = async () => {
    const p = await open('index.html#calc'), ev = s => p.evaluate(x => window.__ev(x), s); for (let i = 0; i < 150 && !(await ev('P.length > 100 && Object.keys(MODEL).length === 4 && !!Y2IDX.season').catch(() => 0)); i++) await sleep(200); await sleep(1200);
    for (const t of ['calc', 'chart', 'league', 'scout', 'rookies', 'rbs', 'tes', 'qbs', 'about']) { await ev(`(switchTab('${t}'), 1)`); await sleep(500); await lift(p); out[`index ${t}`] = await said(p); }
    // the Updates list says what a day's change was, in the words of that day
    const was = (await ev(`ABOUT_CHANGES.map(x => x[1].replace(/<[^>]*>/g, '').replace(/&amp;/g, '&').replace(/\\s+/g, ' ').slice(0, 45))`)); out['index about'] = out['index about'].filter(l => !was.some(w => l.includes(w)));
    const ids = await ev(`(() => { const g = {}, cur = Y2IDX.season; P.forEach(p => { if (!p || p.pick || !(V[p.id] > 0)) return; const L = lifeStage(p); if (!L) return; const k = L.stage + (L.early ? 'e' : '') + p.pos; (g[k] = g[k] || []).push(p.id); }); return Object.values(g).map(a => a[0]); })()`);
    for (const id of ids) for (const t of ['overview', 'outlook']) { await ev(`(openPlayerModal(${JSON.stringify(id)}), st.pm.nlTab = '${t}', renderPmNl(), 1)`).catch(e => errs.push(`card ${id} ${t}: ${e.message.slice(0, 160)}`)); await sleep(120); await lift(p); out[`card ${id} ${t}`] = await p.evaluate(() => { const c = document.getElementById('pmn'); return [c.innerText, ...[...c.querySelectorAll('[title]')].map(e => e.title)].join('\n').split('\n').map(s => s.trim()).filter(Boolean); }); }
    // the young core, counted on a trade card's side and on League's rows, over the same men whatever the file says
    out.young = await ev(`(() => { const on = P.filter(p => p && !p.pick && V[p.id] > 0 && lifeStage(p) && lifeStage(p).stage !== 'vet').slice(0, 30), s = sideModelStats(on.map(p => ({ id: p.id }))); return [on.length, s.yN, +s.yHits.toFixed(2)]; })()`);
    out.cards = ids.length; await ev(`(switchTab('draft'), 1)`); let f = null; for (let i = 0; i < 60; i++) { await sleep(200); f = p.frames().find(x => /draft-board/.test(x.url())); if (f && await f.evaluate(() => !!document.querySelector('#rail [data-opt]')).catch(() => 0)) break; } await sleep(900); await lift(f); out.draft = await said(f); await p.close();
  };
  const alone = async (f, clicks = []) => { const p = await open(f); await sleep(2200); await lift(p); out[f] = await said(p); for (const c of clicks) { await p.evaluate(t => { const b = [...document.querySelectorAll('button')].find(x => x.offsetParent && x.textContent.trim() === t); if (b) b.click(); }, c); await sleep(450); await lift(p); out[`${f} ${c}`] = await said(p); } if (f === 'bucket-explorer.html') out.marks = await p.evaluate(() => window.__ev(`y2Load().then(() => [...new Set([...Y2C.by].filter(([k]) => /^RB/.test(k)).map(([, y]) => (y.yr === Y2C.data.season ? 'rookie ' : 'older ') + y2Mk(y)))].sort().join())`)); await p.close(); };
  if (way === 'plant') await alone('report.html'); else await Promise.all([hub(), alone('prospects.html', ['QB', 'RB', 'TE']), alone('bucket-explorer.html', ['RB', 'TE', 'QB']), alone('report.html'), alone('rookies-beta.html', ['RB', 'TE'])]);
  await ctx.close(); return { out, errs, asks };
}
const OLD = /\bYears? 2[–-]3\b|\bYr 2[–-]3|\bY2[–-]3|\bYear 2 or (?:Year )?3\b|\bYears 2 and 3\b|\bRBs? (?:at |over )?15\+|\b(?:Blue Chip 70|Cornerstone 40|Contributor 20) ?[%–+]/;
// (words of the line, why it may still say so with the pages on 2.0)
const KEEP = [['ask for one big season in', 'Rookies 2.0 tells its odds from the original ones, on purpose']];
const left = o => Object.entries(o).flatMap(([k, ls]) => (Array.isArray(ls) ? ls : []).map(l => [k, l])).filter(([, l]) => OLD.test(l) && !KEEP.some(([w]) => l.includes(w))).map(([k, l]) => { const i = l.search(OLD); return `${k}: ${l.slice(Math.max(0, i - 60), i + 70)}`; });
// 2.0's own marks in the sentences that name them (Dec 31): Elite is 14 for a tight end, not his starter mark; a rookie's Years 2–4 are three seasons; each position's own tier lines
const WRONG2 = /Elite odds: TE 10\+|TE Elite is 10\+|dark green is 10\+|17\+ adds|\d\+ season in 20\d\d or 20\d\d/, RIGHT2 = [/TE Elite is 14\+/, /best two (seasons )?of Years 2–4, averaged/, /QBs: Blue Chip 50%\+, Cornerstone 25–50%/, /RBs: Blue Chip 50%\+, Cornerstone 25–50%, Contributor 10–25%/];
const NOTBAD = /frozen its sweep at ×0\.00/;   // an old Updates line that names the fault
const broken = o => Object.entries(o).flatMap(([k, ls]) => (Array.isArray(ls) ? ls : []).filter(l => /\bundefined\b|\bNaN\b|\bnull\b|\{(?:one:|two:)?(?:prospect|rookie|young|pick|season)\.\w/.test(l) && !NOTBAD.test(l)).map(l => `${k}: ${l.slice(0, 160)}`));
// a card's own tier record, "Cornerstone WR: 20 of 39 …": what it counts, card by card
let WAS = null; const tierHits = o => Object.fromEntries(Object.entries(o).filter(([k]) => /^card .* outlook$/.test(k)).map(([k, ls]) => [k, (ls.join(' ').match(/\b\d+ of \d+\b(?! games)/) || [''])[0]]).filter(([, v]) => v));
const lines = o => Object.values(o).reduce((a, x) => a + (Array.isArray(x) ? x.length : 0), 0);
for (const [way, what] of [['is', 'as it is'], ['two', 'turned to 2.0'], ['gone', 'the file blocked'], ['older', 'an older copy of the file']]) {
  if (ONLY.length && !ONLY.includes(way)) continue; const { out, errs, asks } = await read(way), n = lines(out), text = Object.values(out).flatMap(x => (Array.isArray(x) ? x : []));
  ok(`${what}: every page read (${Object.keys(out).length - 1} views, ${n} lines, ${out.cards} cards)`, out.cards >= 8 && n > 3000 && out.draft && out.draft.length > 40, [out.cards, n]); const thin = Object.keys(out).filter(k => /^card /.test(k) && out[k].join(' ').length < 400); ok(`${what}: the cards were read`, !thin.length, thin.slice(0, 5).map(k => [k, out[k].join(' ').slice(0, 90)])); ok(`${what}: no page errors`, !errs.length, errs);
  const b = broken(out); ok(`${what}: nothing says undefined, null, NaN or a bare {path}`, !b.length, b); ok(way === 'older' ? `${what}: the page says in the console which fact it lacks` : `${what}: no page asks for a fact the file hasn't got`, way === 'older' ? asks.length > 0 : !asks.length, asks.slice(0, 5));
  if (way === 'is') WAS = tierHits(out); if (way === 'gone') { const note = ['index calc', 'draft', 'prospects.html', 'bucket-explorer.html', 'report.html', 'rookies-beta.html'].filter(k => !(out[k] || []).some(l => /^Part of this page didn’t load/.test(l))); ok(`${what}: every page says so at the top`, !note.length, note);
    const now = tierHits(out), was = ON ? tierHits((await read('one')).out) : WAS, off = Object.keys(now).filter(k => was && now[k] !== was[k]);      // with 2.0 on, a page without the facts goes back to the first models whole, their files and their marks, and says at the top that a part didn't load
    ok(`${what}: no tier's hits are counted at another mark (${Object.keys(now).length} tiers said)`, !off.length && (!was || Object.keys(was).length > 5), off.map(k => [k, was[k], now[k]])); }
  const core = (out['index league'] || []).map(l => l.match(/^Young core: ([\d.]+) expected hits .* from (\d+) Years/)).filter(Boolean).map(m => [+m[1], +m[2]]), none = way === 'gone';      // Fable's check 8: without the marks it was 5.0 from 17 men, not from 18
  ok(none ? `${what}: no young core is counted, on the card or in League, rather than a smaller one` : `${what}: the young core is counted (${out.young} on a card, ${core.length} teams)`, out.young[0] === 30 && core.length && (none ? !out.young[1] && !out.young[2] && core.every(c => !c[0] && !c[1]) : out.young[1] === 30 && core.some(c => c[1] > 5)), [out.young, core]);
  if (way === 'is' || way === 'two') { const two = way === 'two' || ON; ok(`${what}: Compare holds each back to his own mark`, out.marks === `older 15,rookie ${two ? 14 : 15}`, out.marks); }      // it took the position's mark, so with 2.0 on a rookie back's odds of 14+ would have read 15+ (Jan 1 2027)
  if (way === 'two') { const w = text.filter(l => WRONG2.test(l)), gone = RIGHT2.filter(r => !text.some(l => r.test(l))); ok('turned to 2.0: Elite, the seasons and the tier lines are 2.0\'s own', !w.length && !gone.length, [w.map(l => l.slice(Math.max(0, l.search(WRONG2) - 40), l.search(WRONG2) + 60)), gone.map(String)]); }
  if (way === 'two') { const l = [...new Set(left(out))]; ok('turned to 2.0: no page says the old years, marks or lines any more', !l.length, l.slice(0, 12)); if (process.env.ALL) console.log(l.join('\n')); }
}
if (!ONLY.length || ONLY.includes('two')) { const { out } = await read('plant'); ok('planted: a page that types the old years itself is found', left(out).length > 0); }
console.log(`\n## Model facts on the pages: ${pass} passed, ${fail} failed`); await br.close(); srv.close(); process.exit(fail ? 1 : 0);
