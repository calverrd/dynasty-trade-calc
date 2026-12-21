// The calculator's "Ask AI" button (Dec 21, owner): it copies a ready-made prompt for the trade on the card. The site calls
// no AI. Headless Chromium on a made-up 12-team superflex league (fixture.mjs), using the page's own renderCalc and
// buildAiPrompt, so every number is the page's:
//   A. no trade: clicking says to add players first and leaves no prompt
//   B. a team-vs-team trade (two players for a player and a pick, me on side A): the prompt names every asset with its KTC and
//      FantasyCalc value, both teams with record and roster, the four reads, the verdict, the news-first instruction, the
//      league settings, and says "I give" / "I get" from my side
//   C. it carries the card's own numbers: the Market line holds the card's source list, and the Hold line the Hold cell's %
//   D. no HTML tags, "undefined", "NaN" or "null" in the text
//   E. clicking copies it (the clipboard holds the same text) and shows the toast
//   F. a value-only trade (no teams picked): no team sections, "for both sides"
//   G. at 390 px the button is on screen and tappable
// Negative control: on origin/main before this change there is no #btnAskAi and no buildAiPrompt, so A-F fail.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_ask_ai.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8797);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 400) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));

const n = 12, sf = true, rounds = 4;
const { L, body } = buildLeague(ROOT, { n, sf, rounds });
const slots = ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'FLEX', 'SUPER_FLEX'];
const saved = [{ id: L, name: 'Test League', numTeams: n, isSf: sf, ppr: 1, tep: 0.5, rounds, slots, me: 'Team1', qbValMode: 'sf', playoffTeams: 6, playoffWeekStart: 15 }];
const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 }, permissions: ['clipboard-read', 'clipboard-write'] });
const page = await ctx.newPage(), errs = [];
page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
await page.addInitScript(([lg, s]) => { try { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', s); } catch (e) { /* */ } }, [L, JSON.stringify(saved)]);
await page.route(/^https?:\/\/(?!localhost)/, async route => {
  const u = new URL(route.request().url());
  if (/cdn\.tailwindcss\.com/.test(u.host)) return route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' });
  if (/api\.sleeper\.app/.test(u.host)) { const b = body[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
  if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
  return route.fulfill({ body: '' });
});
await page.goto(`http://localhost:${PORT}/index.html#calc`);
const ev = s => page.evaluate(x => window.__ev(x), s);
let ready = false;
for (let i = 0; i < 150 && !ready; i++) { try { ready = await ev(`activeLeague.id === '${L}' && owners.length === ${n} && P.filter(p => p.pick).length >= ${n * rounds}`); } catch (e) { /* */ } if (!ready) await sleep(200); }
ok('page and made-up league loaded', ready, errs.join(' | '));
const hasFn = ready && await ev(`typeof buildAiPrompt === 'function' && !!document.getElementById('btnAskAi')`);
ok('the Ask AI button and buildAiPrompt exist', hasFn);
if (ready && hasFn) {
  // A. no trade
  await ev(`st.A = []; st.B = []; st.tA = ''; st.tB = ''; renderCalc(); ASK_AI.text = ''; true`);
  await page.click('#btnAskAi'); await sleep(300);
  const tA = await ev(`document.getElementById('toast') ? document.getElementById('toast').textContent : ''`);
  ok('A. no trade: says to add players first', /add players to both sides/i.test(tA || ''), tA);
  ok('A. no trade: no prompt', (await ev(`ASK_AI.text`)) === '');
  // B. team-vs-team trade, me (Team1) on side A
  const setup = JSON.parse(await ev(`(() => {
    const k0 = owners.find(k => T[k].u === 'Team1' || T[k].n === 'Team1') || owners[0], k1 = owners.find(k => k !== k0);
    const top = k => T[k].ids.map(id => P[id]).filter(p => p && !p.pick && V[p.id] > 0).sort((a, b) => V[b.id] - V[a.id]);
    const a = top(k0).slice(1, 3), b = top(k1).slice(2, 3), pk = (T[k1].pk || []).map(([id]) => P[id]).find(p => p && V[p.id] > 0);
    st.tA = k0; st.tB = k1; st.A = a.map(p => ({ id: p.id, via: '' })); st.B = b.concat(pk ? [pk] : []).map(p => ({ id: p.id, via: '' }));
    activeLeague.me = k0; ME = k0; renderCalc();
    return JSON.stringify({ k0, k1, n0: T[k0].n, n1: T[k1].n, r0: T[k0].r, r1: T[k1].r, give: a.map(p => p.name), get: b.map(p => p.name).concat(pk ? [pk.name] : []) });
  })()`));
  await sleep(400);
  const txt = await ev(`ASK_AI.text`);
  ok('B. a prompt was built', typeof txt === 'string' && txt.length > 400, (txt || '').slice(0, 200));
  for (const nm of setup.give.concat(setup.get)) ok(`B. names ${nm}`, txt.includes(nm));
  ok('B. every asset line has KTC and FantasyCalc values', txt.split('\n').filter(l => setup.give.concat(setup.get).some(nm => l.startsWith(`- ${nm}`))).every(l => /KTC [\d,—]+, FantasyCalc [\d,—]+/.test(l)));
  ok('B. from my side: "I give" and "I get"', /\nI give:/.test(txt) && /\nI get:/.test(txt) && /from MY side/.test(txt));
  ok('B. both teams with record', txt.includes(`MY TEAM: ${setup.n0}, record ${setup.r0}`) && txt.includes(`THEIR TEAM: ${setup.n1}, record ${setup.r1}`));
  ok('B. rosters by position', /\n- QB: /.test(txt) && /\n- WR: /.test(txt));
  ok('B. the reads: Market, Hold, Hit, verdict', /- Market value today:/.test(txt) && /- Hold \(edge in 2 years/.test(txt) && /- Hit \(expected hit seasons/.test(txt) && /rules-based verdict:/.test(txt));
  ok('B. news first, dated', /FIRST: search the web for the latest news/.test(txt));
  // the league line follows the page's own activeLeague (the made-up league's Sleeper scoring has no TE premium)
  const lg = JSON.parse(await ev(`JSON.stringify({ tep: activeLeague.tep || 0, slots: (activeLeague.slots || []).join(' / '), sf: !!activeLeague.isSf })`));
  ok('B. league settings follow the page (teams, superflex, TE premium only when set, lineup)', /12-team dynasty/.test(txt) && (lg.sf ? /superflex/.test(txt) : /1QB/.test(txt))
    && (lg.tep ? txt.includes(`TE premium (+${lg.tep}`) : !/TE premium/.test(txt)) && txt.includes(`Starting lineup: ${lg.slots}.`), JSON.stringify(lg));
  if (process.env.DUMP) fs.writeFileSync(process.env.DUMP, txt);
  // C. the card's own numbers
  const card = JSON.parse(await ev(`JSON.stringify({ hold: (document.querySelector('#tradeTake [data-holdchg]')?.parentElement?.textContent || '').trim() })`));
  const holdBig = (card.hold.match(/^[+−-][\d.]+%/) || [''])[0];
  ok('C. the Hold line carries the card\'s Hold %', holdBig && txt.includes(`- Hold (edge in 2 years, from value age curves): ${holdBig}`), `${holdBig} | ${(txt.match(/- Hold[^\n]*/) || [''])[0]}`);
  const mk = (txt.match(/- Market value today: ([^(]+)\(/) || [])[1] || '';
  ok('C. the Market line lists the card\'s sources', /KTC /.test(mk) && /FantasyCalc /.test(mk), mk);
  // D. clean text
  ok('D. no HTML tags', !/<[a-z/][^>]*>/i.test(txt), (txt.match(/<[^>]*>/) || [''])[0]);
  ok('D. no undefined / NaN / null', !/undefined|NaN|\bnull\b/.test(txt), (txt.match(/.*(undefined|NaN|\bnull\b).*/) || [''])[0]);
  // E. click copies
  await page.click('#btnAskAi'); await sleep(500);
  let clip = ''; try { clip = await page.evaluate(() => navigator.clipboard.readText()); } catch (e) { clip = 'ERR ' + e.message; }
  ok('E. clicking copies the prompt', clip === txt, clip.slice(0, 120));
  const tE = await ev(`document.getElementById('toast') ? document.getElementById('toast').textContent : ''`);
  ok('E. toast says it was copied', /AI prompt copied/.test(tE || ''), tE);
  // F. value-only
  await ev(`st.tA = ''; st.tB = ''; renderCalc(); true`); await sleep(300);
  const tF = await ev(`ASK_AI.text`);
  ok('F. value-only: no team sections', !/MY TEAM:|THEIR TEAM:/.test(tF) && /for both sides/.test(tF), tF.slice(0, 300));
}
// G. phone width: the button is on screen and tappable at 390 px (the owner uses the site on his phone)
if (ready && hasFn) {
  await page.setViewportSize({ width: 390, height: 844 }); await sleep(300);
  const box = await page.locator('#btnAskAi').boundingBox();
  ok('G. at 390 px the button is visible, at least 28 px tall, and inside the screen', !!box && box.height >= 28 && box.x >= 0 && box.x + box.width <= 390, JSON.stringify(box));
}
ok('no page errors', errs.length === 0, errs.join(' | '));
await ctx.close(); await browser.close(); srv.close();
console.log(`\n## Ask AI: ${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
