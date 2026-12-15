# Hand-set numbers register

Every number someone chose that changes a projection, odds, value, flag, tier, sort or grade: priors, cutoffs, tier
lines, weights, thresholds, season windows and fit settings. Each row gives the value, where it lives, what it does,
where it came from, and its status. Owner (Dec 12 2026): "Everything should be documented. Otherwise we are guessing."
Rule: CLAUDE.md rule 6.

Status key:
- **Tested**: a backtest on file compared it with other values, or measured it from data.
- **Result on record**: the rule it belongs to was backtested, but this number itself wasn't compared with others.
- **Reason on record**: a written reason (a data fact, a definition, the owner's call), no test.
- **No source**: nothing in git history, the labs, NOTES or past chats says why. It goes on the rework list
  (R-numbers at the end), tested in the next model window. Model changes wait for January (house rule: none during
  the fantasy playoffs).

Not listed: Sleeper scoring rules (0.04 a passing yard, 6 a TD and so on), plumbing (timeouts, retries, rounding,
column positions), and coefficients a fit produced (their lab records them). A fit's season window and settings are
listed, because someone chose those.

## Progress

| Area | Files | Status |
|---|---|---|
| Priors everywhere | builders and index.html | Done Dec 12 (P1–P17) |
| Weekly projections, Streamers, scorecards, D/ST and K logs | scripts/proj/ (6 files) | Done Dec 12 (N1–N18) |
| Stats files (season windows) | scripts/build_stats.py, scripts/report/build_ranges.py | Done Dec 12 (N19–N20) |
| Year 2–3 odds | scripts/y2/ (3 files) | Done Dec 13 (N21–N34) |
| Weekly Report, finish ranges, starter odds | scripts/report/ (4 files) | Done Dec 13 (N35–N46) |
| Pre-draft models | scripts/predraft/ (8 files) | Done Dec 13 (N47–N58) |
| Rookie tabs, pick odds, signals, age, refreshes, trades | scripts/refresh/, scripts/*.py, scripts/*.mjs, scripts/age/, scripts/trades/ | Done Dec 13 (N61–N77) |
| Page model code | index.html, report.html, prospects.html, rookie trackers | Done Dec 13 (N59–N60, N78–N98) |

## Priors (P1–P17)

A prior is a hand-set number a model starts from, falls back on, or pulls a thin-sample estimate toward. Of the 17:
P1–P9 are hand-set and never tested; P10 was set from one league's fit; P11–P13 are backtested results whose weights
weren't compared; P14 was tuned; P15 is the owner's setting (excluded from audits until the owner opened it on Dec 13: Lab 62); P16–P17 are coding
conventions for missing data. P1–P9 are on the rework list.

### Weekly projections (`scripts/proj/build_proj.py`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P1 | `POS_PRIOR` | QB 15.5, RB 8.5, WR 8.5, TE 6.5 (8.0 for any other position) | Stands in for last season's PPG when a player has none (rookies, a lost season). `baseline_ppr` pulls his PPG so far this season toward it, and in his first game the baseline is the prior itself. `baseline_ppr` is one of the model's 45 inputs. The 8.0 is never reached, because the builder keeps only these four positions. | Hand-set Dec 4 2026 when the builder was written (commit a806db4). | Never fit or tested. See the descriptive check below. |
| P2 | Baseline pull | 4 games | `baseline_ppr` = w × PPG so far + (1 − w) × (last season's PPG, else P1), w = games / (games + 4) | Hand-set Dec 4 2026 | The README's "Shrunk season average" row grades this baseline on its own. The weight of 4 was not compared with other weights. |
| P3 | Schedule-edge pull | 4 games, toward 0 | `sched_edge` = the opponent's points allowed to the position above league average, divided by (games + 4) | Hand-set Dec 4 2026 | Not tested inside the model. Schedule Edge's own lab (`scripts/backtests/schedule_edge_lab.py`) tried 2, 4 and 6 games on the page's rating and kept the rating unshrunk. |

**Descriptive check of P1** (`scripts/backtests/priors_check/`, run Dec 12 2026 22:59 CT). This describes the data and
is not a test: it has no pass rule. Mean PPR per player-week, using the builder's played rule:

| 2020–2025 (6 seasons, 31,468 player-weeks) | Prior | All weeks | No last season | That player's first game |
|---|---|---|---|---|
| QB | 15.5 | 13.83 | 10.15 (618 weeks, 102 players) | 4.96 |
| RB | 8.5 | 8.73 | 6.93 | 4.31 |
| WR | 8.5 | 8.45 | 6.62 | 4.65 |
| TE | 6.5 | 6.20 | 5.24 | 3.16 |

The 2000–2025 printout (26 seasons) shows the same pattern. The QB prior sits above every QB group shown. QBs with no
last season averaged 14.58 in weeks with 20+ pass attempts and 2.26 in weeks with fewer. The RB, WR and TE priors sit
near the all-player averages, 1.3–1.9 points above their no-last-season groups.

What the check can't settle: the model has 44 other inputs, and its boosting half can partly learn around a constant.
Whether P1 costs accuracy is a walk-forward test with the priors fit only from earlier seasons (J16). That test needs
the xFP and injury files, which this workspace can't download. A GitHub Actions run can download them.

### Year 2–3 live odds (`scripts/y2/y2_stage2.py`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P4 | `PRIOR_G` | 3 games | The `sp` input = (points so far + 3 × last season's PPG) / (games + 3) | Hand-set in the stage 2 lab (`scripts/backtests/y2_stage2/y2s2/model.py` fixes it at 3) | The fit strength C was compared at 0.1 / 0.3 / 1.0. Only one value of `PRIOR_G` was ever run. |
| P5 | `SAT_PRIOR` | 12.0 PPG | QBs who sat as rookies have no last season, so 12 stands in for it in the 3-game pull | Hand-set (`scripts/backtests/y2_stage2/y2qb/s2.py`: "pulled toward 12 with 3 games of weight") | Not tested. The `sat` input lets the fit price sitters apart. |

### Playoff odds (`index.html`, `playoffModel`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P6 | Win Now weight | 8 games | Team mean = w × PPG + (1 − w) × (league mean + slope × Win Now gap), w = G / (G + 8) | Hand-set Nov 24 2026 (commit 5a6be03) | The weight of 8 was not compared with other weights. The spread's Bessel correction was tested on 960 real games, but that test was not about this weight. |
| P7 | Spread stand-in | 22 points | Weekly score spread used until there are more than 10 team-games beyond the number of teams | Hand-set Nov 24 2026 (commit 0884d9f) | Not tested. Used only in the first weeks. |
| P8 | Mean stand-in | 110 points | League scoring mean before any week is scored | Hand-set Nov 24 2026 | Not tested. Used only before Week 1 is scored. |
| P9 | Max-points terms | League mean × 1.15 before any games; noise 0.7 × spread | Max points per game, for leagues that give the 1.01 to the non-playoff team with the lowest Max PF | Hand-set Nov 24 2026 | Not tested. |
| P10 | Win Now slope | Default 0.4, clamped to 0.3–0.5 | The share of scoring that moves with lineup value. It is refit per league once 3 weeks are scored. | The default and clamp were set around one 12-team league's fit (Nov 25: 47%, r = 0.90; NOTES §5) | The 0.3–0.5 bounds were not compared with other bounds. |

### D/ST and K projections (`index.html`, `dstProjector`, `kProjector`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P11 | D/ST own pace | 16 games toward the league D/ST average | (points + 16 × average) / (games + 16) | Dec 1 2026 accuracy pass (commit 9661c2c) | Backtested on 3,788 team-games, 2016–2025: RMSE 6.13 → 5.67, ranking unchanged. The code doesn't record whether other weights were tried. |
| P12 | D/ST opponent effect | 8 games toward 0 | PAE total / (games + 8) | Dec 1 2026, same pass | Same as P11. |
| P13 | K pace | 8 games toward the league K average | (kicker points + 8 × average) / (games + 8) | Dec 4 2026 (commit 6c26284) | Fable's Dec 10 lab: 3.62 points a game missed vs 3.70 for the league average, on 4,311 kicker games 2016–2025. The code doesn't record whether other weights were tried. |

### Scout usage value (`index.html`, `usageRedraft`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P14 | Small-sample discount | games / (games + 1) | Discounts xFP/G for players with few games when they have no redraft value | Dec 6 2026 (commit 3b1de9f) | Tuned on waiver-type players 2016–2024 and checked on 2025–2026 (code comment). |

### Value adjustments (`index.html`, `ADJ_PRIOR`, `ADJ_SHRINK_N`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P15 | Auto adjustment start and pull | Start KTC ×1.00, Blend ×0.50, FC ×0.15. Moves uneven / (uneven + 25) of the way to the league's fit. Blend floor ×0.40, or ×0.50 when the league starts 8 or fewer. | Each source's starting stud adjustment before a league's own trades refit it | The reasoning is in the code comment above `ADJ_PRIOR`. The owner sets these. Blend's own start and floor set the 2-year value (the card's Hold read, the Finder's Hold) when Blend is on Auto; the grade itself uses the KTC and FC legs. Lab 62 (owner's call, Dec 13; scripts/backtests/lab62/): Part A, the start, on the trade log's uneven trades: KTC's market best ×1.75 (95% 1.20–2.30) on trade-date values and ×1.15 (1.10–1.30) over 120 days, both above ×1.00; FantasyCalc ×0.25 (0.20–0.30) and ×0.15 (0.15–0.25). Part B, the pull: no test. Only 11 of 600 sampled leagues had the plan's 12+ uneven trades in 120 days (it needs 60 leagues), so 25 stays → R48 | Start: the owner's decision (Dec 13): keep KTC ×1.00 and FC ×0.15, on Gemini's recommendation from the Lab 62 audit (most leagues stay near the start, and ×1.00 sits inside the whole-log interval 1.00–1.20); the site is unchanged. Pull: untested → R48 |

### Prospect models (`scripts/predraft/`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P16 | Undrafted pick | 262 | `log_pick` for undrafted players (`build.py`), and the cap on projected picks (`rbte_model.py` `UNDRAFTED`, imported by `qb_model.py`) | Convention: 262 is the largest draft since 2000 (2003 and 2022; nflverse draft_picks) | A coding choice. It was not compared with other values. |
| P17 | Missing breakout age / round | Breakout age 21.5 (`wr_model.py`), round 9 (`build.py` `early_rd`) | Missing means "not early". Any value over 20.0, or over Round 2, gives the same flag. | Convention | No effect beyond the flag. |

## Weekly projections, Streamers and their grades (`scripts/proj/`)

Covers build_proj.py, build_streamers.py, scorecard.py, stream_grade.py, kdst_log.py and build_lines.py (no hand-set
numbers). Priors P1–P3 are above.

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N1 | Training window (`FIRST_TRAIN`, build_proj.py) | 2020 on (2019 loaded only for last-season inputs) | The seasons the model is fit on | Set Dec 4 2026 with the builder (a806db4). No reason recorded. Fable's Dec 11 lab rebuilt the same training frame back to 2014, so the inputs reach further back. | No source → R1 |
| N2 | Input windows (build_proj.py) | Last game, last 3, last 4, season, career last 6, recency half-life 4 games | The past-scoring and usage inputs | The README's v1 → v2 row: adding the usage, recency and injury inputs as a group cut the miss 4.74 → 4.72 (2022–2025). No comparison of window lengths is on record. | Result on record → R2 |
| N3 | Who gets a projection (build_proj.py) | Played in the last 4 weeks; in Weeks 1–2 last season's players too | The pool projected each week | No reason recorded | No source → R3 |
| N4 | Teammates out (build_proj.py) | Only teammates who played in the last 3 weeks count | Vacated target and carry shares | Code comment: tested, MAE −0.003, not significant | Tested |
| N5 | Fit settings (build_proj.py) | Ridge alpha 50; boosting depth 4, rate 0.04, 300 rounds, min leaf 40, L2 5; the two averaged 50/50 | The model itself | README: bigger boosting did the same, boosting alone did worse. Alpha, leaf size and the 50/50 split weren't compared. | Result on record → R4 |
| N6 | Blend weights (`BLEND`, build_proj.py) | QB 0.6, RB 0.25, WR 0.3, TE 0.45 (our share; the rest is Sleeper) | The number the page shows | Fit on 2025 (README). QB fit 0.8 on 2025 and 0.5 on 2026 weeks; 0.6 shipped between the two. | Tested |
| N7 | Output floor (build_proj.py) | 9 projected players per team still to play | Stops a broken run from writing | Code comment (patch 106): a healthy run makes about 15 a team; 9 leaves room for a late-Sunday slate | Reason on record |
| N8 | Streamers band (`BAND`, build_streamers.py) | Rank on the week's slate: QB 13–28, RB 25–45, WR 30–55, TE 10–20 | Who is listed | Dec 10 backtest, 2022–2025 (scripts/backtests/streamers/): 33% of listed players usable, 53–64% above the band, 7–19% below. The bounds weren't compared with other bounds. | Result on record → R5 |
| N9 | Owned-% tiers (build_streamers.py) | 80+, 50–80, 20–50, under 20; D/ST listed under 80% | How the list is grouped; which D/STs are listed | The Streamers lab README: can't be backtested, there's no history of Sleeper's rostered %. No reason recorded for the cut points. The live log freezes owned %, so it can be tested later. | No source → R6 |
| N10 | Backup floor (`CONT_FLOOR`, build_streamers.py) | Projected QB 10, RB 6, WR 7, TE 5; or 1.5 × that in xFP in 2+ games without the starter | The "If he sits" list | WR 5 → 7 from the lab: WR backups projected 5–7 were usable 15% of the time even with the starter out (202 cases). The QB, RB and TE floors, the 1.5× and the 2 games: no reason recorded. | WR tested; the rest no source → R7 |
| N11 | Usable odds (`ODDS`, `Q_ODDS`, build_streamers.py) | Rate by third of the band; Questionable × 0.75 | Each card's "% usable" | Measured 2022–2025 (sbt_out.txt); held on the blend | Tested |
| N12 | Reason thresholds (build_streamers.py) | Usage up: last-3 xFP 3+ over his season (5+ games). Matchup: top 8 in points allowed. Total: top 8 implied total. Legs: 4+ rushing points a game. Inside 10: 3+ carries over 3 weeks. | The reason keys on each card | Each reason was tested at its threshold (Dec 10, ours alone and on the blend). The thresholds weren't compared with others. | Result on record → R8 |
| N13 | Usage line, retired (`USE_LINE`, build_streamers.py) | Last-3 xFP QB 17, RB 12, WR 11, TE 8 | Still frozen in each run's log; shown at no position since Dec 10 (added nothing beyond the blend) | No reason recorded for the lines | Retired; cleanup candidate |
| N14 | Start/sit tiers (`TIERS`, scorecard.py; README) | QB 8–16, RB 15–36, WR 20–48, TE 6–16 | Which pairs the start/sit score grades | Set Dec 4 2026 (5bf117a). No reason recorded. | No source → R9 |
| N15 | Usable start (`LINE`, stream_grade.py) | Finished QB1–12, RB1–24, WR1–36, TE1–12 that week | The Streamers grade | Set Dec 10 2026 (67eec7e). No reason recorded. | No source → R10 |
| N16 | Top-down test (scorecard.py) | Power 0.5; fits from 2020 | Graded only; nothing on the page uses it | TD_A, TD_B, TD_K, TDG_K, TDG_KM were measured in Fable's lab. The 0.5 power and the 2020 start: no reason recorded. | Partly no source → R11, only if it ever ships |
| N17 | Lines stand-in (kdst_log.py; the page's lines code does the same) | Each team's last 6 posted lines, +0.8 for home; 22.5 when the file has no lines at all | D/ST and K projections for games without a posted line | README: over 4-week windows (posted lines, then ratings) the D/ST ranking was 0.30 vs 0.23. The 6 games and the 0.8 weren't compared. | Result on record → R12 |
| N18 | League-average scales (kdst_log.py, index.html) | D/ST 6.16, K 7.81 points a game | Rescale the D/ST and K fits to a league's scoring | Standard-scoring averages, 2016–2025 (page code comments) | Tested (measured) |

## Stats files (`scripts/build_stats.py`, `scripts/report/build_ranges.py`)

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N19 | Stats tab first season (`FIRST`, build_stats.py) | 1999 | The seasons in data/stats (the Stats tab, player cards, Schedule Edge) | Owner, Dec 12 2026: "Build the stats tab back to 1999. Include the data you have." 1999 is the first season of nflverse's weekly player stats, so this is every season the source has (a data limit, rule 5). Was 2016, the first season with route counts. | Reason on record |
| N20 | Finish-ranges window (build_ranges.py) | 2016 on | Which seasons the rest-of-season finish ranges are built from | The tables were graded on 2016–2025 (Dec 8), and the Role Forecast they bin on needs snap counts and target and air-yard shares that older seasons lack. Locked when data/stats was extended back to 1999, so the older seasons can't change the tables. | Reason on record |

Unrecorded columns (build_stats.py `COV_COLS`, Dec 12) are a definition, not a hand-set number. In a finished season, a
team-game where targets, target share, air yards, air-yard share, WOPR or routes are 0 for every player on the team is
a game the source didn't record (no real team-game has none of them), so those rows are written as null. Snap counts are null
where the team-game has no snap count at all. The page shows "—" for them and gives no Role Forecast without snap
counts and target shares. In the copies checked Dec 12: no routes before 2016, no snap counts before 2013 (nflverse may
have 2012), no targets or air yards 2003–2008, and only part of 1999–2002's air yards.

## Year 2–3 odds (`scripts/y2/`)

Covers y2_model.py (the rookie-season odds, "stage 1"), y2_stage2.py (the live update in Years 2 and 3) and log_y2.py
(no hand-set numbers). Priors P4–P5 are above.

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N21 | Training classes (`FIRST`, `FIRST_SNAP`, y2_model.py) | Classes 2011–2023; TE 2013–2023 | Which draft classes the odds are fit and graded on | Data limits: the prospect-model odds (the `pdl` input) start with the 2011 class (data/predraft-*.json), and snap counts start in 2013 in the files used, so TE (snap share input) starts there (NOTES 6a: with 2011–12 in, TE AUC falls 0.853 → 0.789 because their snap share reads 0). 2024–26 classes aren't finished. | Reason on record |
| N22 | Fit strength (`C`, y2_model.py) | 0.3 (QB 0.03) | How hard the logistic fit is pulled toward zero | QB 0.03: Fable brief 35, Dec 11 2026, tested held out by class against 0.3 (code comment). 0.3 for WR, RB and TE: no comparison on record for this file (stage 2's 0.3 was compared with 0.1 and 1.0). | QB tested; the rest no source → R13 |
| N23 | Inputs by position (`FEAT`, y2_model.py) | WR and RB from our prospect odds, TE from log draft pick, QB from prospect odds | The draft-capital input | WR moved to prospect odds Dec 7 2026 (better on AUC and Brier in 97% of class resamples); TE stayed on draft pick (75%, not enough); code comment | Tested |
| N24 | Usage weights (y2_model.py) | WR: 2.2 × targets + catches + 0.12 × yards + 0.5 × TDs. TE: targets + 10 × snap share. QB: attempts + carries | The usage input, per team game | WR: the weights of the November rookie WR usage tab; a refit of the weights (including an ElasticNet) did worse held out by season (Nov 2026 rookie-model work, NOTES 6). Where the WR weights themselves first came from isn't recorded. TE's 10 × snap share: not a fitted weight; on the rookie TE tab, AUC was flat for weights from 5 to 30 (Nov 25 2026 rookie-tab work, in a past chat; not in the repo). | WR and TE results on record (R14 closed) |
| N25 | When odds start (y2_model.py, `FIRST_K` in y2_stage2.py) | Rookie odds from his team's game 4 (2+ games played); the in-season Year 2–3 number takes over at game 4 (TE game 8) | When the page switches from pre-draft odds to in-season odds | No reason recorded for 4, or for TE's 8 | No source → R15 |
| N26 | Thin flag (y2_model.py) | 2–5 games played: odds shown but flagged thin, no season-end tier | Marks odds built on few games | Docstring: past Round 1–2 WRs with 2–5 games score 1–2%, and 0 of 4 hit 12+, too few to call | Reason on record |
| N27 | Season-end tiers (`TIERS`, y2_model.py) | A 50%+, B 25–50%, C 10–25%, D under 10% | The letter tier shown after a rookie season | Set Dec 4 2026 with the model (ff478f5). No reason recorded for the cut points. | No source → R16 |
| N28 | Hit and starter marks (`HIT`, `STARTER`) | Hit WR 14, RB 15, TE 12 (1.5 a catch), QB 20 (6-point TDs); starter WR 12, RB 12, TE 10, QB 16; a season needs 8+ games | What counts as a hit or a starter season | The owner's Hit Rates sheet, shared with Profile Buckets and the prospect models (code comment; NOTES 6) | Reason on record (owner's definition) |
| N29 | Odds-table marks (`MARKS`, `POS_MARKS`) | 8, 10, 12, 14, 15, 16, 18 PPG; QB 12, 16, 20, 22, 24, 26 | Which PPG lines the card's odds table shows (each line is its own fit) | QB: the prospect model's marks (code comment). The others: no reason recorded; they change no prediction, only which lines are shown. | Display; no source |
| N30 | Projected PPG fit (y2_model.py) | Median regression, alpha 0.01 | The projected best Year 2–3 PPG | The median (not the mean), so one big season doesn't drag it. alpha 0.01: no reason recorded. | Partly no source → R17 |
| N31 | Stage 2 fit strength (`C_POS`, y2_stage2.py) | WR, RB, QB 0.3; TE 0.1 | As N22, for the live Years 2–3 update | Compared at 0.1 / 0.3 / 1.0, held out by draft class (scripts/backtests/y2_stage2/, out_model_C*.txt) | Tested |
| N32 | Stage 2 training rows (y2_stage2.py) | Rows at his team's games 4, 8 and 12 and season end; last season's PPG counts if he played 4+ games | The panel the update is fit on | No reason recorded | No source → R18 |
| N33 | Stage 2 input clips (y2_stage2.py) | Points still needed clipped to −30..40; cushion to −40..40; margin over the mark to 0..6 | Keeps extreme rows from steering the fit | No reason recorded | No source → R19 |
| N34 | Stage 2 refit floor (y2_stage2.py) | At least 8 Year 2 hits and 5 Year 3 hits to refit; at least 20 players to write | Keeps the old file when there's too little to fit | A safety floor; the counts have no recorded reason | Guard; no source |
| N104 | Season end (`SEASON_END_GAMES`, y2_rules.py `season_end`) | His team's last game so far, 16+ team games, and his class at or before the last finished season | When a rookie's season-end row applies (his tier, "at season end" in the blurb, the track record) | Set Dec 4 2026 with the model (ff478f5); no reason recorded. Dec 14 (Gemini's Rookies audit): the finished-season condition added, since every team has 16 games after Week 17 and the tiers locked a week early | No source → R51 |
| N105 | PPG ahead of odds (`y2Ahead`, index.html) | Rookie PPG at least 0.85 × the hit mark, Year 2–3 odds under 25%, more than 5 games, not on live stage 2 odds | The ▲ "PPG ahead of odds" mark and the Model read's note | Set Dec 4 2026 (c9c52f5); no reason recorded | No source → R52 |
| N106 | Blurb drivers and comps (`y2Blurb` index.html; `blurb()` y2_model.py) | An input that moves his odds 3+ points is named; comps need 20+ past players at that team game; the 10 closest are counted and 3 named | The line under each New look Rookies card | Set Dec 9 2026 (4ce5415, patch 74); no reason recorded | Display; no source → R53 |
| N107 | WR A split (`Y2IDX.track`; renderY2's tier table and tier bars) | The WR A tier (50%+) also shown as 75%+ and 50–75% | How the WR track record reads | Set Dec 9 2026 (57dff5f, patch 78); no reason recorded | Display; no source → R53 |
| N108 | Logit clip (`lg` in y2_model.py and y2_stage2.py) | Odds clipped to 0.5%–99.5% before the logit | Keeps the logit finite for 0% / 100% inputs | A numeric guard (ff478f5); the exact cut points have no recorded reason | Guard |

## Weekly Report, its column, starter odds and finish ranges (`scripts/report/`)

Covers build_report.py, write_column.py, bt_odds.py and build_ranges.py. The fitted parts (the Role Forecast weights,
the starter-odds logistic, the keep shares) are recorded where they were fit; the cut points around them are below.

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N35 | Role score scale (build_report.py `UTIL_W`; index.html) | 0–100, where 100 = the 99th-percentile forecast (RB 20.89, WR 18.21, TE 14.97 PPG) | Puts the Role Forecast on one scale | index.html comment beside `UTIL_W` | Reason on record |
| N36 | Riser / faller cut (build_report.py `movers`) | A role-score change of 8+ points either way, with one of the two scores at 35+ | Who is listed as rising or falling | The lists were graded on 2016–2025 (`GRADED`: kept share, 12+ rates) and on trade values 2020–2025 (`VALUE`). The 8 and the 35 came in Dec 6 (patch 20) with no reason in the commit; no comparison with other cuts is on record. | Result on record → R20 |
| N37 | Riser windows (build_report.py `movers`) | "Now" = his last 3 games inside the last 4 weeks (2+, one of them in the last 2 weeks); "before" = 3+ earlier games this season | What the change is measured between | Graded with the lists (N36). No comparison of window lengths is on record. | Result on record → R20 |
| N38 | Fell off / teammate back (build_report.py `newest_game`) | Newest game 15+ under his other window games in snap share or role score; a teammate at his position with 2+ games and 5+ xFP a game who missed the other window games | The "wait a game" caution | The rule's forms were compared (snaps only, teammate only, either, role drop only, snaps or role drop: kept), on 2016–2025 risers and 2020–2025 trade values (code comment). No comparison of the 15 or the 5 is on record. | Result on record → R21 |
| N39 | Expect next keep shares (`KEEP`) | 0.46 of an xFP rise, 0.58 of a fall | "Expect next" for risers and fallers | Fit on 2016–2022, tested on 2023–2025: miss 3.59 / 3.54 PPG against 3.96 / 4.03 for season PPG (code comment) | Tested |
| N40 | Hot / cold lists (build_report.py) | 10+ xFP a game; at least max(3, half the weeks played) games; played in one of his team's last 2 games | Who can be "running hot" or "cold" | Re-graded Dec 8 on 2016–2025 with the live rule (`GRADED` hot / cold). The 10 came in Dec 8 (patch 48); no comparison of it or the games floor is on record. | Result on record → R22 |
| N41 | "Why" lines and the limited flag (build_report.py) | Snap share moved 10+ points, carry share 8+ (RB), target share 4+, PPG 4+; "limited" = usual snaps 40%+ and newest game under half | Text on each riser / faller card | No reason recorded. They change wording only, not who is listed. | Text; no source |
| N42 | List sizes (build_report.py) | 25 in the xFP tables, 15 risers / fallers, 12 hot / cold, 15 on the red-zone boards (last 3 weeks); live odds movers when the odds move 25+ points with one side at 40%+ | How much each list shows | No reason recorded. Display only, except the odds-mover cut, which decides who appears. | Display; no source (odds movers → R22) |
| N43 | Starter-level finish (bt_odds.py, write_column.py `ODDS`) | RB / WR top 24, TE top 12 by PPR PPG over the next 5 weeks, among players with 2+ games | What the card's "starter odds" mean | The logistic was fit on 2016–2021 and tested on 2022–2025 (Brier skill 28% RB, 26% WR, 26% TE), then refit on all (a holdout kept back on purpose, rule 5). Why top 24 / top 12 and 5 weeks isn't written down. | Fit tested; the definition has no source → R23 |
| N44 | Column picks (write_column.py) | BUY when expect next is 8+ xFP and he didn't fall off, else WATCH; borrowed role = a teammate with 8+ xFP (and 3+ more than him) who missed; hot pick: 6+ games, 4+ over xFP; cold pick: 12+ xFP, 3+ under | Which players the written column calls out, and the tag | No reason recorded | No source → R24 |
| N45 | Finish-range recipe (build_ranges.py) | 100 nearest comps (60, the first try, ran hot at the top); 0.5 PPG steps; tiers 1–6 / 7–12 / 13–24 / 25–36 / 37+; weeks-left bands 10+ / 6–9 / 2–5; recap weeks 4 to the last but 2; 3+ games | The "RB1 55% of the time" ranges | Graded as a recipe Dec 8 (Brier skill 10.0% / 10.3%, positive every season; P(top 12) within 5 points in every bin). No comparison of the band or tier cuts is on record. | Result on record → R25 |
| N46 | Edition floors (build_report.py, write_column.py) | No edition before 3 weeks are played; 20+ players in each xFP table; the column needs 2+ takeaways | Stops a thin or broken edition | Safety floors | Guard |

## Prospect models (`scripts/predraft/`)

Covers build.py (the dataset), wr_model.py, rbte_model.py, qb_model.py, b2s_proj.py and the board scripts. The weights
are refit from settled classes on every run, and settled classes get odds from a fit that never saw their class. The
numbers below are the choices around those fits. P16–P17 (the undrafted pick and missing-flag stand-ins) are above.

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N47 | Hit marks (build.py `UP`, qb_model.py `HEAD`, `SECOND`, `ELITE`) | WR 14+ / 12+, RB 15+ / 12+, TE 12+ / 17+ (1.5 per catch), QB 20+ / 16+; an extra QB 24+ column | What a hit is in every prospect odds | The owner's Hit Rates sheet tiers (build.py header). The QB 24+ column has no reason recorded. | Owner's setting (QB 24+: no source) |
| N48 | What counts as a hit season | Best season with 8+ games at any point so far (QB: Years 1–3); a class counts once it has 2 NFL seasons (QB 3) | The target every model is fit to | No reason recorded for 8 games or for 2 / 3 seasons. Lab 47 noted that "any season so far" lets older classes include late bloomers. | No source → R26 |
| N49 | Fit strengths | WR logistic C 0.2; TE C 0.3; QB C 0.3; RB ridge alpha 5, then a one-input logistic to each mark | How far each fit is pulled toward average | Set when each model was built (the Dec 3–4 commits give no reason). Fable's Dec 10 audit of the four models tried weaker and stronger settings: no change beyond noise. That audit is in a past chat, and the values it tried aren't written down. | Result on record → R27 |
| N50 | WR input forms (wr_model.py, build.py) | Rank among the class's WRs as log(rank + 2); early declare = 3 or fewer college seasons with 6+ games, or under 21.5 at the draft; early breakout = breakout age 20.0 or younger | Two of the WR model's three inputs, and their scale | The model is graded with each class held out. The 20.0 cutoff was tested against four other forms in lab 45: none passed, and walk-forward from 2016 the cutoff trails draft slot + early declare alone (NOTES F2, to be decided in February). No comparison of the +2, the 3 seasons or the 21.5 is on record. | Cutoff tested; the rest no source → R28 |
| N51 | Breakout age rule (build.py `breakout_age`) | First college season with 6+ games and 20%+ of team receiving yards (TE 15%; RB 30% of carries or 10% of yards); none found = 24.0; age at Sept 1, or 20.5 + years when there's no birth date | The WR early-breakout flag (only the WR rule reaches any odds) | No reason recorded for the shares, the 6 games or the 20.5 stand-in | No source → R28 |
| N52 | Breakout Score (wr_model.py) | Receiving yards per team pass attempt per 6+ game season × exp(0.15 × (opponent SRS − 4)) × exp(−0.7 × (age − 20)), best season, as a percentile; ages estimated as 18.7 at Sept 1 of the first college season until birth dates arrive | Context on the WR card, and an input to the WR B2S projection | Patch 108's lab kept it in the B2S fit: slot + flag without it scored about the same, but that was picked after seeing the results. No reason recorded for 0.15, 0.7, 4, 20 or 18.7. | No source → R29 |
| N53 | Tier cuts (`TIERS`, `TE_TIERS`, `QB_TIERS`) | WR / RB: Blue Chip 70+, Cornerstone 40–70, Contributor 20–40, Upside 10–20, Longshot under 10. TE and QB: Blue Chip 50+, Cornerstone 25–50, Upside 10–25, Longshot under 10 (QB from Dec 14 2026; QB_TIERS is its own list in qb_model.py) | Tier labels, the strategy tags' young-player BUY check (a Blue Chip or Cornerstone tier before 2 NFL games; QBs Blue Chip only, N85) and the Draft Board runout (N111) | WR / RB / TE: no reason recorded; TE has fewer tiers because of its "smaller sample" (code comment). QB: the owner's call, Dec 14 2026 (overriding the playoffs pause), on the R30 lab (scripts/backtests/qb_tiers/: 150 QBs, classes 2011-2023): on five tiers Blue Chip and Cornerstone hit 20+ at the same rate, on four they separate in 92% of class resamples; the plan's full rule wasn't met (bottom pair 76%, Cornerstone 14 QBs in the lab's count). On the shipped file (settled rows, oof 1, 150 QBs, 2011-2023): 23 / 15 / 32 / 80 QBs, 17 / 6 / 3 / 4 with a 20+ season in Years 1-3 (the lab counted 24 / 14: it tiered the stored odds, and Jake Locker's 49.96 is stored 50.0; the builders cut on the unrounded odds, as for every position) | WR / RB / TE: no source → R30. QB: reason on record (the R30 lab); its plan's rule not met in full, so it's rechecked when the 2024 class settles (R30) |
| N54 | RB no-forty input (rbte_model.py `D3_FROM`, `D3_RAMP`) | Day 3 = after pick 105 (the end of Round 3); for a projected pick the cut fades in over picks 90–120; before a class's Combine the check waits for 10+ RB forties and 40% of the class | The `nf_d3` input | The Day 3 split was tested (scripts/backtests/rb_no_forty.py: each class held out, 15+ AUC 0.796 → 0.817; 200 random Day 3 flags beat it 1 time in 200). The 90–120 fade (Dec 10 audit R15-03) has no comparison on record. The 10 / 40% wait is a data check (R15-04). | Split tested; fade no source → R31 |
| N55 | TE inputs (rbte_model.py `TE_HEAVY`, `TE_CAP`) | Pounds over 258; final-season receiving-yard share capped at 22% (17+ odds only) | The TE odds. prospects.html uses the same two numbers to recalculate an edited TE pick with each fit's own scaling (in calib since Dec 14), and its shape guard (`TE_CALIB`) checks them against the file's calib column names, so a change here stops the page recalculating until it is updated too | TE v2 (Dec 4), each class held out on 195 TEs: 12+ AUC 0.857 vs 0.840 for pick alone, 17+ 0.801 vs 0.718 (code comment). Other forms were tried and dropped. No comparison of 258 or 22% is on record. | Result on record → R31 |
| N56 | QB rushing share (qb_model.py) | Sacks taken out of both sides; when play-by-play doesn't mark sacks, 0.795 × the sacks-in share + 0.079; a season "marks sacks" at 2,000+ sacks; type labels Konami 25%+, Scramble 12–25%, Pocket under 12% | The QB input and his type label | The 0.795 / 0.079 line is fit on 2010–2024 QBs (r 0.94, residual sd 0.04). Yards without sacks was compared with carries and with yards including sacks (Dec 4, each class held out; code comment). The 2,000 is a data check. **Type cuts (Konami 25%+, Scramble 12–25%, Pocket under 12%; `qtype`):** what's on record (git, labs, NOTES, past chats, checked Dec 14): set Dec 4 2026 with the first QB model (2af7a6b) on *carry* share; the same day the input became rushing-yard share without sacks (0a25079) and the cuts were not re-derived (the file's text read 20 / 10 for a day; the Dec 5 fix pass, 0c30349, made the text match the code's 25 / 12). The three names are the owner's Hit Rates sheet QB types. No data reason for 12 or 25 is on record. What they do today (data/predraft-qb.json built Dec 10, the 176 drafted QBs 2011–2026 with a share): 12% sits at the median (12.0%: the two middle QBs are Mendoza 11.6, Pocket, and Bryce Young 12.4, Scramble), 25% near the top fifth (34 of 176, 19.3%, are 25%+; the top fifth starts at 24.4%); 15 are within a point of a cut. (Dec 14, Gemini's v4 review: this read 11.6% for the median, the lower middle value, and 22 near a cut, which the file doesn't give.) Labels only: the odds use the share itself; the labels group past QBs for the card's "QBs of his type in this tier" record, the Prospects QB filter and Profile Buckets' By QB type bars. How they will be decided: NOTES F13 (R50). | Fitted and tested; type cuts no source (R50) |
| N57 | B2S projection (b2s_proj.py) | Ridge alpha 1; a season counts with 7+ games in weeks 1–17 (a shorter one counts as 0) | Projected best-two-seasons PPG | Graded each class held out (WR rank agreement 0.659 → 0.673 with the early-breakout flag, patch 108). Lab 46's four challenger models didn't beat it. No comparison of alpha 1 or the 7 games is on record. | Result on record → R32 |
| N58 | Checks and report settings | Draft done at 40+ picks; board checks: 100+ players, 15+ per position, 60% overlap with the file on disk; board ranks to 262; Sept 1 → late April = −0.35 years; build.py's report: 3,000 resamples, seed 7, pools under 40 players or 8 hits skipped | Data checks, calendar arithmetic and the v1 report | Guards and conventions | Guard |
| N103 | Prospects page and Draft Board: which class an old saved edit belongs to (prospects.html and draft-board.html `OV_LEGACY_SEASON`) | 2027 | Pick edits saved before Dec 14 (a flat object, no class stamp) are read as the 2027 class's; edits since are saved with their class and only read back for it | Not a tuning choice: the page opened on Nov 24, 2026 with the 2027 class and showed no other before Dec 14 (git history of prospects.html; Gemini's Prospects audit, Dec 14) | Fact; no test needed |

## Role Forecast weights (`index.html` `UTIL_W`, `UTIL_W2`)

Added early (Dec 13) because Lab 57 turned up a reproducibility gap; the rest of the page code is still to do.

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N59 | Base weights (`UTIL_W`) | RB: 1.6999 + 0.03253 snap% + 6.84395 rush share + 12.65552 target share + 0.15887 air-yard share + 0.33757 PPG. WR: 0.6621, 0.03233, 13.87153, 21.65826, −1.26954, 0.33745. TE: 0.4853, 0.0296, 27.69977, 22.58976, 7.82827, 0.17684 | The five-input forecast of next-4-games PPR PPG behind Role Fcst, "≈ PPG", and the Weekly Report's role score (v1, last 3 games) | An offline ridge fit, Dec 4 (commit 23da4d0): 2016–2025 rolling 4-game windows, per the index.html comment. The fitting script isn't in the repo. scripts/backtests/role_forecast_blend.py refits the same recipe on the repo's windows and comes close but not equal: RB intercept 1.95 vs 1.70, air-yard weight −0.04 vs +0.16, the rest within a few percent (Lab 57 plan). | Fitted, not reproducible → R33 |
| N60 | Blend (`UTIL_W2`) | RB a 0.4047, b 0.6311, c −0.1918, top 20.75; WR 0.2547, 0.7902, −0.3386, 18.24; TE 0.3579, 0.7084, −0.341, 15.05 | Forecast = c + a × v1(last 4 games) + b × v1(season to date); top = the 99th-percentile forecast, the 100 on the 0–100 scale | Least squares on all 2016–2025 windows, given N59 (scripts/backtests/role_forecast_v2/final_blend.py). Reproduces exactly (Lab 57 step 0). | Fitted and reproduced |

## Rookie tabs (`scripts/refresh/refresh_rookies.py`)

The Rookie WR / RB / TE tabs, their tags, hit odds and comps, plus bf.json (backfield share) and signals.json (Scout).
Most of these were set in the Nov 2026 rookie-tab work. Its record is a past chat (Nov 25, the rookie usage-model
handoff); the tabs' own "How to use" panels repeat the results.

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N61 | Usage scores | WR 2.2 × targets + catches + 0.12 × yards + 0.5 × TDs (per game played, Weeks 1–4 / 1–8); RB carries + 2.5 × targets (per team game, Games 1–4 / 1–8 / last 4); TE targets + 10 × snap share (Games 1–8 / season) | The tabs' usage column, tiers of usage, and the hit odds' main input | WR: held out by class, a refit of the weights (including an ElasticNet) did worse. TE ×10: AUC flat from 5 to 30. RB 2.5: what counts as a game was tested; where the 2.5 came from isn't recorded. (Nov 25 past chat; N24.) | WR / TE results on record; RB 2.5 no source → R34 |
| N62 | Hit marks and tiers | Hit 12+ PPG (WR / RB PPR, TE at 1.5 a catch); elite WR 14+, RB 15+, TE 17+ (TE shades 12 / 14 / 17); best completed season with 8+ games; the owner's Hit Rates sheet overrides | Row colors, the "hit" target, n12 / n15 counts | The owner's Hit Rates sheet tiers (the owner: the sheet is the source of truth) | Owner's setting |
| N63 | BUY tag (WR only) | Usage 15+, 2+ games, PPG under 10 and at least 0.875 below the expected 0.477 × usage − 0.26 (Weeks 1–4); Weeks 1–8: 4+ games, expected 0.47 × usage − 0.146, 0.64 below | The BUY tag; Scout's "buy" signal | The expected-PPG lines are fits of PPG on usage. Result: 13 of 21 past BUYs hit, against about 7 expected at the same PPG. RB and TE have no BUY: high usage with low points didn't predict hits for RBs, and TE has too few hits. The 15 / 10 / 0.875 / 0.64 cuts weren't compared with others on record. | Result on record → R35. Retired from Scout's Buys & sells on Dec 8 (Scout tests 1–5: no rookie tag beat the odds the site already shows); still shown on the rookie tab |
| N64 | MISSED TIME tag | Drafted and played 2 or fewer of his team's first 4 games (Weeks 1–8: 4 or fewer of 7+); RB counts games with a touch | The MISSED tag; Scout's "missed" signal | Results: Round 1–3 WRs like this hit 5 of 35; RBs 47% 12+ vs 74%; TEs 0 of 13 vs 49%. The code applies it to every drafted rookie, not only Rounds 1–3. | Result on record (scope differs from the test) → R35 |
| N65 | JUMPED tag (Year 2) | Rookie usage under → Year 2 Games 1–4 usage at or above: WR 15 → 15, RB 14 → 20, TE 6 → 9 | The Year 2 tag; Scout's "jump" signal | Results (2015–2023 classes): WR 31% (15 of 48) vs 7% stayed low; RB 79% (11 of 14) vs 11%; TE 33% (5 of 15) vs 5%. RISING / FADING were dropped Nov 2026. Cut points not compared on record. | Result on record → R35 |
| N66 | Hit odds (`add_odds`) | Logistic on usage and log(pick), per position and window; ridge 0.001, 50 Newton steps; 2+ games; 30+ training players; shown 1–99%. WR / RB target: a 12+ season in Years 1–3, trained on classes with three finished seasons ("Model B"); TE: 12+ in any year ("Model A"); elite odds = a 1-input logistic on the 12+ score | The % chance on each unsettled rookie, Scout's odds | Model B vs A: walk-forward 2019–23, Brier / AUC a wash, odds-vs-ladder clashes 13 → 1; elite rescale best Brier / log loss in every WR / RB window (code comments). Undrafted = pick 262 (P16). | Tested |
| N67 | Comps | The 5 nearest settled players from other classes with 2+ games, by √(2 × z(usage)² + z(log pick)²) | Each row's comparable players | Usage counted twice as much as pick; no reason recorded (the Nov tabs showed 3) | No source → R36 |
| N68 | Classes and backfield share | Classes 2015 on (FIRST); bf.json lists backs with 3%+ of their team's RB work (carries + 2.5 × targets) over its last 4 games | Which classes the tabs and odds use; which backs appear on handcuff / stash cards | 2015: the first class in the rookie dataset; snap counts reach back to 2013, so 2013–2014 may be usable (house rule 5). The 3% floor is display only. | 2015 no stated reason → R37; 3% display |

## Rookie pick odds (`scripts/build_pick_odds.py`)

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N69 | Classes | NFL draft classes 2015–2023 | Which players the Hit / Starter / Bust table counts | The window the November superflex table used. NOTES F7: Gemini's recount proposes 2011–2023 (1,030 players against 714), noting that QB and TE seasons scored differently before 2011. That reason isn't one house rule 5 lists, so it's the owner's call, pending. | Owner's call pending (F7) |
| N70 | Marks | Hit = the site's marks (QB 20+ at 6-point TDs, WR 14+, RB 15+, TE 12+ at 1.5 a catch); Starter only = QB 16+, WR / RB 12+, TE 10+; best completed season with 8+ games | What Hit, Starter and Bust mean | Hit: patch 113 (Dec 11, Fable R31-01; the owner chose "rebuild on site marks"). QB Starter 16+ in both formats: the owner, Dec 10. TE Starter 10+: no reason recorded. | Owner's settings; TE 10 no source → R38 |
| N71 | Draft order and groups | RBs moved up 18 picks; 1QB: QBs moved down by the shift (tried 0–96) that puts about one QB per class in a 12-team 1st round; groups 1–4, 5–8, 9–12, 13–18, 19–24, 25–36, 37–48, 49+; later groups pooled so odds never rise | Stands in for rookie ADP (none exists historically), and the table's rows | RB 18: the stated reason is that fantasy drafts take Round 2 RBs in the 1st; how 18 was picked isn't recorded. The QB shift is chosen from the data by the stated rule, and the report lists the others tried. Groups: no reason recorded. Pooling: a stated rule (odds can't rise later). | RB 18 and groups no source → R39; QB shift rule on record |

## WR next-year odds (`scripts/age/next_year_wr.py`)

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N72 | The WR formula | Logistic (L2, C 1) on this season's PPG, age on Sep 1, last season's PPG and a no-last-season flag; a 12+ PPG season (8+ games) followed by another; base seasons from 2011 | The card's next-year odds for WRs without a SELL badge | Fable's Dec 11 lab picked the form in advance and tested it three ways against the age table: each season held out, walk-forward, and fit 2015–2024 tested on 2011–2014. It was the only WR form to beat the table in all three (log loss 0.627 → 0.593, AUC 0.63 → 0.73). RB and TE keep the table. | Tested |

## Signal log, market backtest, class snapshot, trade-card log (`scripts/log_signals.py`, `scripts/backtest_market.py`, `scripts/snapshot_class.py`, `scripts/log/card_log.mjs`, `scripts/log/card_replay.mjs`)

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N73 | Copies of the page's rules | SELL ages (RB 27 / 28; WR 29 below the median, 31; TE 31 / 32 below the median); CHEAP / PRICEY (Weeks 5–8; rank gap of at least max(3, 20% of the pool) and a value gap of at least max(500, 15% of his KTC)) | The daily log records these flags | SELL: copies of sellInfo (N93). CHEAP / PRICEY were retired from the page on Dec 8 (Scout test 1); the log still records them for the record. | Copies (N93); CHEAP / PRICEY retired |
| N74 | Market backtest defaults | Seasons 2020–2025; the 500 value floor; 1,000 resamples, seed 7; 40+ training players, 6+ per class | The CHEAP / PRICEY backtest | 2020: KTC value history starts there (a data limit, house rule 5). The 500 mirrors the site. | Data limit; mirror |
| N101 | Trade-card log window (`CARD_DAYS`) | 14 days back from each weekly run | Which trades the weekly log reads the card on | Gemini's audit of the log (Dec 13; Lab 61 PLAN.md, R43 amendment): a week plus a whole missed or late run, so no trade is lost; a trade logged twice is kept once, its earliest record (closest to the trade). Was 8 days (a week plus one) in the first build, never run | Reason on record |
| N102 | Copies of the trade card's numbers (`CARD_WEIGHTS`) | The card's weights, lines and caps (N86) as the page has them | The R43 replay: a logged side's points, score and call recomputed from its raw inputs under other weights | Copies, not choices: the site checks' trade-card step fails if a replay at these differs from the page's own score on any logged or made-up trade | Reason on record |

## Data refreshes and their safety checks

update-ktc.mjs, update-fc.mjs, fetch-fc-cache.mjs, check_outputs.py, crawl_trades.py, snapshot_class.py,
fetch_nflverse.py, make-handoff.mjs. build_context.py and check_names.py set no numbers of their own. (Dec 14: build_buckets.py,
build_matrix.py and export_bucket_stats.py, which read the owner's Hit Rates sheet for the legacy profile buckets, are deleted.)

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N75 | FantasyCalc league size | Every league uses FantasyCalc's 12-team values (fetch-fc-cache.mjs) | The FC half of every value for leagues of any size | NOTES ("League size"): FC's 8 / 10 / 14-team values differ from 12-team by a median of about 0.6–1% (at most about 3% in the top 150), and 16-team is identical | Reason on record |
| N76 | Refresh guards | KTC: 300+ players, 250+ with both values, top value 5,000+, depth for 30+ teams, 40+ draft picks; value history kept 120 days. FC: 200+ rows, top 5,000+. Outputs may not shrink more than 15% (check_outputs MAX_DROP). Class snapshot: 100+ prospects, 300+ KTC players | Stops a broken download from overwriting good data | Safety floors, set below normal sizes (comments at each line) | Guard |
| N77 | Trade crawl budget | Up to 3,000 leagues, 300 new a run, 30 sampled, 5 calls a second, 25 minutes; leagues of 8–32 teams | How much of Sleeper the trade log reads | Sleeper's rate limit (under 1,000 calls a minute) and the job's time limit (code comments). League sizes: the site's range. | Guard |

## Page code: trade values (`index.html`)

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N78 | KTC value adjustment (`KTC_ADJ`) | raw(p) = p × (0.09356 + 0.27519 (p/t)^1.3 + 0.07029 (p/(v + 2000))^1.28) | The "add a player worth X" consolidation adjustment in the calculator | Constants fitted Nov 23 2026 to KTC's own calculator; three reference trades match exactly (code comment). Dec 13: checked on 20 more trades read from KTC's calculator: RMSE 10 points, largest miss 31, no trade on the wrong side; a refit on the same 20 only reaches 8.6, so the constants stay (scripts/backtests/ktc_adj/). Exponents from KTC's client code. | Fitted to KTC |
| N79 | FantasyCalc on KTC's scale (`FC_SCALE`) | Quantile map over assets both sources value; none below 25 shared assets | Puts FC values on KTC's scale for Blend and the chart | A method (rank-matching), not a tuned number; 25 is a safety floor | Method; guard |
| N80 | FantasyCalc TE premium | ×1.149 at 0.5 per catch, ×1.29 at 1.0 | FC TE values in TE-premium leagues | FantasyCalc's own flat premium, checked Dec 1 against FC's TE-premium values (NOTES "TE premium") | Reason on record |
| N81 | Pick curve | Early / Mid / Late = 1/6, 1/2, 5/6 of a round; slots past the anchors capped at ×1.15 / ×0.85; rounds past the last priced one ×0.83 a round (×0.6 before Dec 13) and −15% across the round, starting from the last round's 5/6 point (FantasyCalc's half is put on KTC's scale before that decay, Dec 13); a late slot past a one-anchor round's center carries the slope from the round before, kept between the anchor and ×0.85 of it (Dec 13); other league sizes mapped by overall pick onto the 12-team curve | Every pick's value between and beyond the published anchors | The thirds and the overall-pick mapping are stated methods (code comments). ×0.83 = the sources' own step between priced rounds (scripts/backtests/pick_curve/: ×0.6 predicted every held-out round 8–36% low, 24 of 24), confirmed on real 24/32-team trades (Lab 60). The 1.15 / 0.85 slot caps and the 0.15 have no reason recorded. | Tested (decay); caps untestable → R40 |
| N82 | Large-league picks | Retired Dec 13 (was ×0.90 / 0.80 / 0.70 by round, ×1.00 / 0.95 / 0.90 by year, 24+ teams) | Nothing now (`lgPickMult` returns 1) | Fitted to 5 trades while FantasyCalc's half inflated deep picks; Lab 60 on real 24/32-team trades: with it picks needed ×1.24 to balance, without it ×1.04 (95% 0.95–1.12) | Tested; retired |
| N83 | Rounds 5+ | Share of the last round-4 price, falling across each round and halved each later round; marked as estimates | Picks neither KTC nor FC price | The Nov 25 "deep-dart" slope; anchor moved to the last round-4 pick in the Dec 9 audit (R10-06), code comment | Reason on record (shape not fitted) |
| N84 | Tier Grid bands (`TIER_FLOORS`) | 7,200, 6,100, 5,150, 4,350, 3,650, 3,050, 2,800, 2,550, 2,300, 2,100, 1,900, 1,700, 1,500, 1,350, 1,200, 1,000 (KTC scale) | Which band each player sits in on the Tier Grid | Display grouping (Nov 28, commit bba017d); no reason recorded for the cut points | Display; no source |
| N100 | Auto fit settings (`calibrateAdj`) | Two-team trades from the last 120 days with every asset valued; 4+ of them, 1+ uneven; strength 0 to 1.50 in 0.05 steps; the smallest median gap over the uneven trades | Each league's own best fit, which the Auto adjustment moves toward (P15) | Set in the calculator upgrade (Nov 23, commit e156b4f) with no reason recorded, except the code comment on the 120 days (values are today's, so older trades mix in value changes). Uneven trades only: patch 113 (Dec 11, Fable R31-03). Lab 62 Part A (Dec 13) tested the 1.50 cap: the market's best KTC strength is above it on trade-date values (×1.75) but not over 120 days (×1.15), so it stays | Cap tested; the rest no source → R47 |

## Page code: strategy tags and the trade card

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N85 | Strategy tags (C: / R: BUY / SELL) | Redraft-vs-dynasty rank gap 5+ (QB, TE) / 6+ (RB, WR); starter range QB 16 (24 superflex), RB 36, WR 48, TE 18; value floors 1,500 / 2,000 / 2,500; out for the season = on IR and a redraft value under 25% of the median in that range; young = RB 23.5, WR / TE 25.5, QB 26.5 (IR tags 24.5 / 27 / 29); the young BUY's pre-draft check, a Blue Chip / Cornerstone tier before 2 NFL games, QBs Blue Chip only (`STRAT_PRE_TIERS`, Dec 14 2026) | Contender and rebuilder buy / sell tags on the chart and card | Rules trimmed after the 2020–2025 backtest (Dec 2, commit fd28ea7); injury rule patch 113 (cut read off the same seasons); the young BUY passed its pre-registered test (Fable brief 36: 62% right, edge +6.6). Dec 14 2026 (the owner, with QBs on four tiers, N53): QBs need Blue Chip (50%+), not Cornerstone (25%+ on four tiers); on five it was Cornerstone or better, 40%+. Classes 2011-2023: that leaves out the 4 QBs at 40-50% (Locker, Manziel, Watson, Fields; 2 hit 20+ in Years 1-3), and Fields (2021) is inside the seasons the live gate was graded on, so the QB part of its record is now slightly off the rule as graded. No live tag depends on it today (check_chart takes the QB rule away: no tag changes; Ty Simpson, a pre-draft Cornerstone QB, isn't a BUY either way). Each tag's record shows on the page (STRAT_TRACK). The individual cut points weren't compared. Live vs graded (Dec 13, Gemini's Value chart audit): the quality-gate SELL (rsell_gate) was graded with no Year 3 exemption (the backtest's check was a high bucket in Years 1–2); live, the check is the model, which can pass a Year 3 player, so he isn't tagged. On Dec 13 that changed none of the 218 live tags (a run with the backtest's rule); the tag's tooltip says so. C:BUY and rsell_gate skip every IR player (`!lo`), while the patch 113 comment says a player back for the playoffs goes through the normal rules; with `!loS` on C:BUY, Davante Adams and David Montgomery would get C:BUY today → R49 | Results on record; cuts → R42; IR guard → R49 |
| N86 | Trade card ("Would you take it?") | Category weights and the decline ages RB 26, WR 28, TE 29, QB 31 | The card's call (Take it / Lean yes / Coin flip ...) | "Weights are judgment calls, not a fitted model; the card says so and shows its math" (code comment) | Judgment, disclosed → R43 |

## Page code: League, Stats, Projections

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N87 | Playoff odds settings | 2,000 seeded seasons (trend: 500 a week from Week 3); division rules per league (LEAGUE_RULES) | Precision of the odds; who can make the playoffs | Run counts are precision choices. Division rules are the leagues' own rules (owner, Dec 13: one league is modelled on its 2025 rule; Lab 59). The model's priors are P6–P10. | Precision; league facts |
| N88 | ± xFP filters | 4+ games (3 in the 4-game view), 40%+ snaps, 5+ xFP / G; the labels at ±3 points or 20% | Who gets an over / under-performing label | Checked on 2026 Weeks 1–12: median about 0 at every position, 10th–90th percentile about −3 to +3 (code comment) | Reason on record |
| N89 | Schedule Edge (`SE_LINE`, `SE_SLOPE`) | Points allowed vs league average and implied points vs own average, per position (QB 0.118 / 0.469, RB 0.225 / 0.273, WR 0.162 / 0.617, TE 0.180 / 0.265); no line: 0.278 / 0.300 / 0.228 / 0.223 | The matchup rating | Fitted 2016–25 on closing lines; rank correlation 0.098 → 0.141, better in 10 of 10 seasons (code comment) | Tested |
| N90 | Typical projection miss (`PROJ_MISS`) | QB 6.1, RB 4.7, WR 4.7, TE 3.9 PPR | "Close" in the Projections compare | Measured: the blend's average miss, 2026 Weeks 1–12 (code comment). Refresh with each season. | Measured |
| N91 | Page display definitions | Boom week QB 25 / RB 20 / WR 20 / TE 15; age colors at 24 / 27; depth crew QB 1, RB 2, WR 3, TE 1; heat pools (QB / TE / K top 24, RB / WR top 60) | How charts are drawn and colored | Display choices; no reason recorded | Display; no source |
| N92 | Scoring defaults | The page's standard scoring maps (offense, D/ST, K) and the 6-point-TD QB map | Points when a league's own settings aren't read | Sleeper's default scoring | Fact |
| N109 | Playoff field stand-in (`playoffTeams`, index.html: the league import, the Max PF draft order, `playoffFieldSize`) | 6 teams | The playoff field's size when Sleeper's league settings have no `playoff_teams` (and a saved league has none): who the playoff model seeds, the Max PF order's field, the matchups' round count and the champion's week | Set Nov 24 2026 with the playoff odds (0884d9f); no reason recorded. Every synced league sends its own `playoff_teams`, so it is a stand-in for a missing setting | No source → R54 |

## Page code: sell table, team types, team timeline

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N93 | Sell table and flags (`sellInfo`) | Cells: 12+ PPG players by age on Sep 1 of the PPG season, split at the position's median PPG (data/age-curves.json). Flags: RB SELL WINDOW 27, SELL NOW 28; WR WINDOW 29 (below the median), NOW 31; TE (below the median) WINDOW 31, NOW 32; cells under 20 players print their count | The card's next-year odds and the SELL badges | SELL rules are the owner's call (standing rule; the owner on Dec 11 for the season-age cell and thin cells). The table is refit each January with the newest season (NOTES J1). Scout test 5 (Dec 8): the 2025 flags did better than the table expected. | Owner's rules; table refit yearly (J1) |
| N94 | Team types (`teamArchetype`) | Contender: win% 58%+ (4+ games), or a top-third lineup before 4 games, or 50%+ with a top-quarter lineup. Rebuild: 36% or less, a bottom-third lineup before 4 games, or 42% or less with a bottom-35% lineup. Retool: the rest | Contender / Retool / Rebuild labels; strategy tags and trade ideas use them | In the site's first upload (Nov 22); no reason recorded. Tested Dec 13 (Lab 61 R44, scripts/backtests/lab61/): on the built-in leagues' 2023–2025 seasons (156 team-seasons, labels after Weeks 4–10), Contenders finished top half 88.0% and Rebuilds were right 96.7%; no line moved ±3 points (50% down to 44%) beat the shipped one by 5 points (closest: Contender 61%, +3.0, 1.3 to 5.0) | Tested; kept |
| N95 | Team timeline age curves | Median next-season PPG ÷ this season's (8+ games both years) × the share who played 8+ games next season; 3-year age windows; non-increasing after the peak; nflverse 2015–2024 | Projects each team's this-season lineup 1 and 2 years out | A stated method (code comment). The 2015 start has no stated reason (house rule 5). | Method; window → R45 |

## Page code: Trade Finder, Scout, the other pages

| # | Number | Value | What it does | Source | Status |
|---|---|---|---|---|---|
| N96 | Trade Finder search budget | 150 card checks and the top 20 assets a side per team (one-team mode 400 and 30) | How many trades the Finder tries before ranking | A run-time budget (code comment). The young-core goal scores on the models' own odds as percentiles (youngScore, pickYoungScore), so it adds no weights of its own. | Budget |
| N97 | Scout's filters | Injury fill-ins: Out / Doubtful / IR / PUP / suspended starters (Questionable skipped), the next healthy player on the depth chart; byes from Sleeper's schedule | Which players Scout lists | Status rules taken from Sleeper's injury report and depth charts (code comments), not tuned numbers | Data rules |
| N98 | The other pages | report.html shows the Weekly Report (N35–N46); prospects.html the prospect models (N47–N58); draft-board.html the prospect models' marks (N47), its value estimate, tier runout and stand-ins (N110–N112) and the saved-edit class (N103); the small-sample line on every tier table (N113); bucket-explorer.html's Compare and comps settings (N114–N118); the rookie tabs their rules (N61–N68); bucket-explorer.html the prospect models too (N47–N58; the legacy profile buckets from the owner's Hit Rates sheet were removed Dec 14) | Display | The numbers are documented at those rows | See those rows |
| N99 | Blend blowout display (`blendOnRows`) | 1× (the Blend addition may at most double the side it goes to) | Past it, the two sides' raw totals are split by the graded share (one side up, one down) instead of adding to one side; display only, the % and verdict don't change | Dec 13, Gemini audit pass 2: on a 98% trade the addition read +38,223 against a 29,449 side. 1× is where the addition overtakes the side's own value; chosen, not tested (a display rule) | Display |
| N110 | Draft Board value estimate (`fitEst`, draft-board.html) | A drafted player with no listed value counts at the 2nd-percentile listed value; a position needs 4+ drafted players for its own fit; each position's slope = (n × own + 8 × shared) / (n + 8); picks after 100 are "late" (the Nth unranked prospect at a position gets last class's Nth late pick at it); the class-total scale is searched between ×0.5 and ×2 in 40 halvings | The value shown for a prospect with no market value yet, and the late ghost rounds | Set Dec 6 2026 (9b89b9f, patch 5). How it works says the new fit ranked the next class better in all six class-to-class tests; that test isn't in the repo, and no reason is recorded for any one setting. The 40 halvings are precision (x0.5-x2 to about 1e-12) | No source → R55 |
| N111 | Draft Board tier runout (`renderNext`) | Contributor or better (the top 3 prospect-model tiers; TEs and QBs, with four tiers, Cornerstone or better: 25%+); a chip when 2 or fewer are left at a position by your next pick, under the ghost-pick projection | The "Tier runout" chips on the next-pick panel | Set Nov 26 2026 (f038803, Phase 3); no reason recorded. Dec 14 2026: QBs moved to four tiers (N53), so the QB count went from 20%+ to 25%+, as TEs already had (2027 class: 6 QBs counted before, 2 now, Mestemaker and Sellers); the chip says Cornerstone-or-better for them (QB4-C1) | Display flag; no source → R55 |
| N112 | Draft Board team and round stand-ins (`model()`) | 12 teams, 4 rounds | The board's size when neither Sleeper's draft nor the league has a team or round count (the hub's league import also uses 4 rounds) | A stand-in for a missing setting; no reason recorded | No source → R56 |
| N113 | Small-sample line (prospects.html tier tables and phone tiers; bucket-explorer.html tier tables and the card's "Tier n"; index.html model-tier bar, Track record line, Profile tier panel and Rookies tier bars) | Fewer than 15 players | A tier rate worked out on fewer than 15 players is faded (opacity 60%) or tagged "small sample" / "(small)". Every Blue Chip tier but QB's is under it today (settled WR 8, RB 9, TE 14; QB 23 and Cornerstone 15 on four tiers since Dec 14, Blue Chip 10 before) | Set Nov 28 2026 (6b469d1, Profile Buckets small-sample tags) and Dec 7 2026 (688de06, the Prospects tier table); no reason recorded. Owner, Dec 14: keep the fade | Display flag; no source → R57 |
| N114 | Profile Buckets Compare: projected best season, WR / RB (`ladderBest`, bucket-explorer.html) | Logistic fits of P(best Years 1–3 PPG ≥ t) for t = 2–30 PPG in 0.5 steps (`LADDER_TS`), L2 1e-3 on every weight, 50 Newton steps; a pool of 30+ past players with 2+ games in the view, from classes with Years 1–3 played (newest tracker class − 3); median where P crosses 50%, middle half = median + the training pool's 25th / 75th residual percentiles | Compare's "Projected best season, Years 1–3" row and the typical best on the ranking view | Set Nov 25 2026 (b2904bf). NOTES: a walk-forward backtest (2019–23) chose the ladder over 15-NN for WR / RB (WR Games 1–8 MAE / RMSE 3.12 / 3.99 → 2.89 / 3.62; fewer clashes with the 12+ odds; middle-half coverage 49–54%). That compares the method, not each setting; no reason recorded for the grid, the penalty or the 30-player floor; the 50 steps and the class window are precision and a data limit | Method: backtested (script not in the repo); settings: no source → R58 |
| N115 | Profile Buckets Compare: projected best season, TE (`typBestCmp`) | The 15 nearest past TEs on usage and log pick (needs 15+ in the pool); median and 25th / 75th of their best Years 1–3 PPG | TE's "Projected best season" row | Set Nov 25 2026 (7e16f9f); the ladder backtest kept TEs on 15-NN (b2904bf); no reason recorded for 15 | No source → R58 |
| N116 | Profile Buckets same-tier comps (`wrmComps`) | Misses: finished players whose best-2-season average is under 0.72 × the headline mark and who never had a season at it, top 3 by odds; hits: best-2 average over the mark, top 4 | The "Same-tier comps" lists on a player's card | Set Dec 4 2026 (bf4b144); no reason recorded for 0.72 (Dec 14, Gemini's audit: misses now finished players at the headline mark, so a TE with a 12+ season can't be one) | Display; no source → R58 |
| N117 | Profile Buckets Compare ranking (`rankOdds`, `typBestCmp`) | The Games 1–8 view once a rookie has 2+ of those games; TE rookies ranked on 50 / 50 the usage model and his draft round's 12+ rate; an undrafted player's pick = 300 in log pick | The ranked summary's rookie odds and their view | Set Nov 25 2026 (03e13aa, 7e16f9f). NOTES: walk-forward backtest, classes 2018–2023 (train on classes ≤ Y−3), Brier: Games 1–8 beat Weeks 1–4 (WR 0.0675 vs 0.0701); TE (64 players, 8 hits) model 0.150, draft round 0.128, 50 / 50 0.121 (chosen after looking, three options). No reason recorded for the 2-game floor or pick 300 | 50 / 50: backtested, small sample; the rest no source → R58 |
| N118 | Profile Buckets share image cap (`SHARE_MAX`) | 60 players | How many players the tier popup's share image draws | Set Dec 10 2026 (fb27e6d, patch 104a): a phone can hold a 1080 × ~10,600 px image | Display limit |


## Rework list

Numbers with no source, or whose own value was never compared. Each gets a plan and pass rule filed before any run,
on every season the data supports (rule 5). Model changes ship in January.

| R | Number | The test |
|---|---|---|
| P1–P9 | Hand-set priors | NOTES J16 |
| R1 | Projection training window (N1) | Refit from the earliest season every input supports; walk-forward against the README's 2022–2025 table |
| R2 | Projection input windows (N2) | A few window lengths, walk-forward, same table |
| R3 | Projection pool (N3) | How many real starters the 4-week rule leaves out, and what a longer window costs |
| R4 | Projection fit settings (N5) | Alpha and leaf size over a small grid; the ridge / boosting split by position |
| R5 | Streamers band (N8) | Wider and narrower bands on 2022–2025: usable rate and list size |
| R6 | Owned-% tiers (N9) | Once a season of live logs holds owned %: do the tiers separate usable rates? |
| R7 | Backup floors (N10) | The WR floor's backtest, for QB, RB and TE, the 1.5× and the 2 games |
| R8 | Reason thresholds (N12) | Each threshold against its neighbours, on the blend |
| R9 | Start/sit tiers (N14) | Write down what the tiers stand for, then re-grade the README table on that definition |
| R10 | Usable start (N15) | Same as R9 |
| R11 | Top-down power (N16) | Only if the top-down step ever ships |
| R12 | Lines stand-in (N17) | Window length and home edge against posted lines, 2016–2025 |
| R13 | Year 2–3 fit strength, WR / RB / TE (N22) | 0.1 / 0.3 / 1.0 held out by class, as stage 2 did |
| R14 | TE usage weight (N24) | Closed Dec 13: the Nov 25 rookie-tab work compared weights 5-30 (AUC flat); re-test only if the Year 2-3 TE fit changes |
| R15 | When odds start (N25) | Games 2–8 as the switch point: log loss of the in-season number against the pre-draft one at each |
| R16 | Season-end tiers (N27) | Write down what each tier means (calibrated "said vs did" bands), then set the cuts from that |
| R17 | Projected PPG alpha (N30) | A small grid, held out by class, scored on the miss in best Year 2–3 PPG |
| R18 | Stage 2 rows (N32) | Every game as a row (weighted per player) against the four checkpoints |
| R19 | Stage 2 clips (N33) | The fit with and without each clip, held out by class |
| R20 | Riser / faller cut and windows (N36–N37) | Cuts 6 / 8 / 10 / 12 and windows 2 / 3 / 4 games, on what the lists are graded on (kept share, next-games PPG, trade values) |
| R21 | Fell-off and teammate-back cuts (N38) | 10 / 15 / 20 and 4 / 5 / 6 xFP, on the same grading |
| R22 | Hot / cold floor and odds movers (N40, N42) | 8 / 10 / 12 xFP and the games floor; the odds-mover cut against how often those moves held |
| R23 | Starter-level definition (N43) | Write down what the line stands for, then compare top 24 / 30 / 36 and 3 / 5 / 8 weeks for how well the odds are calibrated and used |
| R24 | Column picks (N44) | Grade the BUY / WATCH tags and hot / cold picks on 2016–2025 like the lists |
| R25 | Finish-range cuts (N45) | The weeks-left bands and comp count against the Dec 8 grade |
| R26 | Hit-season rule (N48) | 6 / 8 / 10 games, and "any season so far" against Years 1–3, each class held out |
| R27 | Prospect fit strengths (N49) | Rerun weaker and stronger settings for all four models and write down the values and results |
| R28 | WR input forms (N50–N51) | With F2 in February: the early-declare 3 seasons / 21.5, the rank offset and the breakout shares, each class held out and walk-forward |
| R29 | Breakout Score terms (N52) | The schedule and age terms and the 18.7 estimate, on the WR B2S projection, each class held out |
| R30 | Prospect tier cuts (N53) | What each tier's players went on to do, and whether the BUY check needs the tier or the odds themselves. **QB first** (owner, Dec 14: telling apart where to place our bets at QB is one of the biggest things to focus on; NOTES J21). Dec 14 read (scripts/backtests/qb_tiers/, 150 QBs, classes 2011-2023, held-out odds, file at 80a5551): Blue Chip 7 of 10 had a 20+ season in Years 1-3, Cornerstone 12 of 17 (70% against 71%; Fisher p = 1.0; Blue Chip ahead in 48% of 5,000 player resamples). They differ on the floor: 16+ in Years 1-3, 10 of 10 against 13 of 17. No Blue Chip line from 55 to 80 separates them beyond noise, so the line alone is not the fix: inside the 27 QBs at 40%+ the odds rank the 20+ outcome at AUC 0.612 (0.868 over all 150; diagnostic, not the NOTES 6 scorecard). Odds of 55-70% hit 80% (10 QBs), 70-80% hit 62.5% (8). Dec 14 lab (scripts/backtests/qb_lab/, plan filed first): none of 15 college inputs separates the QBs better, so the January starting point is TE's 50 / 25 / 10 cuts on QB (24 / 14 / 32 / 80 QBs; 71% / 43% / 9% / 5% hit 20+ in Years 1-3; the top tier ahead of the second in 96% of resamples, 48% today; Gemini's proposal, reproduced). Owner's call in January. R30 lab (Dec 14, plan in 54bd55d first): four tiers separate the top (92% of class resamples against 52%) and keep more of the odds' skill (78% against 69%, inside the noise), but the plan's rule isn't met in full (bottom pair 76%, Cornerstone 14 QBs); they also open the strategy tags' young-player BUY check to QBs at 25%+ (a separate choice); scripts/backtests/qb_tiers/README.md. **Shipped Dec 14** (the owner, overriding the playoffs pause): QBs on TE's four tiers, the BUY check QBs Blue Chip only (N85). Left for January: recheck the four QB tiers once the 2024 class settles (27 / 17 / 33 / 84 QBs, Gemini's count), the WR / RB / TE cuts, and the at-a-cut rounding (a stored 50.0 sitting in Cornerstone, every position; six rows on be3c345; Gemini's confirmation pass agrees with rounding to one decimal before tiering in every builder) |
| R31 | RB fade and TE cut values (N54–N55) | A hard cut against the 90–120 fade; 250 / 258 / 265 lbs and 18 / 22 / 26% caps |
| R32 | B2S settings (N57) | Alpha 0.3 / 1 / 3 and the 7-game rule, each class held out |
| R33 | Role Forecast base weights (N59) | January, with J17: refit them in one script in the repo, then confirm on 2026 that the refit matches or beats the Dec 4 weights |
| R34 | RB usage weight (N61) | Targets at 1.5 / 2 / 2.5 / 3 carries, held out by class, as the WR and TE weights were |
| R35 | Rookie tag cuts (N63–N65) | BUY's 15 / 10 / 0.875, MISSED's 2-of-4 and its round scope, JUMPED's cut points: hit rates around each cut, held out by class |
| R36 | Comps weighting (N67) | Usage weight 1 / 2 / 3 against pick, judged by how well comps' outcomes track the player's |
| R37 | Rookie classes from 2013 (N68) | Rebuild with the 2013–2014 classes once their stats files exist; re-run the tabs' tests on the longer window |
| R38 | Pick-odds TE Starter mark (N70) | Write down why TE Starter is 10+ (other tables use 12+ for a TE "safe" season), or move it to 12+ with the owner |
| R39 | Pick-odds RB shift and groups (N71) | RB shifts of 0–30 picks against the few seasons of real rookie ADP that can be found; groups by equal counts against the current cuts |
| R40 | Pick-curve caps (N81) | Decay tested Dec 13 and replaced (×0.83); picks past the priced rounds may still be low (R46). The ×1.15 / ×0.85 slot caps can't be tested (no source prices single slots); the −15% across the round is untested |
| R41 | Large-league pick multipliers (N82) | Closed Dec 13: Lab 60 retired them. Lab 60's review split is mixed on picks inside the priced rounds: retest in R46 |
| R42 | Strategy-tag cut points (N85) | Rank gaps 4 / 5 / 6 / 8, the starter ranges and the young ages, on the 2020–25 backtest the tags were graded on. Plan filed Dec 13: scripts/backtests/lab61/PLAN.md. Also test the live quality gate's Year 3 exemption (N85) against the backtest's rule. |
| R43 | Trade card weights (N86) | Grade the card's calls against what the traded players' values did over 6 and 12 months. Plan filed Dec 13 (forward logging, first grade June 2027): scripts/backtests/lab61/PLAN.md. Logging built Dec 13: scripts/log/card_log.mjs, in the weekly prediction log every week of the year (the spec is in the same PLAN.md, filed before any trade was logged). Amended Dec 13 after Gemini's audit, still before any trade was logged: 14-day window (N101), the undo carries IR / taxi and the roster counts, the log waits for the card's data, and each record keeps the raw inputs that scripts/log/card_replay.mjs (N102) replays under other weights |
| R44 | Team-type cut points (N94) | Closed Dec 13: Lab 61 R44 kept all four lines (scripts/backtests/lab61/README.md). Retest when more seasons exist; Retool teams finishing top half only 33% is reported, not tested |
| R45 | Age-curve window (N95) | Rebuild from 2013 (or as far back as the stats files allow) and compare the curves |
| R46 | Deep-league pick prices after Lab 60 (N81, N82) | Lab 60's review split (after looking, Dec 13): with ×0.83 and no discount, 24/32-team trades with a pick past the priced rounds still need ×1.14 (Sep–Dec, 173 trades) to ×1.27 (primary, 14) to balance; trades without one need ×0.91 (105) to ×1.06 (13). Retest both with a plan filed first, on trade-date values, once the log has well over the primary window's 27 usable deep-league trades. Source: scripts/backtests/lab60/README.md, review_checks_out.txt. |
| R47 | Auto fit settings (N100) | The 120 days, the 4-trade minimum and the median objective, against held-out league trades. Lab 62 Part B's per-league data is the place to test them (a planned follow-up, not in Lab 62's pass rule) |
| R48 | Auto pull (P15's 25) | Lab 62 Part B couldn't test it: 11 of 600 sampled leagues had 12+ uneven trades in 120 days (the sample averaged about 12 trades a league over the whole season, of every kind). Retest with a design built for leagues with few trades (for example, how much leagues' best fits differ beyond their sampling noise, which needs only a few trades each), plan filed first Gemini's suggestion for that plan (Dec 13 audit): score each league's newest 1–2 uneven trades from its earlier ones, on leagues with 4+ or 6+ uneven trades, bootstrap by league |
| R49 | Strategy tags' IR guard on C:BUY (N85) | C:BUY uses `!lo` (any IR player is skipped); the patch 113 rule calls a player out for the season only with a redraft value under 25% of the position's median (`loS`), and says the rest go through the normal rules. Decide (and test on the 2020–25 backtest, which only had season-ending cases) whether C:BUY should use `!loS`: on Dec 13 that adds C:BUY to two players. Found in Gemini's Value chart audit; left as it is during the playoffs The 2020–25 rest-of-season archive only has season-ending IR cases, so short-term IR is better graded forward (Gemini, Dec 13: from the weekly prediction log's tags) |
| R50 | QB type cuts (N56) | 12% / 25% have no recorded reason and were never re-derived for rushing-yard share. Decide them by NOTES F13's rule (every settled drafted QB class; candidate cut pairs by 1 point; each scored on the held-out log loss gained by adding the type to the model's own held-out odds, each class held out, 90% ranges; a pair must beat a no-type-effect noise floor for the best of the grid, then beat 12 / 25 by more than its range; if none does, set them on the drafted-QB distribution and say so). Filed Dec 14; scoring rewritten the same day from Gemini's v4 review, before any run |
| R51 | Season end (N104) | Replace the 16 with each team's own season length (16 games through 2020, 17 from 2021, 16 for 2022's two teams); check that no settled row moves. Filed Dec 14 |
| R52 | PPG ahead of odds (N105) | Grade the ▲ mark on the y2-log snapshots once a class settles: did flagged rookies beat their odds? Then the 0.85 / 25% cuts on a small grid, each class held out. Filed Dec 14 |
| R53 | Rookies display cuts (N106, N107) | Display only: check that the 3-point cut names a driver for most players and that each WR A half has 15+ players; no model change. Filed Dec 14 |
| R54 | Playoff field stand-in (N109) | Check Sleeper's own default for a league with no `playoff_teams` setting (the league-creation default) and use it, or show no playoff odds when the setting is missing. Not a model fit; no season data needed |
| R55 | Draft Board value estimate and tier runout (N110, N111) | Re-run the class-to-class test the Dec 6 change log describes (fit on class Y, rank class Y+1's unranked prospects by later value), held out by class on every class with a draft file and values (rule 5), one setting at a time: the 2nd-percentile floor, the 8-pick pull, the 4-player minimum, the pick-100 late line, the ×0.5-×2 range (is the solved scale ever at an edge?). The runout chip: how often a position with 2 or fewer left by your pick actually ran out in real drafts. Model change: January, after the playoffs |
| R56 | Draft Board stand-ins (N112) | Not a fit: check what Sleeper sends for a league with no draft yet, and whether the board should say it is guessing the size instead of drawing 12 × 4 |
| R57 | Small-sample line (N113) | Display: write down what the cue should mean (e.g. "a 90% range wider than ±20 points") and check which tier sizes cross it at each position, then keep 15 or move it; the owner keeps the fade itself |
| R58 | Profile Buckets Compare and comps numbers (N114–N117) | Put the Nov 25 walk-forward backtest (to predict class Y, classes ≤ Y−3 only) in scripts/backtests/, on every class the tracker supports (rule 5), then test one setting at a time: the ladder's grid and penalty, the 30-player and 15-player floors, 15 neighbors for TEs, the 2-game Games 1–8 switch, pick 300 for undrafted players, and the comps' 0.72 line. Model change: January, after the playoffs |
