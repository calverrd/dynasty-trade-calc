# J169: the draft guide's Targets and Avoids, with their signals picked again for every season

Filed Jan 1 2027 with its code (`pool.py`, `lab.py`), before its one run. The owner, asked whether this would be a case for leaving one season out at a time: "Would this be a situation to try loso?" and then
"Great. That sounds like a good next project. I want to make sure that everything gets covered by our t3 team." Builder: Opus. Fable checks it with its own code; Neon looks for holes after Jan 5.

## The question

The guide's calls come from eleven signals. Each past season was called by a fit that hadn't seen it: +0.175 on average over 2012-2025 (14 of 14 seasons the right way), +0.174 from earlier seasons only
(10 of 10). But the eleven were **chosen** in December from about 65, looking at how all of 2012-2025 turned out. The one season held back, 2026, came in at +0.076. So: how good is a list made the way ours was,
on a season nobody looked at while choosing?

## What is done

For each season: hide it, pick the signals and the settings again from the other seasons alone, fit, call the hidden season, grade it as the guide is graded. Twice:

- **from the others:** each of 2012-2026 from the other fourteen (15 seasons);
- **from earlier seasons only:** each of 2016-2026 from the seasons before it (11 seasons, the page's own record; 2016 has four seasons to learn from).

**The pool: 60 signals** (`pool.py`). December's list had about 65 and its code wasn't kept (looked for on this Mac Jan 1: only the reports are left). It is rebuilt from the guide's report: the eleven; the 18 it
names as tried and left out; J90's eleven others; 20 that stand for the usual claims of draft guides (snaps, routes, air yards, expected points, a new coach or quarterback, team pace, a shared backfield, size,
schedule). Not the same list, and some of December's variants are missing, so this is the same kind of search and not a replay of it. Missing by a data limit: routes (from 2016), snaps (from 2013, as in the site's files).

**The picking is a rule, since a person can't forget what they saw:** start with nothing; add the signal that lifts the average correlation of each training season called from the other training seasons the
most; stop at the guide's own number (eleven; ten without the experts). Done for six settings (the guide's ridge, a third and three times it; weights by position and draft range, or one weight each); the best by the same
measure is used.

**Two arms.** With the experts' August ranks, as December's search had them. Without them (two signals fewer), as the 2027 guide will run: the owner took the experts out. The second arm decides what 2027's guide may say.

**Rows:** the top 200 of 2012-2026 without men known to be out, from `rows_mended.pkl` (the rows the spring refit will use: 2020's missing men are back); 2,551 player seasons, results Weeks 1-15. The self-test gets
the guide's own numbers back from the rows it was fitted on.

## The rules (each arm; 95% ranges by season)

1. **From the others:** the average correlation's range is above 0, and it points the right way in 11 or more of 15 seasons.
2. **From earlier seasons only:** the same, in 8 or more of 11.
3. **The lists, from earlier seasons only:** Targets beat their ADP by 2+ points a week more often than Avoids, and Avoids bust (2+ under) more often than Targets, both ranges above 0.

What follows, decided now, by the arm without the experts:

- **All three hold:** Targets and Avoids stay, with the signals they have. The record the guide quotes becomes this one, from earlier seasons only, unless it is the better of the two; then the old one stays. The guide never
  quotes the more flattering number.
- **1 and 2 hold, 3 doesn't:** the calls stay in the order of the board; the two lists are shown to the owner with these numbers before they go live.
- **1 or 2 fails:** Targets and Avoids as they are don't go live in July. Something else has to pass first.
- The signals themselves aren't changed from this run. How often each is picked is printed; choosing by that count would be choosing with every season in view again.

Printed beside it, deciding nothing: the eleven and the ten as they are; the same rule picking once on all 15 seasons and graded on them (what flattery looks like); every signal with no picking; what a call of 1 point
was worth (if it is well under 1, the spring refit's sizes and odds need their own plan).

## Hand-set

N357: the three ridges, 11 of 15, 8 of 11; the rest are the guide's or J90's own (N298). Six settings and 60 signals: nothing was tried on the real results before this was filed. The self-test, the luck check and the power
check use dealt or made-up results only; what they showed is below.

## Where I'd look hardest for my own error

- **The pool isn't December's.** If the signals I couldn't rebuild were strong ones, the test is too hard on the guide; if my 20 stand-ins are weaker than December's, there is less to be fooled by and it is too easy.
- **Other choices were made on all seasons and aren't made again here:** the lists' share (a fifth), the draft ranges, the caps, rounds 1-10, grading by roster spot. They bend every row of the printout the same way.
- **From the others, a hidden season's stats are still in the next season's inputs** (last season's points). From earlier seasons only, nothing later is there; the two should agree.
- **A rule isn't a person.** It tells how good a list picked this way is, not how good these eleven are. The truth for the eleven lies between their own record and this one.
- 2026's Weeks 1-15 have been read before by the guide and by J90. It is one season of 15 and was not used to choose the eleven.

## Before the run

- **Self-test, 12 of 12:** the guide's own +0.175 and +0.174 come back; its lists come back; the quick search picks what trying every signal one by one picks; six planted signals of six are found; a hidden season's results
  replaced by noise move neither its signals nor its calls. 2026 reads +0.086 on today's rows by the guide's own code (+0.076 on file: some of 2026's stats were corrected after that fit).
- **Luck (24 made-up histories with nothing to find, arm without the experts):** signals picked with every season in view look like **+0.101** (spread 0.013) on the seasons they were picked on, and +0.083 from earlier seasons
  only. Picked again without the season: +0.005 (spread 0.027) and -0.001 (0.023). No history of 24 passed rule 1, 2 or 3. So the test doesn't leak, and picking with every season in view is worth about a tenth by itself.
- **Power (six planted signals, 24 made-up histories each).** A set worth +0.15 when known in advance comes out at +0.119 from the others and +0.106 from earlier seasons: rules 1 and 2 each pass in 23 of 24, **rule 3 in only
  5**. A set worth +0.25: 24, 24 and 22. So rules 1 and 2 can tell something from nothing; rule 3 is a hard one that real signals of a modest size usually miss. A miss of rule 3 alone says "not shown", not "not there". The rule
  and what follows from it were written before this was known and stay as they are.
- In the same made-up histories a picked-again record is about 0.03 to 0.05 under what the planted signals are worth when known: this rule's own list is a little worse than the best list.
