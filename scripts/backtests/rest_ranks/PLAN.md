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

**Result (one run, Jan 1 2027, 2:44 am; out/run.txt).** Points a team game left, 2021-2025, 5,760 rows of 496 men, injury tags in on every side.

| | Tuesday: miss, change [97.5%] | Seasons lower | Weekend: change [97.5%] | |
|---|---|---|---|---|
| Look 1: the projection beside the ranks | 3.755 -> 3.754, -0.000 [-0.010, +0.008] | 3 of 5 | -0.002 [-0.020, +0.014] | no pass |
| Look 2: the ranks beside the projection | 3.939 -> 3.754, -0.184 [-0.253, -0.119] | 5 of 5 | -0.232 [-0.307, -0.162] | passes |
| Reading: the projection, no ranks (J141 with the tags in) | 4.002 -> 3.939, -0.064 [-0.100, -0.031] | 5 of 5 | -0.086 [-0.133, -0.047] | |
| Reading: the ranks, no projection | 4.002 -> 3.755, -0.247 [-0.332, -0.169] | 5 of 5 | -0.317 [-0.411, -0.233] | |

**The ranks hold everything the projection knows, and more.** The redraft site's number stays as it is; it needs no projection.

**The page's own rule (a control added right after the run; `page.py`, out/page.txt).** T was meant to stand for what the dynasty page shows today. It is weaker than that: its tags are fit on a few seasons (2021's on 2020 alone), where the page counts how often such men came back (`ros_model.py` `chance`). Against the page as it is, on the same rows:

| | Tuesday, change [97.5%] | Seasons lower | Weekend, change [97.5%] | Seasons lower |
|---|---|---|---|---|
| The page today | 3.899 | | 4.100 | |
| The projection heard (J141's form) | -0.053 [-0.098, -0.013] | 4 of 5 | -0.086 [-0.140, -0.040] | 4 of 5 |
| The ranks (E) | -0.144 [-0.222, -0.071] | 4 of 5 | -0.212 [-0.299, -0.130] | 5 of 5 |

- **The size to quote (Fable's words, Jan 1): about 3 to 4% closer on a Tuesday and 4 to 5% by the weekend over 2021-2025; 2% and 3% in 2025.** The averages are 3.7% and 5.2%; with the projection alone 1.4% and 2.1%. The 6% and 7.5% in the first table are against the weaker stand-in and aren't to be quoted.
- **By season:** Tuesday 2021 +1.1%, 2022 -5.2%, 2023 -4.7%, 2024 -7.2%, 2025 -2.2%; weekend -2.4%, -5.8%, -6.8%, -7.8%, -2.8%. The five seasons alone: Tuesday [-0.304, +0.016], which takes in 0; weekend [-0.339, -0.084], graded on the weeks after the coming game.
- **The head start:** five other plain shapes for the rank, tried by Fable as a check, give 2.7% to 4.1% on a Tuesday and 3.6% to 5.7% by the weekend, all with ranges under 0. So about one point of the gain could be the picked form.
- **Two ways to get some of it:** the projection needs nobody's leave (J141); on top of it the ranks give -0.091 [-0.158, -0.025] and -0.126 [-0.205, -0.045].
- **The owner, Jan 1 2027: "Use the experts rest of season ranks but keep them private in the repo."** Built on `one-engine` (one file for both sites), off the live site until the sites are one. Before that it read: whether the dynasty page may use the ranks is the owner's call (Dec 18: comparison only; Dec 28: on, for the weekly number). With a yes, J141's exam in January decides nothing; with a no, J141 is the next best thing.

Against it: (1) The size rests on a form picked on these same seasons by the redraft lab (point 1 above). The redraft lab's own check on 2026 (Weeks 4 to 12, scored through Week 14, unseen when the form was picked; its own model and its own fitted tags, not the page's rule): 3.79 without the ranks, 3.58 with the weekend's, 5.5%. Its Tuesday figure (3.80) can't be set beside the 3.79: that one knows the coming week's injury report and Tuesday's doesn't (`run4.py` line 83). Laid out the same way, 2025 would have shown no gain either, a year that had one. **So what Tuesday's ranks did in 2026 isn't measured.** [Corrected after Fable's read; this said Tuesday's gain hadn't come again.] (2) Tight ends by themselves aren't shown. (3) A page that hears the ranks is no longer a second opinion to set beside them.
