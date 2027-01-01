// J163 (PLAN.md): each team's title chance on the eve of the playoffs, as each page works it out, by the code the pages run. usage: [PART=0/2] node run.mjs LEAGUES.json.gz MEN.json WEEK.json OUT.jsonl
// This week's games by each page's own win chance on the best lineups by this week's projection; the rounds after by each page's own strengths. D the dynasty page (its older blend: points so far and the lineup), E the redraft page (each team's projected
// lineup), X the strengths both use for the playoff odds from Week 4 on (points so far and the lineup as fitted, and how unsure a team's own strength is), C a coin for every game. N and Y: part 2's form, on the dynasty page and on the redraft page.
import fs from 'node:fs'; import zlib from 'node:zlib'; import path from 'node:path'; import { fileURLToPath } from 'node:url';
const HERE = path.dirname(fileURLToPath(import.meta.url)), ROOT = path.join(HERE, '../../..'), EN = path.join(ROOT, 'redraft/assets/js/engines/'), [A, B, WK, O1] = process.argv.slice(2);
const { loadCore } = await import(path.join(HERE, '../playoff_odds/po_core.mjs')), M = await import(EN + 'leagueMath.js'), { teamWeek } = await import(EN + 'lineup.js');
const core = loadCore(fs.readFileSync(path.join(ROOT, 'index.html'), 'utf8')), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), NOW = JSON.parse(fs.readFileSync(WK)), out = fs.createWriteStream(O1);
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] }, [PART, OF] = (process.env.PART || '0/1').split('/').map(Number), KS = [1, .8, .6, .4, .2, 0], KEPT = .8, why = {};      // KEPT: N351
const cdf = z => { const t = 1 / (1 + 0.2316419 * Math.abs(z)), q = Math.exp(-z * z / 2) / Math.sqrt(2 * Math.PI) * t * (0.31938153 + t * (-0.356563782 + t * (1.781477937 + t * (-1.821255978 + t * 1.330274429)))); return z >= 0 ? 1 - q : q; };
const order = S => { let o = [0]; while (o.length < S) { const m = 2 * o.length - 1; o = o.flatMap(s => [s, m - s]); } return o; };
// the title by every way the bracket can go. p1(a, b) this week, p2 after; seeds: the field, best first; a reseeded league plays best against worst
export function title(seeds, reseed, p1, p2) {
  let S = 1; while (S < seeds.length) S *= 2; const out = Object.fromEntries(seeds.map(t => [t, 0])), sd = Object.fromEntries(seeds.map((t, i) => [t, i]));
  const go = (alive, r, pr) => {      // alive: in bracket order, null where there's nobody
    if (alive.length === 1) { out[alive[0]] += pr; return; }
    const g = []; for (let i = 0; i < alive.length; i += 2) g.push([alive[i], alive[i + 1]]);
    const each = (i, won, q) => {
      if (i === g.length) { let nx = won; if (reseed && nx.length > 1) { const s = [...nx].sort((a, b) => sd[a] - sd[b]); nx = order(s.length).map(j => s[j]); } return go(nx, r + 1, q); }
      const [a, b] = g[i]; if (a == null || b == null) return each(i + 1, [...won, a ?? b], q); const p = (r ? p2 : p1)(a, b); each(i + 1, [...won, a], q * p); each(i + 1, [...won, b], q * (1 - p));
    }; each(0, [], pr);
  }; go(order(S).map(i => seeds[i] ?? null), 0, 1); return out;
}
LG.forEach((L, li) => {
  if (li % OF !== PART) return; const no = x => { why[x] = (why[x] || 0) + 1; };
  const regEnd = L.weeks.length, k = regEnd, men = MEN[`${L.season}-${k}`], wk = NOW[`${L.season}-${k + 1}`]; if (!men || !wk) return no('another first playoff week'); if (L.type) return no('two-week rounds');
  const ks = L.weeks[0].map(t => `t${t[0]}`), n = ks.length, c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] })), dv = Object.fromEntries(ks.map((x, i) => [x, L.div ? L.div[i] : 0]));
  const x = { league: { id: `L${li}`, season: L.season, playoffTeams: L.p, playoffType: 0, playoffReseed: !!L.reseed, median: !!L.median, draftOrder: '' }, owners: ks, T: Object.fromEntries(ks.map(y => [y, { r: '0-0-0', pf: 0, mpf: 0, div: dv[y], rid: Number(y.slice(1)) }])), winNow: {}, rules: null, data: { weeks: L.weeks.map(w => w.map(t => ({ roster_id: t[0], matchup_id: t[1], points: t[2] }))), regEnd, state: { season: String(L.season), season_type: 'regular', week: k + 1 } } };
  const rec = core.records(x, k), table = [...ks].sort((a, b) => rec.w[b] - rec.w[a] || rec.pf[b] - rec.pf[a]), same = (a, b) => a.length === b.length && a.every(t => b.includes(t)), name = t => `t${t}`;
  let seeds = table.slice(0, L.p); if (L.div) { const first = []; table.forEach(t => { if (!first.some(f => dv[f] === dv[t])) first.push(t); }); const f = first.slice(0, L.p), rest = table.filter(t => !f.includes(t)).slice(0, L.p - f.length); seeds = [...f, ...rest]; }
  let S = 1; while (S < L.p) S *= 2; if (!same(seeds, L.field.map(name))) return no('another field'); if (!same(seeds.slice(0, S - L.p), L.byes.map(name))) return no('other byes');
  const squad = Object.fromEntries(L.weeks[k - 1].map(t => [`t${t[0]}`, t[3]])), sc = (m, f) => m && { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) }, best = f => Object.fromEntries(ks.map(t => [t, teamWeek(squad[t], f, slots, null).total]));
  const val = id => sc(men[id]), now = best(id => sc(wk[id])), rest = best(val), owned = new Set(Object.values(squad).flat()), line = {}; for (const p of EL.SUPER_FLEX) line[p] = Object.keys(men).filter(i => men[i][0] === p && !owned.has(i)).map(i => val(i).value).sort((a, b) => b - a)[2] || 0;
  const over = best(id => { const v = val(id); return v && { pos: v.pos, value: Math.max(0, v.value - line[v.pos]) }; }), games = k * (L.median ? 2 : 1);
  const state = { syncedAt: '2020-01-01T00:00:00Z', currentWeek: k + 1, settings: { playoffs: { teams: L.p, startWeek: regEnd + 1, byes: 0, weeks: 0 }, divisions: [], median: !!L.median }, teams: ks.map(t => ({ teamId: t, pf: rec.pf[t], record: { wins: Math.floor(rec.w[t]), ties: rec.w[t] % 1 ? 1 : 0, losses: games - Math.floor(rec.w[t]) - (rec.w[t] % 1 ? 1 : 0) } })), matchups: L.weeks.flatMap((w, i) => w.map(t => ({ week: i + 1, teamId: `t${t[0]}`, matchupId: t[1], points: t[2] }))) };
  const asOf = { G: k, w: rec.w, pf: rec.pf, N: 1 }, D = core({ ...x, winNow: over, asOf }), ix = Object.fromEntries(ks.map((t, i) => [t, i])), XS = M.withStrength(M.teamScoring(state), rest), t0 = ks[0], sdX = Math.hypot(XS[t0].sd, XS[t0].meanSd);
  const mid = f => seeds.reduce((a, t) => a + f(t), 0) / seeds.length, later = { D: [t => D.mu[ix[t]], D.sdG * Math.SQRT2], X: [t => XS[t].mean, sdX * Math.SQRT2] };
  const wD = (a, b) => cdf((now[a] - now[b]) / (D.sd * Math.SQRT2)), wE = (a, b) => M.winChance({ total: now[a], left: now[a] }, { total: now[b], left: now[b] }), E2 = (a, b, K = 1) => { const t = rest[a] + rest[b]; return t > 0 ? cdf(K * (rest[a] - rest[b]) / Math.sqrt(M.WIN_V * t)) : .5; };
  if (!(seeds.every(t => now[t] > 0 && rest[t] > 0))) return no('a team with no projected lineup');
  const o = { D: title(seeds, L.reseed, wD, (a, b) => cdf((later.D[0](a) - later.D[0](b)) / later.D[1])), E: title(seeds, L.reseed, wE, (a, b) => E2(a, b)), C: title(seeds, L.reseed, () => .5, () => .5) };
  KS.forEach(K => { o[`X${K}`] = title(seeds, L.reseed, wD, (a, b) => cdf(K * (later.X[0](a) - later.X[0](b)) / later.X[1])); o[`E${K}`] = title(seeds, L.reseed, wE, (a, b) => E2(a, b, K)); });
  const n2 = (a, b) => cdf(KEPT * (later.X[0](a) - later.X[0](b)) / later.X[1]); o.N = title(seeds, L.reseed, wD, n2); o.Y = title(seeds, L.reseed, wE, n2);      // part 2: each page's own chance this week, one and the same after
  seeds.forEach((t, i) => out.write(JSON.stringify({ lg: li, kind: L.kind || 'same', s: L.season, n, p: L.p, reseed: +!!L.reseed, seed: i + 1, bye: +(i < S - L.p), ...Object.fromEntries(Object.entries(o).map(([m, v]) => [m, Math.round(v[t] * 1e5) / 1e5])), champ: +(L.champ === Number(t.slice(1))) }) + '\n'));
  no('kept');
});
out.end(); console.log(JSON.stringify(why));
