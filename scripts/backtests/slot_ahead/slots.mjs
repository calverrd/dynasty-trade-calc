// J146 (PLAN.md): where each team's next first lands: the standings' slot, and the redraft formula's average finish. usage: [PART=0/3] REDRAFT=<that site's repo> node slots.mjs LEAGUES.json.gz MEN.json OUT.jsonl
import fs from 'node:fs'; import vm from 'node:vm'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), E = process.env.REDRAFT.replace(/^~/, process.env.HOME) + '/assets/js/engines/', [A, B, OUT] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js'), page = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const core = loadCore(page), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), N = 2000, CUTS = [1, 2, 3, 4, 6, 8, 10, 12];
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] }, out = fs.createWriteStream(OUT);
// the page's own price line, on KTC's superflex prices for 2027 picks saved Dec 24 2026
const grab = (re, s = page) => { const m = s.match(re); if (!m) throw new Error(`not on the page: ${re}`); return m[0]; }, fn = n => grab(new RegExp(`    function ${n}\\([\\s\\S]*?\\n    }`)), box = {};
vm.runInNewContext(`${[/const TIER_FRAC = .*/, /const ORD = .*/, /const cap = .*/].map(r => grab(r)).join('\n')}\n${['parsePickName', 'buildPickTable', 'anchorValue', 'pickValueFrom'].map(fn).join('\n')}\nout.tab = buildPickTable; out.at = pickValueFrom;`, { out: box, Math });
const KTC = Object.values(JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/prices-2026-12-24/ktc.json'), 'utf8')).players).filter(p => p.position === 'RDP').map(p => [p.playerName, p.superflexValues.value]), TAB = box.tab(KTC);
const price = (rd, slot, n) => box.at(TAB, 2027, rd, slot, n);
const [PART, OF] = (process.env.PART || '0/1').split('/').map(Number);      // a third of the leagues at a time
LG.forEach((L, li) => {
  if (li % OF !== PART) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const rows = (k, end) => L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k || end ? t[2] : 0 })));      // a later week's scores are blank
  const inp = (k, end) => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: 0, div: 0, rid: Number(x.slice(1)) }])), winNow: {}, rules: null, data: { weeks: rows(k, end), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  const order = r => [...ks].sort((a, b) => r.w[a] - r.w[b] || r.pf[a] - r.pf[b]), last = order(core.records(inp(regEnd, true), regEnd)), n = ks.length;      // the page's rule: fewest wins first, then fewest points
  const flat = rd => ks.reduce((a, _, i) => a + price(rd, i + 1, n), 0) / n, F = [flat(1), flat(2)];
  for (const k of CUTS) {
    if (k >= regEnd) continue;
    const men = MEN[`${L.season}-${k}`]; if (k > 3 && !men) continue;
    const val = id => { const m = men[id]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; }, squad = Object.fromEntries(L.weeks[k - 1].map(t => [`t${t[0]}`, t[3]]));
    const str = k > 3 ? Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], val, slots, null).total])) : null, rec = core.records(inp(k), k), now = order(rec), games = k * (L.median ? 2 : 1);
    const state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })), matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: i < k ? t[2] : 0 }))) };
    const o = M.playoffOdds(state, { sims: N, strength: str }); if (o.status !== 'simulated' || !!o.roster !== k > 3) throw new Error(`league ${li} week ${k}: ${o.status}`);
    ks.forEach(t => { const s = now.indexOf(t) + 1, e = n + 1 - o.odds[t].avgSeed, z = last.indexOf(t) + 1, P = x => [1, 2].map(rd => price(rd, x, n)); out.write(JSON.stringify({ lg: li, s: L.season, k, n, p: L.p, left: regEnd - k, now: s, exp: +e.toFixed(3), fin: z, S: P(s), A: P(e), F, T: P(z) }) + '\n'); });
  }
});
out.end();
