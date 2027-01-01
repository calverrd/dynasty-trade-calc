# J150: should the power rankings count the points a team has scored?

Filed Jan 1 2027 with its code, before the run. Builder: Opus 5.6.

**The gap.** The redraft site's power rankings order teams by the lineup they can field from here on, and by nothing else. Its playoff odds use more: 0.5 of what a team has scored above the league's average (pulled toward it by 4 games) and 0.57 of its projected lineup above the average (`STRENGTH`, `MEAN_PULL_GAMES`, leagueMath.js). Two numbers on one page say who is strong, and only one of them has been tested.

**The test**, on J149's 1,179 leagues (finished public leagues of 2021-2025), after Weeks 6, 8, 10 and 12. For every two teams of a league: which scores more a week over the rest of the regular season? Share called right by **A**, the lineup alone (today's ranking); **B**, the formula of the playoff odds as it stands, nothing fitted here; **C**, points so far alone. Ties count half.

**Pass, all four:** B over A with the 95% range (draws of leagues) above 0; B over A in 5 of 5 seasons; B over A at each of the four weeks; B over C.

**What it decides.** On a pass the redraft power rankings take B's order, on its branch, held with the rest; the projected points beside each team stay what they are. The dynasty "Win Now" rank is fed market prices and isn't touched by this.

**What I have already seen:** J149's printout has the weights of a fit on these same rows (points so far 0.59, the lineup 0.44), so B beating A is expected. The size and the two other questions are not known. `STRENGTH` was fitted on other leagues (890, of 2025 and 2026).

**Hand-set numbers:** none new (0.5, 0.57 and 4 are the site's).

**Where I'd look hardest for my own error.** (1) The rows' lineup is by rest-of-season points from past stats and the page's injury rule, not by the live projections with each week's matchup. (2) Managers who stopped playing score less than their lineup: points so far know that and the lineup doesn't, which is a real reason but not one about rosters. (3) Same five NFL seasons as every league test tonight.

---

**Result (run once, Jan 1 2027, 4:55 am; out/run.txt): passes all four.** 1,179 leagues of 2021-2025, 298,725 pairs of teams, after Weeks 6, 8, 10 and 12. Which of two teams scores more a week the rest of the way, called right in 100:

| Order by | Right in 100 |
|---|---|
| the lineup alone (the page until now) | 73.5 |
| points so far alone | 74.3 |
| the playoff odds' number | 74.8 |

The odds' number over the lineup alone +1.30 [+1.15, +1.48], by season +2.13, +1.60, +1.34, +0.83, +0.68, and at each of the four weeks; over points so far +0.52 [+0.34, +0.69]. The gain has shrunk every season; it is smallest in 2025.

**What was done with it:** the redraft power rankings take that order from Week 4 to the end of the regular season (redraft repo, `guide-editions` c472c52, held). Weeks 4 and 5 weren't in the test; the playoff odds use the number there too. Weeks 1 to 3 and the playoffs keep the lineup's order.
