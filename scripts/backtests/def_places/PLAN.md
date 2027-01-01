# J117: a defense by where the points come from (a back's runs and catches; the middle and the sides for receivers)

Filed Dec 31 2026, before the first run, with the code that scores it (`def_places.py`).

**The owner's question (Dec 31 2026), with four pictures of an analyst's public matchup tables:** "[An analyst] does something like this. Not sure if there is anything to glean from it". The tables give each defense a
number of PPR points above or below what the players it met usually score, split four ways: quarterbacks, backs' rushing and receiving, receivers in the slot, receivers outside. They run from about -7 to +7. No number of
theirs is used here or written down.

**What is new for us.** Points allowed to a position has been in our number since Dec 4 (P3). A back's rushing and receiving points allowed apart, and receivers by where they line up, have not been tested ("coverage by
receiver type" was on the list of ideas). **There is no free record of who lined up in the slot.** The stand-in is where the ball went: over the middle, or to either side (`pass_location` in the play-by-play, 2011 on). So
a pass or a fail here says little about a true slot number, and that is said wherever this is quoted.

**The defense's number.** For each game and each place (backs' rushing, backs' receiving, receivers and tight ends over the middle, the same to the sides, and quarterbacks' passing plus running): the full-PPR points that
offense's players made there, less the average of what that offense made there in its other games so far (pulled 4 games toward the league's average). A defense's number going into week W is the mean of its games in weeks
before W. Fumbles and two-point tries are left out; quarterbacks at 4 points a passing touchdown, 1 a point per 25 yards, -2 an interception.

**Part A, how much of such a number comes true (a fact, no rule).** 2011-2025, Weeks 7-18, regular season, defenses with 5+ games: the unshrunk number (what a table like that shows) against what happened that week, the
offense's points in that place less its own average so far. The slope: 1 would mean +5 is worth 5. Also the split 5+ and up against -5 and down where there are any, and whether the slope is above zero season by season.

**Part B, does it help the shown number.** As J116: the shown number as built for January, fit on earlier seasons only, 2022-2025, Weeks 2 on, shown 6+. The defense's numbers are pulled 4 games toward 0 (P3's pull). His
part of each place = his share so far this season of his team's targets (or a back's carries) there, pulled toward his position's usual share of a team's by 20 plays.
- **T1, backs:** miss = a + b1 x (his part of the rushing number) + b2 x (his part of the receiving number).
- **T2, receivers; T3, tight ends:** miss = a + b1 x (his part of the middle number) + b2 x (his part of the sides number).
Against miss = a alone. Fit on the other three seasons, squared error. **Passes** if the 99.29% range of the difference is below zero (bootstrap over season-weeks, 3,000 draws), all 4 seasons are lower, and 2026 Weeks 1-15
(a used veto) isn't higher. **k = 3, counted with J116's 4 of this morning as one family of 7** (same question, same rows, same day): 1 - 0.05 / 7. A pass goes to January's list; nothing on the site changes before then. No
second form on these seasons if they fail.

**Self-tests first:** a planted effect is found with its size, shuffled numbers don't pass, a later game doesn't touch an earlier week, points by place add up to the players' own receiving and rushing points in the weekly
file (2024, within 0.5% in all), and a missing season stops it.

**Where I'd look hardest for my own error:** `pass_location` is missing on throw-aways and some sacks (no receiver, no points, so harmless); the middle is not the slot; and Part A's own average already holds the schedule he has met.

## Result (Dec 31 2026, one run; `out/run.txt`)

**About a third of such a number comes true, and the shown number already has it. Nothing passes.**

- Part A, 2011-2025, 5,078 team-games a place: a point of the unshrunk number is worth +0.37 that week for backs' rushing, +0.26 backs' receiving, +0.38 receivers and tight ends over the middle, +0.29 to the sides and +0.31
  for quarterbacks; above zero in 13 to 15 of 15 seasons. The top quarter of defenses for backs' rushing says +4.1 and did +1.3; for passes to the sides it says +6.1 and did +2.0 (a whole team's receivers together).
- Part B, on the shown number, 2022-2025: backs +0.0387 [99.29% -0.0326, +0.1166], 0 of 4 seasons lower; receivers +0.1031 [+0.0014, +0.2010], 0 of 4, so worse; tight ends +0.1700 [-0.0153, +0.3890], 1 of 4. No second form
  on these seasons.
- The middle is a stand-in for the slot. A true slot split needs alignment data nobody gives away, and stays untested.
