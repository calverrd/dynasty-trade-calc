// J158, after Fable's check 42 (Jan 1 2027; a reading, no form is picked from it): in leagues with divisions, this year's first by the chances of the slot the team really gets (the teams that miss the playoffs worst record
// first, then the playoff teams, each division's best among them) and by the chances of its place in the overall table, as J158 graded. The truth is the slot with the league's real playoff teams last.
// usage: [PART=0/2] node slots.mjs LEAGUES.json.gz MEN.json OUT.jsonl; then python3 slots.py OUT.jsonl[,...]
import fs from 'node:fs'; import zlib from 'node:zlib'; import vm from 'node:vm'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), E = path.join(ROOT, 'redraft/assets/js/engines/'), [A, B, O] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js'), page = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
const core = loadCore(page), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), N = 2000, CUTS = [1, 2, 3, 4, 6, 8, 10, 12], out = fs.createWriteStream(O), [PART, OF] = (process.env.PART || '0/1').split('/').map(Number);
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] };
// the page's own price line and its own way from a table to a draft (draftOf; draftByTable when this was read, with its T and playoffFieldSize), on KTC's superflex prices for 2027 picks saved Dec 24 2026
const grab = (re, s = page) => { const m = s.match(re); if (!m) throw new Error(`not on the page: ${re}`); return m[0]; }, fn = n => grab(new RegExp(`    function ${n}\\([\\s\\S]*?\\n    }`)), box = {};
vm.runInNewContext(`${[/const TIER_FRAC = .*/, /const ORD = .*/, /const cap = .*/].map(r => grab(r)).join('\n')}\n${['parsePickName', 'buildPickTable', 'anchorValue', 'pickValueFrom', 'draftOf'].map(fn).join('\n')}\nconst playoffSeeds = ${grab(/function playoffSeeds\([\s\S]*?\n    }/)};\nlet T = {}, SPOTS = 6; const playoffFieldSize = () => SPOTS;
out.tab = buildPickTable; out.at = pickValueFrom; out.draft = (div, p) => { T = div; SPOTS = p; return draftOf; };`, { out: box, Math, Set, Object });
const TAB = box.tab(Object.values(JSON.parse(fs.readFileSync(path.join(ROOT, 'tests/site/fixtures/prices-2026-12-24/ktc.json'), 'utf8')).players).filter(p => p.position === 'RDP').map(p => [p.playerName, p.superflexValues.value]));
const price = (slot, n) => box.at(TAB, 2027, 1, slot, n), FINAL = Math.round(TAB[2027][1][0][1] * Number(grab(/const FIRST_PICK = ([\d.]+)/).split('= ')[1])), worth = (slot, n) => (slot === 1 ? FINAL : price(slot, n));
LG.forEach((L, li) => {
  if (li % OF !== PART || !L.div || !L.field || L.field.length !== L.p) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), n = ks.length, id = x => Number(x.slice(1)), c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const inp = k => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: 0, playoffReseed: false, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: 0, div: 0, rid: id(x) }])), winNow: {}, rules: null, data: { weeks: L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k ? t[2] : 0 }))), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  const up = r => [...ks].sort((a, b) => r.w[a] - r.w[b] || r.pf[a] - r.pf[b]), T = up(core.records(inp(regEnd), regEnd)), real = new Set(L.field.map(t => `t${t}`)), last = [...T.filter(t => !real.has(t)), ...T.filter(t => real.has(t))], top = new Set(T.slice(n - L.p)), draft = box.draft(Object.fromEntries(ks.map(t => [t, { div: Number(L.div[id(t)]) || 0 }])), L.p);
  for (const k of CUTS) {
    const men = MEN[`${L.season}-${k}`]; if (k >= regEnd || (k > 3 && !men)) continue;
    const rec = core.records(inp(k), k), now = up(rec), mend = draft([...now].reverse()), squad = Object.fromEntries(L.weeks[k - 1].map(t => [`t${t[0]}`, t[3]])), games = k * (L.median ? 2 : 1), val = i => { const m = men[i]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; };
    const state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })),
      matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: i < k ? t[2] : 0 }))) }, o = M.playoffOdds(state, { sims: N, strength: k > 3 ? Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], val, slots, null).total])) : null, draft });
    const by = a => a.reduce((x, p, i) => x + p * worth(i + 1, n), 0);
    ks.forEach(t => out.write(JSON.stringify({ lg: li, s: L.season, kind: L.kind, n, k, S: price(now.indexOf(t) + 1, n), S2: price(mend.indexOf(t) + 1, n), E: by([...o.odds[t].at].reverse()), F: by(o.odds[t].slot), T: worth(last.indexOf(t) + 1, n), under: +(real.has(t) && !top.has(t)) }) + '\n'));
  }
});
out.end(); console.log('done');
