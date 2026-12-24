# Seven more January items (J33 to J39): plans, drafted Dec 23 2026

Owner, Dec 23: "yes. write the plans for january." They come from a read of about 50 public fantasy projects against this site.

**Numbers:** first filed as J32 to J38, and moved up one the same day (J33 to J39): J32 went to a player-card item on main. Gemini's reviews of Dec 23 use the old numbers.

**Status: drafts, nothing registered.** Rule 10 wants a plan and its scoring code in one commit before the first run. The code isn't written, so each section
moves into its own folder with its script, and is frozen there, after Fable's review of the plans (JANUARY_PROCESS §3, "before the first run"). Gemini reviewed them Dec 23; what came of it is at the end.
No number, model or page changes from this file.

**Every item was looked at once already, with no plan filed.** Those looks are listed under "Seen" and count as peeks: the data they used can support a
result, but can't be the only thing that decides it. Each plan names data the peek didn't touch.

## Order, budget and odds

| Item | What it would fix | Dataset (REGISTER cap: 8 a year) | Looks | Chance to pass | When |
|---|---|---|---|---|---|
| J39 Neutral-site games | a bug: a "home" edge and the wrong roof abroad | weekly projections, bug fix | 0 | not a test | January, same rebuild as J30 |
| J34 Lines by build day, part A | what our backtests overstate by grading on closing lines | weekly projections, audit | 0 | report only | January, **before J7 is read** |
| J33 Real rookie draft order | the pick odds' stand-in, where real drafts exist (2021–2023) | rookie drafts (new) | 0 | not a test | January |
| J36 FantasyCalc's own adjustment | uneven trades graded on FantasyCalc values | trade log | 1 | 45% | when 300 new trades are in, **about April**; owner decides (P15 is his) |
| J38 "Will he last to my next pick" | the Draft Board's yes / no answer | rookie drafts (new) | 2 (one a window) | 65% / 70% | 2027 drafts: days 1–7, then day 8 on |
| J34 part B, Tuesday lines in the fit | the projection itself | weekly projections, **full** | 1 | 20% | 2028 or an open slot, **only if part A shows a third of the gain lost** |
| J35 Questionable teammates | targets and carries a doubtful teammate leaves | weekly projections, **full** | 0 | under 10% | **parked: the test can't see it** |
| J37 Wind gusts | windy games | weekly projections, **full** | 1 | 20% | log from now, decide after the 2027 season |

The weekly set has its 8 looks for 2027, the lowest at 35%, so under the owner's rule (highest chance first) J34 B and J37 wait. If active odds Stage A fails, Stage B and the role / body-part look can't run and two slots open; J34 B is next in line. J35 holds no place in the queue
(Fable, Dec 23; the power sum is in its section).

