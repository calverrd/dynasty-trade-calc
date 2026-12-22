# The Weekly Report's lists and tags (filed Dec 21 2026 with its code, before any real score)

Owner (Dec 21): "Test it", about the cutoffs for who counts as a riser or faller, who's running hot or cold, and who gets BUY or WATCH (R20, R21, R22, R24).
Lab only; the freeze holds. **2026 isn't touched.** The Weekly Report has used 5 of its 8 looks for 2026; this uses the last 3.
Trial runs: `--dry` shuffles every outcome (points and values) and was used to debug the code. No real score was seen before this commit.
**The first dry run changed the plan:** V2 and V3 first measured the move against his own season average, and the forecast lists "passed" on shuffled outcomes (+6.0 and +2.4 PPG), because they picked players
whose average was due to drift back. The yardstick is now what his season PPG alone predicts, which shuffled outcomes can't beat.

## Three looks (k = 3)
- **V1. Does BUY mean anything?** (R24) The column calls a riser BUY when "expect next" is 8+ and his newest game didn't fall off, else WATCH, and BUY is trade
  advice. Shipped rule, not a new one: the share of BUYs that beat similar players' trade values over 6 weeks, minus the share of WATCHes. Passes if the
  range is above 0. If it doesn't, the 8 isn't separating anything and the tag needs a new rule (January, its own look). The report's own record says cheaper
  risers do better (75% against 57%), and an 8+ line picks pricier ones, so prior 30%.
- **V2. Movers picked by a forecast.** Same number of players each week, picked by the biggest predicted change (ridge, alpha 10, walk-forward) instead of the biggest role-score change.
  Risers still need a rising role score, fallers a falling one, and the 35 floor stays. Outcome: next 3 games' PPG minus **what his season PPG alone predicts**
  (a line per position, walk-forward), in the list's direction, risers and fallers averaged. Prior 60%.
- **V3. Running hot picked by a forecast.** Same pool (10+ xFP a game, the games floor, active), top 12 by predicted drop instead of the gap between points and xFP. Outcome: how far
  the PPG of his next 4 games lands under what his season PPG alone predicts. Prior 45%.

**Pass (V2, V3):** the per-week list average is better, Bonferroni (k = 3) 90% range above 0 (seasons resampled, 10,000 draws), and better in 75%+ of seasons. Scored 2016–2025; training from
2013 (snap shares start there). **V1:** players resampled, 2020–2025 (the value history starts 2019; six seasons, as the report's own record).

## Reports: no pass or fail, and no cut changes from them
Every cut beside its neighbours, 2013–2025: riser / faller change 6 / 8 / 10 / 12; the floor 25 / 35 / 45; window 2 / 3 / 4 games; fell off 10 / 15 / 20; hot and cold floor 8 / 10 / 12 xFP; "expect next" for BUY 6 / 8 / 10 / 12,
split by cheap (under 4,100 on KTC's scale, N120) and priced. A shipped cut that sits on a flat stretch stays. Moving one needs its own look.

## Rows
build_report.py's movers() for role scores (its source is patched only for the window and the floor, each patch asserted). Outcomes: Weeks W+1 to W+4, first 3 games (movers); W+1 to W+5, first 4
(hot, cold); 2+ games needed. Lists are picked before anyone is dropped for having no later games. Trade values: DynastyProcess value_2qb, first snapshot on or after the Tuesday after the recap
week, then +6 weeks; peers = same position, value within 25%, age within 2, not on the list. **Anchor:** the shipped riser list must land near the record on file (69% of 220).

## Where I'd look hardest for my own error
- V1 is small (about 220 priced risers), so a real but modest gap can fail.
- Injury status and borrowed roles aren't in the past data, so some players here would have been tagged HOLD or left out live.
- The PPG-only line is straight; if the true pull back to normal bends, a forecast could still gain a little from it. The dry run's gain should be near zero, and is printed in out/dry.txt.
- A forecast list may read less like "roles that changed". The owner's call even if it passes.
- The 4,100 split was found on these same seasons, so the cheap / priced table can't confirm it.

## Rerun
`git clone --filter=blob:none --no-checkout https://github.com/dynastyprocess/data <clone>`, then `python3 -W ignore lab.py REPO <clone>`. The anchor came out at 70% of 196 (69% of 220 on file; this
build skips a few players whose name matches two rows).
