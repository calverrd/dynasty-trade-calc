# J88: the odds of second- and third-year players, on 2.0's question

Filed Dec 30 2026 with its code (`build.py`, `lab.py`), before any real outcome is scored by it. Nothing on the site changes from this. Fable reads it before the run.

## Why
The owner, Dec 30: everything switches to the 2.0 models together after Week 18. The switch list (`../swap_check/SWITCH_LIST.md`) found one hole. Rookies 2.0 says what the chance is that a man's best two of Years 2-4, averaged, reach each mark (QB: his best one), and it moves after every game **of his
rookie year**. Then it stops. The original model has an update for Years 2 and 3 (`scripts/y2/y2_stage2.py`); 2.0 has none. Its question is another one (one season at the mark, in Year 2 or 3; RB at 15), so it can't simply be kept beside 2.0's numbers.
This isn't a repeat of the Rookies 2.0 tests: those stop at the end of the rookie year.

## The question
After each of his team's games in Years 2, 3 and 4, and between those seasons: the chance his best two of Years 2-4, averaged, reach each of the position's six marks. The season rule is the tab's: WR, RB and TE 7 or more games in Weeks 1-17, QB 8 or more in any week; a shorter season is a 0.
- **Settled is settled.** A mark his finished seasons already reach is 100. One he can't reach any more (Year 4, too few games left) is 0. Nothing else is ever 0 or 100. So one season only settles the hit mark if half of it reaches the mark (28 points a game at receiver and back), and a quarterback needs one of 20.
- **Year 4 is reported, no rule hangs on it.** The site hands a man to the veterans' model after Year 3.

## Who
Drafted WR, RB, TE and QB of the classes 2011-2022: 950 men (381, 265, 168, 136), 125 hits (44, 32, 20, 29), seasons 2012-2025. **2011 is the floor and 2022 is the last class with a finished Year 4.** The class of 2023 finishes in January and is kept back for one look. 2024 to 2026 aren't read.
`build.py` makes one row a team game with the rookie lab's own rules (played, on the field without a stat, hurt, not used). Year 1 has to match that lab's file game by game, and the four seasons its results, or it stops. Both matched.

## How
1. **His level:** his points a game, pulled toward what was expected of him. As a rookie that is what his draft-day odds say; after that, a line on those odds and his level the year before. How many games of pull is learned (the spread from game to game over the spread between men), as in Rookies 2.0.
2. **Two forms.** `direct`: one logistic a mark, a year of his career at a time, on draft-day odds, his level, how far into the season it is, the share of it he has played, last year's share, and his finished seasons. `chain`: worked out from the definition: how this season ends is a spread of outcomes, so is each season
   after it, and the odds are the share of paths that get there.
