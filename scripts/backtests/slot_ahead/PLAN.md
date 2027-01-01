# J146: where will this year's first land?

Filed Jan 1 2027 with its code, before any league here is scored. Builder: Opus 5.6. The owner, Dec 30: "ways to make our trade Calc more accurate"; Dec 31: "Are there other edges in our website we need to research more".

**The gap.** From Week 1 on the site prices a team's next rookie picks at its place in today's standings (`sortedForDraft`, index.html). After one game the team that lost by most is priced as the 1.01. The same site plays out the season for its playoff odds, and never uses that for the pick. J51 tested next season's firsts by lineup; nobody tested this season's.

**The leagues** of J143 (`one_odds/`): 960 finished public dynasty leagues of 10 to 14 teams without divisions, 2021-2025. 2021 is the first season for J143's reason. The file stays outside the repo and holds no id or name.

**The prices**, after Weeks 1, 2, 3, 4, 6, 8, 10 and 12, later scores blank. The page's own price line on KTC's 2027 picks, superflex, saved Dec 24 2026:
- **S**, today's: the slot by fewest wins, then fewest points.
- **A**: the average finish over the redraft formula's 2,000 played-out seasons (`playoffOdds`, the one that passed J143), read off the line between slots. From Week 4 with the lineup's rest-of-season points; before that the rest-of-season number doesn't exist, so scores alone.
- **F**: one average price for every first.
- **The truth**: the line at the slot by the final regular-season table, the page's own rule.

**Two looks, squared error of a first's price: A against S. Look A, after Weeks 4 to 12; look B, after Weeks 1 to 3.** Each passes when all four hold: (a) lower, the 95% range drawing leagues under 0; (b) lower in 4 or more of 5 seasons; (c) lower than F as well, its range under 0; (d) lower after every one of its weeks.

**Trial first:** a finish equal to the standings must not pass, a finish drawn by lot must pass 1 of 20 or fewer, a finish around the played-out place must pass.

**What ships.** Nothing now: it changes a pick's value, so it's the owner's call after Week 18, and no one sees it before September 2027. A pass: during a season this year's picks are priced at the played-out place, and the page says "about 1.05". Once the regular season is over nothing changes.

**Hand-set numbers (N334).** 4 of 5, the eight weeks, 2,000 played-out seasons (the page's own).

**Where I'd look hardest for my own error.** (1) Beating the standings early is easy: pulling to the middle does most of it. That is why F is in. (2) Playoff teams really pick by when they go out, and Max PF leagues and lotteries order the rest another way: the truth here is the table's order only. (3) The price at the average place isn't the average of the prices; the line bends little. (4) Leagues of one season share the same NFL games: the five seasons are printed on their own. (5) What managers pay in September isn't tested: they may well pay for the standings. (6) J143 read the same leagues; its formula was fit elsewhere, and nothing is picked here.

**The trial** (3:50 am): after Weeks 4 to 12 and after Weeks 1 to 3, a finish equal to the standings doesn't pass, a finish drawn by lot passes 0 of 20, one around the played-out place passes. Later scores change no earlier price, and every league's average places add up (three leagues with made-up scores).

**Result (one run, Jan 1 2027, 3:50 am; out/run.txt): both looks pass all four.** How far off a first's price is, root mean squared, in KTC points (a Mid first is 5,498):

| After | Today: place in the standings | One price for every first | Played-out place |
|---|---|---|---|
| Week 1 | 736 | 702 | **622** |
| Week 2 | 641 | 702 | **562** |
| Week 3 | 585 | 702 | **514** |
| Week 4 | 539 | 702 | **467** |
| Week 6 | 455 | 702 | **402** |
| Week 8 | 379 | 702 | **336** |
| Week 10 | 305 | 702 | **272** |
| Week 12 | 224 | 702 | **200** |

Better in 5 of 5 seasons in both looks; the five seasons alone leave 0 far away. After one game the standings do worse than giving every first the same price. After Weeks 1 to 3 the last-placed team is still last at the end 39 times in 100: the site prices its first at 6,859, and it was worth 6,399. The firsts of the top third are priced 4,906 and were worth 5,238. After Weeks 4 to 12 the same two are 6,859 against 6,695 and 4,906 against 5,028. The played-out price is close to the truth in every fifth.

**On the 912 leagues that were really played** (`one_odds/out/played.txt`; 12 of the 960 never played, 36 had another kind of scoring): 340 against 390 after Weeks 4 to 12, 561 against 652 after Weeks 1 to 3, one price for all 702; both looks still pass all four, 5 of 5 seasons. Asked again on new leagues in J149.

**What it doesn't say:** what managers pay for those picks; Max PF leagues, lotteries and division leagues; the order among playoff teams, which goes by when they lose.

**Nothing ships now.** It goes in with J143's odds, on the owner's say, before September 2027: from Week 1 to the end of the regular season this year's picks are priced at the played-out place and named "about 1.05".

**Asked again on 1,179 new leagues (J149, `fresh_leagues/`): holds**, 334 points against 383 after Weeks 4 to 12, 554 against 642 after Weeks 1 to 3, every season and every week.

**Corrected (Fable's check 31, Jan 1 2027; `first_pick.py`, out/first_pick.txt): the truth above isn't the page's own rule for the 1.01.** Once the order is final the page prices that pick at 1.30 times KTC's Early first (8,434), not on the line (6,859). With the finished 1.01 at that price, points off, root mean squared:

| Leagues | After | Today | Played-out place | Closer by |
|---|---|---|---|---|
| J146's 960 | Weeks 4 to 12 | 642 | 634 | 1.2% |
| J146's 960 | Weeks 1 to 3 | 879 | 860 | 2.2% |
| J149's 1,179 | Weeks 4 to 12 | 628 | 617 | 1.7% |
| J149's 1,179 | Weeks 1 to 3 | 855 | 842 | 1.6% |

Still better in every season and every week, but **1 to 2% closer, not 13 to 14%**. A team that does finish last is priced about 6,700 today and 6,600 played out, and its pick is worth 8,434: neither price gets near it. In Weeks 1 to 3 a plain pull half way to the middle did most of what the played-out place did as filed (582 against 568). **So this isn't worth changing the page for;** the chance at every slot with the 1.01 at its own price is asked on new leagues in J152 (`first_chance/`).
