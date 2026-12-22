# WR rookie model on B2S (lab, Dec 22 2026)

**Result: better than the live rookie model converted to B2S, by the filed rule.** Nothing ships from here. Not on the January list.
**Fable's review (Dec 22) checked the numbers, found no leak, and narrowed the claim; all of it holds here (after_review.txt).** "Better" is against a rival that never sees rookie points, on a target that already holds Year 1. The solid finding is smaller:
working B2S out from projected seasons beats a yes-or-no logistic on the same information, in 12 of 13 classes on the next two years alone (−0.010 to −0.014).

| Classes 2011–2023, held out, 327 rookies with 2+ games, 39 hits | Error at 14+ | AUC | Hits in its 28 best names |
|---|---|---|---|
| New model | **0.1653** | **0.959** | **21** |
| Live rookie model, converted to B2S | 0.2012 | 0.938 | 17 |
| Draft-day odds and rookie points a game | 0.1767 | 0.954 | |
| Rookie points a game alone | 0.1781 | 0.952 | |
| Draft-day odds alone | 0.3080 | 0.787 | |

- **The test:** −0.036 at season end [90% −0.065, −0.009], 10 of 13 classes. Games 4–16: −0.028 [−0.045, −0.012], 11 of 13.
- **Older classes (1999–2010), where the form was picked:** −0.023 [−0.038, −0.009], 9 of 12.
- **Its top tier (50%+):** 28 names, 21 hits, and the other 7 all finished at 12 to 13.9.

## What it does
B2S is worked out from its own definition. Year 1 is known. Years 2 and 3 are each a spread of outcomes built from his draft-day odds and his points per healthy game, with the misses of past receivers
as the spread. The best two of the three are averaged on every path (forms.py, `in_season`). Part-way through a rookie year, the rest of Year 1 is a spread too.

## Read these before using it
- **Most of the gain is one swap:** points a game in place of usage. The live shape with that swap scores 0.1745. Working B2S out by its definition adds the rest (−0.009 [−0.018, −0.001]).
- **It doesn't find names that rookie points a game misses.** Top 20: 16 hits against 17. Top 40: 27 against 28. What it adds is how sure to be.
- **B2S already holds Year 1.** On Years 2 and 3 alone it leads by −0.022 [−0.049, +0.001], 7 of 13 classes: leaning, not proven. 16 of its 28 top names averaged 14+ over the next two years.
- **The live model has been ahead on Years 2 and 3 alone in each of the last four classes** (2020–2023). The new model's lead there comes from 2011–2019.
- **Against a plain logistic told Year 1 the same way**, the lead on B2S is −0.005 [−0.011, +0.002]: not shown.
- **On the live model's own target** (one 14+ season in Years 2–3) it leads by −0.014 [−0.044, +0.014]: also not proven. That line grades a rival to the January list's frozen challenger on its own classes, so it stays out of January's contest.
- **It loses on three classes:** 2013, 2021 and 2023. Tank Dell (91%, then a broken leg) is the biggest single miss.
- **By sign flips across classes,** luck alone would do this 6% of the time. The bootstrap range is the filed rule.
- **Hurt or benched didn't matter.** Points per game played gives the same score. Counting missed games as zeros is worse.
- **Lost rookie years:** 35 receivers played 0 to 6 games and missed more to injury than to the bench. None reached 12+.

## Files
- `PLAN.md`, `PLAN.sha256`: filed before any 2011–2023 class was scored. `build.py` makes `rookies.csv` and `weeks.csv`.
- `dev.py`, `dev_games.py`: the form, picked on 1999–2010. `forms.py`: every form.
- `grade.py`: the test (`scorecard.txt`, `odds.csv`, `summary.json`). `red_team.py`: trying to break it, after the test.
- `recheck.py`: the model written again from the plan, no shared code. Same result (0.1646), typical gap 0.13 points.
- `current.py`: 2024–2026 rookies' odds, locked (`locked_2024_2026.csv`, `locked.sha256`), graded only after the January list's own tests, and for the record only: whatever they show, no model changes because of it (Fable: with this few receivers, any lead at all passes a no-better model about 4 times in 10).
- `after_review.py`: Fable's comparisons rerun here, class by class.
- The same model at every position, and the tab: ../rookies_v2.

## Hand-set numbers
| Number | Value | From |
|---|---|---|
| Tier cuts | 50 / 25 / 10 | the live page (N27) |
| Usage weights in the converted live model | 2.2 / 1 / 0.12 / 0.5 | the live model (N24) |
| Logistic strength, straight-line ridge | 1.0, 1.0 | light defaults, not tuned |
| Smallest spread | 1.5 points (0.3 for the rest of Year 1) | a guard; no source |
| Leftovers per step | 60 | speed; the recheck used all of them |
| A missing roster row before 2016 is "hurt" | rounds 1–3, or a stat line in his last 3 team games | how those files stop at injured reserve; the "3"s have no source |
