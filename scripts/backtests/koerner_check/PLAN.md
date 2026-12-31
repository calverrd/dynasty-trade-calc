# J95: two checks from Sean Koerner's Week 17 page

Filed Dec 30 2026 with its code (`check.py`), before its run. Report only: no number, model or page changes from it (the freeze runs until after Week 18).

**Owner (Dec 30):** "sean koerner is great at projections. he usually has his stuff paywalled but this weeks is free. take a look at this weeks projections and see if there is anything in it that makes our model better."

The page is his; it stays on the owner's Mac. None of his numbers, names or text are in this repo, only the two questions below.

## What was compared first (no result in it)
His 40 running backs for Week 17 of 2026 against ours, half PPR: 0.8 points apart on average, no lean either way, correlation 0.95. His 25-75 ranges are as wide as ours once ours are put on the same footing (0.78 and 0.81 of the projection). The week hasn't been played and stays shut like the rest of Weeks 16-18; with one week and one position it couldn't settle whose are better anyway. `proj_dec28/RESEARCH.md` already read his public words; his per-snap and target-depth inputs were tried on Dec 25 and added nothing. He is one of the FantasyPros rankers, so if they count him in the consensus, our number already has a little of him.

## The two questions
- **A.** He keeps one projection for "plays" and one for "sits". We keep one number, and it leans on the experts' ranks, which fall when a man may sit. **When we cut a man 2 or more points below Sleeper's number and he plays, are we too low?** 2022-2025, the number the page shows since Dec 28 (each season by a fit on earlier ones, with the point off for a missed last practice), men Sleeper has at 5 or more, only games he played. *Too low* if the 95% range of his points less our number is above 0.
- **B.** He says touchdown-heavy men swing the most, backs under about 11 touches are much less steady, target depth matters, and the final margin moves volume. **Do our 20-80 ranges hold for those kinds?** Each tail should hold 20%; the range lab's bar is 17-23%. A tail is *off* if it is outside the bar and its 95% range leaves out 20%. Twenty tails are read, so one could come out off by luck.

If A says too low, or two or more tails in B are off the same way, a January test is written for it. Otherwise it's closed.

## Hand-set (NUMBERS N302)
2 points for a big cut, 5 for a man worth a thought, 11 touches (his), thirds for touchdowns and depth, 6 points for a clear favorite.

## Where I'd look hardest for my own error
- These seasons fitted and judged the live form many times, so its average is close to right on them by build.
- Men who were cut and didn't play aren't here: A says nothing about whether to trust him to play.
- "Touchdown-heavy" is read from Sleeper's stat line, not ours.

## Result (run once, Dec 30 2026, on 053de93c; out/run.txt)
**A. A little too low, by a hair.** 409 games in four seasons where we had a man 2+ points under Sleeper and he played: he scored 0.77 a game more than we said [95% +0.02, +1.55]. We were still nearer than Sleeper (average miss 5.56 against 5.88; Sleeper was 1.82 too high). At 3+ points of cut it is +1.86, on 64 games [-0.23, +3.51], and there Sleeper missed by less. Men within 2 points: -0.01.
- It isn't the injury doubt that was asked about: on the injury report +0.26 [-0.70, +1.18], not on it +1.13 [+0.03, +2.22].
- The other end leans the same way: raised 2+ points, 120 games, +2.04 [+0.48, +3.51].
**B. His kinds hold; our floors are a bit low nearly everywhere.** Touchdown-heavy men 17.3% under and 19.9% over, backs under 11 touches 15.4% and 18.2%: ours are wide enough for both, if anything too wide. Five floors and one ceiling are off by the rule, all five floors the same way; short-target receivers most (13.6% under). Some of that is the rows: only games with a stat line are read, and a game without one would land under the floor (`dec24_day` part Y).

*(What followed from this is put right in the next section.)*

## Put right after the check (Fable, Dec 30 2026: the arithmetic right, the words not; `live_point.py`, out/live_point.txt)
**A holds. It isn't "too low".** The run took the missed-practice point off 138 games; the live site's own rule (`mix.missed_last_practice`: Questionable on the final report) takes it off 113 of them. With the live rule: 407 games, +0.74 [95% -0.02, +1.50], so by the filed rule it holds. Even as filed the low end sat on zero: between -0.007 and +0.007 over four seeds at 20,000 draws.
- What lean there is comes from a few games: the middle game is -0.12; 2022 is -0.38 (138 games) and 2023 +2.08 (57); backs +2.82 (59 games), receivers -0.13 (154).
**B. The floors are nearer than the table says.** It leaves out 167 games of men projected 5+ who had a snap and no stat line, 153 of them receivers and tight ends. Counted as under the floor, all kinds together go from 16.8% to 17.8%, inside the 17-23 bar. Short-target receivers (13.6%) are probably still low; the split by kind hasn't been done again.

**What follows:** nothing changes now. A is closed: no January test for the biggest corrections. The floors by kind stay part of J60, the ranges repair already on the January list, with every game he was active for.
