# Prospects 2.0 at receiver: stop it falling behind draft order (filed Dec 28 2026 with its code, before any new form is scored)

Owner, Dec 28: "work on the receiver fix. Why does JJ claim that he's more accurate than draft capital? Why are we using the wr 2.0 model if it's worse than the original? There has to be something that we are missing. Take a look at Ryan heaths rookie models, Dwain mcfarlands rookie models, Ethan Riley Gilworth rookie model ..., and Marvin elequin's rookie models". Builder: Opus 5.6. Checker: Fable 5.2.

**The fault.** prospect_rank: Prospects 2.0 puts receivers in the right order less often than plain draft order (-2.4 pairs in 100 [98.75% -4.5, -0.7]).

## What the others use that this tab doesn't (public pages only)
| | Production | Around it | Aimed at |
|---|---|---|---|
| McFarland (Fantasy Life) | career receiving yards per team pass attempt, adjusted for age and schedule, early years counting more; targeted QB rating | draft value on a curve, film grade, teammates and QB, a little size | points a game, Years 1-3 |
| Heath (Fantasy Points; from a podcast, his articles are paid) | the same yards number, adjusted for age and schedule; career first downs a route | draft pick, a large part; small tweaks for athletes and program | best two of Years 1-3 |
| Elequin (Fantasy Footballers) | the same yards number and EPA success rate, adjusted for schedule | draft pick, true early declare (three years out of high school), weight | "breakout" |
| Late-Round 2026 | the same yards number, adjusted for age and schedule; capped rushing; best season | draft pick, early declare, teammates, size | best two of Years 1-3 |

Gilworth: nothing found by search. **All four use adjusted yards per team pass attempt as a sliding number. This tab uses two yes/no flags,** and learns from the 39 receivers who reached 14+, not from all 414.
**And one of the flags isn't what it says.** The site's "early declare" is 3 or fewer college seasons with 6+ games, or under 21.5. It marks 64% of drafted receivers, fifth-year players of 23 among them. Three years out of high school or fewer: 25%.

## The forms
All but `tab` are the live running back form (rbte_model.calibrated: a ridge on log(1 + best two), every receiver teaching, turned into odds a mark at a time).
`tab` today's; `draft` log of the pick alone; `flags` the pick and the tab's two flags; `early` the pick and true early declare; `yards` the pick and adjusted yards per team pass attempt (prospects_v3's `production`); `early_yards` both; `shared` those plus drafted receiver teammates (his class or the one before) and weight.

**One look:** for each class, the other twelve pick the form with the lowest error over the six marks (10+ to 20+), each held out in turn. That procedure is what is scored. `tab` and `draft` can be picked.

## The rule
1. More pairs right than the tab's receiver odds, 95% range above 0. 2. At least level with draft order (point difference 0 or better). 3. Error over six marks no higher than the tab's. 4. Error at 14+ no higher.
- **All four hold:** it replaces the receiver form on the beta tab, on a branch, after Fable, Gemini and the owner's `push`.
- **Only 2 fails:** the same, and the page says draft order ranks receivers as well or better.
- **Anything else:** the tab's receiver form stays and the page says so. No second version on these classes.

The original model isn't touched. The locked 2024-2026 odds stay as they are.
Also printed, no verdict: each form alone, against dealt-out college numbers; and why "better than draft capital" is easy to say: one correlation over all players, against the pick *number* and against its log, for models that have and haven't seen the players.

**Rows.** 414 drafted receivers, classes 2011-2023, all finished, 39 hits. 2011 is the floor. Every class held out; no walk-forward view.

**Seen before filing.** out/check.txt; prospect_rank's results, two of its after-looks (the three marks added up; half draft place); the 2018 class's best two beside its flags. On the odds, most of these inputs were tried before and added little (prospects_v3, p2_refine); never on order, and true early declare never at receiver that I can find.
**My odds:** rule 1 65%, rule 2 45%, all four 35%.

## Where I'd look hardest for my own error
1. `production`'s age and schedule weights were partly tuned on these classes (wr_build_inputs.py).
2. These classes have had several hundred looks. A pass here shows the fault is mended, not that we beat draft capital.
3. High school class is partly worked out from age when the recruiting file has no row.
4. The fault was found on the same players the fix is judged on.
