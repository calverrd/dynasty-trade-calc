// J77, step 2: the page's own Finder, with our reading of the lineup added to its score, in the leagues of J74. No result read. -> TRADE_LAB/added/NAME.json, one list a run
//   PW_MODULE=<playwright> [CHROME_PATH=<chrome>] [PORT=] [ONLY=regex] node finder_add.mjs TRADE_LAB PART OF RUNS      RUNS: a comma list. s0, s2, r2: whose readings (s shuffled, r real: adds/NAME.json, mix.py adds) and how many points of the page's score 1% of the lineup is worth. closest, hit: the page as it is, set to that goal for all four teams (hit: each young man's 2.0 odds from odds/NAME.json, mix.py odds)
// The one change to the page for s and r: in partnerIdeas, right after its own Hit and Hold bonuses, weight x reading is added to a trade's score. The value window, the need gate, the 150 card checks, the card's yes on both sides and the order inside its tiers are the page's.
import fs from 'fs'; import http from 'http'; import path from 'path'; import { fileURLToPath } from 'url';
const [LAB, PART, OF, RUNS] = [process.argv[2], +process.argv[3], +process.argv[4], (process.argv[5] || '').split(',').filter(Boolean)], ROOT = path.resolve(path.dirname(fileURLToPath(import.meta.url)), '..', '..', '..'), OUT = path.join(LAB, 'added');
if (!LAB || !(OF > 0) || !RUNS.length || RUNS.some(r => !/^([sr]\d+(\.\d+)?|closest|hit)$/.test(r))) { console.error('usage: node finder_add.mjs TRADE_LAB PART OF RUNS'); process.exit(1); }
const { chromium } = await import(process.env.PW_MODULE || 'playwright'), PORT = +(process.env.PORT || 8930 + PART); fs.mkdirSync(OUT, { recursive: true });
const HOOK = 'ideaHitBonus(ideas); ideaHoldBonus(ideas);\n      ideas.sort((a, b) => (a.warn', ADD = 'ideaHitBonus(ideas); ideaHoldBonus(ideas); if (window.__add) ideas.forEach(x => { x.score += window.__add(meKey, partner, x.send, x.recv); });\n      ideas.sort((a, b) => (a.warn';
const srv = http.createServer((q, r) => { const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u); if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); return r.end(); }
  let b = fs.readFileSync(f); if (u === '/index.html') { b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {'); if (b.split(HOOK).length !== 2) throw new Error("the Finder's bonuses aren't where they were"); b = b.replace(HOOK, ADD); } r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : 'text/javascript' }); r.end(b); }).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}), J = f => JSON.parse(fs.readFileSync(f, 'utf8')), t0 = Date.now();
for (const file of fs.readdirSync(path.join(LAB, 'finds')).filter(f => f.endsWith('.json') && (!process.env.ONLY || new RegExp(process.env.ONLY).test(f))).sort().filter((_, i) => i % OF === PART)) {
  const to = path.join(OUT, file), have = fs.existsSync(to) ? J(to) : {}, runs = RUNS.filter(r => !have[r]); if (!runs.length) continue;
  const F = J(path.join(LAB, 'leagues', file)), D = J(path.join(LAB, 'finds', file)), A = J(path.join(LAB, 'adds', file)), O = J(path.join(LAB, 'odds', file)), ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, timezoneId: 'America/Chicago' }), page = await ctx.newPage(), errs = [];
  await page.clock.setFixedTime(new Date('2026-09-09T15:00:00Z')); page.on('pageerror', e => errs.push(String(e.message).slice(0, 200)));
  await page.addInitScript(([lg]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg.id); localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ ...lg, name: 'Test League', rounds: 4, me: 'Team1' }])); } catch (e) { /* */ } }, [F.lg]);
  const js = (route, o) => route.fulfill({ body: JSON.stringify(o), contentType: 'application/json', headers: { 'access-control-allow-origin': '*' } });
  await page.route(/./, route => { const u = new URL(route.request().url()), f = u.pathname.slice(1);
    if (u.host.startsWith('localhost')) { if (f === 'ktc.json') return js(route, F.ktc); if (f.startsWith('data/fc/')) return js(route, F.fc); if (/^data\/(ktc-history|values|history)/.test(f)) return route.fulfill({ status: 404, body: '' }); return route.continue(); }
    if (/api\.sleeper\.app/.test(u.host)) { const b = F.body[u.pathname.replace('/v1', '')]; return js(route, b !== undefined ? b : []); }
    return route.fulfill({ body: /tailwindcss/.test(u.host) ? 'window.tailwind = window.tailwind || {};' : '', contentType: 'text/javascript' }); });
  await page.goto(`http://localhost:${PORT}/index.html#trade`); const ev = s => page.evaluate(x => window.__ev(x), s);
  await page.waitForFunction(n => { try { return window.__ev(`owners.length >= ${n} && LIVE_KTC_ARRAY && HAS_RDV()`); } catch (e) { return false; } }, F.lg.numTeams, { timeout: 30000 });
  // the readings by trade: partner, sent, got (men by number, in order), per team and kind of reading
  const table = D.teams.map((t, i) => ({ me: t.me, goal: t.goal, keys: t.raw.map(r => (r[5] ? null : `${r[0]}|${r[1].slice().sort((a, b) => a - b)}|${r[2].slice().sort((a, b) => a - b)}`)), s: A.teams[i].s, r: A.teams[i].r || null })), young = runs.includes('hit') ? O : null;
  const got = await page.evaluate(async ([table, runs, young]) => { const ev = window.__ev, lists = {}, plain = r => !/^[sr]\d/.test(r);
    ev('owners.forEach(o => { T[o].pk = []; T[o].ids = T[o].ids.filter(id => P[id] && !P[id].pick); }); VALUES_REV++; 1');
    const S = ev("P.map(p => p && !p.pick ? Number(p.sid || p.sleeperId) - 9000000 : -1)"), own = ev('owners'), el = document.getElementById('ideaList'), num = (a, b) => a - b;
    const set = (id, v) => { const s = document.getElementById(id); if (![...s.options].some(o => o.value === v)) s.add(new Option(v, v)); s.value = v; if (s.value !== v) throw new Error(`${id} won't take ${v}`); };
    for (const run of runs) { lists[run] = []; const w = plain(run) ? 0 : +run.slice(1); ev('IDEA_TAKE_CACHE.clear(), 1');
      window.__young = run === 'hit' ? young : {}; ev("youngOdds = p => { const o = p && !p.pick ? window.__young[Number(p.sid || p.sleeperId) - 9000000] : null; return o == null ? null : { odds: o, src: 'lab', lbl: '' }; }, 1");
      if (run === 'hit') { const n = ev('P.filter(p => p && youngOdds(p)).length'); if (n < 20) throw new Error(`only ${n} men with odds`); }
      for (const t of table) { const by = new Map(); if (!plain(run)) t.keys.forEach((k, i) => { if (k) by.set(k, t[run[0]][i]); }); let miss = 0;
        window.__add = plain(run) ? null : (me, o, a, b) => { const g = by.get(`${own.indexOf(o)}|${a.map(x => S[x.id]).sort(num)}|${b.map(x => S[x.id]).sort(num)}`); if (g === undefined) { miss++; return 0; } return w * g; };
        set('ideaTeamSel', own[t.me]); set('ideaPartnerSel', '__all'); set('ideaGoalSel', plain(run) ? run : t.goal); set('ideaPosSel', 'ALL'); ev('ALL_IDEAS = null; st.acquire = null; st.ideaCoin = false; 1'); window.__list = el; ev('renderAllIdeas(window.__list), 1');
        for (let i = 0; i < 8000 && ev('ALL_IDEAS.done < ALL_IDEAS.teams.length'); i++) await new Promise(r => setTimeout(r, 25)); if (ev('ALL_IDEAS.done < ALL_IDEAS.teams.length')) throw new Error('the Finder did not finish'); ev('ALL_IDEAS.show = 12; drawAllIdeas(window.__list); 1');
        if (miss) throw new Error(`${miss} trades without a reading`); lists[run].push(el._ideas.top.map(x => [own.indexOf(x.partner), x.send.map(y => S[y.id]), x.recv.map(y => S[y.id])])); } }
    return lists; }, [table, runs, young]);
  if (errs.length) throw new Error(`${file}: ${errs[0]}`);
  const plain0 = got.s0 || got.r0; if (plain0 && JSON.stringify(plain0) !== JSON.stringify(D.teams.map(t => t.shown.map(x => [x.them, x.send, x.get])))) throw new Error(`${file}: with nothing added the list isn't today's`);
  fs.writeFileSync(to, JSON.stringify({ ...have, ...got })); await ctx.close(); console.log(`${file} ${((Date.now() - t0) / 1000).toFixed(0)} s: ${runs.map(r => `${r} ${got[r].map(l => l.length)}`).join('; ')}`); }
await browser.close(); srv.close();
