# Hold card: the 2-year multiplier for Year 1–3 players, scaled by their Years 1–3 hit odds (filed Dec 21 2026, revision 1 the same day, before any run; January, shadow)

**Revision 1** (Fable review 9):
- Odds as known at the time (walk-forward).
- One offseason snapshot per player-year.
- The result at two floor values and on absolute error.
- 5 of 5 seasons.
- A pass on expert values is provisional until a crowd-value read agrees.
- The term is named `g` throughout.
- The lab runs after the TE lab, in JANUARY_PROCESS §3's chain.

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
- **Hit odds at each snapshot: walk-forward,** from a fit on classes settled before that snapshot. Leave-one-class-out
  isn't used: the market in 2021 couldn't see a model fit on later classes (Fable 9).
- **One snapshot per player per year, in the offseason** (the first after the draft), when the card's frozen
  end-of-rookie-year odds are what users see.
- **Target:** each Year 1–3 player's actual 2-year value change, the log of value 24 months later over value now,
  from snapshots 2020–2024. 2024 snapshots reach December 2026.
- **Scored:** leave one snapshot season out, 2020–2024 (5 seasons).
  - The panel is player-snapshots, not simulated trades, since the question is about one player's multiplier.

## The bar
- **Primary:** squared error of the 2-year log value change, the curve plus `b × g` against the curve alone.
  - It's held out by season. The player-cluster bootstrap range (3,000 draws, 90%) of the difference must be below 0.
  - It must be better in **5 of 5 seasons**. 4 of 5 passes 19% of the time by chance, the rule §7 already stopped for
    weekly work; 5 of 5 is 3%.
  - **It must hold three ways:** at two floor values for players who drop off the list (the lowest listed value, and
    half of it), and on absolute error too. Players who drop off dominate squared error, so the floor could decide
    the result.
- **Five seasons is enough to veto, not to adopt.** The 24-month windows overlap, so there are about two and a half
  independent periods. A pass here is provisional.
- **The source problem (Fable 9):** the history is DynastyProcess, which is expert values, while the card shows crowd
  values (KTC, FantasyCalc). Expert values are slow to price usage, so a pass could be lag that crowd values close in
  days.
  - A pass is confirmed only by the registered second-market look (Hold values dataset) or by the forward log of the
    card's own values, whichever comes first. Until then nothing changes on the card.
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
| 5 of 5 seasons | Fable review 9 (4 of 5 passes 19% by chance) |
| floor values: the lowest listed, and half of it | Fable review 9 |
