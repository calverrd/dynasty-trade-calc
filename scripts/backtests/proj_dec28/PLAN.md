# Weekly projections against the top analysts' methods: plan (filed Dec 28 2026, before any candidate is scored)

**Owner, Dec 28:** "Next look at our projections model for each position. Try to make them more accurate. Take a look the attached photo. These are FantasyPros most accurate
in-season analysts since 2021. See what you can find on their methods to help ours. Subvertadown is another analyst to check out. Don't forget to do kicker and dst. Have
model:claudeAgent/claude-opus-5-6 check and refine your work."

Shadow only. The playoff pause holds: nothing live changes, nothing is pushed. A pass here earns a place on the January list, no more.

**The photo did not arrive** (no attachment reached the session). The leaders below are tallied from FantasyPros' own yearly accuracy pages, 2021-2025.

## What the research found (RESEARCH.md has the sources)

- **Leaders, 2021-2025 in-season:** Patrick Thorman, Sean Koerner, Jeff Ratcliffe, Joe Bond, Tyler Orginski (a tally of the yearly top 10; FantasyPros prints no multi-year table).
- **Most have published almost nothing about how they rank.** What is on record: start from volume and team totals (Thorman, Ratcliffe / PFF, Draft Sharks), update late in the
  week (Koerner, Boone), game simulations (Koerner, 2019), expected touchdowns over a player's own rate (Spratt).
- **Subvertadown is the one full account:** plain linear models, 10 to 15 inputs kept only if they help with each season held out, betting lines near the top, models tuned to the
  time of season, and stated levels: kickers 0.15 for most sources, about 0.20 for the best, 0.30 his target; D/ST 0.35 to 0.40.
- **The strongest public finding is not a method.** An average of sources beat a single source in 63% of comparisons, 2015-2025 (Fantasy Football Analytics); FantasyPros' own
  consensus finished second of all its experts in 2010.

## What that means here: 20 ideas against the record

The table below is the list of 20 (RESEARCH.md has the sources, not a numbered list). **Corrected Dec 28 after the checker's review:** 14 were already tested or are live
(at least five partly on seasons before 2011: the kicker's bend at high totals, the D/ST parts, Lab F, and, found by the checker's second pass, K2 itself (fit from 2000,
developed on 2004-2017) and the D/ST spread (developed on 2004-2017, judged on 2004-2025 pooled as well as on 2018-2025); two partly on Gemini's runs, which nobody filed first: the opponent split, QB by
parts), 2 are waiting (active odds, a 2027 slot; props, once logged), 3 are tested here for the first time (S1, S2, K2f) and 1 is not run (kickers on teams expected to lose).
This first said "seventeen are already tested, live or on the January list". Also in RESEARCH.md and not in the table: game simulation, play counts weighted 5 / 3 / 1 by
season, RB work split by role (REGISTER.md, "Weekly projections 2013-2026" and "K / D/ST"):

| Idea from the research | Where it stands here |
|---|---|
| Average with outside projections | Live since Dec 22 (the learned mix with Sleeper). **The experts' consensus in the mix is the largest gain on record and is off by the owner's Dec 18 ruling:** -0.276 [-0.382, -0.174] against -0.136 without it, squared error on 2022-2025. ESPN as a third source is January's J24 |
| Shrink toward the position average | The correction can learn it; Dec 25's curved inputs (form B) failed |
| Kicker: own implied total, not the game total | Live (K2) |
| Kicker: volume by parts, long kicks, accuracy | Screened on 2002-2017 (kdst_v2), worse than the points pace. **Not tested since the pace began to matter (2013 on): K2f below** |
| Kicker: the implied total bends at the top | Screened on 2004-2017 only (`k_dimp_sq`, "directional only", its holdout never opened): not a "no" under the floor |
| D/ST: opponent implied points; the spread adds nothing | Live; the spread failed here too (Dec 22) |
| D/ST: opponent traits, sacks and picks by parts | dst_lab, kdst_new (parts passed small, not built), R69 (closed) |
| Opponent-adjusted "points allowed", tuned windows | aFPA failed development; the opponent split was rejected; the Schedule Edge inside the mix was stopped |
| Last season fading out early | Lab F failed for K and D/ST; the player model carries last season already |
| Top-down from team plays; pace | proj_topdown; plays a game failed its holdout (Dec 25) |
| Expected touchdowns | In the model (expected points) |
| Roles moved when a back is out | Team context, live Dec 24 (teammates out or back) |
| QB: rushing, defense, own run game | In Sleeper's stat line and the mix; QB by parts was rejected |
| Sunday re-run, late updates | The midweek check held (Dec 22) |
| Pull players unlikely to play | The active-odds lab, 2027's first two slots |
| Keep an input only if it helps with seasons held out | The rule every lab here follows |
| Player props | Logged since Week 15 only; held until a season of logs exists |
| **Models by time of season** | **Not tested: S1 below** |
| **What the contest scores: the startable pool** | **Not tested: S2 below** |
| Kickers on teams expected to lose (his own untested idea) | The squared spread and total were screened, nothing; not run |

