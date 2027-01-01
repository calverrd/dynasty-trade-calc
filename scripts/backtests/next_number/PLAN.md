# J141: does the rest-of-season number get closer when it hears the projections?

Filed Jan 1 2027 with its code, before any real projection is put beside these rows. Builder: Opus 5.6. The owner, Dec 31: "They don't all have to be my ideas. You can try other things.", "Keep going. Push harder."

**The gap.** The rest-of-season number (`scripts/proj/ros_model.py`: the Cheat Sheet, the player card's bar, My Players) is made from what a man has done: his stats this season, his last four games, last season. It knows nothing of a changed role. A projection for one game does: somebody has looked at the depth chart. The same idea was seen to help another number, the Role Forecast's points a game (the redraft site's January list, item 7: -0.18 a game for backs, about half that with Tuesday's numbers). It was never tried here.

**The form (one).** new = today's points a game + slope x (the projection - today's points a game) + a constant. One line a position, least squares on earlier seasons' rows, weighted by the games the man went on to play. No projection on file: today's number. His chance to play isn't touched.

**Two looks, 97.5% ranges:**
- **A, known on Tuesday.** The projection for the game his team has just played, or the one before it if he had none. Graded on every week after the cutoff. Nothing in it is newer than the cutoff.
- **B, known by Sunday.** The projection for the coming game (Sleeper's archive holds the last one before kickoff). Graded only on the weeks *after* that game, for both numbers, so nothing it knows about that game counts.

**Rows.** `ros_tags`' own: after Weeks 4, 6, 8, 10, 12 and 14, 2018-2025 (Sleeper's archive starts in 2018; that is the window's reason), 2019-2025 graded, each season by weights from earlier ones; the top 30 QB, 60 RB, 72 WR and 30 TE by points a game with 2+ games. The first step's fits read 2016 on, as the live model does (J83 settles that in January). Without injury tags on both sides. 2026 isn't loaded.

**A look passes when all four hold:** (a) the miss (points a team game left through Week 17, a missed game 0) is lower by 1% or more and its range, drawing men again, is under 0; (b) lower in 5 or more of 7 seasons; (c) closer in the games he did play, squared; (d) no position shown worse.

**What ships.** Nothing now. B alone: a lead, until a season of Tuesday's numbers is logged. A: built and held, then one exam on 2026 in January, half of the gain seen here or more. If A passes and the reading at the bottom of the printout (A's weights on the coming game's projection) has its range under 0 too, the page would use his newest number; if not, A's own. The site would feed it our own weekly number; the test uses Sleeper's, the only one on file back to 2018. [Changed after Fable's read, Jan 1: it would feed Sleeper's, the number that is tested; `proj.json` holds it.]

**Trial before the run** (`--trial`, made-up projections on the real rows): one that knows nothing must pass next to never, and one that knows a sixth of the way to the truth must be found. If either fails, the real ones aren't read.

**Budget.** Rest-of-season rows have had six looks; these are two more, counted in 2027.

**Hand-set numbers (N329).** 1%: under that a second feed isn't worth its upkeep. 5 of 7 seasons: this dataset's own bar. The two-week reach back and the weeks graded are choices, no other tried.

**Where I'd look hardest for my own error.** (1) Timing: B's number is from just before a kickoff; its gain on a Tuesday is smaller and unknown. (2) One man counts at up to six cutoffs: the ranges draw men, and the seven seasons are shown by themselves. (3) 2019's weights come from 2018 alone. (4) The chance to play stays today's, so a projection that knows he has lost his job only half helps. (5) Ids: a man Sleeper's list can't be matched to keeps today's number.

**The trial** (Jan 1 2027, 2:31 am): one that knows nothing passes 0 of 40 (miss +0.004), one that knows a sixth of the way to the truth 40 of 40 (-0.064).

**Amendment 1 (Jan 1 2027, before any result; the first start stopped at its own guard and showed nothing).** The guard asked for a projection on 80 in 100 of all rows. Only 54 (2018) to 81 have one, for two reasons, counted without reading a result. Men who were hurt have none, and keep today's number: as meant. And Sleeper's archive has lost men who later retired: of the graded men 81 in 100 are in it at all in 2018 and 92 in 2019, then 98 to 100. So "has a projection" says a little about how long a career went on, and a man who lasted may also have beaten his number that year. A constant learned from such men could look like a gain with no projection in it.
- The guard now asks it of the graded men: 70 in 100 with a projection, and from 2019 on 90 in 100 in the file at all.
- **Rule (e), added:** the same men's number moved by a constant alone is the control, and the look has to beat it too, its 97.5% range under 0. (a) to (d) stand as filed, so this can only make a pass harder.

**Result (one run, Jan 1 2027, 2:38 am; out/run.txt): both looks pass all five rules.** Points a team game left, 2019-2025, 8,064 rows of 609 men.

| Look | Miss today | With the projection | Change [97.5%] | Seasons lower | Against the constant alone |
|---|---|---|---|---|---|
| A, Tuesday | 4.034 | 3.953 | -0.081 [-0.117, -0.046] | 6 of 7 | -0.073 [-0.108, -0.043] |
| B, Sunday | 4.311 | 4.214 | -0.096 [-0.140, -0.056] | 6 of 7 | -0.092 [-0.133, -0.055] |

About 2% closer. Two men with numbers within 3 points are in the right order 60.56 times in 100, 59.59 before (look A). The line leans a third to a half of the way to the projection (2025's fit: QB 0.50, RB 0.34, WR 0.41, TE 0.57).

Against it:
- **The size isn't steady.** 2021 went the wrong way (+0.035) and the last two seasons are the smallest of the rest (-0.055, -0.049). From the seven seasons alone look A's range is [-0.140, -0.021].
- By itself a quarterback's and a tight end's gain isn't shown in look A; RB and WR are.
- The page also counts the day's injury tag, which both sides here leave out. With the page's own rule for tags it still holds, smaller, on 2021-2025: -0.053 [-0.098, -0.013] on a Tuesday, -0.086 [-0.140, -0.040] by the weekend (`rest_ranks/page.py`, J142). **Beside the experts' rest-of-season ranks it adds nothing** (-0.000), and the ranks are worth two to three times as much: if the owner lets the dynasty page use them, this isn't built.
- The bottom reading (look A's weights on the coming game's projection, weeks after it: -0.090 [-0.131, -0.053]) says the page may use his newest number, as filed.

**Amendment 2 (Jan 1 2027, 2026 not loaded): January's exam.** Look A once on 2026, by weights from 2018-2025, before J83 or the refit touches the model: `prep.py --jan`, then `lab.py --jan` -> out/jan.txt. **Pass: the miss lower by 0.040 or more (half of what was seen) and the squared error in the games he played lower.** With seasons that differ as much as these seven did, a real gain passes 73 times in 100 and none at all 27 (86 and 14 if they only differ by who played). So a pass is a second good sign, not proof; a fail leaves the number as it is. Run on 2025 the exam gives the filed -0.049. Practised on a made-up 2026 (2025's files with the year changed, so its "last season" is the games being graded: it shows that the steps run, nothing about the answer). A missing week in Sleeper's file or the stats file stops it before an answer, and so does a thin one (Fable: a file with a quarter of a week gone, or every week cut, had got through): under 85 in 100 graded men with a projection, or a week with under 85 in 100 of the usual men a team. `prep.py --jan` also stops when 2025's rows have changed since this was scored.
A pass: built into `build_ros.py` in spring, seen first in September's Week 4, the first week this number exists. Nothing on the page moves before that.
