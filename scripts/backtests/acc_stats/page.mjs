// J97 step 2: the live page's own code, run on each past season as it stood after a week. Reads nothing after that week.
//   node page.mjs INDEX_HTML WORK [--future]      (--future garbles every later week first: the output has to be the same)
// Writes WORK/games.csv (his points a game, by the page's statsPoints), views.csv (the Usage Chart's dots and lists), marks.csv (the Players table), wb.csv (Waiver Breakouts), rf.csv (the Role Forecast's inputs).
import fs from 'node:fs';
const [HTML, WORK, FLAG] = process.argv.slice(2), L = fs.readFileSync(HTML, 'utf8').split('\n');
const at = (s, from = 0) => { const i = L.findIndex((x, n) => n >= from && x.trimStart().startsWith(s)); if (i < 0) throw new Error(`not on the page: ${s}`); return i; };
const cut = (a, b) => { const i = at(a), j = at(b, i + 1); return L.slice(i, j).join('\n'); };
const src = [
  cut('function normName(', 'function NLON('), cut('const NAME_ALIASES = {', '// (Dec 13, Gemini chart audit) NAME_ALIASES'), cut('const STATS_STD_SC =', 'async function fetchSleeperLeagueMeta('),
  L[at('const seasonAge =')], cut('const STATS = { index', '// (Dec 11) a negative stat'), cut('const UV = {', '// Team environment: one row per team'),
].join('\n');
const WB = cut('let wbSet = null, wbFallback = 0;', 'const hl = p'), MARK = cut('const U = false, base = a.xfpg;', "if (!ouOk) a.dxpQ"), LISTS = L[at('const lowRes = pool.slice()')], NL = L[at('const nL = phone')];
const api = new Function(`
  let P = [], V = [], OWN = {}, SID_OWNER = {}, owners = [], ME = 'me', VALUES_REV = 0, activeLeague = {}, SIGNALS = null, DOC = null; const MU = {}, st = { pm: null, tab: '' }, JAN = { j10: false, j17: false };
  const document = { getElementById: () => null }, NLON = () => false, noop = () => {}, renderPmStats = noop, renderPmNl = noop, renderStats = noop, renderUsage = noop, muRedrawX = noop, mypRedraw = noop, renderScoutTab = noop, renderAbout = noop, renderBuySell = noop, pmCurrent = noop, pmIsOpen = noop;
  const fetch = async u => u.startsWith('data/stats/') ? { ok: true, json: async () => DOC } : { ok: false };
  ${src}
  const listsOf = pts => { const phone = false, pool = pts; ${NL}\n${LISTS}\n return { lowRes, highRes }; };
  const wbOf = (pts, all, view) => { const isRes = UV_RES_VIEWS.includes(view); ${WB}\n return { wb: [...wbSet].slice(0, 10), wbFallback }; };      // the box shows the first ten
  const markOf = (pl, pos) => { const STV = { view: 'season' }, a = statsAgg(pl, pl.rows, STATS_STD_SC, pos); ${MARK}\n return { ...a, ouOk }; };
  return { load: async doc => { DOC = doc; STATS.files = {}; STATS.fail = {}; STATS.loading = {}; STATS.err = ''; STATS.index = { current: doc.season }; await statsLoad(doc.season); if (STATS.err || !STATS.files[doc.season]) throw new Error('page could not load: ' + STATS.err); return STATS.files[doc.season]; },
    view: (view, pos, prices, owned) => { P = prices ? prices.map((r, id) => ({ id, name: r[1], pos: r[2] })) : []; V = prices ? prices.map(r => r[6]) : []; VALUES_REV++; owners = owned ? [1] : []; SID_OWNER = owned || {}; Object.assign(UV, { pos, view, mom: 'xfp', win: 'season', roster: 'all', q: '', wb: !!owned, rook: false, bo: false }); return usageData(); },
    listsOf, wbOf, markOf, rfInputs, statsPoints, STD: STATS_STD_SC, W3: RF3_W, dot: rfDot };`)();
