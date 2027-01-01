// J161 (PLAN.md): the title chances with a team's edge in the playoffs cut to K of itself, or with one more draw of how good it is by then (L times the season's own), on finished leagues; as title_odds/run.mjs, by the code the page runs.
// usage: [PART=0/2] [OPT='1,0;.8,0;...'] node run.mjs LEAGUES.json.gz MEN.json OUT.jsonl      the first option must be 1,0: it has to come out as the page's own title chance, to the last season
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), E = path.join(ROOT, 'redraft/assets/js/engines/'), [A, B, O1] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(E + 'leagueMath.js'), { teamWeek } = await import(E + 'lineup.js');
// the page's simulator with its bracket played once for every option, on the same seasons and the same luck
const OPT = (process.env.OPT || '1,0;.9,0;.8,0;.7,0;.6,0;.5,0;.4,0;1,.5;1,1;1,1.5;1,2').split(';').map(o => o.split(',').map(Number)), put = (s, a, b) => { if (s.split(a).length !== 2) throw new Error(`not on the page once: ${a.slice(0, 60)}`); return s.replace(a, () => b); };
if (OPT[0].join() !== '1,0') throw new Error('the first option is the page as it is');
let g = 161; const rnd = () => { g = (g + 0x6D2B79F5) | 0; let x = Math.imul(g ^ (g >>> 15), 1 | g); x = (x + Math.imul(x ^ (x >>> 7), 61 | x)) ^ x; return ((x ^ (x >>> 14)) >>> 0) / 4294967296; };
globalThis.J161 = { OPT, late: Float32Array.from({ length: 2000 * 32 }, () => Math.sqrt(-2 * Math.log(1 - rnd())) * Math.cos(2 * Math.PI * rnd())), titles: null };
let page = fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8');
page = put(page, "        // Playoff bracket: higher seed wins a tie. Two-week rounds add both weeks.\n        let wk = 0;", "        const mid = mu.reduce((a, b) => a + b, 0) / n; for (let o = 0; o < J161.OPT.length; o++) { const [K, E] = J161.OPT[o], at = t => mid + K * (mu[t] - mid) + E * sdT * J161.late[i * n + t], title = J161.titles[o];\n        let wk = 0;");
page = put(page, "x += mu[a] + sdW * Zp[bz + a]; y += mu[b] + sdW * Zp[bz + b];", "x += at(a) + sdW * Zp[bz + a]; y += at(b) + sdW * Zp[bz + b];");
page = put(page, "          title[slots[0]]++;\n        }\n      }", "          title[slots[0]]++;\n        } }\n      }");
page = put(page, "      const po = new Float64Array(n), bye", "      J161.titles = J161.OPT.map(() => new Float64Array(n)); const po = new Float64Array(n), bye");
const plain = loadCore(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8')), core = loadCore(page), want = n => { if (n > 32) throw new Error('over 32 teams'); };
const LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), N = 2000, CUTS = [4, 6, 8, 10, 12], out = fs.createWriteStream(O1);
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] }, [PART, OF] = (process.env.PART || '0/1').split('/').map(Number);
LG.forEach((L, li) => {
  if (li % OF !== PART) return;
  const regEnd = L.weeks.length, ks = L.weeks[0].map(t => `t${t[0]}`), n = ks.length, c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] }));
  const rows = (k, end) => L.weeks.map((w, i) => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: i < k || end ? t[2] : 0 })));
  const id = x => Number(x.slice(1)), inp = (k, wn, end) => ({ league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: L.type || 0, playoffReseed: !!L.reseed, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(x => [x, { r: '0-0-0', pf: 0, mpf: 0, div: L.div ? Number(L.div[id(x)]) || 0 : 0, rid: id(x) }])), winNow: wn, rules: null, data: { weeks: rows(k, end), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } });
  const end = core.records(inp(regEnd, {}, true), regEnd), table = [...ks].sort((a, b) => end.w[b] - end.w[a] || end.pf[b] - end.pf[a]);
  for (const k of CUTS) {
    const men = MEN[`${L.season}-${k}`]; if (k >= regEnd || !men) continue;
    const rec = core.records(inp(k, {}), k), squad = Object.fromEntries(L.weeks[k - 1].map(t => [`t${t[0]}`, t[3]])), games = k * (L.median ? 2 : 1);
    const state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })),
      matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: i < k ? t[2] : 0 }))) };
    const val = id => { const m = men[id]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; }, owned = new Set(Object.values(squad).flat()), line = {};
    for (const p of EL.SUPER_FLEX) line[p] = Object.keys(men).filter(i => men[i][0] === p && !owned.has(i)).map(i => val(i).value).sort((a, b) => b - a)[2] || 0;
    const over = id => { const v = val(id); return v && { pos: v.pos, value: Math.max(0, v.value - line[v.pos]) }; }, best = f => Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], f, slots, null).total])), now = best(val), asOf = { G: k, w: rec.w, pf: rec.pf, N }, x = inp(k, best(over));
    want(n); const ask = { ...x, asOf: { ...asOf, X: { now, sc: M.withStrength(M.teamScoring(state), now) } } }, T = core(ask), C = J161.titles.map(v => Array.from(v)), W = C.map(v => v.map(q => q / N)), P = plain(ask), D = plain({ ...x, asOf }), R = plain.sim(x, D, new Float64Array(n).fill(D.mean)); if (!T.X) throw new Error('the page did not take the strengths'); if (!!T.divLead !== !!(L.div && L.div.some(Number))) throw new Error(`league ${li}: the divisions were not read as they are`);
    if (ks.some((_, i) => Math.round(1000 * C[0][i] / N) / 10 !== P.base.title[i])) throw new Error(`league ${li}: option 1,0 is not the page's own title chance`);
    ks.forEach((t, i) => { const p = v => v[i] / 100; out.write(JSON.stringify({ lg: li, kind: L.kind || 'same', divs: L.div ? 1 : 0, s: L.season, n, p: L.p, byes: T.byes, type: L.type || 0, reseed: !!L.reseed, k, t: i, tR: p(R.title), w: W.map(v => v[i]),
      champ: L.champ === undefined ? null : +(L.champ === Number(t.slice(1))), inb: L.field ? +L.field.includes(Number(t.slice(1))) : null, rest: L.byes ? +L.byes.includes(Number(t.slice(1))) : null }) + '\n'); });
  }
});
out.end(); console.log('done');
