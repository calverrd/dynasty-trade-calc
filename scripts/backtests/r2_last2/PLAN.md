# R2: the last two games in place of the last three (filed Dec 28 2026, before any run)

Owner, Dec 28, on the three small tweaks left from Dec 18: "drop them. why don't you investigate r2 now?" P1 x 0.75 and R4 alpha 10 are closed. This settles R2. Builder: Opus 5.6.
Checker: Fable 5.2, after the run (it did not read this plan first).

## What changes
Three inputs of our own model are averages over his last three games this season: snap share, points, expected points (`snap_l3`, `ppr_l3`, `xfp_l3`; build_proj.py). The candidate averages the last
**two**. The learned correction on top reads the same three, so they change there too. The names and everything else stay.

## What is known already
Dec 18 (jan_prework, NUMBERS N2): our model alone, 2022-2026, average miss -0.0042 [-0.0082, -0.0003], 5 of 5 seasons; on the old fixed blend -0.0014. It was picked there from three window changes.
So 2022-2025 can only confirm it. **2018-2021 is the fair part: R2 has never been scored on them.** (I told the owner that only Weeks 16-18 were fresh. That was wrong.)
J67's `last_snap`, his snap share in his last game, goes in with January's refit and reads the same thing: what he did most lately. So the question that matters is what R2 adds **on top of it**.

## Rows, seasons, forms
- Players Sleeper projected and who were on the field, 2018-2025, 8 seasons: every season with Sleeper's archived number. That is the data limit, and why not from 2011. Our own model is fit
  walk-forward from 2013 (snap counts start there). **2026 is not read:** its Weeks 1-15 were in the Dec 18 score, Weeks 16-18 stay shut.
- 2022-2025: the number on the page now (consensus and team context), each season by fits on earlier ones. 2018-2021: the same without the ranks, which start in 2020, each season held out of the
  other three (weekly_dec25's design). Full PPR, no weather step.
- Four numbers: today's; R2; `last_snap` in both steps (J67); J67 with R2.

## Rules (all five, or R2 is closed for good). One candidate, 1 look, scored in 2026. Squared error; ranges 95%, the wider of player and season-week clusters.
1. **The unseen seasons:** 2018-2021, R2 lower than today's, in at least 3 of 4 seasons.
2. **All eight:** R2 lower than today's, the range wholly below 0.
3. **On top of `last_snap`:** J67 with R2 lower than J67 alone, on 2018-2021 and over all eight.
4. **Big enough:** what rule 3 finds over all eight is at least 0.02 (JANUARY_PROCESS section 14, yardstick 3: less is too small to matter).
5. **Nothing hurt,** R2 against today's: no position worse with its range wholly above 0; bias-matched miss not higher; start / sit pairs not lower.

Pass: it joins J67 in January's refit. Fail: closed, no January re-score. Nothing on the site changes either way.

## Checks built in
The same code with a window of three must give back the builder's own `_l3` inputs and our stored number (else it stops); the page's number here must equal export_cons.py's on 2022; the window must change most
rows; the run stops on a 2026 row. Trial run before the real one: `check`, which scores nothing.

## Where I'd look hardest for my own error
- 2018-2021 helped choose today's inputs and strengths, so today's form is hard to beat there.
- The 2018-2021 fits also train on later seasons of those four, and that form has no ranks: not quite the page's number.
- Rule 4's 0.02 is a hand-set line from an earlier judgement, not a tested one.

## Addendum (Dec 28, after R2's result; filed with its code before it is run)
The checker (Fable) found that J67's "-0.036 down to -0.021" compares two things that differ twice. On 2022-2025 `last_snap` gained -0.041 on Dec 25 (no ranks, an older copy of the data) and -0.012 on
Dec 28 (ranks in, a newer copy). 2018-2021 has no ranks in either. `run.py why` scores `last_snap` on 2022-2025 with and without the ranks on the same rows and the same copy of the data.
- It explains a number. It picks nothing, passes nothing and closes nothing; J67 stays as filed and the owner decides on it. Not a new candidate; REGISTER gets a line, not a look.
- What it can say: if the gain without the ranks is near -0.041, the ranks took most of it; if it is near -0.012, the newer data did; between, some of both. The range on the difference is printed.
- Check: "with the ranks" must give out/run.txt's own 2022-2025 figure, -0.0123.
- Also fixed in words: "the run stops on a 2026 row" above is a filter that drops 2026, then an assert that none is left. `check` was run before the test and passed; its output was not kept, so it is run again and saved as out/check.txt.
