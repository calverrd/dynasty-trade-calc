# Who will still be there at your pick? (filed Dec 24 2026 with rookie_lasts.py, before any scored run; shadow)

**Owner (Dec 23):** make the dynasty side better, new features included. The Draft Board shows the best rookies left and fills future picks in order ("ghost picks"). It doesn't say how likely a player is to last. That number decides trades up and down on draft day. Nothing here ships before
Week 18 ends.

## Already seen
How many drafts there are, their months, rounds and types. No pick has been compared with a price.

## Data
- **Drafts:** the rookie drafts of the public 12-team superflex dynasty leagues in league_rate, 2025 and 2026: 12 teams, 24 picks or more, 90% of the picks or more spent on that year's rookies, started between the NFL draft and August 31. Private; nothing that names a league leaves the lab.
- **Prices:** KTC's superflex list nearest to the start, within 8 days and after the NFL draft (April 27, 2025; April 26, 2026). The 2025 archive has few lists in spring, so for the fitting class only it may be 12 days off.
- **The board:** that year's rookies (Sleeper's `rookie_year`) on that list. Any other pick (a veteran, a kicker, a rookie KTC doesn't list) counts as "someone else".

## The model
At every pick, each rookie still there is taken in proportion to his KTC value to the power b, with "someone else" at a fixed weight. A bigger b means drafts follow KTC's order more closely. A second form adds a factor for each position, and one more for tight ends in leagues that pay
them extra. The form is picked by the five-fold log loss on 2025's drafts (folds by league); the winner is fitted on all of 2025 and frozen. From it, 4,000 made-up drafts for each price list give every rookie's chance to be there at a pick.

## The one look (1 of 8 on this dataset for 2026): the 2026 class
Every 2026 draft, picks 4, 7, 10, 13, 16, 19, 22, 25, 31 and 37, the 48 best rookies by KTC that week: was he still there?
- **Passes** = (1) the squared error is below that of strict KTC order (the first n − 1 are gone, the rest are there) with the whole 90% range of the difference below 0 (2,000 draws of leagues); (2) it's no worse than a plain curve on how far his rank is from the pick, fitted on 2025; (3) in
  every band of the said chance (0-5, 5-20, 20-40, 40-60, 60-80, 80-95, 95-100%) with 200 cases or more, what happened is within 6 points of what was said.
- **A pass** makes "chance he's still there" a candidate for the Draft Board before the spring drafts, on the owner's say. **Anything else:** the board keeps its order and says nothing about chances.

**Reported, no rule:** how often the best player left by KTC is the pick; b and the position factors; the error by round; how the chance falls off around a player's own rank.

## Where I'd look hardest for my own error
- **One class to learn from, one to test on.** If 2026's drafters disagreed with KTC about a few players, every draft says so at once: 150 drafts of the same class aren't 150 separate tests.
- **Need isn't in it.** A team with four quarterbacks takes fewer. A board that knows the rosters could do better.
- **Prices up to 8 days off,** in the weeks when rookies move the most. The live page has the day's.
- **Drafts that take weeks** see news the starting list doesn't have.
