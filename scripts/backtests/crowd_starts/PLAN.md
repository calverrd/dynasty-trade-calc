# J139: does the share of public leagues that start a player add to the weekly number?

Filed with its code before any share is set against a result. One look, one form, scored on 2022-2025.

**Where it comes from.** The owner, Dec 31 2026: "They don't all have to be my ideas. You can try other things." ESPN's projection (J24) helped the live weekly number because it is a source of its own: where two sources disagree, the average is closer than either. No other projections with an archive are left that we may use (looked tonight: daily-fantasy salaries are free up to 2021 only; another projection site keeps no past weeks and its terms bar scripts; a third was tested in December and its terms bar reuse). What hundreds of managers do with their lineups is another source, and Sleeper keeps it. Nothing like it is in REGISTER.

**The data.** `collect.py`: public Sleeper leagues of 10 to 14 teams, no best ball, finished seasons 2019-2025, found from the managers of a few seed leagues outward; up to 350 one-QB and 116 superflex leagues a season drawn at random from what was found. For each week: in how many leagues somebody started each player. Two random halves are kept apart to see the noise. No league, manager or team is kept. 2026 isn't read.
- Starters only. A lineup spot locks at kickoff. The list of a team's whole roster for a week is as of the next Tuesday or later, so it already holds who was picked up for what he did; it isn't used.
- His share = leagues that started him over leagues read that week; a quarterback's is the average of the one-QB and the superflex share, because in one-QB leagues half the starting quarterbacks sit near zero.

**The form.** As J24 did it. The share is turned into points by a line at each position that can only rise, learned on the seasons before. Then three columns join S4's own correction fit: that number (Sleeper's where there is no share), that number less Sleeper's, and whether there is one. Same fit, same folds, same base. The seasons before 2019 have no share.

**Part 1, the rule.** All five, against the live number (S4):
1. squared error over the four positions lower, the whole range under 0. The range is 98.3%, not 95%: this is the third look tonight at the weekly number on these seasons (J24, J137);
2. lower in at least 3 of the 4 seasons;
3. close calls right at least as often;
4. no position worse with its whole 95% range above 0;
5. still lower, whole 95% range under 0, among men with no tag on that week's injury report (`~/more_raw/injuries_*.csv`). Lineups are final at kickoff, so they hold the news of the last hour; a gain made only of that is not a better forecast.

**Part 2, only if part 1 passes.** The same five with ESPN's three columns on both sides (J24's mended form: the empty week of 2023 read as no number). Only a pass here would put it in the plan, since ESPN is already going in.

**The trial, made-up shares only (`--selftest`, before filing):** a share with no news in it changes the squared error by +0.011 [-0.015, +0.040] and fails; one that holds 4% of the way from Sleeper's number to what happened gives -0.615 and passes; 2% gives -0.099 [-0.194, -0.011] and just passes. So the test sees a gain smaller than ESPN's. Without the shares the number is the live form's to the digit.

**What a pass means.** Held. The exam would be 2026, never read for this, in January. And a pass wouldn't mean it can go live: on a Sunday morning the lineups aren't final yet, and a build would have to read a few hundred leagues each time. What the shares of Sunday morning are worth can't be tested on this archive, which only has the lineups at kickoff. A no means it isn't tried again in another form on these seasons. It counts against the weekly number's looks for 2027, like J24 and J137.

**Hand-set numbers, all guesses made before the run.** 350 leagues a season (an hour of reading at Sleeper's asked pace); 50 leagues at least for a week to count; 10 to 14 teams, so a share means about the same everywhere; five or more spots for backs, receivers and tight ends, to leave out odd formats.

**Where I'd look hardest for my own error.** (a) Late news, line 5. An untagged backup whose starter is ruled out on Sunday gets started too, and Sleeper's last number knows that as well. (b) The leagues come outward from a few seeds and aren't a fair sample of everybody; early seasons have fewer. (c) Dynasty leagues are in the mix, and there a player nobody can pick up sits in one lineup. (d) Managers look at Sleeper's numbers when they set lineups, so much of the share is Sleeper's number again; the fit has to find what is left.

**Week 18 (Fable, Jan 1 2027, after the run).** The plan took it that a week after the league's final has mostly empty lineups and is left out. It isn't so: 324 of about 331 leagues still have eight starters set in Week 18 of 2025, left over from before. That is 1,365 of 23,144 graded rows (5.9%). It can't turn the result below into a pass; not run again.

**Result (Jan 1 2027, one run, out/run.txt): no pass.** 3,262 league-seasons of 2019-2025, 65,580 reads, none failed; two halves of the leagues agree at 0.997 (out/check.txt). Squared error 33.91 to 33.88, -0.032 [98.3% -0.090, +0.027], 3 of 4 seasons; close calls 57.16 to 57.21; men with no injury tag -0.027 [95% -0.074, +0.020]. No position by itself. ESPN's projection, the same week, the same men, the same form, gave -0.185. The trial said a share holding 2% of the way to what happened would show about -0.10, so managers' lineups hold less than that beyond the projections: they follow them (rank correlation with Sleeper's number 0.86 to 0.94). Part 2 wasn't run, as filed. No other form on these seasons. It counts against the weekly number's looks for 2027.
