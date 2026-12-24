# What a star really costs: KTC's star premium against a year of accepted trades (filed Dec 24 2026 with adj_year.mjs, before any scored run; shadow)

**Owner (Dec 23):** make the dynasty side better, "such as upgrading models and other features". The value adjustment's settings are his (P15): this recommends, he decides. Nothing ships before Week 18 ends.

## Why
KTC's grade adds value for the best player in a deal. The page uses KTC's own formula at strength 1.00 until a league's trades say otherwise (`ADJ_PRIOR`, `calibrateAdj`). Lab 62 tested that start on Dec 13 with the only trade-date values there were, three weeks of them: its filed rule
pointed to 1.75 with a range of 1.20 to 2.30, today's values said 1.15, and the owner kept 1.00. A public archive of KTC's weekly lists now gives trade-date values for all of 2026.

## Already seen
- Lab 62's numbers above, and that the average edge of the side with more pieces never reached even up to strength 3.
- The first look in offer_line (graded at 1.00 only): 7,399 uneven trades, 85% past a 12% gap.
- hold_read's H4, on made-up deals that KTC's grade calls even at 1.00: the side with the one player is ahead 48% of the time a year or two later.
- **This script's self-test, before any real trade: the page's own measure misses.** `calibrateAdj` takes the strength with the smallest median gap. In made-up leagues that trade at exactly 1.00 with the usual noise it answers 0.25 to 0.40, because a lower strength shrinks every gap, right or
  wrong. The strength at which the star's side is ahead in half the deals finds the true number (0.5, 1.0 and 1.6 come back as 0.5, 1.0 and 1.55). So this lab uses that one, and the page's is reported beside it.

## Data
The offer line's trades (offer_line.mjs, `grade`): two sides, 12 teams, superflex, no FAAB, every asset on KTC's list of that week, picks at Mid, no tight ends from premium leagues. **A star for pieces** = one side sends fewer pieces and the best asset in the deal.

## Look 3 of 8: what does a star cost in real trades?
The going rate = the strength (0 to 3.00 by 0.05) at which the star's side and the pieces' side are each ahead in half the deals. Before July 1 2026 and after are read apart; 95% ranges from 2,000 draws of trades.
- **Passes** = 1.00 is outside the range in both halves, on the same side, and the two halves are within 0.50 of each other. Then "people pay about this much more (or less) for a star than KTC's formula" is on record, with the usual edge at 1.00 in percent, and it's January's candidate for a line
  on uneven deals in the calculator, on the owner's say. It doesn't move the start by itself: the going rate says what people accept, not who wins.
- **Anything else:** 1.00 stays on both counts.

## Look 4 of 8: does the side that took the pieces come out ahead?
The same deals from Dec 31 2025 to Jun 24 2026, graded again with KTC's list 26 weeks later (the nearest within 5 days), at 1.00. A player who fell off the list is worth 0. A deal with a pick the later list no longer has is left out and counted. Graded two ways: as it is, and with a free agent
(the 330th player on that list: 12 teams of 27 or 28) added to the star's side for each spot the pieces use up.
- **Passes** = both ways the pieces' side is ahead in 55% or more, the 90% range above 50%, and above 50% in both halves of the window (split Apr 1) and for both one-for-two and one-for-three. Then selling a star at the going rate has paid by KTC's own grade.
- **Fails the other way** = the star's side ahead in 55% or more by the same tests: get the best player.
- **Anything else:** no lean.
- **Reported:** the pieces' edge on the day and 26 weeks later; players only; by the star's age and price.

**Also reported, no rule:** both measures by shape, with and without picks, and by how good the best asset is; the page's own measure on the same deals; FantasyCalc's going rate on player-for-player trades of Feb 1 to May 4 at its values of the day.

## What follows for the page's Auto fit
If the self-test holds up (Gemini and Fable should try to break it), `calibrateAdj`'s measure is a January item whatever the looks say: it pulls leagues with many uneven trades toward too low a premium. The test of a league's own fit is R48's, and needs league ids.

## Where I'd look hardest for my own error
- **Is the going rate about stars, or about picks and lists?** Picks are at Mid, and KTC's list has a high floor (the 300th player is still worth 1,300 to 1,600), so small pieces look bigger than they are. "No picks" and the version with the roster spot are the checks.
- **Who sells a star?** Managers may know something (an injury, an age). Look 4 has that in it, which is right for the question but not a law about stars.
- **26 weeks is one season's worth of news, once.** One year of trades, no repeats.
- **One format,** 12 teams and superflex, and no league ids, so the ranges are a little narrow.
