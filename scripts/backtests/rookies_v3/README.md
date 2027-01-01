# Rookies 2.0: what is left in a rookie year (run once, Dec 28 2026)

**Answer: nothing found that makes it more predictive. The tab stays as it is.** The search would nearly always find an input worth 0.010 of error and a bit over half the time one worth 0.004, which is under the 0.005 bar. Smaller ones, and ones that only tell hits apart, it can miss (below). Fable 5.2 confirmed the result on Dec 28, and its two rounds of fixes are in. Plan, rule and code filed in the commit before the run (PLAN.md). Classes 2011-2023, 777 drafted rookies with 2+ games, 116 hits
(WR 327/39, RB 228/35, TE 138/13, QB 84/29), each class graded by fits and choices that never saw it. No 2024+ result read. Numbers are log loss at the hit mark, lower is better, and point differences.

## The test: does not pass
| | Error today | New | Difference [97.5% range] |
|---|---|---|---|
| All four, season end | .2344 | .2358 | **+0.0014 [-0.0139, +0.0212]**, better in 5 of 13 classes |
| After games 4, 8, 12 and season end | | | -0.0016 [-0.0116, +0.0133] |

By position: WR +0.0011, RB -0.0003, TE -0.0025, QB +0.0132. Rules 1, 2 and 4 fail; 3 and 5 hold.

## Why
- **No input was kept in any of the 13 classes** (out/run.txt). The rule needed -1.645 standard errors; the best of the 91 readings was -0.9.
- **At WR, RB and TE, expected points, first downs and team share are the same number as his points:** they run together at 0.97 to 0.99 (out/path_check.txt). Beside points they are nearly the same thing twice.
- Late-season form, age and games missed hurt gave nothing across the four positions.
- **The 40 refits are too small to matter:** against 2.0's own form -0.0013 [95% -0.0039, +0.0008], 7 of 13 classes. Averaged over games 4, 8, 12 and season end, -0.0020 [95% -0.0039, -0.0003]: probably real, still under half the bar. The top band barely moved: said 92% before and 91% after, and 28 of 32 hit after against 27 of 32 before. My guess that they would settle the top was wrong.
- **The May version is worse:** the pick his team spends on his position next was kept in 2 of 13 classes and cost +0.0021.
- Rule 6 (dealt-out inputs) had nothing to test, since no input was kept. In 20 deals the step kept 1 of 1,820.

## Could the search have missed something? (after_check.py, written after the result to check Fable's review; reports only)
| Made-up input | Really worth (30 tries) | Kept |
|---|---|---|
| Years 2-3 average + noise 16 | -0.0101 | 92% |
| Years 2-3 average + noise 24 | -0.0038 | 58% |
| Years 2-3 average + noise 32 | -0.0019 | 26% |
| Hit (1 or 0) + noise 1 | -0.0137 | 28% |
| QB only, Years 2-3 average + noise 12 | -0.0069 | 70% |

(First filed with the worth averaged over 4 tries, which ran high; Fable caught it.) So the weak spot is an input that tells hits apart without moving the average. To cover it, each input was put in by itself, unchosen, at every position. **Only late form at QB stands out: -0.0227, 90% range [-0.0668, +0.0187], against 2.0's own QB form, which the tab doesn't show.** The rest run from -0.0062 (games missed, QB) to +0.0199 (QB rushing), and over all four positions every one but late form is worse.

## January's items for this tab
| Item | What this shows | Builder's advice |
|---|---|---|
| PR #4, late games weighted more at QB and TE (held) | **The 2024 class can't settle it** (out/gate.txt). One class is about 6 QBs and 12 TEs. If the new odds were exactly right they would clear a fair margin 11% of the time at QB (3% for luck) and 13% at TE (6%). QB and TE together: 57% with three classes (48% to 65% by which classes they look like), 74% with five (10% for luck), a best case. Its lead against the tab (QB -0.0105, TE -0.0202) rests on few players: without the three it helps most, +0.0261 and +0.0014; without those and the three it hurts most, -0.0187 and -0.0035. PR #4 filed the live model as TE's rival; there it is -0.0430, but most of that lead is 2.0's own | Hold it; don't judge it on 2024 alone. Grade QB and TE together once 2024, 2025 and 2026 have finished (January 2029). That is a new rule, not the one PR #4 filed: it and its margin are filed before any 2024 row is opened. The owner's call |
| R80, healthy or played games, on 2011-2023 | WR +0.0003, RB -0.0034, TE +0.0029, QB -0.0047 for the way it ships (a minus: the shipped way is better); every 90% range takes in 0, RB's only just (+0.0001) | Settled: keep what ships |
| J63, a ceiling on the odds | A different model (Year 2-3), so not run here. On this tab, answer still open: at 75% and up it said 91% and 22 of 27 hit (81%). That leans the way Year 2-3 does, on too few to act | For this tab, not now. For Year 2-3 its evidence from 2011 is on file: 26 of 35 hit at 75% and up, given 87% (y2_retest) |
| A new gate for 2.0 on the 2024 class | There is no new form to take to it | Not needed |
| M, the shared Year 2-3 update, the prospect refit | RB and QB on this tab are the live rookie model converted, and every position starts from draft-day odds. They move when those do | Rebuild and regrade the tab after them |
| The next class | `NOW` in build.py must move | A chore for the season's turn |

## What could help
A new kind of information, not another way to add up his stat line: routes and targets per route were tried on the Year 2-3 target only, and college data is already in draft-day odds. **More classes help most: 13 to 39 hits a position is the limit here.**

## Where I'd look hardest for my own error
1. **The filed self-test missed a path.** It fed a made-up signal only through the simple inputs. I tested the per-game path (`xfp`, `fd`, `share`, `mix`) after the choosing step had printed: it finds a signal (-6.9, -6.4) and ignores noise (path_check.py). It changed nothing.
2. **The choosing step is strict, and it asks all four positions at once.** An input that helps only one position can miss. Late form at QB is the case to know: put in unchosen it took -0.0227 off 2.0's own QB form, which is itself +0.0160 behind the tab, so about -0.007 against what is shown, on 84 QBs. That was seen before, on these classes.
3. The yardstick for choosing is his Year 2-3 average, not the hit. An input that matters only for the very best could slip by.
4. gate.py was written after the run. It says how much one class can tell, not whether PR #4 is right. **Its first version was wrong:** it gave "14% against 10% for luck" and left out ties, so luck was really 3% and 6% (Fable). It now counts every set of answers for one class.
5. There is no walk-forward view; the plan should have said so. Each class is graded by fits on the other twelve, later ones included. A form that failed the easier test wasn't taken further.
