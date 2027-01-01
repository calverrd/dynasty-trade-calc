// Self-test of the Prospects page (prospects.html, the hub's Prospects tab), from Gemini's Prospects audit and its reviews
// (Dec 14). Headless Chromium on the repo's own data files and tests/site/fixtures/postdraft/, no network. What it checks
// (CLAUDE.md rule 4: every filter, sort and fix non-empty, with failures injected):
//   1. the page's odds formula against every row the model files scored with their full fit (fit and projected rows),
//      all four positions, and the best-two formula against every projected row of predraft-b2s.json; TE on both file
//      formats (the disk file, which must carry each fit's own scaling, and the same file with it taken out), with the
//      format each run has read by the test itself, not by the page's pmTeScaled
//   2. WR 14+ odds never above 12+ (and the cap changes at least one value), TE 17+ never above 12+, a missing TE yard
//      share filled and a TE over 258 lb rescaled on the scaled format; each file's last finished season against the
//      builders' rule on the day the file was built
//   3. the model-shape guard on all four files at once (injected: WR inputs reordered, RB intercept gone, QB fill gone,
//      TE cut renamed): each keeps its own odds at the board slot, recalculates nothing and says why, a Pending prospect
//      keeps the Pending reason, and a WR edit doesn't move the other WRs; a best-two input the page doesn't build gives none
//   4. filters (each position, each tier and Pending, each QB type, the search with an apostrophe), every sort over the
//      whole list, and Show more (50 at 1280, 25 at 390, back to the first page on a position, tier, QB type, search or
//      sort change), all read from the table and checked against the page's own list on every read
//   5. the pick editor: an edited pick recalculates with the formula, Escape undoes it, the single-row reset and Reset
//      all put the file's odds back; WR class ranks: the file's with no edit, and with one (up, down, a Pending WR given
//      a pick) every WR's place as the class now stands, 1..n with no repeats or gaps, only the moved ones recalculated
//   6. edits saved per class ({ season, picks }): kept across a reload, a flat object from before Dec 14 read as the 2027
//      class, an object for another class ignored (injected)
//   7. injected states: a draft file for this class (with a board nickname) puts real picks in and hides the editor; a
//      draft file for last year's class is ignored; a 404 model file names the positions that loaded, without errors;
//      after the draft with the builders' own post-draft files: the board-added players stay, every pick lands with the
//      file's odds (the nickname's too), the undrafted say "Not drafted"; a board file that doesn't load falls back
//   8. the counts wait for the model files (the WR file held until the test releases it); the tier record counts match
//      the hub's own (two implementations of the same rule)
//   9. phones (390): cards, 25 a page, nothing scrolls sideways, the single-row reset is a 44 px target, the tier
//      record's mark buttons switch the table
//  10. the hub: every prospect on the page opens a player card (Pending ones too), one of them by the button's own click
//  11. the Model odds bar (Dec 14, owner): every row's segments are its own odds at the two marks, rounded down, adding
//      to 100 (TE: both greens are hits, 17+ dark); the headline hit odds read the same in the bar; phones keep it inside
//      the card
//      inside the embedded page; with no class sent, an older player's card wins over a same-name prospect (injected);
//      the card's board line finds every board nickname; the hub's and the page's nickname lists match
//      scripts/predraft/sync_boards.py ALIAS (read by Python from the module itself)
//  11. the page writes nothing to localStorage but its edits and sub-tab; no page errors on any load
//  0. (Dec 31) with 2.0 on (model-facts.js) the page is the cards (check_prospects_beta.mjs tests them) and the list of 1 to 9, 11 and 12 is out of sight: those are left out, and the hub's part runs on the cards
//  12. past classes and the new columns (Dec 20, owner): the class menu lists every class the model files hold; each
//      class shows exactly its drafted rows, with the file's own odds at the real pick (bar segments), tier, pick, the
//      best-two file's number and the Result from the file's outcome fields (TE: 12+ is "safe", 17+ "up"); filters,
//      search and every sort in a past class; back to the board class restores the list; the upcoming class's Proj
//      best 2 column = each prospect's best-two number; after its draft the header reads Post-draft and the extra odds
//      column goes; injected: a past row with no tier and none in the best-two file shows "No tier" / "—"; phones keep
//      past cards inside the screen
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [TW_CSS=<tailwind css>] node tests/site/check_prospects.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url'; import { execFileSync } from 'child_process';
import { buildLeague } from './fixture.mjs'; import mf from './facts.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8796);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const { nnDraft } = await import(pathToFileURL(path.join(ROOT, 'scripts/update-ktc.mjs')).href);   // the draft file's own name key
const PAGE_HOOK = '    function render() {', HUB_HOOK = '    function all() {';
let OVR = {};   // path -> body (string), 404, or 'hold' (answered when release() is called), per load
const HELD = [], release = () => { while (HELD.length) HELD.shift()(); };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (OVR[u] === 404) { r.writeHead(404); r.end(); return; }
  if (OVR[u] === 'hold') { delete OVR[u]; HELD.push(() => srv.emit('request', q, r)); return; }   // (Dec 14, Gemini) no wall-clock delay
  const type = u.endsWith('.html') ? 'text/html' : u.endsWith('.json') ? 'application/json' : u.endsWith('.css') ? 'text/css' : 'text/javascript';
  if (typeof OVR[u] === 'string') { r.writeHead(200, { 'content-type': type }); r.end(OVR[u]); return; }
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f);
  if (u === '/prospects.html') b = b.toString('utf8').replace(PAGE_HOOK, `    window.__ev = s => eval(s);\n${PAGE_HOOK}`);
  if (u === '/index.html') b = b.toString('utf8').replace(HUB_HOOK, `    window.__ev = s => eval(s);\n${HUB_HOOK}`);
  r.writeHead(200, { 'content-type': type }); r.end(b);
}).listen(PORT);

const checks = [], ok = (name, cond, detail = '') => checks.push([name, !!cond, detail]);
const sleep = ms => new Promise(r => setTimeout(r, ms));
const errs = [];
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
const route = async pg => pg.route(/^https?:\/\/(?!localhost)/, rt => {
  const u = new URL(rt.request().url());
  if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? rt.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : rt.continue();
  return rt.fulfill({ body: '' });
});
const css = async pg => { if (process.env.OFFLINE === '1' && process.env.TW_CSS) await pg.addStyleTag({ content: fs.readFileSync(process.env.TW_CSS, 'utf8') }); };
const disk = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8'));

// open the standalone page; opts: viewport width, storage to seed, file overrides
async function openPage({ width = 1280, seed = null, ovr = {}, label = '' } = {}) {
  OVR = ovr;
  const ctx = await browser.newContext({ viewport: { width, height: 900 } });
  const pg = await ctx.newPage();
  pg.on('pageerror', e => errs.push(`${label || 'page'}: ${String(e.message || e).slice(0, 200)}`));
  if (seed) await pg.addInitScript(s => { try { if (!sessionStorage.getItem('__seeded')) { Object.entries(s).forEach(([k, v]) => localStorage.setItem(k, v)); sessionStorage.setItem('__seeded', '1'); } } catch (e) { /* */ } }, seed);
  await route(pg);
  await pg.goto(`http://localhost:${PORT}/prospects.html`);
  await css(pg);
  const ev = s => pg.evaluate(x => window.__ev(x), s), J = async s => JSON.parse(await ev(`JSON.stringify(${s})`));
  const t0 = Date.now(); while (Date.now() - t0 < 30000) { try { if (await ev('PM_SETTLED')) break; } catch (e) { /* */ } await sleep(200); }
  await sleep(600);
  return { ctx, pg, ev, J };
}
const SEASON = disk('data/predraft-wr.json').current.season, TWO = mf.set('prospect') === 'two';

