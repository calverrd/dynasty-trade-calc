// The Prospects 2.0 odds, worked out in the page when a pick changes: a pick typed in, or a real one on draft night. Dec 30 2026, owner: "Can I have the option of updating player draft picks as the draft goes on?"
// The weights are data/prospects-beta-fit.json (scripts/backtests/prospects_v3/export_fit.py, whose `work` is the same sums in Python; tests/site/check_beta_odds.mjs holds the two together). Nothing is fit here, and
// a player whose pick and place haven't moved keeps the file's own numbers. Read by prospects.html (Prospects 2.0) and draft-board.html (the draft list).
window.betaOdds = (() => {
  const sig = v => 1 / (1 + Math.exp(-v)), LAST = 262;      // LAST: the longest draft since 1994
  const lin = (F, x) => F.cols.reduce((s, k, i) => s + F.coef[i] * ((x[k] ?? F.fill[i]) - F.mu[i]) / F.sd[i], F.int);
  // the odds at each mark, never rising with the mark. RB: one score, then a curve a mark; the others: a form a mark. A mark nobody has reached is 0
  const chances = (F, x, marks) => { const s = F.score ? lin(F.score, x) : null; let top = 1; return marks.map(k => { const q = F.marks[k], v = !q ? 0 : sig(s != null ? q[0] * s + q[1] : lin(q, x)); return (top = Math.min(top, v)); }); };
  // the two strips on his card, six marks each: the marks the page shows elsewhere stay as they are there, the ones around them are held between their neighbours (live_on_b2s.strip)
  const strip = (p, six, pins) => { const at = six.map(k => pins[k]); return p.map((v, i) => at[i] ?? Math.min(Math.max(v, at.slice(i).find(x => x != null) ?? 0), at.slice(0, i).reverse().find(x => x != null) ?? 100)); };
  // his projected points, from his chances at the marks of P.curve (the first: he has a season that counts): the middle of all his outcomes, 0 when he more likely has none, his chance to have one, and the middle if he does (live_on_b2s.project, J130)
  const project = (P, x) => { const p = [...chances(P.two, x, P.curve), 0], at = P.curve.map((k, i) => (i ? k : 0)), m = [...at, at[at.length - 1] + 1];
    const mid = q => { if (p[0] <= q) return 0; const j = p.findIndex((v, i) => i && v <= q); return m[j - 1] + (p[j - 1] - q) / (p[j - 1] - p[j]) * (m[j] - m[j - 1]); }; return { pb: mid(0.5), pl: 100 * p[0], pi: mid(p[0] / 2) }; };
  // one player's numbers at a pick, not rounded. who: his inputs that don't move with the pick; rank: his place among the class's receivers (WR only); made: a real pick, not a guess (a back's Day 3 rule fades in for a guess)
  function work(P, who, pick, rank, made) {
    const x = { ...who, lp: Math.log(pick), sq: Math.sqrt(pick), lr: rank == null ? null : Math.log(rank + 2) }, d = P.day3;
    if (d) { const nf = x.nf ?? sig(d.int + d.coef * x.lp), [a, b] = d.ramp; x.nfd3 = nf * (made ? +(pick > d.from) : Math.min(1, Math.max(0, (pick - a) / (b - a)))); }
    const [second, h, top] = chances(P.two, x, P.marks).map(v => 100 * v), six = chances(P.two, x, P.six), q = P.slot, s = Math.max(second, h), t = Math.min(top, h), any = Math.max(100 * chances(P.any, x, [P.marks[1]])[0], h);
    const b6 = strip(six.map(v => 100 * v), P.six, { [P.marks[0]]: s, [P.marks[1]]: h, [P.marks[2]]: t }), c6 = P.six.every(k => k in P.any.marks) ? strip(chances(P.any, x, P.six).map(v => 100 * v), P.six, { [P.marks[1]]: any }).map((v, i) => Math.max(v, b6[i])) : null;      // null: weights from before the strips, with one "any year" mark
    return { h, s, t, any, b6, c6, x: six.reduce((s, v, i) => s + v * (P.six[i] - (i ? P.six[i - 1] : 0)), 0), ...project(P, x),
      slot: P.bywr ? 100 * chances(q, x, Object.keys(q.marks).map(Number).sort((a, b) => a - b)).pop() : q[Math.min(Math.trunc(pick), q.length) - 1] };
  }
  const down = v => Math.floor((v + 1e-9) * 10) / 10;      // as make_beta_json.py writes them: odds rounded down, so a 34.96% isn't a 35% (Blue Chip)
  const whole = L => L && L.map(v => Math.floor(v + 1e-9));
  const order = (L, by) => new Map([...L].sort(by).map((r, i) => [r, i + 1]));
  // One class at one position with some picks moved. rows: as the page holds them ({ n, pk, h, ... }); at(row): { pick, made } where he goes now, or null for the pick in the file; others: picks of receivers taken who aren't on
  // the list (each takes a place in the class). fewer: someone has left the list, so the places move even if no pick did. Back come new rows in the same order; the ones handed in aren't touched. mv: 'pick' his own pick moved, 'rank' only his place among the receivers did, null nothing did
  // A pick that isn't a whole number from 1 up (blank, 0, text) is no pick: worked out as one, 0 made a 100% hit (Fable, Dec 30)
  const real = p => Number.isInteger(p) && p >= 1;
  function move(P, rows, at, others = [], fewer = false) {
    others = others.filter(real); const now = rows.map(r => { const a0 = at(r), a = a0 && real(a0.pick) ? a0 : null; return { r, pick: a ? a.pick : r.pk, made: !!(a && a.made), ed: !a || a.src === 'wait' ? 0 : a.made ? -1 : 1, a }; }), any = fewer || now.some(q => q.a) || others.length;      // ed: at one number, a real pick comes first, then the one already there, then a what-if
    if (!any) return rows.map(r => ({ ...r, mv: null }));
    const place = P.bywr ? order([...now, ...others.map(p => ({ pick: p, ed: -1, r: { n: '', dk: 0 } }))], (a, b) => a.pick - b.pick || a.ed - b.ed || a.r.dk - b.r.dk || (a.r.n < b.r.n ? -1 : 1)) : null;
    const out = now.map(q => {
      const { r } = q, rk = place ? place.get(q) : null, who = P.who[r.n], same = q.pick === r.pk && !q.made && (!place || rk === r.rk); if (same || !who) return { ...r, ed: q.ed, mv: null, lost: !same };      // lost: no inputs for him in the weights file, so his old numbers stay and the page says so
      const o = work(P, who, q.pick, rk, q.made), tier = Object.keys(P.tiers).find(n => o.h >= P.tiers[n]);
      return { ...r, ed: q.ed, pk: q.pick, was: r.pk, made: q.made, ...(place ? { rk } : {}), h: down(o.h), s: down(o.s), t: down(o.t), any: down(o.any), b6: whole(o.b6), c6: whole(o.c6), slot: down(o.slot), pb: Math.round(10 * o.pb) / 10, pl: down(o.pl), pi: Math.round(10 * o.pi) / 10, x: Math.round(100 * o.x) / 100, full: o.x, tier, mv: q.pick !== r.pk || q.made ? 'pick' : 'rank' };
    });
    // two who didn't move and are level in the file (x is kept to two decimals) stay in the file's order: it was made on all the decimals (Dec 31)
    const us = order(out, (a, b) => (b.full ?? b.x) - (a.full ?? a.x) || b.h - a.h || (a.mv || b.mv ? 0 : a.us - b.us) || a.pk - b.pk), dk = order(out, (a, b) => a.pk - b.pk || a.ed - b.ed || a.dk - b.dk);
    return out.map(r => { const o = { ...r, us: us.get(r), dk: dk.get(r) }; o.up = o.dk - o.us; delete o.full; delete o.ed; return o; });
  }
  // Do these weights belong to this page file (both as saved)? The same build by name and board, and every man of the class, at the pick the file has him on, comes out at the file's own numbers. A file rebuilt on the
  // same board kept its name, so the name alone let old weights through (Fable, Dec 30). The room is what export_fit.py allows (NUMBERS.md N289) and the file's rounding
  function fits(d, w) {
    if (!d || !d.pos || !w || !w.pos || w.of !== d.version || w.board !== d.board || w.season !== d.season) return false;
    return Object.entries(d.pos).every(([p, v]) => { const P = w.pos[p], f = Object.fromEntries(v.fields.map((k, i) => [k, i])), room = { h: p === 'QB' ? 0.22 : 0.101, any: p === 'QB' ? 0.22 : 0.151, x: 0.0051, pb: 0.051, pl: 0.101, pi: 0.051, slot: 0.101 };
      return !!P && !!P.who && v.rows.filter(r => r[f.yr] === d.season).every(r => { const who = P.who[r[f.n]]; return !!who && [false, true].some(made => { const o = work(P, who, r[f.pk], f.rk == null ? null : r[f.rk], made); return Object.keys(room).every(k => Math.abs(o[k] - r[f[k]]) <= room[k]) && ['b6', 'c6'].every(k => !(k in f) || (!!o[k] && o[k].every((v, i) => v >= r[f[k]][i] - 0.01 && v < r[f[k]][i] + 1.01))); }); }); });
  }
  return { work, move, fits, chances, LAST };
})();
