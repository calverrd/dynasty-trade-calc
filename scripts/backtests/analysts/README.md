# The four analysts' recipes on the Prospects 2.0 model (run once a position, Dec 28 2026)

**Answer: none of the 13 passes.** Each analyst's recipe, rebuilt from free files, was added to today's 2.0 model. No single recipe makes it better at any position. The average of all of them at receiver came closest and missed. Plan, rule and code were filed before the run (PLAN.md, df98a76). **Fable's check (Dec 28): stands; every number reproduces in separate code, and two explanations below were wrong and are corrected.** Nothing on the site changed.
Drafted players of 2011-2023, 13 classes, each held out: WR 414, RB 283, TE 183. Error is the average log loss over the position's marks, new minus the tab's; below 0 is better. Ranges are 90% divided by the position's looks.

| | Error [range] | Classes better | Pairs right against the tab, in 100 | Rules held |
|---|---|---|---|---|
| **WR** McFarland | -0.0011 [-0.0057, +0.0034] | 7 | -0.05 | 2 of 7 |
| Heath | +0.0011 [-0.0043, +0.0081] | 7 | -0.78 | 0 |
| Elequin | +0.0009 [-0.0056, +0.0081] | 7 | -0.37 | 0 |
| Gilworth | +0.0011 [-0.0083, +0.0080] | 4 | -0.30 | 1 |
| **Average of the tab and the four** | **-0.0026 [-0.0052, +0.0001]** | **11** | +0.17 | **6** |
| **RB** McFarland | +0.0018 [-0.0037, +0.0062] | 5 | -0.56 | 0 |
| **Heath** | **-0.0052 [-0.0099, +0.0004]** | 9 | -0.27 | 5 |
| Elequin | -0.0037 [-0.0133, +0.0085] | 10 | -0.51 | 4 |
| Average | -0.0036 [-0.0076, +0.0009] | 10 | -0.30 | 5 |
| **TE** McFarland | +0.0009 [-0.0087, +0.0120] | 6 | -1.57 | 1 |
| Heath | +0.0005 [-0.0082, +0.0107] | 7 | -0.63 | 1 |
| Elequin | +0.0001 [-0.0119, +0.0144] | 8 | -1.64 | 3 |
| Average | -0.0018 [-0.0089, +0.0066] | 8 | -1.28 | 3 |

## The two near misses
- **Receivers, the average.** It holds every rule but the first, and misses that by 0.0001 (above 0 on all 200 redraw seeds Fable tried). **It is still a miss:** the bar was set before the run, and these classes have had several hundred looks. If real, it is small: 0.9% less error, 0.17 more pairs in 100. **It is not just averaging,** as this file first said: with the college numbers dealt out, the same average is worse than the tab (+0.0012). The gain comes from Gilworth's two inputs (`epa`, `catch`); without him it is -0.0011 [-0.0042, +0.0026].
- **Running backs, Heath's** (yards from scrimmage a game, last season's share of targets). 1.6% less error, but the order is no better: the same 19 hits in its first 36 names by hit odds. Rebuilt from the raw files by Fable it halves (-0.0028 [-0.0083, +0.0036]). A lead on the odds, not on who to draft.

By the filed rule both are closed on these classes. No second version, no wider range.

## What it means
As built, no analyst's recipe improves the model. McFarland prints the same of his own: .02 over his draft value curve.
**One lead survives, and it isn't a pass.** Gilworth's row fails because of the boosted trees, not his inputs: 150 trees on about 380 players predict badly (+0.0252 alone, Fable). His expected points and catch numbers in the tab's own fit, without trees, come to -0.0066 [98% -0.0121, -0.0008], better in 8 of 13, and hold rules 1 to 6; the order is no better (-0.18), so rule 7 fails. Fable looked at that form after the results, unfiled, on heavily used classes. It agrees with p2_more's `epa` (-0.0037 [-0.0092, +0.0015]). The place for it is the frozen January EPA test (`prospect_ideas_lab/JANUARY_SPEC.md`), which this lab doesn't close.
**What this can't answer:** anything a route, contested catches, broken tackles and yards after contact are PFF's. The real ones are untested **at RB, TE and QB**. [Corrected Dec 29: at WR four of them were tested on Dec 11 with the owner's own downloads (NOTES, "Closed, Dec 11: pre-draft PFF college receiving data", lab 48): yards and targets a route, route grade and depth of target, 263 receivers of 2015-2023, none passed and none beat draft slot alone.]

## Where I'd look hardest for my own error
1. **Stand-ins.** First downs a team pass isn't first downs a route. A fail here is about the free version.
2. **Rule 6 is easy.** Dealt-out numbers add noise, so most forms beat them; it can't tell a good input from a harmless one. Rule 1 did the work.
3. Class-year factors and tree settings are Gilworth's, tuned by him partly on these players. The trees are what sank his row.
4. The recipes were built from write-ups the owner passed on and public pages, not from the analysts' code.
5. 14 hits at TE. Only a large effect could show.
