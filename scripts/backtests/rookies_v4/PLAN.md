# Rookies 2.0, one position at a time (filed Dec 28 2026 with its code, before any real input is scored)

Owner, Dec 28: "Instead of asking all four positions at once, why don't you attack each position individually? Look at things that might be more proven for each position. Study other positional rookie/prospect models." Builder: Opus 5.6. Checker: Fable 5.2. Lab only: the tab doesn't change from this, and the pause holds.

## What other work says (read Dec 28)
| Position | Finding | Source, and how good it is |
|---|---|---|
| WR | Rookie yards per route: 2.00+ on 250+ routes, 11 of 12 later had a WR1 season; 1.50-1.99, 10 of 33; 1.00-1.49, 4 of 39 | FantasyPros, Feb 2020, 165 rookies of 2010-2018. Not set against his points or draft slot |
| WR | Receivers who broke out in Years 2-3 had more first downs a route (8.9% against 7.8%) and target share (19% against 15%) as rookies than those who broke out later | A public article, search summary only. Small groups |
| WR | Plain rookie production predicts Year 2 best | A paid site, 2025, search summary only: the page is paywalled |
| RB | Receiving yards (0.50), catches (0.47) and routes (0.39) a game go with next season's points; the first rushing stat is more than six places down. Targets a game repeat (0.70); yards a carry doesn't (0.16) | A fantasy site, search summary only. Backs with 100+ touches, not rookies |
| TE | No study of rookie seasons with numbers found. Yards a route is called a solid sign | A fantasy site, 2023, a list of cases |
| QB | Rush attempts a game repeat most (0.89). Sack rate: 0.50, 0.20 and 0.04 in three studies. Passing efficiency and touchdown rate don't hold | Three public studies (one of 47 QBs since 2006), partly search summaries |
| All | Teams give early picks more chances | Common ground, no number read |

None of them asks our question: does it say something his points and draft-day odds don't?

## The inputs, and the only way each may push
| Position | Inputs |
|---|---|
| WR | yards a route up, first downs a route up, earlier pick up |
| RB | targets a game up, receiving yards a game up, rushing yards over expected a carry up, earlier pick up |
| TE | yards a route up, first downs a route up, younger up, earlier pick up |
| QB | rush attempts a game up, sack rate down, late-season form up, earlier pick up |

Routes are his share of snaps times his team's dropbacks, a stand-in: free route counts don't go back to 2011. Snap counts start in 2013, so the classes of 2011 and 2012 have no route rates and get no push from them (a data limit; those classes still count).
Rates are pulled toward the position's average by 100 routes, 50 carries, 100 dropbacks or 4 games.

## How it works
Start from the odds the tab shows today at that position (WR, TE: 2.0's own form; RB, QB: the live model converted). Take the part of each input that his points and draft-day odds don't already explain. Fit one push for each input, never against the filed direction and held small, the same at all six marks. Each class is graded by pushes fit on the other twelve, from odds worked out without it.
This replaces rookies_v3's keep-or-drop step: nothing has to clear a line first, and no position waits on another.

## Rows
Classes 2011-2023 (13), rookies with 2+ games, season end: WR 327, RB 228, TE 138, QB 84. 2011 is the floor; 2023 is the last class with three seasons. Nothing of 2024 on is read. No walk-forward view: with 13 to 39 hits a position the early years would have almost nothing to fit on; every class is held out instead, so later classes help grade earlier ones.

## The four tests (k = 4, one a position; 98.75% ranges)
A position passes if all four hold:
1. error at the hit mark at least 0.005 lower;
2. error over the six marks together lower, range wholly below 0 (more to go on than 13 to 39 hits);
3. better at the hit mark in at least 7 of 13 classes;
4. at most 1.25% of 400 runs with the inputs dealt to other rookies of the position do as well over the six marks.

**A pass changes nothing on the tab.** It is frozen and taken to the 2024 class in January, by a margin filed first. **A fail** closes these inputs at that position on these classes. Each input by itself is printed with no verdict.

**My odds of a pass:** WR 15%, RB 12%, TE 10%, QB 15%.

## Seen before filing (`check`, out/check.txt)
Today's odds come back at all four positions. Made-up inputs: pure noise never passed rules 1-3 (0 of 144). At the filed strength (0.3) an input as good as his Years 2-3 average plus 8 points of noise passes 11 of 12 times at WR, 12 at RB and QB, 6 at TE. I looked at 0.15, 0.3 and 0.6 on made-up inputs only and kept 0.3, the value I started from.
Each input's average, spread, tie to his points and top five names were printed. **No real input was scored.**

**Seen earlier, on these same classes, so not clean:** late form at QB (-0.0227 against 2.0's own form, rookies_v3); age at TE (+0.0018); receiving points at RB (-0.0012), rushing points at QB (+0.0199); first downs a game (nothing). Targets a route were tried on the Year 2-3 odds for 2016-2023 (-0.0029, range through 0). A pass at QB that rests on late form is worth less for that.

## Where I'd look hardest for my own error
1. About 26 forms have now been scored on these classes. The deals and four-test ranges cover this lab, not the ones before it.
2. For a class held out, today's odds for the other twelve come from fits without it, but the draft-day odds behind those fits still saw the other classes' answers. That can only bend the size of a push.
3. Snap share times dropbacks counts plays where a TE stays in to block, so his yards a route run low.
4. The deals move the leftover part of all inputs together. That keeps their ties to each other and breaks their tie to him.
5. TE has 13 hits. A fail there says little.
