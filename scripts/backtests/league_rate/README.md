# Does a league have its own price for a star, and does Auto find it? No, twice (Dec 24 2026; PLAN.md, league_rate.mjs, league_rate_out.txt)
330 public 12-team superflex dynasty leagues, every accepted two-team trade of Jan 2025 to Dec 23 2026 at KTC's list of its own week: 11,509 trades, 6,189 priced, 2,312 where one side sent the best asset and got more pieces. Plan and code were committed before the one run (2340308).

**A trade's break-even strength** is the strength of KTC's star premium at which that deal is even. A strength is scored by its mean miss from the break-even strengths of deals it hasn't seen.

| On 1,270 deals of 2026 in 284 leagues | mean miss |
|---|---|
| plain 1.00 | 1.219 |
| Auto, as the page would have set it that day | 1.217 |
| the market's rate (the middle of every league's deals of the year before) | 1.025 |
| the league's own rate | 1.025 |

1. **Leagues don't differ: no.** The league's own deals add nothing to the market's rate (+0.001 [−0.001, +0.002]). Of all the spread between deals, 0.2% is between leagues. Of the pulls tried on 2025, the weakest (200) was best, and the spread itself asks for about 640, where the page uses 25.
2. **Auto doesn't help: no difference from 1.00** (−0.002 [−0.006, +0.002]). It moved off 1.00 for 64% of the deals, to anywhere from 0.71 to 1.28, and landed no closer to what those leagues paid next.

**What follows, on the owner's say (NOTES J54; the settings are his, P15):** stop moving the grade by a league's own trades. KTC would grade at 1.00 in every league. It closes R47 and R48 for KTC in leagues like these. The trade history can go on showing how a league's trades grade.

**The going rate itself is well above 1.00** (1.80 in 2025, 2.10 in 2026), as adj_year found, and most of that is the price of a roster spot. By roster size it goes the way it should if that's so: 2.02 with 29 spots or fewer, 2.00 with 30 to 34, 1.67 above that (reported, 288 deals in the
last). That's a fact about what people accept, not a reason to change the grade: hold_read's H4 and adj_year's look 4 both say 1.00 is fair over time.

**Where I'd look hardest for my own error**
- 12 teams and superflex only. A 24-team league may well trade differently; Lab 62 saw low fits there, by the measure that reads low.
- KTC only. FantasyCalc's strength (0.15) moves by the same rule and wasn't tested here.
- 2,402 trades from before May 2025 have no price list near them and were left out.
- 35% of the deals aren't even at 3.00, the top of the grid, so the miss is a blunt score. Checked after the run with the pieces' edge at 1.00 in its place: 1.4% of the spread is between leagues, and shuffling the deals among leagues gives up to 1.7% one time in twenty.
- A difference between leagues large enough to matter would show: in made-up leagues that each trade at their own strength (0.5 to 2.5) the own rate cuts the miss by 19%. A league has 6 of these deals in the middle case, so a small difference could still hide.
