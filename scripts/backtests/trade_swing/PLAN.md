# J147: how far should the lineup move a team's playoff odds? (a reading; it was filed as "the playoff swing of a trade", which it doesn't measure: J148 does)

Filed Jan 1 2027 with its code, before the run. Builder: Opus 5.6. The owner, Dec 31: "If we left other things around it untested, test those things."

**The gap.** Both sites tell a manager what a trade does to the chance of the playoffs: the season is played out with the lineup before and after. ACCURACY.md says of it: "the size of the move is not tested". J143 graded the odds themselves, not how far a better lineup moves them.

**The reading**, on J143's own rows (960 finished public leagues, 2021-2025, after Weeks 4, 6, 8, 10 and 12; both formulas already played out with the lineup and without). How far the lineup moves a team's odds = the odds with it less the odds without it, in log odds. A fit of who made the playoffs on the odds without the lineup and on that move: a weight of 1 means the move is the right size, under 1 too big, over 1 too small. Range: 1,000 draws of leagues. Beside it, teams by how many points the lineup moved them: said without, said with, did.
- League tab: D against D0. Redraft formula: N against P.

**No look and no pass mark:** nothing is picked from it. If the redraft formula's range holds 1, its trade swing may be told as the right size on average; if not, the words on both sites say so and a fix gets its own plan.

**Trial first:** outcomes drawn from the formula's own odds must give a weight near 1; outcomes drawn as if the lineup counted half as much, near a half.

**Hand-set numbers (N335).** 1,000 draws; odds held between 1 and 99 in 100 before the logs; bands of 3, 8 and 15 points.

**Where I'd look hardest for my own error.** (1) These are different teams with different lineups, not one team before and after a trade: a trade's swing is right only if the formula treats both alike, which it does by its own code. (2) The lineup's worth is rest-of-season points by past stats, not the market's price the League tab uses live. (3) Same leagues as J143: a second reading of spent rows, so it can't be a new proof of the formula.

**The trial** (3:52 am): outcomes by the formula's own odds give 1.00 for both, with the lineup counting half 0.49.

**The reading (one run, Jan 1 2027, 3:52 am; out/run.txt):**

| | Weight on the lineup's move (1 = right size) |
|---|---|
| League tab | 0.55 [0.45, 0.66] |
| Redraft formula | 0.85 [0.72, 0.99] |

**The League tab makes a better lineup count for nearly twice what it's worth.** Where the lineup lifted a team by 15 points or more it said 53 to 74 in 100, and 65 made it; where it dropped one by 15 or more, 44 to 25, and 29 did. In all five seasons its weight is under 1 (0.48 to 0.71). The redraft formula is much closer and still a little too big (40 to 61 said, 55 did), and its seasons differ a lot (0.56 to 1.28).

**What it means.** This is about the odds of teams as they stand. **Corrected the same night, before any check:** this note first said a trade is overstated by about as much, and the plan above says the code treats a trade alike. It doesn't: the League tab adds the change in lineup to a trade in full, where the odds count the lineup 8 / (G + 8). What a trade is worth is J148's question (`move_worth/`). Live, the League tab takes the lineup from market prices, which aren't on file for past seasons, so the live size could differ. **Nothing ships now.** J143's formula takes over before September 2027 on the owner's say, and mends most of this; no weight is fitted here, since these rows are spent.

**On the 912 leagues that were really played** (`one_odds/out/played.txt`): League tab 0.52 [0.43, 0.63], redraft formula 0.94 [0.81, 1.09]. So the redraft formula weighs the lineup about right between teams, and the League tab, fed points, nearly twice too much. Live it is fed market prices: not tested.
