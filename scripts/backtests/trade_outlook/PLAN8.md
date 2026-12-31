# J102. "Would you take it?" as a chance (filed Dec 31 2026 with its code, before any real result was read)

Owner, Dec 30: "There are a lot of things that I don't know of they are actually accurate." "Add 'is it needed' to your list. We probably need to simplify some of the data we are showing." And, on odds (Dec 28): "When it says 80%, I expect that the player has an 80% chance."

**Why.** The card adds up to eleven kinds of points by weights somebody chose (N86) and says a word: Take it, Lean yes, Coin flip, Lean no, Pass. Nobody has counted how often each word came true. J74 found that few of the parts say anything about what a team went on to score: for a contender this season's lineup and the fit line, for a rebuilder the lineup, the 2-year line and the age line. Can a card of those parts alone, with weights learned from other summers, say its chance out loud, and say it better than today's total does?

## What is graded
The same 108 made-up leagues, cards and grading as J74 (`whole.py`, `team.py`, `leagues.py`; summers 2015-2023, 9 of them, results through 2025; players only; no class after 2023): 200 cards a team, both sides of each, a side in its own horizon (a contender this season, a rebuilder seasons two and three; a team in between is left out). A trade **helped** if the team's best weekly lineups scored more with it than without it. One that changes nothing is half a yes (12% and 11% of the sides).

## Two looks (one a horizon), sharing 5%
- **Today's card:** its total turned into a chance by a logistic line. Both the total as shown and the total before its caps are tried and the better one is the bar.
- **The tested parts alone:** a logistic line on `now` + `fit` (contenders), on `now` + `fut` + `age` (rebuilders), in the card's own points.
- Both lines are fitted for each summer on the summers that share no season with it (more than two years away), on the three 12-team types, each summer and type counting the same. 24 teams are scored by the same line.

**The measure** is the Brier miss (x100; a coin's is 25), averaged by summer and league type. **The tested parts pass if:** (1) the one-sided 97.5% low end of the difference over nine summers is above 0; (2) better in 7 of 9; (3) not worse in any of the four league types; (4) in each fifth of the chances, said and happened are within 5 points; for rebuilders (5) better on the summers that share no season.

**Reported, no rule:** how often each of today's five words came true, with the average gain in points.

## What follows (nothing live before Jan 10, then the owner's say and `push`)
- **Contenders pass:** their card leads with the chance ("trades like this one helped 62 times in 100"), and its word goes by the chance: 60+ Take it, 55 to 60 Lean yes, 45 to 55 Coin flip, 40 to 45 Lean no, under 40 Pass (N305, judgement). Value stays beside it as its own line, and the page's caps stay: a side both markets have losing never gets a yes. The untested parts lose their points and stay as words, if the owner wants them at all.
- **Rebuilders pass:** the same, and the card says it speaks for points, not for what the team is worth after. **They fail:** their card stays as it is.
- Either way the record of today's five words goes into ACCURACY.md.

## Seen before the run
- J74's result, on these same summers: the parts were chosen there (+0.283 and +0.059 for contenders; +0.983, +0.030 and the age line for rebuilders) and its order test says the contender's lineup number alone beats the total (0.29 against 0.24). **So this is no independent test of which parts matter.** What it can still say: whether the chance is right in a summer the weights never saw, and what the words are worth.
- **One shuffled run** (results dealt among men of a position at nearly one price): contenders +0.36 [low end +0.12], 8 of 9, all four types up: passes; rebuilders +0.16 [-0.03], 6 of 9: fails. The shuffle leaves in what a price leads to, which is most of what the lineup number reads, so **a pass for contenders is expected** and close to known. Its fifths: said 31, 43, 47, 50, 60, happened 31, 39, 47, 52, 62.
- The self-test: `check_calls.py`, 16 checks (the parts as the truth pass, today's score as the truth fails, nothing at all comes out level, one league type the other way round stops it, a league by hand, a summer's own results never reach its chances).

## Where I'd look hardest for my own error
1. **Made-up leagues** (PLAN2, points 1 to 6): the partner always says yes, rosters stand still, nobody sits the wrong man.
2. **Nearly even trades only.** All cards sit inside the page's fair range by value, so nothing here says what a chance is worth when a side overpays by 30%. That is why value keeps its own line and the caps stay.
3. **Summer trades only.** The lineup number in October is a rest-of-season number; how often it's right then hasn't been counted.
4. **Both sides of a trade are in the table.** They aren't independent; only the nine summers count as separate.
5. "Helped" says nothing of how much. The average gain is printed beside it.
