// Trade-card replay (Lab 61 R43). Recomputes the "Would you take it?" card's points, score and call for one side of a
// logged trade from the raw inputs the weekly trade-card log keeps (scripts/log/card_log.mjs), under any set of weights.
// R43's grade (from June 2027) tests whether a different weight would have called the logged trades better than the
// card did; points by category can't be rescaled for that (value and 2-year value are squeezed, several lines are clamped
// or capped), so the log keeps the inputs and this replays the card's arithmetic on them.
//
// CARD_WEIGHTS are copies of the numbers in index.html renderTradeTake, not new choices (NUMBERS.md N102; the card's
// own row is N86, and R43 grades them). tests/site/check_card_log.mjs fails if a replay at CARD_WEIGHTS differs from the page's own
// score on any logged or made-up trade, so a change on the page that isn't copied here turns the site checks red.
//
// Inputs: g = the trade's raw block (card_log.mjs record .raw), s = the side's raw block (.A.raw / .B.raw), type = the
// side's team type (.A.type), fair = the league's fair range (settings.fair), side = 'A' or 'B' (srcVal is side A's view).
export const CARD_WEIGHTS = {
  // [this season, 2-year value] weight by team type (index.html W)
  timeline: { contender: [1.0, 0.25], retool: [0.5, 0.5], rebuild: [0.15, 1.0], neutral: [0.5, 0.5] },
  inFair: 0.3,                 // value points per 1% inside the fair range; beyond it the excess counts 1 per 1% (squeeze)
  agree: 2,                    // both value markets agree this side wins / loses
  nowMin: 1, nowCap: 25, nowK: 0.6,   // This season: from a 1% change, scaled change capped at ±25%, × 0.6
  hurt: 0.5,                   // per incoming player out long-term (not for a rebuilder)
  fit: 3,                      // fixes a weak spot / opens a hole
  cutK: 0.6, cutCap: 6,        // roster spots: % of the bigger side's value × 0.6, at most 6 points
  bench: 0.5,                  // per incoming player who doesn't start (not for a rebuilder)
  farMin: 800, far: { contender: -0.15, retool: -0.08, rebuild: 0.05 },   // picks two+ drafts out: from 800 value, per 1%
  depthMin: 0.3, depthK: 1,    // league depth: the page's factor, from |0.3|
  futMin: 3, futCap: 25, futK: { rebuild: 1, other: 0.5 }, mixed: 0.5,    // 2-year value: from a 3% change, capped ±25%
  oldMin: 0.25, old: 2,        // a rebuilder taking on aging value: from a 25% share, −2 × share
  young: 1,                    // a contender taking young players who won't help this year
  capLose: 1.4, capSteep: 4.9, // the score a capped side gets (most sources losing / any source steeply losing)
  calls: [5, 1.5, -1.5, -5]    // Take it / Lean yes / Coin flip / Lean no: counter / Pass lines
};
export const CALL_LABELS = ['Take it', 'Lean yes', 'Coin flip', 'Lean no: counter', 'Pass'];

// the card's label for a score (the page: score >= 5, >= 1.5, > -1.5, > -5)
export const callFor = (score, w = CARD_WEIGHTS) => score >= w.calls[0] ? CALL_LABELS[0] : score >= w.calls[1] ? CALL_LABELS[1]
  : score > w.calls[2] ? CALL_LABELS[2] : score > w.calls[3] ? CALL_LABELS[3] : CALL_LABELS[4];

export function replaySide(g, s, type, fair, side, w = CARD_WEIGHTS) {
  const clamp = (v, a, b) => Math.max(a, Math.min(b, v));
  const A0 = type || 'neutral', [wNow, wFut] = w.timeline[A0] || w.timeline.neutral;
  const squeeze = z => Math.abs(z) <= fair ? z * w.inFair : Math.sign(z) * (Math.abs(z) - fair * (1 - w.inFair));
  const cats = {}, add = (c, cat) => { cats[cat] = (cats[cat] || 0) + c; };
  const hit = {};   // which branches gave points (the self-test's coverage count)
  const [win, lose] = s.cons || [0, 0, 0], nSrc = g.nSrc || 0;
  const vc = squeeze(s.v); add(vc, 'value');
  if (nSrc >= 2 && lose === nSrc) { add(-w.agree, 'agree'); hit.agreeLose = 1; }
  else if (nSrc >= 2 && win === nSrc) { add(w.agree, 'agree'); hit.agreeWin = 1; }
  if (g.ctx) {
    if (s.now != null && Math.abs(s.now) >= w.nowMin) { add(wNow * clamp(s.now * s.lsc, -w.nowCap, w.nowCap) * w.nowK, 'now'); hit.now = 1; }
    if (s.hurt && A0 !== 'rebuild') { add(-w.hurt * s.hurt, 'now'); hit.hurt = 1; }
    if (s.fit && s.fit[0]) { add(w.fit, 'fit'); hit.fixed = 1; }
    if (s.fit && s.fit[1]) { add(-w.fit, 'fit'); hit.broke = 1; }
    if (s.cut != null) { add(-Math.min(w.cutCap, s.cut / g.maxT * 100 * w.cutK), 'roster'); hit.cut = 1; }
    if (s.fa != null) { add(Math.min(w.cutCap, s.fa / g.maxT * 100 * w.cutK), 'roster'); hit.fa = 1; }
    if (s.bench > 0 && A0 !== 'rebuild') { add(-w.bench * s.bench, 'roster'); hit.bench = 1; }
    const pw = w.far[A0] || 0;
    if (s.far != null && Math.abs(s.far) >= w.farMin && pw) { add(pw * s.far / g.maxT * 100, 'picks'); hit.picks = 1; }
  }
  if (s.dn && Math.abs(g.depthC) >= w.depthMin) { add((s.dn < 0 ? g.depthC : -g.depthC) * w.depthK, 'depth'); hit.depth = 1; }
  if (Math.abs(s.f) >= w.futMin) {
    const fPts = wFut * clamp(s.f, -w.futCap, w.futCap) * (A0 === 'rebuild' ? w.futK.rebuild : w.futK.other) * (g.mixed ? w.mixed : 1);
    add(squeeze(s.v + fPts) - vc, 'fut'); hit.fut = 1;
  }
  if (s.old != null && s.old >= w.oldMin) { add(-w.old * s.old, 'age'); hit.old = 1; }
  if (s.young) { add(-w.young, 'age'); hit.young = 1; }
  const score0 = Object.values(cats).reduce((a, b) => a + b, 0);
  // caps: most sources have this side losing → never better than Coin flip; any source steeply losing → never Take it
  const counts = { win: s.cons ? s.cons[0] : 0, lose: s.cons ? s.cons[1] : 0, fair: s.cons ? s.cons[2] : 0 };
  const maj = nSrc >= 2 ? Object.keys(counts).find(k => counts[k] > nSrc / 2) : null;
  const steep = Object.values(g.srcVal || {}).some(n => (side === 'A' ? n : -n) < -fair);
  const score = (maj === 'lose' && score0 >= w.calls[1]) ? w.capLose : (steep && score0 >= w.calls[0]) ? w.capSteep : score0;
  if (score !== score0) hit[maj === 'lose' && score0 >= w.calls[1] ? 'capLose' : 'capSteep'] = 1;
  return { cats, score0, score, capped: score !== score0, call: callFor(score, w), hit };
}
