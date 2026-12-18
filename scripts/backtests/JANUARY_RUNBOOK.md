# January runbook (after Week 18 is final and data/ has refreshed)

Staged Dec 18 2026. Every script below refuses to score, or reports "waiting", until the 2026 regular season is
final. Run on `swarm/dec-updates`; nothing here writes the site unless a step says `--write` (owner's go first).
RAW = a folder with nflverse `stats_<year>.csv` (weekly player stats, 1999-2026), `players.csv`, `games.csv`,
`db_playerids.csv` (build_proj.py's cache plus the 1999-2011 files). Rules for each step are in the file named.

| Order | Item | Command | Rule / decision |
|---|---|---|---|
| 1 | Data check | `python3 -I tests/proj/check_asof_leakage.py RAW` and the unit suites (`tests/proj`, `tests/age`) | must pass first |
| 2 | Weekly graders (Jan 10) | `bash scripts/backtests/jan_grade/run_jan10.sh RAW` | PropLine Phase 3 and WR rain (jan_grade) |
| 3 | P1 / R4 / R2 + combined | `lab_variants.py` (base, P1_x0.75, R4_alpha10, R2_l3to2, COMBO_P1R4R2), then score 2026 Weeks 15-18 | jan_prework/PLAN.md "January confirmation" |
| 4 | TE range tail | `jan_prework/gate2_range_blend.py` with 2026 (Sleeper from the projlog) | same PLAN: 17-23% below P20 in 2026 |
| 5 | J7 betting-line step | `python3 -I scripts/backtests/jan_prework/j7_betting_line.py . OUT` | NOTES J7 (4 of 5 weeks, start / sit not worse) |
| 6 | J13 RB starter odds | `python3 -I scripts/backtests/j13_rb_odds/j13.py . OUT --confirm` | ship if the 2026 gain is above 0 |
| 7 | J1 sell table | `python3 -I scripts/age/build_sell_table.py RAW --parity`, then without `--parity` (2000-2025) | parity must pass; `--write` on the owner's go; R60 first if the layout changes |
| 8 | J2 / J4 | `python3 -I scripts/backtests/jan_age/jan_age_lab.py RAW OUT` | jan_age/PLAN.md (after J1 if J1 changes the TE layout) |
| 9 | J11 QB next-year | `python3 -I scripts/age/next_year_qb.py RAW --check` | jan_age/PLAN.md tiebreak; `--write` + page branch after |
| 10 | J3 missed-season | `python3 -I scripts/backtests/jan_age/j3_missed_season.py RAW OUT` | NOTES J3 (bins under 20: "can't tell") |
| 11 | J17 / R33 Role Forecast | `python3 -I scripts/backtests/j17_role_refit/refit.py . OUT --confirm` | refit matches or beats; WR Q capped at p95 |
| 12 | J5 injury rules | `python3 -I scripts/backtests/jan_prework/j5_injury_cuts.py . OUT --stats RAW/stats_2026.csv --ids RAW/db_playerids.csv` | report only |
| 13 | J14 signal-log audit (Jan 11) | `python3 -I scripts/backtests/j14_signals/audit.py . OUT --stats RAW/stats_2026.csv --ids RAW/db_playerids.csv` | NOTES J14; 50% fallback beside the 35% grade |
| 14 | QB start / sit words | `jan_prework/startsit_words.py` on 2026 pairs with `QB=11.2` | R59: 2026 is 11.2's first unseen check |

Each result goes into NUMBERS / NOTES with its window and counts (CLAUDE.md rules 2, 5, 6), and every page change
goes through Gemini's audit and confirmation pass (rule 7) before it's called done.
