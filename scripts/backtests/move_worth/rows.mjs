// J148 (PLAN.md): each team's lineup by rest-of-season points, with the men it held two weeks earlier and the men it holds now. usage: REDRAFT=<that site's repo> node rows.mjs LEAGUES.json.gz MEN.json OUT.jsonl
import fs from 'node:fs'; import zlib from 'node:zlib';
const E = process.env.REDRAFT.replace(/^~/, process.env.HOME) + '/assets/js/engines/', [A, B, OUT] = process.argv.slice(2), { teamWeek } = await import(E + 'lineup.js'), LG = JSON.parse(zlib.gunzipSync(fs.readFileSync(A))), MEN = JSON.parse(fs.readFileSync(B)), STEP = [[4, 6], [6, 8], [8, 10], [10, 12]];
const EL = { QB: ['QB'], RB: ['RB'], WR: ['WR'], TE: ['TE'], FLEX: ['RB', 'WR', 'TE'], REC_FLEX: ['WR', 'TE'], WRRB_FLEX: ['RB', 'WR'], SUPER_FLEX: ['QB', 'RB', 'WR', 'TE'] }, out = [], avg = a => a.reduce((x, y) => x + y, 0) / a.length;
LG.forEach((L, li) => {
  const end = L.weeks.length, c = {}; L.slots.forEach(s => { if (EL[s]) c[s] = (c[s] || 0) + 1; }); const slots = Object.entries(c).map(([slot, count]) => ({ slot, count, eligible: EL[slot] })), ids = L.weeks[0].map(t => t[0]);
  const over = (a, b) => { const ms = L.weeks.slice(a, b).map(w => avg(w.map(t => t[2]))); return Object.fromEntries(ids.map(r => [r, avg(L.weeks.slice(a, b).map((w, i) => w.find(t => t[0] === r)[2] - ms[i]))])); };      // points above the league's own average of the same weeks
  for (const [k0, k] of STEP) {
    const men = MEN[`${L.season}-${k}`]; if (!men || k >= end) continue;
    const val = id => { const m = men[id]; return m ? { pos: m[0], value: Math.max(0, m[1] + (L.rec - 1 + (m[0] === 'TE' ? L.tep : 0)) * m[2] + (L.ptd - 4) * m[3]) } : null; }, held = w => Object.fromEntries(L.weeks[w - 1].map(t => [t[0], t[3]])), was = held(k0), now = held(k), best = f => Object.fromEntries(ids.map(r => [r, teamWeek(f(r), val, slots, null).total]));
    const from = {}; ids.forEach(r => was[r].forEach(i => { from[i] = r; }));
    const came = Object.fromEntries(ids.map(r => [r, now[r].filter(i => from[i] != null && from[i] !== r)])), went = Object.fromEntries(ids.map(r => [r, was[r].filter(i => ids.some(q => q !== r && now[q].includes(i)))]));      // men who went from one team to another
    const s0 = best(r => was[r]), s1 = best(r => now[r]), st = best(r => was[r].filter(i => !went[r].includes(i)).concat(came[r])), m0 = avg(Object.values(s0)), past = over(0, k), next = over(k, end);
    ids.forEach(r => out.push(JSON.stringify({ lg: li, s: L.season, k, left: end - k, past: +past[r].toFixed(3), old: +(s0[r] - m0).toFixed(3), move: +(s1[r] - s0[r]).toFixed(3), trade: +(st[r] - s0[r]).toFixed(3), swap: +(came[r].length > 0 && went[r].length > 0), next: +next[r].toFixed(3) })));
  }
});
fs.writeFileSync(OUT, out.join('\n') + '\n'); console.log(out.length, 'rows');
