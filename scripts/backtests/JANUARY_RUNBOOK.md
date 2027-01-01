# January runbook (after Week 18 is final and data/ has refreshed)

> **The order is in JANUARY_PLAN.md (draft, Dec 30 2026).** This file keeps the commands. A practice run on Dec 30 went through it on made-up end-of-season files; what it found is written into the steps below.
> **OUT is a file name, not a folder,** in steps 8, 10, 12, 13 and 15: with a folder each of them crashes at the very end. RAW also needs `draft_picks.csv` (step 16 and `open_2024.py`).

> **Commands only (Dec 21).** JANUARY_PROCESS.md (swarm/dec-updates) decides what runs, in what order and what counts as a pass; where the
> two differ, it wins. Step 6 below was stopped there.
> **Dec 30 2026, the owner:** "Drop January work on the old models. Everything will be switched over to 2.0". Any step here that refits, relabels or tests the old prospect or rookie models is struck; JANUARY_PLAN.md has the list. The one chain is: label switch, challengers, refit, Year 2–3 challenger M, Hold test.

Staged Dec 18 2026. Every script below refuses to score, or reports "waiting", until the 2026 regular season is
final. Run on `swarm/dec-updates`; nothing here writes the site unless a step says `--write` (owner's go first).
RAW = a folder with nflverse `stats_<year>.csv` (weekly player stats, 1999-2026), `players.csv`, `games.csv`,
`db_playerids.csv` (build_proj.py's cache plus the 1999-2011 files). Rules for each step are in the file named.

| Order | Item | Command | Rule / decision |
|---|---|---|---|
| 1 | Data check | `python3 -I tests/proj/check_asof_leakage.py RAW` and the unit suites (`tests/proj`, `tests/age`) | must pass first. Mended Dec 30: it stopped every time once the season was over |
| 2 | Weekly graders (Jan 10) | `bash scripts/backtests/jan_grade/run_jan10.sh RAW` | PropLine Phase 3 only. The script also prints the WR rain grade: skip it, N133 is out of use since Dec 23 (N205 is the live weather) |
| ~~3~~ | ~~P1 / R4 / R2 + combined~~ | — | **Closed** Dec 28: the owner dropped them ("drop them"). R2 was tested once more first (r2_last2 on `swarm/dec-updates`): it adds almost nothing on top of `last_snap` |
| 3b | J67 `last_snap`, before the mix refit | `python3 scripts/backtests/j67_jan/j67.py selftest`, then `ours`, then `score` (environment and rebuild steps in its PLAN.md) | j67_jan/PLAN.md: four rules, one run; it stops by itself if 2026 isn't whole |
| ~~4~~ | ~~TE range tail~~ | — | **Out** (Dec 30): the script reads 2022-2025 only, and J86 (`range_fix2`) asks the same of every end at every position with 2026 in |
| 5 | J7 betting-line step | step 20 below. (`jan_prework/j7_betting_line.py` still prints a verdict by the stopped "4 of 5 weeks" rule: don't use it) | j7_lines_step/PLAN.md |
| ~~6~~ | ~~J13 RB starter odds~~ | — | **Stopped** (Fable, Dec 20: one more season can't decide it; JANUARY_PROCESS.md "Stopped") |
| 7 | J1 sell table | `python3 -I scripts/age/build_sell_table.py RAW --parity`, then without `--parity` (2011-2025: the 2011 floor, Dec 28; was 2000-2025) | parity must pass; `--write` on the owner's go; R60 first if the layout changes |
| 8 | J2 / J4 | `python3 -I scripts/backtests/jan_age/jan_age_lab.py RAW OUT` | jan_age/PLAN.md (after J1 if J1 changes the TE layout) |
| 9 | J11 QB next-year | `python3 -I scripts/age/next_year_qb.py RAW --check` | jan_age/PLAN.md tiebreak; then `--write` (the page's QB branch is staged: the line appears once nextYear.QB exists; ppg.json gets q6 / pv6 at the first refresh after the merge) |
| 10 | J3 missed-season | `python3 -I scripts/backtests/jan_age/j3_missed_season.py RAW` (writes `jan_age/out/j3.txt`, once) | NOTES J3 (bins under 20: "can't tell") |
| ~~11~~ | ~~J17 / R33 Role Forecast~~ | — | **Dropped** (JANUARY_PROCESS.md §7, Dec 22): Role Forecast v3 (N181) replaced both on the current season and is refit with 2026 in. `JAN.j17` stays false |
| 12 | J5 injury rules | `python3 -I scripts/backtests/jan_prework/j5_injury_cuts.py . OUT --stats RAW/stats_2026.csv --ids RAW/db_playerids.csv` | report only |
| 13 | J14 signal-log audit (Jan 11) | `python3 -I scripts/backtests/j14_signals/audit.py . OUT --stats RAW/stats_2026.csv --ids RAW/db_playerids.csv` | NOTES J14; 50% fallback beside the 35% grade |
| 14 | QB start / sit words | `jan_prework/startsit_words.py`, to be given 2026 first | **I'd drop it; the owner's call, since it was filed** (Dec 30): the script reads 2022-2025 only, and three weeks can't tell 11.2 from 9.6 (better in 16 of 29 blocks of three weeks already seen: `startsit_shown/blocks.py`). 11.2 stays either way; ask again after a whole season |
| 15 | J10 Strong role split, fresh check | `python3 -I scripts/backtests/j10_strong_role/j10.py . OUT --season 2026` | j10_strong_role/PLAN.md: the split holds if 2026's halves keep their order; then set `JAN.j10` true (staged) |
| 16 | B2S migration (WR / RB / TE) | `python3 -I scripts/backtests/b2s_migration/b2s_dataset.py . RAW --picks RAW/draft_picks.csv --out OUT.csv --lcs 2026`, then the per-mark run (script written from PLAN_permark.md before the run) | b2s_migration/PLAN_permark.md (the single-curve forms in PLAN.md failed the Dec 18 preview); TE's tier rung: 12+ if 2011-2024 hold 15+ TEs there, else today's TE tiers (owner, Dec 18) |

Added Dec 23 (J33, J34 part A, J39 with J30; each folder's PLAN.md is the rule) and Dec 24 (J64). RAW here is build_proj.py's folder; every path but the script's is outside the repo:

| Order | Item | Command | Rule / decision |
|---|---|---|---|
| 17 | J39 + J30 neutral sites, old team codes | `python3 -I scripts/backtests/j39_neutral/lab.py --prep RAW`, `--check RAW`, then `--score RAW OUT` | bug fixes: ship unless error is worse with its range above 0; before the refit, which then trains on the right rows |
| 18 | J34 A lines by build day | `python3 -I scripts/backtests/j34_line_days/lines_asof.py NFLDATA RAW/games.csv LINES.csv`, then `lab.py --step0 FRAME`, `lab.py --score FRAME LINES.csv RAW/games.csv` | an audit; before J7 (step 5) is read. NFLDATA = a full clone of nflverse/nfldata; FRAME = stack_lab/dump_frame.py's pickle |
| 19 | J33 real rookie order | `python3 -I scripts/backtests/j33_rookie_order/fetch_drafts.py index.html DRAFTS.json`, `lab.py --step0 RAW`, `--counts DRAFTS.json RAW/db_playerids.csv`, `--build RAW DRAFTS.json RAW/db_playerids.csv OUT` | a correction: the owner reads the changes and decides. RAW = build_pick_odds.py's folder, games.csv in it; run the pick-odds workflow first, so step 0 compares the same seasons |
| 20 | J7 betting-line step | the stack_lab files first (its README, from `fetch.py` through `ecr.py`, then `dev2.py` and `nocons.py`), then `python3 -I scripts/backtests/j7_lines_step/lab.py --step0 LAB RAW .` and `--score LAB RAW . LINES.csv` | must pass on closing **and** Tuesday's lines, against the learned mix; 2026 and the live record can veto. After 17 and 18. LAB and RAW are stack_lab's two folders, LINES.csv is step 18's |
| 21 | J64 far from Sleeper's number (its first step needs `wk_page.pkl`, which isn't on the Mac any more; recommended closed) | dec24_day's files first (its README on `swarm/dec-updates`, through `wk_page.py`), then `python3 -I scripts/backtests/j64_gap/check.py --step0 LAB` and `--run LAB RAW` | j64_gap/PLAN.md: a check, not a look. "NOTHING LEFT" closes it; "FIRES" goes to the owner before anything is built. After 20, on the number the page shows by then |
| 22 | J65 the draft list on the 2024 class | `python3 -I scripts/backtests/draft_list/lab.py --jan RAW [DRAFTS.json]` (branch `draft-list`; needs statsmodels and gcc) | draft_list/PLAN.md: one look, lists locked Dec 24; superflex and one QB judged apart, and the page's sentence for each result is written there. DRAFTS.json = step 19's file, for the reported replay. The run writes draft_list/out/jan.json; then `lab.py --build RAW data/draft-list.json` carries the outcome to the page (its sentence, and off for a kind of league under its floor). Nothing in draft-board.html is edited for it. **Before this step:** the weight's replay check and switch (PLAN "Decided"), if not done yet |

With step 16 (B2S migration, January; owner / Gemini Dec 18: not during the freeze): rebuild
data/predraft_dataset.csv with build.py. It picks up the Dec 11 college-name fix (college_seasons for 5 drafted WRs:
Will Fuller, Marquise Brown, Olabisi Johnson, D'Wayne Eskridge, Josh Palmer), ESPN revisions to 71 final_yard_share
values, and new draft ages for 121 undrafted rows (a 1974 birth-date stand-in). Diff the WR / RB / TE held-out odds
before and after and log the movers. Then the R64 check: RB 15+ calibration by era.

After step 16 (February, with R28): rerun the two prospect challengers in feb_prospect_challengers/PLAN.md (RB / TE
college competition level; WR college seasons vs draft age) on the B2S per-mark target, same pass rule. Their Dec
shadow runs are previews only. The agreement flag waits for a second model's grades.

After the B2S migration: the rookie trackers' future (NOTES "Rookie trackers after January": move the data to JSON and
retire the pages, Gemini's recommendation; owner decides), then RT-A1, A2, A4, A6, A8, each checked before fixing.

Each result goes into NUMBERS / NOTES with its window and counts (CLAUDE.md rules 2, 5, 6), and every page change
goes through Gemini's audit and confirmation pass (rule 7) before it's called done.

## Folded into the January merge (not runs)

- **One engine for both sites (Dec 24; Gemini confirmed, the owner skipped Fable's read of this one):** the plan is in the redraft repo, `docs/one-engine-plan.md`. This merge comes first in it. On Dec 24 this branch's copies of the builders,
  workflows and index.html were older than main's (17 files in scripts/proj and 16 workflows differ), so keep main's and carry over only what's staged here, one item at a time: list what that is before merging (the plan's first check). The projection mix and weather refits come after
  the plan's Step 2; Schedule Edge, Role Forecast and kicker / D/ST refits after its Step 3.
- Staged page changes (Dec 18): index.html `JAN = { j10, j17 }` (both false) and the QB branch of nextYearInfo (needs
  nextYear.QB). `?jan=1` previews J10 and J17 in one tab. tests/site/check_jan_staged.mjs: zero change while off (usage
  numbers for 465 players and the Stats / Scout text equal the page before; 4 of 4 screenshots pixel-identical, Dec 18),
  the J17 curve, J11's odds and its no-line cases, J10's newcomer / jump split. Each switch goes on with Gemini's pass.
  **J17's doesn't go on** (dropped, step 11): take its switch and `RF_WR_Q` out at the merge.
- Parked for after the January merge (owner, Dec 18): R12's 8 games / +0.8 or a home edge read from the season's own
  lines (new plan; then the D/ST / K downstream check); the "Why so high / why so low?" bullets in the Projections and
  Schedule Edge drawers (display only, from the inputs each projection already has).
- Weather job at the merge (Dec 18; owner: switch it to write to main): weather-shadow.yml now has a schedule (forecast wind for the kicker wind term, k_dome_wind/
  PLAN.md "Forecast step"); schedules fire only from main, so it starts with the merge. It still checks out and writes to
  `swarm/dec-updates`: decide at the merge whether it writes to main's data/weatherlog instead (then change `ref:` and the push).
- J5 schema (owner, Dec 18): the Tuesday prediction log's tag rows also log each player's raw redraft value (rdv) and
  his position's median (RDV_MED), so the 25% "out for the season" cut can be tested at other levels next season.
  Done on the branch (460d87f: strategyTagMap carries RDV_MED; page_log.mjs appends `rdv`, `rdv_med`); it logs once merged.
- League C and any league without a DEF slot: D/ST shows on Schedule Edge only after the merge (swarm Pass 2, Dec 17:
  standard DEF keys, labeled); on `main` today the pill is hidden there.

## Not runnable from this workspace (need GitHub Actions or a rebuilt input)

- J16 P6-P7 (Win Now weight, spread stand-in): the real head-to-head games come from Sleeper, which only Actions
  reaches; plan and runner after the merge (workflows dispatch from `main`). P4-P5 held for the B2S switch (owner).
- J19 R42 tag cuts (parked for January, owner Dec 18): Step 0 must reproduce strategy_tags/cuts_out.txt to the digit, and its inputs (the FantasyPros
  rest-of-season archive and the KTC curve on the day of the original run) need rebuilding from the DynastyProcess
  history and ktc.json's git history first.