**The same for every plan below**
- Ranges: 3,000 bootstrap draws, 90% (J36: 95%, lab 62's level, since it's judged against lab 62's setting), by season-week (weekly), by draft (rookie drafts) or by trade; divided over the looks named (Bonferroni).
- Beat **today's version**, not a weaker one. Weekly items: squared error on bias-matched numbers, and bias not moved away from 0 by more than 0.05 PPR.
- Step 0: the script reproduces today's number from the live files before it scores anything. No match, no test.
- Print every block's window, seasons and rows; show that the change moves at least one number; inject one bad input and show that it is caught.
- No league, manager or draft IDs in any file here. A verdict starts with stamp.py's line.

---

## J33. The real order of rookie drafts

**Question.** The pick odds (data/pick-odds) have no past rookie draft position to rest on, so N71 stands in for it: NFL pick order with RBs moved up 18 (R39: "against
the few seasons of real rookie ADP that can be found"). Sleeper has the real drafts. How far off is the stand-in, and what do the odds look like with it fixed?

**Rows.** Finished rookie drafts in dynasty leagues the trade log already knows, and the same leagues in earlier years (`previous_league_id`). A rookie draft: at
least 75% of its picks from that year's class, 12+ picks, 8–14 teams for the main test, no keepers, and held after that year's NFL draft (the stand-in is NFL pick order; 10 of 329 were held before it). Superflex and 1QB apart. Classes 2021–2026: Sleeper has almost none before
(2 superflex drafts each in 2019 and 2020), which is the reason for the window (rule 5).

**The pick odds rest on nine classes, 2015–2023** (`CLASSES`, build_pick_odds.py). Real drafts exist for the last three.

**What's done (a correction, no look).** In a class with 20+ real drafts of the format, a player's place is his real average slot. 2015–2020, and any class or format with fewer, keep the stand-in with RB 18. Every cell that changes is listed, with the count of players who change group; the owner decides.
- **Players in fewer than half the drafts** (16 to 39 a class so far, against 46 in half or more) have no fair average: the drafts that skipped them don't count against it. They go after the last player with a real slot, in the stand-in's order.
- **TE premium.** The page labels these slots "mostly TE-premium leagues". They are: 7 of 8 superflex drafts seen for 2021, 19 of 24 for 2022, 31 of 40 for 2023. With a premium TEs go 2.2 slots earlier, QBs 1.2 later, RBs and WRs within 0.5. The order without a premium is printed beside it, and a format that reaches 20 drafts a class on its own gets its own order in place of the label.

**Dropped: a refit of the shift (Fable, Dec 23).** New leagues of the same six classes can't tell us more about 2015–2020 than the drafts already seen, whose answer is half known (below). RB 18 stays for the older classes until other evidence turns up. That may be a second source of rookie-only drafts with older seasons: **first check, before anything is planned on it: does it reach 2015, and can superflex and TE premium be told apart?**
Both are open questions (NOTES, J41).

**Reported, not a bar:** for 2021–2023, what the rebuilt odds say at each real draft slot against what those players did.

**Seen (Dec 23).** 335 rookie drafts from 110 leagues. Superflex gap by RB shift: 0 → 5.91, 18 → 5.35, 24 → 5.26, 30 → 5.18, **36 → 5.12**, 42 → 5.16. With TEs down 20 as well, 4.93.
1QB (139 players, 2024–26): 6.68 at 18, 6.20 at 42 or more. Best shift by class 60 / 39 / 42 / 21 / 36 / 48, so the exact number is soft. Odds rebuilt at 36: superflex picks 9–12, 54% → 50%;
5–8, 54% → 56%; 1QB 5–8, 61% → 53%; most others within 4 points.
**Seen again (Dec 23, after Gemini's note on classes).** The refit's own comparison (one RB shift, S1; a shift each for RB, TE and QB, S2) run on those same drafts: S1 −0.20 slots [−0.37, +0.06], S2 −0.30 [−0.55, −0.04], each better in 5 of 6 classes (2024 the exception). That is why it was dropped.

**Checks.** At RB 18 the rebuild equals the live file cell for cell (it did). A draft with a third of its picks veterans has to be thrown out by the filter. Sleeper calls: about 1,250 for 110
leagues, 8 a second; 600 leagues is under 20 minutes on GitHub Actions.

**Hand-set.** 75%, 12 picks, 8–14 teams, half the drafts, 20 drafts a class and format.

**Where I'd look hardest for my own error.** The leagues aren't random: they are reached from a few seed leagues, so their managers may draft alike. Split them by seed and by size and see whether the slots
move. And the table now mixes two kinds of class: real slots for three, a stand-in for six. A group's hit rate can move only because the two kinds disagree; print each group's rate for the two apart.

---

## J34. Lines as they stood on each build day

**Question.** The projection is trained and graded on closing lines, but the page shows a Tuesday number built on Tuesday's lines. METHODS lists this as a weak spot. How much of what the backtests credit
to the lines is there on a Tuesday?

**Rows.** The git history of nflverse's schedule file holds the lines as posted, many commits a day. The last commit before each day the page rebuilds: Tuesday 3 p.m. Eastern, Wednesday, Thursday and Saturday mornings, and Sunday an hour before the early games (stats-refresh.yml, proj-refresh.yml). Seasons 2021–2025, Weeks 2–18, walk-forward;
2020 has only 85% of the lines and is reported apart; nothing exists before (rule 5). 2026 Weeks 2–18 are a check, not a decider (already a veto season).

**Part A, an audit (no look, no pass rule).** The shipped model, trained as today, scored on closing lines (what we report), on each build day's lines (what the page had), and on no lines (each team's average implied points in this season's earlier weeks only, pulled toward last season's; never the week being scored or later ones).
Report squared error, bias and start / sit pairs by position, and the share of the lines' gain that is left on each day. METHODS and How it works take the table, not one Tuesday number.
**J7 depends on it.** Rule, to be written in REGISTER before the read: J7 ships only if it passes on Tuesday's lines **and** on closing ones. The audit can stop J7; it can't pass it.

**Part B, one look (waits for a slot, and for part A).** It runs only if part A shows a third or more of the lines' gain gone on Tuesday: with less than that there's too little for a shrink to win back. One extra shrink on the line inputs: distance from the team's average so far, times s, with s fit on earlier seasons only. 2020's lines (85% there) are the seed for 2021 and are not scored, which leaves five scored seasons, 2021–2025. Pass: squared error lower on Tuesday-built numbers with its range
below 0, at least 4 of 5 seasons, bias rule kept.

**Seen (Dec 23).** Even weeks 2–16: every line present 2021–2026; the commit used was 0.2 hours old in the middle case, 15.7 at most. From Tuesday to kickoff a team's implied points move 0.73 on average, and 2 or more in 7% of
cases. No projection has been scored on them. Lines for later weeks are in the history only for some seasons (next week: 38% in 2021, 93% in 2023, 90% in 2026, about none otherwise), so Schedule Edge's look-ahead can't be tested this way.

**Checks.** The commit's time, not the file's date, sets "as of"; a test plants a line posted at 3:01 p.m. and it must not be used. On Sunday's last commit the lines equal today's file.

**Hand-set.** The five times above (when the refreshes run); a third.

**Where I'd look hardest for my own error.** A commit can carry an old line: check that lines do move within the week. Injury tags have the same fault (the backtest knows Sunday's), and this doesn't touch it, so don't call the result
"what a Tuesday number is worth".

---

## J35. Questionable teammates (parked Dec 23)

**Parked: the test can't see an effect of the size we expect.** Fable asked for the power sum before a slot was held, and this plan's own rule said to do it (last paragraph). Run Dec 23, no projection scored (early look `j35_power.py`): on 6,264 teammate-weeks, 2020–2025, the change moves a teammate 0.13 points on average (0.55 if the player were ruled out).
The gain in squared error would be about 0.04, or 1.3 standard errors, **if our model's own effect is exactly right**. The range would clear 0 in about 36% of tries and 5 of 6 seasons come out better in 41%, before Stage A has to pass and Sleeper's half has to leave something over. The effect would have to be twice as big to be found four times in five.
**What brings it back:** Stage A passes, and either more seasons or a stronger read on who sits. The rest of this section stands for then.

**Question.** When a teammate is out, the model gives his share of targets and carries to the others (`vacated_target_share`, `vacated_carry_share`), but only for players ruled Out or Doubtful. A Questionable player counts as fully
there. Does counting part of him help?

**Runs only if active odds Stage A passes.** Its winner gives each player's chance to play from his tag and his practice week.

**Rows.** The live builder's own training frame, from 2013, on the offensive-snap grading set. **Scored: 2020–2025, six seasons, walk-forward,** because Stage A's chance to play is out of sample only from 2020 (its game-day statuses start in 2019). 2026 is a veto only.
The training rows of 2013–2019 need a chance to play too: the same form as Stage A's winner, fit with "played" = one offensive snap that week, each season left out of its own fit. **Step 0 for that label was run Dec 23** (no projection or points in it): on Questionable players with a real role, 2019–2025, it agrees with the game-day status in 99.0% of 997 cases, 97.8 to 99.4% by season; all ten misses were active without a snap. On every Questionable player it is 94.2%, on the whole injury report 95.5%:
backups who dress and don't play. They carry little of the vacated share. The lab prints it again; under 97% on the real-role players, J35 doesn't run. There's no fallback window: Stage A is in sample in 2019, so starting there would leave five seasons.

**Form (k = 1).** Vacated share = the sum over teammates of share × (1 − chance to play). Out stays 1, no tag stays 0. **The model is refit** with the column defined this way in training as in use, everything else the same: the old weights were learned on a column that
only ever held full absences. (Plugging the new number into the old weights is reported beside it, not decided on.)

**When it can matter.** The injury files hold one row per player and week, the final report: dated Friday or Saturday in about 85% of rows (Wednesday or Thursday for Thursday games). So the test measures the number from Saturday's build on. On Tuesday's and Wednesday's builds there is no report for the coming week:
no tag, chance to play 1, the same number as today. A tag left over from last week is never read as this week's. The files stopped carrying dates in 2025, so "published in time" can be checked through 2024 only.

**Pass.** Squared error lower on teammates of a Questionable player who has a real role (15%+ of targets or 30%+ of carries), range below 0, at least 5 of 6 seasons; not worse on everybody.

**Seen (Dec 23).** 2016–2026: 1,606 Questionable players with a real role, 9 a week; 23% sat (no practice 48%, limited 21%, full 6%). No projection was scored. About 860 of the 1,606 are in the six scored seasons (112 to 176 a season).

**Checks.** A Tuesday build must equal today's number for every player. The player himself is left alone: that is Stage B, and the same information must not be charged twice (Sleeper's half of the blend may already have it: run the double-discount check on
teammates too). A made-up 0% chance must give exactly the Out number.

