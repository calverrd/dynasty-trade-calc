# Rookies 2.0, one position at a time (two sets, each run once, Dec 28 2026)

**Answer: no position passes; the tab stays as it is. One lead worth keeping: at RB, a late pick's big rookie year should count for less.** Plans, rules and code were filed before each run (PLAN.md, PLAN2.md). Classes 2011-2023, rookies with 2+ games, season end, each class held out, graded against what the tab shows today.
Log loss, lower is better, point differences. No 2024+ result was read. Not yet checked by Fable.

## Results
| Position | What was added | Error at the hit mark | Classes better | Verdict |
|---|---|---|---|---|
| WR (327, 39 hits) | yards a route, first downs a route, draft slot | .1653 to .1643, -0.0009 [98.75% -0.0040, +0.0046] | 10 of 13 | no |
| RB (228, 35 hits) | targets, receiving yards, rushing over expected, draft slot | .2885 to .2917, +0.0033 [-0.0049, +0.0116] | 6 | no |
| TE (138, 13 hits) | yards a route, first downs a route, age, draft slot | .2275 to .2304, +0.0029 [-0.0005, +0.0076] | 6 | no |
| QB (84, 29 hits) | rush attempts, sack rate, late form, draft slot | .3686 to .3652, -0.0033 [-0.0320, +0.0246] | 6 | no |
| WR, second set | target share, targets a route | +0.0006 [99.17% -0.0001, +0.0021] | 3 | no |
| **RB, second set** | target share, backfield share, yards a team play, late picks' points counting for less | .2885 to .2818, **-0.0067** [-0.0166, +0.0042] | 8 | no: rules 1 and 3 hold, 2 and 4 fail |

**Could these tests have found something?** Yes, more than rookies_v3's. An input as good as his Years 2-3 average plus 8 points of noise passed rules 1-3 in 11 of 12 made-up tries at WR, 12 at RB and QB, 6 at TE; noise never did (out/check.txt).

## The lead: late backs
His points already carry most of what other models use at WR and RB (target share runs at +0.90 with a receiver's points, yards a team play at +0.94 with a back's). The late-pick input is different: it says something about what the same points are worth.
- By itself -0.0070 at the hit mark, better in 10 of 13 classes; without the three backs it helps most -0.0041.
- **Backs picked after 100 with 10+ a game as rookies: 11, and none became a hit. The tab gave them 31% on average; with the input, 22%.** They fell from 12.6 a game to a best of 8.9 in Years 2-3. Backs picked by 100 with 10+ a game: 40, 26 hit, and they went from 14.8 to 16.0.
- Dealt to other backs it does as well 0.5% of the time at the hit mark and 2.5% over the six marks (out/after2.txt; written after the result, one of ten inputs read alone, so take it as a lead).
- The idea is the Late-Round guide's, and its author saw it on these same classes. New classes would prove it slowly: if it is right, 13% of the time with one class and 32% with eight.
- **A better check:** undrafted backs of 2011-2023. They were in no lab here. It needs its own filed plan, and draft-day odds for players who weren't drafted.

## QB late form
By itself -0.0138 against the tab, 8 of 13 classes. That is the lead seen before (rookies_v3, PR #4), on the same 84 QBs, so it adds nothing new.

## Against the Late-Round Year 2 Model
His scores for the 2022 and 2023 classes came out before those players' Years 2 and 3. On the players he scored:
| | Players, hits | Order of the best season in Years 2-3: his / the tab / rookie points | Telling hits apart (AUC): his / the tab |
|---|---|---|---|
| WR | 33, 4 | .74 / .69 / .62 | .90 / .85 |
| RB | 17, 8 | .50 / .55 / .51 | .78 / .79 |

**Level.** The gaps are inside luck (90%: WR -0.03 to +0.13, RB -0.20 to +0.11). His was a real forecast; ours had a small edge, since it could learn from the classes around them. Three of his backs weren't drafted and aren't on our tab.

## Other ideas in the guides, not tested
- His 2026 version grades on Years 2-4, for a steadier answer. Ours could be fit that way once the 2023 class finishes its fourth year (January).
- Prospect models, for January's refit, only if REGISTER doesn't already have them: at RB, expert mock drafts blended with the real pick (about 17%); at TE, draft slot meaning more for a less athletic player.

## Where I'd look hardest for my own error
1. About 28 forms have now been scored on these classes, and the second set was written after the first failed.
2. The late-back finding rests on 11 players.
3. Routes are estimated from snaps, and 2011 and 2012 have none. True route counts could do better at WR.
4. The studies were mostly read through search summaries; two of the best pages (Fantasy Points, RotoViz) were paywalled.
