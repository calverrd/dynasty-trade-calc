// J158 (PLAN.md): one_odds/odds.mjs and first_chance/places.mjs on leagues of 15 or more teams and leagues with divisions, by the code the page runs. usage: [PART=0/3] node run.mjs LEAGUES.json.gz MEN.json ODDS.jsonl PRICES.jsonl
// N is the League tab itself from Week 4 on (index.html playoffModel with the redraft engine's strengths, asOf.X), D the same tab on its older weights fed the same lineups, D0 without lineups, R records alone; the engine is this worktree's redraft/assets/js/engines.
// The truth in both files is the overall table at the end of the regular season: divisions only say who plays whom there. Who made a division league's bracket is lab.py's own count.
import fs from 'node:fs'; import vm from 'node:vm'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), E = path.join(ROOT, 'redraft/assets/js/engines/'), [A, B, O1, O2] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js'), page = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const core = loadCore(page), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), N = 2000, CUTS = [1, 2, 3, 4, 6, 8, 10, 12], odds = fs.createWriteStream(O1), prices = fs.createWriteStream(O2);
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] };
// the page's own price line, on KTC's superflex prices for 2027 picks saved Dec 24 2026
const grab = (re, s = page) => { const m = s.match(re); if (!m) throw new Error(`not on the page: ${re}`); return m[0]; }, fn = n => grab(new RegExp(`    function ${n}\\([\\s\\S]*?\\n    }`)), box = {};
vm.runInNewContext(`${[/const TIER_FRAC = .*/, /const ORD = .*/, /const cap = .*/].map(r => grab(r)).join('\n')}\n${['parsePickName', 'buildPickTable', 'anchorValue', 'pickValueFrom'].map(fn).join('\n')}\nout.tab = buildPickTable; out.at = pickValueFrom;`, { out: box, Math });
const KTC = Object.values(JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/prices-2026-12-24/ktc.json'), 'utf8')).players).filter(p => p.position === 'RDP').map(p => [p.playerName, p.superflexValues.value]), TAB = box.tab(KTC);
const price = (slot, n) => box.at(TAB, 2027, 1, slot, n), FINAL = Math.round(TAB[2027][1][0][1] * Number(grab(/const FIRST_PICK = ([\d.]+)/).split('= ')[1])), worth = (slot, n) => (slot === 1 ? FINAL : price(slot, n));
const [PART, OF] = (process.env.PART || '0/1').split('/').map(Number); let far = 0;
LG.forEach((L, li) => {
  if (li % OF !== PART) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), n = ks.length, c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const rows = (k, end) => L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k || end ? t[2] : 0 })));      // a later week's scores are blank
  const inp = (k, wn, end) => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: 0, playoffReseed: false, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: 0, div: 0, rid: Number(x.slice(1)) }])), winNow: wn, rules: null, data: { weeks: rows(k, end), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  const order = r => [...ks].sort((a, b) => r.w[a] - r.w[b] || r.pf[a] - r.pf[b]), last = order(core.records(inp(regEnd, {}, true), regEnd)), made = new Set(last.slice(n - L.p)), what = { lg: li, s: L.season, kind: L.kind, n, p: L.p, divs: L.divs };
  for (const k of CUTS) {
    const men = MEN[`${L.season}-${k}`]; if (k >= regEnd || (k > 3 && !men)) continue;
    const rec = core.records(inp(k, {}), k), now = order(rec), squad = Object.fromEntries(L.weeks[k - 1].map(t => [`t${t[0]}`, t[3]])), games = k * (L.median ? 2 : 1);
    const state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })),
      matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: i < k ? t[2] : 0 }))) };
    let str = null;
    if (k > 3) {
      const val = id => { const m = men[id]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; }, owned = new Set(Object.values(squad).flat()), line = {};
      for (const p of EL.SUPER_FLEX) line[p] = Object.keys(men).filter(i => men[i][0] === p && !owned.has(i)).map(i => val(i).value).sort((a, b) => b - a)[2] || 0;
      const over = id => { const v = val(id); return v && { pos: v.pos, value: Math.max(0, v.value - line[v.pos]) }; }, best = f => Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], f, slots, null).total])), wn = best(over), asOf = { G: k, w: rec.w, pf: rec.pf, N }; str = best(val);
      const X = { now: str, sc: M.withStrength(M.teamScoring(state), str) }, x = inp(k, wn), D = core({ ...x, asOf }), D0 = core({ ...inp(k, {}), asOf }), T = core({ ...x, asOf: { ...asOf, X } }), even = core.sim(x, D, new Float64Array(n).fill(D.mean)).po; if (!T.X || D.X) throw new Error('the page did not take the strengths');
      const o = M.playoffOdds(state, { sims: N, strength: str }); ks.forEach((t, i) => { far = Math.max(far, Math.abs(T.base.po[i] / 100 - o.odds[t].playoff)); odds.write(JSON.stringify({ ...what, k, left: regEnd - k, D: D.base.po[i] / 100, D0: D0.base.po[i] / 100, R: even[i] / 100, N: T.base.po[i] / 100, P: o.odds[t].playoff, made: +made.has(t) }) + '\n'); });
    }
    const o = M.playoffOdds(state, { sims: N, strength: str }); if (o.status !== 'simulated' || !!o.roster !== k > 3) throw new Error(`league ${li} week ${k}: ${o.status}`);
    ks.forEach(t => { const q = o.odds[t], s = now.indexOf(t) + 1, z = last.indexOf(t) + 1, at = [...q.at].reverse(), sum = at.reduce((a, b) => a + b, 0); if (Math.abs(sum - 1) > 1e-9) throw new Error(`league ${li} week ${k}: the places add up to ${sum}`);
      prices.write(JSON.stringify({ ...what, k, left: regEnd - k, now: s, fin: z, S: price(s, n), A: price(n + 1 - q.avgSeed, n), E: at.reduce((a, p, i) => a + p * worth(i + 1, n), 0), T: worth(z, n), at: at.map(p => +p.toFixed(4)) }) + '\n'); });
  }
});
odds.end(); prices.end(); console.log('done; the League tab and the engine are at most', (100 * far).toFixed(1), 'points apart on a team');
