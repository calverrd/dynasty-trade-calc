// Automated site checks (GitHub Actions: .github/workflows/site-checks.yml). Serves the repo locally, loads the site in
// headless Chromium with a made-up 12-team league (fixture.mjs), and checks things that have broken before:
//   (Dec 13) Then the same tabs again with ?glass=1 (the opt-in Glass style): page errors, sideways scroll, ?glass=1
//   not turning Glass on for the visit only, the layers out of order, blur or clipping around a scrolling table.
//   FAIL (the run goes red): page errors on any tab, a phone page that scrolls sideways, pick odds that differ from
//   data/pick-odds.json, a player's latest saved value far off his value today, Stats -> Players renumbering under a
//   search, the header search missing a valued or a stats-only player, an age-table panel beside Year 2-3 odds.
//   NOTE (reported, never red): hyphens used as minus signs, hyphenated year ranges, "n=" without spaces.
// Usage: node tests/site/check_site.mjs [repo root]. Env: PW_MODULE (path to playwright), OFFLINE=1 + TW_CSS (no network:
// stub Tailwind's CDN and the NFL schedule), PORT.
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs'; import { forecast } from './moments.mjs'; import { at as factFile } from './facts.mjs';

const ROOT = path.resolve(process.argv[2] || '.');
const PORT = +(process.env.PORT || 8790), OFFLINE = !!process.env.OFFLINE;
// (Dec 18) OFFLINE=1 TW_JS=<a Tailwind browser build>: serve that build for the CDN, so the Glass layer-order check
// can read z-index offline (with the empty stub the Tailwind classes never apply and every layer reads NaN)
// The page loads the v3 Play CDN (cdn.tailwindcss.com), which isn't on npm; the offline stand-in used Dec 18 is
// @tailwindcss/browser 4.3.5 (dist/index.global.js). The z-[..] and z-NN classes the layer check reads are the same in
// both, but other v3 / v4 differences could hide or invent a CSS problem, so the online CI run is the one that counts.
// Without TW_JS the stub stays and the layer-order check fails offline, as before.
const TW = OFFLINE && process.env.TW_JS ? fs.readFileSync(process.env.TW_JS, 'utf8') : null;
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const fails = [], notes = [], passes = [];
const fail = (name, detail) => fails.push([name, detail]), note = (name, detail) => notes.push([name, detail]), pass = name => passes.push(name);

// serve the repo; index.html gets a hook so the checks can read the page's own state (only in this copy)
const HOOK_AT = '    function all() {';
const HOOK_BE = '    function renderWRMClass() {';   // Profile Buckets' script runs inside a closure: same kind of hook
let hookOk = true, hookBe = true;
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  const type = f.endsWith('.html') ? 'text/html' : f.endsWith('.css') ? 'text/css' : f.endsWith('.js') || f.endsWith('.mjs') ? 'text/javascript' : f.endsWith('.json') ? 'application/json' : 'application/octet-stream';
  let body = fs.readFileSync(f);
  if (u === '/index.html') { let s = body.toString('utf8'); if (!s.includes(HOOK_AT)) hookOk = false; s = s.replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`); body = s; }
  if (u === '/bucket-explorer.html') { let s = body.toString('utf8'); if (!s.includes(HOOK_BE)) hookBe = false; s = s.replace(HOOK_BE, `    window.__ev = s => eval(s);\n${HOOK_BE}`); body = s; }
  r.writeHead(200, { 'content-type': type }); r.end(body);
}).listen(PORT);

const { L, body: SL } = buildLeague(ROOT);
const TABS = ['calc', 'chart', 'trades', 'league', 'mine', 'rookies', 'pros', 'draft', 'buckets', 'scout', 'stats', 'report', 'weather', 'about'];
const PICK = JSON.parse(fs.readFileSync(path.join(ROOT, factFile('pick')), 'utf8'));   // the table of the set in use (model-facts.js)
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});   // CHROME_PATH: local runs

// Are the styles there? Asked of a box of its own (Jan 1 2027): the page's first .flex is the old header's, which the
// new layout hides, so from Dec 30 this said "did not load" and the sideways-scroll checks sat out.
const FLEX = () => { const e = document.createElement('div'); e.className = 'flex'; document.body.append(e); const d = getComputedStyle(e).display; e.remove(); return d === 'flex'; };
async function openSite(width, query = '') {
  const page = await browser.newPage({ viewport: { width, height: 900 } });
  const errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  page.on('console', m => { if (m.type() === 'error' && !/Failed to load|net::ERR|ERR_FAILED|status of 404|status of 500/.test(m.text())) errs.push('console: ' + m.text().slice(0, 200)); });
  // (patch 120, Fable R39-01) the active id alone pointed at a league the page didn't have saved, so it fell back to its first
  // built-in league with empty rosters and every check ran unsynced. The made-up league goes in the saved list too.
  await page.addInitScript(([lg]) => { try {
    localStorage.setItem('dtv_hub_active_league_v2', lg);
    localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
      slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }]));
  } catch (e) { /* */ } }, [L]);
  await page.route(/^https?:\/\/(?!localhost)/, route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFFLINE ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};' + (TW ? '\n' + TW : ''), contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) {
      if (/schedule\/nfl/.test(u.pathname)) return OFFLINE ? route.fulfill({ body: '[]', contentType: 'application/json' }) : route.continue();
      const p = u.pathname.replace('/v1', ''), b = SL[p];
      return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' });
    }
    if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });   // the site falls back to the repo's copies
    if (/open-meteo/.test(u.host)) return route.fulfill({ body: JSON.stringify(forecast(u.href)), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });   // the Weather tab's forecast (Dec 23)
    return route.fulfill({ body: '' });   // fonts, avatars, anything else: empty
  });
  await page.goto(`http://localhost:${PORT}/index.html${query}#calc`);
  if (OFFLINE && process.env.TW_CSS) await page.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') });
  await page.waitForTimeout(4000);
  for (let i = 0; i < 20; i++) { let n = 0; try { n = await page.evaluate(() => window.__ev ? window.__ev('owners.length') : 0); } catch (e) { /* */ } if (n >= 12) break; await page.waitForTimeout(500); }
  await page.waitForTimeout(1500);
  return { page, errs };
}
const ev = (page, s) => page.evaluate(x => window.__ev(x), s);

