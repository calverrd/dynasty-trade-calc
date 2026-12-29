# The experts' dynasty ranks beside our 2.0 models (one run, Dec 29 2026)
**Answer: not shown to add on five classes. Neither look passes. On the same players our order is level with theirs.** Plan, rule and code were filed before the run (PLAN.md); numbers from run.txt. Checked by Fable (Dec 29): the verdict stands; two lines were too strong and are reworded here.
FantasyPros' dynasty ranks by position, classes 2019-2023 (Rookies 2.0, end of the rookie year, 392 drafted) and 2020-2023 (Prospects 2.0, a month after the draft, 312). The file starts in Dec 2019: a data limit. Ours held out by class. Rookies 2.0 here is the averaged form of Amendment 11 (`rookies_v2/mean_run`), not what the page shows today.

| Pairs in the right order, four positions together | Ours | Experts | The two averaged | Draft order |
|---|---|---|---|---|
| Rookies 2.0, end of the rookie year | 90.8% | 90.0% | 91.2% | 82.3% |
| Prospects 2.0, a month after the draft | 86.6% | 86.0% | 87.1% | 84.9% |
| Prospects 2.0, first list after the draft | 86.6% | 85.6% | 86.9% | 84.9% |

- **Error:** with the experts' rank added, +0.0032 at Rookies 2.0 [97.5% +0.0003, +0.0071] (worse) and +0.0010 at Prospects 2.0 [-0.0053, +0.0094]. Dealt-out ranks did as well 92% and 42% of the time. Rules 1 and 4 fail in both; rule 2 fails at Rookies 2.0; rule 3 (the average orders better than either) holds in both.
- **The average of the two orders is a little better than ours** (+0.39 [-0.51, +1.36] and +0.51 [-0.48, +1.65]): inside luck.
- After games 4, 8 and 12 it is the same story: ours 86.6 / 88.0 / 88.8, theirs 86.0 / 87.5 / 88.3.
- **What it means:** five classes don't show the page needs the experts, and don't show it doesn't. "Ahead" isn't shown either: experts on ours -0.80 [-2.49, +0.89].
- **A lead, not a finding (Fable):** at quarterback the experts' order is ahead of ours in all four Rookies 2.0 looks (at the end, then after games 4, 8 and 12: 93.6 / 92.2, 87.1 / 85.3, 88.4 / 86.8, 89.8 / 87.9), and at tight end after games 4, 8 and 12. Those are the two positions the page holds at draft-day odds. Seen after the result, on few players.
- **Two players were missed:** the ranks list Lynn Bowden (2020) at RB and Jacob Harris (2021) at TE, and the lab looks each man up at the position he was drafted at (`lab.py`, line 19). They count as unranked.

## Where I'd look hardest for my own error
1. Five and four classes. A real gain of a pair in 100 would be missed.
2. Our odds for a class learned from the classes around it, later ones too; the experts had only the past. That favours us.
3. The experts rank a whole career for dynasty; the target is three or so seasons. That favours us too.
4. One fit for four positions and six marks. A position where they help (WR at Prospects 2.0: -0.0055, order 87.6 against 86.8) can hide; it was one of four and is not a finding.
