# What does the 1.01 really cost? (filed Dec 24 2026 with slot_price.mjs, before any scored run; shadow)

**Owner (Dec 23):** make the dynasty side better, "such as upgrading models and other features". A pick's value by slot sits in every trade with this spring's firsts. Nothing ships before Week 18 ends, and a change to a value is his call.

## Why
KTC prices a round as Early, Mid and Late. The page draws a line through the three and lets the first slots run on past Early by at most 15% (NUMBERS N81; R40 says the cap can't be tested because "no source prices single slots").
One did. KTC's own list of Sept 8 and Sept 15 2026 had that year's draft slot by slot:

| | 1.01 | 1.02 | 1.03 | 1.04 | 1.06 | 1.08 | 1.10 | 1.12 |
|---|---|---|---|---|---|---|---|---|
| KTC, Sept 15 | 7,184 | 5,892 | 5,391 | 5,198 | 4,799 | 4,469 | 4,168 | 3,875 |
| the page, from the same list's Early 5,561 / Mid 4,681 / Late 4,135 | 5,891 | 5,671 | 5,451 | 5,231 | 4,791 | 4,476 | 4,203 | 3,930 |

Ten slots of twelve are within 1.5%. The 1.02 is 4% low and **the 1.01 is 18% low.** That's two lists, after the drafts, from one source. Do people pay that much?

## Data
The leagues of league_rate (330 public 12-team superflex dynasty leagues), their accepted two-team trades from Jan 1 2026 to the day of their own rookie draft, where one side sent a single asset for one, two, three or four others. KTC's list of the week. This year's picks at their real slot (Sleeper's slot order of
the draft that followed) by the page's own rule; later picks at Mid. No FAAB, no tight ends in premium leagues.

## The one look (3 of 8 on the leagues' trades for 2026)
How much people pay for one asset worth v is learned from the trades where that asset is a player: log(what they gave, KTC prices added up) = a + b × log(v), one line for each number of pieces. Read backwards, what was given for a pick says which player it would have bought: **its price in real
trades.** Its ratio to the page's price is averaged (logs) over the trades of that slot; 90% ranges from 2,000 draws of leagues.
- **First the method:** picks 1.03 to 1.12 together must come out within 10% of the page's price. If not, no test.
- **Passes** = the 1.01's ratio has its whole 90% range above 1.05 **and** covers KTC's own 1.22. Then the first two slots at KTC's own shape (1.01 at 1.30 × Early, 1.02 at 1.065 × Early, the mean of its two lists) are January's candidate for N81, on the owner's say.
- **Anything else:** the line stays, with this on its record.

**Reported, no rule:** every slot group (1.01, 1.02, 1.03, 1.04 to 1.06, 1.07 to 1.09, 1.10 to 1.12, round 2 by thirds); before and after the NFL draft; and, from the rookie drafts themselves, what the rookie taken at each slot was worth that week against the page's price, 2025 and 2026.

## Where I'd look hardest for my own error
- **One class.** The first pick of 2026 was one player. If he stood out more than a first pick usually does, so does this ratio. KTC's own shape comes from the same class.
- **Few trades of a 1.01 alone.** The range says how few.
- **Slots weren't always known** when a trade was made (lotteries, a season's last weeks).
- **A pick isn't a player.** People may like picks more or less than players at the same price. Picks 1.03 to 1.12 are the check on that.
