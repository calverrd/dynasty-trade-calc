# Hold card: the 2-year multiplier for Year 1–3 players, scaled by their Years 1–3 hit odds (filed Dec 21 2026, before any run; January, shadow)

**Owner (Dec 20):** the Hold read's 2-year edge uses one value age curve (`AGE_2Y`) for every player at a position and
age. So a rookie the Year 2–3 model rates far above or below his price gets the average multiplier. Registered Dec 20
in REGISTER.md (k = 1).

## What changes
Today's Hold edge for a player is the age-curve multiplier at his position and age.
- For **Year 1–3 WR / RB / TE** (the players the Year 2–3 model scores), the test adds one term:
  `log multiplier = AGE_2Y term + b × g`, where
  - `g` is his **hit gap**: his held-out Year 2–3 hit odds minus the odds his price implies.
    - "The odds his price implies" are the typical odds at his value, position and career year. They come from a
      linear fit of odds on log value, refit leaving the scored season out.
    - It's clipped to ±0.5, the card's clip for its trade-level Hit read (`D_CLIP`).
    - It isn't the card's Hit read. That one is a trade's expected hits received minus sent, with no price in it.
  - `b` is one coefficient, fit leaving one season out.
- QBs and players past Year 3 keep the curve alone.

## Data and window (rule 5)
- **Values:** 2020–2026 market history (DynastyProcess history by commit, dp_hist.py). Market values start in 2020,
  a data limit.
- **Hit odds at each snapshot:** held out, never fit on the player's own class (the Year 2 model's held-out odds, as
  hold_hit.py uses).
- **Target:** each Year 1–3 player's actual 2-year value change, the log of value 24 months later over value now,
  from snapshots 2020–2024. 2024 snapshots reach December 2026.
- **Scored:** leave one snapshot season out, 2020–2024 (5 seasons).
  - The panel is player-snapshots, not simulated trades, since the question is about one player's multiplier.

## The bar
- **Primary:** squared error of the 2-year log value change, the curve plus `b × dc` against the curve alone.
  - It's held out by season. The player-cluster bootstrap range (3,000 draws, 90%) of the difference must be below 0.
  - It must also be better in at least 4 of 5 seasons.
- **Printed:**
  - `b` by fold;
  - the same result split by Hit plus / even / minus;
  - by position.
- **Then the card's ahead-odds:** the Hold + Hit logistic (`HH_FIT`) already prices Hit separately (+0.578 per Hit
  point), and a big hit gap usually comes with a big Hit read. If `b` passes, the card would count much of the same
  signal twice. So the ship step refits `HH_FIT` on the new
  edge, using hold_hit_fit.py's panel and rule (held-out log loss no worse, calibration within 3 points per tenth).
  The page changes only if both pass.

## Where I'd look hardest for my own error
- **Five seasons of values, one market.** The bootstrap is by player, but a market-wide shift in how rookies are priced
  in one season moves every row together. Each season's result is printed, and the 4-of-5 rule is the guard.
- **Double counting.** The card's Hit read already moves its odds, and the hit gap overlaps it. If the multiplier
  also moves with the gap, a trade with a big Hit read gets much of it twice. The `HH_FIT` refit is required, not optional.
- **Survivorship.** Players who lose all value (cut, retired) need a floor value, not a dropped row. Dropping them
  would flatter "Hit minus" players. The floor is the lowest listed value in that snapshot, and the count is
  printed.
- **Hit odds after Year 2.** For a Year 3 player the model's odds are mostly settled (hit or not). The term is likely
  to matter only in Years 1–2. The result by career year is printed. Restricting the term to Years 1–2 would be a
  second look, and isn't run this round.

## Hand-set numbers (NUMBERS rows with the code)
| Number | Source on record |
|---|---|
| hit gap clip ±0.5 | hold_hit_fit.py `D_CLIP` (the card's Hit read clip), reused |
| the price-implied odds form (linear in log value, by position and career year) | no source |
| floor value for players who drop off | no source |
| 4 of 5 seasons | JANUARY_PROCESS §2 ("wins most seasons") |
