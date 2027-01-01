# J154: can second-year seasons teach Rookies 2.0 how much a season tells? Written, tried on made-up results, not run

Jan 1 2027. No real result has been scored with it and no look is used. Nothing on the site changes from this.

## Why
The owner, Jan 1: "sounds like nothing was found to make our projections, prospects, and rookies better?" and the night before: "Keep going. Push harder."
`more_classes/` read the page's own form on half the classes: its error was 0.0059 higher, and its plan had said that over 0.005 means "borrowing strength is worth more work (more young seasons to learn from, more sharing between positions)". Sharing between positions was tried (Rookies, Amendment 11). **More young seasons weren't.**

## The idea
Rookies 2.0 says the chance that a man's best two of his next three years reach each mark, from what was expected of him before the season and his points a game in it. The same question can be asked a year later of the same men: before his second year something was expected of him, he had a season, and then came Years 3 to 5. If a season tells about as much at 23 as at 22, those rows teach the fit what a point a game is worth, and the fit gets nearly twice the men.

- **Rows added:** every drafted man of the classes 2011-2021 in his second year, out of the league or not. Result: the best two of Years 3, 4 and 5, averaged (QB: the best one). 2021 is the last class whose Year 5 (2025) is over. No result of the classes of 2024 to 2026 is read, and the class of 2023's isn't either.
- **What was expected of him** going into it: Rookies 2.0's own odds at the end of his rookie year, as one number, by fits without his class and without the class being scored.
- **The four forms, their average and the stretch are the page's** (`rookies_v2/ahead.py`, `blend`). Two columns more: a level of their own for second-year men, at the start of the season and at its end. How hard points are pulled toward what was expected is learned for second years from second years.
- A second-year season weighs as much as a rookie's (`WEIGHT` 1; not fitted, no other tried). The stretch is learned on rookies only.
- Both arms use the draft day, games 4, 8 and 12 and the season's end (the page's own fit uses every game).

## Who
939 drafted rookies of 2011-2022 with a finished Year 4: the page's men. Each class is scored by fits that never saw it, its men's second years included.

## The rule it would have had (one look, 99% range; all five)
Error: log loss over the six marks. Every man counts once, his four moments (games 4, 8, 12, the end) averaged. Ranges redraw whole classes.
1. Lower than the page's form, with the 99% range under 0.
2. By 0.002 or more (about 1% of the error). Smaller isn't worth a second table of seasons to keep up.
3. Lower in 9 or more of the 12 classes.
4. No position shown worse (its 95% range wholly above 0).
5. The order of players no worse.

It isn't to be tried in another form on these classes (another weight, year or set of positions) unless a trial first finds a planted effect.

## Tried on made-up results first
In `out/trials.txt`. The rookies' results were dealt from a line on their real odds and seasons, with misses as wide as the real ones, and the second years' from the same line: a world where the idea is exactly true.

**It can't be found there: 0 of 12 tries pass, none has its range under 0, and the middle gain is 0.0010, half the smallest size worth building** (order +0.10 pairs in 100). So it isn't run on real results. In a real world a second-year season won't tell quite the same, and the gain would be smaller still.

Why so little, when half the classes cost 0.0059? Probably because the two kinds of rows are the same men with the same later seasons, and the fit spends part of what they bring on a level of their own and on what was expected of them. The made-up world isn't simply too easy a place to see it (Fable, check 35, its own run): there, learning from half the other classes costs 0.0054 (middle of 4 tries, 0.0023 to 0.0117), against 0.0078 on the real results in the same design. `more_classes/`' line ("worth more work") is answered: **more rookies would help a little; the same men a year on hardly do.** Nothing here says what other men would bring (undrafted rookies, classes before 2011, which the floor rules out).

One try with another seed came first, to time it. A world where a season counts a third less at 23 was stopped early, and one where it says nothing wasn't tried: with no passes in the best case there was nothing left to learn from them.

## Where I'd look hardest for my own error
- **The same men twice.** A man's second year and his rookie year are both rows, and his Years 3 and 4 are in both results. They are always left out together, by class, so the scored class is clean; but the rows are worth fewer than they count, which can make the fit too sure. Ranges redraw classes, so that shows in the range, not hidden.
- **What was expected** comes from fits that saw other classes' results, as the draft-day odds on the page do.
- **Men out of the league** in Year 2 are rows with no games. Left out, the fit would learn only from those who lasted.
- The classes of 2011-2022 have had many looks for Rookies. One more good-looking result among many is what the 99% range and the smallest size are for.