## Windows (CLAUDE.md rule 5: every season from 2011 the data supports)

- **Players:** 2018-2025, 8 seasons, 42,514 player-games: every season Sleeper's archive has. Our own half is fit walk-forward from 2013 (snap counts). 2026 Weeks 1-15: 4,988
  player-games (448 QB). 2026 Weeks 16-18 are cut from this lab's copies of the data and are never read.
- **K and D/ST:** fit from 2011, scored 2016-2025, 10 seasons, each by a fit on the seasons before it (5 at the least). 2026 Weeks 3-15 as a veto. This is the first K and D/ST
  test under the floor: the labs before it fit from 2000 and scored from 2004.

## Part S: weekly player projections (3 looks, counted in 2026; this dataset is far past its cap of 8 on the owner's say, Dec 22 to 28)

Rows, live form, measures: weekly_dec25's, imported. The live form is the fixed blend plus the learned correction (ridge 3000 and trees, averaged) on its 85 inputs, team
context in, no expert ranks. 2018-2021: each season held out of the other three. 2022-2025: walk-forward from 2018.

- **S1. Time of season.** Two inputs added to the correction: the week, and a flag for Weeks 1-4. Source: Subvertadown fits "different models tuned to the time of season".
- **S2. The startable pool.** The correction is fit with rows inside FantasyPros' weekly pool (by Sleeper's number: QB 20, RB 40, WR 50, TE 15) counted twice. Source: the
  contest scores only that pool. One weight, no grid.
- **S3. QBs only: a lighter penalty.** Dec 25's form A (the ridge penalty half the position's rows) gained only at QB (-0.145 [-0.245, -0.046]) and failed on a pairs tie
  across all positions. That was seen, so 2018-2025 can't test a QB-only version. Form A never read 2026: **S3 is scored once on the QB rows of 2026 Weeks 1-15,** fit on
  2018-2025.

