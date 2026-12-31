// Self-test of Scout → Signals' cards of Dec 30 2026 (January's version): the Trade Chart's tags that held up (J79), each only for the kind of team it was tested for, and the free back
// next in line behind a starter who is out (J80). Headless Chromium on the made-up league (moments.mjs), no network. The tags themselves are check_strat_track.mjs's.
//   A. a contender, a rebuilder and a team in between: which cards, in which order; who is on each, under each of the three filters, worked out again from the tag map; the words' figures
//   B. next man up: made-up depth charts, one case at a time
//   C. the strip's counts; no redraft values; no depth charts, and charts that come late; the season over; no league
//   D. phones, 390 and 360: nothing scrolls sideways, everything you tap is at least 44px
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [PART=A,B] [V=1] [SHOT=<folder>] node tests/site/check_scout_held.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildMoment } from './moments.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8861), OFF = process.env.OFFLINE === '1', HOOK = '    function all() {';
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));
let pass = 0, fail = 0, ran = 0; const sleep = ms => new Promise(r => setTimeout(r, ms)), PARTS = (process.env.PART || 'A,B,C,D').split(','), part = k => { const y = PARTS.includes(k); if (y) ran++; return y; };
const ok = (m, c, x) => { if (c) pass++; else fail++; if (!c || process.env.V) console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x !== undefined ? ' :: ' + String(typeof x === 'string' ? x : JSON.stringify(x)).slice(0, 600) : ''}`); return c; };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK, `    window.__ev = s => eval(s);\n${HOOK}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const SLOTS9 = ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], lg = id => ({ id, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: SLOTS9, me: 'Team1', qbValMode: 'auto' });
const TUE = { now: '2026-12-22T15:00:00Z', week: 16, type: 'regular' }, OVER = { now: '2027-01-20T18:00:00Z', week: 18, type: 'post' };

// o: { width, dead: url => bool, late: promise the depth charts wait for, none: no league saved }
async function open(M, o = {}) {
  const B = buildMoment(ROOT, M), phone = (o.width || 1280) < 500, ctx = await browser.newContext({ viewport: { width: o.width || 1280, height: 900 }, timezoneId: 'America/Chicago', hasTouch: phone, isMobile: phone }), page = await ctx.newPage(), errs = [], dead = o.dead || (() => false);
  await page.clock.setFixedTime(new Date(M.now)); page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 220)));
  if (!o.none) await page.addInitScript(([sv, act]) => { try { if (!localStorage.getItem('dtv_hub_active_league_v2')) { localStorage.setItem('dtv_hub_active_league_v2', act); localStorage.setItem('dtv_hub_leagues_v2', sv); } } catch (e) { /* */ } }, [JSON.stringify([lg(B.L)]), B.L]);
  const js = (route, x) => route.fulfill({ body: JSON.stringify(x), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, async route => { const url = route.request().url(), u = new URL(url);
    if (dead(url)) return u.host.startsWith('localhost') ? route.fulfill({ status: 404, body: '' }) : route.fulfill({ status: 503, body: 'x', headers: { 'access-control-allow-origin': '*' } });
    if (u.host.startsWith('localhost')) { const f = u.pathname.slice(1), g = B.files[f]; if (o.late && f === 'data/depth-chart.json') await o.late; return g && fs.existsSync(path.join(ROOT, f)) ? js(route, g(J(f))) : route.continue(); }
    if (/cdn\.tailwindcss\.com/.test(u.host)) return OFF ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.com/.test(u.host)) return js(route, B.sleeperProj(url));
    if (/api\.sleeper\.app/.test(u.host)) { if (/schedule\/nfl/.test(u.pathname)) return js(route, B.schedOf(+u.pathname.split('/').pop())); const b = B.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
    if (/fantasycalc|raw\.githubusercontent|open-meteo/.test(u.host)) return route.fulfill({ status: 500, body: 'x' }); return route.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#scout`);
  const ev = s => page.evaluate(x => window.__ev(x), s), until = async (e, ms = 20000) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await ev(e)) return true; } catch (x) { /* */ } await sleep(200); } return false; };
  const S = { B, ctx, page, errs, ev, until };
  if (o.wait !== false) S.up = await until(`owners.length >= 8 && !!strategyTagMap() && !!SCOUT_RPT && !!DC.data && !!SELL && !!document.querySelector('[data-bscard="buy"]')`);
  S.set = async (win, view = 'suggested') => { await ev(`(() => { localStorage.setItem('dtc_bswin_' + activeLeague.id, '${win}'); localStorage.setItem('dtc_bsview', '${view}'); st.scoutAll = { bs_cbuy: 1, bs_csell: 1, bs_rgate: 1, bs_next: 1, bs_age: 1 }; renderBuySell(); })()`); };
  S.cards = () => page.evaluate(() => [...document.querySelectorAll('#buySellBox [data-bscard]')].map(c => ({ k: c.dataset.bscard, ids: [...c.querySelectorAll(':scope > .divide-y [data-player]')].map(b => +b.dataset.player), txt: c.textContent.replace(/\s+/g, ' ') })));
  return S;
}
const same = (a, b) => JSON.stringify([...a].sort((x, y) => x - y)) === JSON.stringify([...b].sort((x, y) => x - y));

