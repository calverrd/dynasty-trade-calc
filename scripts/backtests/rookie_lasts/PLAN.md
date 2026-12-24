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

# Revision 1 (filed Dec 24 2026, after the look above, before the second one runs)

**The first look: no.** The model beat strict KTC order (squared error 0.0726 against 0.0903), but the plain curve on rank did better still (0.0689), and one band was off by more than 6 points (said 31%, there 24%). The 2026 class went much closer to KTC's order at the top than
2025's did: the best player left was the pick 61% of the time in round 1, against 50%.

## Look 2 of 8: the plain curve itself
The chance he's there = a logistic curve on how far his rank is from the pick, (rank − n) / n^a, with one slope for players ranked before the pick and one for players after it, or a single slope. a is picked from 0, 0.25, 0.5, 0.75 and 1, and one slope or two, by the five-fold squared error on 2025's
drafts; the winner is fitted on all of 2025 and frozen. No values, no positions.
- **Passes** on the 2026 class = (1) squared error below strict KTC order with the whole 90% range below 0; (2) every band with 200 cases or more within 6 points; (3) in picks 1 to 12 no worse than strict order by more than 0.002.
- **What I've seen:** its cousin's squared error on 2026 (0.0689, a = 0.5, one slope). Not its bands, and not the other forms.
- **A pass** makes it January's candidate for the Draft Board, on the owner's say, with the 2027 drafts as its next test. **Anything else** closes the question until the 2027 class has drafted.