**S1 and S2 pass if all four hold,** squared error against the live form (weekly_dec25's rule, two candidates):
1. all eight seasons: lower, its 97.5% range below 0 (the wider of player and season-week clusters, 3,000 draws);
2. 2018-2021: lower, in 3 of 4 seasons;
3. 2022-2025: lower in 3 of 4 seasons, and no position worse with its 95% range wholly above 0;
4. bias-matched miss not higher, start / sit pairs not lower.
Then 2026 Weeks 1-15 once, a veto only (those weeks were used before): vetoed if squared error is higher and pairs are lower. 2026 is not read for a form that fails 1-4.

**S3 is a lead** if its squared error on those QB games is lower with a 95% range below 0 and pairs are not lower. A lead is not a pass: it goes to January as one frozen run
on 2026 Weeks 16-18 and 2027. Otherwise it is dropped.

## Part K: kickers and D/ST (3 looks, counted in 2026, on the K / D/ST dataset)

Rows, base, fit, measure: kdst_v2's table and kdst_v3's helpers, imported from main. Standard scoring, Weeks 3+, closing lines.

- **K1. The live kicker form fit from 2011** (not 2000). The floor needs this answer: January either refits from 2011 or the owner states an exception (NUMBERS R77).
- **K2f. Field goals only in the pace.** K1 with the team's pace counted on field-goal points alone (makes at 3 / 4 / 5; no extra points, no misses), the same 8-game pull.
  Source: Subvertadown, "'sum of all FGs' is the component with the highest predictive value"; misses carry nothing forward. Extra points follow touchdowns, which the implied
  total already carries.
- **D1. The live D/ST inputs refit from 2011** (kdst_v3's control, against the same from 2000). Same reason as K1.

**K1 and D1 are "no worse" tests:** *worse* if the pairs range is wholly below 0 or the squared-error range wholly above 0; *better* if the pairs range is above 0 and squared
error is not higher; otherwise *no worse*. Kicker ranges at 97.5% (two candidates), D/ST at 95%.
**K2f passes** against K1 if its pairs gain has a 97.5% range above 0, it is better in 7 of 10 seasons, squared error and mean-matched miss are not worse; and it must be no
worse than the live form's fit from 2000 (pairs and squared error). 2026 Weeks 3-15: vetoed if pairs and squared error are both worse.

## Amendment 1 (filed Dec 28, after parts S and K were scored and before `cons.py` scores anything): the consensus and team context together

**What was seen first:** parts S and K (out/sk.txt, out/kd.txt): nothing passes; K1 and D1 are no worse. No consensus form has been fit or scored in this lab. `cons.py check`
printed counts only: 23,144 player-games on 2022-2025, 77% with a consensus rank (the same rows and share as stack_lab's confirmation).

**Why.** The research's strongest finding is that an average of sources beats one source, and the largest gain on record here is the experts' consensus in the mix (-0.276
against -0.136 without it). It is off by the owner's Dec 18 ruling. Since Dec 24 the page has team context, and **today's switch (`CONSENSUS_ON`) turns team context off as
it turns the consensus on.** On file the two are about level: team context -0.166 on top of -0.136, the consensus form -0.276. So flipping the switch as coded would gain
about nothing. The two together have never been scored. The owner's decision needs that number.

- **S4 (1 look on the weekly data, counted in 2026; 4 in all for this lab).** The live form with the consensus added as stack_lab froze it on Dec 22: the base is 0.65 x the
  blend + 0.35 x the consensus points (the blend where a player has no rank), and the correction's inputs are the live 85 plus the consensus points, their gap to Sleeper and
  the experts' spread. Nothing is tuned: every setting is the live form's or stack_lab's.
- **Window:** 2022-2025 walk-forward, 4 seasons, 23,144 player-games: the consensus archive starts in 2020, so 2018-2021 can't hold a season out. Fewer than part S's eight.
- **S4 passes if all five hold,** against today's number (team context, no consensus): (1) squared error lower, its 95% range below 0 (the wider of player and season-week
  clusters); (2) lower in 3 of 4 seasons; (3) no position worse with its 95% range wholly above 0; (4) bias-matched miss not higher, start / sit pairs not lower; (5) lower
  than today's switch (the consensus without team context) too, or team context adds nothing to it. Then 2026 Weeks 1-15 once as a veto (squared error higher and pairs
  lower); 2026 is not read if it fails.
- **What passing means:** the size of the gain the owner would be choosing. Nothing ships; the consensus stays off unless the owner says otherwise [added after the checker's review: and the publisher agrees,
  NUMBERS N177 on main]; building it would be a January item with its own parity tests.
- **Beside it, report only:** today's number, Sleeper and S4 against the consensus by itself (the rank turned into points), on the ranked rows.

**Where I'd look hardest:** (1) both parents passed on these same four seasons, so their sum passing there is the expected result and weak evidence; 2026 Weeks 1-15 are a
used veto. (2) The ranks are Friday scrapes; the page builds earlier in the week too, when the experts' ranks are older. stack_lab's midweek check covered Sleeper's and
our numbers, not the ranks. (3) A player with no rank falls back to the blend; the script stops if one doesn't.

## Amendment 2 (filed Dec 28, after S4 was scored and reviewed, before `export_cons.py` fits or writes anything): the build

**The owner, Dec 28, after the results:** "turn the consensus on with team context kept on". So S4 is built now, on a branch off `main` (`consensus-team`), and waits there for his
`push`. This is a change to a live number during the playoff pause, made on his instruction. **Still open and his to settle:** NUMBERS N177 on main records that the
publisher's terms want written permission before its ranks go into a published number; the checker would wait for a fresh test (S4-fresh in README.md).

**What was seen first:** everything in README.md (S4's scores, the checker's review). For this amendment only the rows' column names, and that the live team model's 85
inputs plus the consensus three are S4's inputs in the same order. `export_cons.py` has not run.

**What is built: S4 exactly as scored.** No setting is new and nothing is tuned.
- The model: S4 fit on 2018-2025 (the fit 2026 Weeks 1-15 were checked with), written to `scripts/proj/mix_model_team_cons.json` by `export_cons.py`, with a parity
  fixture for the page's tests. Refit each January with the other two.
- **Which model the page uses, by run** (the only choice this amendment makes; decided here, before any score of it):
  1. Team context made and this week's ranks in (the list is this week's and at least one player on a team still to play has a rank): **the new model.** A player with
     no rank in such a week gets the same model with his rank blank, as S4 was scored.
  2. Team context made, no rank at all (the list is still last week's, the feed is down, every ranked team has kicked off): **`mix_model_team.json`, today's number,
     unchanged.** Why: with no rank there is no new information, so the page shows what it shows today. S4 was scored with the new model in those weeks too; on games
     with no rank it was level with today's number (+0.011 [-0.045, +0.057], the checker's split), so nothing is given up.
  3. Team context not made (an error, no Sleeper feed): `mix_model.json`, as today; it takes the ranks when there are any (its form was fit with them: stack_lab, N177).
  A model fit without the ranks is never handed them.
