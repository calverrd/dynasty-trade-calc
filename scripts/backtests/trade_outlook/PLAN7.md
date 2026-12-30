# J79. Are the Trade Chart's contender and rebuilder tags right? (filed Dec 29 2026 with its code, before the real run)

Owner, Dec 29: "Double check its contender and rebuilder buy and sell tags." And, for all of this work: the long run is two to three years, on the 2.0 hit rates.

**Why.** The tags (`strategyTagMap` in index.html, N85) say whom a contender or a rebuilder should buy or sell. Their record on the page is from 2020-2025, the seasons most of the rules were chosen on (N85), it reads the regular season, and a rebuilder's is trade value a year later, not points. Nobody has asked whether a rebuilder's BUY goes on to score more in seasons two and three, or how the tags do in the summers before 2020.

**A second look at J74's leagues and summers,** and the first at this question.

## What is graded
- **Who is tagged:** the page's own rule on the page's own values for J74's made-up leagues, one summer at a time, 2015-2023 (nine summers; real dynasty startup drafts start in 2015, and 2023 is the last class whose third season is over). Four league types: three of 12 teams, which decide (A, C, D), and one of 24 (B), printed beside them. `tags.py` holds a copy of the rule; `page_tags.mjs` ran the page's own function on all 36 leagues and every man's tag agreed for the parts it can see (the contender's two tags and the rebuilder's age-28 one: 36 of 36). The young BUY, the age flag and the "price ahead of the production" SELL need odds and last season's points from that summer, so they are held to hand-made cases (check_tags.py), and to the file the page reads: his points a game in the latest season of 8 games or more, one or two back, to one decimal, a tight end's at 1.5 a catch (`write_ppg`, refresh_rookies.py); his age to one decimal.
- **The odds behind the young BUY and the last SELL:** the 2.0 odds, from fits that never saw the man's own class (J77's files). The live page uses the older models' odds, so this grades the rule the page is moving to.
- **Not graded:** the two injury tags. An August price list doesn't say who is hurt.
- **What the man did:** a contender's tag, his points this season; a rebuilder's, his points in seasons two and three together. Points as in J74 (each league type's scoring, over a replacement, results through 2025).
- **Against whom:** the men priced beside him. Everyone at his position that summer is put in eights by price; his mark is what his price usually brings (J73's fit, without the summers that share a season with this one), plus how far the other seven ended from theirs. A tag gets no credit for sitting in a part of the market where everybody beat the fit.
- The figure for a summer: the tagged men's points beyond that mark, in % of what their prices usually bring, averaged over the three 12-team types. Those three tag nearly the same men (A and C differ on 6 rebuilder tags, C and D on none), so they are one list scored three ways, not three tests.

## The rules (N278)
**1. Each of today's six tags,** at its own horizon, over nine summers:
- **HOLDS**: on its right side (a BUY above, a SELL below) with a one-sided 95% range that doesn't reach 0, and right in 7 of 9 summers. A rebuilder's tag must also be on its right side over 2015, 2017, 2019, 2021 and 2023 together, the five summers whose seasons don't overlap (J73's bar; the same man carries the age SELL into the next summer 40% of the time, the young BUY 22%, Fable's count).
- **WRONG WAY**: the same range lies on the other side of 0 (a rebuilder's, over those five summers too).
- **NOT SHOWN**: neither.

**2. A list picked by points instead of rank gaps.** As many men as the page tags that summer. A contender buys the men whose price this season says most points beyond what their dynasty price brings, and sells the fewest; a rebuilder the same with J73's reading of seasons two and three (price, age, last season, this season's price). Four lists (contender BUY and SELL, rebuilder BUY and SELL). A new list **passes** when it is better than today's (1) with a low end above 0 at 98.75% (95% shared over four lists), (2) in 7 of 9 summers, (3) over 2021-2023, (4) in each 12-team type, and a rebuilder's list (5) over the five summers that don't overlap.

**What the test can and can't see** (forty deals with a real effect put in: every tagged man right by that much of what his price brings):

| Tag | Half its range | HOLDS if really 20% | 30% | 50% |
|---|---|---|---|---|
| Contender BUY | 16% | 20 of 40 | 34 | 40 |
| Contender SELL | 11% | 20 of 40 | 31 | 37 |
| Rebuilder BUY, the young one | 29% | 12 of 40 | 22 | 38 |
| Rebuilder SELL, age | 23% | 9 of 40 | 11 | 18 |
| Rebuilder SELL, WR / TE 28+ dearer this season | 50% | 4 of 40 | 5 | 7 |
| Rebuilder SELL, price ahead of the production | 25% | 5 of 40 | 7 | 19 |

So a tag that is really worth 20% holds half the time for a contender, 12, 9 and 5 times in 40 for a rebuilder's young BUY, age SELL and price-ahead SELL, and the age-28 SELL can't be shown either way. A SELL has a floor besides: a man who was going to score nothing can't score less. A new list has to lead today's by about 18 points of % (contender BUY), 15 (contender SELL), 50 (rebuilder BUY) and 22 (rebuilder SELL) to clear its low end; the rebuilder BUY list can't pass in practice. **NOT SHOWN and FAILS read "too few to tell", not "wrong".**

**What follows.** Nothing on the live page changes from this before Week 18: a tag is a recommendation. HOLDS: the page may say so, with its size. NOT SHOWN: the tag's own tooltip says it hasn't been shown at that horizon, and whether it stays goes on the January list for the owner. WRONG WAY: on the January list to go. A new list that passes goes on the January list as the replacement, to be graded once more on 2024-2026 before it's shown.

Printed, no rule: points a man; how many of the tagged went the right way, beside the men without the tag; the other horizon; against men of any position at the same price; the market's price two summers later (2015-2021); 24 teams; each summer.

## Seen before filing
Trials on dealt results only, while the code was written.
1. The first printed, by mistake, one real figure for each of today's tags: the market's price two summers later, against the price's usual (contender BUY −4%, contender SELL +11%, young BUY +23%, age SELL −38%, age-28 SELL −17%, last SELL −25%). They carry no rule. The later prices are dealt too since.
2. Twenty deals, tags against the fitted price alone: the young BUY came out +24% on average and "held" in 5 of 20, the last SELL −8% and in 3 of 20. The men priced around them had beaten, or missed, the fit whether tagged or not. That is why the mark is the neighbours' now. No real points were read.
3. Forty deals of the points themselves, against the neighbours: the contender's SELL "wrong way" in 8 of 40, because dealing points inside an eight flattens the price in it. What is dealt since is how far a man ended from his price.
4. The first code filed (479d278c), forty deals: each tag's average within 5% of 0; HOLDS 9 and WRONG WAY 9 of 240 readings; the new lists pass 4 of 160.
5. **Fable read that version (Dec 29): fix first.** The copy of the page's age SELL was wrong in three ways (a tight end's catch at 1.0, last season only, ages and points not rounded), 41 rebuilder tags in each league type; a rebuilder's overlapping summers had no bar; the plan didn't say what a real tag would need; seven broken versions got past the test, and `men()` had none. All taken; 40 broken versions are caught now.
6. **The code as filed now, forty deals:** each tag's average within 4% of 0; HOLDS 10 and WRONG WAY 12 of 240; the new lists pass 4 of 160. The deal gives a man new results each summer, so it can't show the overlap; the five summers are there for that.
7. A deal among eight leaves a man his own result one time in eight, so a trial's average leans a little towards the real answer. None of the six leans by two of its own standard errors (the young BUY most, +3.9%, 1.6 of them).

8. **Fable's second reading (Dec 30, on 1531a1f2): run it.** Its own rebuild of the page's file from the weekly stats agrees with the age flag on all 2,823 man-summers; the forty deals come out the same line for line. Added here from it, before the run, with no change to the code or a rule: the two carry-over figures and the wording above; and that **the five summers apart do almost nothing against the overlap** (0.0 points of the luck rate at every overlap it tried). The overlap is small: it puts a tag's luck rate near 6% instead of 4%. Twelve of its 58 planted breaks got past the test (the filed code is right in each); the test takes them up after the run.

## Where I'd look hardest for my own error
1. **Summer only.** Tags show all year. In the season a gap between the two prices means something else (an injury, a new role); the 2020-2025 record on the page is the only look at that.
2. **Partly in-sample:** the age table behind the age SELL and the age-28 cut were read off seasons in this window, and J73's reading was picked on these same summers (its fits leave the summer out, the choice of it didn't).
3. **Few men.** Some tags have two or three a summer. NOT SHOWN then means too few to tell, not wrong; the count is printed beside each.
4. The neighbours include other tagged men, which pulls a real difference toward 0.
5. A rebuilder's seasons two and three overlap from one summer to the next, so nine summers are fewer than nine for him. The five summers apart are asked for, which hardly helps (point 8 above); the range itself still counts nine.
6. The dynasty prices are startup drafts' places turned into the page's values (one QB; superflex places from the experts' lists), not KeepTradeCut's own. A gap on the live page mixes two sites' opinions; here it mixes two kinds of draft.
7. Six tags: by luck alone about one run in four has a tag that HOLDS, and about as many one that goes the WRONG WAY (10 and 12 in 40 deals).
8. **The contender's tags are close to a foregone HOLDS.** They say this season's price knows more about this season than the dynasty price does, which J73 already showed. Their size, and the new list, are the news.
9. A third-year man's odds are from the end of his rookie year, two summers old, and from before the page's holds.

## Result (Dec 30 2026, once, commit f8e9de9c, after Fable's RUN; out/tags.txt)
Nine summers, 2015-2023, results through 2025; a figure is in % of what the men's prices usually bring, against the men priced beside them.

| Tag | Points beyond the men beside them (90% range) | Summers | The right way, beside those without it | Men | Verdict |
|---|---|---|---|---|---|
| Contender BUY | +53% [+39, +68] | 9 of 9 | 49% / 35% | 210 | **HOLDS** |
| Contender SELL | -33% [-42, -25] | 9 of 9 | 76% / 59% | 259 | **HOLDS** |
| Rebuilder BUY, the young one | -11% [-33, +10] | 4 of 9 | 37% / 35% | 54 | not shown |
| Rebuilder SELL, age | -48% [-74, -21] | 8 of 9 | 75% / 64% | 93 | **HOLDS** |
| Rebuilder SELL, WR / TE 28+ dearer this season | 0% [-45, +45] | 4 of 9 | 68% / 65% | 57 | not shown |
| Rebuilder SELL, price ahead of the production | -38% [-57, -20] | 7 of 9 | 71% / 64% | 119 | **HOLDS** |

- **Contender BUY and SELL do what they say this season,** by a wide margin, every summer. As point 8 of the errors says, that was close to foregone; the size is the news. Half the BUYs still did no better than their price: the average comes from those who did.
- **The contender's BUY costs value later:** those men were 11% behind at the market two summers later, and the contender's SELLs 11% ahead. The page's two columns say that already.
- **The rebuilder's age SELL and the price-ahead SELL hold** in points over seasons two and three.
- **The young BUY isn't shown in points.** The men it names did gain at the market two summers later (+21%; that figure was seen before filing, no rule). So it reads as a bet on price, not on points, and the page should say which.
- **The age-28 SELL isn't shown.** With half a range of 45% this test couldn't have seen it either way.
- **No list picked by points beats today's.** Contenders: worse than the tags in 8 of 9 summers (BUY) and 9 of 9 (SELL). A rebuilder's points BUY list was ahead (+30 points of %, 6 of 9 summers), but its low end is -23, and the plan said beforehand it couldn't pass in practice. Rebuilder SELL: worse.

**What follows, by the rule above** (nothing live changes before Week 18). The page may say the four tags held, with their sizes. The tooltips of the young BUY and the age-28 SELL will say they haven't been shown to score more, or less, in seasons two and three; whether they stay is on the January list for the owner.
