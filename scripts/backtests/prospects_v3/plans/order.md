# Prospects 2.0: the order the tab opens on, and how it does against draft order (filed Dec 28 2026 with its code, before the run)

Owner, Dec 28: "Optimize our rookie 2.0 and prospect 2.0. I want to be able to check it with draft capital and [guide A] to see how we compare."

**Why.** The tab opens sorted by the odds of one mark. At receiver only 39 of 414 reached it, and that sort puts receivers in the right order less often than plain draft order (-2.4 pairs in 100; `prospect_rank`, on `swarm/dec-updates`). The same odds added up over all six marks were about 3 better than the tab's sort and level with draft order (`wr_fix`). The owner first picked "Proj best 2"; a check with a stop rule found it worse than today's sort at running back (-1.2 [95% -2.2, -0.1]; `sort_best_two`), so six-mark points is the one left.

**The order:** `points` in live_on_b2s.csv. His odds at the position's six marks, each times the points it adds (10 x the odds of 10+, then 2 x each higher mark's; TE from 8, QB from 16). No odds, tier or projection changes. Each finished class is scored by a fit that never saw it.

**What is new here:** at TE and QB it has only been read with three marks. WR is known (+3.25) and RB can't change inside a class.

**Read** (order.py; `rookies_v2/nextup.py`'s pairs and class redraws, 95%): drafted players, classes 2011-2023, graded on the best two of Years 1-3 averaged (QB best one; TE 1.5 a catch).
1. `points` against today's sort (the odds at the hit mark), by position and together.
2. `points` against draft order. Printed on the page as it comes out, better or worse.
3. As many players as there were hits: how many of them our top ones held, and how many the first ones drafted did.

**The rule:** each position's list opens on `points` unless it is shown worse than today's sort at any position (95% range wholly below 0) or comes out below it with the four together. Then it goes back to the owner.

**All** (the four positions in one list) stays on the hit odds. Points don't compare across positions: quarterbacks score more and their mark is one season.

**Weak spots, said now:** the receiver fault and this fix were found on these same classes. "Better than draft order" is not expected and not claimed.
