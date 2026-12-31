// Self-test of the Draft Board's "Draft list" sort (J65; draft-board.html, data/draft-list.json, scripts/backtests/draft_list). Headless Chromium on the
// made-up league (fixture.mjs), the repo's own data files, no network. Each case is able to fail:
//   1. the maths: the page's dlValue against the lab's own numbers (fixtures/draft_list_cases.json, 2023 class, four leagues); with the weight changed it misses
//   2. the league's row: the made-up league's own spots and scoring; other lineups read at the nearest setting (24 teams, 4-WR, no FLEX, 2 QB, half PPR)
//   3. the sort: Best available equals the list worked out again here from the two data files; it isn't the market's order; ghost picks stay the market's
//   4. "Take next" is the top name left, also when he's a starred target; it moves on as picks are made; a pick doesn't renumber the others
//   5. a prospect without odds keeps his market place exactly (the ones with odds fill the places left) and says so; veterans have no place
//   6. no data file, and the 2024 class (held for January): the market order, and the note says why
//   7. phones (390): nothing scrolls sideways. No page errors, no NaN / undefined anywhere
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [TW_CSS=<css>] node tests/site/check_draft_list.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8821);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
const J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')), DL = J('data/draft-list.json'), BETA = J('data/prospects-beta.json'), CASES = J('tests/site/fixtures/draft_list_cases.json');
const { superflex: SF, oneqb: QB1 } = DL.record.pairs, SHUT24 = BETA.held.includes(2024);
const HUB_HOOK = '    function all() {', PAGE_HOOK = '    function render() {', MODE = { nofile: false, draft: false };
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (!f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory() || (MODE.nofile && u === '/data/draft-list.json')) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f);
  if (u === '/index.html') b = b.toString('utf8').replace(HUB_HOOK, `    window.__ev = s => eval(s);\n${HUB_HOOK}`);
  if (u === '/draft-board.html') b = b.toString('utf8').replace(PAGE_HOOK, `    window.__ev = s => eval(s);\n${PAGE_HOOK}`);
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const { L, body: SL } = buildLeague(ROOT), CLASS = 2027;
const DRAFT = { draft_id: 'd1', league_id: L, season: String(CLASS), status: 'drafting', type: 'linear', settings: { teams: 12, rounds: 4 }, slot_to_roster_id: Object.fromEntries(Array.from({ length: 12 }, (_, i) => [String(i + 1), i + 1])) };
let PICKS = [];
const pickOf = (no, name, pos) => { const [first, ...rest] = name.split(' '), slot = ((no - 1) % 12) + 1; return { pick_no: no, round: Math.ceil(no / 12), draft_slot: slot, roster_id: slot, picked_by: `u${slot}`, player_id: `x${no}`, metadata: { first_name: first, last_name: rest.join(' '), position: pos } }; };
const sleeper = p => (MODE.draft && { [`/league/${L}/drafts`]: [DRAFT], '/draft/d1': DRAFT, '/draft/d1/picks': PICKS }[p]) || SL[p];
const SAVED = [{ id: L, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }];
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {}), sleep = ms => new Promise(r => setTimeout(r, ms));
let pass = 0, fail = 0; const ok = (m, c, x) => { if (c) pass++; else fail++; console.log(`${c ? 'ok  ' : 'FAIL'} ${m}${!c && x ? ' :: ' + String(x).slice(0, 500) : ''}`); };
async function open(width) {
  const ctx = await browser.newContext({ viewport: { width, height: 900 } }), page = await ctx.newPage(), errs = []; page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg, saved]) => { try { if (!sessionStorage.getItem('__s')) { localStorage.setItem('dtv_hub_active_league_v2', lg); localStorage.setItem('dtv_hub_leagues_v2', saved); sessionStorage.setItem('__s', '1'); } } catch (e) { /* */ } }, [L, JSON.stringify(SAVED)]);
  await page.route(/^https?:\/\/(?!localhost)/, route => { const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return process.env.OFFLINE === '1' ? route.fulfill({ body: 'window.tailwind = window.tailwind || {};', contentType: 'text/javascript' }) : route.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = sleeper(u.pathname.replace('/v1', '')); return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return /api\./.test(u.host) ? route.fulfill({ status: 500, body: 'x' }) : route.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#calc`); const css = process.env.OFFLINE === '1' && process.env.TW_CSS ? fs.readFileSync(process.env.TW_CSS, 'utf8') : null; if (css) await page.addStyleTag({ content: css });
  const until = async (fn, ms) => { const t0 = Date.now(); while (Date.now() - t0 < ms) { try { if (await fn()) return true; } catch (e) { /* */ } await sleep(300); } return false; };
  await until(() => page.evaluate(() => window.__ev(`owners.length === 12 && P.length > 100 && Object.keys(MODEL).length === 4 && !!SLOT_BY_RID`)), 90000); await page.evaluate(() => window.__ev(`switchTab('draft')`));
  let fr = null; await until(async () => { fr = page.frames().find(f => f.url().includes('draft-board.html')); return fr && await fr.evaluate(() => !!window.__ev); }, 30000); if (css) await fr.addStyleTag({ content: css });
  const fev = s => fr.evaluate(x => window.__ev(x), s), FJ = async s => JSON.parse(await fev(`JSON.stringify(${s})`));
  const ready = await until(() => fev(`!!(S.league && PROS && VALUES_FROM_HUB && CTX.pk && Object.keys(MODEL_DB).length && EST && model() && !S.loading && RADP && Object.keys(DLO).length && (${MODE.nofile} || DL))`), 60000); await sleep(400);
  return { ctx, page, errs, fev, FJ, until, ready, fr };
}
const BAD = /\$\{|\bNaN\b|\bundefined\b|\[object Object\]/;
const STATE = `(() => { OPT.pos = 'ALL'; OPT.sort = 'list'; OPT.more = true; render(); const M = model(), PL = pool(M), OD = boardOdds(M, PL), R = dlRank(M, OD.order), rail = document.querySelector('#rail'), nx = rail.querySelector('[data-dlnext] b'), G = ghosts(M, PL.avail);
  return { season: M.season, row: R && R.v, order: OD.order.filter(e => !e.vet).map(e => ({ k: e.k, pos: e.pos, dl: e.dl, dn: e.dn })), avail: PL.avail.map(e => e.k), rows: [...rail.querySelectorAll('.grid [data-find]')].map(e => e.dataset.find), next: nx && nx.textContent, names: Object.fromEntries([...PL.all.values()].map(e => [e.k, e.name])),
    note: rail.querySelector('[data-rknote]').textContent, text: rail.innerText, ghost: Object.keys(G.g).map(Number).sort((a, b) => a - b).map(n => G.g[n].k), stars: [...STARS] }; })()`;
// the list again, from the two files alone. key: the page's own name key for a file row
const again = (st, w, keys) => { const row = DL.rows[[st.row.teams, st.row.sf, st.row.tep, st.row.rec, st.row.rb, st.row.wr, st.row.fx].join('|')], P = ['QB', 'RB', 'WR', 'TE'];
  const all = st.order.map((e, i) => { const o = keys[e.k], m = Math.max(1, Math.exp(row[16] + row[17] * Math.log(i + 1) + row[18] * (i + 1))); let v = m;
    if (o) { const c = row.slice(4 * P.indexOf(e.pos)), q = [o[0], Math.max(o[1] - o[0], 0), Math.max(o[2] - o[1], 0), 100 - Math.max(o[2], o[1])]; v = m ** w * Math.max(1, q.reduce((a, x, j) => a + x * c[j], 0) / 100) ** (1 - w); } return { k: e.k, v, i, o: !!o }; });
  const rest = all.filter(e => e.o).sort((a, b) => b.v - a.v || a.i - b.i); let j = 0; return all.map(e => (e.o ? rest[j++] : e).k); };   // no odds: his market place exactly; the rest fill the places left

{ const { ctx, page, errs, fev, FJ, until, ready } = await open(1280); ok('the hub, the league, the Draft Board and both files loaded', ready);
  // 1
  const mx = await FJ(`(() => { const C = ${JSON.stringify(CASES)}, gap = w => { const w0 = DL.w; DL.w = w; const g = Math.max(...C.flatMap(c => c.rows.map(([pos, place, t, h, s, v]) => Math.abs(dlValue(DL.rows[c.key], pos, place, [t, h, s]) / v - 1)))); DL.w = w0; return g; }; return { n: C.reduce((a, c) => a + c.rows.length, 0), right: gap(DL.w), wrong: gap(DL.w === 0.6 ? 0.5 : 0.6) }; })()`);
  ok(`maths: the page matches the lab on ${mx.n} values, four leagues (largest gap ${mx.right.toExponential(1)})`, mx.right < 1e-6 && mx.n > 250, JSON.stringify(mx)); ok(`maths negative control: at a 0.6 weight it's off by up to ${(100 * mx.wrong).toFixed(0)}%`, mx.wrong > 0.05);
  // 2
  const rw = await FJ(`(() => { const keep = S.league, T = (n, spots, sc) => { S.league = { ...keep, total_rosters: n, roster_positions: spots, scoring_settings: sc }; const r = dlRow(); return r && r.v; }, F = k => Array(k).fill('FLEX');
    const out = { own: dlRow().v, big: T(24, ['QB', 'RB', 'WR', 'WR', 'TE', ...F(2)], { rec: 1, bonus_rec_te: .5 }), deep: T(12, ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'WR', 'TE', ...F(5), 'SUPER_FLEX'], { rec: 1, bonus_rec_te: 1.5 }), none: T(8, ['QB', 'RB', 'RB', 'WR', 'WR', 'TE'], { rec: .5 }), two: T(12, ['QB', 'QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'REC_FLEX'], { rec: 0 }) }; S.league = keep; return out; })()`);
  const eq = (a, b) => JSON.stringify(a) === JSON.stringify(b), V = (teams, sf, tep, rec, rb, wr, fx) => ({ teams, sf, tep, rec, rb, wr, fx });
  ok(`the league's row: its own spots and scoring (${JSON.stringify(rw.own)})`, rw.own.teams === 12 && rw.own.sf === 1 && rw.own.rb === 2 && rw.own.wr === 2 && rw.own.fx === 2 && rw.own.tep === 0 && rw.own.rec === 1, JSON.stringify(rw.own));
  ok('other lineups read at the nearest setting: 24 teams (superflex prices, one QB row), 4 WR and 5 FLEX, no FLEX in an 8-team half-PPR league, two QBs', eq(rw.big, V(24, 0, .5, 1, 1, 2, 2)) && eq(rw.deep, V(12, 1, 1, 1, 2, 3, 3)) && eq(rw.none, V(10, 0, 0, .5, 2, 2, 1)) && eq(rw.two, V(12, 1, 0, .5, 2, 2, 1)), JSON.stringify(rw));
  // 3
  const keys = await FJ(`(() => { const out = {}, b = ${JSON.stringify(Object.fromEntries(Object.entries(BETA.pos).map(([p, v]) => [p, v.rows.filter(r => r[1] === CLASS).map(r => [r[0], r[v.fields.indexOf('t')], r[v.fields.indexOf('h')], r[v.fields.indexOf('s')]])])))}; Object.entries(b).forEach(([p, v]) => v.forEach(([n, t, h, s]) => { out[p + '|' + keyName(n)] = [t, h, s]; })); return out; })()`);
  const st = await FJ(STATE), want = again(st, DL.w, keys), OTHER = [.25, .5, .75].filter(x => x !== DL.w);   // the file's weight, whichever it is; the two controls are the other two
  ok(`the sort: Best available is the list worked out again from the files (${st.rows.length} rookies; first three ${want.slice(0, 3).map(k => st.names[k]).join(', ')})`, st.season === CLASS && st.rows.length > 60 && eq(st.rows, want), JSON.stringify({ got: st.rows.slice(0, 8), want: want.slice(0, 8) }));
  ok(`negative controls: it isn't the market's order, and a ${OTHER[0]} or ${OTHER[1]} weight gives another one`, OTHER.length === 2 && !eq(st.rows, st.avail) && !eq(st.rows, again(st, OTHER[0], keys)) && !eq(st.rows, again(st, OTHER[1], keys)));
  ok('ghost picks stay in market order', eq(st.ghost, st.avail.slice(0, st.ghost.length)) && st.ghost.length === 48);
  ok('the note says it is in testing, how the league was read, and the record on file for superflex', /In testing/.test(st.note) && /12 teams, superflex, 2 RB, 2 WR, 2 FLEX, full PPR, no TE premium/.test(st.note) && SF.real.avg !== SF.avg && st.note.includes(`at the prices rookies really went for, the list gave ${Math.round(SF.real.avg)}% more points`) && st.note.includes(`ahead in ${SF.real.up} of ${DL.record.n} classes`) && st.note.includes(`with only his NFL pick in their place it was ${Math.round(SF.real.slot)}% ahead`) && /Expect less from a new class/.test(st.note) && st.note.includes(`swing ${Math.round(SF.real.sd)} points`) && !/one-QB leagues/.test(st.note), st.note);
  const n1 = await FJ(`(() => { const all = new Map(), f = (teams, sf) => dlNote({ season: 2027 }, { dl: { v: { ...dlRow().v, teams, sf } }, all }); return { one: f(12, 0), deep: f(24, 0) }; })()`);
  ok("one-QB leagues get their own record at real prices, not the old one's bigger number; 24 teams reads as superflex, whose prices it uses", /one QB/.test(n1.one) && n1.one.includes(`In one-QB leagues, classes ${DL.classes[0]}–${DL.classes[1]} at the prices`) && n1.one.includes(`gave ${Math.round(QB1.real.avg)}% more points`) && n1.one.includes(`over the last three it was ${Math.abs(Math.round(QB1.real.last3))}% ${QB1.real.last3 < 0 ? 'behind' : 'ahead'}`) && !n1.one.includes(`${Math.round(QB1.avg)}%`) && n1.deep.includes(`gave ${Math.round(SF.real.avg)}% more`), JSON.stringify(n1));
  // 5 (before any pick)
  const un = st.order.filter(e => e.dn), un1 = await FJ(`(() => { const M = model(), PL = pool(M), O = boardOdds(M, PL), vet = { k: 'WR|madeupvet', pos: 'WR', name: 'Made Up', vet: true, pl: 1 }, k0 = O.order.find(e => DLO[M.season + '|' + e.k]).k, id = M.season + '|' + k0, was = DLO[id]; delete DLO[id]; dlRank(M, [vet, ...O.order]); const e = O.order.find(x => x.k === k0), R = dlRow(), out = { vet: vet.dl, dn: e.dn, same: Math.abs(e.dv - dlCurve(R.row, 1)) < 1e-9 }; DLO[id] = was; const rk = O.order.filter(x => !x.vet && POS[x.pos]), j = rk.findIndex((x, i) => i >= 8 && DLO[M.season + '|' + x.k]), id2 = j < 0 ? null : M.season + '|' + rk[j].k, was2 = id2 && DLO[id2]; if (id2) { delete DLO[id2]; dlRank(M, O.order); out.pin = rk[j].dn && rk[j].dl === j + 1; out.at = j + 1; DLO[id2] = was2; } dlRank(M, O.order); render(); return out; })()`);
  ok(`no odds: ${un.length} of the class sit at their market place and say so; taking the first man's odds away does the same to him; the man at market place ${un1.at} with his odds taken away is ${un1.at} on the list; a veteran gets no place and doesn't push the rookies down`, un1.vet === null && un1.dn && un1.same && un1.pin === true && (!un.length || /no 2.0 odds/.test(st.text)), JSON.stringify(un1));
  // 4
  const nm = k => st.names[k], top = want[0], second = want[1]; ok(`"Take next" is the top name (${st.next})`, st.next === nm(top));
  await fev(`(STARS.add(${JSON.stringify(top)}), render(), true)`); const s2 = await FJ(STATE); ok('a starred target keeps his place on the list and stays the next pick', s2.next === nm(top) && s2.rows.filter(k => k === top).length === 2, JSON.stringify([s2.next, s2.rows.slice(0, 3)])); await fev(`(STARS.delete(${JSON.stringify(top)}), saveStars(), true)`);
  MODE.draft = true; PICKS = [pickOf(1, nm(top), top.split('|')[0]), pickOf(2, nm(want[4]), want[4].split('|')[0])]; await fev(`(loadLeague(), true)`); await until(() => fev(`!!(S.draft && S.picks.length === 2 && !S.loading)`), 20000); await sleep(400);
  const s3 = await FJ(STATE), pl = s => Object.fromEntries(s.order.map(e => [e.k, e.dl])); ok(`after two picks the next name is ${nm(second)}, the taken two are gone, and nobody else's place moved`, s3.next === nm(second) && !s3.rows.includes(top) && !s3.rows.includes(want[4]) && eq(pl(s3), pl(st)), JSON.stringify([s3.next, s3.rows.slice(0, 4)]));
  // the "mkt" number beside a place is the market place that place was worked out from, the whole class counted: it doesn't shift as picks are made
  const mk = await FJ(`(() => { const M = model(), PL = pool(M), O = boardOdds(M, PL).order.filter(e => !e.vet).map(e => e.k), rail = document.querySelector('#rail'); return [...rail.querySelectorAll('.grid [data-find]')].map(r => { const s = r.querySelector('span[title^="His place in the market"]'); return [r.dataset.find, s && +s.textContent.replace('mkt ', ''), O.indexOf(r.dataset.find) + 1]; }); })()`);
  ok(`after two picks "mkt N" is still his place in the whole class's order (${mk.slice(0, 3).map(x => x[1]).join(', ')} for the first three)`, mk.length > 60 && mk.every(x => x[1] === x[2]) && mk[0][1] === st.order.findIndex(e => e.k === second) + 1, JSON.stringify(mk.filter(x => x[1] !== x[2]).slice(0, 4)));
  // 6b: the 2024 class
  const h = await FJ(`(() => { const M = model(), PL = pool(M), O = boardOdds(M, PL), R = dlRank({ ...M, season: 2024 }, O.order), n = dlNote({ season: 2024 }, { dl: null, all: PL.all }); dlRank(M, O.order); return { R: R === null, n, any: Object.keys(DLO).some(k => k.startsWith('2024|')) }; })()`); if (SHUT24) ok('the 2024 class: no list, no odds of it on the page, and the note says it is held for January', h.R && !h.any && /held for January's test/.test(h.n) && /market order/.test(h.n), JSON.stringify(h)); else ok('the 2024 class, open since January: its odds are on the page', h.any, JSON.stringify(h));
  // 6c: January's outcome comes from the file. A kind of league marked off there has no button and no list
  const off = await FJ(`(() => { const r = DL.record.pairs.superflex; r.off = true; OPT.sort = 'list'; render(); const rail = document.querySelector('#rail'), out = { btn: [...rail.querySelectorAll('[data-opt="sort"]')].map(b => b.textContent), next: !!rail.querySelector('[data-dlnext]'), note: rail.querySelector('[data-rknote]').textContent }; delete r.off; render(); out.back = [...document.querySelector('#rail').querySelectorAll('[data-opt="sort"]')].length; return out; })()`);
  ok("a kind of league the file marks off: no Draft list button, no \"Take next\", a saved choice of it says why; with the mark gone the button is back", off.btn.length === 3 && !off.btn.includes('Draft list') && !off.next && /isn't offered in superflex/.test(off.note) && off.back === 4, JSON.stringify(off));
  ok('no page errors, no NaN / undefined', !errs.length && !BAD.test(await fev(`document.body.innerText`)), errs.join(' | ')); MODE.draft = false; PICKS = []; await ctx.close(); }
{ const { ctx, page, errs, fev, FJ, fr, ready } = await open(390); await FJ(STATE); await fr.evaluate(() => { document.querySelector('[data-dbsub="avail"]').click(); }); await sleep(400);   // on a phone the list is behind "Best left"
  await fev(`(OPT.more = false, render(), true)`); const w = await fr.evaluate(() => { const r = document.querySelector('#rail'), W = document.documentElement.clientWidth; return { tall: r.getBoundingClientRect().height, sw: document.documentElement.scrollWidth, W, over: [...r.querySelectorAll('*')].filter(e => !e.parentElement.closest('.truncate') && e.getBoundingClientRect().right > W + 0.5).length, btn: [...r.querySelectorAll('[data-opt="sort"]')].map(b => b.textContent) }; });
  ok(`phone: nothing in Best available runs past the edge (${w.W} px wide, ${Math.round(w.tall)} px tall on screen); four sorts: ${w.btn.join(', ')}`, ready && w.tall > 600 && w.sw <= w.W && w.over === 0 && w.btn.length === 4, JSON.stringify(w)); if (process.env.SHOT) await (await fr.$('#rail')).screenshot({ path: process.env.SHOT }); ok('phone: no page errors', !errs.length, errs.join(' | ')); await ctx.close(); }
MODE.nofile = true;
{ const { ctx, errs, FJ, ready } = await open(1280), st = await FJ(STATE); ok("no data file: the market order, no next line, and the note says it hasn't loaded", ready && eq0(st.rows, st.avail) && !st.next && /hasn't loaded, so this is the market order/.test(st.note) && !errs.length, JSON.stringify([st.note, st.rows.slice(0, 3), st.avail.slice(0, 3)])); await ctx.close(); }
function eq0(a, b) { return JSON.stringify(a) === JSON.stringify(b.slice(0, a.length)) && a.length > 20; }
console.log(`\n${pass} passed, ${fail} failed`); await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