**Hand-set.** 15% and 30%; 97%.

**Where I'd look hardest for my own error.** Power. The average effect is a quarter of an Out, on 9 players a week, so "no difference found" is the likely result even if it's real. Work out the smallest gain the test can see before running it; if that is larger
than a quarter of the Out effect, don't spend the look.

---

## J36. FantasyCalc's own adjustment for uneven trades

**Question.** On FantasyCalc values the page grades a 2-for-1 with KTC's curve at 0.15 strength (P15; lab 62 found 0.15–0.25 about right). FantasyCalc's own calculator uses a different rule. Does that rule make real uneven trades look fairer?

**The rule, as its public page computes it:** only when the piece counts differ. The side with fewer pieces is credited, over the k smallest pieces of the other side (k = the difference, smallest first, i = 0, 1, …): floor(min(0.6982 × value, 753 + 0.23 × i)).

**Rows.** The trade log, lab 62's filters and trade-date values. Decided on trades made **after Dec 23 2026**, two-team, player-only, piece counts different; full PPR, at least 300. **That isn't January.** The log took in 322 such trades in November, but 36 in January, 60 in February, 118 in March and 155 in April of 2026: at last offseason's pace 300 arrive in about mid-April. It runs once, when the count is reached; nobody looks before. Offseason trades may
differ from the season's, so the result is also shown by month.

