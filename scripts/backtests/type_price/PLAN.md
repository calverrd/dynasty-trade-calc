# Which players go for less than KTC says? (filed Dec 24 2026 with type_price.mjs, before any scored run; shadow)

**Owner (Dec 23):** make the dynasty side better. The calculator grades every trade on KTC's prices. If one kind of player regularly sells for less (or more) than KTC has him at, that's worth knowing before an offer goes out.

## Already seen
pick_price's result: future picks buy 6% to 15% less than KTC says, this year's go at par; its method check came out at 1.00 and 1.01. The middle age of players given for a future first is 26.3. No price by position or age has been looked at.

## Data and method
pick_price's deals (`rowsOf`): one asset for one to four players and nothing else, the trade log of 2026, 12-team superflex, KTC's list of that week. Here the one asset is a player of one kind; the lines come from the deals for every other kind of player. What was given for him says which player it would
have bought; its ratio to his KTC price is averaged in logs. Deals before July 1 and after are read apart.

**Eleven kinds, fixed now** (age on the day of the deal): QB up to 25, 26 to 30, 31 and up; RB up to 23, 24 to 26, 27 and up; WR up to 23, 24 to 27, 28 and up; TE up to 25, 26 and up (leagues without a premium only).

## The one look (7 of 8 on the trade log for 2026)
- **A kind is off** = in both halves of the year the range is wholly on the same side of 1 and the average is 5% or more away from it, with 40 deals or more in each half. The range is 99.5% (eleven kinds are being tried, so a 90% one would call one off by luck), from 2,000 draws of trades.
- **If any is:** it goes on record with its size, and a line on the trade card ("players like him go for about ... of KTC's price in real trades") is January's candidate, on the owner's say. No price changes.
- **If none is:** KTC's prices are fair by kind, on record.

**Reported, no rule:** all eleven, both halves.

## Where I'd look hardest for my own error
- **It's a price, not a forecast.** A kind that sells low may be priced low for a reason. hold_read says what happens to values later.
- **One against the rest.** If older players are off as a group, the kinds they're compared with hold some of them too, so the gaps are a little small.
- **Both sides of a one-for-one count,** once each, so those deals aren't independent; the draws keep a deal's two prices together.
