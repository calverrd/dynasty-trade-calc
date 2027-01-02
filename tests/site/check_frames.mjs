// The pages the hub shows in a frame (Draft Board, Prospects, Profile Buckets, the Weekly Report, Real trades, Rookies 2.0) are as tall as what's in them, and the hub does the scrolling.
// (Dec 30 2026, the owner's phone) The draft list sprang back on every swipe: the frame was given its page's height rounded to the nearest pixel, up to 0.41 px short at about half of the widths
// of a phone (measured), so it had a scroll of its own with nowhere to go, and Safari on an iPhone gave it the swipe. The Weekly Report had the same on Dec 9 (2335.46 px in a 2335 px frame) and was the only one mended.
//   F. at 7 phone widths, on a screen of 3 pixels to 1, in each view: the frame isn't a hair shorter than its page, nor 3 px taller, and its page is locked, so it never takes a swipe
//   G. the page grows by 0.3 px, then by exactly 1: the frame follows (the hub used to wait for more than 1)
//   G also: 26 px more room under the page (what Glass does to it) and back: its padding is part of its height (Dec 30, Gemini)
//   L. Real trades while the font it asks for never arrives, so the frame's load event doesn't either: sized and locked all the same (Dec 30, Gemini). Chromium only: Safari's engine draws nothing until the font's sheet is in, so there is nothing to scroll
//   S. a swipe that starts on the frame moves the hub, not the frame (Chromium only: a real touch gesture). One at a time, and first on a bare page: where even that doesn't move (GitHub's machine, Dec 30) the swipes aren't run and the run says so
//   B. Profile Buckets' popup still scrolls inside itself
//   P. planted: the rounded height and no lock, as it was, fail F and G, on the Draft Board and on Profile Buckets; padding left out fails G's second half there; Real trades without its message fails L; a frame 40 px short with no lock takes the swipe, so S can fail
// Not covered: Safari on a real iPhone. Playwright's WebKit is the Mac's, which rounds the fraction away.
// Usage: [OFFLINE=1 TW_CSS=<sheet>] node tests/site/check_frames.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8842), ONLY=draft,pros, BROWSER=webkit, V=1.
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment, forecast } from './moments.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8842), OFF = process.env.OFFLINE === '1', BROWSER = process.env.BROWSER || 'chromium', ONLY = (process.env.ONLY || '').split(',').filter(Boolean);
const { [BROWSER]: engine } = await import(process.env.PW_MODULE || 'playwright');
let pass = 0, fail = 0; const sleep = ms => new Promise(r => setTimeout(r, ms));
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + JSON.stringify(x).slice(0, 400) : ''}`); return c; };
const L = '900000000000000001', M = { now: '2026-12-30T18:00Z', week: 17, type: 'regular' }, WIDTHS = [375, 376, 390, 393, 402, 414, 430], HOOK = '    function all() {';
const TYPE = { html: 'text/html', js: 'text/javascript', css: 'text/css', json: 'application/json' };
// what was live until Dec 30, put back into the page as it's served
const CUT = s => { const t = s.replace(/Math\.ceil\(document\.body\.getBoundingClientRect\(\)\.height\)/, 'document.body.offsetHeight').replace(/document\.documentElement\.style\.overflow = 'hidden';/, '').replace(/\.observe\(document\.body, \{ box: 'border-box' \}\)/, '.observe(document.body)'); if (t.length - s.length > -60) throw new Error('the planted fault isn’t all in'); return t; };
const CUT_HUB = s => { const t = s.replace('resizeBucketsFrame(d.body.getBoundingClientRect().height)', 'resizeBucketsFrame(d.body.offsetHeight)').replace("new ResizeObserver(measure).observe(d.body, { box: 'border-box' })", 'new ResizeObserver(measure).observe(d.body)').replace("e.data.type === 'dtc-trades-up'", "e.data.type === 'nothing'").replace(/(style\.height\) - n\) )>= 1\)/g, '$1> 1)'); if (t === s || t.includes('- n) >= 1)')) throw new Error('the planted fault isn’t all in the hub'); return t; };
const srv = http.createServer((q, r) => {
  const plant = q.url.startsWith('/__cut/'), u = decodeURIComponent(q.url.replace('/__cut/', '/').split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  let b = fs.readFileSync(f);
  if (u === '/index.html') { const s = b.toString('utf8'); if (!s.includes(HOOK)) throw new Error('hook'); b = s.replace(HOOK, `    window.__ev = s => eval(s);\n${HOOK}`); if (plant) b = CUT_HUB(b); }
  if (plant && /^\/(draft-board|bucket-explorer)\.html$/.test(u)) b = CUT(b.toString('utf8'));
  r.writeHead(200, { 'content-type': TYPE[f.split('.').pop()] || 'application/octet-stream' }); r.end(b);
}).listen(PORT);
const br = await engine.launch({ executablePath: BROWSER === 'chromium' ? process.env.CHROME_PATH || undefined : undefined });

async function open(base = '', stall = false) {
  const B = buildMoment(ROOT, M), ctx = await br.newContext({ viewport: { width: 402, height: 780 }, deviceScaleFactor: 3, isMobile: true, hasTouch: true, timezoneId: 'America/Chicago', reducedMotion: 'reduce' }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => { if (!/^ResizeObserver loop/.test(e.message)) errs.push(e.message.slice(0, 200)); });   // Safari's engine says so now and then, as check_tidy and check_paths know
  await page.clock.setFixedTime(new Date(M.now));
  await page.addInitScript(l => { localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: l, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }])); localStorage.setItem('dtv_hub_active_league_v2', l); }, L);
  const js = (r, x) => r.fulfill({ body: JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, r => {
    const url = r.request().url(), u = new URL(url);
    if (u.host.startsWith('localhost')) { const f = u.pathname.replace('/__cut/', '/').slice(1), g = B.files && B.files[f]; return g && fs.existsSync(path.join(ROOT, f)) ? js(r, g(JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')))) : r.continue(); }
    if (stall && /fonts\.googleapis/.test(u.host) && r.request().frame() !== page.mainFrame()) return;   // never answered
    if (/cdn\.tailwindcss/.test(u.host)) return OFF ? r.fulfill({ body: '' }) : r.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = (B.body || B.sl || {})[u.pathname.replace('/v1', '')]; return js(r, b !== undefined ? b : []); }
    if (/open-meteo/.test(u.host)) return js(r, forecast(url));
    return /fantasycalc|sleeper\.com/.test(u.host) ? r.fulfill({ status: 500, body: 'x' }) : r.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/${base}index.html#calc`); const ev = s => page.evaluate(x => window.__ev(x), s);
  for (let i = 0; i < 150 && !(await ev('P.length > 100').catch(() => 0)); i++) await sleep(200);
  await sleep(1500); return { ctx, page, ev, errs };
}
const size = (page, f) => f.evaluate(() => ({ box: innerHeight, page: +document.body.getBoundingClientRect().height.toFixed(3), lock: getComputedStyle(document.documentElement).overflowY === 'hidden' }));
const wrong = o => (o.page - o.box > 0.02 ? 'short' : o.box - o.page >= 3 && o.page > 760 ? 'tall' : !o.lock ? 'not locked' : '');
// the frame's height follows its page a moment later, longer on a busy machine: read until it fits twice running, or give up after three seconds (a planted fault never fits: half a second)
async function settled(page, f, tries = 25) { let good = 0, now; for (let i = 0; i < tries; i++) { await sleep(120); now = await size(page, f); good = wrong(now) ? 0 : good + 1; if (good === 2) break; } return now; }
// a line at the end of the page that grows a little at a time, over a whole pixel's worth of starting points
async function grow(page, f, tries) {
  const bad = []; await f.evaluate(() => { const d = document.createElement('div'); d.id = 'zzgrow'; d.style.cssText = 'height:0'; document.body.append(d); });
  for (const h of [0.3, 0.6, 0.9, 1.2, 2.2, 3.2, 3.5, 2.5]) { await f.evaluate(x => { document.getElementById('zzgrow').style.height = x + 'px'; }, h); const o = await settled(page, f, tries); if (o.page - o.box > 0.02) bad.push([h, o.box, o.page]); }
  await f.evaluate(() => document.getElementById('zzgrow').remove()); return bad;
}
async function pad(page, f, tries) {
  const bad = [], was = await f.evaluate(() => { const b = document.body, p = parseFloat(getComputedStyle(b).paddingBottom); b.dataset.zz = b.style.paddingBottom; return p; }); await settled(page, f, tries);
  for (const more of [26, 0]) { await f.evaluate(x => document.body.style.setProperty('padding-bottom', x + 'px', 'important'), was + more); const o = await settled(page, f, tries); if (o.page - o.box > 0.02 || o.box - o.page >= 3) bad.push([more, o.box, o.page]); }
  await f.evaluate(() => { document.body.style.removeProperty('padding-bottom'); if (document.body.dataset.zz) document.body.style.paddingBottom = document.body.dataset.zz; }); return bad;
}
// a finger drawn up 300 px from the middle of the screen: how far did the hub go, and the frame? Two ways to draw it, and three seconds for the page to follow
async function drag(page, at) {
  const c = await page.context().newCDPSession(page), was = await at(), moved = async () => { for (let i = 0; i < 12; i++) { await sleep(250); const n = await at(); if (n.some((x, k) => Math.abs(x - was[k]) > 5)) { await sleep(400); return true; } } return false; };
  await page.bringToFront(); await c.send('Input.synthesizeScrollGesture', { x: 200, y: 520, yDistance: -300, speed: 1500, gestureSourceType: 'touch' }).catch(() => {});
  if (!await moved()) { const t = (type, y) => c.send('Input.dispatchTouchEvent', { type, touchPoints: y == null ? [] : [{ x: 200, y }] }); await t('touchStart', 520); for (let y = 500; y >= 220; y -= 20) { await t('touchMove', y); await sleep(16); } await t('touchEnd'); await moved(); }
  const n = await at(); await c.detach().catch(() => {}); return n.map((x, k) => x - was[k]);
}
let line = Promise.resolve(), fingers = true; const alone = f => (line = line.then(f, f));   // one finger at a time: three pages share the browser
const swipe = (page, id) => alone(async () => { const f = await (await page.$('#' + id)).contentFrame(); await page.evaluate(() => window.scrollTo(0, 200)); await sleep(200); const [hub, frame] = await drag(page, async () => [await page.evaluate(() => scrollY), await f.evaluate(() => scrollY)]); return { hub, frame }; });
if (BROWSER === 'chromium') { const ctx = await br.newContext({ viewport: { width: 402, height: 780 }, isMobile: true, hasTouch: true }), page = await ctx.newPage(); await page.setContent('<div style="height:5000px">a bare page</div>'); const [m] = await drag(page, async () => [await page.evaluate(() => scrollY)]); fingers = m > 100; if (!fingers) console.log(`note S. a swipe moves nothing on this machine, not even a bare page (${m} px): the swipes on the frames aren't run here`); await ctx.close(); }
const FRAMES = {
  draft: { id: 'draft-frame', name: 'Draft Board', go: `(switchTab('draft'), 1)`, ready: () => !!document.querySelector('#dbNlSub button'), views: ['board', 'players', 'odds', 'avail', 'list'],
    set: v => { const c = s => { const b = document.querySelector(s); if (!b) throw new Error('no ' + s); b.click(); }; c(`#dbNlSub [data-dbsub="${v === 'list' ? 'avail' : v}"]`); if (v === 'list') c('#rail [data-opt="look"][data-val="rows"]'); else if (v === 'avail') c('#rail [data-opt="look"][data-val="cards"]'); } },
  pros: { id: 'pros-frame', name: 'Prospects', go: `(switchTab('pros'), 1)`, ready: () => document.body.offsetHeight > 2000 },
  buckets: { id: 'buckets-frame', name: 'Profile Buckets', go: `(switchTab('buckets'), 1)`, ready: () => !!document.querySelector('#bkNlTabs [data-bksub]') && document.body.offsetHeight > 900 },
  report: { id: 'report-frame', name: 'Weekly Report', go: `(switchTab('report'), 1)`, ready: () => document.body.offsetHeight > 1200 },
  trades: { id: 'trades-frame', name: 'Real trades', go: `(switchTab('trades'), 1)`, ready: () => document.body.offsetHeight > 1500 },
  rook: { id: 'rookbeta-frame', name: 'Rookies 2.0', go: `(ROOK_BETA = true, switchTab('rookies'), 1)`, ready: () => document.body.offsetHeight > 900 },
};
async function look(S, k) { const F = FRAMES[k]; await S.ev(F.go); let f = null; for (let i = 0; i < 100; i++) { await sleep(150); f = await S.page.$('#' + F.id).then(e => e && e.contentFrame()).catch(() => null); if (f && await f.evaluate(F.ready).catch(() => 0)) break; } await sleep(900); return f; }

