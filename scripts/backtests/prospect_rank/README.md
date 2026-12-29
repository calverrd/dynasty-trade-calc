# Do our prospect odds beat draft capital? (run once, Dec 28 2026)

**Answer: not shown at any position, and at receiver Prospects 2.0 is worse.** Plan, rule and code were filed before the run (PLAN.md). Fable's check (Dec 28): stands, in separate code; also worse forward in time, 0 of 8 classes. Nothing on the site changed.
Classes 2011-2023, drafted players, each class held out. Share of pairs within a class in the right order, counted by points apart, graded on the best two of Years 1-3 averaged (QB best one; TE 1.5 a catch). 98.75% ranges.

| | Draft pick | The original | Prospects 2.0 | 2.0 minus draft pick | Classes better | Verdict |
|---|---|---|---|---|---|---|
| WR (414) | 84.1% | 83.5% | 81.8% | **-2.4 [-4.5, -0.7]** | 2 of 13 | **worse** |
| RB (283) | 83.0% | 84.7% | 84.7% | +1.6 [-1.3, +4.3] | 10 of 13 | not shown, leans better |
| TE (183) | 84.7% | 85.0% | 84.8% | +0.1 [-4.3, +3.5] | 5 of 13 | not shown |
| QB (150) | 87.8% | 88.7% | 88.7% | +0.9 [-6.2, +6.5] | 8 of 13 | not shown |

All four together: 2.0 -0.66 [95% -1.85, +0.41]; the original +0.28 [-0.67, +1.18].
**The odds themselves** (how close "20%" is to right, at the hit mark) lean better than odds from draft pick alone at all four, -0.005 to -0.019, and every range takes in 0.

## Why receiver is worse (out/after.txt, looked at after the run)
**[Corrected the same night, wr_fix/README.md: the main reason is the sort. Ranked on all six marks instead of 14+ alone, the same odds are +0.9 on draft order. The first two points below are true but weren't the cause.]**
- Two good seasons by Year 3 is rarer than one at any time: 39 hits against 74. On so few, the fit leans harder on early declare (+0.53 against the original's +0.27) and less on draft place.
- In picks 1-100, the seven receivers 2.0 moved up five or more places had no hits.
- Adding up its three marks instead of using one takes the gap to -0.7 [95% -2.0, +0.2]. That is a hint for a fix, not a tested one.

## Beside the Late-Round scores
Paid scores stay off the repo; totals only. Pairs right:

| His version | Class | | His | Prospects 2.0 | Draft pick |
|---|---|---|---|---|---|
| 2023 | 2022 | WR 14 | 73.9% | 65.9% | 81.4% |
| 2023 | 2022 | RB 8 | 92.5% | 93.1% | 94.2% |
| 2023 | 2023 | WR 25 | 66.0% | 69.0% | 72.9% |
| 2023 | 2023 | RB 17 | 85.2% | 89.4% | 88.4% |
| 2024 | 2023 | WR 19 | 66.6% | 66.8% | 69.1% |
| 2024 | 2023 | RB 9 | 76.9% | 76.9% | 68.6% |

No gap between his and ours is more than luck. His 2025 and 2026 versions have no fresh class that has finished three years. In his 2026 hit-rate tables, on classes his model had seen, his top groups at WR and RB hold a few more hits than ours; TE is level. How much of that is from having seen them can't be told.

## Where I'd look hardest for my own error
1. Ours were built on these classes. That flatters ours against draft pick, so "not shown" is if anything kind.
2. The pairs measure counts washouts too. On telling 14+ hits apart, 2.0 and draft order are level at WR (AUC .822 and .820).
3. The QB range after pick 100 didn't compute (some classes have no pairs); it isn't used.
