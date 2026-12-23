# What an injury tag does to the weeks after this one (second look, Dec 22 2026)

Filed with its code before the first run (CLAUDE.md rule 10). From a review of the Cheat Sheet before it went live, relayed by the owner: "later weeks for players
who are ruled out or on IR come out far too high."

## The problem

PLAN.md's last step moved a player's chance of playing by a fixed amount for his tag, over all the games left, and the page put what remained into the weeks after this
one (`av * left / (left - 1)`). With two games left that gives a player ruled out this week 100% for the next one, more than a healthy player's 88–90%, and a player just put
on IR 82–88%. PLAN.md graded the season's total over every player, so it never asked whether tagged players' own weeks were right.

## What was seen before this was filed

Counts over all seasons, so the shape below was chosen knowing roughly how it would do on them; this is not a blind test. What it adds is a season-by-season grade with numbers
counted on earlier seasons only, against the rule the page had and the review's own two rules.

- Regulars who were ruled out one week played 1, 2, 3 … team games later: 33%, 51%, 67%, 70%, 71%, 75% (2012–2025), about the same however many games they had
  already missed. The review's count: 35 of 107 the next week, 2023–2025.
- On IR since the 2022 rule (out at least four games): nobody back before the fifth game, then about 14%, 24%, 34%, 42%, 50% of players one, two, three … games after that
  point, the ones who never came back included.
- Questionable: 81% played the game after this one, against 89% of players with no tag.
- The site's own logs, Weeks 14 and 15, first Tuesday run: 73 players still carried an Out or Doubtful from the last game and 34 played that week.
- 2020 and 2021's reserve lists also hold players out with COVID for a week or two, and IR then took three weeks, so IR's numbers come from 2022 on.

## Data

Rows: a season, a week W (5 to 16) and a player among the top 30 QB, 60 RB, 72 WR and 30 TE by PPR points a game so far (2+ games), whose team plays in W. The tag is the one
for week W: the league report's Out, Doubtful or Questionable, or IR where the roster says reserve. Each later team game through Week 17 is one outcome: he has stats from it or not.
Model numbers (his chance before tags, his points a game) are PLAN.md's walk-forward ones, at every week from 4 to 15 and not only the model's six. Graded: 2019–2025, 7 seasons, each with
weights and counts from earlier seasons only (counts start in 2012, the model in 2016). IR is graded on 2023–2025: 2022 is the first season under today's rule.

## Variants (3)

- **P0**, the page as reviewed: PLAN.md's weights, Out / Doubtful / IR with this week's share moved into the later weeks.
- **P1**, the review's two rules on top of P0: an Out or Doubtful player's later weeks are never above his untagged chance; on IR with four or fewer games left, zero.
- **P2**, counted return rates. Out or Doubtful, the j-th team game after this one: the share of such players who played it (j = 1 … 8, 8 for any later one), never above his untagged
  chance. IR: zero until he has missed four games, then the share who had played by the q-th game after that. Questionable: his untagged chance times the share of Questionable
  players' later games played over untagged players'.
- For a tag left over from the last game (Tuesday and Wednesday), **D**: half his projection this week, then P2's rates one game further along; against **B**, the tag left out, which is what
  PLAN.md chose. Half is set by hand: the logs' 34 of 73, and between the 33% of all ruled-out players and the 19 of 27 that Sleeper projected for 3+ points.

An untagged player keeps PLAN.md's number in every variant.

## Grade and rules

Brier score: the average squared gap between the chance and whether he played, over tagged players' later games.

1. Out and Doubtful: P2 ships if its score is lower than both P0's and P1's in at least 5 of 7 seasons and over the seven together. Otherwise P1.
2. IR: the same in at least 2 of 3 seasons and over the three together. Otherwise P1.
3. Questionable: P2 ships if lower than P0's in at least 5 of 7 and over the seven together. Otherwise P0's weights.
4. D ships if its score on rows with an old Out or Doubtful (this week's game and the later ones) is lower than B's in at least 5 of 7 and over the seven together. Otherwise B.
5. Guard: over all graded players, the average miss in points per team game left with what ships is no more than 0.005 worse than PLAN.md's L1. If it is, stop and say so.

The production numbers are then counted on every season (Out, Doubtful, Questionable 2012–2025; IR 2022–2025) and written to scripts/proj/ros_coef.json.

## Runs

The first start stopped with a missing-key error before anything was graded (the weeks between the model's six cutoffs hadn't been built); nothing was seen. The next run is the first.

## Results (Dec 22 2026)

out/results_2.txt: 14,795 player-weeks, 2019–2025, Weeks 5–16. Run three times, the same to the digit (the third added the "What ships" lines).

| Later games of | P0, the page as reviewed | P1, the review's cap | P2, counted rates | P2 better than both | Ships |
|---|---|---|---|---|---|
| Out and Doubtful (697 player-weeks, 7 seasons) | 0.2489 | 0.2490 | **0.2175** | 6 of 7 | P2 |
| IR (439, 2023–2025) | 0.2051 | 0.1974 | **0.1626** | 3 of 3 | P2 |
| Questionable (1,014, 7 seasons) | 0.1892 | – | 0.1893 | 4 of 7 | P0, as it was |

- **Tags left over from the last game** (689 player-weeks, this week's game and the later ones): D 0.2216, B 0.2323, 5 of 7 seasons. D ships.
- **Half, in points** (leftover_count.py, out/leftover_count.txt; run after the lab, nothing chosen by it): the 73 players still tagged on those two Tuesdays scored 56% of what Sleeper had for
  them that morning, and the 27 it had at 3+ points also 56%. A player hurt in his last game, whom the review would put at 0: 5 of 20 played the next one (Tuesday depth charts, Weeks 13–15),
  all 3 whom Sleeper had at 3+ points and none of the other 6 in Weeks 14–15. Half of a small number is small, so Sleeper's own number already does most of that.
- **Guard:** the average miss over everyone goes from 3.903 to 3.883 PPR points a team game, and over tagged players from 3.357 to 3.251.
- **What ships, for the pages' text** (printed after the first run; nothing was chosen by it): over the same player-weeks the average miss is 3.88 PPR points a team game with this
  week's tags and 4.05 on a Tuesday, against 4.72 for a season average. PLAN.md's 3.86 and 3.98 are the first version's, at the model's six cutoffs.
- **The review was right about the size of it.** The next game after being ruled out: played 38% of the time (2019–2025), given 54% by the weights and 33% by the counts. On IR: played 5%,
  given 26% and 6%. The page then added this week's share on top, so with two games left it showed 100% and 82–88%. Its cap alone barely helps: with more than one game left a
  tagged player's flat chance was already under his untagged one, so the cap touched 33 of 697 rows. What was wrong is one number for every game left.
- **Seen in the same printout, not changed:** players with no tag played 91% of their next games and 81% of the sixth after, and the model gives them 80% on average for each, because it has
  one number for every game left. Late in a season that is 8 to 11 points low on average (the review's regulars, who had played 75% of their games and the last one, are closer: 88–90%
  against 93%). It moves the points more than the order. For the January window.

## Where I'd look hardest for my own error

- The league's report and roster stand in for Sleeper's tags, as in PLAN.md.
- A player counts at up to twelve weeks and several later games, so outcomes aren't independent. The rules count seasons.
- "Played" means he has stats from the game, as in the model's own target. A player who only blocked counts as out.
- The January window's refit should replace this with a model of weeks to return; this is a table of counts.
