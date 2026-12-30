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
//  10. (Dec 24) the Players and Odds views: the race's odds against the lab's own program (fixtures/race_cases.json), with a wrong
//      shape failing; every pick takes exactly one player out of the odds; a slider makes the players behind him last longer;
//      drafted players are the grey tiles and no one else, with the right pick and distance from their spot; the heat map's cells
//      are the odds at those picks; a past class goes by real drafts' average picks (data/rookie-adp.json), the next one by the
//      market until it has some; what waiting costs; a slid player; both views on a phone
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 node tests/site/check_draft_board.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8798);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const HUB_HOOK = '    function all() {', PAGE_HOOK = '    function render() {';
const FX = path.join(ROOT, 'tests/site/fixtures/postdraft');
const POST = { '/draft_latest.json': 'draft_latest.json', '/data/predraft-wr.json': 'predraft-wr.json', '/data/predraft-rb.json': 'predraft-rb.json',
  '/data/predraft-te.json': 'predraft-te.json', '/data/predraft-qb.json': 'predraft-qb.json', '/data/predraft-b2s.json': 'predraft-b2s.json' };
const MODE = { post: false, draft: false };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]);
  const f = MODE.post && POST[u] ? path.join(FX, POST[u]) : path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f);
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
  // 10. Players and Odds, on the same live draft (3 picks made)
  const CASES = JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/race_cases.json'), 'utf8')).cases;
  const rc = await FJ(`(() => { const T = ${JSON.stringify(CASES)}; const gapOf = (t, shape) => { const items = Array.from({ length: t.n }, (_, i) => ({ k: 'p' + (i + 1), l: Math.log(i + 1 + t.a), s: t.s, gone: t.gone.includes(i + 1) }));
      const P = race(items, t.gone.length, { a: t.a, s: t.s }, shape)(t.m); return Math.max(...t.odds.map((o, i) => t.gone.includes(i + 1) ? (P.has('p' + (i + 1)) ? 9 : 0) : Math.abs(P.get('p' + (i + 1)) - o))); };
    return { worst: Math.max(...T.map(t => gapOf(t, t.shape))), wrong: Math.min(...T.filter(t => t.m > 2).map(t => gapOf(t, t.shape === 'G' ? 'N' : 'G'))) }; })()`);
  ok(`odds: the page's race matches the lab's program on ${CASES.length} cases (largest gap ${rc.worst.toExponential(1)})`, rc.worst < 2e-4, JSON.stringify(rc));
  ok(`odds negative control: another shape is off by ${(100 * rc.wrong).toFixed(1)} points or more on every case`, rc.wrong > 0.004, JSON.stringify(rc));
  const od = await FJ(`(() => { S.hl = 5; const M = model(), PL = pool(M), O = boardOdds(M, PL), gone = S.picks.map(p => pkKey(p)), names = O.order.map(e => e.k), lost = no => O.at(no).size - [...O.at(no).values()].reduce((a, b) => a + b, 0);
    const p1 = O.at(O.now), a = O.at(10), b = O.at(30);
    // the same board, but the player in spot 1 is still there instead of the one in spot 30: whoever comes next lasts longer
    const items = z => O.order.map((e, i) => ({ k: e.k, l: e.lx, s: e.sx, gone: z.includes(i) })), std = race(items([0, 1, 2]), 3, RACE.early)(6), slide = race(items([1, 2, 30]), 3, RACE.early)(6);
    return { now: O.now, done: O.done, adp: O.adp, up: [...p1.values()].every(x => x === 1), noGone: gone.every(k => !a.has(k)), falls: [...b].every(([k, x]) => x <= a.get(k) + 1e-9), l10: lost(10), l30: lost(30), order: JSON.stringify(names) === JSON.stringify([...PL.all.values()].sort(byMarket).map(e => e.k)),
      slide: [3, 4, 5, 8].map(i => slide.get(names[i]) - std.get(names[i])) }; })()`);
  ok(`odds: the pick that's up (${od.now}) has everyone at 100%, drafted players aren't in them, and they only fall`, od.now === 4 && !od.done && od.up && od.noGone && od.falls, JSON.stringify(od));
  // the 30 extra names behind the list take a little of it: never more than the picks in between, and nearly all of them
  ok(`odds: 6 picks in between take ${od.l10.toFixed(2)} players out, 26 take ${od.l30.toFixed(2)}`, od.l10 > 5.9 && od.l10 <= 6.001 && od.l30 > 25.5 && od.l30 <= 26.001, JSON.stringify(od));
  ok(`odds: with the favorite still there, the players behind him last longer (${od.slide.map(x => '+' + (100 * x).toFixed(1)).join(', ')} points)`, od.slide.every(x => x > 0.005), JSON.stringify(od.slide));
  ok('odds: a class with no real drafts yet goes by the market alone', od.adp === 0 && od.order, JSON.stringify({ adp: od.adp }));
  const pv = await FJ(`(() => { document.querySelector('#dbNlSub [data-dbsub="players"]').click(); const M = model(), PL = pool(M), O = boardOdds(M, PL), t = [...document.querySelectorAll('[data-tile]')], g = t.filter(x => x.classList.contains('gone'));
    const spot = k => O.order.findIndex(e => e.k === k) + 1;
    const out = { n: t.length, order: JSON.stringify(t.map(x => x.dataset.tile)) === JSON.stringify(O.order.slice(0, t.length).map(e => e.k)), want: S.picks.map(p => [pkKey(p), p.pick_no - spot(pkKey(p)), spot(pkKey(p)) <= t.length]), got: g.map(x => [x.dataset.tile, x.querySelector('.l4').innerText.replace(/\\s+/g, ' ').trim()]), bad: ${BAD}.test(document.getElementById('board').innerText) };
    t.find(x => !x.classList.contains('gone')).click(); const c = document.querySelector('[data-card]'); out.card = c ? c.innerText : ''; document.querySelector('[data-tile][aria-expanded="true"]').click(); out.closed = !document.querySelector('[data-card]');
    S.replay = 0; render(); out.none = document.querySelectorAll('[data-tile].gone').length; S.replay = null; render(); return out; })()`);
  const dTxt = d => (d > 0 ? '+' + d : d < 0 ? '−' + -d : 'even'), wantG = pv.want.filter(x => x[2]);
  ok(`Players: ${pv.n} tiles in the board's order; the ${wantG.length} drafted ones are the grey ones, each with his pick and distance (${pv.got.map(x => x[1]).join(' · ')}); replay to pick 0 lights them again`,
    pv.n === 60 && pv.order && !pv.bad && pv.got.length === wantG.length && wantG.every(w => (pv.got.find(g => g[0] === w[0]) || ['', ''])[1].endsWith(dTxt(w[1]))) && pv.none === 0, JSON.stringify(pv));
  ok('Players: a tap opens his card with his odds, another closes it', /Chance he's still there/.test(pv.card) && /%/.test(pv.card) && pv.closed, pv.card);
  const hv = await FJ(`(() => { document.querySelector('#dbNlSub [data-dbsub="odds"]').click(); const M = model(), PL = pool(M), O = boardOdds(M, PL), cols = openOf(M, 5, false).filter(c => c.no !== O.now), heads = [...document.querySelectorAll('.hm-t thead th')].slice(1).map(x => x.textContent.trim());
    const rows = [...document.querySelectorAll('.hm-t [data-odds]')], bad = rows.filter(r => { const k = r.dataset.odds, c = [...r.querySelectorAll('td.c')].map(x => x.textContent); return cols.some((q, i) => c[i] !== pct(O.at(q.no).get(k))); }).map(r => r.dataset.odds);
    const gone = S.picks.map(p => pkKey(p)), out = { heads, want: cols.map(c => c.label), n: rows.length, bad, gone: rows.filter(r => gone.includes(r.dataset.odds)).length };
    document.querySelector('[data-vcols="all"]').click(); out.every = document.querySelectorAll('.hm-t thead th').length - 1; out.open = O.open.length - 1; document.querySelector('[data-vcols="mine"]').click();
    const warn = () => /Trust the No. 1 player's odds least/.test([...document.querySelectorAll('.pb-note')].map(x => x.textContent).join(' ')), keepA = RADP, f1 = { n: 50, live: 0, len: 48, m: { [O.order[0].k]: [1.2, 50] } };
    out.warn = warn(); RADP = { [M.season]: { sf: f1, oneqb: f1 } }; render(); out.warnReal = warn(); RADP = keepA; render();
    const w = [...document.querySelectorAll('#nextpick [data-wait] > div')].map(x => x.innerText.replace(/\\s+/g, ' ')); out.wait = w;
    const W = waitCost(PL, O, openOf(M, 5, false)[0], openOf(M, 5, false)[1]); out.costs = W.map(x => x.cost); out.lost = W.map(x => lostTxt(x)); S.hl = undefined; document.querySelector('#dbNlSub [data-dbsub="board"]').click(); return out; })()`);
  ok(`Odds: a column for each open pick of the highlighted team (${hv.heads.join(', ')}), ${hv.n} players, every cell the odds at that pick, no drafted player; Every pick shows all ${hv.every} still to come`,
    JSON.stringify(hv.heads) === JSON.stringify(hv.want) && hv.n > 30 && !hv.bad.length && hv.gone === 0 && hv.every === hv.open, JSON.stringify(hv));
  // whoever is under 3% at every pick shown is named in one line, not given a red row; nobody else is missing
  const sk = await FJ(`(() => { document.querySelector('#dbNlSub [data-dbsub="odds"]').click(); const out = [], keepA = RADP, M1 = model(), m = {}; [...pool(M1).all.values()].sort(byMarket).forEach((e, i) => { m[e.k] = [i + 1, 50]; }); const v = { n: 50, live: 0, len: 48, m };
    // from a list alone, and with 50 real drafts behind it (sharper odds, so more of them are out of reach)
    for (const real of [0, 1]) for (let r = 1; r <= 12; r++) { RADP = real ? { [M1.season]: { sf: v, oneqb: v } } : keepA; S.hl = r; render(); const M = model(), O = boardOdds(M, pool(M)), cols = openOf(M, r, false).filter(c => c.no !== O.now); if (!cols.length) continue;
      const P = cols.map(c => O.at(c.no)), low = O.order.filter(e => P[0].has(e.k) && e.pl <= cols[cols.length - 1].no && P.every(p => p.get(e.k) < 0.03)).map(e => e.k), rows = [...document.querySelectorAll('.hm-t [data-odds]')].map(x => x.dataset.odds), el = document.querySelector('[data-sunk]');
      out.push({ r, low: low.length, line: el ? +el.dataset.sunk : 0, both: rows.filter(k => low.includes(k)).length, real, top: rows[0] === O.order.filter(e => P[0].has(e.k) && !low.includes(e.k))[0].k }); }
    RADP = keepA; S.hl = undefined; document.querySelector('#dbNlSub [data-dbsub="board"]').click(); return out; })()`);
  ok(`Odds: players under 3% at every pick shown are named in one line, not given a row (${sk.map(x => x.low).join(', ')} by team)`, sk.length > 8 && sk.some(x => x.low > 0) && sk.some(x => !x.low) && sk.every(x => x.line === x.low && !x.both && x.top), JSON.stringify(sk));
  ok("Odds: from a ranking alone it says to trust the No. 1 player's odds least; with real drafts of the class it doesn't", hv.warn && !hv.warnReal, JSON.stringify([hv.warn, hv.warnReal]));
  ok(`what waiting costs: four positions, none below zero (${hv.wait.map(x => x.split(' ').slice(0, 1) + ' ' + (x.match(/−[\d,]+/) || [''])[0]).join(' · ')}), and "costs most" is on the largest`, hv.wait.length === 4 && hv.costs.every(x => x >= 0 && x <= 1)
    && hv.wait.every((x, i) => x.includes(`−${hv.lost[i]} `) || x.includes(`−${hv.lost[i]}`)) && hv.wait.filter(x => /costs most/.test(x)).length === 1 && (n => n[hv.wait.findIndex(x => /costs most/.test(x))] === Math.max(...n))(hv.lost.map(x => +x.replace(/,/g, ''))), JSON.stringify(hv));
  // a slid player: with picks 1-3 replaced by three from the middle of the board, the player in spot 1 is still there at pick 16
  const sl = await FJ(`(() => { const keep = S.picks, M0 = model(), PL0 = pool(M0), O0 = boardOdds(M0, PL0), mk = (e, no) => ({ pick_no: no, round: Math.ceil(no / 12), roster_id: ((no - 1) % 12) + 1, player_id: 'z' + no, metadata: { first_name: e.name.split(' ')[0], last_name: e.name.split(' ').slice(1).join(' '), position: e.pos } });
    S.picks = O0.order.slice(1, 16).map((e, i) => mk(e, i + 1)); document.querySelector('#dbNlSub [data-dbsub="players"]').click(); const f = [...document.querySelectorAll('[data-tile].fell')].map(x => [x.dataset.tile, x.querySelector('.pb-fell').textContent]);
    S.picks = O0.order.slice(0, 15).map((e, i) => mk(e, i + 1)); render(); const none = document.querySelectorAll('[data-tile].fell').length;
    S.picks = [0, 1, 2, 3, 5, 6, 7, 8].map((j, i) => mk(O0.order[j], i + 1)); render(); const near = document.querySelectorAll('[data-tile].fell').length; S.picks = keep; document.querySelector('#dbNlSub [data-dbsub="board"]').click(); return { first: O0.order[0].k, f, none, near }; })()`);
  ok(`slid: the player in spot 1 still there at pick 16 is ringed (${JSON.stringify(sl.f)}); nobody is when the first 15 go in order, or when the player in spot 5 is there at pick 9`, sl.near === 0 && sl.f.length === 1 && sl.f[0][0] === sl.first && sl.f[0][1] === '+15' && sl.none === 0, JSON.stringify(sl));
  // the hub's nicknames can land after the data files: whoever goes by another name there must still be found in them
  const nk = await FJ(`(() => { const A = ALIAS, k = 'WR|kevinconcepcion', has = () => [!!MODEL_DB[k], !!B2DB[k], !!(RADP && RADP['2026'].sf.m[k])], was = has(); ALIAS = {}; KEYED.forEach(f => f()); const without = has(); setAliases(A); return { n: Object.keys(A).length, was, without, after: has() }; })()`);
  ok(`nicknames that land after the files: the lookups are built again (KC Concepcion: ${nk.without} without them, ${nk.after} with)`, nk.n > 5 && nk.after.every(Boolean) && nk.was.every(Boolean) && nk.without.some(x => !x), JSON.stringify(nk));
  // real drafts' average picks: a past class goes by them; the next class mixes them in by how many there are
  const ra = await FJ(`(() => { const keepA = RADP, M = model(), PL = pool(M), mk = [...PL.all.values()].sort(byMarket), last = mk[29].k, m = {}; mk.forEach((e, i) => { m[e.k] = i + 1.5; }); m[last] = 1.0;   // everyone else goes where the market has him
       const put = n => { const mm = Object.fromEntries(Object.entries(m).map(([k, x]) => [k, [x, n]])), v = { n, live: 0, len: 48, m: mm }; RADP = { [M.season]: { sf: v, oneqb: v } }; return placeAll(M, PL).order.findIndex(e => e.k === last) + 1; };
    const out = { none: (RADP = null, placeAll(M, PL).order.findIndex(e => e.k === last) + 1), few: put(2), many: put(400), old: (() => { const M0 = { ...M, season: M.season - 1 }, mm = Object.fromEntries(Object.entries(m).map(([k, x]) => [k, [x, 2]])), v = { n: 2, live: 0, len: 48, m: mm }; RADP = { [M0.season]: { sf: v, oneqb: v } }; return placeAll(M0, PL).order.findIndex(e => e.k === last) + 1; })() }; RADP = keepA; out.file = RADP ? Object.fromEntries(Object.entries(RADP).map(([y, f]) => [y, Object.fromEntries(Object.entries(f).map(([k, v]) => [k, [v.n, Object.keys(v.m).length]]))])) : null; placeAll(M, PL); return out; })()`);
  ok(`real drafts: a player the market has 30th and every draft took first moves up with more drafts (${ra.none} → ${ra.few} → ${ra.many}), and in a past class he's first at once; the file has ${JSON.stringify(ra.file)}`, ra.old === 1 && ra.none === 30 && ra.few < 30 && ra.many === 1 && ra.few > ra.many && ra.file && ra.file['2026'] && ra.file['2026'].sf[0] >= 100, JSON.stringify(ra));
  // a player the finished drafts keep passing over isn't in the file at all: he drops. Drafts still under way don't say that yet, and a name that matches nobody may be him
  const po = await FJ(`(() => { const keepA = RADP, M = model(), PL = pool(M), mk = [...PL.all.values()].sort(byMarket), e0 = mk[19], e1 = mk.find((e, i) => i > 32 && e.pos === e0.pos), m = {}; mk.forEach((e, i) => { if (e !== e0) m[e.k] = [i + 1, 40]; });
    const put = (n, live, more = {}) => { const v = { n, live, len: 48, m: { ...m, ...more } }; RADP = { [M.season]: { sf: v, oneqb: v } }; return placeAll(M, PL).order.findIndex(e => e.k === e0.k) + 1; };
    // one unmatched name, two players of his position missing: only the nearer one may be him
    const two = () => { const mm = { ...m, [e0.pos + '|someoneelse']: [21, 40] }; delete mm[e1.k]; const v = { n: 40, live: 0, len: 48, m: mm }; RADP = { [M.season]: { sf: v, oneqb: v } }; const o = placeAll(M, PL).order.map(e => e.k); return [o.indexOf(e0.k) + 1, o.indexOf(e1.k) + 1, mk.indexOf(e1) + 1]; };
    const other = e0.pos === 'WR' ? 'RB' : 'WR', out = { two: two(), finished: put(40, 0), under: put(40, 40), few: put(40, 37), late: put(40, 0, { [e0.pos + '|someoneelse']: [55, 40] }), near: put(40, 0, { [e0.pos + '|someoneelse']: [21, 40] }), elsewhere: put(40, 0, { [other + '|someoneelse']: [21, 40] }) }; RADP = keepA; placeAll(M, PL); return out; })()`);
  ok(`real drafts: 20th on the market but passed over by 40 finished drafts, he drops to ${po.finished} (${po.few} after 3); not while they're all under way (${po.under}), nor when a name near his spot at his position matches nobody (${po.near})`,
    po.finished > 50 && po.few > 30 && po.few < po.finished && po.under === 20 && po.near === 20 && po.late === po.finished && po.elsewhere === po.finished, JSON.stringify(po));
  ok(`real drafts: one name near his spot that matches nobody keeps one player's spot, not everyone's at the position (he stays ${po.two[0]}th; the ${po.two[2]}th on the market drops to ${po.two[1]})`,
    po.two[0] === 20 && po.two[1] > 50 && po.two[2] < 50, JSON.stringify(po.two));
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
    for (const s of ['board', 'players', 'odds', 'avail']) {
      await fev(`(() => { const b = document.querySelector('#dbNlSub [data-dbsub="${s}"]'); if (b) b.click(); return true; })()`); await sleep(800);
      wide[s] = { hub: await page.evaluate(() => document.documentElement.scrollWidth), frame: await FJ(`({ w: Math.max(document.documentElement.scrollWidth, ...[...document.querySelectorAll('.pb, .pb-t, .hm-wrap, #nextpick, #dbNlSub')].map(x => Math.ceil(x.getBoundingClientRect().right))), vw: window.innerWidth, sub: NLX.sub })`) };   // the page clips what's too wide, so the new parts' own edges are measured
    }
    if (sp === '0') {
      await fev(`(() => { const b = document.querySelector('#dbNlSub [data-dbsub="board"]'); if (b) b.click(); return true; })()`); await sleep(800);
      const pc = await FJ(`(() => { const k = [...document.querySelectorAll('#board .db-pk')].find(d => d.querySelector('[data-ghodds]')); return k ? { gh: k.querySelector('[data-ghodds]').textContent, pk: (k.querySelector('[data-pkodds] .db-hit') || {}).textContent } : null; })()`);
      ok(`phones: a ghost pick's card shows his own odds (${pc && pc.gh}) and the pick's labeled history (${pc && pc.pk && pc.pk.trim()})`, pc && /^\d+%$/.test(pc.gh) && /^(picks? \d|lottery avg)/.test((pc.pk || '').trim()), JSON.stringify(pc));
    }
    ok(`phones (390${sp === '0' ? '' : ', text ' + sp + ' wider a letter'}): all four views stay inside the screen (${JSON.stringify(wide)})`,
      ready && Object.entries(wide).every(([k, x]) => x.hub <= 390 && x.frame.w <= x.frame.vw && x.frame.sub === k), JSON.stringify(wide));
  }
  ok('no page errors at 390', !errs.length, errs.join(' | '));
  await ctx.close();
}

await browser.close(); srv.close();
console.log(`\n${pass} passed, ${fail} failed`);
process.exit(fail ? 1 : 0);
