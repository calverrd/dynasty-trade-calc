// Self-test of the weekly trade-card log (scripts/log/card_log.mjs; Lab 61 R43). Headless Chromium on the site checks'
// made-up league (fixture.mjs), plus made-up trades, no network. What it checks (CLAUDE.md rule 4):
//   1. the right trades are logged and every other kind is skipped and counted: the fixture's own trade inside 8 days
//      (its rosters already show the trade undone), two trades whose rosters show the trade done (as Sleeper's do), one
//      with a pick; skipped: 5 older trades, a 3-team trade, a trade with an already-drafted pick; a failed trade is never
//      loaded (the page's own loader keeps completed trades only)
//   2. the undo matters and works: without it the done trades fail the page's ownership check (the card would drop to
//      its no-teams read); with it every logged trade has both teams; players moved back = what each trade moved
//   3. the logged calls and scores equal the page's own ideaCard (the Trade Finder's dry read) on the same trade
//   4. every piece of page state the log touches is back exactly as it was (rosters, ownership, calculator, cache)
//   5. reads hang together: each side's Market is the other's with the sign flipped; values are there for both sources
//   6. the trade code is the trade log's one-way hash; nothing identifying is in the output (league id, team or user
//      names, transaction ids, roster numbers)
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_card_log.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';
import { logCards, tradeCode, CARD_DAYS } from '../../scripts/log/card_log.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8794);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HOOK_AT = '    function all() {';
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f); if (u === '/index.html') b = b.toString('utf8').replace(HOOK_AT, `    window.__ev = s => eval(s);\n${HOOK_AT}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);

// ---------------------------------------------------------------- the made-up league and its trades
const { L, body: SL } = buildLeague(ROOT);
const ros = SL[`/league/${L}/rosters`], plOf = rid => ros.find(r => r.roster_id === rid).players;
const now = Date.now(), day = 864e5, extra = [];
const move = (sid, from, to) => { const a = plOf(from); a.splice(a.indexOf(sid), 1); plOf(to).push(sid); };   // the roster shows the trade done
const tx = (id, rids, adds, drops, picks, age, status = 'complete') => extra.push({ type: 'trade', status, transaction_id: id, roster_ids: rids, adds, drops,
  draft_picks: picks, waiver_budget: [], created: now - age * day, status_updated: now - age * day });
{ // x1: 2-for-1, done on the rosters
  const a = plOf(2)[4], b = plOf(2)[5], c = plOf(1)[2];
  tx('x1', [1, 2], { [a]: 1, [b]: 1, [c]: 2 }, { [a]: 2, [b]: 2, [c]: 1 }, [], 2); move(a, 2, 1); move(b, 2, 1); move(c, 1, 2); }
{ // x2: player + a 2028 2nd for a player, done on the rosters
  const a = plOf(4)[6], c = plOf(3)[6];
  tx('x2', [3, 4], { [a]: 3, [c]: 4 }, { [a]: 4, [c]: 3 }, [{ season: '2028', round: 2, roster_id: 4, previous_owner_id: 4, owner_id: 3 }], 4); move(a, 4, 3); move(c, 3, 4); }
{ // x3: three teams (skipped)
  const a = plOf(5)[7], b = plOf(6)[7], c = plOf(7)[7];
  tx('x3', [5, 6, 7], { [a]: 6, [b]: 7, [c]: 5 }, { [a]: 5, [b]: 6, [c]: 7 }, [], 1); }
{ // x4: a pick from a draft already held (skipped: the page values it at 0)
  const a = plOf(8)[9];
  tx('x4', [8, 9], { [a]: 9 }, { [a]: 8 }, [{ season: '2024', round: 1, roster_id: 9, previous_owner_id: 9, owner_id: 8 }], 5); }
{ // x5: a failed trade (the page's loader keeps completed trades only)
  const a = plOf(10)[9], b = plOf(11)[9];
  tx('x5', [10, 11], { [a]: 11, [b]: 10 }, { [a]: 10, [b]: 11 }, [], 2, 'failed'); }
SL[`/league/${L}/transactions/1`] = SL[`/league/${L}/transactions/1`].concat(extra);
const userNames = SL[`/league/${L}/users`].flatMap(u => [u.display_name, u.metadata && u.metadata.team_name]).filter(Boolean);

// ---------------------------------------------------------------- the page
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const page = await browser.newPage({ viewport: { width: 1280, height: 900 } });
const errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
await page.addInitScript(([lg]) => { try {
  localStorage.setItem('dtv_hub_active_league_v2', lg);
  localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
    slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }]));
} catch (e) { /* */ } }, [L]);
await page.route(/^https?:\/\/(?!localhost)/, route => {
  const u = new URL(route.request().url());
  if (/cdn\.tailwindcss\.com/.test(u.host)) return route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' });
  if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
  if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
  return route.fulfill({ body: '' });
});
await page.goto(`http://localhost:${PORT}/index.html#calc`);
const ev = s => page.evaluate(x => window.__ev(x), s);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const until = async (expr, ms) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await ev(expr)) return true; } catch (e) { /* not ready */ } await sleep(500); } return false; };
await until('owners.length >= 12 && P.length > 100', 60000); await sleep(1500);

