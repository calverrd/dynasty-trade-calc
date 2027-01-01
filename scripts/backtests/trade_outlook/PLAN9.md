# J103: a rebuilder's chance with the lineup he will have
Filed Dec 31 2026 with its code, before any real result of this form was read. Nothing here changes the site; a trade recommendation waits until after Week 18.

## Why
J102's chance for a rebuilder (seasons two and three) leans on this season's lineup. Its side checks found where that goes wrong: he gets a running back of 27 or older who lifts his lineup by 10% or more, the chance says 62, and 51 of 100 helped (PLAN8, "Side checks"). J73 passed a reading of what each man scores in seasons two and three from his price and age. This puts that reading in the card's place for this season's lineup.

## The forms (two looks)
Both: the chance that a trade adds points in seasons two and three = a logistic line on **the change of the later lineup** (each man at his expected points over a replacement in seasons two and three, the best man in every spot, before and after, in %; its square root with its sign) and **the page's 2-year line**. Nothing else.
- **plain:** a man is read from his price at his position, his age and whether he's a rookie (J73's F1 + F2). Small enough for the page: a few numbers a position.
- **full:** J73's own answer (also last season's rate, games and touches, and this season's price).
Every reading and every line comes from summers that share no season with the one graded. Leagues, trades, rosters and grading are J74's and J102's: 108 made-up leagues, summers 2015-2023 (9; no dynasty prices exist before 2015), results through 2025, players only, near-even trades, rebuilders' sides (70,938, of them 53,012 in the 12-team types that decide).

## The rule, for each form, against J102's own form on the same rows
1. A lower miss (Brier): the low end of the average over nine summers above 0 (Student's t, one-sided 97.5%: two looks share 5%).
2. Better in 7 of 9 summers.
3. Not worse in any of the four league types.
4. Said and happened within 5 points in every fifth.
5. The blind spot (gets a running back of 27 or older, lineup now up 10% or more): within 8 points, and closer than J102's form. The other way round is printed, not ruled on: it holds a quarter as many sides and was 8 points off on shuffled results.
6. Better on average over the summers that share no season (2015, 2017, 2019, 2021, 2023).
If both pass, **plain** is the one to use unless full is better by 0.1 or more. The worth two summers later is printed without a rule.

## What follows
A pass changes nothing now. It joins PLAN8's January test on the summer of 2024, which nobody has read: no line fitted again, and it replaces J102's rebuilder form only if its miss is lower there too and no fifth is more than 8 points off. A fail: J102's form goes to January alone, and its card says nothing it can't know about old running backs (the blind spot goes into the words).

## Seen before the real run
- J102's results and side checks on these very trades, so **point 5 looks at something already seen**; points 1 to 4 and 6 are about new numbers. J74 had this reading (full) order a rebuilder's trades a little better than the card's total (+0.05, low end just under 0).
- One shuffled run: plain +0.07 [-0.05], full +0.06 [-0.07], both fail, as they should: a man's results are dealt within his position and price, so his age says nothing there.
- Four shapes for the later change on the same shuffled rows: straight (furthest apart 13 points), square root (5.4), straight but held at 25% (12.7), power 0.7 (8.9). The square root, as in J102's part 3.
- Self-test `check_later.py`: 13 of 13.

## Where I'd look hardest for my own error
1. **The question came from these rows.** I chose to look at old running backs, saw the miss, then wrote this. The later reading itself is J73's, made before; but only the summer of 2024 is a clean test.
2. The readings are fitted on the same nine summers as the trades. `W.far` keeps out every summer that shares a season with the graded one, for the readings and for the lines; a mistake there would flatter both forms (the self-test changes a summer's neighbours and checks that its readings stay).
3. "Helped" is graded on rosters that never change again for three years.
4. The later lineup and the 2-year value line overlap: both hold age. The line may split them oddly from summer to summer.

## Result, part 1 (Dec 31 2026, run once on commit 9d0e3f0e; `out/later.txt`)
**Both forms FAIL.** Miss x100, lower is better: J102's form 20.91, plain 21.37, full 21.22. Plain is -0.47 [low end -0.81], better in 1 of 9 summers; full -0.31 [-0.59], 1 of 9; every league type down. The one thing they do is what they were built for: with an old running back coming in they said 50 and 51 where 48 happened (J102's form 61). So this season's lineup tells more about seasons two and three than a reading of those seasons does, and it can't be left out.

## Part 2 (filed after part 1's result, before its own run): both lineups in one line
**The form:** J102's own three parts (this season's lineup, the 2-year line, age, in the card's points) with the plain later lineup beside them. One look; with part 1's two it shares 5% (one-sided 98.33%, t 2.566). The same six points against J102's form.
**What it is worth:** this form is suggested by two results on the same trades, so a pass only earns it a place in January's test on the summer of 2024, beside J102's. A fail ends the matter: J102's form goes alone and the card says in words what it can't see about old running backs. No third part.
**Seen before this run:** part 1; one shuffled run of this part (+0.08 [-0.03], fails on point 1 alone). Self-test: 15 of 15.

## Result, part 2 (Dec 31 2026, run once on commit d25b4fd6; `out/later_both.txt`)
**FAILS on points 1, 2, 3 and 5.** Miss 20.87 against 20.91: +0.04 [low end -0.05], 6 of 9 summers, league type C down by 0.01. The blind spot stays (said 61, happened 48): beside this season's lineup the later one gets too little weight to correct it. **So J102's form goes to January's unseen summer alone**, nothing here joins it, and no third part is run.

**What the January card does about it (words, no number changed):** when a rebuilder gets a running back of 27 or older who lifts his lineup by 10% or more, the card adds "Counts his lineup as it is now. With a back this old, trades like this helped less often than it says (48 in 100 where it said 61)." And a chance is never shown above 75: for contenders everything said at 75 and up came true about 74 times in 100 (615 sides, `out/sides.txt`).
