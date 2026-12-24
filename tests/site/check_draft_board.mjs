// Self-test of the Draft Board (draft-board.html, the hub's Draft Board tab), from Gemini's Draft Board audit and the
// Draft Board part of F14, the after-the-draft audit (Dec 14). Headless Chromium on the site checks' made-up league
// (fixture.mjs), the repo's own data files and tests/site/fixtures/postdraft/, no network. Each fix is checked with the
// failure it fixes, and every case is able to fail (CLAUDE.md rule 4):
//   1. the hub's handoff: league, "you", the projected order, the board's size; the board's nickname list = the hub's
//   2. the lottery: the board's draw against the hub's exact odds over 40,000 draws (each slot's 1.01 and 1.10); the
//      handoff carries lotteryDist itself; a draw for 1.01 first (Gemini's suggested change, simulated) fails the same
//      check; Lottery mode shows the draw, Reset goes back
//   3. What-if: two taps swap two slots and don't touch the team highlight; Reset goes back
//   4. pick edits from the Prospects page: saved as { season, picks } (since Dec 14) and the older flat form both move
//      the player; an edit saved for another class doesn't
//   5. the big-board players the Prospects page adds beyond its own list are in Best available
//   6. the three sorts order Best available by their own rule; ghost picks fill every open slot by market rank; no NaN;
//      a ghost cell shows the ghost's own odds on his line and the pick's history on the bar, labeled with its picks
//      (Drew Mestemaker's ghost at 1.04 read "83%", picks 1-4's hit rate, against his own 39%)
//      6b. the next-pick panel's tier runout chips: TE / QB say Cornerstone-or-better (no Contributor tier), WR / RB
//      Contributor-or-better, each with the pool's own count (Dec 14, Gemini QB4-C1)
//   7. a live league draft (made up): picked players leave Best available, also one Sleeper names by his nickname
//      (Hollywood Smothers = Daylan Smothers on the list), with no second entry for him; replay to pick 1 puts the rest
//      back; ghost picks skip the made picks
//   8. after the NFL draft (tests/site/fixtures/postdraft/, the builders' own files for a made-up draft): the value
//      estimate refits on that draft, every drafted prospect keeps his model odds (also the one the model files now
//      spell by his nickname), the big-board players stay, no NaN
//   9. phones (390): a ghost pick's card shows his own odds and the pick's labeled history; Board and Best available,
//      nothing scrolls sideways; also with text set 0.8 px wider per letter
//      (fonts differ by device: on the GitHub runner Best available ran 15 px past the edge, where the page clips it)
//  10. "Who might still be there" (NOTES J55), with the made-up class on KTC's list: each chance is the lab's curve on his KTC superflex rank and the team's own picks, worked out here a second time; targets
//      lead; another team's picks when it's highlighted; no table before the NFL draft, once a pick is made, in a one-QB league, one that isn't 12 teams, one that drafts veterans too, or with the class not on KTC
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_draft_board.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8798);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HUB_HOOK = '    function all() {', PAGE_HOOK = '    function render() {';
const FX = path.join(ROOT, 'tests/site/fixtures/postdraft');
const POST = { '/draft_latest.json': 'draft_latest.json', '/data/predraft-wr.json': 'predraft-wr.json', '/data/predraft-rb.json': 'predraft-rb.json',
  '/data/predraft-te.json': 'predraft-te.json', '/data/predraft-qb.json': 'predraft-qb.json', '/data/predraft-b2s.json': 'predraft-b2s.json' };