async function one(k) {
  const F = FRAMES[k], S = await open(), f = await look(S, k); if (!ok(`${F.name}: opens in its frame`, f && await f.evaluate(F.ready).catch(() => 0))) { await S.ctx.close(); return; }
  for (const v of F.views || ['']) {
    if (v) await f.evaluate(F.set, v); const bad = [];
    for (const w of WIDTHS) { await S.page.setViewportSize({ width: w, height: 780 }); const o = await settled(S.page, f); if (wrong(o)) bad.push([w, wrong(o), o.box, o.page]); }
    ok(`F. ${F.name}${v ? ', ' + v : ''}: as tall as its page and locked, at ${WIDTHS.length} widths`, !bad.length, bad);
  }
  await S.page.setViewportSize({ width: 402, height: 780 }); await settled(S.page, f);
  { const bad = await grow(S.page, f); ok(`G. ${F.name}: the frame follows its page by a third of a pixel and by one`, !bad.length, bad); }
  { const bad = await pad(S.page, f); ok(`G. ${F.name}: and by the room under it`, !bad.length, bad); }
  if (fingers && BROWSER === 'chromium') { const m = await swipe(S.page, F.id); ok(`S. ${F.name}: a swipe on it moves the hub, not the frame`, m.hub > 150 && m.frame === 0, m); }
  if (k === 'buckets') {
    const p = await f.evaluate(async () => { const t = [...document.querySelectorAll('button, [role="button"]')].find(b => b.offsetParent && /Blue Chip/.test(b.textContent)); if (!t) return { none: 1 }; t.click(); await new Promise(r => setTimeout(r, 900));
      const b = ['wrmModalBody', 'modalBodyScroll'].map(i => document.getElementById(i)).find(x => x && x.offsetParent); if (!b) return { none: 2 }; b.scrollTop = 200; return { room: b.scrollHeight - b.clientHeight, at: b.scrollTop, way: getComputedStyle(b).overflowY }; });
    ok("B. Profile Buckets: a tier's popup scrolls inside itself", p.way === 'auto' && p.room > 50 && p.at > 40, p);
  }
  ok(`${F.name}: no page errors`, !S.errs.length, S.errs); await S.ctx.close();
}
async function planted() {
  const S = await open('__cut/'); let f = await look(S, 'buckets'); const bk = [];
  for (const w of WIDTHS) { await S.page.setViewportSize({ width: w, height: 780 }); if (!wrong(await settled(S.page, f, 4))) bk.push(w); }
  ok('P. Profile Buckets as it was: no lock, at any width', !bk.length, bk); { const g = await grow(S.page, f, 4); ok('P. Profile Buckets as it was: the frame doesn’t follow its page by a hair', g.length > 0, g); }
  await S.page.setViewportSize({ width: 402, height: 780 }); f = await look(S, 'draft'); await f.evaluate(FRAMES.draft.set, 'list'); const bad = [];
  for (const w of WIDTHS) { await S.page.setViewportSize({ width: w, height: 780 }); const o = await settled(S.page, f, 4); if (o.page - o.box > 0.02) bad.push(w); if (!wrong(o)) bad.push('passed at ' + w); }
  ok('P. the Draft Board as it was: short at some width, no lock at any', bad.length > 0 && bad.every(x => typeof x === 'number'), bad);
  await S.page.setViewportSize({ width: 402, height: 780 }); await settled(S.page, f, 4); { const g = await grow(S.page, f, 4); ok('P. the Draft Board as it was: the frame doesn’t follow its page by a hair', g.length > 0, g); }
  { const g = await pad(S.page, f, 4); ok('P. the Draft Board as it was: nor the room under it', g.length > 0, g); }
  if (fingers && BROWSER === 'chromium') { await S.page.evaluate(() => { document.getElementById('draft-frame').style.maxHeight = `${parseFloat(document.getElementById('draft-frame').style.height) - 40}px`; }); await sleep(300);
    const o = await size(S.page, f), m = await swipe(S.page, 'draft-frame'); ok('P. a frame 40 px short with no lock takes the swipe', m.frame > 0, { ...o, ...m }); }
  await S.ctx.close();
}
// the font's sheet never comes: the frame's load event waits for it, its cards don't
async function slowFont(base = '') {
  const S = await open(base, true); await S.ev(FRAMES.trades.go); let f = null, up = 0; for (let i = 0; i < 80 && !up; i++) { await sleep(150); f = await S.page.$('#trades-frame').then(e => e && e.contentFrame()).catch(() => null); up = f && await f.evaluate(() => document.querySelectorAll('#list .t:not([aria-hidden])').length > 20).catch(() => 0); }
  const state = f && await f.evaluate(() => document.readyState), o = f && up ? await settled(S.page, f, base ? 4 : 25) : {}; await S.ctx.close(); return { up: !!up, state, ...o };
}
async function late() {
  const a = await slowFont(); ok('L. Real trades, its font never arriving: its cards are up, its load event isn\'t, and it is sized and locked', a.up && a.state !== 'complete' && !wrong(a), a);
  const b = await slowFont('__cut/'); ok('P. ... and without its message it is left short, with a scroll of its own', b.up && b.state !== 'complete' && !!wrong(b), b);
}
const jobs = [...Object.keys(FRAMES).map(k => [k, () => one(k)]), ['plant', planted], ...(BROWSER === 'chromium' ? [['late', late]] : [])].filter(([k]) => !ONLY.length || ONLY.includes(k));
await Promise.all([0, 1, 2].map(async () => { while (jobs.length) { const [k, j] = jobs.shift(); try { await j(); } catch (e) { ok(`${k}: ran to the end`, false, e.message.slice(0, 300)); } } }));
console.log(`\n## Framed pages (${BROWSER}): ${pass} passed, ${fail} failed`);
await br.close(); srv.close(); process.exit(fail ? 1 : 0);
