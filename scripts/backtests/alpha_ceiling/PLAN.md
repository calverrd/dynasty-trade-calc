# J94: do "alpha" receivers have higher ceilings?

Filed Dec 30 2026 with its code (`ceiling.py`), before its run.

**Owner (Dec 30), after J92:** "My theory is that alphas often times have higher ceilings than betas do." And: "Kind of like our elite signal for tight end prospects. I was wondering if it worked like that or not."

## What is already seen
J92 used the same men and the same three lines (5'11"+, 195+ lb, BMI 26+). On whole-inch heights it showed that alphas and the rest average the same over their best two of Years 1-3 (5.9 and 5.8 a game), are level at 8 and 10 points, and drift apart from 12 up: 14+ was 26 of 192 against 10 of 175, 16+ 7% against 4%, 18+ 3% against 2%. That is what a higher ceiling looks like (with the right labels: 28 hits of 217 against 11 of 197, both 5.5 a game), so **look 1 is half answered before it starts** and can't count as a second proof. Looks 2 and 3 use seasons and games nobody has split by size here.

## Sizes
The owner: "That's using height, weight, and bmi from combine I should add." They are the Combine's, but nflverse's file rounds heights to whole inches, and 5'11" and a BMI of 26 both turn on eighths of an inch. Fable's read of J92 found it: Nacua (6'1 5/8", 201 lb) and Smith-Njigba (6'0 5/8", 196 lb) are alphas, and J92 had them as not. So the labels are made again before this runs (`labels.py`, `labels.csv`):
- 325 of the 414 drafted receivers: the owner's Hit Rates sheet, made with exact heights, and the whole-inch sizes say the same.
- 46: his own pre-draft table on Wikipedia (Combine or pro day, CC BY-SA), asked for only where those two disagree or the sheet has no label. 43: the sheet alone, mostly men with no size in the Combine file. (Filed as 44, 44 and one on whole inches alone; the reader missed one way of writing eighths, and one page was saved a minute after the file. Put right after Fable's check: no man's label changed.)
- 217 alphas, 197 others. 17 labels change from J92's. A.J. Green stays "not an alpha" by a hair (BMI 25.9; the sheet calls him one).

## The three looks
Drafted receivers of 2011-2023 (13 classes; 2024 on stay shut), seasons 2011-2025 (2026 isn't over). A season counts from 8 games. A **top season** is one of the 12 best receivers by PPR points a game.
1. **A top season in Years 1-5,** beside Prospects 2.0's held-out odds (and how many of the five years have been played).
2. **A top season in Years 4-7,** beside what he did in Years 1-3: of two men who started the same, does the alpha go higher later? Everyone counts, also men who were out of the league by then.
3. **Huge weeks:** games of 25+ points, beside his own average that season, in seasons of 8+ a game. Two men with the same average: does the alpha have more of the big ones?

Each is one weight for "alpha" in a logistic. The range comes from redrawing men. **A look says "higher" if its 98.3% range is above zero** (three looks, 5% between them).

## What follows
- Nothing changes in Prospects or Rookies 2.0, whatever comes out.
- **Like the tight ends' elite signal?** That one works as a gate: 0 of 71 tight ends under 15% of their team's receiving yards reached 17+ a game, and every one who did had 17% or more. Alpha is held to the same picture: how many top seasons came from men who aren't alphas. If looks 2 or 3 say "higher", a badge can be proposed for January, in words that fit what was seen; if only look 1 does, it stays J92's lead.

## Reported, no rule
Look 1 and 2 by where he was picked; the share of duds (under 8) at the same average; huge weeks by size of season; how good the middle, the top quarter and the top tenth of each group got.

## Self-tests, before the run
Made-up results on the real men (`--check`, out/check.txt; 200 worlds each). The first draft drew its ranges by redrawing the 13 classes; a look then passed in 4 to 6% of worlds with nothing in them, so looks 1 and 2 redraw men too. **What it can see is little:** looks 1 and 2 find a doubling of the odds about one time in three or four, so "can't tell" there is weak evidence of anything.

## Where I'd look hardest for my own error
- Looks 1 and 2 have few men with a top season, and the best of them (look 1) were partly seen in J92.
- 325 labels rest on two sources agreeing, not on an exact height; 16 or so of the sheet's labels fit no height.
- Look 3's average includes the huge weeks themselves. That is the same for both groups.
- An alpha who had huge weeks may simply have been thrown deeper balls; this doesn't ask why.

## Result (run once, Dec 30 2026, on eff6419d; out/run.txt)
**Can't tell, on all three. The season ceilings lean the owner's way; the weekly ones don't.**
1. **A top-12 season in Years 1-5:** alphas 26 of 217 (12%), others 12 of 197 (6%). Beside 2.0's odds x1.88 [98.3% 0.73, 6.03].
2. **A top-12 season in Years 4-7:** 22 of 203 (11%) against 9 of 178 (5%). Beside what they did in Years 1-3 x2.14 [0.34, 20.24].
3. **Huge weeks:** at the same average no more of them, x0.91 [0.76, 1.10]; no fewer duds either, x0.97 [0.88, 1.08]. Alphas do have more 25-point games (10.8% against 7.6%), because the ones who play average more (13.8 against 12.2).
- Best season of Years 1-5, men with one of 8+ games: the middle man 8.9 and 8.0 a game, the top quarter from 14.1 and 12.4, the top tenth from 19.0 and 15.3. The gap grows toward the top. Look 1 was half answered before it ran, and these are the same men.
- **Not like the tight ends' elite signal.** That one is a gate: nobody under the line got there. Here 12 of the 38 men with a top season weren't alphas.

**What follows:** no badge and no change to 2.0. It stays J92's lead, read once on the class of 2024 in January, with these lines and these labels. The tests here miss a doubling of the odds three times in four, so this isn't a no.

## Checked (Fable, Dec 30 2026: READY)
Every number came out again from a second hand's code. Two notes for January's read:
- 43 labels rest on the sheet alone. Against exact heights the sheet is wrong on 11 men, so the class of 2024 gets exact heights for everyone.
- The stats files give a man one position for all his seasons: Jordan Matthews is a tight end there in 2014-2019, so a few of his seasons are missing from look 3. No top season is.