// ================================================================ 1-3. formulas, caps, shape guard
if (!TWO) {
  const tePath = 'data/predraft-te.json', teDisk = disk(tePath);
  const scaled = M => ['safe', 'up'].every(k => M.calib && M.calib[k] && Array.isArray(M.calib[k].mu));
  const strip = d => { const c = JSON.parse(JSON.stringify(d)); ['safe', 'up'].forEach(k => { delete c.model.calib[k].mu; delete c.model.calib[k].sd; delete c.model.calib[k].impute; }); return c; };
  // (Dec 14, Gemini's v2.1 review) which TE format each run has is the test's own reading of the file (scaled), not the
  // page's pmTeScaled: a page that misread a scaled file would otherwise widen its own tolerance and skip its own checks.
  // Since the Dec 14 regrade the file on disk is scaled; the older format is the same file with the scaling taken out.
  ok("the TE file on disk carries each fit's own scaling (rbte_model.py since Dec 14)", scaled(teDisk.model));
  const runs = [['disk', {}, scaled(teDisk.model)], ['TE without its scaling (older format)', { '/data/predraft-te.json': JSON.stringify(strip(teDisk)) }, false]];
  for (const [lbl, ovr, expect] of runs) {
    const { ctx, J } = await openPage({ ovr, label: `formulas ${lbl}` });
    const R = await J(`(() => { const out = {};
      ['WR', 'RB', 'TE', 'QB'].forEach(pos => { const P = PM[pos]; if (!P) return; const [hk, sk] = HEADKEY(pos), sc = pos === 'TE' ? ${expect} : null;
        let n = 0, dh = 0, ds = 0, ns = 0; const miss = [], worst = [];
        P.rows.filter(r => (r.st === 'fit' || r.st === 'proj') && r[hk] != null).forEach(r => {
          if (pos === 'TE' && !sc && r.wt > 258) return;   // the older format can't rescale these (by design)
          const o = pmOdds(pos, r, r.st === 'proj' ? r.bd : r.pk, pos === 'WR' ? r.rk : null); if (!o || !Number.isFinite(o[0])) { miss.push(r.n); return; }   // a NaN fails here (it compares false, so it would slip past a max)
          n++; const a = Math.abs(o[0] - r[hk]); if (a > dh) { dh = a; worst[0] = r.n; }
          if (pos === 'TE' && !sc && r.ms == null) { if (o[1] != null) miss.push(r.n + ' (17+ with no yard share)'); return; }   // the older format has no fill for a missing yard share (by design)
          if (r[sk] != null) { ns++; const b = o[1] == null || !Number.isFinite(o[1]) ? 99 : Math.abs(o[1] - r[sk]); if (b > ds) { ds = b; worst[1] = r.n; } } });
        out[pos] = { n, dh, ds, ns, miss, worst, bad: P.bad, scaled: sc, pageScaled: pos === 'TE' ? pmTeScaled(P.d.model) : null, lcs: P.lcs, fileLcs: P.d.lcs == null ? null : P.d.lcs, built: String(P.d.version || '').split(' ')[1] || '' }; });
      return out; })()`);
    const TOL = { WR: 0.11, RB: 0.11, QB: 0.11, TE: expect ? 0.11 : 0.25 };
    if (R.TE) ok(`${lbl}: the page reads the TE file as ${expect ? 'scaled' : 'the older format'}`, R.TE.pageScaled === expect);
    for (const pos of ['WR', 'RB', 'TE', 'QB']) {
      const x = R[pos];
      if (!x) { ok(`${lbl}: ${pos} model loaded`, false); continue; }
      ok(`${lbl}: ${pos} file passes the shape guard`, !x.bad, x.bad);
      ok(`${lbl}: ${pos} formula = the file's odds on ${x.n} rows (second mark ${x.ns})${pos === 'TE' ? (x.scaled ? ', fits\' own scaling' : ', older offsets') : ''}; max ${x.dh.toFixed(2)} / ${x.ds.toFixed(2)}`,
        x.n >= 10 && x.ns >= 10 && x.dh <= TOL[pos] && x.ds <= TOL[pos] && !x.miss.length, `max ${x.dh.toFixed(2)} / ${x.ds.toFixed(2)} (tol ${TOL[pos]}; ${x.worst.join(', ')}); no odds: ${x.miss.slice(0, 4).join(', ')}`);
      // (Dec 14, Gemini) the builders' rule (last finished NFL season: the year before from March 1) on the day the file
      // was built (its version date), so the morning between March 1 and that day's 12:41 regrade isn't red
      const bd0 = /^\d{4}-\d{2}-\d{2}$/.test(x.built) ? new Date(x.built + 'T12:00:00Z') : new Date(), lcs = bd0.getUTCFullYear() - (bd0.getUTCMonth() >= 2 ? 1 : 2);
      if (lbl === 'disk') ok(`${pos} last finished season ${x.lcs} (${x.fileLcs != null ? 'stamped in the file' : 'read from the rows'}; built ${x.built})`, x.lcs === lcs && (x.fileLcs == null || x.fileLcs === x.lcs), `expected ${lcs}`);
    }
    if (lbl === 'disk') {
      // 2. WR cap: no 14+ above 12+ anywhere in the class-rank range, and the cap does something
      const W = await J(`(() => { const M = PM.WR.d.model, lin = (m, z) => m.intercept + m.coef.reduce((t, c, i) => t + c * z[i], 0); let inv = 0, capped = 0, n = 0;
        for (let k = 1; k <= 120; k++) for (const ed of [0, 1]) for (const eb of [0, 1]) { const o = pmOdds('WR', { ed, eb }, 100, k); n++; if (!(o[0] <= o[1] + 1e-9)) inv++;
          const z = [Math.log(k + 2), ed, eb].map((x, i) => (x - M.mu[i]) / M.sd[i]); if (lin(M.up, z) > lin(M.safe, z)) capped++; }
        return { inv, capped, n }; })()`);
      ok(`WR 14+ never above 12+ (${W.n} rank / declare / breakout combinations)`, W.inv === 0, `${W.inv} inversions`);
      ok(`the WR cap changes ${W.capped} of them (not a no-op)`, W.capped > 0);
      // 3. best two: every projected row of predraft-b2s.json
      const B = await J(`(() => { const out = {}; Object.keys(B2 || {}).forEach(pos => { const P = PM[pos]; if (!P) return; let n = 0, d = 0, w = ''; const miss = [];
        P.rows.filter(r => r.st === 'proj' && r.bd).forEach(r => { const fv = (B2ROWS[pos] || {})[nn(r.n) + '|' + r.yr]; if (fv == null) return;
          const v = b2Calc(pos, r, r.bd, pos === 'WR' ? r.rk : null); if (v == null || !Number.isFinite(v)) { miss.push(r.n); return; } n++; const a = Math.abs(v - fv); if (a > d) { d = a; w = r.n; } });
        out[pos] = { n, d, w, miss }; }); return out; })()`);
      for (const pos of ['WR', 'RB', 'TE', 'QB']) { const x = B[pos]; ok(`best-two formula = the file on ${x ? x.n : 0} ${pos} prospects`, x && x.n >= 5 && x.d <= 0.06 && !x.miss.length, x ? `max ${x.d.toFixed(2)} (${x.w}); none: ${x.miss.slice(0, 3)}` : 'no B2 file'); }
      const B2bad = await J(`(() => { const c = B2.WR.cols.slice(), r = Object.values(PM.WR.cur).find(x => x.st === 'proj' && x.bd); B2.WR.cols = c.slice(0, -1).concat('zz'); const v = b2Calc('WR', r, r.bd, r.rk); B2.WR.cols = c; return { v, back: b2Calc('WR', r, r.bd, r.rk) }; })()`);
      ok('best two: an input the page does not build gives no number (injected), and the real columns give one', B2bad.v === null && B2bad.back != null);
    }
    if (expect) {   // the scaled format's checks, on the run the test knows is scaled
      // the scaled format's two new abilities: a missing yard share is filled, a TE over 258 lb is rescaled
      const T = await J(`(() => { const P = PM.TE, rows = P.rows.filter(r => (r.st === 'fit' || r.st === 'proj') && r.p2 != null && (r.ep || r.pk));
        const noMs = rows.filter(r => r.ms == null).map(r => { const o = pmOdds('TE', r, r.st === 'proj' ? r.bd : r.pk); return o && Number.isFinite(o[1]) ? Math.abs(o[1] - r.p2) : 99; });
        const r = rows[0], a = pmOdds('TE', Object.assign({}, r, { wt: 250 }), 40), b = pmOdds('TE', Object.assign({}, r, { wt: 275 }), 40);
        let inv = 0; rows.forEach(x => { const o = pmOdds('TE', x, x.st === 'proj' ? x.bd : x.pk); if (!o || !(o[1] <= o[0] + 1e-9)) inv++; });
        return { noMs, a, b, inv }; })()`);
      ok(`TE (scaled): ${T.noMs.length} rows with no yard share get the file's 17+ odds`, T.noMs.length >= 1 && T.noMs.every(d => d <= 0.11), JSON.stringify(T.noMs));
      ok('TE (scaled): a 275 lb TE gets odds, and they differ from 250 lb', T.b && T.a && Number.isFinite(T.b[0]) && Number.isFinite(T.a[0]) && T.b[0] !== T.a[0], JSON.stringify([T.a, T.b]));
      ok('TE 17+ never above 12+', T.inv === 0, `${T.inv}`);
    }
    await ctx.close();
  }
  // the shape guard, injected on all four files at once (Dec 14, Gemini's v2.1 review: only WR had been tried):
  // WR inputs reordered, RB intercept gone, QB fill for a missing carry share gone, TE 12+ cut renamed (258 -> 250 lb)
  const bad = { wr: d => { d.model.cols = [d.model.cols[0], d.model.cols[2], d.model.cols[1]]; }, rb: d => { d.model.intercept = null; },
    qb: d => { delete d.model.impute; }, te: d => { d.model.calib.safe.cols = ['log_pick', 'lbs_over_250']; } };
  const ovrBad = Object.fromEntries(Object.entries(bad).map(([k, f]) => { const d = disk(`data/predraft-${k}.json`); f(d); return [`/data/predraft-${k}.json`, JSON.stringify(d)]; }));
  const { ctx, J } = await openPage({ ovr: ovrBad, label: 'shape guard' });
  const G = await J(`(() => { const out = {}; const [W1, W2] = D.pros.filter(x => x.pos === 'WR' && x.dcSrc === 'proj' && x.hit != null);
    ['WR', 'RB', 'TE', 'QB'].forEach(pos => { const [hk] = HEADKEY(pos), p = D.pros.find(x => x.pos === pos && x.dcSrc === 'proj' && x.hit != null), q = D.pros.find(x => x.pos === pos && x.dcSrc === 'out');
      const o = { bad: PM[pos].bad, fileOdds: !!p && p.hit === p.r[hk], pending: q ? q.why : 'none' };
      if (p) { OV[okey(p)] = p.dcPick + 7; recompute(); o.after = { hit: p.hit, why: p.why }; if (pos === 'WR') o.otherWR = W2 && W2 !== p ? W2.hit === W2.r.p14 && W2.dcRank === W2.r.rk : 'n/a'; delete OV[okey(p)]; recompute(); }
      out[pos] = o; }); return out; })()`);
  for (const pos of ['WR', 'RB', 'TE', 'QB']) {
    const x = G[pos];
    ok(`shape guard (${pos} file broken, injected): flagged (${x.bad}), the board-slot odds are the file's own`, !!x.bad && x.fileOdds, JSON.stringify(x).slice(0, 160));
    ok(`shape guard ${pos}: an edited pick is not recalculated and says why; a Pending prospect keeps the Pending reason`, x.after && x.after.hit == null && /changed/.test(x.after.why) && /^Pending/.test(x.pending), JSON.stringify([x.after, x.pending]).slice(0, 200));
  }
  ok('shape guard WR: an edit leaves the other WRs on the file\'s ranks and odds (no ripple on a broken file)', G.WR.otherWR === true, String(G.WR.otherWR));
  await ctx.close();
}

// ================================================================ 8. the counts wait for the model files (the WR file held back)
if (!TWO) {
  OVR = { '/data/predraft-wr.json': 'hold' };
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }), pg = await ctx.newPage();
  pg.on('pageerror', e => errs.push(`slow file: ${String(e.message || e).slice(0, 200)}`));
  await route(pg); await pg.goto(`http://localhost:${PORT}/prospects.html`);
  { const t0 = Date.now(); while (!HELD.length && Date.now() - t0 < 15000) await sleep(50); }   // the page has asked for the WR file
  await pg.waitForFunction(() => document.getElementById('count').textContent.length > 0);
  const early = await pg.evaluate(() => ({ count: document.getElementById('count').textContent, tab: document.querySelector('#prNlTabs [data-prsub="board"]')?.textContent || '' }));
  release();
  await pg.waitForFunction(() => /\d+ of \d+ prospects/.test(document.getElementById('count').textContent), null, { timeout: 15000 }).catch(() => {});
  const late = await pg.evaluate(() => document.getElementById('count').textContent);
  ok(`no prospect count before the model files load ("${early.count}" / "${early.tab}"), then the count ("${late}")`, !/\d/.test(early.count) && !/\d/.test(early.tab) && /\d+ of \d+ prospects/.test(late));
  await ctx.close(); OVR = {};
}

