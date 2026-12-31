# J116: what a good pass defense costs a QB or a receiver, a good run defense a back, and whether the shown number takes it off

Filed Dec 31 2026, before the first run, with the code that scores it (`def_split.py`).

**The owner's question (Dec 31 2026):** "Have we ever looked at how defensive positions do for our projections? Like if the saints are playing against a top ranked pass defense how that would effect QBs and WRs. Or how
run defenses would effect RBs."

**On record before this.** The shown number already has the opponent in it three ways: Sleeper's number, the betting line, and our own model's `sched_edge` (points the opponent has given up to the position, NUMBERS P3; its
pull was tested Dec 18, 4 games stayed). "The opponent split pass / rush" was one of about 25 unfiled forms in a sweep of Dec 2026 (REGISTER, weekly projections) and was rejected there, on the model without the expert
ranks. Opponent-adjusted points allowed (aFPA) failed on 2018-2021 (+0.0028). Nobody has printed what a top pass or run defense costs, or what is left of it after the shown number. So this is a new look for the split
measure, on seasons (2022-2025) that have been read many times: 4 more looks, one a position.

**The rating.** Expected points added a play, given up: on dropbacks (attempts + sacks, `passing_epa`) for the pass, on carries (`rushing_epa`) for the run. For a game in week W, from the games of weeks before W only:
each game counts as what the offense did, less what that offense did in its other games so far (pulled 4 games toward the league's average); the mean of those is pulled 4 games toward half of the defense's own rating at
the end of last season. Regular season only. The 4 games are P3's; the half is by hand (untested, not tried any other way). 1st = gives up the least.

**Part A, what happened (a fact, no rule).** Seasons 2011-2025 (2010 is read only as the season before 2011), Weeks 5 on, regular season. Men with 3+ games so far and a full-PPR average so far of 12+ (QB), 8+ (RB, WR) or
6+ (TE). His points less his own average so far, against defenses ranked 1-8, 9-24 and 25-32, less the season's average of the same thing for his position. Printed for both ratings and all four positions.

**Part B, what the shown number does about it.** The shown number as built for January (consensus and team context; `~/proj_lab/startsit/<season>.pkl`), fit on earlier seasons only: 2022-2025. It can't start earlier:
Sleeper's archive starts in 2018 and the first four seasons train it. Rows shown at 12+ (QB) or 6+ (RB, WR, TE), Weeks 2 on. Printed: how far it moves off his own average against the same three groups, and the miss (points
less shown) that is left.

**The test (k = 4: QB, WR and TE by the pass rating, RB by the run rating).** Shown + a + b x rating, a and b fit on the other three seasons, against shown + a alone (so a flat bias can't win it). Squared error.
**Passes** if the 98.75% range of the difference (bootstrap over season-weeks, 3,000 draws) is below zero, all 4 seasons are lower, and 2026 Weeks 1-15 (a used veto) isn't higher. A pass goes to January's list as an input
for the refit. Nothing on the site changes before that either way. No second form of the rating on these seasons if it fails.

**Self-tests, run first every time:** a planted effect is found and its size comes back; shuffled ratings don't pass; changing a later game leaves an earlier week's rating alone; every position's fix moves at least one row;
a season missing from the team file stops the run.

**Where I'd look hardest for my own error:** the average "so far" in Part A already includes an easy or hard schedule; a defense that has met bad offenses looks good early (that is what the opponent step is for); and
players who left a game hurt count with what they scored.