**Form (k = 1).** FantasyCalc's rule in place of the 0.15 curve, wherever the page grades on FantasyCalc values: FantasyCalc mode, and Blend's FantasyCalc half, which takes its strength from that mode's Auto (`evalIds`). KTC mode and Blend's KTC half stay. Blend's own
median gap is printed before and after, and may not get worse.
**The league's own fit:** the test compares the two starting rules, no league fit in either. Auto then pulls the 0.15 toward each league's trades, and FantasyCalc's rule has no such dial. If it passes, the plan for the page is a multiplier on the credit, starting at 1, with the same pull; that
needs its own check before it ships.

**Measure and pass.** Lab 62's: the median gap between the sides, in %. Lower than the shipped rule's by trade bootstrap, 95% range below 0, and the average signed gap closer to 0. A pass is a recommendation: P15 is the owner's setting.

**Seen (Dec 23).** On 65 uneven Nov–Dec trades (only leagues with no TE premium, a small part of the log) the two rules differ by 8.1 points in the middle case, 23.7 at the 90th percentile, and name a different winner in 8%. Which one is fairer wasn't scored.

**Step 0.** The formula against the live calculator: 10 trades typed in by hand, equal to the point, spread over 10-, 12- and 14-team settings and both QB formats. At least three are 3-for-1 or 4-for-1, because the 0.23 × i part is 0 in any 2-for-1, and at least three have a piece under 1,078, where 0.6982 × value is the lower side. In the copy of its code this plan was written from, the rule takes only the two sides and dynasty or redraft, so 753 shouldn't move with league size; if it does,
the trades are graded only where the size matches. If the site has changed it, use what it does now and say so here.

