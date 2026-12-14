// Self-test of the Prospects page (prospects.html, the hub's Prospects tab), from Gemini's Prospects audit (Dec 14).
// Headless Chromium on the repo's own data files, no network. What it checks (CLAUDE.md rule 4: every filter, sort and
// fix non-empty, with failures injected):
//   1. the page's odds formula against every row the model files scored with their full fit (fit and projected rows),
//      all four positions, and the best-two formula against every projected row of predraft-b2s.json; TE on both file
//      formats (with each fit's own scaling in calib, from Dec 14, and the older offsets): the disk file, and either the
//      scaled fixture (tests/site/fixtures/predraft-te-scaled.json) or the disk file with its scaling taken out
//   2. WR 14+ odds never above 12+ (and the cap changes at least one value), TE 17+ never above 12+, a missing TE yard
//      share imputed and a TE over 258 lb rescaled on the scaled format
//   3. the model-shape guard: every file on disk passes; a WR file with its inputs reordered (injected) keeps the file's
//      own odds at the board slot but recalculates nothing and says why; a best-two input the page doesn't build gives none
//   4. filters (each position, each tier and Pending, each QB type, the search with an apostrophe), every sort, and Show
//      more (50 at 1280, 25 at 390, back to the first page on any filter or sort change)
//   5. the pick editor: an edited pick recalculates with the formula, Escape undoes it, the single-row reset and Reset
//      all put the file's odds back, and a WR edited onto another WR's slot ranks just after him (no two WRs share a rank)
//   6. edits saved per class ({ season, picks }): kept across a reload, a flat object from before Dec 14 read as the 2027
//      class, an object for another class ignored (injected)
//   7. injected states: a draft file for this class (with a board nickname) puts real picks in and hides the editor; a
//      draft file for last year's class is ignored; a 404 model file names the positions that loaded, without errors
//   8. the counts wait for the model files (the board players this list doesn't carry are added from them); the tier
//      record counts match the hub's own (two implementations of the same rule)
//   9. phones (390): cards, 25 a page, nothing scrolls sideways, the single-row reset is a 44 px target, the tier
//      record's mark buttons switch the table
//  10. the hub: every prospect on the page opens a player card (Pending ones too: Gemini found 160 that didn't), one of
//      them by a real click inside the embedded page; the card's board line finds the board's nickname; the hub's and
//      the page's nickname lists match scripts/predraft/sync_boards.py ALIAS
//  11. the page writes nothing to localStorage but its edits and sub-tab; no page errors on any load
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [TW_CSS=<tailwind css>] node tests/site/check_prospects.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path'; import { pathToFileURL } from 'url';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8796);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const { nnDraft } = await import(pathToFileURL(path.join(ROOT, 'scripts/update-ktc.mjs')).href);   // the draft file's own name key
const PAGE_HOOK = '    function render() {', HUB_HOOK = '    function all() {';
let OVR = {};   // path -> body (string) or 404, per load
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (OVR[u] === 404) { r.writeHead(404); r.end(); return; }
  if (OVR[u] && OVR[u].delay && !q.__late) { const d = OVR[u].delay; delete OVR[u]; q.__late = 1; setTimeout(() => srv.emit('request', q, r), d); return; }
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
const SEASON = disk('data/predraft-wr.json').current.season;

