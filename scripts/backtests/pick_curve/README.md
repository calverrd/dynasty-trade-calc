# Pick curve: the decay past the last priced round (R40, NUMBERS.md N81) — Dec 13 2026

**What's tested:**
- **The decay:** past the last round a source prices, `pickValueFrom` decays the last round's Late anchor by ×0.6 a
  round and −15% across the round (used for 12-team-equivalent rounds 5+: 24-team rounds 3–4, 14- and 16-team late
  4ths, 32-team rounds 2–4).
- **The two caps (×1.15 / ×0.85):** these set slots past the Early / Late anchors. They can't be checked, because
  neither source prices single slots.

**Method** (`decay_check.mjs`):
- **Code:** the page's own `buildPickTable` / `pickValueFrom` / `anchorValue`, read verbatim from index.html.
- **Test:** hide a priced round, predict it from the round before, and compare with its real Early / Mid / Late
  prices.
- **Data:** KTC superflex and 1QB for 2027–2029, and FantasyCalc superflex and 1QB for 2027 (its only year priced by
  tier). That's 24 source-years, with ktc.json and the FantasyCalc cache of Dec 13.

**Result** (`decay_check_out.txt`):
- **Too low everywhere:** the prediction is below the real price in all 24 source-years, by 8–36%.
- **Mean error by round held out:** −24% (round 2), −29% (round 3), −27% (round 4).
- **The real step:** each round's Mid runs 0.68–0.85 of the previous round's Late (median 0.74 / 0.80 / 0.76),
  against the 0.6 × 0.925 ≈ 0.56 the code assumes.

**Reading:**
- **The decay is too steep:** both sources price each next round about three quarters of the round before.
- **The effect:** it underprices every pick past the priced rounds, by about a quarter one round out and more after
  that.
- **What decides it:** the 24-team discount (N82, ×0.90 / 0.80 / 0.70) sits on top. Both get settled together on
  real trades (Lab 60) before either changes.

**Where I'd look hardest for my own error:**
- **Inside vs past the priced rounds:** the step between priced rounds is measured where both sources set prices.
  Past round 4 nobody prices picks, and the step could steepen there. Rounds 2 → 3 → 4 show no steepening trend
  (median 0.74, 0.80, 0.76).
- **Dates:** one day's values.