**Hand-set.** 300 trades, Dec 23.

**Where I'd look hardest for my own error.** "Real trades are fair" is the assumption under both rules, and people who trade with FantasyCalc open will make trades that look fair on it. A pass shows agreement with how people trade, not that the credit is right.

---

## J37. Wind gusts

**Question.** Sustained wind was tested in the Dec 17 weather lab and adds almost nothing once the line is in. Gusts were left out on purpose then. Do they say something the line doesn't?

**Now, no test:** the shadow weather log keeps the strongest forecast gust in each game's window (`gust_mph`; weather.py, its test, this branch). No page or projection reads it. It has to be on `main` to run there.

**Form (k = 1), after the 2027 season.** A QB, WR or TE projection is cut by b percent for each mph of gust above 20, one b for the three, fit on earlier seasons. A percent, not points: the same points off an 18-point QB and an 8-point TE would be two different claims (Fable; chosen before anything is scored). Graded on the **day-ahead** forecast, never the observed weather or a near-kickoff one: the rain term passed on the second and failed on the first (N133).

**Rows.** The forecast provider keeps day-ahead runs from 2024 for its full set of models and from 2021 for one of them (GFS; the Dec 17 lab's note). That one model is used for every season, so the source doesn't change midway, and our own log is a check beside it. First step: confirm it has gusts back to 2021. 2021 is the seed and isn't scored; scored: 2022–2027, six seasons.

**Pass:** squared error lower in games with gusts of 20+, range below 0; bias rule kept; better in all but one of the scored seasons that have 10+ such games (with fewer than four of those, the season count is dropped and the range decides alone).
**Expect few games:** sustained wind of 15+ mph was measured in 12 to 29 games a season, 2018–2025. Print the smallest effect the sample can see before scoring; if it is over 1 point for a WR, wait another season.

**Seen (Dec 23).** In another public model's own results (549 open-air games, 2023–2025), games with gusts of 24–30 mph finished about 3.7 points under the betting total (50 games). Those were not day-ahead forecasts, and nobody chose the cut in advance.

**Hand-set.** 20 mph; 10 games; 1 point.

**Where I'd look hardest for my own error.** 50 games. And gusts come with cold and rain: put both in the base before crediting the gust.

---

## J38. "Will he last to my next pick"

**Question.** The Draft Board answers this with a yes or a no, by running the market order forward exactly. Real drafts spread out. Can it give a percent that holds?

**Form, frozen here (k = 1).** Nothing from the class being drafted except its market order, so it works on the first day of draft season. For a player at market slot m who is still there at pick a, the chance he is there at pick b: among players of the **2022–2026** drafts whose slot was within 2 of m and who were there at a,
the share still there at b, pulled toward a normal curve with weight 4. The curve's spread by slot: 0.8 for slots 1–3, 1.5 for 4–6, 2.1 for 7–12, 2.9 for 13–18, 4.3 for 19–24, 5.0 after.

**Rows that decide.** Superflex rookie drafts of the **2027** class, 10–14 teams, in **two windows, each read once and judged alone** (two looks):
- **Window 1:** drafts that start in days 1–7 after the NFL draft ends. Read on day 15.
- **Window 2:** drafts that start on day 8 to day 60. Read on day 75.

**Each window needs 60+ drafts of its own and has to clear both bars below by itself.** The percent shows only in a window that passed; in the other the board keeps yes / no. A window short of 60 drafts isn't read and doesn't pass. Nothing that decides has been seen.

**Slow drafts.** Many take days. The window goes by the day the draft starts; m, a player's market slot, is **the board's order on the day of each pick**. Sleeper doesn't say when a pick was made (its pick rows have no time, only the draft's start and last pick), so that day has to be recorded as it happens: see the task below. A pick whose day wasn't recorded is dropped and counted.

