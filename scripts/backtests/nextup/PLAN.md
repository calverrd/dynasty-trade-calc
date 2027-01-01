# J104. "Next up" at quarterback, receiver and tight end
Filed Dec 31 2026 with its code, before any real result was read. Nothing here changes the site before Week 18.

## Why
When one of your starters goes out, Scout names the "Next up" on his team's depth chart, and the page itself says "not a tested forecast of who gets the role". J80 asked it for running backs: a free back behind a starter who is out scored 2.19 points a game more over the next four than his usage said. The other three positions were never asked (ACCURACY.md, Scout & Waivers).

## What is graded
- **Men:** 2016-2025 (10 seasons; before 2016 the weekly roster file stamps a season's last status on every week, J80), after Weeks 4-13, past the top 30 quarterbacks, 72 receivers and 24 tight ends by points to date (waiver_report's pool), who played in one of their team's last two games, aren't out and aren't regulars themselves. 2026 isn't read.
- **A regular** played 60% of the snaps over his last three games. **He has just gone out** if he misses the next game (Out or Doubtful on its last report, or a reserve list) and played in one of his team's last three.
- **`up`:** the first man on the chart for the next game who can play and isn't a regular, on a team with a regular just gone out at the position. `same`: that team's other free men. `calm`: the same place on a team with nobody out. `rest`: everybody else.
- **What he did:** PPR points a team game over his team's next four games, a missed game 0. **Against:** what his usage said (J80's fit, on the other seasons, on these same men).

## Three looks (one a position)
`up` less `calm` and `rest` together, beyond what usage said. **Pass:** the season's average difference has its low end above 0 (one-sided 98.33%: three looks share 5%) and it's better in 8 of 10 seasons (a season with under 5 player-weeks doesn't count; the same share of those left, 7 at the least). **The wrong way:** the high end under 0. **Not shown:** neither.

**What it can find** (100 trials, points moved to another man of nearly the same usage, nobody keeping his own; passes by luck: quarterback 1, receiver 4, tight end 0 of 100; the receivers' trials lean +0.08):

| Look | `up` player-weeks | Half its range | passes if really +1 | +2 | +3 points a game |
|---|---|---|---|---|---|
| QB | 97 | 1.54 | 18 of 100 | 71 | 97 |
| WR | 386 | 0.46 | 100 | 100 | 100 |
| TE | 158 | 0.54 | 94 | 100 | 100 |

So at receiver and tight end a real point a game would almost surely be seen; at quarterback only about three.

## What follows
- **Passes:** in January the "Next up" line for that position says what it was worth, and the free-agent list may count it (an input, a new look). For quarterbacks it's said for superflex.
- **Not shown or the wrong way:** the line keeps his name as a fact and says that at this position the next man hasn't beaten his usage.
- Printed without a rule: whether the chart's next man or the free man with the most recent snaps did better, and how often each had a useful month (15, 10 and 8 points a game).

## Where I'd look hardest for my own error
1. **What was known when.** Out and Doubtful come from the last report before the game; on a Tuesday the page often knows less. That flatters `up`.
2. **Men on one level of the chart.** The league's charts list two or three receivers on a level; I take the one with more recent snaps, the page takes Sleeper's own order, which no file keeps.
3. A regular who goes out may take a passing game down with him (a quarterback behind a bad line): `up` is graded on what the next man scored, not on why.
4. 60% of the snaps and "one of the last three games" are choices (NUMBERS N307); the second is the page's own "hurt within the last 3 weeks".
5. Weeks inside a season overlap; only the seasons count as separate.

## Seen before the run
J80's result for running backs (so I expect something at quarterback, where the next man simply starts). The counts by place and the trials above. Self-test `check.py`: 19 of 19.

## Result (Dec 31 2026, once, commit 5c22b57a; out/)
12,709 player-weeks of 1,015 free men, Weeks 4-13 of 2016-2025. Points are PPR a team game over his team's next four.

| | Beyond his usage, against calm teams | Low end | Seasons | Verdict | What he scored | A useful month |
|---|---|---|---|---|---|---|
| QB | **+2.63** | +1.22 | 9 of 9 | passes | 5.7 (usage said 3.3) | 8% at 15+ |
| WR | **+0.62** | +0.03 | 9 of 10 | passes, barely | 4.1 (3.6) | 9% at 10+ |
| TE | **+0.56** | +0.11 | 8 of 10 | passes | 3.2 (2.8) | 9% at 8+ |
| RB (J80, its own rule) | +2.19 | +0.16 | 7 of 7 | passes | 6.5 (4.3) | 24% at 10+ |

- **All three are true, and only the quarterback's is big.** A free receiver or tight end who moves up still scores 3 to 4 points a game: a yes to "does he gain", a no to "should I pick him up". The running back is the pick-up.
- The quarterback's 5.7 is over all four of his team's games, the starter's return included.
- Receivers against the next man on calm teams alone: +0.40; tight ends +0.46. Part of the +0.6 is that the next man on any chart beats men further down with the same usage.
- Where the chart's next man wasn't the free man with the most recent snaps, neither was clearly better (receivers 3.7 against 4.3 points in 86 team-weeks, tight ends 2.2 against 3.2 in 34, quarterbacks 9.7 against 3.9 in 4). No rule on it.

**What follows** (January, the owner's say): the line says what the step up is worth: "Next up: X. Backs in this spot score about 2 points a game more than their usage says, quarterbacks 2.6, receivers and tight ends half a point." Whether it goes into the order of the free-agent list is a new look (J101 found that the order of the list hardly touches a lineup).
