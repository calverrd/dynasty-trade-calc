# Priors register

A prior here is a hand-set number that a model starts from, falls back on, or pulls a thin-sample estimate toward.
Fitted coefficients and fit settings (ridge or L2 strength, boosting settings, blend weights) are not listed: the lab
that fit each one records how it was chosen.

Each entry gives the value, where it lives, what it does, where it came from, and what is on record about it.
"Hand-set" means someone picked the number, and no fit or comparison of values is on record. "Tested" means a
backtest on file compared it with other values.

Inventory taken Dec 12 2026, patch 127 (origin/main 67e5456). Covered: the builders under `scripts/` (labs in
`scripts/backtests/` excluded) and the model code in `index.html`. Every new prior gets a row here in the same
commit (CLAUDE.md rule 6).

## Summary

| | Count | Entries |
|---|---|---|
| Hand-set, never tested | 9 | P1–P9 |
| Set from one league's fit; the bounds not compared with others | 1 | P10 |
| Result backtested; the number itself not compared with others | 3 | P11–P13 |
| Tuned on past seasons (per its code comment) | 1 | P14 |
| Owner's settings, excluded from audits by the owner | 1 | P15 |
| Coding conventions for missing data | 2 | P16–P17 |

Model changes wait for the January window (house rule: no model changes during the fantasy playoffs). The tests for
P1–P9 are NOTES J16.

## Weekly projections (`scripts/proj/build_proj.py`)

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

## Year 2–3 live odds (`scripts/y2/y2_stage2.py`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P4 | `PRIOR_G` | 3 games | The `sp` input = (points so far + 3 × last season's PPG) / (games + 3) | Hand-set in the stage 2 lab (`scripts/backtests/y2_stage2/y2s2/model.py` fixes it at 3) | The fit strength C was compared at 0.1 / 0.3 / 1.0. Only one value of `PRIOR_G` was ever run. |
| P5 | `SAT_PRIOR` | 12.0 PPG | QBs who sat as rookies have no last season, so 12 stands in for it in the 3-game pull | Hand-set (`scripts/backtests/y2_stage2/y2qb/s2.py`: "pulled toward 12 with 3 games of weight") | Not tested. The `sat` input lets the fit price sitters apart. |

## Playoff odds (`index.html`, `playoffModel`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P6 | Win Now weight | 8 games | Team mean = w × PPG + (1 − w) × (league mean + slope × Win Now gap), w = G / (G + 8) | Hand-set Nov 24 2026 (commit 5a6be03) | The weight of 8 was not compared with other weights. The spread's Bessel correction was tested on 960 real games, but that test was not about this weight. |
| P7 | Spread stand-in | 22 points | Weekly score spread used until there are more than 10 team-games beyond the number of teams | Hand-set Nov 24 2026 (commit 0884d9f) | Not tested. Used only in the first weeks. |
| P8 | Mean stand-in | 110 points | League scoring mean before any week is scored | Hand-set Nov 24 2026 | Not tested. Used only before Week 1 is scored. |
| P9 | Max-points terms | League mean × 1.15 before any games; noise 0.7 × spread | Max points per game, for leagues that give the 1.01 to the non-playoff team with the lowest Max PF | Hand-set Nov 24 2026 | Not tested. |
| P10 | Win Now slope | Default 0.4, clamped to 0.3–0.5 | The share of scoring that moves with lineup value. It is refit per league once 3 weeks are scored. | The default and clamp were set around one 12-team league's fit (Nov 25: 47%, r = 0.90; NOTES §5) | The 0.3–0.5 bounds were not compared with other bounds. |

## D/ST and K projections (`index.html`, `dstProjector`, `kProjector`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P11 | D/ST own pace | 16 games toward the league D/ST average | (points + 16 × average) / (games + 16) | Dec 1 2026 accuracy pass (commit 9661c2c) | Backtested on 3,788 team-games, 2016–2025: RMSE 6.13 → 5.67, ranking unchanged. The code doesn't record whether other weights were tried. |
| P12 | D/ST opponent effect | 8 games toward 0 | PAE total / (games + 8) | Dec 1 2026, same pass | Same as P11. |
| P13 | K pace | 8 games toward the league K average | (kicker points + 8 × average) / (games + 8) | Dec 4 2026 (commit 6c26284) | Fable's Dec 10 lab: 3.62 points a game missed vs 3.70 for the league average, on 4,311 kicker games 2016–2025. The code doesn't record whether other weights were tried. |

## Scout usage value (`index.html`, `usageRedraft`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P14 | Small-sample discount | games / (games + 1) | Discounts xFP/G for players with few games when they have no redraft value | Dec 6 2026 (commit 3b1de9f) | Tuned on waiver-type players 2016–2024 and checked on 2025–2026 (code comment). |

## Value adjustments (`index.html`, `ADJ_PRIOR`, `ADJ_SHRINK_N`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P15 | Auto adjustment start and pull | Start KTC ×1.00, Blend ×0.50, FC ×0.15. Moves uneven / (uneven + 25) of the way to the league's fit. Blend floor ×0.40, or ×0.50 when the league starts 8 or fewer. | Each source's starting stud adjustment before a league's own trades refit it | The reasoning is in the code comment above `ADJ_PRIOR`. The owner sets these. | The owner has excluded these from audits. They are listed here only so the register is complete. |

## Prospect models (`scripts/predraft/`)

| # | Prior | Value | What it does | Source | On record |
|---|---|---|---|---|---|
| P16 | Undrafted pick | 262 | `log_pick` for undrafted players (`build.py`), and the cap on projected picks (`rbte_model.py` `UNDRAFTED`, imported by `qb_model.py`) | Convention: 262 is the largest draft since 2000 (2003 and 2022; nflverse draft_picks) | A coding choice. It was not compared with other values. |
| P17 | Missing breakout age / round | Breakout age 21.5 (`wr_model.py`), round 9 (`build.py` `early_rd`) | Missing means "not early". Any value over 20.0, or over Round 2, gives the same flag. | Convention | No effect beyond the flag. |