const snap = `JSON.stringify({ ids: owners.map(o => T[o].ids), own: OWN, A: st.A, B: st.B, tA: st.tA, tB: st.tB, arch: TAKE_ARCH })`;
const before = await ev(snap);
const res = await logCards(ev, until, now);
const after = await ev(snap);

// reference: the same trades through the page's own ideaCard, and the ownership check without the undo
const ref = JSON.parse(await ev(`JSON.stringify((() => { const out = {};
  for (const t of TRADE_HISTORY) { const g = gradeTrade(t); if (g.sides.length !== 2 || g.incomplete || (t.status_updated || 0) < ${now - CARD_DAYS * 864e5}) continue;
    const k0 = g.sides[0].key, k1 = g.sides[1].key, asItems = sd => sd.got.filter(a => a.id != null).map(a => ({ id: a.id, via: '' }));
    const keep = { A: st.A, B: st.B, tA: st.tA, tB: st.tB };
    st.tA = k0; st.tB = k1; st.A = asItems(g.sides[1]); st.B = asItems(g.sides[0]);
    const mismatchWithoutUndo = calcOwnMismatch().length;
    st.A = keep.A; st.B = keep.B; st.tA = keep.tA; st.tB = keep.tB;
    const pl = sd => sd.got.filter(a => a.id != null && P[a.id] && !P[a.id].pick).map(a => a.id), g0 = pl(g.sides[0]), g1 = pl(g.sides[1]);
    const i0 = T[k0].ids, i1 = T[k1].ids, own = new Map([...g0, ...g1].map(id => [id, OWN[id]]));
    T[k0].ids = [...new Set(i0.filter(id => !g0.includes(id)).concat(g1))]; T[k1].ids = [...new Set(i1.filter(id => !g1.includes(id)).concat(g0))];
    g1.forEach(id => { OWN[id] = k0; }); g0.forEach(id => { OWN[id] = k1; }); ARCH_CACHE = {}; IDEA_TAKE_CACHE.clear();
    const c = ideaCard(k0, k1, asItems(g.sides[1]), asItems(g.sides[0]), null);
    T[k0].ids = i0; T[k1].ids = i1; own.forEach((o, id) => { if (o === undefined) delete OWN[id]; else OWN[id] = o; }); ARCH_CACHE = {}; IDEA_TAKE_CACHE.clear();
    out[t.transaction_id] = { mismatchWithoutUndo, me: c.me, them: c.them, meScore: Math.round(c.meScore * 100) / 100, themScore: Math.round(c.themScore * 100) / 100 };
  } return out; })())`));
const teamNames = JSON.parse(await ev('JSON.stringify(owners.map(o => T[o].n))'));
await browser.close(); srv.close();

