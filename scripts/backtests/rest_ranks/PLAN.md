# J142: the rest-of-season number with the projections, the experts' ranks, or both

Filed Jan 1 2027 with its code, before any of it is run on real projections or real ranks together. Builder: Opus 5.6. The owner, Dec 31: "Keep going. Push harder."; on the two sites, Dec 29: "Ideally, they'd both get run off of the same engine just optimized for league settings".

**Why.** J141 showed the number gets about 2% closer when it hears a projection for one game. The redraft site's number already hears something like it: the experts' rest-of-season ranks (its own lab, run 4). The dynasty site's doesn't: on Dec 18 the owner set that feed as comparison only there, and on Dec 28 turned it on for the weekly number. So two things aren't known: whether the projection still helps once the ranks are in, and whether the ranks still help once the projection is in.

**Four forms, one fit each, the same rows.** Every form starts from J141's own "today" (past stats, each step by earlier seasons) and knows the injury tag, by the redraft site's own arithmetic (`scripts/proj/ros_blend.py`, `features`, imported from that repo): his chance to play from today's chance and the tag; his points a game from today's points a game.
- T: that. P: T and the projection (the gap between it and today's points a game). E: T and the ranks (log of the rank, its square, unranked; in the chance and in the points a game, as that site does). PE: both.
- Every form also gets a column for "has a projection on file", so that by itself can't look like a gain (J141, Amendment 1). The projection never touches his chance to play.

**Two sets of what is known.** *Tuesday*: the last ranks out before the week ended, that week's injury tag, the projection for the game just played (or the one before). *Weekend*: the first ranks after it, the coming week's tag, the last projection before the coming game; graded only on the weeks after that game. Ranks older or newer than 8 days: that cutoff is left out (only 2020's Week 4).

**Two looks, 97.5% ranges, both on Tuesday's set:**
1. **PE against E**: should the redraft site's number hear the projection too?
2. **PE against P**: do the ranks add to a number that hears the projection?

**A look passes when all five hold:** (a) the miss (points a team game left through Week 17, a missed game 0) is lower by 1% or more and its range, drawing men again, is under 0; (b) lower in 4 or more of 5 seasons; (c) his points a game closer in the games he did play, squared; (d) no position shown worse; (e) not higher on the weekend set.

**Rows.** J141's: after Weeks 4 to 14, top 30 QB, 60 RB, 72 WR, 30 TE. The ranks' archive starts in October 2020: 2020 only teaches, 2021-2025 are graded, each by fits on earlier seasons. Five seasons, that is the data's limit. 2026 isn't loaded.

**Trial first** (`--trial`, 40 each, made-up projections beside the real tags; made-up ranks beside them): a source that knows nothing new must pass 2 times or fewer, one that knows a sixth of the way to the truth 32 or more. A look whose trial fails isn't run.

**What ships.** Nothing now. Look 1 passes: the redraft site's build hears the projection with the ranks, built and held, with one exam on 2026. Look 2 passes: the dynasty page's number is asked about again, with these numbers; whether it may use the ranks is the owner's call (Dec 18). Look 2 fails: no ranks needed there.

**Budget.** Rest-of-season rows: two looks, counted in 2027, after J141's two.

**Hand-set numbers (N330).** 1%, 97.5%, 8 days, the trial's marks, and 4 of 5 (the redraft lab's own). Unranked = 150 and the limits are that site's.

**Where I'd look hardest for my own error.** (1) That E gets T's rows is known: that site's run 4 was graded on these seasons, and its form was picked there, so E has a small head start over P. (2) Timing: Tuesday's ranks are from the Friday before the cutoff week's games; the live feed can be fresher. (3) "Has a projection" on Tuesday says he played last week. (4) Five seasons, one man at up to six cutoffs. (5) The roster file leaves out teams on a bye: a man on injured reserve then has no tag that week, on all four forms alike.

**The trial** (Jan 1 2027, 2:43 am): a source that knows nothing new passes 0 of 40 on both looks, one that knows a sixth of the way 40 of 40 on both (-0.059, -0.080).
