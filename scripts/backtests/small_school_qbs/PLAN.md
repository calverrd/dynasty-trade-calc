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
