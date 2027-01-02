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

## Result (Jan 1 2027, one run on e73a59c5; the whole printout is `out/lab.txt`)

**Rules 1 and 2 hold, rule 3 doesn't, in both arms. By the rule above: the calls stay in the order of the board, and the owner sees these numbers before Targets and Avoids go live.**

2,551 player seasons, 2012-2026, picks 1-200; the lists are rounds 1-10 of 2016-2026, called from earlier seasons only (1,233 men). Without the experts' ranks, as 2027 will run:

| | the guide's ten, chosen with every season in view | picked again without the season | every signal, no picking | everyone |
| --- | --- | --- | --- | --- |
| call and result move together, from the others | +0.152, 15 of 15 | **+0.121** [+0.071, +0.171], 14 of 15 | +0.117, 13 of 15 | |
| the same, from earlier seasons only | +0.153, 11 of 11 | **+0.098** [+0.027, +0.169], 8 of 11 | +0.110, 9 of 11 | |
| Targets beat their ADP by 2+ | 35.6% | **29.6%** (73 of 247) | 32.8% | 23.7% |
| Targets bust | 16.2% | **23.5%** (58) | 21.5% | 25.7% |
| Avoids beat their ADP by 2+ | 16.6% | **20.2%** (49 of 243) | 15.9% | 23.7% |
| Avoids bust | 34.4% | **30.5%** (74) | 30.2% | 25.7% |
| Targets, points a week against the price | +0.95 | **+0.53** | +0.60 | |
| Avoids | -0.68 | **-0.40** | -0.39 | |

- **The signals are real.** Picked again by a rule that never saw the season, they still point the right way in 14 of 15 seasons. About a fifth to a third of the strength we had been quoting was from having seen the seasons.
- **Rule 3, by season:** Targets beat by 2+ more often than Avoids by +9.7 points of 100 [+1.8, +17.5]: holds. Avoids bust more often by +7.3 [-4.1, +18.6]: doesn't. With the experts' ranks +9.6 [+3.0, +16.1] and +1.0 [-8.8, +10.8].
  The power check had said a set of this size passes rule 3 about one time in five, so this is "not shown", not "not there". The word "bust" on an Avoid leans on the weaker half.
- **The same signals keep coming back:** team targets and catch rate in 15 and 15 of 15, new team 15, games missed over two seasons 15, a new quarterback 15, more targets late 14. Last season's finish 9, prime years 7,
  first downs per route 7, touchdown rate 4, rushing 3, receiving fewer. (Counting this and then choosing by it would be the same mistake again.)
- **Using every signal and picking none is as good as picking** (+0.117 and +0.110 against +0.121 and +0.098). Nothing was picked there, so that record is nearly clean. It is a candidate for the spring refit, under its own plan.
- **Called 1 point, worth about half of one** (0.55 from the others, 0.37 from earlier seasons) for the picked-again lists, which chose the lightest ridge every time. The guide's own ridge is heavier, but its 1.2 stretch and its
  odds were set on the flattered calls. So the sizes of the calls and the odds in the squares need their own plan before July.
- 2026 picked again without 2026: 0.00 without the experts, +0.08 with them. One season.
- The experts' ranks add about +0.01 here: taking them out costs next to nothing.

**What follows now:** nothing changes on a live page (the guide isn't live). The guide's record line is rewritten to this run's numbers, the lower of the two, whatever the owner decides about the lists. Spent: no other pool, rule, stop
or setting for picking signals on 2012-2026's results.
