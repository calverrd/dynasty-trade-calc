# v3's odds averaged into the draft-day number of Rookies 2.0, WR and RB: the result (Dec 29 2026, not checked yet)

**By its rule it doesn't pass:** rule 3 fails, the order at the season's end is 0.07 pairs in 100 lower. The other three hold. **And the results were seen before the plan was filed,** by a mistake in the trial (PLAN.md, top). Nothing on the site changed.

Drafted WR and RB, classes 2011-2022 (646 rookies), each held out; best two of Years 2-4; log loss over six marks; full-sample differences, 95% ranges from redrawing classes (`lab.txt`).

| Average against the page | Error | Classes lower | Order, pairs in 100 |
|---|---|---|---|
| Draft day | -0.0047 [-0.0070, -0.0023] | 10 of 12 | +0.04 [-0.35, +0.43] |
| Games 1-3 | -0.0035 [-0.0047, -0.0022] | 12 of 12 | +0.12 [-0.12, +0.35] |
| Games 4-15 | -0.0021 [-0.0034, -0.0009] | 10 of 12 | +0.06 [-0.16, +0.30] |
| Season's end | -0.0015 [-0.0027, -0.0003] | 8 of 12 | -0.07 [-0.27, +0.14] |

- **The odds get closer, the order doesn't move.** The gain is about 2% of the error on draft day and shrinks as his games take over. The same shape as p2_average on the prospect odds, and the same gain: same players, same two models.
- **By position on draft day:** WR -0.0052 [-0.0077, -0.0025], 11 of 12; RB -0.0040 [-0.0092, +0.0009], 8 of 12.
- **On results dealt out again it gains nothing** (`trial.txt`: +0.0002 [-0.0002, +0.0006]), so averaging alone doesn't lower the error by itself.

- **What happens next:** nothing until January. The class of 2024 is graded once on the prospect odds (branch `p2-average-january`, p2_average/PLAN.md). If the average is dropped at a position there, it is dropped here too. Fable, on the prospect half of this gain: between half and all of it could be v3 having been picked on these classes.

## Where I'd look hardest for my own error
1. **v3 was built on these classes.** Its inputs and form were picked over hundreds of looks on Years 1-3 of the same players. Held-out fits don't undo that choosing. A fresh class does.
2. **The rule's third part asks for "no lower" with no room.** 0.07 pairs is far inside luck. It was written that way and it stands.
3. **More careful odds score better by themselves.** If the average only pulls odds toward the middle, one number would do the same. Not tested here.
