// The trade card's "Ask for this" (Dec 31): on a trade that's a no for you, the pick it names has to do what the words say. Headless Chromium on a made-up league (fixture.mjs), a few hundred made-up trades
// within 30% of even, the page's own functions:
//   A. after a click on the button the card reads what the line promised (Take it or Lean yes), and their side reads as a Pass only when the line says so
//   B. no cheaper pick they own would have done it (each is put in the trade and drawn), and where the line says no single pick does, none does
//   D. a pick already in the deal is never offered again, also when it's set to Early or Late there (one trade in three has one of theirs in it, as Early, Mid or Late)
//   C. the line comes up on the trades it's for, both kinds of line turn up, and no sum ("about +N more value") is left
//   E. "Balance by adding to Side X": every piece offered is one that team owns and doesn't send already, and after a tap the trade reads FAIR; "Closest" comes up only when nothing it owns does that,
//      with the gap it says; without teams the picks offered do the same
//      A man offered doesn't start for that team
//   F. "Copy trade note": it says the other team's lineup gets better, its draft capital grows or your lineup fills a need only when the trade does that (1% of the lineup's redraft value or more; more in picks
//      than they send), on trades with picks both ways
// You are on Side A in one trade and on Side B in the next, and the made-up league has traded picks, men on IR and on the taxi squad (Jan 1 2027, Fable: on Side A only, two planted faults went through)
// Negative control: BASE=1 counts the old line instead (on a tree before Dec 31): the pick it named gave a Take it in about 3 of 10 (scripts/backtests/flip_ask/README.md); A and C fail there.
// Usage: PW_MODULE=<playwright> [CHROME_PATH=<chrome>] OFFLINE=1 [TEAMS=12] [SF=0] [N=6] node tests/site/check_flip_ask.mjs [repo root]
import http from 'http'; import fs from 'fs'; import path from 'path';
import { buildLeague } from './fixture.mjs';

const ROOT = path.resolve(process.argv[2] || '.'), PORT = +(process.env.PORT || 8811), N = +(process.env.N || 6), COUNT = process.env.BASE === '1';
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