**Before the draft (a task, on `main`, running from draft night):**
1. **The board's daily order.** ktc.json and draft_latest.json are already saved once a day, so most of it is on file in git. What's missing is a script that rebuilds the board's own order from a day's files, the days before the class has values included. Write it, and check it against the live board before April.
2. **A daily count of picks made** in each 2027 rookie draft the crawler finds: a hash of the draft, its start day, format, and how many picks were in. No league, manager or draft ID. That dates every pick to the day.

**When it helps.** Of the 238 superflex drafts seen (2021–2026), 53% started in window 1, 39% in window 2 and 8% later. A percent is shown only for the window it was tested in, and each window is read after it ends, so **the first drafts it helps are 2028's.**

**Pass, in each window, on each question by itself ("8 picks later" and "at your next pick"):**
1. Every 10-point group with 300+ cases within 8 points of what happened. This is the bar that decides.
2. Brier score, range by draft below 0, against **today's answer written as a percent**: how often a yes and a no came true in 2022–2026 (79% and 21% for 8 picks later, 79% and 8% for the next pick). Beating the bare yes / no is no bar: any sensible percent beats a 0 or a 1, and it did in every try (Fable).

If a window passes, the board shows the percent there, superflex 10–14 teams only. 1QB and bigger leagues keep yes / no until they have 60 drafts.
**Not a bar:** beating the plain curve. It's reported. 60 drafts would show that gain only 22 to 31% of the time, so asking for it would throw away a good answer for being slightly better than another good one.

**Seen (Dec 23), three times.** 266 drafts of 2022–2026.
1. Counts from the same class's other drafts: Brier .150 against .162 for a curve and .248 for the base rate. Weight 4 was picked here. That form needs drafts of the class, so it isn't the one frozen.
2. After Gemini's review, the form above, each class scored on the other four:

| | Cases | Lasted | Yes / no | Curve | This form | Furthest group (200+) |
|---|---|---|---|---|---|---|
| 8 picks later | 17,897 | 46% | .210 | .154 | **.152** | 5.4 points off |
| At your next pick | 16,282 | 17% | .102 | .077 | **.076** | 3.6 points off |

Its edge on the curve is −.0024 [−.0039, −.0009] and −.0018 [−.0030, −.0008], most of it from 2022; in 2025 the two were level. In 60 drafts drawn from these, the form beat yes / no with its range below 0 every time.

3. After Fable's review: the calibration bar on each class alone, against counts from the other four. Furthest group, 8 picks later / next pick: 2022 3.5 / 3.3, 2023 4.6 / 0.1, **2024 8.1 / 5.7**, 2025 5.0 / 1.4, 2026 7.0 / 3.8. **Four of five pass.** Drawing 60 drafts at a time, 2023, 2025 and 2026 pass in 88 to 100% of tries, 2024 in 28% (2022 has only 25 drafts). Against
yes / no as a percent it is better in all five on both questions, and 60 drafts show it in 62 to 100% of tries. So 65%, not 85%.

