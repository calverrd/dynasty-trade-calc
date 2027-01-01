# J147: is the playoff swing of a trade the right size? (a reading)

Filed Jan 1 2027 with its code, before the run. Builder: Opus 5.6. The owner, Dec 31: "If we left other things around it untested, test those things."

**The gap.** Both sites tell a manager what a trade does to the chance of the playoffs: the season is played out with the lineup before and after. ACCURACY.md says of it: "the size of the move is not tested". J143 graded the odds themselves, not how far a better lineup moves them.

**The reading**, on J143's own rows (960 finished public leagues, 2021-2025, after Weeks 4, 6, 8, 10 and 12; both formulas already played out with the lineup and without). How far the lineup moves a team's odds = the odds with it less the odds without it, in log odds. A fit of who made the playoffs on the odds without the lineup and on that move: a weight of 1 means the move is the right size, under 1 too big, over 1 too small. Range: 1,000 draws of leagues. Beside it, teams by how many points the lineup moved them: said without, said with, did.
- League tab: D against D0. Redraft formula: N against P.

**No look and no pass mark:** nothing is picked from it. If the redraft formula's range holds 1, its trade swing may be told as the right size on average; if not, the words on both sites say so and a fix gets its own plan.

**Trial first:** outcomes drawn from the formula's own odds must give a weight near 1; outcomes drawn as if the lineup counted half as much, near a half.

**Hand-set numbers (N335).** 1,000 draws; odds held between 1 and 99 in 100 before the logs; bands of 3, 8 and 15 points.

**Where I'd look hardest for my own error.** (1) These are different teams with different lineups, not one team before and after a trade: a trade's swing is right only if the formula treats both alike, which it does by its own code. (2) The lineup's worth is rest-of-season points by past stats, not the market's price the League tab uses live. (3) Same leagues as J143: a second reading of spent rows, so it can't be a new proof of the formula.

**The trial** (3:52 am): outcomes by the formula's own odds give 1.00 for both, with the lineup counting half 0.49.
