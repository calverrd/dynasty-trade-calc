# He didn't practise all week and still plays: should his number come down? Plan (Dec 29 2026)

**The real results were scored before this plan was committed, by mistake.** The command was `test.py trial`; `from cons import *` brought in a variable with the same name as mine, so the trial branch was
skipped and the real score ran (`out/first_run_by_mistake.txt`, 8:14 am). The plan, the rule and the code were written before it and nothing in the rule, the forms or the sizes has changed since: only that
name. It doesn't pass, so nothing rests on it. Had it passed, it would have needed games nobody has scored.

Written with its code before either form below was scored. Builder: Opus 5.6. The owner asked for it by name this morning: "If things are popping up that make our model projections better, go ahead and
implement them (I.e. the injured player losing a point)". A pass is built on a branch, checked, and goes live only on his `push`.

**What was already seen** (branch `injury-detail`, this morning): of seven injury groups printed after three looks had failed, one stood out. Men whose last practice line was "did not participate" for a
body reason and who then played scored 0.99 below today's number [95% -1.85, -0.08] on 138 player-games of 2022-2025, and 0.82 below [-1.55, -0.04] on 245 of 2018-2025 without the consensus. One of seven
is weak evidence, and those games can't test an idea they gave us.

**What was not seen, and judges it here:** the same men in **2026 Weeks 1-15** (today's number, S4) and in **2016 and 2017** (our own model alone, `base_oof.pkl`; Sleeper's numbers start in 2018).
Counted before filing, no result read: 17, 22 and 21 cases with a number of ours. Small; said plainly.

**Who, live and here:** listed **Questionable** on the final report, last practice line "Did Not Participate In Practice", a body reason (not rest, coach, personal, "not injury related", or blank). The
Questionable part is new and is there for timing: that word appears only on the final report, so a Wednesday off can't set it off. Report rows stamped after kickoff are dropped.

**Two forms, two looks:** A, a flat cut in points; B, a share of his number. The size is learned from earlier seasons only (2018 to the season before) and pulled toward zero: the sum of the misses / (n + 34).
34 = 5.8 squared / 1 squared: a game misses by about 5.8 (S4's RMSE) and a group like this is unlikely to be off by more than about a point (hand-set). Never below 0 points.

**The rule, each form by itself:**
1. 2022-2025, his games only, against S4: squared error lower, and in at least 3 of 4 seasons.
2. The unseen games, with the size learned on 2018-2025 and frozen: men scored below the number on average in 2016-2017 and in 2026, and squared error with the cut is lower over the two together.
3. All of 2016-2026 together: the average miss (scored minus the number, each season on its own base) is below 0 with its 95% range (players redrawn, 3,000 draws).
If both pass, the one with the lower squared error on 2022-2025 is built, its size learned on 2018 to 2026 Week 15. 2026 Weeks 16-18 are not read.

**Said now:** a real one-point miss would pass rule 2 about two times in three on this few games, and no miss at all about one time in five. So a pass is "more likely than not", and the size stays pulled toward zero.
Expect the whole page to move by almost nothing: about 1 or 2 men a week.
**My guess before the run:** 50%.

## Where I'd look hardest for my own error
- Rows are men who played. That is right for a number that means "if he plays", and it says nothing about whether he does.
- The correction already takes some off a Questionable man. This is what is left after it.
- 2025 and 2026 reports carry no time stamp. A line edited after kickoff would leak.
