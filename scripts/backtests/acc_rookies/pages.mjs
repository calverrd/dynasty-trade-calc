// J99: the live pages' own functions, cut out of the page files and run as they are. Nothing here is rewritten; what a page keeps in globals is handed in.
// node pages.mjs PAGES_DIR JOBS.json ANSWERS.json     PAGES_DIR holds index.html, draft-board.html and bucket-explorer.html as of the commit lab.py names
import fs from 'fs';
const [dir, inF, outF] = process.argv.slice(2), read = f => fs.readFileSync(`${dir}/${f}`, 'utf8');
const IX = read('index.html'), DB = read('draft-board.html'), BE = read('bucket-explorer.html');
const cut = (s, a, b) => { const i = s.indexOf(a), j = s.indexOf(b, i + 1); if (i < 0 || j < 0 || s.indexOf(a, i + 1) >= 0 && s.indexOf(a, i + 1) < j) throw new Error('page changed: ' + a); return s.slice(i, j); };
const comps = new Function(cut(IX, 'const PMN_LP = ', 'function pmnCompsPanel(') + '; return pmnStatComps;')();
const y2Ahead = new Function(cut(IX, 'const y2Ahead = ', 'const y2AheadChip') + '; return y2Ahead;')();
const EST = new Function(`const POS = {QB:1,RB:1,WR:1,TE:1}; const keyName = s => s; let EST = null; const CTX = {};
  ${cut(DB, 'function fitEst(', 'const ktcVals = ')}
  ${cut(DB, 'const estFor = ', '// (Dec 10) the PPG mark behind')}
  return (draft, vals, asks) => { EST = fitEst(draft, vals); return ['sf', 'oneqb'].map(k => { CTX.sf = k === 'sf'; return asks.map(([p, x]) => estFor(p, x)); }); };`)();
const BOARD = new Function(`const TIERS = ['Blue Chip','Cornerstone','Contributor','Upside','Longshot']; const tierIx = t => { const i = TIERS.indexOf(t); return i < 0 ? 9 : i; };
  const POS = {QB:1,RB:1,WR:1,TE:1}, CTX = {}; const near = () => false, nextSeason = () => 0, stage = () => RACE.post;
  ${cut(DB, 'const byMarket = ', '\n')}
  ${cut(DB, 'const RACE = ', "// this board's odds: at(pick number)")}
  let RADP = null;
  ${cut(DB, 'function placeAll(', 'function boardOdds(')}
  ${cut(DB, 'function waitCost(', '// Phones: one column')}
  return { set: (y, sf, R) => { CTX.sf = sf; RADP = R ? { [y]: { [sf ? 'sf' : 'oneqb']: R } } : null; }, placeAll, race, waitCost, par: RACE.post, tierIx, byMarket };`)();
// the Compare flag sits inside a template, so it can't be called: this makes sure the rule lab.py uses is still the page's
if (!BE.includes('const diff = mr - (i + 1);') || !BE.includes('if (diff >= (n >= 3 ? 2 : 1)) flag') || !BE.includes('p: d.y2.now12 ?? d.y2.now')) throw new Error('page changed: Compare flag');
if (!IX.includes("Konami: 'college rushing-yard share 25%+'")) throw new Error('page changed: QB type');
const J = JSON.parse(fs.readFileSync(inF, 'utf8')), out = {};
if (J.comps) out.comps = J.comps.map(({ pos, rows, asks }) => asks.map(([i, pool]) => { const M = { rows: pool.concat(i).map(n => rows[n]) }; return comps(pos, M, rows[i]).map(x => rows.indexOf(x)); }));
if (J.ahead) out.ahead = J.ahead.map(y => y2Ahead(y));
if (J.est) out.est = J.est.map(j => EST(j.draft, j.vals, j.asks));
if (J.boards) out.boards = J.boards.map(b => {   // one board: a class, a format, a list and what real drafts said by then; many drafts' states on it
  const ents = b.ents.map(e => ({ ...e })), all = new Map(ents.map(e => [e.k, e]));
  BOARD.set(b.season, b.sf, b.radp && { ...b.radp, m: b.radp.m });
  const P = BOARD.placeAll({ season: b.season, N: b.N }, { all }), items = gone => P.order.map(e => ({ k: e.k, l: e.lx, s: e.sx, gone: gone.has(e.k) }));
  return b.states.map(s => {   // s: {c, gone, ms, wait}
    const gone = new Set(s.gone), R = BOARD.race(items(gone), s.c, BOARD.par), avail = ents.filter(e => !gone.has(e.k)).sort(BOARD.byMarket), order = P.order.filter(e => !gone.has(e.k));
    const good = (t, set) => ['QB', 'RB', 'WR', 'TE'].map(pos => avail.filter(e => e.pos === pos && (set === 'tier' ? BOARD.tierIx(e.tier) <= 2 : e.top)).map(e => e.k));
    const run = set => { const G = good(0, set); return s.ms.map(m => { const od = R(m), next = new Set(order.slice(0, m).map(e => e.k)); return G.map(g => [g.length, g.reduce((t, k) => t + (od.get(k) || 0), 0), g.filter(k => !next.has(k)).length]); }); };
    const left = m => new Set(order.slice(0, m).map(e => e.k)), W = BOARD.waitCost({ avail }, { at: n => R(n) }, { no: 0 }, { no: s.wait });
    const best = (pos, off) => { const e = avail.find(e => e.pos === pos && (e.val ?? e.est) > 0 && !off.has(e.k)); return e ? e.val : 0; }, off = left(s.wait);
    return { tier: run('tier'), top: run('top'), wait: ['QB', 'RB', 'WR', 'TE'].map(pos => { const w = W.find(x => x.pos === pos); return [w ? w.lost : null, best(pos, new Set()) - best(pos, off)]; }) };
  });
});
fs.writeFileSync(outF, JSON.stringify(out));