const MODE = { post: false, draft: false, ktc: false };
// part 10: ktc.json with the made-up class on it, its order nothing like the NFL draft's, and the 1QB order the other way round
const CLS = Object.keys(JSON.parse(fs.readFileSync(path.join(FX, 'draft_latest.json'), 'utf8')).picks).filter(k => /\|(QB|RB|WR|TE)$/.test(k)).map((k, i) => ({ k, o: (i * 23) % 61 + i / 100 })).sort((a, b) => a.o - b.o).slice(0, 52).map((x, i) => ({ n: x.k.slice(0, x.k.lastIndexOf('|')), pos: x.k.slice(x.k.lastIndexOf('|') + 1), sf: Math.round(7000 * Math.pow(0.95, i)), one: 1000 + 50 * i }));
const ktcWith = L => { const d = JSON.parse(fs.readFileSync(path.join(ROOT, 'ktc.json'), 'utf8')); d.players.push(...L.map(c => ({ playerName: c.n, position: c.pos, team: 'FA', superflexValues: { value: c.sf }, oneQBValues: { value: c.one }, age: 22, sleeperId: null }))); return JSON.stringify(d); };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = MODE.post && POST[u] ? path.join(FX, POST[u]) : path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f);
  if (u === '/ktc.json' && MODE.ktc) b = Buffer.from(ktcWith(MODE.ktc === 'few' ? CLS.slice(0, 20) : CLS));
  if (u === '/index.html') b = b.toString('utf8').replace(HUB_HOOK, `    window.__ev = s => eval(s);\n${HUB_HOOK}`);
  if (u === '/draft-board.html' || u === '/prospects.html') b = b.toString('utf8').replace(PAGE_HOOK, `    window.__ev = s => eval(s);\n${PAGE_HOOK}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);

// ---------------------------------------------------------------- the made-up league, and a live rookie draft for it
const { L, body: SL } = buildLeague(ROOT);
const PROS_LIST = JSON.parse(fs.readFileSync(path.join(ROOT, 'prospects.html'), 'utf8').match(/const D = (\{.*?\});\n/s)[1]).pros;
const CLASS = Math.max(...PROS_LIST.map(p => p.yr));
const named = (n, pos) => PROS_LIST.find(p => p.n === n && p.pos === pos && p.yr === CLASS);
const P1 = PROS_LIST.find(p => p.yr === CLASS && p.pos === 'WR'), P2 = PROS_LIST.find(p => p.yr === CLASS && p.pos === 'QB'), NICK = named('Daylan Smothers', 'RB');
const DRAFT = { draft_id: 'd1', league_id: L, season: String(CLASS), status: 'drafting', type: 'snake', settings: { teams: 12, rounds: 4 },
  slot_to_roster_id: Object.fromEntries(Array.from({ length: 12 }, (_, i) => [String(i + 1), i + 1])) };
const pickOf = (no, name, pos) => { const [first, ...rest] = name.split(' '); const slot = ((no - 1) % 12) + 1;
  return { pick_no: no, round: Math.ceil(no / 12), draft_slot: slot, roster_id: slot, picked_by: `u${slot}`, player_id: `x${no}`, is_keeper: null, metadata: { first_name: first, last_name: rest.join(' '), position: pos } }; };
const PICKS = [pickOf(1, P1.n, 'WR'), pickOf(2, P2.n, 'QB'), pickOf(3, 'Hollywood Smothers', 'RB')];   // Sleeper's spelling for pick 3
const sleeper = p => {
  if (MODE.draft) {
    if (p === `/league/${L}/drafts`) return [DRAFT];
    if (p === '/draft/d1') return DRAFT;
    if (p === '/draft/d1/picks') return PICKS;
  }
  return SL[p];
};

const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
let pass = 0, fail = 0;
const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 400) : ''}`); };
const sleep = ms => new Promise(r => setTimeout(r, ms));
const SAVED = [{ id: L, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4,
  slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }];

