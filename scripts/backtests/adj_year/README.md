# What a star really costs (Dec 24 2026; PLAN.md, adj_year.mjs, adj_year_out.txt)
Two looks on accepted trades of 2026 in 12-team superflex leagues, each graded at KTC's list of its own week. Plan and code were committed before the one run (e900e6b).

**Look 3, the going rate: no, by the filed rule.** In 5,021 star-for-pieces deals the pieces' side is ahead 67% of the time by the page's KTC grade (strength 1.00), by 17% in the middle. The strength that makes them even was 1.60 [1.50, 1.75] before July and 2.20 [2.10, 2.30] after. Both are
above 1.00, but 0.60 apart where the plan allowed 0.50: people pay more for a star than KTC's formula says, and how much more isn't steady enough to put a number on the page. The start stays at 1.00.

**Look 4, who comes out ahead: no lean.** 1,068 of those deals from Dec 31 2025 to Jun 24 2026, graded again 26 weeks later:

| The pieces' side is ahead | on the day | 26 weeks later |
|---|---|---|
| by the page's grade | 62% | 59% [57, 62] |
| with a free agent for each spot the pieces use up | 43% | 47% [45, 50] |
| players only (202) | 54% | 50% |

So the extra a star costs is about what a roster spot is worth. Count the spot and the two sides are close to even, on the day and half a year later. "Get the best player" isn't a rule, and neither is "take the pieces". It agrees with hold_read's H4.

**Where the lean sits (reported, no rule).** Picks: with them the pieces' side is ahead 68%, without them 58%. Small stars: 54% for one worth 7,000 or more, 86% for one under 3,000, where the pieces are mostly bench players and late picks.

**The page's Auto fit measures the wrong thing (January, NOTES J54).** `calibrateAdj` picks the strength with the smallest median gap. A lower strength shrinks every gap, so it reads low: in made-up leagues that trade at exactly 1.00 it answers 0.40, at 1.60 it answers 0.50 (the self-test).
On the real deals it says 1.05 where they come out even at 2.00. A league's fit moves its grade by uneven / (uneven + 25), so a league with ten uneven trades goes 29% of the way to a number that's too low. The strength at which the star's side is ahead in half the deals finds the true one in
every made-up league. But a league's going rate has the price of a roster spot in it, so whether Auto should follow it at all is the first question for January.

FantasyCalc's going rate on 112 player-for-player deals of Feb 1 to May 4: 0.25 [0.15, 0.35]; the page starts it at 0.15.

**Where I'd look hardest for my own error**
- 1,018 deals were left out of look 4 because they had a 2026 pick, which KTC had taken off its list by then. What's left leans to players and later picks.
- The roster spot is priced at KTC's 330th player (1,116 to 1,377). In a league with short benches the spot is worth more, in a deep one less.
- Picks at Mid. A contender buying a star pays with late firsts, worth 1% to 10% less.
- One year, one format, no league ids.
