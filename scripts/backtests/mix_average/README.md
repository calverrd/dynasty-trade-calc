# Averaging several fits in the weekly number: the run (Dec 29 2026)

**Neither look goes on.** Plan, rule and code were filed first (6b2f176). One run. Builder: Opus 5.6; no checker has seen it.

Squared error against S4 (the live form: consensus + team context), full-sample point differences with 97.5% ranges, walk-forward, 2022-2025, 4 seasons, 23,144 player-games
(`out/real.txt`). S4 matched its own printout (-0.1365 against the number before it).

| | 2022-2025 | Seasons better | Start / sit pairs | Rules 1-5 | 2026 Weeks 1-15 (used before, a veto) |
|---|---|---|---|---|---|
| A1, 20 fits on redrawn weeks | -0.017 [-0.042, +0.008] | 3 of 4 | 56.97% against 57.08% | fails 1, 2 and 5 | not read |
| A2, three starting points averaged | -0.028 [-0.056, -0.001] | 3 of 4 | 57.24% against 57.23% | passes all five, by a hair | **+0.0003 [-0.046, +0.046], pairs 57.86% against 58.01%: vetoed** |

- A2's gain is nearly all at QB (-0.181 [-0.368, -0.007]) and in 2022 and 2024. In 2026 QB leans the other way (+0.041). That is what a small, lucky pass looks like.
- What paid for the rookies didn't pay here. The rookie forms were picked class by class on a few hundred players, and the picking was the costly part. The weekly correction is fit on
  19,000 to 37,000 player-games, is pulled hard toward zero and already averages two kinds of model, so there was little left to steady.
- Closed. Another averaging form on these seasons would be a third look at a gain the newest season doesn't show.

**Where I'd look hardest for my own error:** 2026 is one season of 4,988 player-games and has been read before; its range (+/- 0.046) is wide enough to hold a true gain of 0.028. The veto was
filed before the run, so it stands.

Rerun: the usage line in `avg.py`; `trial` first (invented results, `out/trial.txt`).