if (part('A')) {
  const S = await open(TUE); ok('A: the page is up', S.up, S.errs);
  const men = await S.ev(`(() => { const T0 = strategyTagMap(); return P.filter(q => q && !q.pick && !q.alt && (V[q.id] || 0) > 0 && T0.has(q.id)).map(q => ({ id: q.id, own: OWN[q.id] || '', v: V[q.id], ...T0.get(q.id) })); })()`), me = await S.ev('ME');
  const want = (f, side, view) => men.filter(f).filter(m => (view === 'all' ? true : view === 'mine' ? m.own === me : side === 'buy' ? m.own !== me : m.own === me)).map(m => m.id), C = { cbuy: [m => m.c === 'BUY', 'buy'], csell: [m => m.c === 'SELL', 'sell'], rgate: [m => m.r === 'SELL' && m.kr === 'rsell_gate', 'sell'] };
  ok('A: the made-up league has men with every tag, on your roster and off it', Object.entries(C).every(([k, [f]]) => men.some(m => f(m) && m.own !== me)) && men.some(m => C.csell[0](m) && m.own === me), Object.fromEntries(Object.entries(C).map(([k, [f]]) => [k, men.filter(f).length])));
  for (const [win, order] of [['contender', ['cbuy', 'buy', 'csell', 'cold', 'hot', 'age', 'young', 'next']], ['rebuild', ['age', 'rgate', 'buy', 'cold', 'hot', 'young', 'next']]]) {
    for (const view of ['suggested', 'mine', 'all']) {
      await S.set(win, view); const L = await S.cards(), by = Object.fromEntries(L.map(c => [c.k, c]));
      ok(`A ${win}, ${view}: the cards, in order`, JSON.stringify(L.map(c => c.k)) === JSON.stringify(order), L.map(c => c.k));
      for (const k of win === 'contender' ? ['cbuy', 'csell'] : ['rgate']) { const w = want(...C[k], view); ok(`A ${win}, ${view}: ${k} is everyone with the tag, and nobody else (${w.length})`, by[k] && same(by[k].ids, w), { got: by[k] && by[k].ids, want: w });
        if (view === 'all') ok(`A ${win}: ${k}, the most valuable first`, by[k].ids.every((id, i) => !i || men.find(m => m.id === id).v <= men.find(m => m.id === by[k].ids[i - 1]).v)); } }
    if (process.env.SHOT) { await S.set(win); await S.ev('(() => { st.scoutAll = {}; renderBuySell(); })()'); await S.page.screenshot({ path: `${process.env.SHOT}/scout_${win}.png`, fullPage: true }); }
  }
  await S.set('contender', 'all'); let L = await S.cards(), t = Object.fromEntries(L.map(c => [c.k, c.txt]));
  ok('A: the buys say what they were worth, and what they cost', /53% more points that season/.test(t.cbuy) && /9 of 9 summers/.test(t.cbuy) && /worth 11% less than similar/.test(t.cbuy) && /210 men/.test(t.cbuy) && /midseason hasn't been tested/.test(t.cbuy), t.cbuy);
  ok('A: the sells: 33% fewer, and what you give up', /33% (less|fewer)/.test(t.csell) && /259 men/.test(t.csell) && /11% more/.test(t.csell), t.csell);
  const irs = men.filter(m => m.kc === 'csell_ir'); if (irs.length) ok('A: a man out for the season says so', /Out for the season, still worth a lot/.test(t.csell)); else console.log('note A: nobody is out for the season with the tag on these prices');
  await S.set('rebuild', 'all'); L = await S.cards(); t = Object.fromEntries(L.map(c => [c.k, c.txt]));
  ok('A: a rebuilder: price ahead −38%, 7 of 9; age −48%, 8 of 9', /38% (less|fewer)/.test(t.rgate) && /7 of 9/.test(t.rgate) && /119 men/.test(t.rgate) && /48% fewer/.test(t.age) && /8 of 9/.test(t.age), [t.rgate, t.age]);
  ok("A: the tags that weren't shown have no card, and the page says so", !L.some(c => /young Rebuilder|28 or older/.test(c.txt)) && await S.page.evaluate(() => /left out: the Trade Chart's young Rebuilder BUY/.test(document.getElementById('scoutBuys').textContent)));
  await S.set('contender', 'all'); t = Object.fromEntries((await S.cards()).map(c => [c.k, c.txt])); ok("A: a contender isn't told a rebuilder's record", !/For a rebuilder/.test(t.age), t.age);
  await S.ev(`(() => { const f = teamArchetype; window.__ta = f; })()`); await S.ev(`localStorage.setItem('dtc_bswin_' + activeLeague.id, 'auto')`);
  const auto = await S.ev(`(() => { renderBuySell(); return teamArchetype(ME).archetype; })()`), kA = (await S.cards()).map(c => c.k).join();
  ok(`A: Auto follows the League tab's reading (${auto})`, kA === ({ contender: 'cbuy,buy,csell,cold,hot,age,young,next', rebuild: 'age,rgate,buy,cold,hot,young,next' }[auto] || 'buy,cold,hot,age,young,next'), kA);
  const mid = await S.ev(`(() => { const f = teamArchetype; teamArchetype = o => ({ ...f(o), archetype: 'retool', label: 'Retool' }); renderBuySell(); const o = { k: [...document.querySelectorAll('#buySellBox [data-bscard]')].map(c => c.dataset.bscard).join(), t: document.getElementById('buySellBox').textContent, strip: document.getElementById('scStrip').textContent.replace(/\\s+/g, ' '), n: SC_NL.now + SC_NL.tag }; teamArchetype = f; renderBuySell(); return o; })()`);
  ok('A: a team in between sees no contender or rebuilder card, chip or count, and is told where they are', mid.k === 'buy,cold,hot,age,young,next' && !/also (BUY|SELL) · (this season|years 2–3)/.test(mid.t) && !/For a rebuilder/.test(mid.t) && /Set Contender or Rebuilder/.test(mid.t) && !mid.n && /Buy · role risers/i.test(mid.strip), { k: mid.k, n: mid.n, strip: mid.strip });
  // the same man on two cards: each says so
  await S.set('contender', 'all'); const two = await S.ev(`(() => { const L = [...document.querySelectorAll('[data-bscard="cbuy"] [data-player]')].map(b => +b.dataset.player), A = P.filter(q => q && !q.pick && (sellInfo(q) || {}).flag).map(q => q.id), id = L.find(x => A.includes(x)); if (id == null) return null; let r = document.querySelector('[data-bscard="cbuy"] [data-player="' + id + '"]'); while (r && !/items-start justify-between/.test(r.className)) r = r.parentElement; return r.textContent; })()`);
  if (two) ok("A: a buy who is also an age sell says so on his row", /also SELL (NOW|WINDOW) · next season/.test(two), two); else console.log('note A: no buy is an age sell on these prices');
  ok('A: no page errors', !S.errs.length, S.errs); await S.ctx.close();
}

if (part('B')) {
  const S = await open(TUE); await S.set('contender');
  const r = await S.ev(`(() => { const D0 = DC.data, free = P.filter(q => q && !q.pick && q.pos === 'RB' && !OWN[q.id] && sidOf(q) && !SID_OWNER[sidOf(q)]).slice(0, 4), held = P.filter(q => q && !q.pick && q.pos === 'RB' && OWN[q.id] && OWN[q.id] !== ME && sidOf(q)), old = held.find(q => Number(q.age) >= 27), kid = held.find(q => Number(q.age) < 25), e = (q, o, inj) => ({ sid: sidOf(q), n: q.name, slot: 'RB', o, inj: inj || '', gid: '' });
    const at = rows => { DC.data = { ...D0, teams: { AAA: rows } }; renderBuySell(); scStrip(); const c = document.querySelector('[data-bscard="next"]'); return { ids: [...c.querySelectorAll('.divide-y [data-player]')].map(b => +b.dataset.player), at: [...document.querySelectorAll('#buySellBox [data-bscard]')].indexOf(c), t: c.textContent.replace(/\\s+/g, ' '), strip: (document.getElementById('scStrip').textContent.replace(/\\s+/g, ' ').match(/Open handcuffs(.*)$/) || [])[1] || '' }; };
    const o = { a: free[0].id, b: free[1].id, starter: old.name };
    for (const [k, inj] of [['out', 'Out'], ['doubt', 'Doubtful'], ['ir', 'IR'], ['sus', 'Sus'], ['pup', 'PUP'], ['q', 'Questionable'], ['ok', '']]) o[k] = at([e(kid, 1, inj), e(free[0], 2)]);
    o.age = at([e(old, 1), e(free[0], 2)]); o.taken = at([e(kid, 1, 'Out'), e(held.find(q => q !== kid && q !== old), 2), e(free[0], 3)]); o.hurt2 = at([e(kid, 1, 'Out'), e(free[0], 2, 'IR'), e(free[1], 3)]); o.q2 = at([e(kid, 1, 'Out'), e(free[0], 2, 'Questionable')]); o.noprice = at([e(kid, 1, 'Out'), { sid: '99999991', n: 'Deep <b>Backup</b>', slot: 'RB', o: 2, inj: '', gid: '' }]); { const c = document.querySelector('[data-bscard="next"]'); o.noprice.tag = !!c.querySelector('b'); o.noprice.bad = /undefined|NaN|null/.test(c.textContent); } o.moved = at([e(free[0], 1), e(kid, 2, 'IR'), e(free[1], 3)]); o.kid = kid.name;
    const x = P[free[2].id].name; P[free[2].id].name = '<img src=x onerror=window.__bad=1>'; o.esc = at([{ ...e(kid, 1, 'Out'), n: '<img src=x onerror=window.__bad=1>' }, e(free[2], 2)]); P[free[2].id].name = x; o.bad = !!window.__bad || !!document.querySelector('[data-bscard="next"] img[src="x"]');
    DC.data = D0; renderBuySell(); return o; })()`);
  for (const k of ['out', 'doubt', 'ir', 'sus', 'pup']) ok(`B: the starter is ${k}: his free backup is on the card, and why`, same(r[k].ids, [r.a]) && r[k].t.includes(`Next behind ${r.kid}`) && /1 behind a starter who's out/.test(r[k].strip), r[k]);
  ok('B: with a man to add, the card is second; with nobody, last', r.out.at === 1 && r.ok.at === 7, [r.out.at, r.ok.at]);
  ok('B: a Questionable starter, or a healthy one: nobody', !r.q.ids.length && !r.ok.ids.length && /No free back is next in line/.test(r.ok.t), [r.q, r.ok]);
  ok("B: an older starter who plays isn't a reason; the strip still counts the 🧲", !r.age.ids.length && /1 🧲/.test(r.age.strip) && /0 behind a starter/.test(r.age.strip), r.age);
  ok('B: the next man is on a roster: nobody, not the third back', !r.taken.ids.length, r.taken);
  ok('B: the backup is hurt too: the next healthy one', same(r.hurt2.ids, [r.b]), r.hurt2); ok('B: a Questionable backup still counts', same(r.q2.ids, [r.a]), r.q2);
  ok("B: a free backup who isn't on the price list is named, not just counted", r.noprice.t.includes(`Deep <b>Backup</b> · Next behind ${r.kid}`) && /Not on the price list/.test(r.noprice.t) && /1 behind a starter who's out/.test(r.noprice.strip) && r.noprice.at === 1 && !r.noprice.tag && !r.noprice.bad, r.noprice);
  ok("B: a free back who is first on the chart himself isn't marked (tested, not shown)", !r.moved.ids.length, r.moved);
  ok('B: markup in a name stays text', !r.bad); ok('B: what it was worth, and how rough', /2\.2 points a game/.test(r.out.t) && /51 cases/.test(r.out.t) && /7 of 7 seasons/.test(r.out.t), r.out.t);
  ok('B: no page errors', !S.errs.length, S.errs); await S.ctx.close();
}

if (part('C')) {
  let S = await open(TUE); await S.set('contender');
  const c = await S.ev(`(() => { const coldOn = new Set((SCOUT_RPT.ed.cold || []).map(r => normName(r[0]) + '|' + r[1])); const T0 = strategyTagMap(), strip = () => document.getElementById('scStrip').textContent.replace(/\\s+/g, ' '), mine = f => P.filter(q => q && !q.pick && !q.alt && (V[q.id] || 0) > 0 && T0.has(q.id) && f(T0.get(q.id)) && OWN[q.id] === ME), age = q => !!(sellInfo(q) || {}).flag || coldOn.has(normName(q.name) + '|' + q.pos);   /* on the age list or the cold one: counted there */
    const o = { now: P.filter(q => q && !q.pick && !q.alt && (V[q.id] || 0) > 0 && T0.has(q.id) && T0.get(q.id).c === 'BUY' && OWN[q.id] !== ME).length, tag: mine(t => t.c === 'SELL').filter(q => !age(q)).length, con: strip() };
    localStorage.setItem('dtc_bswin_' + activeLeague.id, 'rebuild'); renderBuySell(); o.reb = strip(); o.rtag = mine(t => t.kr === 'rsell_gate' && t.r === 'SELL').filter(q => !age(q)).length; o.nl = { ...SC_NL };
    { const f = sellInfo, one = mine(t => t.c === 'SELL').find(q => !age(q)); localStorage.setItem('dtc_bswin_' + activeLeague.id, 'contender'); renderBuySell(); const b = { ...SC_NL }; if (one) { sellInfo = p => (p && p.id === one.id ? { ...(f(p) || {}), flag: 'now', age: 31, ppg: 14, pct: 30, n: 10, k: 3, ask: 3000 } : f(p)); try { renderBuySell(); } catch (e) { o.threw = String(e); } o.both = [b.tag, SC_NL.tag, b.age, SC_NL.age]; sellInfo = f; renderBuySell(); const list = SCOUT_RPT.ed.cold, row = [one.name, one.pos, one.team || '', 15, 9, 12]; if (list) { list.push(row); renderBuySell(); o.cold = [b.tag, SC_NL.tag, b.cold, SC_NL.cold]; list.pop(); renderBuySell(); } } }
    const r0 = P.map(p => p.rdv); P.forEach(p => { p.rdv = 0; }); STRAT_MEMO.key = ''; localStorage.setItem('dtc_bswin_' + activeLeague.id, 'contender'); renderBuySell(); o.none = document.querySelector('[data-bscard="cbuy"]').textContent; P.forEach((p, i) => { p.rdv = r0[i]; }); STRAT_MEMO.key = ''; renderBuySell(); return o; })()`);
  ok('C: the strip counts the buys for this season beside the risers', c.now > 0 && c.con.includes(`${c.now} now ·`), c); ok('C: ... and the sells by price, a man who is an age sell too counted once', (c.tag ? c.con.includes(`${c.tag} by price`) : !/by price/.test(c.con)) && (c.rtag ? c.reb.includes(`${c.rtag} by price`) : !/by price/.test(c.reb)), c);
  ok('C: a man running cold who is a sell by price too is counted once', c.cold && c.cold[1] === c.cold[0] - 1 && c.cold[3] === c.cold[2] + 1, c.cold);
  ok('C: a man who is both is counted with the age sells, once', c.both && !c.threw && c.both[1] === c.both[0] - 1 && c.both[3] === c.both[2] + 1, [c.both, c.threw]);
  const up = await S.ev(`(() => { const keep = move30, was = localStorage.getItem('dtc_wmode_' + activeLeague.id); move30 = () => 40; localStorage.setItem('dtc_wmode_' + activeLeague.id, 'rebuild'); try { renderScout(); const v = document.getElementById('view-scout').textContent; return { yr: /Aging vet|Yr 2|Rookie/.test(v), chip: (v.match(/30d riser|30.day riser/i) || [null])[0] }; } finally { move30 = keep; was === null ? localStorage.removeItem('dtc_wmode_' + activeLeague.id) : localStorage.setItem('dtc_wmode_' + activeLeague.id, was); renderScout(); } })()`);
  ok('C: no 30-day riser chip on the waiver list, with everyone up 40% in 30 days (J81: it was no reason to add a man)', up.yr && !up.chip, up);
  ok("C: a rebuilder's strip has role risers only", /Buy · role risers/i.test(c.reb) && !/ now ·/.test(c.reb), c.reb); ok('C: no redraft values: the card says what is missing', /Needs FantasyCalc's redraft values/.test(c.none), c.none);
  ok('C: no page errors', !S.errs.length, S.errs); await S.ctx.close();
  let go; const late = new Promise(r => { go = r; }); S = await open(TUE, { late, wait: false }); await S.until(`owners.length >= 8 && !!strategyTagMap() && !!SCOUT_RPT && !!document.querySelector('[data-bscard="buy"]')`); await S.ev("switchTab('scout')"); await S.set('contender');
  let t = Object.fromEntries((await S.cards()).map(x => [x.k, x.txt])); ok('C: the depth charts on their way: the card says so', /Loading the depth charts/.test(t.next), t.next); go();
  ok('C: ... and fills in by itself', await S.until(`!!DC.data && !/Loading the depth charts/.test(document.querySelector('[data-bscard="next"]').textContent)`, 8000)); await S.ctx.close();
  S = await open(TUE, { dead: u => /depth-chart\.json/.test(u), wait: false }); await S.until(`owners.length >= 8 && !!strategyTagMap() && !!SCOUT_RPT && !!DC.err`); await S.ev("switchTab('scout')"); await S.set('contender'); t = Object.fromEntries((await S.cards()).map(x => [x.k, x.txt])); ok("C: no depth charts: it says they didn't load", /The depth charts didn't load/.test(t.next), t.next); ok('C: ... no page errors', !S.errs.length, S.errs); await S.ctx.close();
  S = await open(OVER, { wait: false }); await S.until(`owners.length >= 8 && !!strategyTagMap() && !!document.querySelector('[data-bscard="buy"]')`); await S.set('contender'); await S.until(`!document.querySelector('[data-bscard="next"]')`); const k = (await S.cards()).map(x => x.k); ok('C: the season over: no next man up, the rest stays', !k.includes('next') && k[0] === 'cbuy', k); ok('C: ... no page errors', !S.errs.length, S.errs); await S.ctx.close();
  for (const [now, off] of [['2027-01-20T18:00:00Z', true], ['2027-01-31T18:00:00Z', true], ['2027-02-02T18:00:00Z', false], ['2027-06-10T18:00:00Z', false]]) {
    S = await open({ ...OVER, now }, { wait: false }); await S.until(`owners.length >= 8 && !!strategyTagMap() && !!document.querySelector('[data-bscard="cbuy"], [data-bscard="buy"]')`); await S.set('contender', 'all'); const L = Object.fromEntries((await S.cards()).map(x => [x.k, x])), chips = await S.page.evaluate(() => /also (BUY|SELL) · this season/.test(document.getElementById('buySellBox').textContent));
    ok(`C ${now.slice(0, 10)}: ${off ? "the contender's two cards wait for Feb 1 and say why" : 'they are back, about next season'}`, off ? !L.cbuy.ids.length && !L.csell.ids.length && /Back on Feb 1/.test(L.cbuy.txt) && /Back on Feb 1/.test(L.csell.txt) : L.cbuy.ids.length > 0 && L.csell.ids.length > 0 && /Buy · points next season/.test(L.cbuy.txt) && /\d+ next season · /.test(L.cbuy.txt) && !/Back on Feb 1/.test(L.cbuy.txt + L.csell.txt), [L.cbuy.txt.slice(0, 300), L.csell.txt.slice(0, 200)]);
    ok(`C ${now.slice(0, 10)}: nothing on them says "this season"`, !chips && !/this season/.test(L.cbuy.txt + L.csell.txt), [chips, (L.cbuy.txt + L.csell.txt).match(/.{40}this season.{20}/)]); await S.set('rebuild', 'all'); ok(`C ${now.slice(0, 10)}: the rebuilder's stay`, (await S.cards()).some(x => x.k === 'rgate' && x.ids.length > 0)); ok('C: ... no page errors', !S.errs.length, S.errs); await S.ctx.close(); }
  S = await open(TUE, { none: true, wait: false }); await S.until(`P.length > 100 && !!document.querySelector('[data-bscard="buy"]')`); const n = (await S.cards()).map(x => x.k); ok("C: no league: the cards that don't need one", n.join() === 'buy,cold,hot,age,young', n); ok('C: ... no page errors', !S.errs.length, S.errs); await S.ctx.close();
}

if (part('D')) for (const width of [390, 360]) {
  const S = await open(TUE, { width }); ok(`D ${width}: the page is up`, S.up, S.errs);
  for (const win of ['contender', 'rebuild']) { await S.set(win, 'all'); await sleep(300);
    const m = await S.page.evaluate(() => { const v = document.getElementById('buySellBox'), w = window.innerWidth; return { wide: document.documentElement.scrollWidth > w + 1, out: [...v.querySelectorAll('*')].filter(e => e.offsetParent && e.getBoundingClientRect().right > w + 1).slice(0, 3).map(e => e.textContent.slice(0, 60)), low: [...document.querySelectorAll('#scStrip button, #buySellBox button:not([data-player])')].filter(e => e.offsetParent && e.getBoundingClientRect().height < 43.5).map(e => e.textContent.trim().slice(0, 30)) }; });
    ok(`D ${width}, ${win}: nothing scrolls sideways`, !m.wide && !m.out.length, m); if (!OFF) ok(`D ${width}, ${win}: everything you tap is 44px or taller`, !m.low.length, m.low);
    if (process.env.SHOT) { await S.set(win); await S.ev('(() => { st.scoutAll = {}; renderBuySell(); })()'); await S.page.screenshot({ path: `${process.env.SHOT}/scout_${win}_${width}.png`, fullPage: true }); } }
  ok(`D ${width}: no page errors`, !S.errs.length, S.errs); await S.ctx.close();
}
await browser.close(); srv.close();
if (!ran) { console.log('no part ran'); process.exit(2); }
console.log(`\n${fail ? `${fail} FAILED, ` : ''}${pass} passed`); process.exit(fail ? 1 : 0);
