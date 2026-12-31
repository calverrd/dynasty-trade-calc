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
