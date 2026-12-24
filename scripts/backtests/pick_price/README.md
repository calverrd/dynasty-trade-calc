# What does a future pick really buy? A little less than KTC says (Dec 24 2026; PLAN.md, pick_price.mjs, pick_price_out.txt)
Deals of 2026 in 12-team superflex leagues where one asset went for one to four players and nothing else, at KTC's list of that week: 2,405 for a pick, and 2,899 prices for a player to compare them with (a player for a player counts both ways, so the output's "5304 deals" is prices, not deals). What was given for a pick says which player it would have bought. Plan and code were committed before the one
run (597dd74).

| Price in real trades against KTC's Mid | January to June | July to December 23 |
|---|---|---|
| future firsts (2027, 2028) | 0.89 [0.85, 0.92] | 0.94 [0.92, 0.97] |
| future seconds | 0.93 [0.89, 0.96] | 0.85 [0.83, 0.87] |
| future thirds (reported) | 0.90 [0.84, 0.96] | 0.78 [0.75, 0.82] |
| this year's firsts / seconds / thirds, before their draft (reported) | 1.05 / 0.97 / 1.00 | |

**Both looks: no steady gap, as filed.** The plan asked for a gap of more than 10% in both halves of the year, whole range. Neither has it. So "KTC has picks too high" is true and small: 6% to 11% on a future first, 7% to 15% on a future second. Nothing goes on the page. This year's picks trade at KTC's price.

**Worth knowing in a trade:** KTC's number for a future pick is a little more than most people will give players for. The players given for a future first are a year or so older (26.3 in the middle deal) than those given for a player of the same price (25.5).

**Where I'd look hardest for my own error**
- The log doesn't say whose pick it is. If the picks that trade are later than Mid on average, 1% to 5% of the gap is that.
- The method check was 1.00 and 1.01, so the lines themselves aren't the source.
- Deals for players alone are a clean corner. Most deals mix.
- One year. January's prices next year are the test of whether the gap stays this size.
