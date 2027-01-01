# J155: eight quarterbacks' rushing share, blank because the college files don't cover their schools

Filed Jan 1 2027 with its code and its numbers, before the run. Part of holding every input of the 2.0 models against a second source (`inputs_check/README.md`), and on January's list to fill by hand.

**What is blank.** Prospects 2.0's quarterback odds read two things: the pick and his share of his team's rushing yards in his last college season with 6+ games, sacks taken out of both (N56's rule, `scripts/predraft/qb_model.py`). The college files have no box scores for schools below the top level, so eight of the 150 quarterbacks of 2011-2023, and Tommy Mellott of 2025, have no share, and the model gives each the middle passer's (11.1%).

**Where the numbers come from.** Each school's own season totals, read on Jan 1 2027 (the addresses are in `lab.py`). They give his net yards, his yards lost, his games, the team's net yards, games and passes, and the yards the team lost to sacks. They don't say how many of those were his: his part is taken as his part of the team's passes, and never more than all the yards he lost. Six of the eight threw 93% or more of their team's passes, so little hangs on that; Wentz and Coleman missed games (58% and 77%).

## The rule
As in J107 and J108, a mistake to mend, so the burden is turned round. Fill all nine unless that makes the odds worse: log loss on the classes of 2011-2023, each held out, his best season of Years 1-3, may not rise by more than 0.0010 (N311) over the nine marks (10 to 26) or at 20+. If it does, they stay on the middle passer's until the class of 2024 is in, and the page's small print keeps saying so.
One look at quarterbacks. Nothing else is swapped.

## Already seen
I know these careers in outline: Wentz reached 20 in his second year, and none of the other seven did in his first three. So a higher share for Wentz can only help and one for Lance can only hurt. The run asks how those weigh, and it can hardly fail by much. It is a guard, not a discovery.
Nothing here reads a result of 2024-2026 (the run stops if one is there).

## Where I'd look hardest for my own error
1. A share at a smaller school may not mean what it means at a big one: 25% of North Dakota State's yards is not 25% of Alabama's. Eight men can't say.
2. The split of the team's sacks by passes is an estimate. None or all of them puts Wentz between 15.1% and 17.7%, Lance between 23.6% and 24.9%, and Lauletta, the one most open to it, between 6.4% and 18.5%.
3. Hand copying. The numbers are in one table in `lab.py`, and `--counts` prints each share with both ends of 2.

## Amendment 1 (Jan 1 2027, before any result was seen)
The first run (commit d9545998) stopped at its own check that the code is the tab's: it asked for the tab's error at 20+ (0.3296) and got 0.3295. The tab's figure was printed with three marks; with nine, a man's 20+ is also held under his 18+, which moves it by 0.0001. The check now fits the same three marks. It printed that one number, today's own, and nothing of the filled shares; the rule and the inputs are as filed.

## Result (Jan 1 2027, once, commit 76627f77; out/lab.txt)
150 drafted quarterbacks of 2011-2023, each class held out, best season of Years 1-3; log loss, filled less blank, full-sample point differences; the bracket is the 90% range over 20,000 redraws of whole classes.

| | Difference |
|---|---|
| Every mark, 10 to 26 (0.3189 today) | +0.0027 [-0.0011, +0.0081], better in 7 of 13 classes |
| 20+ (0.3295 today) | +0.0030 |
| Forward, 2016-2023, every mark | +0.0034 |

**By the rule they stay on the middle passer's until the class of 2024 is in.** Nearly all of it is one man: Trey Lance's 20+ goes from 55% to 71%, and he never got there. Wentz goes the right way (58% to 64%), the other six move by 2 points or fewer. So the sentence above, that it "can hardly fail by much", was wrong: with 30 hits among 150 men, one first-round miss is enough.
This doesn't show that the real numbers are worse numbers. It shows that eight men can't settle it, and the rule was filed so that a number doesn't go in on my say. Quarterbacks of 2024-2027 would move by 0.3 points on average and 3.6 at most (Mellott aside, only through the fit). With the class of 2024 in, the same file is run again, once, by the same rule (`LAST = 2024`).

## Fable's read (check 36, Jan 1 2027): the run stands; the rule goes to the owner
- **The run:** same rule as `carry_share` but for the sack split; four of the nine schools' pages read again, all 32 numbers right; the change between the two runs fair; +0.0027, +0.0030 and +0.0034 come out again. Wentz is listed with 8 games, 7 of them starts: on 7 his share is 20.2% and the whole +0.0023, still "leave".
- **By man:** Lance alone +0.0038; the other seven together -0.0011. (With no sacks counted as his: +0.0019.)
- **A mistake above:** asking once more with the class of 2024 in can hardly change it. None of its quarterbacks is blank and Lance's three years are over, so only the fit around him can move.
- **Fable's position:** a true number shouldn't be kept out because of how one man turned out; eight men can't tell "a share at a smaller school means less" from "Lance missed". Fill them as a corrected input.
- **The builder's position:** the rule was filed before the run and is kept, so that no number goes in on anybody's say. After a result is seen is the wrong time to change it.
- **The owner decides.** Little hangs on it: the quarterbacks of 2024-2027 move by 0.3 points on average, 3.6 at most, and nothing live changes before the switch.

## The owner's call (Jan 1 2027)
Asked "Should I fill them in?", with this result, Fable's and Gemini's view and the size of it in front of them, the owner said yes. All nine are in `scripts/predraft/mended.py` (`RUSH_SHARE`, one decimal), and `live_on_b2s.frame("QB")`, the page's row and the draft night page read them.
- **It isn't a passed test.** The rule above said leave, and that stays on record. They go in because they are true facts that were missing.
- **The rule from here on:** a missing fact about a player is filled when it is found, whatever it does to the odds on a handful of men. A choice (a new input, another form) still has to win.
- **So every later quarterback from such a school is filled by hand as well.** `check_mended.py` names anyone who is blank.
- The tab's own numbers with them, 150 men, each class held out: error at 20+ 0.3326 (0.3296 with the blanks), AUC .864 (.868); draft order .861 and 0.3486. Past classes: Wentz 58% to 64%, Lance 55% to 71%; Lamar Jackson goes from just over the Blue Chip line to just under it (52.0% to 49.6%), Christian Hackenberg and Lauletta from Longshot to Upside, Garoppolo the other way. Later classes: 3.6 points at most; Tyler Shough goes from 9.8% to 10.0% and so from Longshot to Upside.
- The order the tab opens on, graded again with them (`prospects_v3/order.py`; a reading, the form is the same): quarterbacks 88.2 pairs in 100 right (88.8 with the blanks; draft order 87.8), all four positions 85.0 (85.1; draft order 84.3). So 2.0's lead on draft order is a little smaller than the scoreboard of Dec 31 says, +0.75 [95% -0.20, +1.71].
- This file's `lab.py` still reads the blank version (`frame("QB", filled=False)`), so its run can be read again.
