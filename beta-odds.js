// The Prospects 2.0 odds, worked out in the page when a pick changes: a pick typed in, or a real one on draft night. Dec 30 2026, owner: "Can I have the option of updating player draft picks as the draft goes on?"
// The weights are data/prospects-beta-fit.json (scripts/backtests/prospects_v3/export_fit.py, whose `work` is the same sums in Python; tests/site/check_beta_odds.mjs holds the two together). Nothing is fit here, and
// a player whose pick and place haven't moved keeps the file's own numbers. Read by prospects.html (Prospects 2.0) and draft-board.html (the draft list).
window.betaOdds = (() => {
  const sig = v => 1 / (1 + Math.exp(-v)), LAST = 262;      // LAST: the longest draft since 1994
  const lin = (F, x) => F.cols.reduce((s, k, i) => s + F.coef[i] * ((x[k] ?? F.fill[i]) - F.mu[i]) / F.sd[i], F.int);
  // the odds at each mark, never rising with the mark. RB: one score, then a curve a mark; the others: a form a mark. A mark nobody has reached is 0
  const chances = (F, x, marks) => { const s = F.score ? lin(F.score, x) : null; let top = 1; return marks.map(k => { const q = F.marks[k], v = !q ? 0 : sig(s != null ? q[0] * s + q[1] : lin(q, x)); return (top = Math.min(top, v)); }); };
  // one player's numbers at a pick, not rounded. who: his inputs that don't move with the pick; rank: his place among the class's receivers (WR only); made: a real pick, not a guess (a back's Day 3 rule fades in for a guess)
  function work(P, who, pick, rank, made) {
    const x = { ...who, lp: Math.log(pick), sq: Math.sqrt(pick), lr: rank == null ? null : Math.log(rank + 2) }, d = P.day3;
    if (d) { const nf = x.nf ?? sig(d.int + d.coef * x.lp), [a, b] = d.ramp; x.nfd3 = nf * (made ? +(pick > d.from) : Math.min(1, Math.max(0, (pick - a) / (b - a)))); }
    const [second, h, top] = chances(P.two, x, P.marks).map(v => 100 * v), six = chances(P.two, x, P.six), q = P.slot;
    return { h, s: Math.max(second, h), t: Math.min(top, h), any: Math.max(100 * chances(P.any, x, [P.marks[1]])[0], h), x: six.reduce((s, v, i) => s + v * (P.six[i] - (i ? P.six[i - 1] : 0)), 0), pb: Math.max(0, lin(P.b2, x)),
      slot: P.bywr ? 100 * chances(q, x, Object.keys(q.marks).map(Number).sort((a, b) => a - b)).pop() : q[Math.min(Math.trunc(pick), q.length) - 1] };
  }
  const down = v => Math.floor((v + 1e-9) * 10) / 10;      // as make_beta_json.py writes them: odds rounded down, so a 34.96% isn't a 35% (Blue Chip)
  const order = (L, by) => new Map([...L].sort(by).map((r, i) => [r, i + 1]));
  // One class at one position with some picks moved. rows: as the page holds them ({ n, pk, h, ... }); at(row): { pick, made } where he goes now, or null for the pick in the file; others: picks of receivers taken who aren't on
  // the list (each takes a place in the class). Back come new rows in the same order; the ones handed in aren't touched. mv: 'pick' his own pick moved, 'rank' only his place among the receivers did, null nothing did
  function move(P, rows, at, others = []) {
    const now = rows.map(r => { const a = at(r); return { r, pick: a ? a.pick : r.pk, made: !!(a && a.made), ed: a ? 1 : 0 }; }), any = now.some(q => q.ed) || others.length;
    if (!any) return rows.map(r => ({ ...r, mv: null }));
    const place = P.bywr ? order([...now, ...others.map(p => ({ pick: p, ed: 0, r: { n: '', dk: 0 } }))], (a, b) => a.pick - b.pick || a.ed - b.ed || a.r.dk - b.r.dk || (a.r.n < b.r.n ? -1 : 1)) : null;      // a tie: the one already there keeps his place
    const out = now.map(q => {
      const { r } = q, rk = place ? place.get(q) : null, who = P.who[r.n], same = q.pick === r.pk && !q.made && (!place || rk === r.rk); if (same || !who) return { ...r, mv: null, lost: !same };      // lost: no inputs for him in the weights file, so his old numbers stay and the page says so
      const o = work(P, who, q.pick, rk, q.made), tier = Object.keys(P.tiers).find(n => o.h >= P.tiers[n]);
      return { ...r, pk: q.pick, was: r.pk, made: q.made, ...(place ? { rk } : {}), h: down(o.h), s: down(o.s), t: down(o.t), any: down(o.any), slot: down(o.slot), pb: Math.round(10 * o.pb) / 10, x: Math.round(100 * o.x) / 100, full: o.x, tier, mv: q.pick !== r.pk || q.made ? 'pick' : 'rank' };
    });
    const us = order(out, (a, b) => (b.full ?? b.x) - (a.full ?? a.x) || b.h - a.h || a.pk - b.pk), dk = order(out, (a, b) => a.pk - b.pk || (a.mv === 'pick') - (b.mv === 'pick') || a.dk - b.dk);
    return out.map(r => { const o = { ...r, us: us.get(r), dk: dk.get(r) }; o.up = o.dk - o.us; delete o.full; return o; });
  }
  return { work, move, chances, LAST };
})();