**Hand-set.** Within 2 slots; weight 4; the spreads; 60 drafts a window; days 7 and 60, and the read days 15 and 75; 8 points and 300 cases (wider than the 5 first written, because one class of 60 drafts is noisier than the five classes above; changed after seeing the 5.4).

**Where I'd look hardest for my own error.** The slots above are averages of finished drafts, which is a better market order than the board has on day one. Window 1 is judged alone for that reason. The odds of passing come from finished-draft slots, so they are on the kind side.

---

## J39. Neutral-site games (bug fix)

**What's wrong.** The schedule file names a home team in games abroad, and build_proj.py gives it the home edge. It also trusts that file's roof: for 2025's games abroad it holds the listed home team's own US stadium, and for 2026 it calls Melbourne, Paris and Munich domes, which are open-air.

**Size.** 65 regular-season games since 2013, 7 in 2025 and 9 in 2026, every one already played. So **no projection on the site is wrong because of it today**, and nothing needs to go out before January. The home flag moves a QB 0.52 points, others 0.02–0.07; the indoor flag QB 0.44, WR 0.47.

**Do.** `is_home` = 0 for both teams when `location` is "Neutral"; the roof from stadiums.json by stadium. That file already has 2026's nine right: Melbourne, Paris and Munich open, Madrid's Bernabéu retractable. For a retractable roof the schedule file's open / closed is kept (it says closed for Week 9), as at the five US ones. So no neutral game is made outdoors just for being abroad. And the 2025 games' real stadiums are added by hand from the league's schedule. Two of 2025's roofs are wrong for it: Week 1 (São Paulo, listed as a dome) and Week 10 (Berlin, listed closed) were open-air. Week 11 (Madrid) is listed as the home team's outdoor stadium, so that roof's state that day has to be looked up. Rio 2026 is marked `open`, which the builder already reads as
outdoors (`is_dome` counts only dome and closed). Same rule in Schedule Edge and wherever else both files are joined. With J30, in one rebuild, each reported alone.

**Test.** Walk-forward error by season, before and after, reported. It stops only if error is worse with its range clear of 0: "not worse in every season" would fail by noise. With 130 team-games it can't be shown to help, and doesn't need to be.

**Where I'd look hardest for my own error.** Some "Neutral" games are moved home games (weather, a stadium in use), where the listed home team may have had the crowd. Read Dec 23, with Fable's list: six of the 65 are moved US home games, Buffalo at Ford Field (2014, 2022), San Francisco's three in Arizona (2020) and New Orleans in Jacksonville (2021). They lose the home edge too: the team wasn't at home, and the crowd was thin or absent.

---

## Gemini's review of these plans (Dec 23), each point checked first (rule 8)

| Point | Checked | Done |
|---|---|---|
| J34 B: 2021 has nothing earlier to fit on | right | 2020 is the seed, unscored; 4 of 5 stands |
| J37: six scorable seasons, not seven | right, and the rows were wrong too: day-ahead runs from the full set start in 2024, one model's in 2021 | one source, six scored seasons, all but one, a floor of 10 games a season |
| J36: 95% against the shared 90% | right | kept at lab 62's 95%, said so |
| J39: tag the Bernabéu retractable | already so in stadiums.json | said how a retractable roof is read |
| J33: drop the 110 leagues, not only matching drafts | right | one matching draft drops the league, all seasons |
| J33: does the shift drift | fair | printed with its slope and range |
| J34 A: prior weeks only | fair, it wasn't said | said |
| J36: does 753 move with league size | not in the copy of the code we have; "about the 290th player" couldn't be confirmed from it | step 0 covers three sizes |
| J36: does Blend's FantasyCalc half take it | yes, from `evalIds` | said, with Blend's own check. Found while looking: the rule has no dial for Auto's league fit |
| J38: his class, or 2022–2026 | right, the text had both | 2022–2026, re-scored that way |
| J38: both questions or pooled | fair | each by itself |
| J35: refit or old weights | fair | refit |
| J35: chance to play before the reports | fair | 1, so Tuesday's number is today's |