// visible text of the tab: the hub itself, plus the embedded page when the tab is one (frames keep their text after
// you leave their tab, so only the current tab's frame is read)
const FRAME_OF = { trades: 'trades.html', draft: 'draft-board.html', buckets: 'bucket-explorer.html', report: 'report.html', pros: 'prospects.html' };   // (Dec 14, Gemini) rookies dropped: the Rookies tab is the hub's own cards now, not a frame
// (Dec 13) Heat colors must show. The offline Tailwind sheet sits in a CSS layer, so the page's own [data-heat] color always
// beat it in OFFLINE runs, while the live CDN's classes aren't layered and a later bg-white won: the phone Stats cards'
// PPG chips showed white on the site and colored here. liveOrder() appends plain copies of the background classes heat
// cells sit on, as the CDN does; heatHidden() lists visible heat cells whose background isn't their color.
async function liveOrder(page) {
  await page.evaluate(() => { if (document.getElementById('live-order')) return; const s = document.createElement('style'); s.id = 'live-order';
    s.textContent = '.bg-white{background-color:#fff}.bg-\\[\\#f6f7f9\\]{background-color:#f6f7f9}.bg-\\[\\#e9ecf0\\]{background-color:#e9ecf0}'; document.head.append(s); });
}
async function heatHidden(page) {
  return page.evaluate(() => [...document.querySelectorAll('[data-heat]')].filter(e => e.offsetParent).filter(e => {
    const cs = getComputedStyle(e), want = cs.getPropertyValue('--hc').replace(/\s/g, ''), got = cs.backgroundColor.replace(/\s/g, '');
    return want && !got.includes(want); }).map(e => (e.textContent || '').trim().slice(0, 16)));
}

