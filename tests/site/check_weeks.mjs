// Every week of a season on the player card's Stats tab and in the Stats tab's game log (Dec 29 2026, owner): byes, the games he missed and why, Snap% beside
// points (index.html statsWeeks, statsLead; data/stats/missed from scripts/refresh/build_missed.py, itself tested by check_missed.py).
//   1. the lists, for every player in eight seasons: each week once, his stat lines untouched, one bye a team, an opponent for every game his team played;
//   2. the card at 390 and 1280, on seasons that are over (they don't change): injured reserve, ruled out, a trade across two byes, a game never played, a whole season missed;
//   3. Snap% right after points, on screen at 390 without a swipe, every touchdown column still there and no new one; a season with no snap counts keeps Snap% where it was; the Career table too;
//   4. the Stats tab's log: the whole season, the last four weeks, one week;
//   5. made up: no file for a season, a file that fails, one a week behind, the newest week half played, words with markup in them;
//   6. the Total row, games, PPG and points come from his stat lines alone;
//   7. the words: every reason's label, and men whose case is known (Tom Brady 2016, the 2020 opt-outs, COVID list and practice windows).
// Usage: node tests/site/check_weeks.mjs [repo root]. Env: PW_MODULE, CHROME_PATH, PORT (default 8796).
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8796);
const { chromium } = await import(process.env.PW_MODULE || 'playwright');
let pass = 0, fail = 0;
const ok = (name, cond, detail = '') => { cond ? pass++ : (fail++, console.log(`FAIL ${name}${detail !== '' ? `  [${typeof detail === 'string' ? detail : JSON.stringify(detail)}]` : ''}`)); };
const same = (a, b) => JSON.stringify(a) === JSON.stringify(b);
const J = f => JSON.parse(fs.readFileSync(path.join(ROOT, f), 'utf8')), CUR = J('data/stats/index.json').current;
const CHANGE = {};   // served path -> what to do with the file: a function of its JSON, or null for a 404
const srv = http.createServer((q, r) => {
  const u = decodeURIComponent(q.url.split('?')[0]), f = path.join(ROOT, u === '/' ? '/index.html' : u);
  if (CHANGE[u] === null || !f.startsWith(ROOT) || !fs.existsSync(f) || fs.statSync(f).isDirectory()) { r.writeHead(404); r.end(); return; }
  let b = fs.readFileSync(f);
  if (CHANGE[u]) b = JSON.stringify(CHANGE[u](JSON.parse(b)));
  if (u === '/index.html') b = b.toString('utf8').replace('    function all() {', '    window.__ev = s => eval(s);\n    function all() {');
  r.writeHead(200, { 'content-type': f.endsWith('.html') ? 'text/html' : f.endsWith('.json') ? 'application/json' : f.endsWith('.css') ? 'text/css' : 'text/javascript' }); r.end(b);
}).listen(PORT);
const { L, body: SL } = buildLeague(ROOT);
const browser = await chromium.launch(process.env.CHROME_PATH ? { executablePath: process.env.CHROME_PATH } : {});
async function open(width) {
  const page = await browser.newPage({ viewport: { width, height: 900 } }), errs = [];
  page.on('pageerror', e => errs.push(String(e.message || e).slice(0, 200)));
  await page.addInitScript(([lg]) => { localStorage.setItem('dtv_hub_active_league_v2', lg);
    localStorage.setItem('dtv_hub_leagues_v2', JSON.stringify([{ id: lg, name: 'Test League', numTeams: 12, isSf: true, ppr: 1, tep: 0, rounds: 4, slots: ['QB', 'RB', 'RB', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', 'SUPER_FLEX'], me: 'Team1', qbValMode: 'auto' }])); }, [L]);
  await page.route(/^https?:\/\/(?!localhost)/, route => { const u = new URL(route.request().url());
    if (/cdn\.tailwindcss\.com/.test(u.host)) return route.continue();
    if (/api\.sleeper\.app/.test(u.host)) { const b = SL[u.pathname.replace('/v1', '')]; return route.fulfill({ body: JSON.stringify(b !== undefined ? b : []), contentType: 'application/json' }); }
    return route.fulfill({ body: '' }); });
  await page.goto(`http://localhost:${PORT}/index.html#chart`, { waitUntil: 'domcontentloaded' });
  await page.waitForFunction(() => { try { return window.__ev('P.length > 0 && owners.length >= 12'); } catch (e) { return false; } }, null, { timeout: 40000 });
  const ev = s => page.evaluate(x => window.__ev(x), s);
  await ev('(async () => { await statsLoad(); statsSpanLoad(); return 1; })()');
  const files = async ys => ev(`(async () => { for (const y of ${JSON.stringify(ys)}) { await statsLoad(y); missLoad(y); } for (let i = 0; i < 80 && ${JSON.stringify(ys)}.some(y => y >= MISS_FROM && !MISS[y]); i++) await new Promise(r => setTimeout(r, 50)); return ${JSON.stringify(ys)}.map(y => [y, !!STATS.files[y], !!MISS[y]]); })()`);
  // a card by stats ID: its table, a row an array of cell texts
  const card = async (gid, name, pos, y) => { await ev(`(closePm(), openStatsCard({ gid: '${gid}', name: ${JSON.stringify(name)}, pos: '${pos}', team: '', season: ${y === 'career' ? "'career'" : y} }), 1)`); await page.waitForTimeout(150);
    return page.evaluate(() => { const b = document.getElementById('pmnStatsWrap'); return { text: b.innerText.replace(/\s+/g, ' '), rows: [...b.querySelectorAll('table tr')].map(r => [...r.children].map(c => c.textContent)), span: [...b.querySelectorAll('tr[data-off]')].map(r => r.children[3].colSpan), tips: [...b.querySelectorAll('tr[data-off]')].map(r => r.title), tipAt: Object.fromEntries([...b.querySelectorAll('tr[data-off]')].map(r => [r.children[0].textContent, r.title])) }; }); };
  return { page, ev, errs, files, card };
}
const YS = [1999, 2001, 2008, 2014, 2017, 2022, CUR - 1, CUR];
const want = n => !process.env.ONLY || process.env.ONLY.split(',').includes(String(n));
const G = {};   // name|season -> stats ID, from the files
const gid = (n, y) => (G[`${n}|${y}`] ??= Object.entries(J(`data/stats/${y}.json`).players).find(([, p]) => p.n === n)?.[0]);
try {
  if (want(1)) {
    const S = await open(1280), f = await S.files(YS);
    ok('1. eight seasons load, and the reasons from 2002 on', f.every(([y, a, b]) => a && b === (y >= 2002)), f);
    const r = await S.ev(`(() => { const o = { n: 0, twice: 0, lines: 0, byes: 0, opp: 0, gap: 0, off: 0, lab: {} };
      ${JSON.stringify(YS)}.forEach(y => { const F = STATS.files[y], T = statsTeamWeeks(F); F.players.forEach(pl => { const W = statsWeeks(F, pl.rows, missOf(F, null, pl)); o.n++;
        const ws = W.map(x => x.w); if (new Set(ws).size !== ws.length || ws.some((w, i) => i && w < ws[i - 1])) o.twice++;
        if (JSON.stringify(W.filter(x => x.x).map(x => x.x.w)) !== JSON.stringify(pl.rows.map(x => x.w))) o.lines++;
        if (W.length !== F.weeks) o.gap++;
        const M = missOf(F, null, pl), tms = new Set([...pl.rows.map(x => x.tm), ...((M && M.r) || []).map(x => x[2]).filter(Boolean)]); if (tms.size === 1 && W.filter(x => x.code === 'bye').length > 1) o.byes++;
        W.filter(x => !x.x).forEach(x => { o.off++; o.lab[x.code || '-'] = (o.lab[x.code || '-'] || 0) + 1; if (!['bye', 'nog', 'none', 'off', ''].includes(x.code) && x.opp === '—') o.opp++; }); }); }); return o; })()`);
    ok(`1. ${r.n} player-seasons: each week once, in order`, r.n > 4000 && !r.twice, r); ok('1. his stat lines are all there, and only his', !r.lines, r.lines); ok('1. every week of a finished season has a row', !r.gap, r.gap);
    ok('1. a man on one team all season has one bye at most', !r.byes, r.byes); ok(`1. ${r.off} weeks missed: an opponent wherever his team is known`, r.off > 20000 && !r.opp, r.opp);
    ok('1. every reason turns up (so none is unreachable; "np" and "pk" are only on fullbacks no stat file lists, part 5)', ['ir', 'res', 'pup', 'nfi', 'sus', 'away', 'out', 'ina', 'ns', 'dnp', 'ps', 'none', 'off', 'bye', 'nog', '-'].every(k => r.lab[k] > 0), r.lab);
    // (Dec 31) a game on the field without a stat is a row of the file, in every season with snap counts (2013 on): counted in his games and PPG, 0.0 points and his snap share
    const np = await S.ev(`(() => { const o = { n: 0, bad: [] }, box = ['att', 'car', 'tgt', 'rec']; ${JSON.stringify(YS)}.filter(y => y >= 2013).forEach(y => { const F = STATS.files[y]; F.players.forEach(pl => { const M = missOf(F, null, pl), W = new Map(statsWeeks(F, pl.rows, M).map(x => [x.w, x])); ((M && M.r) || []).filter(r => r[3] === 'np' || r[3] === 'pk').forEach(r => o.bad.push([y, pl.n, r])); pl.rows.filter(r => box.every(k => !Number(r[k])) && Number(r.snp) > 0).forEach(r => { o.n++; const x = W.get(r.w); if (!x || !x.x) o.bad.push([y, pl.n, r.w, x && x.lab]); }); }); }); return { n: o.n, bad: o.bad.slice(0, 5) }; })()`);
    ok(`1. ${np.n} games on the field without a touch, target or throw: each is a game of his, none is a week he missed`, np.n > 5000 && !np.bad.length, np);
    ok('1. no page error', !S.errs.length, S.errs.join(' | ')); await S.page.close();
  }
  if (want(2)) for (const w of [390, 1280]) {
    const S = await open(w), t = `2. ${w}:`; await S.files([2014, 2022, 2024, 2025]);
    const at = (c, wk) => { const r = c.rows.find(x => x[0] === String(wk)); return r ? r.slice(1, 4).join(' ') : ''; };
    const cmc = await S.card(gid('Christian McCaffrey', 2024), 'Christian McCaffrey', 'RB', 2024);
    ok(`${t} McCaffrey 2024: inactive, injured reserve, his bye, then a second stay on injured reserve`, at(cmc, 1) === 'NYJ — Inactive · calf, Achilles' && at(cmc, 2) === 'MIN — IR · calf, Achilles' && at(cmc, 9) === 'BYE — ' && at(cmc, 14) === 'CHI — IR' && cmc.rows.length === 20, cmc.rows.map(r => r.slice(0, 4).join(' ')));
    const da = await S.card(gid('Davante Adams', 2024), 'Davante Adams', 'WR', 2024);
    ok(`${t} Adams 2024, traded: ruled out as a Raider, one bye, the Jets'`, at(da, 4) === 'CLE — Out · hamstring' && at(da, 12) === 'BYE — ' && da.rows.filter(r => r[1] === 'BYE').length === 1 && !/^BYE/.test(at(da, 10)), da.rows.map(r => r.slice(0, 4).join(' ')));
    const jc = await S.card(gid("Ja'Marr Chase", 2022), "Ja'Marr Chase", 'WR', 2022);
    ok(`${t} Chase 2022: the canceled Bills game says so`, at(jc, 10) === 'BYE — ' && at(jc, 17) === '— — No game', [at(jc, 10), at(jc, 17)]);
    const jm = await S.card('00-0033897', 'Joe Mixon', 'RB', 2025);
    ok(`${t} Mixon 2025, no stat line all season: every week, no totals`, /No 2025 regular-season stats/.test(jm.text) && jm.rows.length === 19 && at(jm, 1) === 'LAR — Non-football injury list' && !/Total/.test(jm.text), jm.rows.map(r => r.join(' ')));
    const bc = await S.card(gid('Brandin Cooks', 2025), 'Brandin Cooks', 'WR', 2025), up = b => b.rows.find(x => x[0] === 'Total')[1], gms = J('data/stats/2025.json').players[gid('Brandin Cooks', 2025)].rows.length;
    ok(`${t} Cooks 2025: two games on the field with no stats are games of his with 0 points, and the week he was cut has no opponent`, at(bc, 10) === 'CAR 0.0 50%' && at(bc, 12) === '— — Not on a roster' && /^\w+ 0\.0 36%$/.test(at(bc, 14)) && gms === 15 && up(bc) === '15 G' && !bc.tips.some(x => /leave this game out/.test(x)), bc.rows.map(r => r.slice(0, 4).join(' ')));
    const ro = await S.card(gid('Odell Beckham Jr.', 2014), 'Odell Beckham Jr.', 'WR', 2014);
    ok(`${t} Beckham 2014: inactive with the injury, before 2016`, /^\w+ — (Out|Inactive) · hamstring/.test(at(ro, 1)) && /Through 2016/.test(ro.text), [at(ro, 1), at(ro, 8)]);
    ok(`${t} the reason runs across the other columns`, cmc.span.every(n => n === cmc.rows[0].length - 3), cmc.span); ok(`${t} the tip says which report an injury came from`, cmc.tips.some(x => /Injury report, Week 2: calf, Achilles/.test(x)), cmc.tips.slice(0, 4));
    const box = await S.page.evaluate(() => ({ side: document.documentElement.scrollWidth - innerWidth })); ok(`${t} nothing runs off the side`, box.side <= 0, box);
    ok(`${t} no page error`, !S.errs.length, S.errs.join(' | ')); await S.page.close();
  }
  if (want(3)) for (const w of [390, 1280]) {
    const S = await open(w), t = `3. ${w}:`; await S.files([2005, 2024]);
    for (const [n, pos] of [['A.J. Brown', 'WR'], ['Josh Jacobs', 'RB'], ['Travis Kelce', 'TE'], ['Josh Allen', 'QB']]) {
      const c = await S.card(gid(n, 2024), n, pos, 2024); const tds = { QB: ['Pa TD', 'Ru TD'], RB: ['Ru TD', 'Re TD'], WR: ['Re TD'], TE: ['Re TD'] }[pos]; ok(`${t} ${pos}: Wk, Opp, Pts, Snap%, and touchdowns once each (${tds.join(', ')})`, same(c.rows[0].slice(0, 4), ['Wk', 'Opp', 'Pts', 'Snap%']) && c.rows[0].filter(h => h === 'Snap%').length === 1 && same(c.rows[0].filter(h => /TD$/.test(h)), tds), c.rows[0]);
      const F = J('data/stats/2024.json'), i = k => F.cols.indexOf(k), rows = F.players[gid(n, 2024)].rows, tot = c.rows.at(-1), sum = tds.map(h => String(rows.reduce((s, r) => s + r[i({ 'Pa TD': 'ptd', 'Ru TD': 'rtd', 'Re TD': 'ctd' }[h])], 0)));
      ok(`${t} ${pos}: his touchdowns add up (${sum.join(', ')}), and Snap% is each game's`, same(tds.map(h => tot[c.rows[0].indexOf(h)]), sum) && rows.every(r => c.rows.find(x => x[0] === String(r[i('w')]))[3] === `${Math.round(r[i('snpp')])}%`), tot);
      if (w === 390) { const v = await S.page.evaluate(() => { const b = document.querySelector('#pmnStatsWrap table').parentElement.getBoundingClientRect(); return [...document.querySelectorAll('#pmnStatsWrap thead th')].slice(3, 4).map(x => x.getBoundingClientRect().right <= b.right + 0.5); }); ok(`${t} ${pos}: on screen without a swipe`, v.every(Boolean), v); }
    }
    const old = await S.card(gid('Edgerrin James', 2005), 'Edgerrin James', 'RB', 2005); ok(`${t} 2005, no snap counts: Snap% stays back`, old.rows[0].indexOf('Snap%') > 6, old.rows[0]);
    await S.card(gid('Ja\'Marr Chase', 2022), "Ja'Marr Chase", 'WR', 'career'); await S.page.waitForFunction(() => !/Loading/.test(document.getElementById('pmnStatsWrap').innerText), null, { timeout: 30000 });
    const car = await S.page.evaluate(() => [...document.querySelectorAll('#pmnStatsWrap thead th')].map(x => x.textContent)); ok(`${t} Career: Season, Tm, G, Pts, PPG, Snap%`, same(car.slice(0, 6), ['Season', 'Tm', 'G', 'Pts', 'PPG', 'Snap%']), car);
    ok(`${t} no page error`, !S.errs.length, S.errs.join(' | ')); await S.page.close();
  }
  if (want(4)) for (const w of [390, 1280]) {
    const S = await open(w), t = `4. ${w}:`; await S.files([2024]); const g = gid('Christian McCaffrey', 2024);
    const log = async (view, wk, who = g) => { await ev4(S, view, wk, who); return S.page.evaluate(() => { const T = [...document.querySelectorAll('#stCards table, .st-log table')].find(x => x.offsetWidth); return T ? [...T.querySelectorAll('tr')].map(r => [...r.children].map(c => c.textContent)) : null; }); };
    const all = await log('season'); ok(`${t} the log lists all 18 weeks, Snap% after Pts`, all && all.length === 20 && same(all[0].slice(0, 4), ['Wk', 'Opp', 'Pts', 'Snap%']) && all[2].slice(1, 4).join(' ') === 'MIN — IR · calf, Achilles' && all[9][1] === 'BYE', all && all.map(r => r.slice(0, 4).join(' ')));
    const bp = gid("De'Von Achane", 2024); await log('season', undefined, bp); const opp = await S.page.evaluate(() => { const T = [...document.querySelectorAll('#stCards table, .st-log table')].find(x => x.offsetWidth); return [...T.querySelectorAll('tr')].filter(r => /^\d+$/.test(r.children[0].textContent)).map(r => [r.children[1].textContent, getComputedStyle(r.children[1]).textAlign]); }), card = await S.card(bp, "De'Von Achane", 'RB', 2024);
    ok(`${t} the log's opponents are spelled as the card's (the Rams, a game he played: ${opp[9][0]}) and lined up on one side`, same(opp.map(x => x[0]), card.rows.slice(1, 19).map(r => r[1])) && opp[9][0] === 'LAR' && opp.every(x => x[1] === 'right'), [opp, card.rows.slice(1, 19).map(r => r[1])]);
    await S.page.evaluate(() => window.__ev('closePm()')).catch(() => {});
    const l4 = await log('week', 11); ok(`${t} one week: his line and nothing else`, l4 && l4.length === 3 && l4[1][0] === '11', l4);
    ok(`${t} no page error`, !S.errs.length, S.errs.join(' | ')); await S.page.close();
  }
  if (want(5)) {
    // 2023's reasons can't be read; this season's are a week behind; 2024's carry markup
    CHANGE['/data/stats/missed/2023.json'] = null; CHANGE['/data/stats/missed/2024.json'] = d => { Object.values(d.p).forEach(o => o.r.forEach(r => { if (r[4]) r[4] = '<b id="xx">knee</b>"\''; })); return d; };
    const S = await open(1280); await S.files([1999, 2023, 2024]);
    const a = await S.card(gid('Justin Jefferson', 2023), 'Justin Jefferson', 'WR', 2023), jj = J('data/stats/2023.json').players[gid('Justin Jefferson', 2023)].rows.map(r => r[0]);
    ok('5. a season whose reasons fail to load: every week, byes from the schedule, "No stats" for the rest', a.rows.length === 20 && a.rows.filter(r => r[1] === 'BYE').length === 1 && a.rows.filter(r => r[3] === 'No stats').length === 18 - jj.length - 1, a.rows.map(r => r.slice(0, 4).join(' ')));
    const m = await S.card(gid('Marvin Harrison', 1999), 'Marvin Harrison', 'WR', 1999); ok('5. 1999 has no reasons at all: his 16 games and a bye', m.rows.length === 19 && m.rows.filter(r => r[1] === 'BYE').length === 1, m.rows.map(r => r.slice(0, 2).join(' ')));
    const x = await S.card(gid('Christian McCaffrey', 2024), 'Christian McCaffrey', 'RB', 2024); ok('5. markup in an injury is shown as text', /<b id="xx">/.test(x.rows[1][3]) && !(await S.page.evaluate(() => !!document.getElementById('xx'))) && x.tips[0].includes('"'), x.rows[1]);
    // the newest week, made up on last season's file as if it were still going on
    const h = await S.ev(`(async () => { await statsLoad(${CUR - 1}); const F0 = STATS.files[${CUR - 1}], pl = F0.players.find(p => p.rows.length > 14 && p.rows.every(r => r.w < 18) && new Set(p.rows.map(r => r.tm)).size === 1), tm = pl.rows[0].tm;
      const mk = (final, why) => { const f = { ...F0, final, _tw: null, def: F0.def.filter(r => r.w < 18 || r.tm !== tm), players: F0.players.map(p => ({ ...p, rows: p.rows.filter(r => r.w < 18) })) }; return statsWeeks(f, pl.rows, why && { r: [[18, 18, tm, why, 'knee']] }).filter(o => o.w === 18).map(o => o.code + '|' + o.opp + '|' + o.lab)[0] ?? 'left out'; };
      const g = statsTeamWeeks(F0).get(tm), bye = [...Array(18)].map((_, i) => i + 1).find(w => !g.has(w)), miss5 = { ...F0, final: false, weeks: 12, _tw: null, players: [], def: F0.def.filter(r => r.w <= 12 && !(r.tm === tm && r.w === 2)) };
      const mid = why => statsWeeks(miss5, pl.rows.filter(r => r.w !== 2 && r.w <= 12), why).filter(o => o.w === 2 || o.w === bye).map(o => o.w === 2 ? o.lab || o.opp : 'then ' + (o.opp === 'BYE' ? 'BYE' : o.lab)).join(', ');
      return { none: mk(false, null), ir: mk(false, 'ir'), bye: mk(false, 'bye'), late: mk(false, 'late'), over: mk(true, null), mid: bye <= 12 && bye > 2 ? mid({ r: [[2, 2, tm, 'late'], [bye, bye, tm, 'bye']] }) : 'pick another man' }; })()`);
    ok('5. season going on, his team not in the newest week, nothing in the reason file about it: no row, never a guessed bye', h.none === 'left out' && h.ir === 'left out', h); ok('5. ... the reason file says bye: BYE, and an injury never shows on it', h.bye === 'bye|BYE|', h);
    ok('5. ... a game whose stats are not in: it says so', h.late === 'late|—|Stats not in yet', h); ok('5. ... in a season that is over a second week off reads "No game"', h.over === 'nog|—|No game', h);
    ok('5. a game missing earlier in the season is not his bye, and his bye still is', h.mid === 'Stats not in yet, then BYE', h);
    // no reason file and two teams: the week between them is the bye of the one that was off, or no team at all
    const tw = await S.ev(`(() => { const F = STATS.files[2024], T = statsTeamWeeks(F), off = t => [...Array(18)].map((_, i) => i + 1).find(w => !T.get(t).has(w)), row = (t, w) => ({ w, tm: t, opp: T.get(t).get(w) }), b = off('NYJ'), a = off('LV'), at = (rows, w) => { const o = statsWeeks(F, rows, null).find(x => x.w === w); return o.opp + '|' + o.lab; };
      return { second: at([row('LV', b - 1), row('NYJ', b + 1)], b), first: at([row('LV', a - 1), row('NYJ', a + 1)], a), neither: at([row('LV', 3), row('NYJ', 5)], 4), same: at([row('LV', 3), row('LV', 5)], 4), opp: T.get('LV').get(4) }; })()`);
    ok('5. two teams and no reason file: either bye is a bye, and between them he has no opponent', tw.second === 'BYE|' && tw.first === 'BYE|' && tw.neither === '—|No stats' && tw.same === `${tw.opp}|No stats`, tw);
    const st = await S.ev(`(() => { const F = STATS.files[2024], p = F.players.find(x => x.n === 'Christian McCaffrey'), M = { r: [[1, 3, 'SF', 'bye'], [5, 5, 'XX', 'ir'], [6, 6, 'SF', 'zzz'], [7, 7, 'SF', 'pk', 31], [8, 8, 'SF', 'np', '<i>9']] }; return statsWeeks(F, p.rows, M).filter(o => !o.x).map(o => [o.w, o.code, o.opp, o.lab].join('|')); })()`);
    ok('5. a reason file that disagrees with the schedule: the schedule wins, an unknown team or code does no harm', st[0] === '1||NYJ|No stats' && st.includes('5|ir|—|IR') && st.includes('6|zzz|SEA|No stats') && st.includes('7|pk|KC|Played 31% of snaps, stats not kept here') && st.includes('8|np|DAL|Played 0% of snaps, no stats') && st.includes('9|bye|BYE|'), st);
    // (Dec 31) Sleeper's own key for a touchdown on his own team's fumble: Trey McBride, 2024 Week 2
    const fr = await S.ev(`(() => { const F = STATS.files[2024], r = F.players.find(x => x.n === 'Trey McBride').rows.find(x => x.w === 2), sc = { rec: 1, rec_yd: 0.1, fum_rec_td: 6 }, no = { rec: 1, rec_yd: 0.1 }; return [statsPoints(r, 'TE', sc) - statsPoints(r, 'TE', no), statsScoringOf(sc).fum_rec_td, statsScoringGaps(statsScoringOf(sc)), statsPoints({ rec: 1 }, 'TE', sc)]; })()`);
    ok('5. a touchdown on his own team\'s fumble counts in a league that scores it, and a file without it does no harm', Math.abs(fr[0] - 6) < 1e-9 && fr[1] === 6 && !fr[2].length && fr[3] === 1, fr);
    ok('5. no page error', !S.errs.length, S.errs.join(' | ')); await S.page.close(); delete CHANGE['/data/stats/missed/2023.json']; delete CHANGE['/data/stats/missed/2024.json'];
  }
  if (want(6)) {
    const S = await open(1280); await S.files([2024]);
    const r = await S.ev(`(() => { const F = STATS.files[2024], { sc } = statsScoringNow(), bad = []; let n = 0; F.players.filter((p, i) => i % 9 === 0).forEach(pl => { openStatsCard({ gid: pl.gid, name: pl.n, pos: pl.pos, team: '', season: 2024 }); const b = document.getElementById('pmnStatsWrap'), t = [...b.querySelectorAll('tbody tr')].at(-1), a = statsAgg(pl, pl.rows, sc, pl.pos); n++;
      const got = [...t.children].slice(1, 4).map(x => x.textContent), exp = [pl.rows.length + ' G', statsFmt('pts', a.pts), statsFmt('snpp', a.snpp)]; if (JSON.stringify(got) !== JSON.stringify(exp) || b.querySelectorAll('tbody tr').length !== 19) bad.push([pl.n, got, exp]); }); closePm(); return { n, bad: bad.slice(0, 3) }; })()`);
    ok(`6. ${r.n} cards: games, points and Snap% in the Total row are his stat lines' alone`, r.n > 50 && !r.bad.length, r.bad); ok('6. no page error', !S.errs.length, S.errs.join(' | ')); await S.page.close();
  }
  if (want(7)) {   // the words themselves: a reason said wrong is a wrong fact about a man (Fable's checks, Dec 29)
    const S = await open(1280); await S.files([2016, 2017, 2020]); const at = (c, wk) => (c.rows.find(x => x[0] === String(wk)) || [])[3], tip = (c, wk) => c.tipAt[wk] || '';
    const WORDS = { ir: 'IR', res: 'Reserve list', pup: 'PUP list', nfi: 'Non-football injury list', cov: 'COVID list', opt: 'Opted out', sus: 'Suspended', ex: 'Exempt list', away: 'Not with the team', out: 'Out', ina: 'Inactive', np: 'no stats', pk: 'stats not kept here', ns: 'No offensive snaps', dnp: 'Did not play', ps: 'Practice squad', none: 'Not on a roster', off: 'Not on the active roster', bye: '', nog: 'No game', late: 'Stats not in yet', '': 'No stats' };
    const got = await S.ev('Object.fromEntries(Object.entries(MISS_LAB).map(([k, v]) => [k, v[0]]))'); ok('7. every reason, in these words', same(got, WORDS), got);
    const tips = await S.ev('Object.fromEntries(Object.entries(MISS_LAB).map(([k, v]) => [k, v[1]]))'); ok('7. the tips say only what the files do: off is not "cut", no snaps is not "inactive"', /doesn’t have him this week/.test(tips.off) && !/^Cut/.test(tips.off) && /^Cut/.test(tips.none) && /active roster, no snaps on offense/.test(tips.ns) && /doesn’t say if he was active/.test(tips.dnp) && /doesn’t say which/.test(tips.res), tips);
    const P7 = [['Tom Brady', 'QB', 2016, 2, 'Not on the active roster'], ["Le'Veon Bell", 'RB', 2016, 1, 'Not on the active roster'], ['Damien Williams', 'RB', 2020, 3, 'Opted out'], ['Cam Newton', 'QB', 2020, 4, 'COVID list'], ['Corey Davis', 'WR', 2020, 5, 'COVID list'], ['Denzel Mims', 'WR', 2020, 6, 'Reserve list'], ['Marcus Mariota', 'QB', 2020, 4, 'Reserve list']];
    for (const [n, pos, y, wk, w] of P7) { const id = gid(n, y) || Object.entries(J(`data/stats/missed/${y}.json`).p).find(([, p]) => p.n === n)?.[0], c = await S.card(id, n, pos, y); ok(`7. ${n} ${y}, Week ${wk}: ${w}`, String(at(c, wk)).split(' · ')[0] === w && tip(c, wk).length > 5, [at(c, wk), tip(c, wk)]); }
    // a current player's card: a season he missed whole has its button, before his last stat line (Aiyuk's 2025) or before his first one (McCarthy's 2024, his draft class); a past player's seasons are the ones he's in
    for (const [n, y, w, says] of [['Brandon Aiyuk', 2025, 1, /^(PUP list|Not with the team|Reserve list|Non-football)/], ['J.J. McCarthy', 2024, 1, /^(IR|Reserve list)/]]) {
      const pills = await S.ev(`(async () => { const p = P.find(x => x && x.name === ${JSON.stringify(n)}); if (!p) return null; st.pm = null; openPlayerModal(p.id); st.pm.tab = 'stats'; st.pm.season = null; await statsLoad(STATS.index.current); for (let i = 0; i < 60 && !STATS.span; i++) await new Promise(r => setTimeout(r, 50)); renderPmStats(pmCurrent()); return [...document.querySelectorAll('#pmnStatsWrap [data-pmseason]')].map(b => b.dataset.pmseason); })()`);
      await S.files([y]); const t = await S.ev(`(async () => { st.pm.season = ${y}; renderPmStats(pmCurrent()); await new Promise(r => setTimeout(r, 200)); return [...document.querySelectorAll('#pmnStatsWrap tbody tr')].map(r => [...r.children].map(c => c.textContent)); })()`), last = J('data/stats/index.json').seasons.map(x => x.season).filter(x => x <= CUR && x >= y).length;
      ok(`7. ${n}: a button for ${y}, which he missed whole, and why in it`, pills && pills.includes(String(y)) && pills.includes(String(CUR)) && t.length === 18 && says.test((t[w - 1] || [])[3]), [pills, t.slice(0, 3)]); ok(`7. ${n}: every season from his draft class on, once, and none before it`, new Set(pills).size === pills.length && pills.filter(x => +x >= y).length >= last, pills); }
    const past = await S.ev(`(() => { closePm(); openStatsCard({ gid: ${JSON.stringify('00-0019596')}, name: 'Tom Brady', pos: 'QB', team: '', season: 2016 }); return [...document.querySelectorAll('#pmnStatsWrap [data-pmseason]')].map(b => b.dataset.pmseason); })()`); ok('7. a past player: the seasons he played, 2000 to 2022, none since', past.includes('2022') && !past.includes('2023') && !past.includes(String(CUR)), past);
    const f16 = await S.card(gid('Tom Brady', 2016), 'Tom Brady', 'QB', 2016), f17 = await S.card(gid('Odell Beckham Jr.', 2017), 'Odell Beckham Jr.', 'WR', 2017); ok('7. the note about old rosters is there through 2016 and not in 2017', /Through 2016 those rosters leave out/.test(f16.text) && !/Through 2016/.test(f17.text) && /nflverse’s rosters and injury reports/.test(f17.text));
    const nt = await S.ev(`(() => { const y = 2017, on = [{ w: 1, code: 'np' }, { w: 2, code: 'bye' }], x = [statsOffNote(y, on), statsOffNote(y, [...on, { w: 3, code: 'ir' }]), statsOffNote(1999, [{ w: 3, code: '' }]), statsOffNote(y, [{ w: 1, x: {} }])]; return x.map(t => /Weeks he missed/.test(t)); })()`); ok('7. the note is there for a week he missed, and not for one he played, a bye, or a season with no reason file', same(nt, [false, true, false, false]), nt);
    ok('7. no page error', !S.errs.length, S.errs.join(' | ')); await S.page.close();
  }
} catch (e) { ok('runs to the end', false, e.stack || e.message); }
async function ev4(S, view, wk, g) { await S.ev(`(switchTab('stats'), STV.sub = 'players', STV.season = 2024, STV.view = '${view}', STV.week = ${wk || 1}, STV.pos = 'RB', STV.minG = 1, STV.owner = 'all', STV.ou = 'all', STV.open = '${g}', STV.team = null, STV.n = 400, renderStats(), 1)`); await S.page.waitForTimeout(400);
  for (let i = 0; i < 8 && !(await S.page.evaluate(() => [...document.querySelectorAll('#stCards table, .st-log table')].some(x => x.offsetWidth))); i++) { await S.page.evaluate(() => document.querySelector('[data-statsmore]')?.click()); await S.page.waitForTimeout(150); } }
await browser.close(); srv.close();
console.log(`${pass} passed, ${fail} failed`); process.exit(fail ? 1 : 0);
