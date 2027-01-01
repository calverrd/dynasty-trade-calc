# Rookies 2.0: is there anything left in a rookie year? (filed Dec 28 2026 with its code, before any new input is scored)

Owner, Dec 28: "Take a look at the rookie 2.0 model. See if you can make it more predictive. Look at it from all angles. Check things on our January list for it." Builder: Opus 5.6. Checker: Fable 5.2.
Lab only. The tab doesn't change from this, and the pause holds.

## What is already known, so it isn't tried again
- The tab shows 2.0's own form at WR and TE and the live rookie model, converted, at RB and QB (rookies_v2/PLAN.md, Amendment 2). Only the receivers' lead is proven.
- Tried on these same classes and dropped or level: usage beside points, late-season and last-4 averages, touchdown luck, big games, snap efficiency, tighter fits, a cap, one fit for all four positions, the average of the two models at RB and QB (REGISTER, Dec 22 to 25).
- About 25 forms have been scored on 2011-2023, with 13 to 39 hits a position. **So one more good score on these classes proves little.** This lab is built around that.

## What is different here
1. **The choice of inputs is made inside the training classes.** For each class graded, the choosing step sees only the other twelve. What is scored is the whole way of choosing, not the pick that happened to look best.
2. **The choosing uses a steadier yardstick than hits:** his average over Years 2 and 3 in points (a season that doesn't count = 0), as a share of the position's mark. Every one of the 777 rookies with 2+ games says something there, not only the 116 who hit.
3. **All four positions decide together,** once per class.

## The seven inputs, and why each could add something
Per game over the games that count for his average, pulled toward draft-day odds just as his points are.
| Input | What it is | Why |
|---|---|---|
| `xfp` | expected points: what his targets, carries and throws are usually worth | Never tried here. Work holds up better than what was made of it |
| `fd` | first downs | Never tried here. Less luck in it than touchdowns |
| `share` | his share of his team's RB / WR / TE points (not QB) | Never tried here. 12 a game on a bad offense isn't 12 on a good one |
| `mix` | rushing points at QB, receiving points at RB | Never tried here. The part of the job that lasts |
| `late` | late games weighted more, minus the plain average (0.15 a game) | On January's list (PR #4, N235). Seen on these classes: it helped QB and TE |
| `age` | age on Sept 1 of his rookie year | Draft-day odds carry it, but maybe not all of it |
| `miss` | share of team games missed hurt | The model counts them as if they said nothing |

An input stays if its gain inside the twelve classes is 1.645 standard errors or more (one-sided 5%). It then goes into the lines and chances for Years 2 and 3. Nothing else in the model changes.

**And one change to the form:** the model is fit on 40 redraws of the training rookies and the odds are averaged. It is known to run too sure at the top (95%+ came in at 11 of 14). A fit on so few rookies can't pin its lines down, and one fit speaks as if it did. Averaging needs no cap and nothing tuned.

## Rows
Classes 2011-2023: 13 classes, 777 drafted rookies with 2+ games (WR 327, RB 228, TE 138, QB 84), each class graded by fits and choices that never saw it. 2011 is the floor; 2023 is the last class with three seasons. 2024 on is shut.
The code drops 2024+ as each file is read, and the draft file on disk has only slots, with no career columns.

## The test (k = 2: this and the May version; ranges 97.5%)
**New (chosen inputs, 40 refits averaged) against what the tab shows today,** all positions together, each rookie once. TE is graded on all 138 (2.0's own filed score is on 118). It passes if all six hold:
1. hit-mark error at least 0.005 lower at season end, range wholly below 0;
2. better in more than half the classes;
3. lower on average after team games 4, 8 and 12 and at season end;
4. no position worse by more than 0.005;
5. lower over the ladder of marks;
6. the inputs' own part beats 19 of 20 runs with the inputs dealt to other rookies.

**The May version:** the same, told also the best pick his team spent on his position in the next draft (`comp`). Kept if it takes off another 0.003 with its range below 0.

**A pass changes nothing on the tab.** It becomes the one form taken to the 2024 class in January. **A fail** means the tab's forms stay, and the parts are printed so nobody has to try them again.

Reports only, no verdict: each part by itself; `late` at every position unchosen (January, PR #4); healthy or played games on 2011-2023 (January, R80: that choice was made on classes before the floor); the 75%-and-up band (January, J63).

**My odds that it passes:** 15%. That the averaging alone helps the top band: 50%.

## Seen before filing
`check` (out/check.txt): the shipped model comes back to four decimals (WR .1653, RB .2919 own and .2885 shown, QB .3846 own and .3686 shown), my copy of its path code equals it exactly, the choosing step finds a made-up signal (-9 standard errors) and ignores noise (+0.5, +1.0).
Two mistakes of mine in the check itself were fixed on the way. **No new input was scored,** only its average and spread printed.

## Where I'd look hardest for my own error
1. `late` and the over-sure top were seen on these classes before, so their part isn't clean, however the choosing is done.
2. `share`, `xfp` and `fd` say much of what points already say. The lines may split one signal four ways.
3. Expected points come from a model fit by others on many seasons, some of them later than the rookie's. It never sees who the player is, so I treat it as a measurement.
4. `comp` uses the team he last played for as a rookie. A man traded or cut in the spring gets the wrong team.
5. The redraws repeat players, so a line leans a bit more on the prior. It is the same on every side.
