# J100. Numbers nobody had tested: the weekly pages (Projections, Weekly Report, Scout, Schedule Edge)

The owner, Dec 30 2026: "There are a lot of things that I don't know of they are actually accurate." and "Add 'is it needed' to your list."

Six parts, in order, each filed with its code before its own run and run once. Lab only: no page, number or model changes. Code graded: `origin/main` at 304e74c7. 2026 isn't read in any part. No prospect or rookie model is used, so no class is held back.
Each part answers: does it come true, does it beat the simple thing already on the page, keep / tuck away / cut. Nothing is tuned: where a cut-off is wrong the result says what the data supports and stops.

## Part 1. An injured player's number (filed Dec 30 2026, before its run; `lab1.py`)
**The page.** Projections gives 0 for Out. On a Tuesday it sets last week's Out or Doubtful aside and shows his **full** number, if Sleeper has him back for this game (`injLeft`, N197). The Cheat Sheet gives **half** (N196). J29 counts 2026's own Tuesdays (45 men in Weeks 14-16: 47% of
Sleeper's number) and decides after Week 18; it isn't run again here. This part is the long record behind it.

**Who.** QB, RB, WR, TE listed Out or Doubtful in the final report for his team's last game, who didn't play it (no stat line, no offensive snap). 2011-2025: 15 seasons, the injury reports on file. 3+ PPR points a game over his last 8 games (3 at the least; this season and last), QBs 10+ (a healthy backup QB doesn't play either). 3 points is J29's own line.
**What happened.** His team's next game: did he play, and his PPR points, 0 if he sat.
**His full number.** His usual, times what untagged men of his position and band of points (under 6, 6-10, 10-15, 15+) score when they play, as a share of theirs. A projection for a man who plays already allows for that. The site's own past projections don't go back to 2011, and Sleeper's archive holds the last number before kickoff, which knows who sat.

**Two looks, 97.5% ranges, whole seasons resampled.** (1) everybody; (2) men who aren't on a reserve list for that next game (2016 on: before that the file's reserve status is the season's end). (2) leans high: some went on the list after Tuesday.
**Rule, for each:** the share of his full number he scores. Whole range above 75%: **full** is nearest. Inside 25% to 75%: **half**. Under 25%: **zero**. Otherwise between two rules. (Halfway points between the site's own three answers.)
**Printed, no rule:** the average squared miss of 0, half and full by season; by games missed in a row, tag, bye, position, size; by body part with 60+ times. Also the game-day meaning of each tag.

**What it can't say.** Sleeper's return date isn't in any archive, so I can't pick out the men the page would show in full. J29's 2026 men are exactly those; this part says what an old tag means before anybody's opinion is added.

**Trials.** Dealt outcomes (tagged men get a random man's result from the same season): 92% of the full number, "full", as it should. Planted (plays 6 in 10 at 90%): 55%, "half", as it should. The code stops if a graded game isn't after the report.
**Seen before filing, by mistake:** the first trial didn't shuffle the last table, so I saw the real game-day line: Out played 0% of 3,283, Doubtful 2% of 633, Questionable 66% of 4,703 (57% of his usual), Probable 95% of 3,115. It has no rule and nothing was changed for it. Trials now stop before it.

**Where I'd look hardest for my own error:** (1) "his usual" over 8 games can hold the game he was hurt in, which makes the share read high; (2) reserve moves made by Tuesday are known to the page and not to look 1; (3) the full number's factors come from all 15 seasons at once; they are near 1; (4) a man released or traded while hurt counts as not playing for his old team's next game only if he played for nobody.

## Part 2. Weekly Report "Team trends" (filed Dec 30 2026, before its run; `lab2.py`, `report_block.py`)
**The page.** Four lists of five teams: Throwing more, Running more (pass rate over expected, last three weeks less the season), More plays, Fewer plays (plays a game, the same way). The lines are cut out of the live `build_report.py` and run on each past week; the lists come from the live `report.html`'s own `teams()`.
**Which.** Report weeks 5-14 of 2011-2025, 15 seasons (pass rate over expected exists for all of them). The next three weeks end by Week 17.
**A. Does it go on?** The team's next three weeks, less what its season average alone would say (a straight line fit on the other seasons), in the list's direction. The season average is the simple number beside it.
**B. Do its players score more?** Men at 5+ PPR points a game, 3+ games, on the field in the last two weeks: points a game over the next three weeks against up to 5 men (3 at the least) of the same position and week, nearest in points a game so far (within 1.5), on teams on neither list of the pair. Throwing more: QB, WR, TE. Running more: RB. More and Fewer plays: all four.
**Eight looks** (four lists, A and B), ranges 99.4%, whole seasons resampled. **Pass:** the whole range above 0 in the list's direction, and 12 of 15 seasons. Under 0: the wrong way. Else not shown.
**What follows:** B passes: keep, with the size. A passes and B doesn't: the trend is real and moves nobody's points: tuck away or cut. Neither: cut.
**Printed, no rule:** how much of any three-week swing is left; by position; men matched on their last three weeks' points too; passers and catchers on Running more teams.
**Trials.** Dealt outcomes, two deals: no look passes of 16. Planted +2 points of pass rate and +1 point a game for Throwing more: both found (+1.51, +0.87), nothing else.
**Seen before filing, by mistake:** the first planted trial put its effect on top of the **real** outcomes, so I saw the real figures for what wasn't planted: Running more went on (+1.47, 25% of the swing), plays didn't (5% and 0%), the backs of Running more teams -0.06, More plays +0.27, Fewer plays -0.08; and, with the plant taken off, Throwing more about +0.73 and its passers and catchers about +0.28 a game. So this part isn't blind. The weeks, the matching, the looks and the rule were set before that and haven't moved. Planted trials now start from dealt outcomes.
**Where I'd look hardest for my own error:** (1) the season average holds the last three weeks, so "the swing" is smaller early in the year; (2) weeks overlap, so only seasons count as separate; (3) points a game counts only games played: a man who gets hurt drops out of both sides; (4) Running more often means "was ahead lately", which the measure is meant to take out, and may not wholly.

## Part 3. End-zone targets, "Team share"; First looks (filed Dec 30 2026, before its run; `lab3.py`)
**The page.** Fifteen men with the most end-zone targets over three weeks, with the share of their team's. Same builder lines, every man kept for A.
**Done before.** J70's third set tried the end-zone share, with the goal-line share, as an input to a **usage** forecast (2016-2021): it didn't help. Touchdowns and points were never asked.
**Which.** RB, WR, TE at 2+ targets a game, 3+ games, on the field in the last two weeks; report weeks 4-13 of 2011-2025. The next four weeks end by Week 17.
**A. On top of what's there:** points, targets (season and last three weeks) and receiving touchdowns a game. A straight line per position learned on earlier seasons, scored on the next: 2014-2025, 12 seasons (three to learn from). The drop in average squared miss when the share is added.
**B. The page's 15** against up to 5 men like them (3 at the least; same position and week, points a game within 1.5, targets over three weeks within 1.5, not in the 15).
**Four looks** (touchdowns and points, A and B), ranges 98.75%, whole seasons resampled. **Pass:** the whole range above 0 and 75% of the seasons.
**What follows:** B passes on points: keep. Only touchdowns: keep as a touchdown note. Only A, with a tiny gain: tuck away. None: cut.
**Trials.** Dealt outcomes: nothing passes. Planted (ten points of share worth .05 touchdowns and .5 points): found in all four. The planted trial starts from dealt outcomes.
**First looks can't be tested:** the charting file they come from (2022 on) isn't on this Mac, and nothing may be downloaded.
**Where I'd look hardest for my own error:** (1) a man in the 15 has a role his points don't show yet for other reasons (a new starter); (2) B matches about half of the 15: the top names have nobody like them; (3) touchdowns so far is in A but not in B's matching.

## Part 5. Schedule Edge over the rest of the season and the playoffs (filed Dec 30 2026, before its run; `lab5.py`, `edge_page.mjs`; run ahead of Part 4 because it was ready first)
**The page.** One Edge number for Next 3, Next 4, Rest of season and Playoffs. Only the next four weeks were ever tested (0.092 for raw points allowed, 0.131 for the Edge, 2014-2025).
**How.** The live page's own `sfModel` and `seEdges` are cut out of index.html and run as they stood after Weeks 6, 8, 10 and 12 of each season 2011-2025. The page sees games up to that week, posted lines up to the coming week, last season's file (2010 only feeds 2011), and a retractable roof as closed. Its weights were fit on 2002-2025, so they have seen the answers: here they are learned again by the page's recipe (ridge, 2,000) on the **other** seasons of 2011-2025. Weights from earlier seasons only (2014-2025) and the shipped weights are printed beside them.
**What happened.** A position group's real points a game in the window less its own average up to then (full PPR, the page's `statsPoints`). Rest of the season: the weeks left through Week 17, 3+ games. Playoffs: Weeks 15-17, 2+ games. Score: rank match over the 32 teams, averaged over the four weeks and four positions of a season.
**Four looks:** each window against (a) no edge at all (0) and (b) raw points allowed, the page's other column. Ranges 98.75%, whole seasons resampled. **Pass:** the whole range above 0 and 12 of 15 seasons.
**What follows:** a window that passes (a) may stay; one that passes (b) too earns the Edge over raw points allowed there; one that fails (a) shouldn't be shown.
**Printed, no rule:** by week and position; the 8 easiest schedules less the 8 hardest in real points; the squared miss with and without the edge.
**Trials.** Each team given another team's results, two deals: nothing passes of 8. With the page's own edge really there: (a) found in both windows (+0.095, +0.105); **(b) isn't found even then** (+0.016, +0.032, 10 and 11 of 15), because raw points allowed holds much of the same. So a "not shown" on (b) is weak evidence.
**Where I'd look hardest for my own error:** (1) closing lines stand in for a Tuesday's for the coming week; (2) the group's own average holds its luck so far, which adds noise to every rating alike; (3) the other seasons' weights know later seasons: the earlier-only line is the check; (4) the four as-of weeks overlap, so only seasons count.

## Part 6. The kicker and defense low and high ends (filed Dec 30 2026, before its run; `lab6.py`; run ahead of Part 4)
**The page shows them:** Projections, K and D/ST drawers: "Floor, P20: 1 in 5 weeks below", "Ceiling, P80: 1 in 5 weeks above". K: Proj times three fixed numbers. D/ST: Proj plus three fixed numbers times the root of Proj + 1. (N136: made on 1999-2025; how often the real score falls inside was never printed.)
**How.** The live `kdst_log.py` makes the projection for every team-week from Week 3 of 2011-2025, seeing only the weeks before and lines up to that week; the live `ranges.py` lines make the band from 2011 to the season before. Scored 2014-2025, 12 seasons (three to learn from; nothing before 2011, though the page's own numbers go back to 1999). The shipped numbers are printed beside it. Standard scoring, the only one the page shows them in.
**Does it come true:** the share below the low end and above the high end. The site's bar (ranges.py): 17% to 23% at each end is right, outside is wrong.
**Does it beat the simple thing (2 looks, 97.5% ranges, seasons resampled):** the error of the three numbers (pinball) against one range for everybody, the same low, middle and high for all kickers (or defenses). **Pass:** lower with the whole range above 0, 9 of 12 seasons. Also checked: whether either end can put two men in another order than Proj does.
**What follows:** right and passes: keep, or tuck away if it says nothing Proj doesn't. Wrong: the page's "1 in 5" goes.
**Trials.** Scores drawn from the page's own band: 19-21% at each end, both looks pass. Scores dealt out: the ends still hold about 1 in 5 and both looks read the wrong way, as they should (a band that follows a useless projection is worse than one for all).
**Seen in the trials:** by arithmetic, not by results, the low and high ends always order two kickers, or two defenses, exactly as Proj does.
**Where I'd look hardest for my own error:** (1) the kicker formula's own weights were fit on 2000-2025, so the centre has seen these seasons; (2) closing lines; (3) the weather the page adds within 36 hours of a game is left out; (4) kicker points are whole numbers, so an end can sit on a step.

## Part 4. Scout's hand-set boosts and "Spot start" (filed Dec 30 2026, before its run; `lab4.py`, `scout_page.mjs`)
**Not run again: "Handcuff to X" (x1.15).** J80 graded it on Dec 30 (2016-2025): the order a little better, rank match +0.0078 [+0.0008, +0.0148], 8 of 10 seasons, the top three +0.06 points. It passed, barely. The real find there was a free back behind a starter who is **out**: +2.19 points a game.
**Free agents:** past the top 30 QB, 60 RB, 72 WR, 24 TE by points to date (waiver_report's pool; deeper leagues printed), after Weeks 4-16 of 2011-2025, 15 seasons. His numbers come from the live page's own `usageMap()`, `missedTeamGames()` and `SPOT_XFP`, run as they stood that week.
**A. "Fills X need" (x1.25, N148).** A manager's taste, so no forecast is expected of it. What it does to the list, and look 1: do the men it lets into the first 20 score more over the next four weeks than the men they push out? RB, WR and TE in one list by the page's usage value, each position raised in turn. FantasyCalc's redraft values, which the page uses first and sets each position's rate by, have no history: one point of expected scoring counts the same at all three here, and quarterbacks are left out.
**B. "Spot start: X expected points a game lately" (N160).** Last three games at QB 10, RB 6, WR 7, TE 5 or more, and he played in his team's newest game. Next week's points and whether it was a usable week (top 12 QB, 24 RB, 36 WR, 12 TE: the Streamers' own mark); men Out or Doubtful in the final report left out, as the page does.
- Look 2: noted men against free men of the same position, week and points a game so far (within 1; up to 5, 3 at the least): next week's points.
- Look 3: are the four lines better than expected points alone? As many men a week, the highest numbers whatever the position: usable rate.
- Look 4: the note against points a game so far, as many men at each position each week: usable rate.
- Printed: the usable rate by position with its 95% range, by band of his number, and beside the Streamers list's 33%.
**Four looks,** ranges 98.75%, whole seasons resampled. **Pass:** the whole range above 0 and 12 of 15 seasons.
**What follows:** 1 not passed: the boost moves men by taste only, and the page should say so or drop it. 2 and 4 passed: the note says something his points don't. 3 not passed: the lines add nothing to the number itself. Whatever the looks say, a note whose men are usable less than the Streamers' 33% shouldn't be called a "start".
**Trials.** Ten deals of next weeks inside a position and week: of 40 looks one read past its range (look 3, the wrong way, by a hair), none passed. Planted (+3 points for noted men): looks 2, 3 and 4 found it; look 1 stayed at 0.
**Where I'd look hardest for my own error:** (1) past the top 30/60/72/24 isn't a real free-agent list; the best of these are on rosters; (2) one exchange rate for three positions in A is my stand-in; (3) a traded man's missed games are counted on his last team; (4) the final injury report is known by Sunday, not on a Tuesday: it makes the note look better.
