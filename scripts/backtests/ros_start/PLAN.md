# J83: should the Cheat Sheet's rest-of-season model learn from 2011? (filed Dec 30 2026 with its code; runs once, after Week 18)

**The question.** `scripts/proj/ros_model.py` learns from 2016 (NUMBERS N195). No reason is on file, and the stats and expected stats it reads go back to 2010. The owner's floor is 2011, and rule 5 asks for every season from there unless there's a reason. So the
2011 start goes in **unless it's shown worse**; if it is, this test is the reason on file.

**Two versions, the whole model each time** (`lab.py`):
- **From 2016, as today:** fits on 2016 on; 2018 is the first season it can say anything about (two to learn from), and gives 2019 its step 2 weights.
- **From 2011:** fits on 2011 on; first season 2013.
Each season is forecast by that version's earlier seasons only: the fits, step 2's weights and the points line. Same inputs, settings and 20 fits. No injury tags: that step comes after and is the same for both.

**Who and what is graded:** after Weeks 4, 6, 8, 10, 12, 14 of **2019-2026 (eight seasons)**, the best 30 QB, 60 RB, 72 WR and 30 TE by points a game so far, with 2+ games. Miss = the gap to his PPR points per team game left through Week 17, on average (about 4.05 today).
2019 is the first because today's version has no step 2 weights before it.

**The rule** (`verdict`): 2016 stays if learning from 2011 misses by more **and** either the 90% range (players redrawn) is above 0 or the gap is over 0.02 points (half a percent of the miss, NUMBERS N284), in all eight seasons together **or in the last four (2023-2026) alone**. Otherwise 2011 goes in.
The last four have a say of their own because the older of the eight flatter 2011: in 2019 today's version has three seasons to learn from, and next season the live one will have eleven. Chance to play, seasons and positions are printed and decide nothing.

**What follows.** 2011 in: `FIRST = 2010` in ros_model.py, and `ros_coef.json` refit by ros_tags/lab.py and lab2.py with the first season moved, steps 2 and 3's points line on 2013-2026. **The injury-tag lines stay on 2018 and later:** before 2016 the weekly roster's reserve status is the season's end, not that week's.
2016 stays: N195 gets this result as its reason. Either way 2026 joins the training seasons.

**Looks:** one, scored in January 2027, from 2027's eight.

**Seen before filing.** Nothing real. A trial with every man's results dealt among the men of his position, 2 fits in place of 20, 2019-2025: it runs through in 151 seconds. It said "stay" (+0.023, range +0.018 to +0.028). That isn't a fair coin: dealt results leave only each season's
level to forecast, and the level of 2011-2015 is further from today's. In the real run a man's own season carries his level. It does show the test can see a gap of 0.01 to 0.02.

**The teams that moved (J30, mended Dec 30, before any run).** The schedule file calls the Rams, Chargers and Raiders by that year's name, the stats files by today's, so their players had no games left and fell out: 448 of 30,548 rows of 2016-2025, and 1,804 of 44,898 of
2011-2025. Unmended, the 2011 version would have lost three teams a season in its extra years, and 2019's Raiders wouldn't have been graded. `ros_model.py` now puts the schedule in today's names; both versions get it, so "as today" means today's model with that bug fixed. Fable found it in J82.

## Where I'd look hardest for my own error
1. **The default leans to 2011.** A small loss that isn't clear (under 0.02 and inside the range) goes in, by the owner's rule on seasons, not because it forecasts better.
2. An average miss is kinder to low forecasts, since points are lopsided. If the two versions differ in level, part of the gap is that.
3. One man counts at up to six weeks; the range redraws men, not weeks. 2025 rookies and 2024's are in it as every weekly lab has them; no class result is printed.
4. J82 (My Players' order of teams) used the 2011 version of this model for its tests; the live one is 2016's until this is decided.

## To run
`python3 -W ignore check.py` (30 checks). Then once, `OPENBLAS_NUM_THREADS=1 OMP_NUM_THREADS=1 python3 -W ignore lab.py RAW OUT --real` (about 15 minutes, two processes). It stops if a 2026 game has no score, if the plan or code isn't committed as it is, or if `out/run.txt` exists.