async function league(n, sf) {
  const { L, body } = buildLeague(ROOT, { n, sf, rounds: 4, moved: true }), slots = ['QB', 'RB', 'RB', 'WR', 'WR', 'WR', 'TE', 'FLEX', 'FLEX', sf ? 'SUPER_FLEX' : 'FLEX'];
  const saved = [{ id: L, name: 'Test League', numTeams: n, isSf: sf, ppr: 1, tep: 0.5, rounds: 4, slots, me: 'Team1', qbValMode: sf ? 'sf' : '1qb', playoffTeams: 6, playoffWeekStart: 15 }];
  const ctx = await browser.newContext({ viewport: { width: 1280, height: 900 } }), page = await ctx.newPage(), errs = [];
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
  for (let i = 0; i < 150 && !ready; i++) { try { ready = await ev(`activeLeague.id === '${L}' && owners.length === ${n} && P.filter(p => p.pick).length >= ${n * 4}`); } catch (e) { /* */ } if (!ready) await sleep(300); }
  ok(`${n} teams, ${sf ? 'superflex' : '1QB'}: page and made-up league loaded`, ready && !errs.length, errs.join(' | '));
  if (!ready) return [];
  await sleep(1500);   // news, depth and past values land after the first draw
  let out = [];
  for (let i = 1; i <= N; i++) out = out.concat(JSON.parse(await ev(`(() => { try { switchTab('calc'); } catch (e) { /* */ }
    let s = ${i} * 7919 + 13; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, one = a => a[Math.floor(rnd() * a.length)], out = []; let my = 'A', their = 'B';
    const RX = /(Take it|Lean yes|Coin flip|Lean no: counter|Pass)/;
    const read = () => { renderCalc(); const y = document.querySelector('.take-you') || { textContent: '', querySelector: () => null }; const pills = [...document.querySelectorAll('#tradeTake .grid > div > div:first-child > span:last-child')].map(x => x.textContent.trim()).filter(x => RX.test(x));
      const said = (y.textContent.replace(/\\s+/g, ' ').match(/\\): (Take it|Lean yes|Coin flip|Lean no: counter|Pass)\\./) || [])[1]; const [p0, p1] = my === 'B' ? [pills[1], pills[0]] : pills; return { t: y.textContent.replace(/\\s+/g, ' ').trim(), me: p0, same: !said || said === ((p0 || '').match(RX) || [])[1], them: p1, btn: y.querySelector('[data-flipadd]') }; };
    for (let k = 0, tries = 0; k < 40 && tries < 4000; tries++) {
      const a = one(owners), b = one(owners.filter(x => x !== a)), top = o => T[o].ids.map(id => P[id]).filter(p => p && !p.pick && V[p.id] > 1000).sort((x, y) => V[y.id] - V[x.id]).slice(0, 12);
      const ta = top(a), tb = top(b), A = new Set(), B = new Set(), na = 1 + (rnd() < .4), nb = 1 + (rnd() < .4); while (A.size < na) A.add(one(ta).id); while (B.size < nb) B.add(one(tb).id);
      // one trade in three has one of their picks in it already, on its own tier or set to Early or Late
      const base = x => P[x].alt ? P[x].baseId : x; let inDeal = 0;
      if (rnd() < .34) { const pool = [...new Set((T[b].pk || []).map(([x]) => x))].filter(x => V[x] > 1500 && !(P[x].slot > 0)); if (pool.length) { const p0 = one(pool), q = P[p0], tier = one(['E', 'M', 'L']), alt = tier === 'M' ? undefined : PICK_LOOKUP[q.year + '_' + q.rd + '_' + tier]; inDeal = alt === undefined ? p0 : alt; if (B.size > 1) B.delete([...B][0]); B.add(inDeal); } }
      const sum = X => [...X].reduce((t, id) => t + V[id], 0), va = sum(A), vb = sum(B); if (Math.abs(va - vb) > .3 * Math.max(va, vb)) continue;
      k++; [my, their] = k % 2 ? ['A', 'B'] : ['B', 'A']; ME = a; activeLeague.me = a; st['t' + my] = a; st['t' + their] = b; const set = (X, more = []) => [...X, ...more].map(id => ({ id, via: '' })); st[my] = set(A); st[their] = set(B);      // A, a: yours; B, b: theirs, whichever side
      const r0 = read(); if (!r0 || !r0.me) continue;
      const o = { my, t: r0.t, me: r0.me, same: r0.same, old: /flip it to Take it/.test(r0.t), sum: /more value|flip it/.test(r0.t), none: /No single pick they own/.test(r0.t), said: (r0.t.match(/makes it a (Take it|Lean yes) for you/) || [])[1], pass: /Their side then reads as a Pass/.test(r0.t), deal: inDeal ? (P[inDeal].alt ? P[inDeal].tier : 'Mid') : '' };
      const copies = x => (T[b].pk || []).filter(([y]) => y === x).length - (inDeal && base(inDeal) === x ? 1 : 0);   // how many of it they still have to give
      const pks = [...new Set((T[b].pk || []).map(([x]) => x))].filter(x => V[x] > 0 && copies(x) > 0).sort((x, y) => V[x] - V[y]);
      if (r0.btn) { const id = +r0.btn.dataset.flipadd; o.v = V[id]; o.left = copies(id); r0.btn.click(); const r1 = read(); o.me1 = r1 && r1.me; o.them1 = r1 && r1.them; o.side = r0.btn.dataset.flipside === their; o.inTrade = o.side && st[their].some(e => e.id === id) && st[their].length === B.size + 1 && st[my].length === A.size; }
      if (o.said || o.none) { o.all = pks.map(x => { st[my] = set(A); st[their] = set(B, [x]); const r = read(); return [V[x], r && r.me, r && r.them]; }); }
      // the pieces that even it out, on the trade as it stands
      const badge = () => { renderCalc(); return [document.getElementById('verdictBadge').textContent.trim(), +((document.getElementById('verdictHeadline').textContent.match(/\\(([\\d.]+)% ?(?:gap)?\\)/) || [])[1])]; };
      const chips = (A0, B0, tA, tB) => { st.tA = tA; st.tB = tB; st.A = set(A0); st.B = set(B0); const b0 = badge()[0], box = document.getElementById('balanceChips'), closest = /^Closest/.test(box.textContent.trim());
        const list = [...box.querySelectorAll('[data-fix]')].map(x => [x.dataset.fix, +x.dataset.id, +((x.textContent.match(/leaves ([\\d.]+)%/) || [])[1])]), side = b0 === 'FAIR' ? '' : document.getElementById('verdictHeadline').textContent.startsWith((T[tA] ? T[tA].n : 'Side A') + ' wins') ? 'A' : 'B', team = T[side === 'A' ? tA : tB];
        const men1 = team ? new Set(solveLineup(team.ids).filled.map(f => f.id)) : new Set(), left = x => (team.pk || []).filter(([y]) => y === x).length - [...(side === 'A' ? A0 : B0)].filter(y => base(y) === x).length, put = (d, id) => { st.A = set(A0, d === 'A' ? [id] : []); st.B = set(B0, d === 'B' ? [id] : []); return badge(); }, has = id => !team || (P[id].pick ? left(id) > 0 : team.ids.includes(id) && !A0.has(id) && !B0.has(id));
        return { b0, side, closest, list: list.map(([d, id, g]) => { const [b, gap] = put(d, id); return { d, id, g, b, gap, has: has(id), man: !P[id].pick, first: men1.has(id) }; }), could: closest || !list.length ? team && [...new Set([...(team.pk || []).map(([x]) => x).filter(x => left(x) > 0)])].filter(x => V[x] > 0 && !inTradeOnce(x)).some(x => put(side, x)[0] === 'FAIR') : false }; };
      o.even = my === 'A' ? chips(A, B, a, b) : chips(B, A, b, a); if (k % 4 === 0) o.bare = chips(A, B, '', '');
      out.push(o);
    }
    st.A = []; st.B = []; renderCalc(); return JSON.stringify(out); })()`)));
  NOTES.push(...JSON.parse(await ev(`(() => { let s = 4242; const rnd = () => (s = (s * 16807) % 2147483647) / 2147483647, one = a => a[Math.floor(rnd() * a.length)], out = [], pks = o => (T[o].pk || []).map(([x]) => x).filter(x => V[x] > 0);
    for (let k = 0, tries = 0; k < 150 && tries < 9000; tries++) {
      const a = one(owners), b = one(owners.filter(x => x !== a)), top = o => T[o].ids.map(id => P[id]).filter(p => p && !p.pick && V[p.id] > 1000).sort((x, y) => V[y.id] - V[x.id]).slice(0, 14), A = new Set([one(top(a)).id]), B = new Set([one(top(b)).id]); if (rnd() < .6) A.add(one(pks(a))); if (rnd() < .6) B.add(one(pks(b)));
      const sum = X => [...X].reduce((t, id) => t + V[id], 0), va = sum(A), vb = sum(B); if (Math.abs(va - vb) > .12 * Math.max(va, vb)) continue;
      k++; const [my, their] = k % 2 ? ['A', 'B'] : ['B', 'A']; ME = a; activeLeague.me = a; st['t' + my] = a; st['t' + their] = b; st[my] = [...A].map(id => ({ id, via: '' })); st[their] = [...B].map(id => ({ id, via: '' }));
      const now = (o, cut, add) => { const f = L => teamStrength(L, []).NOW || 0, b0 = f(T[o].ids); return (f(T[o].ids.filter(x => !cut.has(x)).concat([...add].filter(x => !P[x].pick))) - b0) / Math.max(b0, 1); }, pv = X => [...X].reduce((t, x) => t + (P[x].pick ? V[x] : 0), 0);
      out.push({ t: buildPitch(), his: now(b, B, A), mine: now(a, A, B), picks: pv(A) - pv(B) });
    }
    st.A = []; st.B = []; renderCalc(); return JSON.stringify(out); })()`)));
  ok(`${n} teams, ${sf ? 'superflex' : '1QB'}: no error while trading`, !errs.length, errs.join(' | '));
  await ctx.close();
  return out;
}
const SHAPES = process.env.TEAMS ? [[+process.env.TEAMS, process.env.SF !== '0']] : [[12, true], [12, false], [24, true]];
let all = []; const NOTES = [];
for (const [n, sf] of SHAPES) all = all.concat((await league(n, sf)).map(o => ({ ...o, tag: `${n}${sf ? 'sf' : '1qb'}` })));
const g = f => all.filter(f), yes = c => c === 'Take it' || c === 'Lean yes', by = (L, f) => JSON.stringify(L.reduce((c, o) => (c[f(o)] = (c[f(o)] || 0) + 1, c), {}));
if (COUNT) {
  const f = g(o => o.old && o.v), l = g(o => !o.old && o.v);
  console.log(`${all.length} trades. "To flip it to Take it, ask for about +N": ${f.length} with a pick to click; the card after the click ${by(f, o => o.me1)}`);
  console.log(`"value sources have you losing": ${l.length} with a pick to click; the card after the click ${by(l, o => o.me1)}`);
}
const said = g(o => o.said), none = g(o => o.none), onB = L => L.filter(o => o.my === 'B').length;
ok(`you on Side B in ${onB(all)} of ${all.length} trades, ${onB(said)} of the ${said.length} with a pick named`, onB(all) > .4 * all.length && onB(said) > 5);
ok(`A. the card reads what the line promised after the click (${said.length} trades: ${by(said, o => o.said)})`, said.length && said.every(o => o.inTrade && o.me1 === o.said), JSON.stringify(said.find(o => o.me1 !== o.said || !o.inTrade)));
ok(`A. their side reads as a Pass after it only when the line says so (${said.filter(o => o.pass).length} of ${said.length})`, said.length && said.every(o => (o.them1 === 'Pass') === o.pass), JSON.stringify(said.find(o => (o.them1 === 'Pass') !== o.pass)));
ok(`A. the sentence and the tile over it give the same call (${all.length} trades)`, all.length && all.every(o => o.same), JSON.stringify(all.find(o => !o.same)));
const dealt = said.filter(o => o.deal), twice = said.filter(o => !(o.left > 0));
ok(`D. a pick already in the deal isn't offered again (${dealt.length} offers with one in it: ${by(dealt, o => o.deal)})`, ['Early', 'Mid', 'Late'].every(t => dealt.some(o => o.deal === t)) && !twice.length, JSON.stringify(twice[0]));
const wrong = said.filter(o => o.all.some(([v, me, them]) => (o.pass ? yes(me) && (v < o.v || them !== 'Pass') : v < o.v && yes(me) && them !== 'Pass')));
ok('B. no cheaper pick they own would have done what the line says', said.length && !wrong.length, JSON.stringify(wrong[0]));
const skip = said.filter(o => !o.pass && o.all.some(([v, me]) => v < o.v && yes(me)));
ok(`B. where a cheaper one makes them Pass, the line says it's the cheapest that doesn't (${skip.length} trades)`, said.every(o => o.pass === !/not a Pass for them/.test(o.t)), JSON.stringify(said.find(o => o.pass === /not a Pass for them/.test(o.t))));
const missed = none.filter(o => o.all.some(([, me]) => yes(me)));
ok(`B. where no single pick does it, none does (${none.length} trades)`, none.length && !missed.length, JSON.stringify(missed[0]));
const E = all.map(o => o.even).filter(x => x && x.b0 !== 'FAIR'), Eb = all.map(o => o.bare).filter(x => x && x.b0 !== 'FAIR'), on = E.filter(x => x.list.length && !x.closest), near = E.filter(x => x.closest), pcs = on.flatMap(x => x.list);
ok(`E. ${pcs.length} pieces on ${on.length} of ${E.length} uneven trades (${pcs.filter(x => x.man).length} of them players): each makes it FAIR`, pcs.length && pcs.some(x => x.man) && pcs.some(x => !x.man) && pcs.every(x => x.b === 'FAIR'), JSON.stringify(on.find(x => x.list.some(c => c.b !== 'FAIR'))));
ok(`E. none of the men offered starts for that team`, on.every(x => x.list.every(c => !c.first)), JSON.stringify(on.find(x => x.list.some(c => c.first))));
ok('E. each is one that team has to give, on the side that is short', [...on, ...near].every(x => x.list.every(c => c.has && c.d === x.side)), JSON.stringify([...on, ...near].find(x => x.list.some(c => !c.has || c.d !== x.side))));
ok(`E. "Closest" (${near.length}) only when no pick of theirs makes it fair, with the gap it says`, near.length && near.every(x => x.list.length === 1 && !x.could && x.list[0].b !== 'FAIR' && Math.abs(x.list[0].g - x.list[0].gap) < .06), JSON.stringify(near.find(x => x.could || x.list.length !== 1 || Math.abs(x.list[0].g - x.list[0].gap) >= .06)));
ok(`E. nothing offered (${E.length - on.length - near.length}): no pick of theirs would do it`, E.filter(x => !x.list.length).every(x => !x.could), JSON.stringify(E.find(x => !x.list.length && x.could)));
ok(`E. without teams (${Eb.length} trades): the picks offered make it FAIR too`, Eb.some(x => x.list.length && !x.closest) && Eb.filter(x => !x.closest).every(x => x.list.every(c => c.b === 'FAIR')), JSON.stringify(Eb.find(x => !x.closest && x.list.some(c => c.b !== 'FAIR'))));
const says = (re, f) => { const L = NOTES.filter(o => re.test(o.t)); return [L.length, L.find(o => !f(o))]; }, F1 = says(/stronger for next season|stretch run|weekly lineup/, o => o.his >= .0099), F2 = says(/draft capital/, o => o.picks > 0), F3 = says(/filling a spot I need/, o => o.mine >= .0099);
ok(`F. ${NOTES.length} trade notes: ${F1[0]} say the other lineup gets better, ${F2[0]} that he gains picks, ${F3[0]} that you fill a need, and each is so`, F1[0] > 20 && F2[0] > 20 && F3[0] > 20 && !F1[1] && !F2[1] && !F3[1], JSON.stringify([F1[1], F2[1], F3[1]]));
const no = g(o => (o.me.startsWith('Lean no') || o.me === 'Pass')), shown = no.filter(o => o.said || o.none);
ok(`C. the line comes up on ${shown.length} of ${no.length} trades that are a no for you, with a pick that leaves them content and with one that doesn't`, shown.length >= .5 * no.length && said.some(o => o.pass) && said.some(o => !o.pass), `${shown.length} of ${no.length}`);
ok('C. no sum is left on the card', all.length && !g(o => o.sum).length, JSON.stringify(g(o => o.sum)[0]));
console.log(`\n${pass} passed, ${fail} failed`);
await browser.close(); srv.close(); process.exit(fail ? 1 : 0);