// ================================================================ 4-6, 8, 11. the page at 1280
let PROS = [], HIST = {};
if (TWO) for (const width of [1280, 390]) {
  const { ctx, pg, J } = await openPage({ width, label: `2.0 ${width}` });
  await pg.waitForSelector('#btRows tr.bt-row'); const seen = await pg.evaluate(() => { const on = s => [...document.querySelectorAll(s)].filter(e => e.offsetParent !== null).length; return { cards: on('#btRows tr.bt-row'), list: on('#rows tr') + on('.pos-btn') + on('#tierTbl'), tabs: on('button[data-prsub]'), player: on('[data-btcard]'), sub: document.getElementById('prNlSub')?.textContent || '' }; });
  ok(`2.0 on, ${width}: the page opens on the cards (${seen.cards}); the older list, its filters, its tier table and the sub-tabs are out of sight`, seen.cards >= 12 && !seen.list && !seen.tabs && /tier and odds from Prospects 2\.0/.test(seen.sub), JSON.stringify(seen));
  await pg.click('#btRows [data-bt]'); await sleep(200); ok(`2.0 on, ${width}: on its own, outside the hub, a card offers no player card`, !(await pg.$('[data-btcard]')));
  if (width === 1280) { PROS = await J(`D.pros.map(p => ({ name: p.n, pos: p.pos, yr: p.yr, hit: p.hit, second: p.second, tier: p.mtier, why: p.why }))`); }
  await ctx.close();
}
if (!TWO) {
  const { ctx, pg, ev, J } = await openPage({ label: 'page 1280' });
  const LS0 = await J('Object.keys(localStorage).sort()');
  PROS = await J(`D.pros.map(p => ({ name: p.n, pos: p.pos, yr: p.yr, hit: p.hit, second: p.second, tier: p.mtier, why: p.why }))`);
  HIST = await J(`Object.fromEntries(Object.entries(PM).map(([k, m]) => [k, m.hist.length]))`);
  const S = await J(`({ auto: D.pros.filter(p => p.auto).map(p => p.n), n: D.pros.length, sub: document.getElementById('prNlSub')?.textContent || '', count: document.getElementById('count').textContent,
    boardRows: Object.entries(PM).reduce((t, [pos, m]) => t + Object.values(m.cur).filter(r => r.st === 'proj' && r.bd).length, 0),
    listed: D.pros.filter(p => p.dcCons != null).length })`);
  ok(`every board-ranked prospect in the model files is on the page (${S.listed} of ${S.boardRows}; added from the board: ${S.auto.join(', ') || 'none'})`, S.listed === S.boardRows);
  ok(`the counts show once the model files load (${S.n})`, S.sub.includes(`${S.n} prospects`) && S.count.endsWith(`of ${S.n} prospects`), `${S.sub} | ${S.count}`);
  const tierTxt = await J(`document.getElementById('tierTbl').textContent`);
  for (const [pos, n] of Object.entries(HIST)) ok(`tier record: ${n} ${pos}s with 3+ seasons shown`, tierTxt.includes(`${n} drafted ${pos}s`));

  // (Dec 14, Gemini's v2.1 review) the rows are read from the table (#rows > tr[data-open]), and every read also checks
  // they are exactly the page's own list (st.shown), so a broken render or a hidden row can't pass on state alone
  let domReads = 0, domBad = 0;
  const shown = async () => { const o = await J(`(() => { const dom = [...document.querySelectorAll('#rows > tr[data-open]')].filter(tr => tr.offsetParent !== null).map(tr => tr.dataset.open);
      return { same: JSON.stringify(dom) === JSON.stringify(st.shown), rows: dom.map(n => { const p = byName(n); return { n, pos: p.pos, tier: p.mtier, type: p.typeLbl, hit: p.hit, dcPick: p.dcPick, tierRank: p.tierRank }; }) }; })()`);
    domReads++; if (!o.same) domBad++; return o.rows; };
  const nShown = async () => (await shown()).length;
  // 4. filters
  const total = await J('D.pros.length');
  for (const pos of ['QB', 'RB', 'WR', 'TE', '']) {
    await pg.click(`.pos-btn[data-pos="${pos}"]`); await sleep(150);
    const rows = await shown(), all = await J(`D.pros.filter(p => !'${pos}' || p.pos === '${pos}').length`);
    ok(`position ${pos || 'All'}: ${rows.length} rows shown of ${all}, all ${pos || 'any'}`, rows.length > 0 && rows.length === Math.min(50, all) && rows.every(r => !pos || r.pos === pos));
  }
  for (const t of ['Blue Chip', 'Cornerstone', 'Contributor', 'Upside', 'Longshot', 'Pending']) {
    await pg.selectOption('#tierf', t); await sleep(150);
    const rows = await shown(), all = await J(`D.pros.filter(p => '${t}' === 'Pending' ? !p.mtier : p.mtier === '${t}').length`);
    ok(`tier ${t}: ${all} prospects, every shown row in it`, all > 0 && rows.length === Math.min(50, all) && rows.every(r => (t === 'Pending' ? !r.tier : r.tier === t)));
  }
  await pg.selectOption('#tierf', '');
  await pg.click('.pos-btn[data-pos="QB"]'); await sleep(150);
  const types = await J(`[...document.querySelectorAll('#typef option')].map(o => o.value).filter(Boolean)`);
  for (const ty of types) { await pg.selectOption('#typef', ty); await sleep(120); const rows = await shown(); ok(`QB type ${ty}: ${rows.length} QBs, all ${ty}`, rows.length > 0 && rows.every(r => r.pos === 'QB' && r.type === ty)); }
  ok(`QB types listed (${types.join(', ')})`, types.length >= 2);
  await pg.selectOption('#typef', '');
  await pg.click('.pos-btn[data-pos="WR"]'); await sleep(120);
  ok('the QB type menu hides on another position', await J(`document.getElementById('typef').hidden`));
  await pg.click('.pos-btn[data-pos=""]'); await sleep(120);
  const apos = PROS.find(p => /['’.]/.test(p.name));
  if (apos) { const q = apos.name.toLowerCase().replace(/['’.]/g, '').split(' ')[0]; await pg.fill('#search', q); await sleep(150); const rows = await shown(); ok(`search "${q}" finds ${apos.name}`, rows.some(r => r.n === apos.name)); }
  else ok('a prospect with an apostrophe or period to search for', false);
  await pg.fill('#search', 'ZZZ'); await sleep(120); ok('search with no match shows none', (await shown()).length === 0);
  await pg.fill('#search', ''); await sleep(120);
  // sorts
  for (const k of ['n', 'pos', 'tierRank', 'hit', 'dcPick']) {
    for (let c = 0; c < 2; c++) {
      await pg.click(`th.sortable[data-k="${k}"]`); await sleep(150);
      await ev('st.more = 99; render()'); await sleep(100);   // the whole sorted list, not just the first page (its first 50 can all tie)
      const o = await J(`({ dir: st.dir, k: st.k })`); o.v = (await shown()).map(r => ({ n: r.n, pos: r.pos, tierRank: r.tierRank, hit: r.hit, dcPick: r.dcPick })[k]);
      await ev('st.more = 1; render()');
      const v = o.v, nn = v.filter(x => x != null), firstNull = v.findIndex(x => x == null);
      const sorted = nn.every((x, i) => i === 0 || (typeof x === 'number' ? (x - nn[i - 1]) * o.dir >= 0 : String(x).localeCompare(String(nn[i - 1])) * o.dir >= 0));
      ok(`sort ${k} ${o.dir > 0 ? 'up' : 'down'}: in order, empty last`, o.k === k && sorted && (firstNull < 0 || v.slice(firstNull).every(x => x == null)) && new Set(v).size > 1);
    }
  }
  await pg.click('th.sortable[data-k="hit"]'); await sleep(120);
  if ((await J('st.dir')) !== -1) { await pg.click('th.sortable[data-k="hit"]'); await sleep(120); }
  // Show more
  ok(`Show more: 50 rows at 1280 (of ${total})`, (await nShown()) === Math.min(50, total));
  await pg.click('#prMore'); await sleep(200);
  ok('Show more adds 50', (await nShown()) === Math.min(100, total));
  await pg.selectOption('#tierf', 'Pending'); await sleep(150);
  const pend = await J(`D.pros.filter(p => !p.mtier).length`);
  ok(`a filter change starts Show more over (Pending: ${pend})`, (await nShown()) === Math.min(50, pend) && pend > 50);
  await pg.selectOption('#tierf', ''); await sleep(120);
  // (Dec 14, Gemini) each of the other controls starts it over too: position, QB type, search, sort
  const more2 = async () => { await ev('st.more = 1; render()'); await pg.click('#prMore'); await sleep(150); return J('st.more'); };
  const resets = {};
  if ((await more2()) === 2) { await pg.click('.pos-btn[data-pos="RB"]'); await sleep(150); resets.position = [await J('st.more'), await nShown()]; await pg.click('.pos-btn[data-pos=""]'); await sleep(120); }
  if ((await more2()) === 2) { const t = await J(`[...document.querySelectorAll('#typef option')].map(o => o.value).filter(Boolean)[0]`); await pg.selectOption('#typef', t); await sleep(150); resets['QB type'] = [await J('st.more'), await nShown()]; await pg.selectOption('#typef', ''); await sleep(120); }
  if ((await more2()) === 2) { await pg.fill('#search', 'a'); await sleep(150); resets.search = [await J('st.more'), await nShown()]; await pg.fill('#search', ''); await sleep(120); }
  if ((await more2()) === 2) { await pg.click('th.sortable[data-k="dcPick"]'); await sleep(150); resets.sort = [await J('st.more'), await nShown()]; await pg.click('th.sortable[data-k="hit"]'); await sleep(120); if ((await J('st.dir')) !== -1) { await pg.click('th.sortable[data-k="hit"]'); await sleep(120); } }
  ok(`position, QB type, search and sort each start Show more over (${JSON.stringify(resets)})`, Object.keys(resets).length === 4 && Object.values(resets).every(([m, n]) => m === 1 && n <= 50));
  ok(`the table shows exactly the page's rows on every read (${domReads} reads)`, domReads >= 30 && domBad === 0, `${domBad} differed`);

  // 5. the pick editor
  const wrs = await J(`D.pros.filter(p => p.pos === 'WR' && p.dcSrc === 'proj' && p.hit != null).sort((a, b) => a.dcPick - b.dcPick).slice(0, 6).map(p => ({ n: p.n, pick: p.dcPick, rank: p.dcRank, hit: p.hit, file: p.r.p14 }))`);
  const [A, B] = [wrs[1], wrs[4]];
  await pg.fill('#search', B.n.toLowerCase()); await sleep(150);
  await pg.click(`[data-edit="${B.n}"]`); await sleep(200);
  ok('the editor opens', await J(`!!document.querySelector('tr[data-editor] [data-pk="num"]')`));
  await pg.fill('tr[data-editor] [data-pk="num"]', String(B.pick + 30)); await sleep(200);
  const E1 = await J(`(() => { const p = byName(${JSON.stringify(B.n)}); const o = pmOdds('WR', p.r, p.dcPick, p.dcRank); return { src: p.dcSrc, calc: p.calc, hit: p.hit, want: o && Math.round(o[0] * 10) / 10, pick: p.dcPick, saved: localStorage.getItem(OV_KEY) }; })()`);
  ok(`an edited pick (#${B.pick} -> #${B.pick + 30}) recalculates with the formula`, E1.src === 'edit' && E1.calc && E1.hit === E1.want && E1.hit !== B.hit, JSON.stringify(E1).slice(0, 160));
  const saved = JSON.parse(E1.saved || '{}');
  ok('the edit is saved as { season, picks }', saved.season === SEASON && saved.picks && Object.values(saved.picks).includes(B.pick + 30), E1.saved);
  await pg.keyboard.press('Escape'); await sleep(200);
  ok('Escape undoes the edit (the file\'s odds are back)', await J(`(() => { const p = byName(${JSON.stringify(B.n)}); return p.dcSrc === 'proj' && p.hit === ${B.hit} && !document.querySelector('tr[data-editor]'); })()`));
  // a WR moved onto another WR's slot ranks right after him
  await pg.click(`[data-edit="${B.n}"]`); await sleep(150);
  await pg.fill('tr[data-editor] [data-pk="num"]', String(A.pick)); await sleep(200);
  await pg.keyboard.press('Enter'); await sleep(200);
  const T = await J(`(() => { const a = byName(${JSON.stringify(A.n)}), b = byName(${JSON.stringify(B.n)});
    return { a: a.dcRank, b: b.dcRank, src: b.dcSrc, cell: document.querySelector('[data-edit="${B.n}"]')?.closest('div')?.className || '' }; })()`);
  ok(`a WR edited onto ${A.n}'s slot (#${A.pick}) ranks just after him (WR${T.a} / WR${T.b}), and ${A.n} keeps his`, T.a === A.rank && T.b === A.rank + 1 && T.src === 'edit', JSON.stringify(T));
  // (Dec 14, Gemini's v2.1 review: ripple) the class rank is the WR model's first input. With no edit every board WR
  // has the file's rank; once a WR is edited every WR takes his place as the class now stands, ranks 1..n with no
  // repeats or gaps, and only the WRs whose rank moved are recalculated
  const RK = await J(`(() => { const cur = OV; OV = {}; recompute(); const base = D.pros.filter(p => p.pos === 'WR' && p.dcPick).map(p => ({ n: p.n, rank: p.dcRank, rk: p.r && p.r.rk, calc: p.calc }));
    const seq = a => { const r = a.map(x => x.rank).sort((x, y) => x - y); return r.every((v, i) => v === i + 1); };
    const snap = () => D.pros.filter(p => p.pos === 'WR' && p.dcPick).map(p => ({ n: p.n, rank: p.dcRank, calc: p.calc, file: p.r && p.r.rk === p.dcRank, why: p.why }));
    const ws = D.pros.filter(p => p.pos === 'WR' && p.dcSrc === 'proj').sort((a, b) => a.dcPick - b.dcPick);
    const out = { base: { seq: seq(base), file: base.every(x => x.rank === x.rk && !x.calc), n: base.length } };
    OV = { [okey(ws[4])]: ws[1].dcPick }; recompute(); let s1 = snap();                       // up: the 5th board WR onto the 2nd's slot
    const r1 = Object.fromEntries(s1.map(x => [x.n, x])), b1 = Object.fromEntries(base.map(x => [x.n, x.rank]));
    out.up = { seq: seq(s1), a: r1[ws[1].n].rank === b1[ws[1].n], b: r1[ws[4].n].rank === b1[ws[1].n] + 1,
      between: [ws[2], ws[3]].every(p => r1[p.n].rank === b1[p.n] + 1 && r1[p.n].calc && r1[p.n].why.startsWith(ws[4].n + "'s edit moved his class rank")),
      still: s1.filter(x => x.n !== ws[4].n && (b1[x.n] < b1[ws[1].n] || b1[x.n] > b1[ws[4].n])).every(x => x.rank === b1[x.n] && !x.calc && x.file) };
    OV = { [okey(ws[4])]: ws[1].dcPick, [okey(ws[5])]: ws[1].dcPick }; recompute(); const s2 = snap(), r3 = Object.fromEntries(s2.map(x => [x.n, x]));   // two edits
    out.two = { seq: seq(s2), note: [ws[2], ws[3]].every(p => r3[p.n].calc && r3[p.n].why.startsWith('Edited WR picks moved his class rank')) };
    OV = { [okey(ws[0])]: ws[3].dcPick }; recompute(); s1 = snap(); const r2 = Object.fromEntries(s1.map(x => [x.n, x]));   // down: the 1st onto the 4th's slot
    out.down = { seq: seq(s1), one: s1.some(x => x.rank === 1), first: r2[ws[0].n].rank === b1[ws[3].n], passed: [ws[1], ws[2], ws[3]].every(p => r2[p.n].rank === b1[p.n] - 1) };
    const pend = D.pros.find(p => p.pos === 'WR' && p.dcSrc === 'out'); OV = pend ? { [okey(pend)]: 10 } : {}; recompute(); s1 = snap();   // a Pending WR given pick 10
    out.pending = { seq: seq(s1), moved: s1.filter(x => x.calc && x.n !== (pend && pend.n)).length, n: s1.length };
    // (Dec 14, Gemini's v4 review) no edit, and one board WR's file row has no class rank: he takes his place in the
    // class list and is recalculated, with no 'moved his class rank' note (nobody edited anything)
    OV = {}; const nr = D.pros.find(p => p.pos === 'WR' && p.dcSrc === 'proj' && p.r && p.r.rk && p.r.bd === p.dcPick), rk0 = nr && nr.r.rk;
    if (nr) { nr.r.rk = null; recompute(); out.norank = { n: nr.n, calc: nr.calc, why: nr.why, rank: nr.dcRank }; nr.r.rk = rk0; } else out.norank = null;
    OV = cur; recompute(); return out; })()`);
  ok(`no edit, a board WR whose file row has no class rank (${RK.norank && RK.norank.n}): recalculated at his place in the class (WR${RK.norank && RK.norank.rank}), and the note doesn't say an edit moved him`,
    RK.norank && RK.norank.calc && RK.norank.rank > 0 && /^Recalculated with the model's formula/.test(RK.norank.why) && !/edit/i.test(RK.norank.why), JSON.stringify(RK.norank));
  ok(`WR ranks with no edit: the file's own, 1..${RK.base.n} with no repeats or gaps`, RK.base.seq && RK.base.file);
  ok('a WR edited up onto another WR\'s slot: he keeps his rank, the editor ranks next, the two WRs passed move down one and are recalculated, the rest keep the file\'s rank and odds', RK.up.seq && RK.up.a && RK.up.b && RK.up.between && RK.up.still, JSON.stringify(RK.up));
  ok('a WR edited down (Gemini\'s case): the WRs he passes move up one, he ranks after them, ranks 1..n with a WR1', RK.down.seq && RK.down.one && RK.down.first && RK.down.passed, JSON.stringify(RK.down));
  ok('a WR moved by one edit is told whose; by two, that edits did; ranks 1..n with two edits', RK.two.seq && RK.two.note, JSON.stringify(RK.two));
  ok(`a Pending WR given pick 10: every WR behind him moves down (${RK.pending.moved} recalculated), ranks 1..n`, RK.pending.seq && RK.pending.moved > 0, JSON.stringify(RK.pending));
  ok('the edited cell is marked (amber, ✎)', /amber/.test(T.cell) && (await J(`document.querySelector('[data-edit="${B.n}"]').textContent`)).includes('✎'));
  // the single-row reset, then Reset all with two edits
  await pg.click(`[data-reset="${B.n}"]`); await sleep(200);
  ok('the single-row reset puts the file\'s odds back', await J(`(() => { const p = byName(${JSON.stringify(B.n)}); return p.dcSrc === 'proj' && p.hit === ${B.hit} && !Object.keys(OV).length; })()`));
  await ev(`putPick(okey(byName(${JSON.stringify(A.n)})), 90); putPick(okey(byName(${JSON.stringify(B.n)})), 91); render()`); await pg.fill('#search', ''); await sleep(200);
  ok('Reset all shows the edit count', (await J(`document.getElementById('resetAll').textContent`)).includes('(2)'));
  await pg.click('#resetAll'); await sleep(200);
  ok('Reset all clears every edit', await J(`!Object.keys(OV).length && document.getElementById('resetAll').hidden && JSON.parse(localStorage.getItem(OV_KEY)).season === ${SEASON}`));
  // 6. kept across a reload
  await ev(`putPick(okey(byName(${JSON.stringify(B.n)})), 77)`);
  await pg.reload(); await css(pg);
  await pg.waitForFunction(() => { try { return window.__ev('PM_SETTLED'); } catch (e) { return false; } }, null, { timeout: 20000 }); await sleep(200);
  ok('an edit is kept across a reload', await J(`(() => { const p = byName(${JSON.stringify(B.n)}); return p.dcSrc === 'edit' && p.dcPick === 77; })()`));
  await ev(`change(() => { OV = {}; })`);
  const LS1 = await J('Object.keys(localStorage).sort()');
  const extra = LS1.filter(k => !LS0.includes(k) && !['dtc_pros_pick_v1', 'dtc_prsub'].includes(k));
  ok('the page writes only its edits and sub-tab to localStorage', !extra.length, extra.join(', '));
  const key = await J(`okey(byName(${JSON.stringify(B.n)}))`);
  await ctx.close();

  // flat object from before Dec 14 (read as the 2027 class) and an object for another class (ignored)
  const nm = B.n;
  const flat = await openPage({ seed: { dtc_pros_pick_v1: JSON.stringify({ [key]: 66 }) }, label: 'flat edits' });
  const F1 = await flat.J(`(() => { const p = byName(${JSON.stringify(nm)}); return { src: p.dcSrc, pick: p.dcPick }; })()`);
  ok(`a flat saved edit (before Dec 14) counts as the 2027 class: ${SEASON === 2027 ? 'kept' : 'ignored'}`, SEASON === 2027 ? F1.src === 'edit' && F1.pick === 66 : F1.src !== 'edit', JSON.stringify(F1));
  await flat.ctx.close();
  const old = await openPage({ seed: { dtc_pros_pick_v1: JSON.stringify({ season: SEASON - 1, picks: { [key]: 66 } }) }, label: 'last year edits' });
  ok(`edits saved for the ${SEASON - 1} class are ignored (injected)`, await old.J(`!Object.keys(OV).length && byName(${JSON.stringify(nm)}).dcSrc === 'proj'`));
  await old.ctx.close();
}

// ================================================================ 7. injected states
if (!TWO) {
  // a draft file for this class: the first 70 board prospects picked in board order, one under the board's nickname
  const rows = [];
  for (const pos of ['WR', 'RB', 'TE', 'QB']) { const d = disk(`data/predraft-${pos.toLowerCase()}.json`), ix = k => d.fields.indexOf(k); d.rows.forEach(r => { if (r[ix('yr')] === SEASON && r[ix('st')] === 'proj' && r[ix('bd')]) rows.push({ n: r[ix('n')], pos, bd: r[ix('bd')] }); }); }
  rows.sort((a, b) => a.bd - b.bd);
  const nick = rows.find(r => r.n === 'Daylan Smothers');
  const pickList = rows.slice(0, 70).filter(r => r !== nick); if (nick) pickList.push(nick);
  pickList.splice(2, 0, { n: 'Made Up Receiver', pos: 'WR', offBoard: true });   // (Dec 14, Gemini) a real draft takes some players no board lists
  const picks = {}; pickList.forEach((r, i) => { picks[`${nnDraft(r === nick ? 'Hollywood Smothers' : r.n)}|${r.pos}`] = { pick: i + 1, rd: Math.ceil((i + 1) / 11) }; });   // (Dec 30) rounds of 11, so the file has all seven: one without a Round 7 pick was saved partway, and nobody in it is "undrafted" yet (check_draft_live.mjs)
  const wrOrder = pickList.map((r, i) => [r, i + 1]).filter(([r]) => r.pos === 'WR'), wantRank = Object.fromEntries(wrOrder.filter(([r]) => !r.offBoard).map(([r], i) => [r.n, wrOrder.findIndex(([x]) => x === r) + 1]));
  const draft = { season: SEASON, updatedAt: 'test', picks };
  const dp = await openPage({ ovr: { '/draft_latest.json': JSON.stringify(draft) }, label: 'draft file' });
  await sleep(800);
  const Dr = await dp.J(`(() => { const ds = D.pros.filter(p => p.dcSrc === 'drafted'), un = D.pros.filter(p => p.dcSrc === 'undrafted');
    const s = D.pros.find(p => p.n === 'Daylan Smothers'), ranks = D.pros.filter(p => p.pos === 'WR' && p.dcRank).map(p => p.dcRank);
    const want = ${JSON.stringify(wantRank)}, rankBad = Object.entries(want).filter(([n, k]) => (D.pros.find(p => p.n === n) || {}).dcRank !== k).map(([n]) => n);
    return { rankBad, ranked: Object.keys(want).length, drafted: ds.length, undrafted: un.length, notDraftedWhy: un.every(p => p.why === 'Not drafted'), smothers: s && { src: s.dcSrc, pick: s.dcPick }, edits: document.querySelectorAll('[data-edit]').length, dup: ranks.length - new Set(ranks).size, wrRanks: ranks.length }; })()`);
  ok(`a draft file for ${SEASON}: ${Dr.drafted} real picks in (and one WR no board lists), ${Dr.undrafted} others "Not drafted"`, Dr.drafted === pickList.length - 1 && Dr.undrafted > 0 && Dr.notDraftedWhy, JSON.stringify(Dr).slice(0, 200));
  ok(`after the draft, each of the ${Dr.ranked} listed WRs ranks by every WR picked before him, the one no board lists included`, Dr.ranked > 5 && !Dr.rankBad.length, Dr.rankBad.slice(0, 4).join(', '));
  ok(`the draft file's nickname "Hollywood Smothers" finds Daylan Smothers (pick ${Dr.smothers && Dr.smothers.pick})`, nick && Dr.smothers && Dr.smothers.src === 'drafted' && Dr.smothers.pick === pickList.length, JSON.stringify(Dr.smothers));
  ok('after the draft: no pick editor, WR ranks from the real picks, none shared', Dr.edits === 0 && Dr.dup === 0 && Dr.wrRanks > 0);
  await dp.ctx.close();
  const lp = await openPage({ ovr: { '/draft_latest.json': JSON.stringify({ ...draft, season: SEASON - 1 }) }, label: 'last year draft' });
  ok(`a draft file for the ${SEASON - 1} class is ignored (injected)`, await lp.J(`DRAFT === null && !D.pros.some(p => p.dcSrc === 'drafted' || p.dcSrc === 'undrafted')`));
  await lp.ctx.close();
  const te = await openPage({ ovr: { '/data/predraft-te.json': 404 }, label: 'TE file 404' });
  const N = await te.J(`({ note: document.getElementById('srcNote').textContent, te: D.pros.filter(p => p.pos === 'TE').every(p => p.why === 'Model file not loaded' && p.hit == null), other: D.pros.filter(p => p.pos === 'WR' && p.hit != null).length, tiers: document.getElementById('tierTbl').textContent })`);
  ok('a 404 TE file: the note names the positions that loaded', /Model files loaded for/.test(N.note) && !/TE/.test(N.note.split('loaded for')[1].split(';')[0]), N.note);
  ok('a 404 TE file: TE rows say so, the other positions still have odds, the tier record leaves TE out', N.te && N.other > 0 && !N.tiers.includes('drafted TEs'));
  await te.ctx.close();
}

// ================================================================ 7b. after the draft, with the builders' own files
// (Dec 14, Gemini's v2.1 review) tests/site/fixtures/postdraft/ holds what wr_model.py, rbte_model.py, qb_model.py and
// b2s_proj.py wrote for a made-up draft (make_postdraft.py): drafted rows only, no board ranks, the draft's spelling
if (!TWO) {
  const FX = path.join(ROOT, 'tests/site/fixtures/postdraft'), fx = f => fs.readFileSync(path.join(FX, f), 'utf8'), fxDraft = JSON.parse(fx('draft_latest.json'));
  ok(`the post-draft fixture is for this class (${fxDraft.season}; when the class changes, rebuild it with tests/site/fixtures/make_postdraft.py)`, fxDraft.season === SEASON);
  for (const v of Object.values(fxDraft.picks)) v.rd = Math.ceil(v.pick / 10);   // (Dec 30) the made-up draft ends at pick 64: spread over all seven rounds, so the file reads as a finished one
  const ovr = { '/draft_latest.json': JSON.stringify(fxDraft) };
  for (const k of ['wr', 'rb', 'te', 'qb', 'b2s']) ovr[`/data/predraft-${k}.json`] = fx(`predraft-${k}.json`);
  // the board-added players, from the repo's own board files and hand list (the page's two sources)
  const hand = new Set(JSON.parse(fs.readFileSync(path.join(ROOT, 'prospects.html'), 'utf8').match(/const D = (\{.*?\});\n/s)[1]).pros.map(p => `${nnDraft(p.n)}|${p.pos}`));
  const boardAdded = [];
  for (const pos of ['wr', 'rb', 'te', 'qb']) { const b = disk(`data/${pos}-board.json`); (b[pos] || b.players || []).forEach(x => { if (!hand.has(`${nnDraft(x.name)}|${pos.toUpperCase()}`)) boardAdded.push(x.name); }); }
  const pd = await openPage({ ovr, label: 'after the draft' });
  const A = await pd.J(`(() => { const drafted = D.pros.filter(p => p.dcSrc === 'drafted'), und = D.pros.filter(p => p.dcSrc === 'undrafted'), ranks = D.pros.filter(p => p.pos === 'WR' && p.dcRank).map(p => p.dcRank);
    const nickKey = ${JSON.stringify(Object.keys(fxDraft.picks))}.find(k => PROS_ALIAS[k.split('|')[0]]), nick = nickKey && D.pros.find(p => nn(p.n) === PROS_ALIAS[nickKey.split('|')[0]] && p.pos === nickKey.split('|')[1]);
    return { added: ${JSON.stringify(boardAdded)}.map(n => { const p = D.pros.find(x => x.n === n); return p ? { n, src: p.dcSrc, hit: p.hit, why: p.why } : { n, missing: true }; }),
      drafted: drafted.length, draftedNoOdds: drafted.filter(p => p.hit == null).map(p => p.n), picks: Object.keys(DRAFT ? DRAFT.picks : {}).length,
      offList: Object.keys(DRAFT ? DRAFT.picks : {}).filter(k => !D.pros.some(p => ck(p.n) + '|' + p.pos === k)),
      words: { opt: tierSel.querySelector('option[value="Pending"]').textContent, pill: und.length ? C.tier(und[0]) : '', foot: document.getElementById('tierTbl').textContent },
      und: und.length, undWhy: [...new Set(und.map(p => p.why))], dup: ranks.length - new Set(ranks).size,
      nick: nickKey ? { key: nickKey, n: nick && nick.n, src: nick && nick.dcSrc, hit: nick && nick.hit, why: nick && nick.why } : null }; })()`);
  ok(`after the draft: the board-added players are still on the page (${A.added.map(x => `${x.n}: ${x.missing ? 'MISSING' : x.src}`).join(', ')})`, A.added.length > 0 && A.added.every(x => !x.missing));
  ok(`after the draft: every made-up pick of a listed prospect lands with the model file's odds (${A.drafted} of ${A.picks}; not listed: ${A.offList.join(', ')})`, A.picks > 40 && A.drafted === A.picks - A.offList.length && A.offList.length === 1 && !A.draftedNoOdds.length, A.draftedNoOdds.slice(0, 5).join(', '));
  ok(`after the draft: the pick under a board nickname (${A.nick && A.nick.key}) lands on ${A.nick && A.nick.n} with the model file's odds (${A.nick && A.nick.hit}%)`, A.nick && A.nick.src === 'drafted' && A.nick.hit != null && /model file/.test(A.nick.why), JSON.stringify(A.nick));
  ok(`after the draft: the ${A.und} undrafted prospects say "Not drafted"`, A.und > 0 && A.undWhy.length === 1 && A.undWhy[0] === 'Not drafted', A.undWhy.join(' | '));
  ok('after the draft: no two WRs share a class rank', A.dup === 0);
  ok(`after the draft the undrafted are "Undrafted" in the tier column and the filter, and the tier record says they went undrafted`, A.words.opt === 'Undrafted' && /Undrafted/.test(A.words.pill) && !/Pending/.test(A.words.pill) && /went undrafted/.test(A.words.foot) && !/waiting for a big-board rank/.test(A.words.foot), JSON.stringify({ opt: A.words.opt, pill: A.words.pill.replace(/<[^>]+>/g, '').slice(0, 40) }));
  const fxWR = Object.entries(fxDraft.picks).filter(([k]) => k.endsWith('|WR')).sort((a, b) => a[1].pick - b[1].pick).map(([k]) => k.split('|')[0]);
  const fxRank = await pd.J(`(() => { const order = ${JSON.stringify(fxWR)}.map(k => PROS_ALIAS[k] || k); return D.pros.filter(p => p.pos === 'WR' && p.dcSrc === 'drafted').map(p => ({ n: p.n, got: p.dcRank, want: order.indexOf(ck(p.n)) + 1 })); })()`);
  const offBoard = fxWR.filter(n => !fxRank.some(x => nnDraft(x.n) === n)).length;
  ok(`after the draft: the listed WRs rank by every WR picked (${offBoard} the list doesn't carry)`, offBoard > 0 && fxRank.length > 5 && fxRank.every(x => x.got === x.want), JSON.stringify(fxRank.filter(x => x.got !== x.want).slice(0, 3)));
  await pd.ctx.close();
  // before the draft, a board file that doesn't load: the page falls back to the model files for that position
  const wrHand = new Set([...hand].filter(k => k.endsWith('|WR'))), wrModel = disk('data/predraft-wr.json'), ix = k => wrModel.fields.indexOf(k);
  const viaModel = wrModel.rows.filter(r => r[ix('yr')] === SEASON && r[ix('st')] === 'proj' && r[ix('bd')] != null && !wrHand.has(`${nnDraft(r[ix('n')])}|WR`)).map(r => r[ix('n')]);
  const bf = await openPage({ ovr: { '/data/wr-board.json': 404 }, label: 'WR board file 404' });
  const got = await bf.J(`D.pros.filter(p => p.auto && p.pos === 'WR').map(p => p.n)`);
  ok(`a WR board file that doesn't load: the WRs added from the model file instead (${got.join(', ') || 'none'})`, JSON.stringify(got.sort()) === JSON.stringify(viaModel.sort()) && viaModel.length > 0, `model rule: ${viaModel.join(', ')}`);
  await bf.ctx.close();
}

// ================================================================ 9. phones
if (!TWO) {
  const { ctx, pg, ev, J } = await openPage({ width: 390, label: 'page 390' });
  const P1 = await J(`({ shown: st.shown.length, sw: document.documentElement.scrollWidth, disp: getComputedStyle(document.querySelector('#rows > tr')).display })`);
  ok(`phones: 25 cards a page, nothing scrolls sideways (${P1.sw}px)`, P1.shown === 25 && P1.sw <= 390 && P1.disp !== 'table-row', JSON.stringify(P1));
  const w = await J(`D.pros.find(p => p.pos === 'WR' && p.dcSrc === 'proj').n`);
  // (Dec 14) his card must be on the page: at pick 120 he can sort past the first 25 cards (it did after the Dec 14 regrade)
  await ev(`putPick(okey(byName(${JSON.stringify(w)})), 120); st.more = 99; render()`); await sleep(200);
  const bx = await pg.locator(`[data-reset="${w}"]`).first().boundingBox({ timeout: 5000 }).catch(() => null);
  ok(`phones: the single-row reset is a 44 px target (${bx ? `${Math.round(bx.width)}x${Math.round(bx.height)}` : 'missing'})`, bx && bx.width >= 44 && bx.height >= 44);
  await ev(`change(() => { OV = {}; }); st.more = 1; render()`);
  await pg.click('#prNlTabs [data-prsub="tiers"]'); await sleep(250);
  const before = await J(`document.getElementById('tierTbl').innerHTML`), btns = await J(`[...document.querySelectorAll('#tierTbl [data-prmark]')].map(b => b.dataset.prmark)`);
  const other = await J(`([...document.querySelectorAll('#tierTbl [data-prmark]')].find(b => !b.className.includes('bg-blue-600')) || {}).dataset?.prmark || null`);   // (Dec 14, Gemini) not the one already on
  if (other) await pg.click(`#tierTbl [data-prmark="${other}"]`); await sleep(200);
  ok(`phones: the tier record's mark buttons switch the table (${btns.length} buttons)`, btns.length >= 2 && (await J(`document.getElementById('tierTbl').innerHTML`)) !== before);
  ok('phones: the tier record does not scroll the page sideways', (await J('document.documentElement.scrollWidth')) <= 390);
  await pg.click('#prNlTabs [data-prsub="board"]'); await ev(`localStorage.removeItem('dtc_prsub')`);
  await ctx.close();
}

// ================================================================ 10. the hub
{
  OVR = {};
  const { L, body: SL } = buildLeague(ROOT);
  const SAVED = [{ id: L, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }];
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }), pg = await ctx.newPage();
  pg.on('pageerror', e => errs.push(`hub: ${String(e.message || e).slice(0, 200)}`));
  await pg.addInitScript(([lg, saved]) => { try { if (!sessionStorage.getItem('__seeded')) { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', saved); sessionStorage.setItem('__seeded', '1'); } } catch (e) { /* */ } }, [L, JSON.stringify(SAVED)]);
  await pg.route(/^https?:\/\/(?!localhost)/, rt => {
    const u = new URL(rt.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? rt.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : rt.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return rt.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    if (/api\.fantasycalc\.com|api\.sleeper\.com/.test(u.host)) return rt.fulfill({ status: 500, body: 'x' });
    return rt.fulfill({ body: '' });
  });
  await pg.goto(`http://localhost:${PORT}/index.html`); await css(pg);
  const ev = s => pg.evaluate(x => window.__ev(x), s), J = async s => JSON.parse(await ev(`JSON.stringify(${s})`));
  { const t0 = Date.now(); while (Date.now() - t0 < 60000) { try { if (await ev('Object.keys(MODEL).length === 4 && P.length > 100')) break; } catch (e) { /* */ } await sleep(400); } }
  // the hub's tier counts against the page's (the same rule written twice)
  const HH = await J(`Object.fromEntries(Object.entries(MODEL).map(([k, m]) => [k, m.rows.filter(r => r.st === 'oof' && r.rated && r.tier).length]))`);
  for (const pos of Object.keys(HIST)) ok(`tier record ${pos}: the page counts ${HIST[pos]}, the hub ${HH[pos]}`, HIST[pos] === HH[pos]);
  const MP = await J(`Object.fromEntries(Object.entries(MODEL).map(([k, m]) => [k, { pend: m.rows.filter(r => r.yr === ${SEASON} && !r.tier).length, inBy: m.rows.filter(r => r.yr === ${SEASON} && !r.tier && Object.values(m.by).includes(r)).length }]))`);
  const pendN = Object.values(MP).reduce((t, x) => t + x.pend, 0);
  ok(`the hub keeps the ${pendN} Pending prospects in its model rows, none in the tier-badge index`, pendN > 0 && Object.values(MP).every(x => x.inBy === 0), JSON.stringify(MP));
  // every prospect on the page opens a card
  await ev(`window.__open = d => { const r = openModelCard(d); const out = { r, open: pmIsOpen(), name: document.getElementById('pmnName')?.textContent || '', body: document.getElementById('pmnOverview')?.textContent || '', kind: st.pm && st.pm.mp && st.pm.mp.kind, yr: st.pm && st.pm.mp && st.pm.mp.mrow && st.pm.mp.mrow.r.yr }; closePm(); return out; }`);
  let bad = [], badTxt = [], pendOk = 0;
  for (const d of PROS) {
    const o = await J(`window.__open(${JSON.stringify(d)})`);
    if (!o.r || !o.open || o.name !== d.name) bad.push(d.name);
    else if (/undefined|null|NaN/.test(o.body)) badTxt.push(d.name);
    else if (d.hit == null && /Pending/.test(o.body)) pendOk++;
  }
  // (Dec 14, Gemini's v2.1 review) a request with no class (Report, Trade Log, rookie trackers) for an older player whose
  // name a prospect shares: injected, a Pending and a tiered prospect row under a past WR's name
  const NY = await J(`(() => { const M = MODEL.WR, cur = Y2IDX.season || (MODEL_LCS + 1), old = M.rows.find(r => r.yr <= cur - 3 && r.tier);
    const res = { name: old.n, yr: old.yr };
    M.rows.push(Object.assign({}, old, { yr: cur + 1, tier: null, st: 'proj', odds: null })); res.pend = window.__open({ name: old.n, pos: 'WR' }); res.pendYr = window.__open({ name: old.n, pos: 'WR', yr: cur + 1 }); M.rows.pop();
    M.rows.push(Object.assign({}, old, { yr: cur + 1, tier: 'Longshot', st: 'proj' })); res.tier = window.__open({ name: old.n, pos: 'WR' }); M.rows.pop();
    res.noRow = window.__open({ name: old.n, pos: 'WR', yr: cur + 1 });   // a prospect request, and no row of his class: no card (not the old player)
    const R = MODEL.RB, base = R.rows.find(r => r.yr <= cur - 3 && r.tier), nick = Object.keys(BOARD_ALIAS)[0], real = BOARD_ALIAS[nick];
    const pretty = s => s.split(' ').map(w => w[0].toUpperCase() + w.slice(1)).join(' ');
    R.rows.push(Object.assign({}, base, { n: pretty(real), yr: base.yr }), Object.assign({}, base, { n: pretty(nick), yr: base.yr + 1 }));
    res.exact = window.__open({ name: pretty(real), pos: 'RB' }); res.exactWant = pretty(real); res.exactYr = base.yr; R.rows.splice(-2, 2);
    return res; })()`);
  ok(`no class sent: ${NY.name}'s card is the ${NY.yr} player, not a same-name prospect (Pending or tiered); with the class sent, the prospect's`,
    NY.pend.kind === 'hist' && NY.pend.yr === NY.yr && NY.tier.kind === 'hist' && NY.tier.yr === NY.yr && NY.pendYr.kind === 'prospect', JSON.stringify([NY.pend.kind, NY.pend.yr, NY.tier.kind, NY.pendYr.kind]));
  ok('a prospect request with no row of his class opens no card (not an older player with his name)', NY.noRow.r === false && !NY.noRow.open, JSON.stringify(NY.noRow).slice(0, 120));
  ok(`an exact-name row comes before a newer one found by the board nickname (${NY.exactWant})`, NY.exact.r && NY.exact.name === NY.exactWant && NY.exact.yr === NY.exactYr, JSON.stringify([NY.exact.name, NY.exact.yr]));
  ok(`every prospect on the page opens a player card (${PROS.length - bad.length} of ${PROS.length})`, !bad.length, bad.slice(0, 5).join(', '));
  ok('no card shows undefined / null / NaN', !badTxt.length, badTxt.slice(0, 5).join(', '));
  ok(`Pending prospects' cards say why there are no odds (${pendOk} of ${PROS.filter(p => p.hit == null).length})`, pendOk === PROS.filter(p => p.hit == null && /Pending/.test(p.why)).length && pendOk > 0);
  // the nickname list, and which board rows and listed prospects it joins, from sync_boards.py itself (its ALIAS and its
  // name key; Dec 14, Gemini: not a regex over its text)
  const PY = `import sys, json
sys.path.insert(0, sys.argv[1]); import sync_boards as s
b = json.load(open(sys.argv[2]))["players"]; P = json.loads(sys.argv[3]); rows = []
for nick, ours in s.ALIAS.items():
    br = next((x for x in b if s.norm(x["n"]) == nick), None); pr = next((p for p in P if s.norm(p[0]) == ours), None)
    if br and pr: rows.append([br, pr])
print(json.dumps({"alias": s.ALIAS, "rows": rows}))`;
  const pyOut = JSON.parse(execFileSync('python3', ['-I', '-c', PY, path.join(ROOT, 'scripts/predraft'), path.join(ROOT, 'data/board-consensus.json'), JSON.stringify(PROS.map(p => [p.name, p.pos]))]).toString());
  const pyA = pyOut.alias;
  // the card's board line finds the board's nickname: every ALIAS entry the board lists (fails if none does)
  await ev(`pmnBoard({ name: 'x', pos: 'RB' })`); await sleep(1500);
  const brdOk = [];
  for (const [b, [name, pos]] of pyOut.rows) { const got = await J(`pmnBoard(${JSON.stringify({ name, pos })})`); brdOk.push(!!got && got.rank === b.rank && got.school === b.school); }
  ok(`the card's board line finds the board's nickname for ${pyOut.rows.map(([b, [n]]) => `${n} ("${b.n}")`).join(', ') || 'no one'}`, pyOut.rows.length > 0 && brdOk.every(Boolean), JSON.stringify(brdOk));
  const hubA = await J('BOARD_ALIAS'), same = (a, b) => a && b && Object.keys(a).length === Object.keys(b).length && Object.entries(a).every(([k, v]) => b[k] === v);
  ok(`the hub's board nicknames match sync_boards.py ALIAS (${pyA ? Object.keys(pyA).length : 0})`, pyA && Object.keys(pyA).length > 0 && same(pyA, hubA), JSON.stringify(hubA));
  // the page's list (read from the page, which isn't loaded in this tab yet)
  await ev(`switchTab('pros')`); await sleep(2500);
  const fr = pg.frames().find(f => f.url().includes('prospects.html'));
  if (!fr) ok('the hub embeds the Prospects page', false);
  else {
    { const t0 = Date.now(); while (Date.now() - t0 < 20000) { try { if (await fr.evaluate(() => window.__ev('PM_SETTLED'))) break; } catch (e) { /* */ } await sleep(300); } }
    const pageA = await fr.evaluate(() => JSON.stringify(window.__ev('PROS_ALIAS')));
    ok('the page\'s nicknames match sync_boards.py ALIAS', same(pyA, JSON.parse(pageA)), pageA);
    // a real click: a Pending prospect's row, then its Player card button
    if (TWO) {      // the first two cards of each position: the arrow, then the button
      await fr.waitForSelector('#btRows tr.bt-row', { state: 'attached' });
      for (const pos of ['QB', 'RB', 'WR', 'TE']) { await fr.evaluate(p => document.querySelector(`[data-btp="${p}"]`).click(), pos); await sleep(300);
        for (const i of [0, 1]) { const want = await fr.evaluate(k => { const tr = document.querySelectorAll('#btRows tr.bt-row')[k]; tr.querySelector('[data-bt]').click(); return { id: tr.dataset.id, name: tr.querySelector('.bt-name b').textContent }; }, i); await sleep(150);
          await fr.evaluate(id => document.querySelector(`[data-btcard="${id}"]`).click(), want.id); await sleep(500); const c = await J(`({ open: pmIsOpen(), name: document.getElementById('pmnName')?.textContent || '', body: document.getElementById('pmnOverview')?.textContent || '' })`), odds = await fr.evaluate(id => { const r = window.__ev('BT').v.list.find(x => window.__ev('btId')(x) === id); return [Math.floor(r.h), r.tier]; }, want.id);
          ok(`2.0 on: ${want.name}'s (${pos}) Player card opens his card, with the odds and the tier of the page (${odds.join('%, ')})`, c.open && c.name === want.name && c.body.includes(`${odds[0]}%`) && c.body.includes(odds[1]), JSON.stringify([c.name, c.body.slice(0, 300)])); if (c.open) await ev('closePm()'); } }
    } else {
    const pn = PROS.find(p => p.hit == null && p.pos === 'RB');
    await fr.evaluate(n => window.__ev(`st.q = nn(${JSON.stringify(n)}); st.open.add(${JSON.stringify(n)}); render()`), pn.name); await sleep(300);
    const btn = fr.locator(`[data-pcard="${pn.name}"]`);
    // the button's own click (the page's click handler, its postMessage and the hub's handler); the hub's lazy frame is
    // sized by the page's height message, so a pointer click can land on the row beneath it in a headless run
    if (await btn.count()) { await btn.first().evaluate(b => b.click()); await sleep(800); }
    const card = await J(`({ open: pmIsOpen(), name: document.getElementById('pmnName')?.textContent || '' })`);
    ok(`a real click on "Player card" for ${pn.name} (Pending) opens his card`, card.open && card.name === pn.name, JSON.stringify(card));
    if (card.open) await ev('closePm()');
    await fr.evaluate(() => window.__ev(`st.q = ''; st.open.clear(); render()`));
    // (Dec 14, Gemini's v3 review) a prospect with no model row (after the draft: every undrafted one) gets no button
    const gate = await fr.evaluate(n => JSON.parse(window.__ev(`JSON.stringify((() => { const p = byName(${JSON.stringify(n)}), k = ck(p.n), row = PM[p.pos].cur[k];
      st.q = nn(p.n); st.open.add(p.n); render(); const withRow = !!document.querySelector('[data-pcard]');
      delete PM[p.pos].cur[k]; render(); const without = !!document.querySelector('[data-pcard]');
      PM[p.pos].cur[k] = row; st.q = ''; st.open.clear(); render(); return { withRow, without }; })())`)), pn.name);
    ok('no Player card button for a prospect the model files don\'t carry (the same prospect has one with his row)', gate.withRow && !gate.without, JSON.stringify(gate));
    }
  }
  await ctx.close();
}

// ================================================================ 11. the Model odds bar
if (!TWO) for (const width of [1280, 390]) {
  const { ctx, ev, J } = await openPage({ width, label: `odds bar ${width}` });
  await ev(`(st.more = 99, render(), true)`); await sleep(500);
  const r = await J(`(() => { const out = { n: 0, bad: [], pos: {}, wide: 0, colors: {} };
    document.querySelectorAll('#rows > tr[data-open]').forEach(tr => { const p = byName(tr.dataset.open), P = p && PM[p.pos]; if (!p || p.hit == null || !P) return;
      const bar = tr.querySelector('[data-c="odds"] .pr-esb'); if (!bar) { out.bad.push(p.n + ': no bar'); return; }
      const seg = [...bar.children].map(i => ({ w: parseFloat(i.style.width), c: i.className, t: i.textContent }));
      const te = P.second > P.head, two = p.second != null, F = Math.floor;
      const want = !two ? [['pr-e', F(p.hit)], ['pr-b', 100 - F(p.hit)]] : te ? [['pr-e2', F(p.second)], ['pr-e', F(p.hit) - F(p.second)], ['pr-b', 100 - F(p.hit)]]
        : [['pr-e', F(p.hit)], ['pr-s', F(p.second) - F(p.hit)], ['pr-b', 100 - F(p.second)]];
      const got = seg.map(x => [x.c, x.w]), wantShown = want.filter(([, v]) => v > 0);
      const sum = seg.reduce((t, x) => t + x.w, 0), hitShown = te ? null : seg.find(x => x.c === 'pr-e');
      if (JSON.stringify(got) !== JSON.stringify(wantShown) || Math.abs(sum - 100) > 1e-9 || seg.some(x => x.w >= 9 ? x.t !== x.w + '%' : x.t !== '') || (hitShown && hitShown.w >= 9 && hitShown.t !== F(p.hit) + '%'))
        out.bad.push(p.n + ' ' + JSON.stringify({ got, want: wantShown, sum }));
      out.n++; out.pos[p.pos] = (out.pos[p.pos] || 0) + 1;
      const cell = tr.getBoundingClientRect(), b = bar.getBoundingClientRect(); if (b.right > cell.right + 0.5 || b.left < cell.left - 0.5) out.wide++;
    });
    out.want = D.pros.filter(p => p.hit != null && PM[p.pos]).length; out.sw = document.documentElement.scrollWidth; out.vw = window.innerWidth; return out; })()`);
  ok(`odds bar (${width}): every row with odds (${r.n}: ${Object.entries(r.pos).map(([k, v]) => `${k} ${v}`).join(', ')}) shows its own odds at the two marks, rounded down, adding to 100`,
    r.n === r.want && r.n > 40 && ['WR', 'RB', 'TE', 'QB'].every(k => r.pos[k] > 0) && !r.bad.length, `${r.n} of ${r.want} rows; ` + r.bad.slice(0, 3).join(' | '));
  if (width === 390) ok('odds bar (390): every bar stays inside its card, nothing scrolls sideways', r.wide === 0 && r.sw <= r.vw, JSON.stringify({ wide: r.wide, sw: r.sw, vw: r.vw }));
  await ctx.close();
}

// ================================================================ 12. past classes and the new columns (Dec 20)
if (!TWO) {
  const FILES = { WR: 'wr', RB: 'rb', TE: 'te', QB: 'qb' }, HK = { WR: ['p14', 'p12'] }, OUTF = { TE: ['safe', 'up'] };
  const FROWS = {}; for (const [pos, f] of Object.entries(FILES)) { const d = disk(`data/predraft-${f}.json`); FROWS[pos] = d.rows.map(a => Object.fromEntries(d.fields.map((k, i) => [k, a[i]]))); }
  const b2d = disk('data/predraft-b2s.json').pos, yrs = [...new Set(Object.values(FROWS).flatMap(rs => rs.filter(r => r.yr < SEASON && r.st !== 'proj').map(r => r.yr)))].sort((a, b) => b - a);
  for (const width of [1280, 390]) {
    const { ctx, pg, ev, J } = await openPage({ width, label: `past classes ${width}` });
    if (width === 390) await ev(`(document.documentElement.classList.add('nl'), render(), true)`);
    const opts = await J(`[...document.querySelectorAll('#clsf option')].map(o => o.value)`);
    if (width === 1280) ok(`class menu: the board class, every class in the files (${yrs.length}: ${yrs[yrs.length - 1]}-${yrs[0]}) and all`, JSON.stringify(opts) === JSON.stringify(['', ...yrs.map(String), 'all']), JSON.stringify(opts));
    const look = `(() => [...document.querySelectorAll('#rows > tr[data-past]')].map(tr => { const [n, yr] = tr.dataset.open.split('|'); const bar = tr.querySelector('[data-c="post"] .pr-esb');
      return { n, yr: +yr, pos: tr.querySelector('[data-c="pos"]').textContent.trim(), tier: tr.querySelector('[data-c="tier"]').textContent.trim(), seg: bar ? [...bar.children].map(i => parseFloat(i.style.width)) : null,
        pre: tr.querySelector('[data-c="odds"]').textContent.trim(), b2: tr.querySelector('[data-c="b2"]').textContent.trim(), pick: tr.querySelector('[data-c="pick"]').textContent.trim(), res: tr.querySelector('[data-c="res"]').textContent.trim(),
        out: tr.getBoundingClientRect().right > document.documentElement.clientWidth + 0.5 }; }))()`;
    const pick = async v => { await pg.selectOption('#clsf', v); await sleep(200); await ev('(st.more = 99, render(), true)'); await sleep(250); };
    for (const y of width === 1280 ? [yrs[0], 2024, 2019, yrs[yrs.length - 1]] : [2019]) {
      await pick(String(y)); const rows = await J(look), bad = [];
      const want = Object.entries(FROWS).flatMap(([pos, rs]) => rs.filter(r => r.yr === y && r.st !== 'proj').map(r => ({ pos, r })));
      for (const { pos, r } of want) {
        const g = rows.find(x => x.n === r.n && x.pos === pos); if (!g) { bad.push(`${r.n}: missing`); continue; }
        const [hk, sk] = HK[pos] || ['ph', 'p2'], te = pos === 'TE', F = Math.floor, h = r[hk], s2 = r[sk];
        const seg = h == null ? null : s2 == null ? [F(h), 100 - F(h)] : te ? [F(s2), F(h) - F(s2), 100 - F(h)] : [F(h), F(s2) - F(h), 100 - F(s2)];
        if (JSON.stringify(g.seg) !== JSON.stringify(seg && seg.filter(v => v > 0))) bad.push(`${r.n}: bar ${JSON.stringify(g.seg)} vs ${JSON.stringify(seg)}`);
        if (g.tier !== (r.tier || 'No tier')) bad.push(`${r.n}: tier ${g.tier}`);
        const fb = (b2d[pos].rows || []).find(x => x[0] === r.n && x[1] === r.yr); if (g.b2 !== (fb ? `${fb[2].toFixed(1)} PPG` : '—')) bad.push(`${r.n}: b2 ${g.b2} vs ${fb && fb[2]}`);
        if (!(r.pk ? g.pick.startsWith(`#${r.pk}`) : g.pick === 'Undrafted')) bad.push(`${r.n}: pick ${g.pick}`);
        if (!/^Not saved/.test(g.pre)) bad.push(`${r.n}: pre ${g.pre}`);
        const [hf, sf] = OUTF[pos] || ['up', 'safe'], fin = r.yr <= SEASON - 4 || (pos === 'QB' && r.up != null);   // lcs = SEASON - 2 before the draft
        const mk = disk(`data/predraft-${FILES[pos]}.json`).marks || [10, 12, 14, 16, 18, 20], hd = disk(`data/predraft-${FILES[pos]}.json`).head || 14, sd = disk(`data/predraft-${FILES[pos]}.json`).second || 12;
        const sc = r.sc6 || [], hiM = Math.max(hd, sd), loM = Math.min(hd, sd), so = (sc[mk.indexOf(hiM)] || 0) >= 1 ? 2 : (sc[mk.indexOf(loM)] || 0) >= 1 ? 1 : 0;   // seasons so far, as the tier records count them
        const lvl = fin ? (r[hf] === 1 ? (te && r[sf] === 1 ? 3 : 2) : (!te && r[sf] === 1 ? 1 : 0)) : (te ? (so ? so + 1 : 0) : so);
        const word = !fin ? (lvl ? 'so far' : 'In progress') : lvl >= 2 ? (lvl === 3 ? 'Elite' : 'Hit') : lvl === 1 ? 'Starter' : 'Bust';
        if (!g.res.includes(word) || (fin && r.b2s != null && !g.res.includes(r.b2s.toFixed(1)))) bad.push(`${r.n}: result "${g.res}" want ${word} ${r.b2s}`);
        if (g.out) bad.push(`${r.n}: off screen`);
      }
      ok(`class ${y} (${width}): its ${want.length} drafted rows, each with the file's odds at his pick, tier, best-two, pick and result`, rows.length === want.length && want.length > 20 && !bad.length, `${rows.length} rows; ` + bad.slice(0, 4).join(' | '));
    }
    if (width === 1280) {
      // (Gemini, Dec 20) an early QB hit reads from his seasons so far; an unfinished Starter chip is amber like a finished one
      await pick('2024');
      const early = await J(`(() => { const t = n => { const tr = document.querySelector('#rows > tr[data-open="' + CSS.escape(n) + '|2024"]'); const c = tr && tr.querySelector('[data-c="res"] span'); return c ? { t: c.textContent, amber: /amber/.test(c.className), green: /emerald/.test(c.className) } : null; };
        return { daniels: t('Jayden Daniels'), odunze: t('Rome Odunze'), legend: !document.getElementById('resNote').hidden, tierOpt: document.querySelector('#tierf option[value="Pending"]').textContent }; })()`);
      ok('2024: Jayden Daniels reads "Hit (20+) so far" (seasons so far); Rome Odunze\'s "Starter (12+) so far" chip is amber; the Result legend shows; the empty-tier option reads No tier',
        early.daniels && early.daniels.t === 'Hit (20+) so far' && early.daniels.green && early.odunze && /^Starter \(12\+\) so far$/.test(early.odunze.t) && early.odunze.amber && !early.odunze.green && early.legend && early.tierOpt === 'No tier', JSON.stringify(early));
      // filters and sorts inside a past class
      await pick('2019');
      const pos = await J(`(st.pos = 'WR', render(), [...new Set([...document.querySelectorAll('#rows > tr[data-past] [data-c="pos"]')].map(t => t.textContent.trim()))])`);
      const tier = await J(`(st.pos = '', st.tier = 'Blue Chip', render(), [...new Set([...document.querySelectorAll('#rows > tr[data-past] [data-c="tier"]')].map(t => t.textContent.trim()))])`);
      await ev(`(st.tier = '', render(), true)`); await pg.fill('#search', 'hockenson'); await sleep(150);
      const srch = await J(`[...document.querySelectorAll('#rows > tr[data-past]')].map(tr => tr.dataset.open)`); await pg.fill('#search', ''); await sleep(150);
      ok('past class: position, tier and search filters', JSON.stringify(pos) === '["WR"]' && JSON.stringify(tier) === '["Blue Chip"]' && JSON.stringify(srch) === '["T.J. Hockenson|2019"]', JSON.stringify({ pos, tier, srch }));
      for (const k of ['n', 'pos', 'tierRank', 'hit', 'b2', 'dcPick', 'res']) {
        await pg.click(`th.sortable[data-k="${k}"]`); await sleep(150);
        const o = await J(`(() => { const L = pastList().filter(p => !st.q); const order = [...document.querySelectorAll('#rows > tr[data-past]')].map(tr => tr.dataset.open);
          const by = Object.fromEntries(L.map(p => [p.n + '|' + p.yr, p])), kk = st.k === 'hit' ? 'post' : st.k; return { dir: st.dir, v: order.map(x => by[x][kk]) }; })()`);
        const nn = o.v.filter(x => x != null), fn = o.v.findIndex(x => x == null);
        const sorted = nn.every((x, i) => i === 0 || (typeof x === 'number' ? (x - nn[i - 1]) * o.dir >= 0 : String(x).localeCompare(String(nn[i - 1])) * o.dir >= 0));
        ok(`past class sort ${k}: in order, empty last`, sorted && (fn < 0 || o.v.slice(fn).every(x => x == null)) && new Set(o.v).size > 1, JSON.stringify(o.v.slice(0, 6)));
      }
      await ev(`(st.k = 'hit', st.dir = -1, true)`);
      // all classes
      await pick('all'); const nAll = await J(`document.querySelectorAll('#rows > tr[data-past]').length`);
      const wantAll = Object.values(FROWS).reduce((t, rs) => t + rs.filter(r => r.yr < SEASON && r.st !== 'proj').length, 0);
      ok(`all drafted classes: ${wantAll} rows`, nAll === wantAll, `${nAll}`);
      // injected: a row with no tier and no best-two number
      const inj = await J(`(() => { const r = PM.WR.rows.find(r => r.yr === 2019 && r.st !== 'proj'); r.tier = null; delete B2ROWS.WR[ck(r.n) + '|2019']; PAST = null; st.cls = '2019'; render();
        const tr = document.querySelector('#rows > tr[data-open="' + CSS.escape(r.n) + '|2019"]'); return { tier: tr.querySelector('[data-c="tier"]').textContent.trim(), b2: tr.querySelector('[data-c="b2"]').textContent.trim() }; })()`);
      ok('injected: a past row with no tier and no best-two number shows "No tier" and "—"', inj.tier === 'No tier' && inj.b2 === '—', JSON.stringify(inj));
      // (Gemini, Dec 20) a past-only sort doesn't follow you back to the board
      await pick('2019'); await pg.click('th.sortable[data-k="res"]'); await sleep(150);
      await pick(''); const ks = await J(`({ k: st.k, dir: st.dir, legend: document.getElementById('resNote').hidden, tierOpt: document.querySelector('#tierf option[value="Pending"]').textContent })`);
      ok('a Result sort in a past class goes back to the odds sort on the board; the legend hides; the empty-tier option reads Pending again', ks.k === 'hit' && ks.dir === -1 && ks.legend && ks.tierOpt === 'Pending', JSON.stringify(ks));
      // back to the board class
      await pick(''); const back = await J(`({ c: document.getElementById('count').textContent, n: document.querySelectorAll('#rows > tr[data-open]:not([data-past])').length, past: document.querySelectorAll('#rows > tr[data-past]').length, res: document.getElementById('thRes').hidden, pre: document.getElementById('thPre').textContent })`);
      ok('back to the board class: its prospects, no past rows, no Result column, Pre-draft odds', /of \d+ prospects/.test(back.c) && back.n > 40 && back.past === 0 && back.res && back.pre === 'Pre-draft odds', JSON.stringify(back));
      // the upcoming class's Proj best 2 column
      const b2c = await J(`(() => { const bad = []; let n = 0; document.querySelectorAll('#rows > tr[data-open]:not([data-past])').forEach(tr => { const p = byName(tr.dataset.open); const t = tr.querySelector('[data-c="b2"]').textContent.trim();
        if (p.b2 != null) n++; if (t !== (p.b2 != null ? p.b2.toFixed(1) + ' PPG' : '—')) bad.push(p.n + ': ' + t); }); return { n, bad }; })()`);
      ok(`board class: Proj best 2 column = each prospect's best-two number (${b2c.n} with one)`, b2c.n > 30 && !b2c.bad.length, b2c.bad.slice(0, 3).join(' | '));
      // after the draft: one locked odds column
      const dr = await J(`(() => { DRAFT = { picks: { 'nobody|WR': { pick: 250, rd: 7 } } }; render(); const o = { pre: document.getElementById('thPre').textContent, post: document.querySelector('th[data-k="post"]').hidden, cells: document.querySelectorAll('#rows [data-c="post"]').length, pick: document.getElementById('thPick').textContent }; DRAFT = null; render(); return o; })()`);
      ok('after the draft: the odds header reads Post-draft, the extra odds column and its cells go, the pick header reads Draft pick', dr.pre === 'Post-draft odds' && dr.post && dr.cells === 0 && dr.pick === 'Draft pick', JSON.stringify(dr));
    } else {
      const sw = await J(`({ sw: document.documentElement.scrollWidth, vw: window.innerWidth })`);
      ok('phones: a past class scrolls nothing sideways', sw.sw <= sw.vw, JSON.stringify(sw));
    }
    await ctx.close();
  }
}

ok('no page errors', !errs.length, errs.slice(0, 4).join(' | '));
let failed = 0;
for (const [n, pass, d] of checks) { if (!pass) failed++; console.log(`${pass ? 'ok  ' : 'FAIL'} ${n}${!pass && d ? `\n       ${d}` : ''}`); }
console.log(`\n${checks.length - failed} of ${checks.length} Prospects checks passed`);
await browser.close(); srv.close();
process.exit(failed ? 1 : 0);
