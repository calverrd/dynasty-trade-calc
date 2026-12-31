# Rookies 2.0, one position at a time (two sets, each run once, Dec 28 2026)

**Answer: no position passes; the tab stays as it is. One weak lead at RB: a late pick's big rookie year may be worth less at the 14 mark.** Plans, rules and code were filed before each run (PLAN.md, PLAN2.md). Classes 2011-2023, rookies with 2+ games, season end, each class held out, graded against what the tab shows today.
Log loss, lower is better, point differences. No 2024+ result was read. Fable 5.2 confirmed the result on Dec 28; the late-back lead and the size of what these tests can find were reworded after that check.

## Results
| Position | What was added | Error at the hit mark | Classes better | Verdict |
|---|---|---|---|---|
| WR (327, 39 hits) | yards a route, first downs a route, draft slot | .1653 to .1643, -0.0009 [98.75% -0.0040, +0.0046] | 10 of 13 | no |
| RB (228, 35 hits) | targets, receiving yards, rushing over expected, draft slot | .2885 to .2917, +0.0033 [-0.0049, +0.0116] | 6 | no |
| TE (138, 13 hits) | yards a route, first downs a route, age, draft slot | .2275 to .2304, +0.0029 [-0.0005, +0.0076] | 6 | no |
| QB (84, 29 hits) | rush attempts, sack rate, late form, draft slot | .3686 to .3652, -0.0033 [-0.0320, +0.0246] | 6 | no |
| WR, second set | target share, targets a route | +0.0006 [99.17% -0.0001, +0.0021] | 3 | no |
| **RB, second set** | target share, backfield share, yards a team play, late picks' points counting for less | .2885 to .2818, **-0.0067** [-0.0166, +0.0042] | 8 | no: rules 1 and 3 hold, 2 and 4 fail |

**Could these tests have found something?** Something big, yes; something small, no. Made-up inputs, 30 tries each, rules 1-3 (out/after3.txt):
| | Worth / passed | Worth / passed | Worth / passed |
|---|---|---|---|
| WR | -0.013 / 25 of 30 | -0.007 / 14 | -0.004 / 8 |
| RB | -0.039 / 28 | -0.021 / 18 | -0.013 / 8 |
| TE | -0.015 / 15 | -0.007 / 9 | -0.004 / 3 |
| QB | -0.054 / 27 | -0.033 / 15 | -0.021 / 8 |

At RB a real gain the size of the lead below (0.007) would fail about 9 times in 10 (noise 24 in out/after3.txt: -0.006, 2 of 30 pass). These tries use the first set's 98.75% ranges. Noise never passed (out/check.txt).

## The lead: late backs, and how thin it is
His points already carry most of what other models use at WR and RB (target share runs at +0.90 with a receiver's points, yards a team play at +0.94 with a back's). The late-pick input asks something else: what the same points are worth from a late pick.

**For it**
- By itself -0.0070 at the hit mark (14), better in 10 of 13 classes.
- Backs picked after 100 with 10+ a game as rookies: 11, none reached 14. The tab expected 3.4 (31% on average). If the tab were right, that happens 1.5% of the time. Backs picked by 100 with 10+: 26 of 40 hit.

**Against it** (Fable, then out/after3.txt)
- **It needs the line near pick 100.** After 80 it is -0.0009, after 120 -0.0022, after 140 +0.0007. A smooth slope finds nothing: +0.0004.
- **It isn't there at the lower marks.** 10: -0.0008; 12: +0.0002, where 4 of the 11 got there and the tab expected 5.6. It is a point about 14 and up.
- **Two of the 11 just missed:** Alfred Morris (13.75) and Jordan Howard (13.91). Had both made it, the gain would be -0.0025.
- It was picked out of 21 inputs read alone (QB late form, seen before, did better), and the guide's author saw it on these same classes. Dealt to other backs it does as well 0.7% of the time at the hit mark and 2.7% over the six marks, the filed measure (3 and 11 of 401; out/after2.txt prints 0.5% and 2.5%, without the lab's added one).
- "12.6 a game as rookies to a best of 8.9 in Years 2-3" counts seasons under 7 games as 0 (Helu, Williams and Mitchell had one or two).

New classes would settle it slowly: if it is exactly right, 13% of the time with one class and 32% with eight.
**Undrafted backs of 2011-2023 would be a separate check, not a clean one:** the well-known ones are known, the tab has no draft-day odds for them, and few scored 10+. A plan would need the push frozen from here, a rule for stand-in odds, the six marks as the main measure, and the count and power printed first. Builder's advice: not worth it now; keep the lead on the list.

## QB late form
By itself -0.0138 against the tab, 8 of 13 classes. That is the lead seen before (rookies_v3, PR #4), on the same 84 QBs, so it adds nothing new.

## Against the Late-Round Year 2 Model
His scores for the 2022 and 2023 classes came out before those players' Years 2 and 3. On the players he scored:
| | Players, hits | Order of the best season in Years 2-3: his / the tab / rookie points | Telling hits apart (AUC): his / the tab |
|---|---|---|---|
| WR | 33, 4 | .74 / .69 / .62 | .90 / .85 |
| RB | 17, 8 | .50 / .55 / .51 | .78 / .79 |

**No gap we can show.** 4 hits at WR and 8 at RB can't separate them (rank correlation, his minus the tab, 90%: WR -0.03 to +0.13, RB -0.20 to +0.11). He leads on both WR measures. His was a real forecast; ours had two small edges: it could learn from the classes around them, and the hit counts the rookie year, which both had seen but only ours is fit to. Three of his backs weren't drafted and aren't on our tab.

## Other ideas in the guides, not tested
- His 2026 version grades on Years 2-4, for a steadier answer. Ours could be fit that way once the 2023 class finishes its fourth year (January).
- Prospect models, for January's refit, only if REGISTER doesn't already have them: at RB, expert mock drafts blended with the real pick; at TE, draft slot meaning more for a less athletic player.

## Where I'd look hardest for my own error
1. About 28 forms, and 21 inputs one at a time, have now been scored on these classes. The second set was written after the first failed, and the six tests together spend 6.7%, not 5%.
2. The late-back finding rests on 11 players.
3. Routes are estimated from snaps, and 2011 and 2012 have none. TE games with no stat line are left out (10 to 14% of their snaps, Fable's count), which flatters blocking TEs. True route counts could do better at WR.
4. The studies were mostly read through search summaries; two of the best pages (Fantasy Points, RotoViz) were paywalled.
