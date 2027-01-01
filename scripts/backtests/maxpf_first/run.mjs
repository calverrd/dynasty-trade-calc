// J162 (PLAN.md): a team's next first in a league that drafts by lowest Max PF (the teams out of the playoffs by Max PF, lowest first, then the playoff teams, worst record first): the page's price today and the price by its chances of every slot.
// usage: [PART=0/2] node run.mjs MAXES.json.gz MEN.json OUT.jsonl
import fs from 'node:fs'; import zlib from 'node:zlib'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), E = path.join(ROOT, 'redraft/assets/js/engines/'), [A, B, O] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js'), page = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const core = loadCore(page), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), N = 2000, CUTS = [1, 2, 3, 4, 6, 8, 10, 12], GAP = (process.env.GAP || '10').split(',').map(Number), out = fs.createWriteStream(O), [PART, OF] = (process.env.PART || '0/1').split('/').map(Number);   // GAP: N350
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] };
// the page's own price line, on KTC's superflex prices for 2027 picks saved Dec 24 2026, and its own way to a playoff field (each division's best in)
const grab = (re, s = page) => { const m = s.match(re); if (!m) throw new Error(`not on the page: ${re}`); return m[0]; }, fn = n => grab(new RegExp(`    function ${n}\\([\\s\\S]*?\\n    }`)), box = {};
vm.runInNewContext(`${[/const TIER_FRAC = .*/, /const ORD = .*/, /const cap = .*/].map(r => grab(r)).join('\n')}\n${['parsePickName', 'buildPickTable', 'anchorValue', 'pickValueFrom', 'playoffSeeds'].map(fn).join('\n')}\nout.tab = buildPickTable; out.at = pickValueFrom; out.seeds = playoffSeeds;`, { out: box, Math, Set });
const TAB = box.tab(Object.values(JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/prices-2026-12-24/ktc.json'), 'utf8')).players).filter(p => p.position === 'RDP').map(p => [p.playerName, p.superflexValues.value]));
const price = (slot, n) => box.at(TAB, 2027, 1, slot, n), FINAL = Math.round(TAB[2027][1][0][1] * Number(grab(/const FIRST_PICK = ([\d.]+)/).split('= ')[1])), worth = (slot, n) => (slot === 1 ? FINAL : price(slot, n)), sum = a => a.reduce((x, y) => x + y, 0);
LG.forEach((L, li) => {
  if (li % OF !== PART) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), n = ks.length, id = x => Number(x.slice(1)), c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const inp = k => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: 0, playoffReseed: false, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: 0, div: 0, rid: id(x) }])), winNow: {}, rules: null, data: { weeks: L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k ? t[2] : 0 }))), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  const col = L.weeks.map(w => Object.fromEntries(w.map((t, j) => [`t${t[0]}`, j]))), maxTo = k => Object.fromEntries(ks.map(t => [t, sum(L.max.slice(0, k).map((m, i) => m[col[i][t]]))]));
  const div = Object.fromEntries(ks.map(t => [t, L.div ? Number(L.div[id(t)]) || 0 : 0])), best = r => [...ks].sort((a, b) => r.w[b] - r.w[a] || r.pf[b] - r.pf[a]);
  // a table (best first) and every team's Max PF -> the draft, the first pick first. inn: the real playoff teams, once they're known
  const draft = (table, mp, real) => { const f = new Set(real || box.seeds(table, L.p, null, div, null, true)); return [...table.filter(t => !f.has(t)).sort((a, b) => mp[a] - mp[b]), ...table.filter(t => f.has(t)).reverse()]; };
  const last = draft(best(core.records(inp(regEnd), regEnd)), maxTo(regEnd), L.div && L.field && L.field.length === L.p ? L.field.map(t => `t${t}`) : null);
  for (const k of CUTS) {
    const men = MEN[`${L.season}-${k}`]; if (k >= regEnd || (k > 3 && !men)) continue;
    const rec = core.records(inp(k), k), mp = maxTo(k), now = draft(best(rec), mp), squad = Object.fromEntries(L.weeks[k - 1].map((t, j) => [`t${t[0]}`, L.squads[k][j]])), games = k * (L.median ? 2 : 1), left = regEnd - k, val = i => { const m = men[i]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; };
    const state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })),
      matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: i < k ? t[2] : 0 }))) };
    // what a team leaves on the bench a week, so far; what's left of a season keeps k / (k + GAP) of its distance from the league's
    const gap = Object.fromEntries(ks.map(t => [t, (mp[t] - rec.pf[t]) / k])), mid = sum(ks.map(t => gap[t])) / n, more = GAP.map(G => Object.fromEntries(ks.map(t => [t, left * (mid + k / (k + G) * (gap[t] - mid))]))), F = GAP.map(() => Object.fromEntries(ks.map(t => [t, new Float64Array(n)]))); let sims = 0;
    const way = (table, cur) => { sims++; let first; GAP.forEach((_, j) => { const d = draft(table, Object.fromEntries(ks.map(t => [t, mp[t] + cur[t].pf - rec.pf[t] + more[j][t]]))); d.forEach((t, i) => { F[j][t][i]++; }); first = first || d; }); return first; };
    const o = M.playoffOdds(state, { sims: N, strength: k > 3 ? Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], val, slots, null).total])) : null, draft: way }); if (o.status !== 'simulated' || sims !== N) throw new Error(`league ${li} week ${k}: ${o.status} ${sims}`);
    const by = a => a.reduce((x, p, i) => x + p * worth(i + 1, n), 0), at = a => a.reduce((x, p, i) => x + p * (i + 1), 0);
    ks.forEach(t => { const s = now.indexOf(t) + 1, z = last.indexOf(t) + 1, q = F.map(f => Array.from(f[t], v => v / N)); out.write(JSON.stringify({ lg: li, s: L.season, kind: L.kind || 'same', n, p: L.p, k, left, now: s, fin: z, S: price(s, n), L: worth(s, n), A: price(at(q[0]), n), E: by(q[0]), more: q.slice(1).map(by), T: worth(z, n), at: q[0].map(p => +p.toFixed(4)) }) + '\n'); });
  }
});
out.end(); console.log('done');