const CHECK = [4, 6, 8, 10, 12], POS = ['QB', 'RB', 'WR', 'TE'], PR = JSON.parse(fs.readFileSync(`${WORK}/prices.json`));
const OWNED = { A: { QB: 30, RB: 60, WR: 72, TE: 24 }, D: { QB: 53, RB: 92, WR: 118, TE: 50 } };      // who counts as rostered: the house labs' two stand-ins, by points to date (brief41/wv41.py; waiver_report/deep.py)
const T = FLAG ? '_future' : '', out = Object.fromEntries(['games', 'views', 'marks', 'wb', 'rf'].map(k => [k, []])), n = (v, d = 4) => (v == null || Number.isNaN(v) ? '' : +v.toFixed(d));
for (const y of FLAG ? [2013, 2019, 2025] : Array.from({ length: 15 }, (_, i) => 2011 + i)) {
  const D = JSON.parse(fs.readFileSync(`${WORK}/stats_${y}.json`)), w = D.cols.indexOf('w');
  if (!FLAG) { const F = await api.load(D); F.players.forEach(pl => pl.rows.forEach(r => out.games.push([y, pl.gid, pl.pos, r.w, n(api.statsPoints(r, pl.pos, api.STD), 2), r.xfp == null ? '' : r.xfp, r.tgt ?? 0, r.car ?? 0, r.snp ?? '', r.tm]))); }
  for (let W = 1; W < D.weeks; W++) {
    const doc = { ...D, weeks: W, players: {} };
    for (const [g, p] of Object.entries(D.players)) {
      let rows = p.rows.filter(r => r[w] <= W);
      if (FLAG) { rows = p.rows.map(r => (r[w] <= W ? r : r.map((v, i) => (typeof v === 'number' && i !== w ? 99 : v)))).filter(r => r[w] <= W); }
      if (rows.length) doc.players[g] = { ...p, rows };
    }
    const F = await api.load(doc);
    if (y >= 2013) F.players.forEach(pl => { if (pl.pos === 'QB' || pl.rows[pl.rows.length - 1].w !== W) return; const h = pl.rows, x = api.rfInputs(pl.pos, h, pl.rf).f; out.rf.push([y, W, pl.pos, pl.gid, h.length, n(api.dot(api.W3[pl.pos].f, x)), ...x.map(v => n(v, 5))]); });      // after each game he played
    if (!CHECK.includes(W)) continue;
    for (const pos of POS) {
      for (const view of ['td', 'mom', 'wopr', 'value']) {
        if (view === 'mom' && W === 4) continue;      // after Week 4 the season and the last four are the same games
        const pr = view === 'value' ? PR[`${y}|${W}`] : null; if ((view === 'value' && !pr) || (view === 'wopr' && !['WR', 'TE'].includes(pos))) continue;
        const U = api.view(view, pos, pr && pr.p, null), { lowRes, highRes } = api.listsOf(U.pts), lo = new Set(lowRes), hi = new Set(highRes);
        U.pts.forEach(p => out.views.push([y, W, view, pos, p.pl.gid, p.g, n(p.x), n(p.y), n(p.res), lo.has(p) && !hi.has(p) ? -1 : hi.has(p) && !lo.has(p) ? 1 : lo.has(p) ? 9 : 0, n(p.a.ppgL), n(p.a.xfpg), n(p.a.wopr), n(p.a.tsh), pr ? pr.p[p.pid][0] : '']));
      }
      const tot = F.players.filter(pl => pl.pos === pos).map(pl => [pl.gid, pl.rows.reduce((t, r) => t + api.statsPoints(r, pos, api.STD), 0)]).sort((a, b) => b[1] - a[1]);
      for (const [k, N] of Object.entries(OWNED)) {
        const own = Object.fromEntries(tot.slice(0, N[pos]).map(([g]) => [g, 'other'])), U = api.view('xfp', pos, null, own), R = api.wbOf(U.pts, U.all, 'xfp'), on = new Set(R.wb);
        U.pts.filter(p => p.grp === 'fa').forEach(p => out.wb.push([y, W, k, pos, p.pl.gid, p.g, n(p.x), n(p.y), n(p.res), on.has(p) ? 1 : 0, R.wbFallback, n(p.a.ppgL)]));
      }
    }
    F.players.forEach(pl => { const a = api.markOf(pl, pl.pos); if (a.ouOk) out.marks.push([y, W, pl.pos, pl.gid, a.g, n(a.ppg), n(a.xfpg), n(a.dxp), a.ou === 'over' ? 1 : a.ou === 'under' ? -1 : 0]); });
  }
}
const head = { games: 'y,gid,pos,w,pts,xfp,tgt,car,snp,tm', views: 'y,W,view,pos,gid,g,x,yy,res,list,ppg,xfpg,wopr,tsh,pid', marks: 'y,W,pos,gid,g,ppg,xfpg,dxp,ou', wb: 'y,W,own,pos,gid,g,x,yy,res,listed,fallback,ppg', rf: 'y,W,pos,gid,n,ship,' + Array.from({ length: 37 }, (_, i) => `f${i}`).join(',') };
for (const k in out) if (out[k].length) { fs.writeFileSync(`${WORK}/${k}${T}.csv`, head[k] + '\n' + out[k].map(r => r.join(',')).join('\n') + '\n'); console.log(k, out[k].length); }
if (!FLAG) fs.writeFileSync(`${WORK}/w3.json`, JSON.stringify(api.W3));
