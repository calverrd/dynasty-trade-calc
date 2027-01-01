# J149: the league tests again, on leagues nobody has read

Filed Jan 1 2027 with its code, before the leagues are collected. Builder: Opus 5.6.

**Why.** Fable's read of J143 (check 30) found that 12 of its 960 leagues never played: weeks of zeros, empty player lists. Two of them made half of the gap. J146, J147 and J148 read the same file. All four were run again on the 912 leagues that were played right through (`one_odds/played.py`, out/played.txt), but that rule was written after the results. So: new leagues, the rule first.

**The leagues.** The same way in and the same settings as J143 (`one_odds/collect.py`, `SEED=149`), finished seasons 2021-2025, as many as an hour's reading brings. Left out before anything is scored: leagues of the first set (known by their scores; no id is kept), a league not played right through (a week where more than a quarter of the teams scored nothing or listed nobody, or any score over 400). Fewer than 400 left: no run.

**Three questions, each once, each with the code of the first run:**
1. **J143:** does the redraft formula score the playoff odds better than the League tab's? Holds when the 95% range of N against D, drawing leagues, is under 0; lower in 4 or more of 5 seasons; no band further than 4 points off; better than D0. The first run's "1% or more" isn't asked again: the played leagues gave 1.0%, so it would be a coin flip. The size is told as it comes.
2. **J146:** is this year's first better priced at the played-out place? Both looks by their first rules.
3. **J148:** does a trade count in full? Yes when the range of what a projected point brings, for men who went from one team to another, lies above 0.57 and the number is nearer to 1 than to 0.57 (0.785 or more).

**What it decides.** 1 and 2: what the League tab and the pick prices do from September 2027, on the owner's say. 3: on a yes the redraft site's trade swing adds the change in lineup in full instead of at 0.57 (`playoffOdds` before and after a trade); held until January's end with the rest. **Not tested, and said wherever a number is told:** the live League tab takes the lineup from market prices; here both formulas are fed rest-of-season points.

**Hand-set numbers (N337).** 400 leagues, 0.785.

**Where I'd look hardest for my own error.** (1) The same seasons: the same NFL games as the first set, so this is a second sample of leagues, not of seasons. (2) The same way in: leagues a few steps from the owner's. (3) The rule on who played was written by someone who had seen what the unplayed ones did.

**How many are needed** (draws of the 912 played leagues): if they are typical, question 1 holds 19 times in 25 with 400 leagues and 25 in 25 with 700. Asked for: enough to leave about 700.

## Result (run once, Jan 1 2027, 4:38 am Chicago; out/run.txt)

1,300 league seasons read; 1,233 had the settings asked for and were played right through, 54 of those were in the first set, **1,179 new ones left** (229, 231, 239, 232 and 248 for 2021 to 2025). Two public leagues can't be told apart only if their first three weeks have the same scores; none did.

1. **J143 HOLDS.** The redraft formula's playoff odds score 0.0957, the League tab's 0.0969: -0.0011 [-0.0015, -0.0007], 1.2% better, 5 of 5 seasons, no band more than 0.7 points off. The gain is early in the season (Week 4 0.1450 -> 0.1417) and nearly nothing from Week 8 on. Fed points, the League tab is too sure: said 5 / did 9, said 95 / did 91 (on the first set 95 / 91 too).
2. **J146 HOLDS, both looks, every season and every week, but by 1 to 2% and not the 13 to 14% below** (corrected after Fable's check 31: the finished 1.01 belongs at the page's final price, `slot_ahead/PLAN.md`: 617 against 628, and 842 against 855). As filed: This year's first priced at the played-out place is off by 334 points against 383 after Weeks 4 to 12 (13% closer), 554 against 642 after Weeks 1 to 3 (14%). After Week 1 today's place (718) is a worse guide than one price for every first (704); the played-out place isn't (612). The last-placed team after Weeks 1 to 3 is still last at the end 43 times in 100.
3. **J148: a trade COUNTS IN FULL.** A projected point a week gained by trade brought 1.10 [1.03, 1.18]; every move (trades, waivers, drops) 1.07 [0.99, 1.14]. Better lineups after trades 1.04, worse ones 1.13. So the redraft site's swing for a trade (0.57) is about half of what it should be, and the League tab's full count is right as far as points go.

**What it doesn't say.** The same five NFL seasons as the first set, so this rules out luck in the leagues, not in the seasons. The live League tab takes the lineup from market prices, which neither set tests. **Spent:** no other form of any of the three on these leagues.