async function open(width) {
  const ctx = await browser.newContext({ viewport: { width, height: 900 } }), page = await ctx.newPage(), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg, saved]) => { try {
    if (!sessionStorage.getItem('__seeded')) { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', saved); sessionStorage.setItem('__seeded', '1'); }
  } catch (e) { /* */ } }, [L, JSON.stringify(SAVED)]);
  await page.route(/^https?:\/\/(?!localhost)/, route => {
    const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = sleeper(u.pathname.replace('/v1', '')); return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return route.fulfill({ status: 500, body: 'x' });
    return route.fulfill({ body: '' });
  });
  await page.goto(`http://localhost:${PORT}/index.html#calc`);
  const css = process.env.OFFLINE === '1' && process.env.TW_CSS ? fs.readFileSync(process.env.TW_CSS, 'utf8') : null;
  if (css) await page.addStyleTag({ content: css });
  const ev = s => page.evaluate(x => window.__ev(x), s);
  const J = async s => JSON.parse(await ev(`JSON.stringify(${s})`));
  const until = async (fn, ms) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await fn()) return true; } catch (e) { /* */ } await sleep(400); } return false; };
  const ready = await until(() => ev(`owners.length === 12 && P.length > 100 && Object.keys(MODEL).length === 4 && !!SLOT_BY_RID`), 90000);
  await ev(`switchTab('draft')`);
  let fr = null;
  await until(async () => { fr = page.frames().find(f => f.url().includes('draft-board.html')); return fr && await fr.evaluate(() => !!window.__ev); }, 30000);
  if (fr && css) await fr.addStyleTag({ content: css });
  const fev = s => fr.evaluate(x => window.__ev(x), s);
  const FJ = async s => JSON.parse(await fev(`JSON.stringify(${s})`));
  const boardReady = await until(() => fev(`!!(S.league && PROS && VALUES_FROM_HUB && CTX.pk && Object.keys(MODEL_DB).length && EST && model() && !S.loading)`), 60000);
  return { ctx, page, errs, ev, J, fev, FJ, until, ready: ready && boardReady, fr };
}
const BAD = /\$\{|\bNaN\b|\bundefined\b|\[object Object\]/;

// ================================================================ 1-6: before the draft, 1280
{
  const { ctx, page, errs, ev, J, fev, FJ, until, ready } = await open(1280);
  ok('the hub, the league and the Draft Board loaded', ready);

  // 1. the handoff
  const h = await J(`({ me: ME, slot: SLOT_BY_RID, alias: BOARD_ALIAS, next: DRAFT_YEARS[0] })`);
  const b = await FJ(`(() => { const M = model(); return { lid: CTX.leagueId, me: CTX.me, meRid: meRid(M), N: M.N, R: M.R, season: M.season, src: M.orderSrc, proj: M.projSlotRid, alias: typeof BOARD_ALIAS === 'undefined' ? null : BOARD_ALIAS }; })()`);
  const wantProj = Object.fromEntries(Object.entries(h.slot).map(([rid, s]) => [String(s), Number(rid)]));
  ok(`handoff: league, "you" (${b.me} = roster ${b.meRid}), a ${b.N} x ${b.R} board for ${b.season}, the hub's projected order`,
    b.lid === L && b.me === h.me && b.meRid === 1 && b.N === 12 && b.R === 4 && b.season === h.next && /from the hub/.test(b.src) && JSON.stringify(b.proj) === JSON.stringify(wantProj), JSON.stringify({ b, wantProj }));
  ok(`the board's nickname list is the hub's (${Object.keys(h.alias).length} names)`, b.alias && JSON.stringify(b.alias) === JSON.stringify(h.alias), JSON.stringify(b.alias));

  // 2. the lottery
  const CHIPS = [1, 2, 3, 4, 5, 7, 9, 11, 13, 15];
  await ev(`(LEAGUE_RULES[activeLeague.id] = { ...(LEAGUE_RULES[activeLeague.id] || {}), lottery: ${JSON.stringify(CHIPS)} }, activeLeague.draftLottery = true, sendDraftCtx(), true)`);
  await until(() => fev(`!!(CTX.pk && CTX.pk.lot)`), 10000);
  const exact = await J(`lotteryDist(${JSON.stringify(CHIPS)})`);
  const lot = await FJ(`(() => { const M = model(), proj = M.projSlotRid, L = CTX.pk.lot.n, N = 40000, chips = CTX.pk.lot.chips;
    const real = chips.map(() => new Array(L).fill(0)), flip = chips.map(() => new Array(L).fill(0)); let outside = true;
    for (let r = 0; r < N; r++) {
      runLottery(M); const o = ORD.lotOrder;
      for (let pick = 1; pick <= L; pick++) { const s0 = Object.keys(proj).find(s => proj[s] === o[pick]); real[s0 - 1][pick - 1]++; }
      for (let s = L + 1; s <= M.N; s++) if (o[s] !== proj[s]) outside = false;
      // Gemini's suggested change: the first team drawn gets 1.01 (pick counts up), simulated with the same chips
      const left = []; for (let s0 = 1; s0 <= L; s0++) left.push(s0);
      for (let pick = 1; pick <= L; pick++) { if (left.length === 1) { flip[left[0] - 1][pick - 1]++; break; }
        const tot = left.reduce((a, s0) => a + chips[s0 - 1], 0); let x = Math.random() * tot, i = 0;
        for (; i < left.length - 1; i++) { x -= chips[left[i] - 1]; if (x <= 0) break; }
        flip[left[i] - 1][pick - 1]++; left.splice(i, 1); }
    }
    Object.assign(ORD, { mode: 'proj', lotOrder: null, wiOrder: null, swapSel: null });
    return { N, L, real: real.map(r => r.map(x => x / N)), flip: flip.map(r => r.map(x => x / N)), dist: CTX.pk.lot.dist, outside }; })()`);
  const gap = M => Math.max(...M.flatMap((row, i) => [Math.abs(row[0] - exact[i][0]), Math.abs(row[lot.L - 1] - exact[i][lot.L - 1])]));
  const distSame = JSON.stringify(lot.dist.map(r => r.map(x => x.toFixed(12)))) === JSON.stringify(exact.map(r => r.map(x => x.toFixed(12))));
  ok(`lottery: the handoff carries the hub's exact odds (lotteryDist)`, distSame);
  ok(`lottery: the board's draw matches them over ${lot.N.toLocaleString()} draws (largest gap at 1.01 / 1.10 ${(100 * gap(lot.real)).toFixed(2)} points; 1-chip team at 1.01 ${(100 * lot.real[0][0]).toFixed(1)}% vs ${(100 * exact[0][0]).toFixed(1)}%), slots 11-12 never move`,
    gap(lot.real) < 0.012 && lot.outside, JSON.stringify(lot.real.map(r => [r[0], r[lot.L - 1]])));
  ok(`lottery negative control: drawing for 1.01 first (Gemini's change) misses by ${(100 * gap(lot.flip)).toFixed(1)} points`, gap(lot.flip) > 0.1);
  const lm = await FJ(`(() => { document.querySelector('[data-mode="lot"]').click(); const M = model(), on = { src: M.orderSrc, same: JSON.stringify(M.slotRid) === JSON.stringify(ORD.lotOrder), moved: JSON.stringify(M.slotRid) !== JSON.stringify(M.projSlotRid) };
    document.querySelector('[data-mode="reset"]').click(); const M2 = model(); return { ...on, back: JSON.stringify(M2.slotRid) === JSON.stringify(M2.projSlotRid) && ORD.mode === 'proj' }; })()`);
  ok('lottery mode shows one draw (the board is that order), Reset goes back to the projected order', /simulated lottery draw/.test(lm.src) && lm.same && lm.moved && lm.back, JSON.stringify(lm));
  await ev(`(activeLeague.draftLottery = false, delete LEAGUE_RULES[activeLeague.id].lottery, sendDraftCtx(), true)`);
  await until(() => fev(`!!CTX.pk && !CTX.pk.lot`), 10000); await sleep(300);

  // 3. What-if
  const wi = await FJ(`(() => { const hl0 = S.hl; document.querySelector('[data-mode="whatif"]').click();
    const btn = s => document.querySelector('#board thead [data-swap="' + s + '"]'), had = !!btn(1) && !!btn(2) && !document.querySelector('#board thead [data-hl]');
    btn(1).click(); btn(2).click(); const M = model(), p = M.projSlotRid;
    const out = { had, swapped: M.slotRid[1] === p[2] && M.slotRid[2] === p[1], rest: Object.keys(p).every(s => s === '1' || s === '2' || M.slotRid[s] === p[s]), hl: S.hl === hl0, src: M.orderSrc };
    document.querySelector('[data-mode="reset"]').click(); const M2 = model(); out.back = JSON.stringify(M2.slotRid) === JSON.stringify(M2.projSlotRid); return out; })()`);
  ok('What-if: the headers are swap buttons, two taps swap slots 1 and 2 only, the team highlight is untouched, Reset goes back', wi.had && wi.swapped && wi.rest && wi.hl && /what-if/.test(wi.src) && wi.back, JSON.stringify(wi));

  // 4. pick edits from the Prospects page
  const ed = await FJ(`(() => { const M = model(), p = PROS.pros.find(x => x.yr === M.season && x.n === ${JSON.stringify(P1.n)}), key = p.pos + '|' + ovName(p.n);
    const look = () => { readOV(); const e = pool(model()).all.get(p.pos + '|' + keyName(p.n)); return { board: e.board, ov: e.ovPick }; };
    const out = { n: p.n, none: look() };
    localStorage.setItem(OV_KEY, JSON.stringify({ season: M.season, picks: { [key]: 7 } })); out.wrapped = look();
    localStorage.setItem(OV_KEY, JSON.stringify({ [key]: 7 })); out.flat = look();
    localStorage.setItem(OV_KEY, JSON.stringify({ season: M.season - 1, picks: { [key]: 7 } })); out.other = look();
    localStorage.removeItem(OV_KEY); readOV(); return out; })()`);
  ok(`pick edits: ${ed.n} edited to pick 7 on the Prospects page moves to 7 here, saved the new way ({ season, picks }) or the old flat way`,
    !ed.none.ov && ed.none.board !== 7 && ed.wrapped.ov && ed.wrapped.board === 7 && ed.flat.ov && ed.flat.board === 7, JSON.stringify(ed));
  ok(`pick edits: one saved for another class is ignored`, !ed.other.ov && ed.other.board === ed.none.board, JSON.stringify(ed));

  // 5. the big-board players the Prospects page adds
  await ev(`switchTab('pros')`);
  let pf = null; await until(async () => { pf = page.frames().find(f => f.url().includes('prospects.html')); return pf && await pf.evaluate(() => !!window.__ev && window.__ev('PM_SETTLED')); }, 30000);
  const added = pf ? JSON.parse(await pf.evaluate(() => window.__ev(`JSON.stringify(D.pros.filter(p => p.auto).map(p => ({ n: p.n, pos: p.pos })))`))) : null;
  await ev(`switchTab('draft')`); await sleep(500);
  const inPool = await FJ(`(() => { const all = pool(model()).all; return ${JSON.stringify(added || [])}.map(x => ({ ...x, here: all.has(x.pos + '|' + keyName(x.n)) })); })()`);
  ok(`big-board players: the ${inPool.length} the Prospects page adds beyond its list (${inPool.map(x => x.n).join(', ')}) are in Best available`,
    added && inPool.length > 0 && inPool.every(x => x.here), JSON.stringify(inPool));

  // 6. sorts and ghost picks
  const so = await FJ(`(() => { const out = {}, keep = OPT.sort;
    for (const s of ['market', 'odds', 'b2s']) { OPT.sort = s; render();
      const M = model(), PL = pool(M), want = (s === 'odds' ? PL.avail.slice().sort(byOdds) : s === 'b2s' ? PL.avail.slice().sort(byB2s) : PL.avail).slice(0, 12).map(e => e.k);
      const got = [...document.querySelectorAll('#rail [data-find]')].slice(0, 12).map(e => e.dataset.find);
      out[s] = { same: JSON.stringify(got) === JSON.stringify(want), top: want.slice(0, 3), bad: ${BAD}.test(document.body.innerText) }; }
    OPT.sort = keep; render();
    const M = model(), PL = pool(M), G = ghosts(M, PL.avail), open = M.rows.flatMap(r => r.cells.filter(c => c && !c.made)).map(c => c.no).sort((a, b) => a - b);
    const order = open.map(no => G.g[no] && G.g[no].k), byMk = PL.avail.slice(0, open.length).map(e => e.k);
    out.ghost = { n: open.length, filled: order.filter(Boolean).length, byMarket: JSON.stringify(order) === JSON.stringify(byMk) };
    return out; })()`);
  ok('sorts: Market, Hit odds and Proj best 2 yrs each order Best available by their own rule, no NaN / undefined',
    ['market', 'odds', 'b2s'].every(s => so[s].same && !so[s].bad), JSON.stringify(so));
  ok('sorts negative control: the three sorts give three different top 3s', new Set(['market', 'odds', 'b2s'].map(s => JSON.stringify(so[s].top))).size === 3, JSON.stringify(so));
  ok(`ghost picks: all ${so.ghost.n} open picks filled, in market order`, so.ghost.n === 48 && so.ghost.filled === 48 && so.ghost.byMarket, JSON.stringify(so.ghost));
  // the label the bar should carry, from the pick-odds rows the hub sent (a 12-team board: the long form)
  const gc = await FJ(`(() => { render(); const M = model(), PL = pool(M), G = ghosts(M, PL.avail), out = [];
    const lbl = no => { const r = CTX.pk.odds.find(x => no >= x[0] && no <= x[1]); return r[1] >= 999 ? 'picks ' + r[0] + '+' : r[0] === r[1] ? 'pick ' + r[0] : 'picks ' + r[0] + '–' + r[1]; };
    M.rows.forEach(r => r.cells.forEach(c => { if (!c || c.made || !G.g[c.no] || G.g[c.no].hit == null) return; const e = G.g[c.no];
      const el = [...document.querySelectorAll('#board td > div[data-hl]')].find(d => d.title.startsWith(c.label + ' (#' + c.no + ')'));
      const od = oddsAt(c.no), gho = el && el.querySelector('[data-ghodds]'), pko = el && el.querySelector('[data-pkodds] .db-celllbl'), bar = el && el.querySelector('[data-pkodds] .db-esb');
      // the bar keeps the cell's full width (owner, Dec 14) and its label sits below it, inside the cell
      const cw = el ? el.clientWidth - parseFloat(getComputedStyle(el).paddingLeft) - parseFloat(getComputedStyle(el).paddingRight) : 0;
      const below = bar && pko ? pko.getBoundingClientRect().top >= bar.getBoundingClientRect().bottom - 0.5 : false;
      const inside = el && pko ? pko.getBoundingClientRect().bottom <= el.getBoundingClientRect().bottom + 0.5 && pko.scrollWidth <= pko.clientWidth + 1 : false;
      out.push({ no: c.no, name: e.name, hit: e.hit, gh: gho && gho.textContent, pk: pko && pko.textContent, want: od ? lbl(c.no) + ': ' + od[0] + '%' : null,
        full: bar && cw ? Math.round(bar.getBoundingClientRect().width) >= Math.floor(cw) - 1 : false, below, inside }); }));
    return out; })()`);
  const mest = gc.find(x => x.name === 'Drew Mestemaker');
  const cellOk = x => x.gh === x.hit + '%' && x.pk === x.want && x.full && x.below && x.inside;
  ok(`ghost cells: each shows the ghost's own odds on his line, the pick's hit-rate bar at full width and its label below it, inside the cell (${mest ? `${mest.name} at #${mest.no}: his ${mest.gh}, bar "${mest.pk}"` : 'no Mestemaker cell'})`,
    gc.length > 20 && gc.every(cellOk), JSON.stringify(gc.filter(x => !cellOk(x)).slice(0, 3)));
  ok('ghost cells negative control: on some cells the two numbers differ (the case the labels are for)', gc.some(x => x.want && !x.want.endsWith(': ' + x.hit + '%')), JSON.stringify(gc.slice(0, 2)));

  // 6b. (Dec 14, Gemini QB4-C1) the next-pick panel's tier runout chips name the lowest tier they count: TEs and QBs have
  // no Contributor tier, so theirs say Cornerstone-or-better. Unit cases on the page's runLbl for all four positions; then
  // every chip on screen reads its position's word and the class's count at that position in the top tiers (tierIx 0-2,
  // the page's own pool). Which chips show depends on the board (2 or fewer left by your pick), so no one position's chip
  // is required: at least one chip, or the no-runout line naming both words, must be there to read.
  const run = await FJ(`(() => { render(); const PL = pool(model()), chips = [...document.querySelectorAll('#nextpick span.inline-flex')].map(s => s.textContent.trim());
    const cnt = {}, lbl = {}; ['QB', 'RB', 'WR', 'TE'].forEach(pos => { cnt[pos] = PL.avail.filter(e => e.pos === pos && !e.vet && tierIx(e.tier) <= 2).length; lbl[pos] = typeof runLbl === 'function' ? runLbl(pos) : null; });
    const qbTiers = [...new Set(PL.avail.filter(e => e.pos === 'QB' && !e.vet && tierIx(e.tier) <= 2).map(e => e.tier))];
    return { chips, cnt, lbl, qbTiers, note: (document.getElementById('nextpick') || {}).innerText || '' }; })()`);
  const unitOk = run.lbl.QB === 'Cornerstone' && run.lbl.TE === 'Cornerstone' && run.lbl.WR === 'Contributor' && run.lbl.RB === 'Contributor';
  const chipBad = run.chips.filter(c => { const m = /^(QB|RB|WR|TE): (\d+) (\w+)-or-better left now|^(QB|RB|WR|TE): (\w+)-or-better all gone/.exec(c);
    if (!m) return true; const pos = m[1] || m[4], word = m[3] || m[5]; return word !== run.lbl[pos] || (m[2] && +m[2] !== run.cnt[pos]); });
  const shown = run.chips.length > 0 || /Contributor-or-better players \(TE \/ QB: Cornerstone-or-better\)/.test(run.note);
  ok(`tier runout chips: TE / QB say Cornerstone-or-better, WR / RB Contributor-or-better (runLbl), each with the pool's own count (${run.chips.map(c => c.split(' left')[0].split(' all')[0]).join(' · ') || 'no chips: the no-runout line'})`,
    unitOk && shown && !chipBad.length && run.qbTiers.every(t => ['Blue Chip', 'Cornerstone'].includes(t)), JSON.stringify({ lbl: run.lbl, chipBad, cnt: run.cnt, qbTiers: run.qbTiers }));

  // 7. a live league draft
  MODE.draft = true;
  await fev(`(loadLeague(), true)`);
  const live = await until(() => fev(`!!(S.draft && S.draft.status === 'drafting' && S.picks.length === 3 && !S.loading)`), 20000); await sleep(500);
  const dr = await FJ(`(() => { const M = model(), PL = pool(M), av = new Set(PL.avail.map(e => e.k));
    const keys = S.picks.map(p => pkKey(p)), nick = keyName('Hollywood Smothers'), real = 'RB|' + keyName(${JSON.stringify(NICK ? NICK.n : '')});
    const G = ghosts(M, PL.avail), made = M.rows.flatMap(r => r.cells.filter(c => c && c.made)).map(c => c.no);
    const out = { keys, gone: keys.map(k => !av.has(k)), nickKey: nick, realGone: !av.has(real), dupes: [...PL.all.keys()].filter(k => k === 'RB|hollywoodsmothers').length,
      made, ghostOnMade: made.filter(no => G.g[no]).length, clock: M.clock };
    S.replay = 1; render(); const M1 = model(), av1 = new Set(pool(M1).avail.map(e => e.k));
    out.replay = { shown: M1.madeShown, clock: M1.clock, back: keys.slice(1).every(k => av1.has(k)), first: !av1.has(keys[0]) };
    S.replay = null; render(); return out; })()`);
  ok(`live draft: the 3 picked players left Best available, Sleeper's "Hollywood Smothers" too (key ${dr.nickKey}), with no second entry for him`,
    live && NICK && dr.gone.every(Boolean) && dr.realGone && dr.dupes === 0 && dr.nickKey === 'daylansmothers', JSON.stringify(dr));
  ok(`live draft: ghost picks skip the 3 made picks; the clock is on pick ${dr.clock}`, dr.made.length === 3 && dr.ghostOnMade === 0 && dr.clock === 4, JSON.stringify(dr));
  ok('replay to pick 1: one pick shown, picks 2-3 back in Best available, the clock on pick 2', dr.replay.shown === 1 && dr.replay.clock === 2 && dr.replay.back && dr.replay.first, JSON.stringify(dr.replay));
  MODE.draft = false;
  ok('no page errors at 1280', !errs.length, errs.join(' | '));
  await ctx.close();
}

// ================================================================ 8: after the NFL draft (F14)
{
  MODE.post = true;
  const fx = JSON.parse(fs.readFileSync(path.join(FX, 'draft_latest.json'), 'utf8'));
  const want = {}; Object.keys(fx.picks).forEach(k => { const pos = k.slice(k.lastIndexOf('|') + 1); want[pos] = (want[pos] || 0) + 1; });
  const { ctx, errs, fev, FJ, until, ready } = await open(1280);
  await until(() => fev(`EST && EST.season === ${fx.season}`), 20000);
  const a = await FJ(`(() => { const M = model(), PL = pool(M), DL = DRAFT_LATEST, out = { season: EST.season, n: EST.n, cls: M.season };
    const drafted = Object.keys(DL.picks).map(k => { const i = k.lastIndexOf('|'); return k.slice(i + 1) + '|' + keyName(k.slice(0, i)); });
    const inList = drafted.filter(k => PL.all.has(k) && PROS.pros.some(p => p.pos + '|' + keyName(p.n) === k));
    out.listed = inList.length; out.noOdds = inList.filter(k => PL.all.get(k).hit == null).map(k => PL.all.get(k).name);
    const nick = PL.all.get('RB|' + keyName(${JSON.stringify(NICK ? NICK.n : '')})); out.nick = nick ? { name: nick.name, hit: nick.hit, lbl: nick.lbl } : null;
    out.auto = PROS.pros.filter(p => p.auto).map(p => ({ n: p.n, here: PL.all.has(p.pos + '|' + keyName(p.n)) }));
    out.bad = ${BAD}.test(document.body.innerText); return out; })()`);
  ok(`after the draft: the value estimate refits on the ${a.season} draft file (${Object.entries(a.n).map(([p, n]) => `${p} ${n}`).join(', ')}, the file's own counts)`,
    ready && a.season === fx.season && a.season === a.cls && ['QB', 'RB', 'WR', 'TE'].every(p => a.n[p] === (want[p] || 0)), JSON.stringify({ a, want }));
  ok(`after the draft: all ${a.listed} drafted prospects on the list keep their model odds`, a.listed > 40 && !a.noOdds.length, a.noOdds.join(', '));
  ok(`after the draft: Daylan Smothers, "Hollywood Smothers" in the model files now, keeps his odds (${a.nick && a.nick.hit}%)`, a.nick && a.nick.hit != null, JSON.stringify(a.nick));
  ok(`after the draft: the big-board players stay (${a.auto.length}), no NaN / undefined, no page errors`, a.auto.length > 0 && a.auto.every(x => x.here) && !a.bad && !errs.length, JSON.stringify({ auto: a.auto, errs }));
  MODE.post = false;
  await ctx.close();
}

// ================================================================ 9: phones
{
  const { ctx, page, errs, fev, FJ, ready } = await open(390);
  for (const sp of ['0', '0.8px']) {
    const wide = {};
    await fev(`(() => { let st = document.getElementById('__sp'); if (!st) { st = document.createElement('style'); st.id = '__sp'; document.head.append(st); } st.textContent = ${JSON.stringify(sp)} === '0' ? '' : 'body * { letter-spacing: ${sp} !important; }'; return true; })()`);
    for (const s of ['board', 'avail']) {
      await fev(`(() => { const b = document.querySelector('#dbNlSub [data-dbsub="${s}"]'); if (b) b.click(); return true; })()`); await sleep(800);
      wide[s] = { hub: await page.evaluate(() => document.documentElement.scrollWidth), frame: await FJ(`({ w: document.documentElement.scrollWidth, vw: window.innerWidth, sub: NLX.sub })`) };
    }
    if (sp === '0') {
      await fev(`(() => { const b = document.querySelector('#dbNlSub [data-dbsub="board"]'); if (b) b.click(); return true; })()`); await sleep(800);
      const pc = await FJ(`(() => { const k = [...document.querySelectorAll('#board .db-pk')].find(d => d.querySelector('[data-ghodds]')); return k ? { gh: k.querySelector('[data-ghodds]').textContent, pk: (k.querySelector('[data-pkodds] .db-hit') || {}).textContent } : null; })()`);
      ok(`phones: a ghost pick's card shows his own odds (${pc && pc.gh}) and the pick's labeled history (${pc && pc.pk && pc.pk.trim()})`, pc && /^\d+%$/.test(pc.gh) && /^(picks? \d|lottery avg)/.test((pc.pk || '').trim()), JSON.stringify(pc));
    }
    ok(`phones (390${sp === '0' ? '' : ', text ' + sp + ' wider a letter'}): Board and Best available stay inside the screen (${JSON.stringify(wide)})`,
      ready && Object.values(wide).every(x => x.hub <= 390 && x.frame.w <= x.frame.vw) && wide.board.frame.sub === 'board' && wide.avail.frame.sub === 'avail', JSON.stringify(wide));
  }
  ok('no page errors at 390', !errs.length, errs.join(' | '));
  await ctx.close();
}

// ================================================================ 10: who might still be there (NOTES J55)
{
  const curve = (r, n) => { const x = (r - n) / n ** 0.75; return 1 / (1 + Math.exp(-(0.771 + (r < n ? 3.402 : 2.273) * x))); }, say = p => (p < 0.05 ? '<5%' : p > 0.95 ? '95%+' : `${Math.round(100 * p)}%`);
  const READ = `(() => { const b = document.getElementById('lasts'); if (!b) return null; return { cols: [...b.querySelectorAll('thead th')].slice(3).map(x => [x.textContent, +x.title.replace('Pick ', '')]), rows: [...b.querySelectorAll('tbody tr')].map(r => ({ k: r.dataset.lasts, c: [...r.cells].map(x => x.innerText.trim()) })), txt: b.innerText, how: b.querySelector('details p').textContent }; })()`;
  const go = async (o, w = 1280) => { Object.assign(MODE, { post: true, draft: false, ktc: true }, o); const S = await open(w); await S.until(() => S.fev(`!!KTC_RAW && !!DRAFT_LATEST && DRAFT_LATEST.season === ${o.post === false ? 2026 : 2027}`), 20000); await S.fev('render()'); return S; };
  const S = await go({}), { fev, FJ } = S, a = await FJ(READ), rank = new Map(await FJ(`${JSON.stringify(CLS)}.map((c, i) => [c.pos + '|' + keyName(c.n), i + 1])`)), mine = await FJ(`(() => { const M = model(), me = meRid(M); return M.rows.flatMap(r => r.cells.filter(c => c && !c.made && c.owner === me)).map(c => [c.label, c.no]).sort((x, y) => x[1] - y[1]); })()`);
  const want = mine.filter(c => c[1] >= 4 && c[1] <= 48).slice(0, 3), right = (t, cols) => t.rows.every(r => rank.has(r.k) && r.c[0] === String(rank.get(r.k)) && cols.every((c, i) => r.c[3 + i] === say(curve(rank.get(r.k), c[1]))));
  ok(`still there: a table for your next picks (${want.map(c => c[0]).join(', ')}), each chance the lab's curve on his KTC superflex rank (${a && a.rows.length} rookies)`, S.ready && a && JSON.stringify(a.cols) === JSON.stringify(want) && a.rows.length === 10 && right(a, want), JSON.stringify(a && { c: a.cols, r: a.rows.slice(0, 3) }) + JSON.stringify(want));
  const rk = a ? a.rows.map(r => rank.get(r.k)) : []; ok('still there: in KTC order, starting at the first rookie with a 10% chance to last to your next pick', rk.every((r, i) => !i || r === rk[i - 1] + 1) && curve(rk[0], want[0][1]) >= .1 && (rk[0] === 1 || curve(rk[0] - 1, want[0][1]) < .1), rk.join());
  ok('still there: the hit odds are the ones in Best available', (await FJ(`${JSON.stringify(a ? a.rows.map(r => [r.k, r.c[2]]) : [])}.every(([k, t]) => { const e = pool(model()).all.get(k); return t === (e.hit != null ? e.hit + '%' : '–'); })`)) === true); ok('still there: the shares it was checked at are in "How this works"', a && /said 30%, 27% were there; when it said 72%, 69% were/.test(a.how) && !BAD.test(a.txt + a.how));
  const tap = async i => { const hit = await FJ(`(() => { const b = document.querySelectorAll('#lasts [data-lastat]')[${i}], r = b.getBoundingClientRect(), z = document.elementFromPoint(r.left + r.width / 2, r.top + r.height / 2); b.click(); return !!z && (z === b || b.contains(z)); })()`); return hit; }, hit = await tap(1), t2 = await FJ(READ), r2 = t2.rows.map(r => rank.get(r.k)); ok(`still there: a tap on ${want[1][0]} starts the list there, the same chances beside it`, right(t2, want) && curve(r2[0], want[1][1]) >= .1 && curve(r2[0] - 1, want[1][1]) < .1 && r2[0] > rk[0] && hit, `${hit} ${r2.join()}`); await tap(0); ok('still there: and back', JSON.stringify((await FJ(READ)).rows) === JSON.stringify(a.rows));
  const top = [...rank].find(x => x[1] === 1)[0]; await fev(`(STARS.add(${JSON.stringify(top)}), render())`); const st = await FJ(READ); ok('still there: a starred target leads, however small his chance', st && st.rows[0].k === top && st.rows.length === 11 && st.rows[0].c[3] === say(curve(1, want[0][1])) && right(st, want), JSON.stringify(st && st.rows[0])); await fev(`(STARS.delete(${JSON.stringify(top)}), saveStars(), render())`);
  const oth = await FJ(`(() => { const M = model(), by = {}; M.rows.forEach(r => r.cells.forEach(c => { if (c && !c.made) (by[c.owner] = by[c.owner] || []).push([c.label, c.no]); })); const e = Object.entries(by).map(([k, v]) => [+k, v.sort((x, y) => x[1] - y[1])]).find(([k, v]) => k !== meRid(M) && v[0][1] <= 3); S.hl = e[0]; render(); return e; })()`), ot = await FJ(READ), ow = oth[1].filter(c => c[1] >= 4 && c[1] <= 48).slice(0, 3);
  ok(`still there: another team highlighted (its first pick is ${oth[1][0][0]}): its own picks, none before the 4th`, ot && JSON.stringify(ot.cols) === JSON.stringify(ow) && right(ot, ow) && /this team's picks/.test(ot.how), JSON.stringify(ot && ot.cols)); await fev('(S.hl = null, render())');
  const off = async (nm, on, undo) => { await fev(on); const x = await FJ(READ); await fev(undo); const y = await FJ(READ); return [nm, x === null && y !== null]; }, no = [await off('one QB', '(CTX.sf = false, render())', '(CTX.sf = true, render())'), await off('drafts veterans', '(CTX.vetPool = true, render())', '(CTX.vetPool = false, render())'), ['14 or 10 teams', false]];
  no[2][1] = (await FJ(`(() => { const M = model(), PL = pool(M); return [!!lastsRanks(M, PL), !!lastsRanks({ ...M, N: 14 }, PL), !!lastsRanks({ ...M, N: 10 }, PL)]; })()`)).join() === 'true,false,false';
  ok(`still there: not where it wasn't tested (${no.map(x => x[0]).join(', ')})`, no.every(x => x[1]), JSON.stringify(no)); ok('still there: no page errors', !S.errs.length, S.errs.join(' | ')); await S.ctx.close();
  const none = []; for (const [nm, o] of [['before the NFL draft', { post: false }], ['two picks in', { draft: true }], ['20 of the class on KTC', { ktc: 'few' }], ['none of it on KTC', { ktc: false }]]) { const Z = await go(o), z = await Z.FJ(READ), nx = await Z.fev(`!document.getElementById('nextpick').classList.contains('hidden')`); none.push([nm, z === null && nx === true]); await Z.ctx.close(); }
  ok(`still there: no table ${none.map(x => x[0]).join(', ')}; the next-pick card is still there`, none.every(x => x[1]), JSON.stringify(none));
  DRAFT.status = 'pre_draft'; const keep = PICKS.splice(0); { const Z = await go({ draft: true }), z = await Z.FJ(READ); ok('still there: a draft set up on Sleeper with nobody picked yet has the table', z && z.rows.length === 10, JSON.stringify(z && z.cols)); await Z.ctx.close(); } DRAFT.status = 'drafting'; PICKS.push(...keep);
  { const Z = await go({}, 390), w = await Z.FJ(`({ t: !!document.getElementById('lasts'), w: document.documentElement.scrollWidth, vw: window.innerWidth, name: Math.min(...[...document.querySelectorAll('#lasts tbody td:nth-child(2)')].map(x => x.getBoundingClientRect().width)) })`); ok(`still there: fits a phone, with room for the names (${Math.round(w.name)} px)`, w.t && w.w <= w.vw && w.name >= 90, JSON.stringify(w)); if (process.env.SHOTS) { const el = await Z.fr.$('#nextpick'); await el.screenshot({ path: path.join(process.env.SHOTS, 'lasts_390.png') }); } await Z.ctx.close(); }
  if (process.env.SHOTS) { const Z = await go({}), el = await Z.fr.$('#nextpick'); await el.screenshot({ path: path.join(process.env.SHOTS, 'lasts_1280.png') }); await Z.ctx.close(); }
  Object.assign(MODE, { post: false, draft: false, ktc: false });
}

await browser.close(); srv.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