3. **The two averaged, then one stretch** (a level and a slope for all marks, learned on classes the fits hadn't seen). That is how Rookies 2.0 is made since its Amendment 11: averaging, because picking a form cost more than any form was worth. Each form alone is printed. If one alone does better, that is told, not switched to.
4. Each class by fits that never saw it, the stretch and the draft-day odds included (held out twice).

## Against
- **The number left standing:** Rookies 2.0's at the end of the rookie year, with settled marks filled in. That is what the site would show if nothing were built.
- **Today's update:** refitted without each class and turned into this question (one logistic on its odds; in Year 3 also on his finished Year 2), at the hit mark, on the men it covers. A tight end's number stands until his 8th game there, as on the site.

## The rule (one look; all of it has to hold)
Moments: after Games 4, 8 and 12 of Years 2 and 3, and after each of the two seasons. Error: log loss over the six marks. Every man counts once in a span. Ranges redraw whole classes (12).
1. In each of the four spans, all positions together, the error is lower than the number left standing, its 97.5% range under 0.
2. No position is shown worse than it in any of the four (90% range wholly above 0).
3. The four spans' average is lower in 9 or more of the 12 classes.
4. It isn't shown worse than today's update, in error or in the order of players (90% ranges).
5. It says what happens. The three parts are Rookies 2.0's Amendment 6's: **all six marks together while they are open, every man weighing one**, at the moments of rule 1 (Year 4's games are out). (a) In every band with 20 or more men (under 10%, 10-30, 30-50, 50-70, 70-90, 90 and up) said and did are within 8 points; (b) in the
   70-90% band the 90% range of what happened takes in what it said; (c) the slope is between 0.8 and 1.25 at every position. The same table for the hit mark alone is printed; no rule hangs on it.
6. The model itself, both forms and the stretch, learned once more on careers dealt whole to other men of the same class: before Year 2 it isn't shown better than quoting the hit rate (fails if its 90% range is wholly below 0).

**When it moves:** a position starts after the first game from which every later one, a quarterback's Game 16 and the season's end included, beats the number before the season on the marks still open (Amendment 8's rule), Years 2 and 3 together. Until then the number before the season stands. The same choice made
without each class is printed beside it: if it jumps about, that is told.

**If it passes:** the class of 2023 in January, once (`--jan`), all of it finished by then, by fits on 2011-2022: it stops if its error over the four spans isn't lower than the number left standing. A class is about 80 men and 10 hits, so that catches a disaster and proves nothing. Then the refit with 2023 in it, the page,
Fable's second build, Gemini, and the owner's `push`, with the rest of the switch.
**If it doesn't:** today's update stays for second- and third-year players, labeled as the old question, and the owner is told which part failed. No second form is tried on these classes.

## Result (Dec 30 2026, the one run at 340bf33e; `lab.txt`, `lab.json`): DOES NOT PASS, on rule 4 alone
950 drafted rookies of classes 2011-2022, 125 hits, each class by fits that never saw it.
- **Rule 4 fails on the order of players.** Against today's update, on the men both have at the hit mark, the error is lower (-0.0228 [90% -0.0298, -0.0155]) and the order is worse: 94.6% of pairs right to 93.7% (-0.9 points [-1.3, -0.5]). It is the receivers: 95.4% to 92.8% [-3.0, -2.0]. Backs are level (94.2 to 94.3), tight ends (89.2 to 90.4 [-0.6, +3.2]) and quarterbacks (95.1 to 96.6 [+0.1, +3.1]) are not worse.
- **The other seven parts hold.** Lower error than the number left standing in all four spans (-0.0528, -0.0675, -0.1144, -0.0706, every 97.5% range under 0), at every position, in 12 of 12 classes; said and did within 6 points in every band; the 70-90% band said 80.4% and did 80.5%; slopes 0.96 to 1.02; dealt careers +0.0144 [+0.0033, +0.0251].
- **It would have moved from Game 1** at every position, with or without each class. Read nothing into it: the form didn't pass.
- A pass of rule 5 was to be read as weak ("What I had seen before filing").

**What follows, as filed:** today's update stays for second- and third-year players and is labeled as the old question; no second form is tried on these classes; the class of 2023 isn't read for this in January. Today's update against the number left standing, on its 732 men: error -0.0833 [-0.1165, -0.0528], pairs in order 88.2% to 94.6%: it earns its place.

## Mended before the run (Dec 30, after Fable's read: FIX FIRST)
Fable built the chain and the levels a second time by brute force, matched the rows, and found no leak. The form is as filed; a dry run gives the same errors to the last digit before and after these mends.
- **Rule 5 wasn't what it said it was.** It claimed Amendment 6's rule word for word and read only the hit mark, one weight a moment, with Year 4's games in. Now it is that rule.
- **Rule 6 didn't test the filed model** (a small logistic stood in for it). Now it does. The self-test shows that it bites when careers are in the right hands and doesn't when they are dealt.
- **Each form alone is printed with a stretch of its own,** and today's update is also held against the number left standing on the men it covers (reported).
- **"When it moves" left out the season's end and Game 16.**
- **If a position starts later than Game 4** (said now, after Fable's second read, so that it isn't decided after the result): the page keeps the number before the season until that game. Rules 1 to 5 are read again on the odds as the page would then show them, printed as a report, and the owner is told; the filed rule on the model's own number still decides.
- **`--jan` has to run before the January refit,** which rewrites `../rookies_v2/<pos>_ahead.csv`, the number left standing.

What Fable counted, left as it is and said here:
- **Today's update covers 732 of the 950 men** (WR 284 of classes 2011-2022, RB 208, TE 106 of classes 2013-2022, QB 134). Of the 218 missing, 179 had fewer than two rookie games and 25 are tight ends of 2011 and 2012 (some are both). 59 quarterbacks with fewer than two rookie games are covered: they start from their prospect odds. Rule 4 is about the ones it covers.
- In Year 3 the site shows a man who already hit in Year 2 as a flat 100; the lab lets today's update use this season's number for him, which is kinder to it. It is held out once at its second small fit, not twice: also kinder.
- **`left` can be one game off for a man traded in season** (87 man-seasons, and 16 of quarterbacks).
- **The boxes after Year 1:** before 2016 a season with no roster row counts as "not used"; about 8 of those men were hurt. The 427 weeks (73 seasons) with no roster row before a man's first game of a season also count as "not used"; only the 651 weeks (121 seasons) with no roster row after he was playing or hurt just before count as "hurt".

**Fable's second read (Dec 30, high): RUN IT.** All six points closed, no leak found, each rule can still fail; the three sentences above put right before the run. A limit it named: a milder error at the hit mark alone can pass rule 5, because five marks in six are right. The hit mark's own table is printed and goes to the owner with any pass.

## What I had seen before filing
- **A dry run that wasn't blind enough.** To test the road I dealt everybody's Years 2-4 to another man of his class. But I dealt each man's three seasons whole, so everything from the start of Year 2 on was nearly real, and I saw the printout. In it all four spans beat the number left standing by a lot (which means nothing: that
  number belonged to somebody else), and it said 15.8% where 11.0% did and 93.8% where 96.5% did. My first rule 5 was a stricter one of my own (99% ranges, five bands), and those two bands failed it. I then replaced it with Rookies 2.0's filed rule. **So rule 5 was changed after a look, toward one that is likely to pass; read a
  pass of it as weak.** That printout also showed the other bands (each within a few points) and slopes close to the real ones. The form wasn't changed after that look. The dry run now deals every single game, which leaves nothing of anybody's seasons (the self-test checks it).
- The classes 2011-2022 have been used many times: every rookie lab, the old update's own tests, J85.
- Before that, made-up careers only (`--selftest`).

## Where I'd look hardest for my own error
1. **Rule 1 is easy.** Of course his second season says something. Rules 4 and 5 are where this can fail.
2. **Few hits:** 20 tight ends and 29 quarterbacks. A tight end's "after Year 2" is one number a man.
3. **Hurt or out of work.** After his rookie year a man on no roster counts as not used, unless he was playing or hurt just before. A long injury with no roster row would pull his level down when it shouldn't.
4. **The chain treats next season's points as independent of this season's luck** beyond his level, and uses one usual number of games for a season to come.
5. **Earlier classes are scored by fits that learned from later ones,** the lab's rule throughout.
6. **Today's update is turned into another question** by one small fit. If that fit is poor, rule 4 is too easy. Its number for a man with too few rookie games doesn't exist, so he isn't in that comparison.

7. **Rule 6 is one deal of the cards.** Its range is over classes, not over deals.

## Files
`python3 build.py RAW OUT` (rows.csv, 61,013 team games, kept on this Mac), `python3 lab.py --selftest`, `--count`, `--run ROWS RAW` (once: lab.txt, lab.json), `--jan`. Hand-set numbers: NUMBERS.md N294 and N295.
