# J152: a team's next first during the season, by its chance at every slot, with the 1.01 at its own price

Filed Jan 1 2027 with its code, before the leagues are collected. Builder: Opus 5.6.

**Why.** Fable's check 31 found that J146 and J149 graded against the wrong price for a finished 1.01. Once the order is final the page prices it at 1.30 times KTC's Early first (`FIRST_PICK`, N211: 8,434), not on the line (6,859). Against that truth the played-out place is still better in every season and week, but by 1 to 2%, not 13 to 14% (`slot_ahead/first_pick.py`, out/first_pick.txt). Both prices miss the same thing: a team that may well end up with the 1.01 is priced as if that pick were worth what the line says.

**The price asked about, E.** The redraft formula plays out 2,000 seasons. E = the sum over slots of (share of those seasons the team lands there) x (the slot's price), the 1.01 at 8,434 and the rest on the page's line. Nothing is fitted or chosen here: it is the average of what the pick would be worth.

**The leagues.** A third set: the same way in and settings as J149 (`one_odds/collect.py`, `SEED=152`), finished seasons 2021-2025, played right through, none of the first 960 or J149's 1,179 (known by their scores). Fewer than 400 left: no run. 2021 is the first season for J143's reason.

**The truth.** The price at the slot by the final regular-season table, a 1.01 at 8,434. **Against:** S, the page today (the standings' slot, on the line); L, the same with the last-placed team's first at 8,434, the simplest way to mend the page; and A, J146's played-out place.

**Two looks, squared error: after Weeks 4 to 12, and after Weeks 1 to 3.** Each passes when all five hold: (a) E under S, the 95% range drawing leagues under 0; (b) in 4 or more of 5 seasons; (c) E under A and under L, both ranges under 0; (d) under S after every one of its weeks; (e) at least 5% closer than S, root mean squared. (e) is new: 2% isn't worth changing a pick's price for.

**Trial first, on made-up finishes only** (drawn on J149's leagues; their real finishes aren't read in this form): a finish drawn from the played-out seasons must pass, a finish equal to the standings must not, nor one drawn by lot.

**What ships.** Nothing now. On a pass: from Week 1 until the order is final this year's firsts are priced by E on KTC's half (FantasyCalc's half keeps its line), on the owner's say, not before September 2027. A look that fails keeps today's price in its weeks.

**The trial, before filing (Jan 1, 5:12 am):** the first version had no L, and a finish equal to the standings passed after Weeks 4 to 12, because S gives the team in last place the line's price and not the 1.01's. So L came in. With it: after Weeks 4 to 12 a finish drawn from the played-out seasons passes 5 of 5 (21% closer, the most there is to win if the chances are right), one equal to the standings doesn't, one drawn by lot 0 of 20; after Weeks 1 to 3 the same (7% closer, no, 0 of 20).

**Hand-set numbers (N339).** 4 of 5, 5%, 400 leagues, and the eight weeks of J146.

**Where I'd look hardest for my own error.** (1) This form was thought of after seeing where J146's two prices miss, so its direction is no surprise; the leagues are new, the seasons are not. (2) The 1.01's price is KTC's list for a slot people already knew; a likely 1.01 in October may trade for less. Nothing here tests what managers pay. (3) The finish is the table's order: playoff teams really pick by when they go out, and Max PF leagues and lotteries order the rest another way. (4) The formula's chances must be right at the bottom of the table, and it was graded on who makes the playoffs: the printout has the chance of finishing last against how often it happened.

---

## Result (run once, Jan 1 2027, 5:42 am Chicago; out/run.txt): both looks pass all five

1,222 league seasons read, 47 were in the first set and 48 in J149's: **1,127 new leagues** (209, 235, 226, 227 and 230 for 2021 to 2025), 104,912 team-weeks. Points off, root mean squared:

| After | Today | Standings, last place at the 1.01's price | Played-out place | By the chances |
|---|---|---|---|---|
| Weeks 4 to 12 | 636 | 609 | 626 | **511** |
| Weeks 1 to 3 | 868 | 959 | 852 | **808** |

**19.7% closer than the page after Weeks 4 to 12 and 6.9% after Weeks 1 to 3**, in 5 of 5 seasons and after every one of the eight weeks (Week 1 946 -> 885, Week 12 523 -> 314). The trial said 21% and 7% is the most there is to win if the chances are right.

The chances are right: finishing last, said and happened, 9 / 9, 22 / 22, 39 / 41, 62 / 62 and 91 / 91 in 100 after Weeks 4 to 12; 9 / 9, 21 / 21, 38 / 43 and 60 / 66 after Weeks 1 to 3. By fifths of the price, said and worth are within 15 points of each other after Weeks 4 to 12 and within 39 after Weeks 1 to 3.

**What it doesn't say.** What managers pay for a likely 1.01 in October. The order among playoff teams, Max PF leagues, lotteries and division leagues. The same five NFL seasons as the first two sets. **Nothing ships now:** it needs the redraft formula on the dynasty pages (the one-site build). **The owner's yes: Jan 1 2027, from September 2027.** **Spent:** no other form on these leagues.
