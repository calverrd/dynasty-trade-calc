# Do leagues really lean toward KTC or FantasyCalc? (filed Dec 24 2026 with source_fit.mjs, before any scored run; shadow)

**Owner (Dec 24):** "You can work on 3 then" (the retest of the January calculator changes). Nothing ships before Week 18 ends.

## Why
League → Trade History names the source that "fits your league best". J59 (January) made it speak only when one source has more of the league's trades closer to even than a coin flip would give. The retest found the coin flip is the wrong yardstick: in made-up leagues of random swaps KTC is closer in 42% of
superflex swaps and 54% of 1QB ones, so of random superflex leagues with 20 trades 17.5% are told a source fits them better, and 27% with 40. The words on the page say fewer than 1 in 20. The yardstick can be put right, but first: is there anything there to find? If leagues don't lean at all, a verdict is
noise however it's worked out.

## Already seen
The made-up leagues above (the page's own code on Dec 24's prices). From league_rate: leagues don't have a star price of their own. No real trade has been graded on both sources by league.

## Data
league_rate's 330 public 12-team superflex dynasty leagues, private. Their accepted two-team trades of the last 120 days (Aug 26 to Dec 23 2026), the page's own window, at the newest day on file for both sources, which is what the page does. Each source at its own strength (KTC 1.00, FantasyCalc 0.15). A trade with
anything one source can't price is left out and counted; picks at Mid, as on lab62.

**For each trade:** is KTC's gap smaller than FantasyCalc's? Ties are left out.

## The look (1)
**How much alike are two trades of the same league?** The covariance of that yes / no between pairs of trades in one league, as a share of its spread (0 = a league's trades are no more alike than anyone's; 1 = every league always goes one way). Pairs that share a player or pick are left out: one player the sources
disagree on would make them alike with nobody leaning. The yes / no is taken against the average for trades of that shape (1-1, 1-2, 2-2, other even, other uneven) in leagues with or without a tight-end premium.
- **Chance:** the same number after dealing the yes / nos out again among all leagues within each shape and premium, 4,000 times.
- **Leagues lean** = the number is above 95% of the shuffles **and** at least 0.05. Then the verdict stays in January's version, measured against each league's own random swaps in place of a coin flip.
- **Anything else** = they don't, or too little to name. Then the verdict, the star and the "Use" button go, and the box keeps its numbers.

0.05 is hand-set: at that size the leagues' own shares differ by about 11 points either way, and a league's 20 trades point the right way about three times in four. Below it a name would be wrong too often to print. No other source.

**Reported, no rule:** the average by shape; of leagues with 4 or more such trades, how many get a verdict from the coin flip, how many from the average, and how many chance alone would give.

## Where I'd look hardest for my own error
- **Few trades a league** in 120 days. The self-test says how small a lean this many could find.
- **Today's prices on trades up to four months old,** on purpose: it's what the box does. A lean at the day's own prices could be hidden by it, and the box would hide it too.
- **12-team superflex only.** 1QB and 24-team leagues aren't tested.
- **The leagues aren't a random sample** (league_rate).