- **Not built: any rule for the day of the week.** The ranks S4 was scored on are Friday scrapes. The page builds Monday, Thursday, Friday, Saturday and Sunday; on
  Thursday it will use ranks a day or more older than any that were tested. That is untested (S4-early needs lists saved from now on) and the write-up says so.
  [Corrected after the checker's second review, Dec 28: the page also builds on Tuesday (three times) and Wednesday (stats-refresh.yml). And it is no longer untested: the
  checker rebuilt each morning's ranks from DynastyProcess's file history (`weekday/`, report only). Still no day-of-week rule.]

**Checks, all in `export_cons.py export`. Any FAIL stops the build; nothing is committed to the branch.** Bar: 0.000001 points (`TOL`).
- A. Rank to points: the page's curve against the lab's on every ranked row of 2026 Weeks 1-15; no rank gives no points.
- B. The correction: the page's module against scikit-learn's fitted objects on every 2026 row.
- C. Base plus correction against the S4 that `cons.py` scores for 2026 (its fit made again by `cons.season`).
- D. End to end: `mix.shown()` fed a week at a time what the builder feeds it (Sleeper's lines, our number, the inputs, the ranks) against the same S4.
- E. Ranks blanked: the module still matches, **and** blanking moves a ranked player's correction by more than 0.05 (the ranks are really read; a check that moves nothing fails).
- F. Roster inputs blanked (the builder's no-roster-file path): the module still matches, and blanking moves a correction by more than 0.01.
- G. The fallback: `mix.shown()` with no ranks and the team model already on main equals today's number as the lab makes it.
- **As built (1 look on 2022-2025, which S4 has already used; report only, with one stop):** the number rule 1 and rule 2 give together, against today's number and
  against S4 as scored, with the season-weeks that have no rank listed. S4 against today's number is printed beside it and must repeat `out/cons.txt`. **Stop** if as
  built is worse than today's number on 2022-2025 (point difference above 0) or 2026 Weeks 1-15 veto it (squared error higher and pairs lower).
- **The rates the page states** (start / sit pairs over 2022-2026, 2026 through Week 15): today's number against Sleeper must come out near the 57.5% and 56.4% the
  page prints now (dec24_day/out/wk_page.txt; the small drift in README's point 3 allows a last-digit difference, which would be said); then as built against Sleeper,
  the figures the page's note and About would print.

**First run (Dec 28, `export_cons.py export`, commit 4c20ca6): stopped at G, as the plan says it must.** A to F held (largest gap 0.000000005 points). G read 0.66 points.
No as-built score, old-against-new line or rate had been printed; the model file was written, the fixture was not. **What G compared was my mistake:** the file on main was
fit on Dec 24's rows, and the lab's "today's number" is the same form fit again on today's rows, which have drifted in our own model's column (README.md, point 3). Looked
at after the stop (4,672 player-games of 2026 Weeks 1-15 with a number of ours): the two fits' ridge halves agree to 0.014 points; the tree halves differ by 0.12 on average
(small input changes move a tree's cut points), the correction by 0.06 on average and 0.66 at most; squared error, file minus refit, +0.014 [95% -0.023, +0.052]. So they are
two fits of one form, level on the games, and neither is wrong. **G is replaced, before the second run, with what it should have said:** `mix.shown()` with no ranks and
main's file equals the blend plus that file's own correction; and the gap between main's file and today's refit is printed beside it. **Added for the second run, a description
on a used window:** old against new on 2026 Weeks 1-15 through the page's own code (rule 9), old being main's file with no ranks, what the page showed.

**Second run (commit c197ac3): every check holds; out/export_cons.txt.** One thing in it sends me back: the rates. Counted with `wk_lib.ss()`, today's number against
Sleeper came out 57.39% against 56.30% on 2022-2026, where the page says 57.5% and 56.4%. The page's figures were counted by another function (`dec24_day/wk_page.py`'s
`pairs()`: the tier set on the average of the two numbers, all pairs inside it). So the as-built rates from `ss()` (57.29% against 55.93%) are not the ones to print on the
page. **`page_rates.py`, filed here before it runs:** the same walk-forward fits, counted by the page's own function, lifted from that script. Today's number against Sleeper
must come out at 57.5% and 56.4% to one decimal, or the difference is said; the as-built figures from it are what the page, METHODS and the README print. It fits nothing new and
decides nothing.

**`page_rates.py`, first run (commit 940df9e; out/page_rates.txt as first written):** the page's own count gives today's number 57.39% against Sleeper's 56.30% on 2022-2026,
the same as `ss()` did. So the two counts agree, and the 0.1 below the page's 57.5% and 56.4% is the drift in today's rows (README.md, point 3), not the function: I had the
cause wrong. As built against Sleeper: 57.29% against 55.93%, +1.37 [95% +0.71, +1.99], 5 of 5 seasons; against today's number on the same pairs 57.35% against 56.93%,
+0.42 [+0.08, +0.75], 5 of 5. **Added before a second run, because the About page states them:** as built against the fixed shares (squared error by season, pairs) and against
today's number (squared error, pooled). Same fits; nothing is chosen from it.

**On the branch, not here:** `build_proj.py` (the switch, the model choice, team context no longer switched off by the consensus), `mix.py`, tests (the fixture's parity,
the model choice with ranks / without / without team context, a failed feed), the page's wording and credit line, NUMBERS (a new row; N177 and N220 updated), METHODS,
NOTES with its Audit status (the Projections page needs a Gemini confirmation pass: rule 7).

**Where I'd look hardest:** (1) rule 2 is a form S4 was not scored as; the as-built line is there to show it costs nothing, on seasons S4 has already used. (2) The page's
ranges (P20 / P80) sit around the shown number and their widths were fit around today's number; they are not re-checked here. (3) Parity is against rows the lab builds,
not against a live run with ranks in: this week's list isn't out on a Monday, so the first live build with ranks can only be watched. [Corrected, Dec 28: wrong about
Monday. The list stays this week's through Monday night; a build on pinned inputs that Monday used ranks for 25 of 25 players. It turns over to the new week by Tuesday
morning in 4 of 15 weeks of 2026 and by Wednesday in 13.] (4) The curve is fit again here
from this lab's join of the archive; the one in the two models on main came from stack_lab's join on Dec 22. The gap between them is printed. (5) Thursday's older ranks, above.

## Hand-set for the lab (a NUMBERS row only if something is built)

Weeks 1-4 for the early flag; weight 2 for pool rows; the pool sizes (FantasyPros'); half the QB rows as the penalty (Dec 25's form A); 2016 as the first scored K / D/ST
season (5 training seasons from 2011); the 8-game pull (the live pace's, P13).

## Before this was filed (no candidate was fit or scored)

- **Step 0, players:** our own model, walk-forward: 4.7007 average miss on 25,131 rows through 2026 Week 14 (4.7005 on file). The live form on the 42,514 rows: RMSE 6.2993
  on 2018-2021 and 5.8351 on 2022-2025 here, 6.3006 and 5.8354 on file (Dec 25); Sleeper matches; the fixed blend differs in the last digit (6.3222 and 5.8604 against 6.3221 and 5.8603). [Corrected after the checker's
  review: this said the blend matched and blamed the team-context inputs. The drift is in our own model; README.md, "Where I'd look hardest", 3.] Every candidate is set against the live form as built here, on the same rows.
- **Step 0, K and D/ST:** kdst_v2's three printouts rerun: kickers match exactly, D/ST to the last digit. `kd.py check`: the fit from 2000 equals `forms.walk` on 4,637
  team-weeks (largest gap 0); the field-goal pace is made the way the table's pace is (checked against the table's own column); a row with a missing input is left out.
- `sk.py check` printed the live form's rows and counts only: 41.5% of rows are in the pool, 23.4% in Weeks 1-4.

## Where I'd look hardest for my own error

1. **2022-2025 has confirmed about ten weekly looks already, and 2018-2021 chose the live form's inputs.** A pass here is weak evidence on its own; that is why it only earns
   a January slot. Nothing in this lab can be called a fresh check except S3's QB rows, and those are few (448).
2. **S3 was chosen after seeing form A's result by position.** The 2026 rows are the only fair test of it, and 2026 Weeks 1-15 were used as a veto for other forms.
3. **S2's pool is ranked among players who took the field,** not Sleeper's whole feed. The weights touch training rows only, so nothing leaks, but the live build would rank
   the feed.
4. **K1 and D1 with 5 to 14 training seasons** will be noisier than fits on 16 to 25. "No worse" with a wide range is not "the same".
5. **The live form's own numbers moved a little from the Dec 25 printout** (above; first written as "with today's downloads": the move is in our own model, and why is a
   guess). If a candidate's gain is of that size, it is nothing.
6. **Cutting 2026 Weeks 16-18:** done on the raw files (weekly stats, snaps, injuries, rosters, expected points, play-by-play, team stats, and the scores in games.csv)
   before any table was built. Both scripts stop if a 2026 week past 15 is in their rows.

## How to rerun

    export REPO=<an export of main> RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab SL=~/sl GIT_DIR=<this repo>/.git
    # stack_lab/README.md on main: fetch.py, dump_frame.py, run_base.py, xframe.py, join.py, build_stack.py, ecr.py; kdst_v2: fetch.py, rows.py, panel.py, ratings.py, base.py, forms.py dev
    # weekly rosters into RAW_DIR as ros_<year>.csv (2013 on); then ../dec24_day/wk_module.py build  (writes tc_rows.pkl)
    python3 kd.py check; python3 sk.py check        # parity only
    python3 kd.py score; python3 sk.py score        # out/kd.txt, out/sk.txt

## Amendment 3 (Dec 28 2026, filed before `ranges_cons.py` is run): the ranges around the build's number, report only

**Why.** The floor / median / ceiling on the Projections page sit around the shown number. They were checked around the Dec 22 and Dec 24 numbers and never around
the consensus build's; NUMBERS N237 lists that as a limit. The owner asked on Dec 28 for the worth-the-time items now, and the ranges re-check is one (JANUARY_PROCESS
section 14). This is the part of it that bears on his `push` decision.

**What is run.** `ranges_cons.py`: stack_lab/ranges_check.py's method with two centres on the same rows, the number shown today and the number as built. The range
models are the live build's (ranges.py on `consensus-team`), fit on 2021 to S-1. Window: 2022-2025 and 2026 Weeks 1-15, both used; Weeks 16-18 are not read.
Printed: the share of games below the floor and above the ceiling (target 20% each), pinball loss and width, by position, for players with a stat line (the range
lab's rows), for everyone with a number of ours, and for ranked players with a stat line.

**The bar** is the range lab's: each tail between 17% and 23%. **Nothing is chosen and nothing on the site changes either way.** What follows from the answer:
an end that was inside the bar around today's number and is outside it around the build's is a named limit in the owner's report and goes to January's ranges item;
if none moves out, limit (3) in N237 becomes "re-checked, held". The script stops if its two centres don't reproduce export_cons.txt's scores (-0.1443, -0.1765).

**Where I'd look hardest:** the rows are the lab's stack rows joined to the scored rows, not the builder's own frame; ranges_check.py made the same join on Dec 22.
A tail can leave the bar by a few tenths from noise alone: the printout gives both centres side by side so the move can be read, not just the side of the line.