// ---------------------------------------------------------------- checks
const checks = [], ok = (name, cond, detail = '') => checks.push([name, !!cond, detail]);
const byCode = Object.fromEntries(res.trades.map(t => [t.code, t])), code = tradeCode;
ok('page loaded with no errors', !errs.length, errs.slice(0, 2).join(' | '));
ok('logged: the fixture\'s recent trade and the two done trades', res.trades.length === 3 && byCode[code('t1')] && byCode[code('x1')] && byCode[code('x2')], `logged ${res.trades.length}`);
ok('skipped and counted: 5 older, 1 three-team, 1 already-drafted pick; none for a missing team or an error',
  res.skipped.old === 5 && res.skipped.multi === 1 && res.skipped.unvalued === 1 && res.skipped.team === 0 && res.skipped.error === 0, JSON.stringify(res.skipped));
ok('the failed trade was never loaded', !byCode[code('x5')] && Object.values(res.skipped).reduce((a, b) => a + b, 0) === 7);
ok('without the undo, the done trades fail the ownership check (the undo matters)', ref.x1 && ref.x1.mismatchWithoutUndo > 0 && ref.x2 && ref.x2.mismatchWithoutUndo > 0, `x1 ${ref.x1 && ref.x1.mismatchWithoutUndo}, x2 ${ref.x2 && ref.x2.mismatchWithoutUndo}`);
ok('with the undo, every logged trade reads both teams', res.trades.every(t => t.teams === true));
ok('players moved back: 3 for the 2-for-1, 2 for the player swap, 0 where the rosters already showed it undone',
  byCode[code('x1')]?.undone === 3 && byCode[code('x2')]?.undone === 2 && byCode[code('t1')]?.undone === 0, ['x1', 'x2', 't1'].map(k => byCode[code(k)]?.undone).join(' / '));
ok('calls and scores equal the page\'s own ideaCard on the same trades', ['t1', 'x1', 'x2'].every(k => { const t = byCode[code(k)], r = ref[k];
  return t && r && t.A.call === r.me && t.B.call === r.them && Math.abs(t.A.score - r.meScore) < 1e-9 && Math.abs(t.B.score - r.themScore) < 1e-9; }),
  ['t1', 'x1', 'x2'].map(k => `${k}: ${byCode[code(k)]?.A.call}/${byCode[code(k)]?.B.call} vs ${ref[k]?.me}/${ref[k]?.them}`).join('; '));
ok('page state restored exactly (rosters, ownership, calculator sides and teams, team-type override)', before === after);
ok('each side\'s Market is the other\'s with the sign flipped', res.trades.every(t => Math.abs(t.A.reads.market + t.B.reads.market) <= 0.1 + 1e-9));
ok('every asset has a KTC and a FantasyCalc value; the pick is logged as season.round', res.trades.every(t => [...t.A.got, ...t.B.got].every(a => a[3] > 0 && a[4] > 0))
  && byCode[code('x2')].A.got.some(a => a[0] === 'k' && a[1] === '2028.2'));
ok('calls are the card\'s five labels; category points are there', res.trades.every(t => ['A', 'B'].every(x => ['Take it', 'Lean yes', 'Coin flip', 'Lean no', 'Pass'].includes(t[x].call) && Object.keys(t[x].cats).length >= 3)));
const txt = JSON.stringify(res);
const leaks = [L, ...teamNames, ...userNames, '"x1"', '"x2"', '"t1"', 'txid', 'roster_id', '"rid"'].filter(s => s && txt.includes(String(s)));   // ('roster' alone is a card category: roster spots and cuts)
ok('nothing identifying in the output (league id, team or user names, transaction ids, roster numbers)', !leaks.length, leaks.slice(0, 3).join(', '));
ok('the logged settings are the page\'s', res.settings && typeof res.settings.src === 'string' && res.settings.fair > 0);

for (const [name, pass, detail] of checks) console.log(`${pass ? 'ok  ' : 'FAIL'} ${name}${!pass && detail ? ` (${detail})` : ''}`);
console.log(`\nSample record (made-up league; its code shown as "made-up" so scans for real trade codes stay clean): ${JSON.stringify({ ...byCode[code('x2')], code: 'made-up' })}`);
const failed = checks.filter(c => !c[1]).length;
console.log(failed ? `\ncard log self-test: ${failed} failed` : `\ncard log self-test: all ${checks.length} passed`);
process.exit(failed ? 1 : 0);