// ================================================================ 1-3. formulas, caps, shape guard
{
  const tePath = 'data/predraft-te.json', teDisk = disk(tePath);
  const scaled = M => ['safe', 'up'].every(k => M.calib && M.calib[k] && Array.isArray(M.calib[k].mu));
  const strip = d => { const c = JSON.parse(JSON.stringify(d)); ['safe', 'up'].forEach(k => { delete c.model.calib[k].mu; delete c.model.calib[k].sd; delete c.model.calib[k].impute; }); return c; };
  const alt = scaled(teDisk.model) ? strip(teDisk) : disk('tests/site/fixtures/predraft-te-scaled.json');
  const runs = [['disk', {}], [scaled(teDisk.model) ? 'TE without its scaling (older format)' : 'TE scaled fixture', { '/data/predraft-te.json': JSON.stringify(alt) }]];
  for (const [lbl, ovr] of runs) {
    const { ctx, J } = await openPage({ ovr, label: `formulas ${lbl}` });
    const R = await J(`(() => { const out = {};
      ['WR', 'RB', 'TE', 'QB'].forEach(pos => { const P = PM[pos]; if (!P) return; const [hk, sk] = HEADKEY(pos), sc = pos === 'TE' ? pmTeScaled(P.d.model) : null;
        let n = 0, dh = 0, ds = 0, ns = 0; const miss = [], worst = [];
        P.rows.filter(r => (r.st === 'fit' || r.st === 'proj') && r[hk] != null).forEach(r => {
          if (pos === 'TE' && !sc && r.wt > 258) return;   // the older format can't rescale these (by design)
          const o = pmOdds(pos, r, r.st === 'proj' ? r.bd : r.pk, pos === 'WR' ? r.rk : null); if (!o || !Number.isFinite(o[0])) { miss.push(r.n); return; }   // a NaN fails here (it compares false, so it would slip past a max)
          n++; const a = Math.abs(o[0] - r[hk]); if (a > dh) { dh = a; worst[0] = r.n; }
          if (pos === 'TE' && !sc && r.ms == null) { if (o[1] != null) miss.push(r.n + ' (17+ with no yard share)'); return; }   // the older format has no fill for a missing yard share (by design)
          if (r[sk] != null) { ns++; const b = o[1] == null || !Number.isFinite(o[1]) ? 99 : Math.abs(o[1] - r[sk]); if (b > ds) { ds = b; worst[1] = r.n; } } });
        out[pos] = { n, dh, ds, ns, miss, worst, bad: P.bad, scaled: sc, lcs: P.lcs, fileLcs: P.d.lcs == null ? null : P.d.lcs }; });
      return out; })()`);
    const TOL = { WR: 0.11, RB: 0.11, QB: 0.11, TE: R.TE && R.TE.scaled ? 0.11 : 0.25 };
    for (const pos of ['WR', 'RB', 'TE', 'QB']) {
      const x = R[pos];
      if (!x) { ok(`${lbl}: ${pos} model loaded`, false); continue; }
      ok(`${lbl}: ${pos} file passes the shape guard`, !x.bad, x.bad);
      ok(`${lbl}: ${pos} formula = the file's odds on ${x.n} rows (second mark ${x.ns})${pos === 'TE' ? (x.scaled ? ', fits\' own scaling' : ', older offsets') : ''}; max ${x.dh.toFixed(2)} / ${x.ds.toFixed(2)}`,
        x.n >= 10 && x.ns >= 10 && x.dh <= TOL[pos] && x.ds <= TOL[pos] && !x.miss.length, `max ${x.dh.toFixed(2)} / ${x.ds.toFixed(2)} (tol ${TOL[pos]}; ${x.worst.join(', ')}); no odds: ${x.miss.slice(0, 4).join(', ')}`);
      const now = new Date(), lcs = now.getFullYear() - (now.getMonth() >= 2 ? 1 : 2);   // the builders' rule (last finished NFL season)
      if (lbl === 'disk') ok(`${pos} last finished season ${x.lcs} (${x.fileLcs != null ? 'stamped in the file' : 'read from the rows'})`, x.lcs === lcs && (x.fileLcs == null || x.fileLcs === x.lcs), `expected ${lcs}`);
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
    if (R.TE && R.TE.scaled) {   // on whichever run has the scaled format (the fixture before Dec 14's regrade, the disk file after)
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
  // the shape guard, injected: the WR file's inputs reordered
  const wr = disk('data/predraft-wr.json'); wr.model.cols = [wr.model.cols[0], wr.model.cols[2], wr.model.cols[1]];
  const { ctx, J, ev } = await openPage({ ovr: { '/data/predraft-wr.json': JSON.stringify(wr) }, label: 'shape guard' });
  const G = await J(`(() => { const p = D.pros.find(x => x.pos === 'WR' && x.dcSrc === 'proj' && x.hit != null); const fileOdds = p.hit === p.r.p14;
    OV[okey(p)] = p.dcPick + 7; recompute(); const after = { hit: p.hit, why: p.why }; delete OV[okey(p)]; recompute();
    return { bad: PM.WR.bad, fileOdds, after }; })()`);
  ok('shape guard (WR inputs reordered, injected): the file is flagged, the board-slot odds are the file\'s own', !!G.bad && G.fileOdds, JSON.stringify(G).slice(0, 160));
  ok('shape guard: an edited pick is not recalculated, and the reason says why', G.after.hit == null && /changed/.test(G.after.why), G.after.why);
  await ctx.close();
}

// ================================================================ 8. the counts wait for the model files (the WR file held back 2.5 s)
{
  OVR = { '/data/predraft-wr.json': { delay: 2500 } };
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }), pg = await ctx.newPage();
  pg.on('pageerror', e => errs.push(`slow file: ${String(e.message || e).slice(0, 200)}`));
  await route(pg); await pg.goto(`http://localhost:${PORT}/prospects.html`); await sleep(900);
  const early = await pg.evaluate(() => ({ count: document.getElementById('count').textContent, tab: document.querySelector('#prNlTabs [data-prsub="board"]')?.textContent || '' }));
  await sleep(3000);
  const late = await pg.evaluate(() => document.getElementById('count').textContent);
  ok(`no prospect count before the model files load ("${early.count}" / "${early.tab}"), then the count ("${late}")`, !/\d/.test(early.count) && !/\d/.test(early.tab) && /\d+ of \d+ prospects/.test(late));
  await ctx.close(); OVR = {};
}

// ================================================================ 4-6, 8, 11. the page at 1280
let PROS = [], HIST = {};
{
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

  const shown = () => J(`st.shown.map(n => { const p = byName(n); return { n, pos: p.pos, tier: p.mtier, type: p.typeLbl, hit: p.hit, dcPick: p.dcPick, tierRank: p.tierRank }; })`);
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
      const o = await J(`({ dir: st.dir, k: st.k, v: st.shown.map(n => byName(n)[st.k]) })`);
      await ev('st.more = 1; render()');
      const v = o.v, nn = v.filter(x => x != null), firstNull = v.findIndex(x => x == null);
      const sorted = nn.every((x, i) => i === 0 || (typeof x === 'number' ? (x - nn[i - 1]) * o.dir >= 0 : String(x).localeCompare(String(nn[i - 1])) * o.dir >= 0));
      ok(`sort ${k} ${o.dir > 0 ? 'up' : 'down'}: in order, empty last`, o.k === k && sorted && (firstNull < 0 || v.slice(firstNull).every(x => x == null)) && new Set(v).size > 1);
    }
  }
  await pg.click('th.sortable[data-k="hit"]'); await sleep(120);
  if ((await J('st.dir')) !== -1) { await pg.click('th.sortable[data-k="hit"]'); await sleep(120); }
  // Show more
  ok(`Show more: 50 rows at 1280 (of ${total})`, (await J('st.shown.length')) === Math.min(50, total));
  await pg.click('#prMore'); await sleep(200);
  ok('Show more adds 50', (await J('st.shown.length')) === Math.min(100, total));
  await pg.selectOption('#tierf', 'Pending'); await sleep(150);
  const pend = await J(`D.pros.filter(p => !p.mtier).length`);
  ok(`a filter change starts Show more over (Pending: ${pend})`, (await J('st.shown.length')) === Math.min(50, pend) && pend > 50);
  await pg.selectOption('#tierf', ''); await sleep(120);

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
  // (the WRs he passes keep the board's rank, patch 90's rule: a question for the next review, not checked here)
  ok(`a WR edited onto ${A.n}'s slot (#${A.pick}) ranks just after him (WR${T.a} / WR${T.b}), and ${A.n} keeps his`, T.a === A.rank && T.b === A.rank + 1 && T.src === 'edit', JSON.stringify(T));
  ok('the edited cell is marked (amber, ✎)', /amber/.test(T.cell) && (await J(`document.querySelector('[data-edit="${B.n}"]').textContent`)).includes('✎'));
  // the single-row reset, then Reset all with two edits
  await pg.click(`[data-reset="${B.n}"]`); await sleep(200);
  ok('the single-row reset puts the file\'s odds back', await J(`(() => { const p = byName(${JSON.stringify(B.n)}); return p.dcSrc === 'proj' && p.hit === ${B.hit} && !Object.keys(OV).length; })()`));
  await ev(`OV[okey(byName(${JSON.stringify(A.n)}))] = 90; OV[okey(byName(${JSON.stringify(B.n)}))] = 91; saveOV(); render()`); await pg.fill('#search', ''); await sleep(200);
  ok('Reset all shows the edit count', (await J(`document.getElementById('resetAll').textContent`)).includes('(2)'));
  await pg.click('#resetAll'); await sleep(200);
  ok('Reset all clears every edit', await J(`!Object.keys(OV).length && document.getElementById('resetAll').hidden && JSON.parse(localStorage.getItem(OV_KEY)).season === ${SEASON}`));
  // 6. kept across a reload
  await ev(`OV[okey(byName(${JSON.stringify(B.n)}))] = 77; saveOV()`);
  await pg.reload(); await css(pg); await sleep(2500);
  ok('an edit is kept across a reload', await J(`(() => { const p = byName(${JSON.stringify(B.n)}); return p.dcSrc === 'edit' && p.dcPick === 77; })()`));
  await ev(`OV = {}; saveOV()`);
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
{
  // a draft file for this class: the first 70 board prospects picked in board order, one under the board's nickname
  const rows = [];
  for (const pos of ['WR', 'RB', 'TE', 'QB']) { const d = disk(`data/predraft-${pos.toLowerCase()}.json`), ix = k => d.fields.indexOf(k); d.rows.forEach(r => { if (r[ix('yr')] === SEASON && r[ix('st')] === 'proj' && r[ix('bd')]) rows.push({ n: r[ix('n')], pos, bd: r[ix('bd')] }); }); }
  rows.sort((a, b) => a.bd - b.bd);
  const nick = rows.find(r => r.n === 'Daylan Smothers');
  const pickList = rows.slice(0, 70).filter(r => r !== nick); if (nick) pickList.push(nick);
  const picks = {}; pickList.forEach((r, i) => { picks[`${nnDraft(r === nick ? 'Hollywood Smothers' : r.n)}|${r.pos}`] = { pick: i + 1, rd: Math.ceil((i + 1) / 32) }; });
  const draft = { season: SEASON, updatedAt: 'test', picks };
  const dp = await openPage({ ovr: { '/draft_latest.json': JSON.stringify(draft) }, label: 'draft file' });
  await sleep(800);
  const Dr = await dp.J(`(() => { const ds = D.pros.filter(p => p.dcSrc === 'drafted'), un = D.pros.filter(p => p.dcSrc === 'undrafted');
    const s = D.pros.find(p => p.n === 'Daylan Smothers'), ranks = D.pros.filter(p => p.pos === 'WR' && p.dcRank).map(p => p.dcRank);
    return { drafted: ds.length, undrafted: un.length, notDraftedWhy: un.every(p => p.why === 'Not drafted'), smothers: s && { src: s.dcSrc, pick: s.dcPick }, edits: document.querySelectorAll('[data-edit]').length, dup: ranks.length - new Set(ranks).size, wrRanks: ranks.length }; })()`);
  ok(`a draft file for ${SEASON}: ${Dr.drafted} real picks in, ${Dr.undrafted} others "Not drafted"`, Dr.drafted === pickList.length && Dr.undrafted > 0 && Dr.notDraftedWhy, JSON.stringify(Dr).slice(0, 200));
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

// ================================================================ 9. phones
{
  const { ctx, pg, ev, J } = await openPage({ width: 390, label: 'page 390' });
  const P1 = await J(`({ shown: st.shown.length, sw: document.documentElement.scrollWidth, disp: getComputedStyle(document.querySelector('#rows > tr')).display })`);
  ok(`phones: 25 cards a page, nothing scrolls sideways (${P1.sw}px)`, P1.shown === 25 && P1.sw <= 390 && P1.disp !== 'table-row', JSON.stringify(P1));
  const w = await J(`D.pros.find(p => p.pos === 'WR' && p.dcSrc === 'proj').n`);
  await ev(`OV[okey(byName(${JSON.stringify(w)}))] = 120; saveOV(); render()`); await sleep(200);
  const bx = await pg.locator(`[data-reset="${w}"]`).first().boundingBox();
  ok(`phones: the single-row reset is a 44 px target (${bx ? `${Math.round(bx.width)}x${Math.round(bx.height)}` : 'missing'})`, bx && bx.width >= 44 && bx.height >= 44);
  await ev(`OV = {}; saveOV(); render()`);
  await pg.click('#prNlTabs [data-prsub="tiers"]'); await sleep(250);
  const before = await J(`document.getElementById('tierTbl').innerHTML`), btns = await J(`[...document.querySelectorAll('#tierTbl [data-prmark]')].map(b => b.dataset.prmark)`);
  const other = btns.find(b => b.split('|')[1] !== '0') || btns[1];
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
  await ev(`window.__open = d => { const r = openModelCard(d); const out = { r, open: pmIsOpen(), name: document.getElementById('pmnName')?.textContent || '', body: document.getElementById('pmnOverview')?.textContent || '' }; closePm(); return out; }`);
  let bad = [], badTxt = [], pendOk = 0;
  for (const d of PROS) {
    const o = await J(`window.__open(${JSON.stringify(d)})`);
    if (!o.r || !o.open || o.name !== d.name) bad.push(d.name);
    else if (/undefined|null|NaN/.test(o.body)) badTxt.push(d.name);
    else if (d.hit == null && /Pending/.test(o.body)) pendOk++;
  }
  ok(`every prospect on the page opens a player card (${PROS.length - bad.length} of ${PROS.length})`, !bad.length, bad.slice(0, 5).join(', '));
  ok('no card shows undefined / null / NaN', !badTxt.length, badTxt.slice(0, 5).join(', '));
  ok(`Pending prospects' cards say why there are no odds (${pendOk} of ${PROS.filter(p => p.hit == null).length})`, pendOk === PROS.filter(p => p.hit == null && /Pending/.test(p.why)).length && pendOk > 0);
  // the card's board line finds the board's nickname
  await ev(`pmnBoard({ name: 'Daylan Smothers', pos: 'RB' })`); await sleep(1500);
  const brd = await J(`pmnBoard({ name: 'Daylan Smothers', pos: 'RB' })`), want = disk('data/board-consensus.json').players.find(x => x.n === 'Hollywood Smothers');
  ok(`the card's board line finds "Hollywood Smothers" for Daylan Smothers (#${brd && brd.rank})`, want ? brd && brd.rank === want.rank && brd.school === want.school : true, JSON.stringify(brd));
  // nickname lists against sync_boards.py
  const py = fs.readFileSync(path.join(ROOT, 'scripts/predraft/sync_boards.py'), 'utf8'), blk = py.match(/ALIAS = \{([\s\S]*?)\n\}/);
  const pyA = blk ? Object.fromEntries([...blk[1].matchAll(/"([^"]+)":\s*"([^"]+)"/g)].map(m => [m[1], m[2]])) : null;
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
  }
  await ctx.close();
}

ok('no page errors', !errs.length, errs.slice(0, 4).join(' | '));
let failed = 0;
for (const [n, pass, d] of checks) { if (!pass) failed++; console.log(`${pass ? 'ok  ' : 'FAIL'} ${n}${!pass && d ? `\n       ${d}` : ''}`); }
console.log(`\n${checks.length - failed} of ${checks.length} Prospects checks passed`);
await browser.close(); srv.close();
process.exit(failed ? 1 : 0);
