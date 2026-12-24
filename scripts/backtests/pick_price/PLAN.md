# What does a future pick really buy? (filed Dec 24 2026 with pick_price.mjs, before any scored run; shadow)

**Owner (Dec 23):** make the dynasty side better. Four trades in five here have a pick in them, and the calculator takes KTC's word for what a pick is worth. People say KTC has picks too high. Nobody has shown it from trades.

## Already seen
slot_price's look: the picks 1.03 to 1.12 of 2026, before their draft, went for 1.08 times the page's price [1.02, 1.16] on 58 deals. No deal for a later year's pick has been priced.

## Data
The trade log of 2026 (data/trades), as offer_line filters it: two sides, 12 teams, superflex, no FAAB, KTC's list of that week, no tight ends in premium leagues. Deals where **one asset went for one to four players,** nothing else in them. The one asset is a player or a pick of rounds 1 to 3.
The log doesn't say whose pick it is, so it's priced at Mid.

## The method (as slot_price)
From the deals where the one asset is a player: log(what was given, KTC prices added up) = a + b × log(his price), one line for each number of players given. Read backwards, what was given for a pick says which player it would have bought. Its ratio to KTC's Mid is averaged in logs; 90% ranges from
2,000 draws of trades. The months before July 1 and after are read apart, each with its own lines.

## Two looks (5 and 6 of 8 on the trade log for 2026)
1. **Firsts** of the drafts after this year's (2027, 2028). 2. **Seconds** of the same years.
- **KTC is off** = in both halves of the year the whole 90% range is outside 0.90 to 1.10, on the same side. Then the size goes on record, and a line in the calculator ("in real trades a future first buys about ... of what KTC says") is January's candidate, on the owner's say. KTC's own numbers stay
  KTC's: no price changes.
- **Anything else:** no steady gap worth a line.
- **Check on the method:** in each half, a random half of the player deals priced off the other half must come out within 5% of 1.

**Reported, no rule:** 2026 picks before July, thirds, each season apart, one player given against more, and the age of the players given for picks against those given for players.

## Where I'd look hardest for my own error
- **A pick at Mid.** If weak teams' picks don't trade as often as strong teams', the average pick is later than Mid and worth 1% to 5% less.
- **Who's buying.** Contenders give picks for older players. If KTC has those players low for what they score, a pick looks weak against them. The ages are printed for that.
- **Only deals for players alone.** Most deals mix. This is the clean corner.