Second pass, the same day: the revised plans confirmed, no new points.

**After Gemini's second pass (Dec 23, found while packing these for Fable; Gemini hasn't seen it):** J35 said it would score eight seasons from 2018. Stage A has no out-of-sample chance to play before 2020, so it is six, 5 of 6, with a rule for the older training rows.

**Gemini's third pass (Dec 23, 5:40 p.m.), each point checked:**

| Point | Checked | Done |
|---|---|---|
| J35: measure the label on Questionable, real-role players, not every row | right: 99.0% there, 94.2% over all Questionable. The check as first written would have failed for a reason that doesn't matter | run and written in |
| J35: the window if the label fails | right, it left 2020 with an in-sample year | no window: it doesn't run |
| J33: the six classes are the real sample | right, and it changes the plan: by whole class the RB shift's range crosses 0 on the drafts already seen. Our 85% was an answer to the wrong question | range by class, odds cut to 30% / 45% |
| (found while checking) J33 said the pick odds go back to 2011 | they use 2015–2023, and three of those classes have real drafts | Part A uses the drafts themselves there |

## Fable's review (Dec 23, of the version before J33 was rewritten), each point checked

| Point | Checked | Done |
|---|---|---|
| J36: 300 trades won't be there in January | right. "Next fall" came from our 65, which left out TE-premium leagues; the whole log had 322 in November. Offseason pace: about mid-April | date moved, one read at 300 |
| J36: hand trades must reach the parts of the formula that differ | right | 3-for-1s, 4-for-1s and small pieces |
| J38: beating yes / no is no bar | right, it passed in every try | the same answer as a percent is the bar |
| J38: run the full rule on each class | four of five pass; 2024 misses by 0.1 | odds 85% → 65% |
| J38: early weeks fail, later pass; and when it ships (changed again below) | 2028, as it says | decided on the first seven days |
| J33: range by league, not draft | right as far as it goes. Since then it is by whole class, which is stricter | none needed |
| J33: a report on 2021–2023, drafts before the NFL draft, TE premium apart | right: 10 of 329, and 85% of superflex drafts are TE premium | all three in |
| J34: the page rebuilds five days a week | right (the two workflows) | a table by day |
| J34: say before the read how J7's two readings count | right | must pass on both |
| J34 B: a stop rule | right | a third of the gain |
| J35: do the power sum now; under 10% | its rule of thumb (p² of the Out effect, about 5%) is 7% once practice status is in. Same answer: 36% at best, and less in practice | **parked** |
| J37: percent, not points | right | percent |
| J39: 65 games, two wrong roofs in 2025, Madrid, Rio, six moved home games, the test's wording | all confirmed in the file; the builder reads `open` as outdoors | all in |

**Fable's second read (Dec 23: J33 as rewritten, J38, waiver bids; Gemini agreed with all of it), adopted by the owner:**

| Point | Checked | Done |
|---|---|---|
| J33: keep the correction, drop the refit | agreed | dropped; RB 18 stays for 2015–2020 |
| J33: the TE-premium mix | 57 of 72 superflex drafts of 2021–2023 are TE premium: too few without to filter on | labeled; its own order where a format has 20 drafts |
| J33: players in under half the drafts | 16 to 39 a class | after the last real slot, in stand-in order |
| J33: another source of older rookie drafts | not checked: whether it reaches 2015 and splits formats is open | J41 |
| J38: two windows, read once each, 60+ drafts and both bars in each | sizes fit: 126 and 92 of 238 | in |
| J38: the board's order on the day of each pick | **Sleeper has no pick times**, so it can't be rebuilt afterwards | a daily pick count is part of the task |
| J38: log the board's daily order from draft night | its inputs are already saved daily | the task is the script that rebuilds the order, checked before April |

