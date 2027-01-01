# Weekly projections against the top analysts' methods: results (Dec 28 2026)

PLAN.md (with Amendment 1) and the code were filed before each run; `out/` holds the only runs. RESEARCH.md has what the analysts say and where it came from.
Nothing is pushed. Parts S and K changed nothing live. **After these results the owner said "turn the consensus on with team context kept on": that build is the
section "The build" below, on branch `consensus-team` (off `main`, commit 4cbf3d3), waiting for his `push`.** Data downloaded Dec 28 2026; 2026 is read through Week 15 only (Weeks 16-18 are cut from the lab's copies).

## The short answer

- **The research mostly confirms what is already built.** Of 20 ideas drawn from the most accurate FantasyPros rankers and the streaming site, 14 were already tested here or are
  live (at least five of them partly on seasons before 2011, two partly on runs nobody filed first), 2 are waiting (active odds in 2027, props once a season is logged), 3 were
  tested here for the first time and 1 was not run. The leaders publish very little; the strongest public finding is that an average of sources beats a single source.
- **Four new tests of single ideas: none passes** (time of season, the contest's startable pool, a lighter QB penalty, field goals alone in the kicker's pace).
- **One thing does pass: the experts' consensus and team context together.** It is the owner's call (the consensus has been "for comparison only" since Dec 18), **and the record says it also needs the publisher's written permission**
  (NUMBERS N177 on main).
- **The kicker weights fit from 2011 are no worse than those fit from 2000** (no worse by more than about 0.14 pairs). January can refit the weights under the floor.
  That says nothing for the form itself, whose inputs were picked on seasons through 2017. **The live D/ST formula never needed an exception:** its weights were fit on
  2016-2025.

## Results

Squared error, lower is better. Point differences on the full sample; ranges by bootstrap (3,000 draws; players: the wider of player and season-week clusters; K and D/ST:
week clusters).

**Players. Rows: player-games Sleeper projected and who were on the field. Against today's live number as built here.**

| Test | Window, rows | Squared error against live | Start / sit pairs | Verdict |
|---|---|---|---|---|
| S1. Week of the season in the correction | 2018-2025, 42,514 | +0.0037 [97.5% -0.0029, +0.0104], better in 3 of 8 seasons | 57.12% vs 57.17% | No |
| S2. FantasyPros-pool rows counted twice | 2018-2025, 42,514 | +0.0174 [97.5% -0.0024, +0.0364], 2 of 8 | 57.01% vs 57.10% | No |
| S3. QBs only, lighter penalty | 2026 Weeks 1-15, 448 QB games | -0.052 [95% -0.137, +0.028] | 48.15% vs 48.15% | Not a lead: dropped |
| **S4. Consensus + team context** | 2022-2025, 23,144 (77% ranked) | **-0.137 [95% -0.217, -0.057], 4 of 4** | **57.07% vs 56.67%** | **Passes** |
| S4 on 2026 Weeks 1-15 (a used veto) | 4,988 (90% ranked) | -0.177 [95% -0.341, -0.019] | 58.39% vs 57.84% | Not vetoed |

S4 by position, 2022-2025: QB -0.226 [-0.592, +0.168]; RB +0.058 [-0.082, +0.194]; **WR -0.263 [-0.401, -0.131]**; TE -0.081 [-0.175, +0.013]. WR is the only position whose range is
clear of 0 on 2022-2025; in 2026 no position's is. No gain shows at RB on 2022-2025 (+0.058, range crosses 0); 2026 leans the other way (-0.138, range crosses 0).
**Ranked and unranked (the checker's split):** on the 17,924 ranked games the gain is -0.183 [-0.282, -0.079]; on the 5,220 unranked games +0.011 [-0.045, +0.057]. The
archive has no ranks for Weeks 1 and 18 of 2022-2025 or Weeks 2-3 of 2024, and Thursday games are almost never ranked, so S4 says nothing about those.

**Two things about the consensus switch as it is coded today (`CONSENSUS_ON`), which turns team context off:**
- Flipping it would gain nothing: +0.042 [95% -0.046, +0.129] against today's number, and **running backs get worse, +0.323 [+0.148, +0.503]**.
- S4 beats it by -0.178 [-0.225, -0.134], 4 of 4. So the consensus is only worth having with team context kept on, which needs a build change.

**Placebo, after the verdict:** the ranks handed to other ranked players of the same position and week: +0.244 [+0.160, +0.325], worse in 4 of 4. The gain needs the real ranks.

**Today's number against the consensus by itself** (report only; the 17,924 ranked player-games of 2022-2025; ranks turned into points by position): start / sit pairs
58.71% against 57.38%; squared error -1.22 [-1.53, -0.93], lower at every position. Sleeper alone orders pairs about as the consensus does (57.58% vs 57.65%).
So on these rows the page's number orders startable players better than the experts' consensus does alone, and adding the consensus to it still helps. **A limit on that
comparison:** the two are not read at the same hour. The ranks are Friday scrapes; Sleeper's saved number carries an update stamp after the game in the rows the checker
read, and nobody has shown whether the number itself moved late.

**Kickers and D/ST. Team-weeks, Weeks 3+, standard scoring; fit from 2011, scored 2016-2025 (10 seasons), each season by a fit on the seasons before it.**

| Test | Rows | Pairs right | Squared error | Verdict |
|---|---|---|---|---|
| K1. Live kicker form fit from 2011, against the fit from 2000 | 4,637 | 56.44% vs 56.31%, +0.12 [97.5% -0.14, +0.37], 7 of 10 | -0.012 [-0.054, +0.027] | No worse |
| K2f. Field goals alone in the pace, against K1 | 4,637 | 56.50% vs 56.44%, +0.06 [97.5% -0.17, +0.27], 6 of 10 | -0.001 [-0.026, +0.025] | No pass |
| D1. Live D/ST inputs refit from 2011, against the same from 2000 | 4,640 | 60.33% vs 60.28%, +0.06 [95% +0.00, +0.11], 6 of 10 | +0.015 [-0.023, +0.052] | No worse |

2026 Weeks 3-15 (384 team-weeks, a used veto): none vetoed. Fit through 2025, the kicker's own-pace weight is 0.292 from 2011 against 0.191 from 2000 (the live value);
the other weights barely move. The fit from 2000 printed here gives the live weights to the last digit (NUMBERS N187 on main).

Beside these, not tests: on 2016-2025 the live kicker form is level with the formula before it (-0.08 pairs [-0.57, +0.42]), as it was on file for 2018-2025; its pass
rested on 2004-2025. The live D/ST formula still orders teams a little better than its own inputs refit (60.45% vs 60.28%); its weights were fit on
2016-2025 (kdst_v2/PLAN.md), so it had seen these seasons and that comparison favours it. On the same seasons K1 against the formula before K2 is +0.04 pairs
[-0.38, +0.48], squared error +0.019: under the floor there is no evidence yet that the K2 form beats the one before it (the older formula was fit on these seasons, so it
has an edge here too).

## By position

- **QB:** the consensus helps most in size but not clearly (-0.226, range crosses 0). A lighter penalty for QBs keeps its sign on unseen games (-0.052 on 448) and is too
  small to call; dropped by the rule filed.
- **RB:** nothing new helps. No gain from the experts shows at RB on 2022-2025, and dropping team context for them (today's switch) hurts.
- **WR:** the only position whose gain from the consensus is clear of 0 on 2022-2025 (-0.263).
- **TE:** small and not clear (-0.081).
- **K:** weekly rank correlation 0.18 here. The streaming site reports 0.15 for most sources, about 0.20 for the best, and 0.30 as his own target, so this is near the best
  public level and short of his target. A rough comparison: his measure ranks points over the season and normalizes them; ours is a weekly rank correlation. Field-goal volume adds nothing to the points pace.
- **D/ST:** weekly rank correlation 0.28; his target is 0.35 to 0.40 with inputs already tested here (opponent traits, parts). Nothing I would try first; several of those were screened partly on seasons before 2011
  (the D/ST parts test covered 2002-2025, 9 of its 24 seasons before 2011; Lab F started in 2002; the kicker's bend at high totals ran on 2004-2017 only, 7 of 14, "directional only",
  its holdout never opened).

## The build (Amendment 2; `export_cons.py`, `page_rates.py`; out/export_cons.txt, out/page_rates.txt)

**What was built.** S4 exactly as scored, fit on 2018-2025: `scripts/proj/mix_model_team_cons.json` on branch `consensus-team`. Nothing was tuned. The builder now picks
a model by run (`mix.pick_model`): this week's ranks in, the new model; no rank at all, the Dec 24 model and the number as it was; no team context, the Dec 22 model.
A model fit without the ranks is never handed them.

**Parity, all seven checks (bar 0.000001 points; 4,988 player-games of 2026 Weeks 1-15, 90% ranked).** The page's own code against the scikit-learn fit: the curve
0.000000000000007; the correction, base plus correction, and `mix.shown()` fed a week at a time as the builder feeds it, all 0.000000005. With the ranks blanked the
module still matches and a ranked player's correction moves by up to 1.10 (so the ranks are read); with the roster inputs blanked, up to 0.95. The fallback path
equals the blend plus the Dec 24 file's own correction exactly. **The first run stopped at the seventh check, as the plan says it must:** I had written it to compare
the file on main with a refit on today's rows. Those are two fits of one form (0.06 points apart on average, 0.66 at most; squared error +0.014 [95% -0.023, +0.052]
between them), so the check was wrong, not the build. It was restated before the second run (PLAN.md).

**As built** (the new model in a week with ranks, the Dec 24 model in a week with none; one look on seasons S4 had used; point differences, ranges by bootstrap):

| Against today's number | Squared error | Seasons lower | Pairs right |
|---|---|---|---|
| As built, 2022-2025 (23,144 player-games) | **-0.144 [95% -0.222, -0.065]** | 4 of 4 | 57.13% vs 56.74% |
| S4 as scored, the same games (repeats out/cons.txt) | -0.137 [-0.212, -0.056] | 4 of 4 | 57.07% vs 56.67% |
| As built against S4 as scored | -0.008 [-0.018, +0.001] | 3 of 4 | 57.12% vs 57.13% |
| As built, 2026 Weeks 1-15 (4,988; a used veto) | -0.177 [-0.341, -0.020] | 1 of 1 | 58.39% vs 57.84% |

Ten season-weeks of 2022-2025 have no rank at all (Weeks 1 and 18 of each season, Weeks 2-3 of 2024; 3,354 player-games); every week of 2026 has ranks. So falling back
to the Dec 24 model there costs nothing. By position, as built, 2022-2025: WR -0.270 [-0.405, -0.146], TE -0.099 [-0.194, -0.007], QB -0.228 [-0.588, +0.155],
RB +0.055 [-0.078, +0.191]. The ranges in the second row differ in the third decimal from out/cons.txt's: the bootstrap is not seeded the same across scripts.

**Old against new** (rule 9). On 2026 Weeks 1-15 through the page's own code, old being the Dec 24 file with no ranks: a number moves 0.34 points on average (0.37 with
a rank, 0.10 without), 200 of 4,988 by a point or more (4.0%), 12 by two or more, 3.3 at most; QB +0.22 and WR +0.20 on average, TE -0.12, RB -0.02; squared error
-0.191 [-0.347, -0.034]. **A real build, Dec 28 15:17Z,** three ways on the same pinned downloads (copies of main's builder and the branch's, a generic client name;
Week 16, one game left, DET and NYG): the branch with the switch off writes main's file field for field; as built, only `m` differs, for the same 25 players, 0.40 points
on average, 1.69 at most, 2 by a point or more; 25 of 25 had a rank, scraped the same day; the run's log keeps each one's consensus points. Not in the plan; added to see
the builder itself run. **In that first set the ranges step failed in all three with the same error. That was my scratch copy, not the site:** the copies had no `data/stats`
folder, which the kicker and D/ST range constants read. With it in place (a second set, same pinned inputs) the ranges build in all three: the branch with the switch
off again equals main in every field, ranges included; as built, `m` and `r` differ, for the same 30 players, every range in order (P20 <= P50 <= P80), a middle moving
0.23 points on average and 1.70 at most. So the ranges follow the new number; whether their widths still fit it is the open point 3 below.

**The rates the page prints** (`page_rates.py`: the page's own count, `dec24_day/wk_page.py`'s, 2022-2026 with 2026 through Week 15, 28,132 player-games). As built 57.3%
against Sleeper's 55.9% (+1.37 points [+0.71, +1.99], 5 of 5 seasons); on the same pairs as the Dec 24 number 57.35% against 56.93% (+0.42 [+0.10, +0.76], 5 of 5).
The Dec 24 number against Sleeper reads 57.4% against 56.3% on today's rows where the page says 57.5% and 56.4%: the drift of point 3 below, not the counting function
(I first blamed the function; both counts give 57.39 and 56.30). So the headline rate goes from 57.5% to 57.3% while the lead on Sleeper goes from 1.1 to 1.4 points:
the pairs counted depend on the two numbers compared. The page says so.

**Tests on the branch.** `tests/proj/test_mix_cons.py` (14): the fixture's parity three ways, the model chosen in each kind of run, a broken feed and an unreadable
model file leaving the number as it was, the switch. Each was broken on purpose once to see its test fail (ranks handed to any model; the new model used with no ranks;
team context switched off again; the switch off; the 0.35 step dropped; ranks not cleared for a model fit without them, which first slipped through and got its own
test). `test_mix.py` 20, `test_team_context.py` 16, `check_mix.mjs` 62, `check_site.mjs` and `check_syntax.mjs` pass.

**What is not known.** (1) No fresh test: 2026 Weeks 16-18 and 2027 are the first. [Corrected after the checker's second review: this said the run log was enough to
grade it. It wasn't: the log kept the shown number and the consensus points, not the number the page would have shown without the ranks, so a fresh week could not be
set against the number this replaced. The build now logs it; "The checker's second review" below.] (2) [Corrected: this said Thursday's ranks were untested. The checker
tested each morning's ranks; "By day" below.] (3) The ranges and the weather step were fit around the number before; neither is re-checked. Friday's ranks may already
carry the forecast, so some weather may count twice. (4) A full-slate build with ranks has not been seen; the one real build had two teams.

## The checker's second review (Opus 5.6, Dec 28): "build right, with corrections", and what was done

The model and its fixture reproduce to the byte, every test passes, and the checker's own rebuild agrees (-0.139). It would not turn the build on as it stood. Each
point below was checked against the code or the data before anything was changed (CLAUDE.md rule 8); all of them held.

**By day (the checker's test; `weekday/`, report only, on the same used seasons; rerun by the builder with the same numbers).** Squared error against the number shown
before, with the ranks as they stood each morning (DynastyProcess's file history), our fits unchanged and Sleeper's numbers still the kickoff ones:

| Ranks as of | 2022-2025 (23,144) | 2026 Weeks 1-15 (4,988) |
|---|---|---|
| Wednesday | -0.065 [-0.147, +0.020] | -0.078 [-0.262, +0.149] |
| Thursday | -0.128 [-0.215, -0.046] | -0.110 [-0.283, +0.104] |
| Friday | -0.173 [-0.258, -0.093] | -0.180 [-0.340, -0.022] |
| Sunday | -0.207 [-0.292, -0.118] | -0.251 [-0.398, -0.109] |

The gain grows as the ranks get newer; Wednesday's is not clear of zero and RB leans worse that day (+0.118). No rule for the day of the week is supported, and none
was built. In 2026 the week's list was up by Tuesday morning in 4 of 15 weeks, Wednesday in 13, Thursday in 14.

**Fixed on `consensus-team` (the commit after 4cbf3d3).**
1. *Ranks that match nobody.* The build asked "are there ranks?" before matching them to the players Sleeper projects. One rank for a player with no Sleeper number
   picked the new model and ran it with nobody ranked. Ranks are matched first now.
2. *A damaged model file.* A file that still parsed but had lost a part passed the loader, failed in the build, and dropped the page to the fixed blend, not to the
   Dec 24 number. The loader checks every part the code reads.
3. *The log.* Each run keeps the number it would have shown with the ranks off (field 11, `shown_no_ranks_ppr`, same weather) and which fitted mix made it. In a real
   build on pinned inputs that field equals main's shown number for 25 of 25 players.
4. *Two page states.* With team context failed and no ranks in, the note printed 57.5%; the run's own rate is 57.3%. The tooltip for a player with no number of ours
   said "moved toward the expert consensus" whenever anyone was ranked; now only when his own number was moved.
5. *The short note* gives the lead over Sleeper (1.4 points, 1.1 without the rankings): 57.3% beside the old 57.5% read as a step back.
6. *Wording.* "No ranks on a Monday" was wrong: the list stays this week's through Monday night (my Monday build used ranks for 25 of 25). Builds also run Tuesday
   (three) and Wednesday. "On that one-game slate" in the first note about the ranges error was wrong too (corrected in 3f67566: the cause was the scratch copy).

**Tests after the fixes.** `test_mix_cons.py` 18 (ranks for nobody Sleeper projects; eleven ways to damage the model file, each falling to the model before; the
log's field 11 with the weather in it, and a blank when it can't be made), `test_mix.py` 20, `test_team_context.py` 16, `test_wx.py` 21, `check_mix.mjs` 67 (the note
with no team context and no ranks; the tooltip for a ranked and an unranked player), `check_proj_ranges.mjs` 85, `check_syntax.mjs`: all pass. Seven mutations, one
per fix, each failed a test. Real builds on the same pinned inputs: with the switch off the file equals main's in every field but the build time; as built it equals
the build from before the fixes in every field but the build time.

**Still true and not fixed.** The redraft site carries copies of these files and shows the Dec 24 number until it has them. The live scorecard counts the Dec 22,
Dec 24 and Dec 28 versions as one "New mix" (the log now says which made each run, so January can split them). If the ranges step ever fails, `carry_over` drops the
ranges of teams that have played (older than this change). A handful of ranks is not turned down: the checker found no floor is needed, and the build prints how many
players were ranked.

## For the owner to decide

1. **The consensus in the shown number.** With team context kept on it is worth -0.137 squared error and 0.4 points of start / sit pairs on 2022-2025, and it was not
   vetoed on 2026. It needs **two yeses on record: yours** (your Dec 18 ruling made the ranks comparison only) **and the publisher's.** NUMBERS N177 on main, read Dec 22, not legal
   advice: the publisher's site terms allow a personal copy and no republishing without written permission; its data API is for personal, non-commercial use, asks for
   credit and rules out competing products. Then a build that keeps team context on with it, and parity tests. **Do not flip today's switch as it is.**
   **The checker would wait** for a fresh test first (below), because 2022-2025 had already passed both of S4's parts.
   **Since then (Dec 28): you said to turn it on, and it is built on `consensus-team`, not pushed.** Your yes is on record. The publisher's is not. `data/ecrlog/` on main
   has kept these ranks in the public repo since Dec 18 as a shadow log, so they are not new to the repo; putting them into a published number is the step N177 is about.
   A middle road, if you want the checker's fresh test without waiting to decide: the same build with the number held back and only logged.
   - *S4-fresh (proposed, not filed):* S4 exactly as it is, fit on 2018-2025, on the ranked games of 2026 Weeks 16-18 and all of 2027. Pass: squared error lower with its
     95% range below 0, pairs not lower, no position clearly worse. Weeks 16-18 alone are too few to decide it.
   - *S4-early (proposed, not filed):* the same with the ranks and Sleeper's numbers as they stood at each midweek build, on 2027. [Corrected after the checker's
     second review: "the archive can't test this" was wrong for the ranks. The checker rebuilt each morning's ranks from the file's history ("By day" above), which
     answers most of it; what is left is Sleeper's midweek numbers, which only the run logs have. "The logs are enough" was wrong until the build logged the number
     without the ranks; it does now.]
2. **Kickers from 2011:** refit the weights in January; and decide whether a form whose inputs were picked on older seasons stands. **D/ST:** nothing to decide; D1 shows
   only that a D/ST refit could start at 2011. It gives no reason to replace the live formula (a refit already failed on 2018-2025, REGISTER Dec 25).

## Not tested, and limits

- **Props:** two weeks of logs. **ESPN as a third source:** January's J24, left alone so its unseen 2026 test stays unseen.
- **The consensus early in the week.** The ranks are Friday scrapes. Earlier in the week the experts' ranks are older; nothing here measures that.
- No test here is a fresh check. 2022-2025 has confirmed about ten weekly looks and both of S4's parents; 2026 Weeks 1-15 are a used veto. S4's fair test is 2026 Weeks
  16-18 and 2027.
- The leaders' own methods are mostly unpublished, so "what the best rankers do" is known only in outline.

## Where I'd look hardest for my own error

1. **S4 passing on 2022-2025 is the expected result,** since the consensus and team context each passed there. The 2026 veto agreeing (-0.177) is the better sign, and it is
   one partial season.
2. **Cutting 2026 Weeks 16-18** was done by hand on the raw files before any table was built; both scripts stop if a later week is in their rows. A file I didn't think of
   would be the hole. The Sleeper archive holds projections for those weeks, not results.
3. **The live form here differs a little from the Dec 25 printout** (RMSE 6.2993 and 5.8351 against 6.3006 and 5.8354; same rows). **The cause is our own model, not team
   context** (the checker compared today's tables with the averages stored in the shipped `mix_model_team.json`: 324 of 330 position-and-input pairs match, every
   team-context input among them; the six that moved are our own number and its gap to Sleeper at QB, RB and TE). A corrected row in its 2013-2017 training seasons would
   fit; that is a guess. In squared error the drift is about 0.016 on 2018-2021, 0.004 on 2022-2025 and 0.0085 over all eight. S1 is smaller than it, S2 about twice it,
   S4 about 8 times the larger figure. The fixed blend differs in the last digit too (6.3222 against 6.3221; 5.8604 against 5.8603); Sleeper matches.
   `wk_module.py build` saved its table and then stopped at its own closing comparison (a file from another part of that lab was missing); the checker's comparison covers it.
4. **S4's consensus points and its 0.35 weight** are stack_lab's as frozen, and the switch form here applies the correction only to players our model covers, as the live
   build does. stack_lab's own printout (-0.276 against the fixed blend) had no such gate, so the two aren't the same number.
5. **`cons.py` first stopped at the counts** (a name clash with `sk.py`'s mode); nothing was scored by that run. The placebo mode was added after the verdict.
6. **K1 and D1 are "no worse", not "the same":** 5 to 14 training seasons, ranges that take in 0.

## The ranges around the build's number (Amendment 3, Dec 28; out/ranges_cons.txt; report only)

**Question.** The floor, median and ceiling sit around the shown number. Do they still hold when that number is the consensus build's?
**Rows.** 26,637 player-games of 2022-2025 and 2026 Weeks 1-15 with a number of ours (of the 28,132 scored), 92% with a stat line; both windows used before. The
two centres differ on 23,577 rows, by 0.31 points on average. Range models are the live build's, fit on 2021 to the season before. Target: 20% of games under the
floor and 20% over the ceiling; the range lab's bar is 17-23% for each. Shares are plain counts on the full sample; no bootstrap was run.

**Players with a stat line (the range lab's rows), share under the floor / over the ceiling:**

| | 2022-2025, today | 2022-2025, as built | 2026 Weeks 1-15, today | 2026 Weeks 1-15, as built |
|---|---|---|---|---|
| QB | 16.8 / 23.1 | 17.6 / 21.8 | 17.9 / 22.8 | 17.9 / 22.5 |
| RB | 16.5 / 21.5 | 17.0 / 20.7 | 17.8 / 21.1 | 17.2 / 21.1 |
| WR | 22.4 / 23.2 | 22.7 / 22.2 | 25.0 / 24.7 | 25.3 / 24.1 |
| TE | 20.2 / 24.9 | 20.3 / 24.9 | 27.7 / 23.3 | 27.5 / 23.7 |
| All | 19.8 / 23.1 | 20.2 / 22.4 | 23.1 / 23.3 | 23.1 / 23.1 |

- **The ranges hold around the build's number about as well as around today's.** That is not a clean pass on the 17-23% bar: the ends that were outside it stay
  outside (below). On these rows no end left the bar. Four came into it on 2022-2025 (QB floor 16.8 to 17.6, QB ceiling 23.1 to 21.8, RB floor 16.5 to 17.0, WR
  ceiling 23.2 to 22.2); these are small moves, RB's lands right on the line, and they are not a gain to claim. Pinball loss is lower in 7 of 8 position-windows
  (all rows: -0.0060 on 2022-2025, -0.0073 on 2026); TE in 2026 is +0.0012. Widths are the same to 0.1.
- **One sub-row left the bar:** ranked RBs with a stat line in 2026 Weeks 1-15, floor 17.5% to 16.8% (944 games). Eight games left the "under" group and two joined it. The checker computed the range the builder had not: the move is -0.64 points, 95% [-1.51, +0.11] by week
  and [-1.29, 0.00] by player, and the level as built is 16.8% [15.1, 18.2], so 17% is well inside. "Inside what chance does" is fair for the side of the line; the
  move itself leans down. Named here as the plan requires; it goes to January's ranges item.
- **The old faults are still there and are not this build's:** the TE ceiling on 2022-2025 (24.9% over it, before and after); in 2026, WR 25.3 / 24.1 and TE
  27.5 / 23.7; counting everyone with a number of ours (players
  without a stat line too), TE 34% under the floor on 2022-2025 and 41% in 2026, WR 29% and 30%. Those are January's ranges item (J60 and the TE lower tail).

**Two ways this differs from the live build** (the checker, Dec 28): the live build multiplies the centre by the weather percent and rounds the ends to one decimal;
the lab does neither. Floors just above 0 are where rounding matters (REGISTER, J60).

**Where I'd look hardest:** the rows are the lab's stack rows joined to the scored rows (as ranges_check.py did on Dec 22), not the builder's own frame. The first
version called the RB sub-row "inside chance" from its size alone; the checker's range is above.