async function visibleText(page, tab) {
  const out = [];
  try { out.push(await page.evaluate(() => document.body ? document.body.innerText : '')); } catch (e) { /* */ }
  const want = FRAME_OF[tab];
  if (want) for (const fr of page.frames()) { if (fr === page.mainFrame() || !fr.url().includes(want)) continue; try { out.push(await fr.evaluate(() => document.body ? document.body.innerText : '')); } catch (e) { /* frame gone */ } }
  return out.join('\n');
}
export const _ctx = (txt, re) => [...txt.matchAll(re)].slice(0, 3).map(m => txt.slice(Math.max(0, m.index - 30), m.index + 20).replace(/\s+/g, ' '));
function styleScan(txt, where) {
  const minus = [...txt.matchAll(/(?:^|[\s(\[:=,])-(?=\d)[\d.,]+/g)].map(m => m[0].trim());
  const ranges = [...txt.matchAll(/\b(?:19|20)\d\d-(?:19|20)\d\d\b/g)].map(m => m[0]);
  const nEq = [...txt.matchAll(/\bn=\d+/g)].map(m => m[0]);
  if (minus.length) note(`hyphen as minus (${where})`, `${minus.length}: ${_ctx(txt, /(?:^|[\s(\[:=,])-(?=\d)/g).map(x => `"${x}"`).join(' · ')}`);
  if (ranges.length) note(`hyphenated year range (${where})`, `${ranges.length}: ${[...new Set(ranges)].slice(0, 4).join(', ')}`);
  if (nEq.length) note(`"n=" without spaces (${where})`, `${nEq.length}: ${[...new Set(nEq)].slice(0, 4).join(', ')}`);
}

try {
  for (const width of [1280, 390]) {
    const { page, errs } = await openSite(width);
    if (!hookOk) { fail('test hook', `index.html no longer contains "${HOOK_AT.trim()}"; update HOOK_AT in tests/site/check_site.mjs`); break; }
    // (patch 120, Gemini on R39-01) never again run silently on an unsynced page
    const lg = JSON.parse(await ev(page, `JSON.stringify({ n: owners.length, me: !!(ME && T[ME]), id: String(activeLeague && activeLeague.id) })`));
    if (lg.n !== 12 || !lg.me || lg.id !== String(L)) { fail(`made-up league at ${width}`, `the page did not load it (owners ${lg.n}, you ${lg.me ? 'found' : 'missing'}, active league ${lg.id === String(L) ? 'the fixture' : 'another'}); every other check would run on an unsynced page`); await page.close(); break; }
    if (width === 1280) pass('the made-up league loads (12 teams, you as Team1)');
    // (Dec 13) the default look carries no trace of the opt-in Glass style
    const g0 = await page.evaluate(() => ({ cls: document.documentElement.classList.contains('glass'), css: !!document.getElementById('glass-css'), vp: (document.querySelector('meta[name="viewport"]') || {}).content || '' }));
    if (g0.cls || g0.css || /viewport-fit/.test(g0.vp)) fail(`Glass off at ${width}`, `the default look has Glass parts (class ${g0.cls}, glass.css ${g0.css}, viewport "${g0.vp}")`);
    else if (width === 1280) pass('the default look has no Glass (no class, no glass.css, viewport unchanged)');
    // (patch 120, Fable R39-06) the scroll check needs the stylesheet: with Tailwind's CDN down every tab "scrolls"
    const styled = await page.evaluate(FLEX);
    if (!styled) note(`styles at ${width}`, 'Tailwind did not load (CDN unreachable?), so the sideways-scroll check is skipped for this width');
    await liveOrder(page);
    // every tab: page errors, sideways scroll on phones, style notes
    for (const t of TABS) {
      const before = errs.length;
      try { await ev(page, `switchTab(${JSON.stringify(t === 'rookies' ? 'rbs' : t)})`); } catch (e) { fail(`tab ${t} at ${width}`, 'switchTab threw: ' + String(e.message).slice(0, 160)); continue; }
      await page.waitForTimeout(t === 'calc' ? 800 : 2200);
      if (errs.length > before) fail(`page errors on ${t} at ${width}`, errs.slice(before, before + 3).join(' | '));
      const hh = await heatHidden(page);
      if (hh.length) fail(`heat colors hidden on ${t} at ${width}`, `${hh.length} colored cell(s) show another background, e.g. ${hh.slice(0, 3).join(', ')}`);
      if (width < 640 && styled) {
        const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth);
        if (over > 2) fail(`sideways scroll on ${t} at ${width}`, `the page is ${over} px wider than the screen`);
      }
      styleScan(await visibleText(page, t), `${t}, ${width}`);
    }
    // (patch 120, Fable R39-06) the sub-tabs, the Weekly Report's sub-tabs and the player card: where this round's bugs
    // were. Page errors fail; style notes as for the tabs; sideways scroll on phones.
    const deep = [];
    const deepCheck = async (where, txtTab) => {
      if (width < 640 && styled) { const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); if (over > 2) fail(`sideways scroll on ${where} at ${width}`, `the page is ${over} px wider than the screen`); }
      if (txtTab) styleScan(await visibleText(page, txtTab), `${where}, ${width}`);
      deep.push(where);
    };
    for (const [tab, attr] of [['league', 'lgsub'], ['scout', 'scsub']]) {
      await ev(page, `switchTab(${JSON.stringify(tab)})`); await page.waitForTimeout(1500);
      const subs = await page.evaluate(a => [...document.querySelectorAll(`[data-${a}]`)].filter(b => b.tagName === 'BUTTON').map(b => b.dataset[a]), attr);
      for (const sub of [...new Set(subs)]) {
        const before = errs.length;
        await page.evaluate(([a, v]) => { const b = [...document.querySelectorAll(`button[data-${a}]`)].find(x => x.dataset[a] === v); if (b) b.click(); }, [attr, sub]);
        await page.waitForTimeout(1000);
        if (errs.length > before) fail(`page errors on ${tab} → ${sub} at ${width}`, errs.slice(before, before + 3).join(' | '));
        await deepCheck(`${tab} → ${sub}`, tab);
      }
    }
    if (width === 1280) {   // (Dec 24) How it works, every section with every fold: "undefined →" sat beside Weather in a closed one, where the text on screen doesn't reach
      await ev(page, `switchTab('about')`); await page.waitForTimeout(800); const bad = [];
      for (const sub of await page.evaluate(() => [...document.querySelectorAll('#abNlTabs [data-absub]')].map(b => b.dataset.absub))) {
        await page.evaluate(v => document.querySelector(`#abNlTabs [data-absub="${v}"]`).click(), sub); await page.waitForTimeout(400);
        const t = await page.evaluate(() => { const c = document.getElementById('abNl').cloneNode(true); c.querySelectorAll('[data-pagecheck="skip"]').forEach(e => e.remove()); return c.textContent.replace(/\s+/g, ' '); }), m = /\bNaN\b|\bundefined\b|\[object |\bnull\b|\$\{/.exec(t);
        if (t.length < 800) bad.push(`${sub}: only ${t.length} characters`); else if (m) bad.push(`${sub}: …${t.slice(Math.max(0, m.index - 60), m.index + 30)}…`);
      }
      const odd = JSON.parse(await ev(page, `JSON.stringify(Object.keys(AB_META).filter(k => !ABOUT_R.some(r => r[0] === k)).concat(ABOUT_R.map(r => r[0]).filter(k => !AB_META[k])))`)); if (odd.length) bad.push(`a rule without its line, or a line without its rule: ${odd.join(', ')}`);   // My Players had its line and no rule, so it never showed
      if (bad.length) fail('How it works, inside its folds', bad.join(' | ')); else pass('How it works: every section reads clean, inside its closed folds too');
    }
    await ev(page, `switchTab('report')`); await page.waitForTimeout(2500);
    const rf = page.frames().find(fr => fr.url().includes('report.html'));
    if (rf) {
      const subs = await rf.evaluate(() => [...document.querySelectorAll('button[data-tab]')].map(b => b.dataset.tab));
      for (const sub of [...new Set(subs)]) {
        const before = errs.length;
        await rf.evaluate(v => { const b = [...document.querySelectorAll('button[data-tab]')].find(x => x.dataset.tab === v); if (b) b.click(); }, sub);
        await page.waitForTimeout(1000);
        if (errs.length > before) fail(`page errors on report → ${sub} at ${width}`, errs.slice(before, before + 3).join(' | '));
        await deepCheck(`report → ${sub}`, 'report');
      }
    }
    const ids = JSON.parse(await ev(page, `JSON.stringify(['pre', 'y2', 'vet'].map(st => { const p = P.find(q => q && !q.pick && V[q.id] && (() => { try { return (lifeStage(q) || { stage: 'vet' }).stage === st; } catch (e) { return false; } })()); return p ? [st, p.id, p.name] : [st, null, null]; }))`));
    for (const [st, id, nm] of ids) {
      if (id == null) { note(`player card (${st})`, `no player at this life stage in the data; card not opened at ${width}`); continue; }
      const before = errs.length;
      await ev(page, `openPlayerModal(${JSON.stringify(id)})`); await page.waitForTimeout(700);
      for (const t of ['overview', 'value', 'outlook', 'stats']) {
        await page.evaluate(v => { const b = document.querySelector(`#pmn [data-pmntab="${v}"]`); if (b) b.click(); }, t);
        await page.waitForTimeout(500);
        styleScan(await page.evaluate(() => (document.getElementById('pmn') || {}).innerText || ''), `card ${nm} ${t}, ${width}`);
      }
      if (errs.length > before) fail(`page errors on ${nm}'s card (${st}) at ${width}`, errs.slice(before, before + 3).join(' | '));
      await page.evaluate(() => document.getElementById('pmnClose')?.click()); await page.waitForTimeout(400);
      deep.push(`card ${st}`);
    }
    if (errs.length === 0) pass(`no page errors on any tab at ${width}`);
    if (!fails.some(f => f[0].includes(`at ${width}`) && /→|card/.test(f[0]))) pass(`no page errors on ${deep.length} sub-tabs and cards at ${width} (${deep.join(', ')})`);
    if (width === 390) { if (!fails.some(f => /^sideways scroll/.test(f[0]))) pass(styled ? 'no tab or sub-tab scrolls sideways at 390' : 'sideways scroll not checked at 390 (styles did not load)'); await page.close(); continue; }

    // pick odds: the page's table equals its file
    const po = await ev(page, 'JSON.stringify(PICK_ODDS)');
    if (po === JSON.stringify(PICK.sf)) pass(`pick odds equal ${factFile('pick')}`); else fail('pick odds', `page ${String(po).slice(0, 120)} vs file ${JSON.stringify(PICK.sf).slice(0, 120)}`);

    // value history: each player's latest saved Blend value is on the same scale as his value today
    const hv = JSON.parse(await ev(page, `(() => { const days = FC_HISTORY && FC_HISTORY.days ? Object.keys(FC_HISTORY.days).sort() : []; const last = days[days.length - 1]; if (!last) return JSON.stringify({ none: true });
      const rows = P.filter(p => p && !p.pick && (V[p.id] || 0) >= 500).map(p => { const now = valueFor(p, 'blend'), h = srcHistVal(p, last, 'blend'); return [p.name, now, h]; }).filter(r => r[2] > 0);
      return JSON.stringify({ last, rows }); })()`));
    if (hv.none) note('value history', 'no FantasyCalc history loaded, check skipped');
    else {
      // the latest saved day is usually today's values: then every player should match within 5% (R28-04 showed a value
      // of 1,017 beside a saved 1,591). If the saved day lags a day behind, allow real moves: fail only when 3%+ of
      // players are 30%+ off.
      const dev = hv.rows.map(([, now, h]) => Math.abs(h - now) / now).sort((a, b) => a - b);
      const sameDay = dev.length && dev[Math.floor(dev.length * 0.9)] < 0.005;   // (Gemini) 90th percentile: a one-day lag leaves most players moved a little
      const off = hv.rows.filter(([, now, h]) => Math.abs(h - now) / now > (sameDay ? 0.05 : 0.3));
      const bad = sameDay ? off.length > 0 : off.length / Math.max(1, hv.rows.length) > 0.03;
      if (bad) fail('value history scale', `${off.length} of ${hv.rows.length} players' saved ${hv.last} value is ${sameDay ? '5%' : '30%'}+ off today's, e.g. ${off.slice(0, 3).map(r => `${r[0]} ${r[2]} vs ${r[1]}`).join('; ')}`);
      else { pass(`latest saved value matches today's (${hv.rows.length} players, ${hv.last}${sameDay ? ', same day' : ''})`); if (off.length) note('value history', `${off.length} player(s) moved 30%+ since ${hv.last}: ${off.slice(0, 3).map(r => r[0]).join(', ')}`); }
    }

    // Stats -> Players: a searched player keeps his row number
    const st = JSON.parse(await ev(page, `(async () => { for (let i = 0; i < 40 && !(STATS.index && STATS.files[STATS.index.current]); i++) { statsLoad(); if (STATS.index) statsLoad(STATS.index.current); await new Promise(r => setTimeout(r, 250)); }
      switchTab('stats'); STV.sub = 'players'; STV.pos = 'QB'; STV.q = ''; STV.show = 50; renderStats(); await new Promise(r => setTimeout(r, 200));
      const read = () => [...document.querySelectorAll('tbody tr')].map(tr => tr.textContent.replace(/\\s+/g, ' ')).filter(t => /\\d+\\. QB/.test(t));
      const a = read(); if (a.length < 6) return JSON.stringify({ skip: a.length });
      const row = a[4], no = (row.match(/(\\d+)\\. QB/) || [])[1];
      const F = STATS.files[STATS.index.current]; const pl = F.players.find(x => row.includes(x.n)); if (!pl) return JSON.stringify({ skip: 'name' });
      STV.q = pl.n; renderStats(); await new Promise(r => setTimeout(r, 200));
      const b = read().find(t => t.includes(pl.n)) || ''; const no2 = (b.match(/(\\d+)\\. QB/) || [])[1];
      STV.q = ''; renderStats(); return JSON.stringify({ name: pl.n, no, no2 }); })()`));
    if (st.skip != null) note('Stats search numbering', `skipped (${st.skip})`);
    else if (st.no === st.no2) pass(`Stats -> Players keeps the row number under search (${st.name} #${st.no})`);
    else fail('Stats -> Players numbering', `${st.name} is #${st.no} in the list and #${st.no2} when searched`);

    // header search: the top-valued player by surname, and a stats-only player
    const hs = JSON.parse(await ev(page, `(async () => { const top = P.filter(p => p && !p.pick && p.name).sort((a, b) => (V[b.id] || 0) - (V[a.id] || 0))[0];
      const F = STATS.files[STATS.index.current]; const so = F ? F.players.filter(x => ['QB', 'RB', 'WR', 'TE'].includes(x.pos) && statsPid(x.sl, x) == null).sort((a, b) => b.rows.length - a.rows.length)[0] : null;
      const find = async q => { document.querySelector('[data-nlsearch]')?.click(); await new Promise(r => setTimeout(r, 300)); const inp = document.getElementById('nlPalInput'); if (!inp) return null;
        inp.value = q; inp.dispatchEvent(new Event('input', { bubbles: true })); await new Promise(r => setTimeout(r, 200));
        const res = [...document.querySelectorAll('#nlPalList [data-i]')].map(b => b.textContent.replace(/\\s+/g, ' ').trim());
        document.dispatchEvent(new KeyboardEvent('keydown', { key: 'Escape' })); return res; };
      const r1 = await find(top.name.replace(/\\s+(Jr\\.?|Sr\\.?|II|III|IV|V)$/i, '').split(' ').slice(-1)[0]); const r2 = so ? await find(so.n) : null;
      return JSON.stringify({ top: top.name, r1, so: so && so.n, r2 }); })()`));
    if (hs.r1 == null) note('header search', 'search box not found (Classic look?), skipped');
    else {
      if (hs.r1.some(t => t.includes(hs.top))) pass(`header search finds ${hs.top}`); else fail('header search', `the surname search did not list ${hs.top}: ${hs.r1.slice(0, 3).join(' | ')}`);
      if (hs.so) { if ((hs.r2 || []).some(t => t.includes(hs.so) && /stats only/.test(t))) pass(`header search finds stats-only ${hs.so}`); else fail('header search, stats-only player', `${hs.so} not listed as stats only: ${(hs.r2 || []).slice(0, 3).join(' | ')}`); }
    }
    // patch 118: next-year odds. One number per player (nextYearInfo, the card panel, sellLine and the SELL badge agree);
    // the table cell is read at his age on Sep 1 of the season his PPG is from (Fable R38-01); a WR without a SELL badge
    // reads the formula in data/age-curves.json; a cell of under 20 players prints its count on the badge.
    const AC = JSON.parse(fs.readFileSync(path.join(ROOT, 'data/age-curves.json'), 'utf8'));
    const ny = JSON.parse(await ev(page, `(() => { const strip = h => String(h || '').replace(/<[^>]+>/g, ' ').replace(/\\s+/g, ' ');
      const rows = []; P.forEach(p => { if (!p || p.pick) return; const s = sellInfo(p); if (!s) return; const y = nextYearInfo(p), off = ageTableOff(p);
        rows.push({ n: p.name, pos: p.pos, age: Number(p.age), s: s.season, ppg: s.ppg, pv: s.pv, k: s.k, nn: s.n, so: s.odds, flag: s.flag, yo: y.odds, kind: y.kind, ageS: s.ageS, last: s.last,
          off, panel: off ? '' : strip(pmnAgePanel(p)), line: off ? '' : strip(sellLine(p)), badge: strip(sellBadge(p)) }); });
      return JSON.stringify({ rows, now: Date.now() }); })()`));
    {
      const bad = [], M = AC.nextYear && AC.nextYear.WR; let wr = 0, thin = 0, nLast = 0, cap = 0;
      const PS = JSON.parse(fs.readFileSync(path.join(ROOT, 'ppg.json'), 'utf8')).season;
      // (patch 120) a percent must match as a whole number: "9%" is not in "39%" (Fable R39-06)
      const has = (txt, pc) => new RegExp(`(^|[^\\d.])${pc.replace(/[+%]/g, m => '\\' + m)}`).test(txt);
      for (const r of ny.rows) {
        // (patch 120, Fable R39-02) under 8 games this season: no percent anywhere, the SELL flag stays
        if (r.s < PS) {
          nLast++;
          if (!r.last || r.so != null || r.yo != null || r.kind !== 'last') bad.push(`${r.n}: last-season row still carries a number (${r.so} / ${r.yo})`);
          if (r.flag && /\d%/.test(r.badge)) bad.push(`${r.n}: last-season badge shows a percent ("${r.badge}")`);
          if (!r.off && (!/No percent/.test(r.panel) || /\d%/.test(r.line))) bad.push(`${r.n}: last-season card panel / line wrong`);
          continue;
        }
        const cfg = AC.sell.table[r.pos], ageS = r.age - Math.max(0, ny.now - Date.UTC(r.s, 8, 1)) / (365.25 * 864e5);
        const [k, n] = (r.ppg >= cfg.med ? cfg.top : cfg.bot)[cfg.ages.filter(a => ageS >= a).length];
        if (Math.abs(r.ageS - ageS) > 0.01 || r.k !== k || r.nn !== n) bad.push(`${r.n}: cell ${r.k} of ${r.nn} at age ${(+r.ageS).toFixed(2)}, expected ${k} of ${n} at ${ageS.toFixed(2)}`);
        let want = r.so;
        if (r.pos === 'WR' && !r.flag && M) {
          wr++; const z = M.intercept + M.ppg * r.ppg + M.age * ageS + M.prev * (r.pv != null ? r.pv : M.prevMean) + M.noprev * (r.pv != null ? 0 : 1);
          want = Math.round(100 / (1 + Math.exp(-z)));
          if (r.kind !== 'wr') bad.push(`${r.n}: unflagged WR not on the WR formula`);
        } else if (r.kind !== 'table') bad.push(`${r.n}: ${r.flag ? 'flagged' : r.pos} player off the table`);
        if (r.yo !== want) bad.push(`${r.n}: next-year ${r.yo}%, expected ${want}%`);
        // (patch 120, Fable R39-05) the WR formula prints 90 or more as "90%+"
        const shown = r.kind === 'wr' && want >= 90 ? '90%+' : `${want}%`; if (shown === '90%+') cap++;
        if (!r.off && !(has(r.panel, shown) && has(r.line, shown))) bad.push(`${r.n}: card panel / line do not show ${shown}`);
        if (shown === '90%+' && !r.off && new RegExp(`(^|[^\\d.])${want}%(?!\\+)`).test(r.panel)) bad.push(`${r.n}: panel shows ${want}% as well as 90%+`);
        if (r.flag && !has(r.badge, `${r.so}%`)) bad.push(`${r.n}: badge does not show ${r.so}%`);
        if (r.flag && r.nn < 20) { thin++; if (!r.badge.includes(`(${r.k} of ${r.nn})`)) bad.push(`${r.n}: thin cell badge lacks "${r.k} of ${r.nn}"`); }
      }
      if (!ny.rows.length) note('next-year odds', 'no player with a sell-table cell in this data; check skipped');
      else if (bad.length) fail('next-year odds', `${bad.length} problem(s): ${bad.slice(0, 4).join('; ')}`);
      else pass(`next-year odds: one number per player, cells at the season's age, WR formula, no percent on last-season rows (${ny.rows.length} players, ${wr} on the formula, ${cap} shown as 90%+, ${thin} thin badges, ${nLast} last-season)`);
    }
    // patch 118: Profile Buckets' Tier record column equals the tier popup's own tiles (the hit mark and the starter mark)
    const bf = page.frames().find(fr => fr.url().includes('bucket-explorer.html'));
    if (!hookBe) fail('test hook', `bucket-explorer.html no longer contains "${HOOK_BE.trim()}"; update HOOK_BE in tests/site/check_site.mjs`);
    else if (!bf) note('Profile Buckets tier record', 'frame not loaded; check skipped');
    else {
      const tr = JSON.parse(await bf.evaluate(x => window.__ev(x), `(async () => { const wait = ms => new Promise(r => setTimeout(r, ms));
        for (let i = 0; i < 40 && !['WR', 'RB', 'TE', 'QB'].every(p => wrmS(p).data || wrmS(p).failed); i++) { renderWRMClass(); await wait(250); }
        const keep = { mode: WRC.mode, pos: WRC.pos, tier: WRC.tier }, out = [];
        for (const pos of ['WR', 'RB', 'TE', 'QB']) for (const t of WRM_TIERS) {
          WRC.mode = 'tier'; WRC.pos = pos; WRC.tier = t; renderWRMClass();
          const td = document.querySelector('#wrmClass td[data-trec="' + pos + '|' + t + '"]'); if (!td) continue;
          const C = wrmCfg(pos); td.closest('tr').click(); await wait(500);
          const tiles = [...document.querySelectorAll('#wrmModalBody .grid > div')].map(d => [...d.children].map(c => c.textContent.trim()));
          const val = lb => { const x = tiles.find(c => c[1] === lb); return x ? x[0] : null; };
          out.push({ pos, t, cell: td.textContent.replace(/\\s+/g, ' ').trim(), hit: val('Hit (' + C.head + '+)'), st: val((TWO ? (pos === 'QB' ? 'Best year ' : 'Best two ') : 'Season ') + C.second + '+'), head: C.head, second: C.second });
          closeWRMModal(false); await wait(100);
        }
        Object.assign(WRC, keep); renderWRMClass(); return JSON.stringify(out); })()`));
      const bad = tr.filter(r => !r.hit || !r.st || r.cell !== `${r.hit} ${r.head}+ · ${r.st} ${r.second}+`);
      if (!tr.length) note('Profile Buckets tier record', 'no tier rows found; check skipped');
      else if (bad.length) fail('Profile Buckets tier record', `${bad.length} of ${tr.length} tiers differ from the popup, e.g. ${bad.slice(0, 2).map(r => `${r.pos} ${r.t}: row "${r.cell}", popup ${r.hit} / ${r.st}`).join('; ')}`);
      else pass(`Profile Buckets tier record equals the tier popup (${tr.length} tiers, 4 positions)`);
      // patch 121 (Gemini on 120): the year chips. The projected class alone read "Drafted 2027–2026"; one class read
      // "Drafted 2024–2024". Unit cases, then the WR view and its tier popup filtered to the newest class.
      const ch = JSON.parse(await bf.evaluate(x => window.__ev(x), `(async () => { const wait = ms => new Promise(r => setTimeout(r, ms));
        const S = wrmS('WR'), c = S.data && S.data.current, keep = { pos: WRM.pos, ylo: WRM.ylo, yhi: WRM.yhi };
        if (!c) return JSON.stringify({ skip: 'WR model data not loaded' });
        const C = c.season, proj = c.phase === 'projected', last = proj ? C - 1 : C;
        const unit = [[draftedChip(2019, 2019), 'Drafted 2019'], [draftedChip(2019, 2021), 'Drafted 2019–2021'],
          [wrmRangeChip(C, C, S), proj ? 'Projected ' + C : 'Drafted ' + C], [wrmRangeChip(last, C, S), 'Drafted ' + last],
          [wrmRangeChip(2019, C, S), 'Drafted 2019–' + last]].filter(([g, w]) => g !== w).map(([g, w]) => 'got "' + g + '", want "' + w + '"');
        await wrmSetPos('WR'); WRM.ylo = WRM.yhi = C; renderWRM(); await wait(300);
        const view = document.getElementById('wrmOut').textContent.replace(/\\s+/g, ' ');
        const tb = document.querySelector('#wrmOut [data-wrm-tier]'); let pop = '';
        if (tb) { tb.click(); await wait(500); pop = (document.getElementById('wrmModalBody') || {}).textContent || ''; closeWRMModal(false); await wait(100); }
        await wrmSetPos(keep.pos); WRM.ylo = keep.ylo; WRM.yhi = keep.yhi; renderWRM();
        return JSON.stringify({ C, proj, unit, view, pop: pop.replace(/\\s+/g, ' ').slice(0, 4000), tier: !!tb }); })()`));
      // patch 122 (Fable R29-02; owner: a mark includes exactly N.0): marks read "N+", never ">N", and a tier's shares are
      // whole percents. Each position's model view and its first tier popup, then the card's Profile tier panel.
      const mk = JSON.parse(await bf.evaluate(x => window.__ev(x), `(async () => { const wait = ms => new Promise(r => setTimeout(r, ms));
        const keep = { pos: WRM.pos, ylo: WRM.ylo, yhi: WRM.yhi }, out = [];
        for (const pos of ['WR', 'RB', 'TE', 'QB']) {
          if (!wrmS(pos).data) continue;
          await wrmSetPos(pos); WRM.ylo = WRM.yhi = null; renderWRM(); await wait(200);
          const view = document.getElementById('wrmOut').textContent.replace(/\\s+/g, ' ');
          const tb = document.querySelector('#wrmOut [data-wrm-tier]'); let pop = '', tiles = '';
          if (tb) { tb.click(); await wait(400); pop = ((document.getElementById('wrmModalBody') || {}).textContent || '').replace(/\\s+/g, ' ');
            tiles = [...document.querySelectorAll('#wrmModalBody .grid > div')].map(d => d.textContent).join(' · '); closeWRMModal(false); await wait(80); }
          out.push({ pos, view, pop, tiles });
        }
        await wrmSetPos(keep.pos); WRM.ylo = keep.ylo; WRM.yhi = keep.yhi; renderWRM();
        return JSON.stringify(out.map(o => ({ pos: o.pos, gt: [...(o.view + ' ' + o.pop).matchAll(/(?:^|[^\\w-])>\\s?\\d+/g)].map(m => m[0].trim()).slice(0, 3),
          dec: [...o.tiles.matchAll(/\\b\\d+\\.\\d%/g)].map(m => m[0]).slice(0, 3), nt: o.tiles.length }))); })()`));   // shares in the tiles; a player's own stats (rec share) keep a decimal
      const card = JSON.parse(await ev(page, `(() => { const p = P.find(q => q && (V[q.id] || 0) > 0 && pmnModel(q) && pmnTierPanel(q));
        if (!p) return JSON.stringify({ skip: 1 }); const d = document.createElement('div'); d.innerHTML = pmnTierPanel(p); const t = d.textContent.replace(/\\s+/g, ' ');
        return JSON.stringify({ name: p.name, gt: [...t.matchAll(/(?:^|[^\\w-])>\\s?\\d+/g)].map(m => m[0].trim()).slice(0, 3), dec: [...t.matchAll(/\\b\\d+\\.\\d%/g)].map(m => m[0]).slice(0, 3), plus: /\\d+\\+/.test(t) }); })()`));
      const mbad = mk.filter(o => o.gt.length || o.dec.length).map(o => `${o.pos}: ${[...o.gt, ...o.dec].join(', ')}`);
      if (!card.skip && (card.gt.length || card.dec.length || !card.plus)) mbad.push(`card tier panel (${card.name}): ${[...card.gt, ...card.dec].join(', ') || 'no "N+" mark'}`);
      for (const o of mk) if (!o.nt) mbad.push(`${o.pos}: no tier popup tiles found`);
      if (!mk.length) note('Profile Buckets marks', 'no model data loaded; check skipped');
      else if (mbad.length) fail('Profile Buckets marks', mbad.slice(0, 4).join('; '));
      else pass(`Profile Buckets marks read "N+" with whole-percent shares (${mk.map(o => o.pos).join(', ')} views and tier popups${card.skip ? '' : ', the card\'s tier panel'})`);
      if (ch.skip) note('Profile Buckets year chips', ch.skip + '; check skipped');
      else {
        const bad = [...ch.unit];
        for (const [w, t] of [['view', ch.view], ['tier popup', ch.pop]]) {
          for (const m of t.matchAll(/Drafted (\d{4})–(\d{4})/g)) if (+m[2] <= +m[1]) bad.push(`${w} reads "${m[0]}"`);
          const want = w === 'view' ? `The class of ${ch.C} only` : ch.proj ? `Projected ${ch.C}` : `Drafted ${ch.C}`;      // the cards (Jan 1) say it in a sentence
          if (t && !t.includes(want)) bad.push(`${w} filtered to ${ch.C} has no "${want}" chip`);
        }
        if (!ch.tier) bad.push(`no tier row in the WR view filtered to ${ch.C}`);
        if (bad.length) fail('Profile Buckets year chips', bad.slice(0, 4).join('; '));
        else pass(`Profile Buckets year chips: ${ch.proj ? `"Projected ${ch.C}"` : `"Drafted ${ch.C}"`} on the newest class alone, one class reads "Drafted 2019", in the view and the tier popup`);
      }
    }
    // R37-01: a player who still has Year 2-3 odds gets no age-table panel (it read as a contradiction beside them)
    const at = JSON.parse(await ev(page, `(() => { const ys = P.filter(p => p && !p.pick && (V[p.id] || 0) > 0 && (lifeStage(p) || {}).stage === 'y2' && !((lifeStage(p) || {}).y || {}).settled && sellInfo(p));   // (Dec 22) settled: his Years 2 and 3 are over, so the next-year line is back
      return JSON.stringify({ n: ys.length, shown: ys.filter(p => pmnAgePanel(p) || sellLine(p)).map(p => p.name).slice(0, 4) }); })()`));
    if (!at.n) note('age table on Year 1-3 players', 'no Year 2-3 player with an age-table cell in this data; check skipped');
    else if (at.shown.length) fail('age table on Year 1-3 players', `shown for ${at.shown.join(', ')}`);
    else pass(`no age-table panel beside Year 2-3 odds (${at.n} players checked)`);
    // patch 124 (Fable R41-04): every report-card line says how it was checked, and the rendered card carries that word
    const rc = JSON.parse(await ev(page, `(() => { const bad = AB_GRADES.filter(g => !g.test || !AB_TEST[g.test]).map(g => g.name);
      const html = AB_GRADES.map(g => { try { return abGradeHtml(g); } catch (e) { return 'ERR ' + g.name; } });
      const shown = html.filter(h => h && !h.startsWith('ERR')), tagged = shown.filter(h => /data-abtest=/.test(h)).length;
      return JSON.stringify({ n: AB_GRADES.length, bad, shown: shown.length, tagged, err: html.filter(h => h.startsWith('ERR')) }); })()`));
    if (rc.bad.length || rc.err.length || rc.tagged !== rc.shown || rc.shown < 10) fail('report card test words', `${rc.bad.length ? 'no test word: ' + rc.bad.join(', ') : ''}${rc.err.length ? ' render errors: ' + rc.err.join(', ') : ''}${rc.tagged !== rc.shown ? ` ${rc.shown - rc.tagged} shown lines without it` : ''}${rc.shown < 10 ? ` only ${rc.shown} lines rendered (expected 10+)` : ''}`);   // (Gemini on 124) an all-empty card can't pass
    else pass(`report card: every line says how it was checked (${rc.tagged} of ${rc.n} lines shown with data)`);
    await page.close();
  }

  // (Dec 13) Glass, the opt-in style (glass.css; NOTES section 3): the same tabs, sub-tabs and Stats search with
  // ?glass=1 at 1280 and 390. Fails: page errors, sideways scroll on phones, ?glass=1 not turning it on or saving it,
  // the layers out of order, or blur / clipping on anything that wraps a sideways-scrolling table.
  for (const width of [1280, 390]) {
    const { page, errs } = await openSite(width, '?glass=1');
    const styled = await page.evaluate(FLEX);
    await liveOrder(page);
    const g = await page.evaluate(() => {
      const css = document.getElementById('glass-css');
      let rules = 0; try { rules = css && css.sheet ? css.sheet.cssRules.length : 0; } catch (e) { rules = -1; }
      let saved = null; try { saved = localStorage.getItem('dtc_glass'); } catch (e) { /* */ }
      return { cls: document.documentElement.classList.contains('glass'), rules, saved, vp: (document.querySelector('meta[name="viewport"]') || {}).content || '' };
    });
    if (!g.cls || !(g.rules > 0)) fail(`Glass on at ${width}`, `?glass=1 did not turn it on (class ${g.cls}, glass.css rules ${g.rules})`);
    else if (g.saved === '1') fail(`Glass on at ${width}`, '?glass=1 saved the choice; it should last for the visit only');
    else if (!/viewport-fit=cover/.test(g.vp)) fail(`Glass on at ${width}`, `the viewport tag has no viewport-fit=cover ("${g.vp}")`);
    else pass(`?glass=1 turns Glass on for the visit without saving it, with the iPhone viewport setting, at ${width}`);
    // the layers keep their order: header < phone bar < sheets < player card < search
    const z = await page.evaluate(() => {
      const zi = sel => { const e = document.querySelector(sel); return e ? parseInt(getComputedStyle(e).zIndex, 10) : null; };
      return [['header', zi('body > header')], ['phone bar', zi('#nlBar')], ['sheets', zi('#nlSheet')], ['player card', zi('#pmn')], ['search', zi('#nlPalette')]];
    });
    const zOk = z.every((x, i) => x[1] != null && !isNaN(x[1]) && (i === 0 || x[1] > z[i - 1][1]));
    if (zOk) pass(`Glass keeps the layer order at ${width} (${z.map(x => `${x[0]} ${x[1]}`).join(' < ')})`); else fail(`Glass layer order at ${width}`, z.map(x => `${x[0]} ${x[1]}`).join(', '));
    const before0 = errs.length;
    for (const t of TABS) {
      const before = errs.length;
      try { await ev(page, `switchTab(${JSON.stringify(t === 'rookies' ? 'rbs' : t)})`); } catch (e) { fail(`Glass: tab ${t} at ${width}`, 'switchTab threw: ' + String(e.message).slice(0, 160)); continue; }
      await page.waitForTimeout(t === 'calc' ? 800 : 2000);
      if (errs.length > before) fail(`Glass: page errors on ${t} at ${width}`, errs.slice(before, before + 3).join(' | '));
      const gh = await heatHidden(page);
      if (gh.length) fail(`Glass: heat colors hidden on ${t} at ${width}`, `${gh.length} colored cell(s) show another background, e.g. ${gh.slice(0, 3).join(', ')}`);
      if (width < 640 && styled) { const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); if (over > 2) fail(`Glass: sideways scroll on ${t} at ${width}`, `the page is ${over} px wider than the screen`); }
      // no blur or clipping on anything wrapping a sideways-scrolling table (pinned columns depend on it)
      const wrap = await page.evaluate(() => {
        const bad = [];
        document.querySelectorAll('.overflow-x-auto').forEach(box => {
          if (!box.querySelector('table') || !box.offsetParent) return;
          for (let a = box.parentElement; a && a !== document.documentElement; a = a.parentElement) {
            const cs = getComputedStyle(a), bf = cs.backdropFilter || cs.webkitBackdropFilter || 'none';
            if (bf !== 'none' || cs.overflowX === 'hidden') { bad.push(`${a.tagName.toLowerCase()}${a.id ? '#' + a.id : ''}${bf !== 'none' ? ' (blur)' : ' (clips)'}`); break; }
          }
        });
        return [...new Set(bad)].slice(0, 3);
      });
      if (wrap.length) fail(`Glass: blur or clipping around a table on ${t} at ${width}`, wrap.join(', '));
    }
    for (const [tab, attr] of [['league', 'lgsub'], ['scout', 'scsub']]) {
      await ev(page, `switchTab(${JSON.stringify(tab)})`); await page.waitForTimeout(1200);
      const subs = await page.evaluate(a => [...document.querySelectorAll(`[data-${a}]`)].filter(b => b.tagName === 'BUTTON').map(b => b.dataset[a]), attr);
      for (const sub of [...new Set(subs)]) {
        const before = errs.length;
        await page.evaluate(([a, v]) => { const b = [...document.querySelectorAll(`button[data-${a}]`)].find(x => x.dataset[a] === v); if (b) b.click(); }, [attr, sub]);
        await page.waitForTimeout(800);
        if (errs.length > before) fail(`Glass: page errors on ${tab} → ${sub} at ${width}`, errs.slice(before, before + 3).join(' | '));
        if (width < 640 && styled) { const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); if (over > 2) fail(`Glass: sideways scroll on ${tab} → ${sub} at ${width}`, `the page is ${over} px wider than the screen`); }
      }
    }
    await ev(page, `switchTab('report')`); await page.waitForTimeout(2500);
    const rf = page.frames().find(fr => fr.url().includes('report.html'));
    if (rf) {
      const rg = await rf.evaluate(() => document.documentElement.classList.contains('glass'));
      if (!rg) fail(`Glass in the embedded Weekly Report at ${width}`, 'the embedded page did not pick up ?glass=1');
      const subs = await rf.evaluate(() => [...document.querySelectorAll('button[data-tab]')].map(b => b.dataset.tab));
      for (const sub of [...new Set(subs)]) {
        const before = errs.length;
        await rf.evaluate(v => { const b = [...document.querySelectorAll('button[data-tab]')].find(x => x.dataset.tab === v); if (b) b.click(); }, sub);
        await page.waitForTimeout(800);
        if (errs.length > before) fail(`Glass: page errors on report → ${sub} at ${width}`, errs.slice(before, before + 3).join(' | '));
        if (width < 640 && styled) { const over = await page.evaluate(() => document.documentElement.scrollWidth - window.innerWidth); if (over > 2) fail(`Glass: sideways scroll on report → ${sub} at ${width}`, `the page is ${over} px wider than the screen`); }
      }
    }
    // Stats -> Players search
    const sq = await ev(page, `(async () => { switchTab('stats'); STV.sub = 'players'; STV.q = 'a'; STV.show = 50; renderStats(); await new Promise(r => setTimeout(r, 300)); const n = document.querySelectorAll('#view-stats tbody tr').length; STV.q = ''; renderStats(); return n; })()`);
    if (!(sq > 0)) fail(`Glass: Stats → Players search at ${width}`, `no rows for a one-letter search (${sq})`);
    if (errs.length === before0) pass(`Glass: no page errors on ${TABS.length} tabs, the League, Scout and Weekly Report sub-tabs and Stats search at ${width}`);
    if (width === 390 && styled && !fails.some(f => /^Glass: sideways scroll/.test(f[0]))) pass('Glass: nothing scrolls sideways at 390');
    await page.close();
  }
} catch (e) { fail('check runner', String(e && e.stack || e).slice(0, 400)); }
await browser.close(); srv.close();

// report
const md = [`## Site checks: ${fails.length ? `${fails.length} failed` : 'all passed'}`, '',
  ...(fails.length ? ['### Failed', ...fails.map(([n, d]) => `- **${n}**: ${d}`), ''] : []),
  '### Passed', ...passes.map(n => `- ${n}`), '',
  ...(notes.length ? ['### Notes (not failures)', ...notes.slice(0, 40).map(([n, d]) => `- ${n}: ${d}`), notes.length > 40 ? `- … and ${notes.length - 40} more` : ''] : [])].join('\n');
console.log(md);
if (process.env.GITHUB_STEP_SUMMARY) fs.appendFileSync(process.env.GITHUB_STEP_SUMMARY, md + '\n');
process.exit(fails.length ? 1 : 0);
