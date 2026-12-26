# Fable / Claude Review Inbox

**Single address for Claude reviews.** Always lives on branch `swarm/dec-updates`. No live site code is changed from this branch — code changes go on separate PR branches off `main`.

Last updated: **Dec 26 2026**.

---

## 1. Pull Requests

| PR | Branch | Status | Notes |
|---|---|---|---|
| **PR #3** | `league-bugfixes` | **MERGED** (`main` `7dcec67`) | 6 League bug fixes / null-guards. Needs Gemini's confirmation pass (`NOTES.md`, Audit status). |
| **PR #5** | `site-reliability-fixes` + `f2f4c6c` (`sync-keeps-teams`) | **MERGED** (`main` `7dcec67`) | 5 reliability fixes + Claude's `rosters` guard commit. Needs Gemini's confirmation pass (`NOTES.md`, Audit status). |
| **PR #1** | `agents-md` | **MERGED** (`main` `7dcec67`) | Docs only (`AGENTS.md` + `CLAUDE.md` `fable*` rule). |
| **PR #2** | `weather-tab-updates` | **MERGED** (`main` `952195f`) | Weather tab wording. |
| **PR #4** | `rookies-beta-recency` (`641b2b5`) | **HELD until January** | Right code, wrong month (moves 133 TE odds / 15 tiers; also fix `rookies-beta.html:85` QB wording + note 41 QB career / 73 per-mark odds). |

Superseded (do not merge): **`staging/jan-preview`** (`b00ab0b`).  
Claude's Dec 26 reply: [`reviews/claude_reply_dec26.md`](claude_reply_dec26.md).

---

## 2. Ready for Review (Research / January Plans — No Live PR Yet)

| Item | Verdict | Brief | Scripts (re-runnable) | Key question for Claude |
|---|---|---|---|---|
| **Prospect Section 2 shadow tests (`2011–2023`, zero `2024–2026`):** #2 WR EPA/target, #4 recruiting, #6 RB `teammate_dc`, #7 TE `cap22`, #8 WR pick vs rank (+ #1/#3/#5 blocked) | **Only #2 (WR EPA/target) shows signal** (`−0.0009` nested / `−0.0015` fixed `d=0.7`, `p=0.0149` shuffle, Rds 1–3 `−0.0032`). **#4, #6, #8, `RB+TE` `early_declare` all worse/flat.** **#7** confirms live split (`cap22` hurts `12+`, helps `17+` on `9` EVER / `4` Y1–3 hits). | [`reviews/prospect_shadow_2/fable_prospect_shadow_2.md`](prospect_shadow_2/fable_prospect_shadow_2.md) | [`run_shadow_8.py`](prospect_shadow_2/run_shadow_8.py) | Trim #4, #6, #8, and `RB+TE` pooled `early_declare` early, or keep any for exact January replay? (Note #1, #3, #5 need external college PBP/box files.) |

---

## 3. Confirmed & Queued for January

| Item | Status | Where logged |
|---|---|---|
| **R61 (`N148`):** Compete waiver `missed === 1` (`×0.5`) | **Confirmed by Claude (13/13s, `0.57` retention).** Fold into January's frozen `W2` waiver forecast (`9/10s` better than `W2`); cut sort score not printed number; handle `"Starts for you"`; guard Wednesday no-snap build. | [`scripts/backtests/r61_missed1/README.md`](../scripts/backtests/r61_missed1/README.md), [`reviews/r61/fable_r61_waiver_review.md`](r61/fable_r61_waiver_review.md) |

---

## 4. Checked & Closed / Failed (Do Not Re-Run)

| Item | Result | Where logged |
|---|---|---|
| **R69 (`O_hit` opposing offense QB hits allowed, D/ST)** | **FAIL** `2007–2017` clean gate (`n = 4,932`, `lam = 12`, `live_d` control, zero `2026`): pairs `+0.12 [−0.05, +0.28]` (`7/11s`), sq `+0.021` (worse), mm `5.153` vs `5.151` (worse), shuffle `p = 0.199`, clustered `t = +1.60`. Agreed closed. | `scripts/backtests/r69_review/README.md` |
| **Dec 25 Prospects/Rookies shortlist (except QB/TE recency)** | QB `cmp_z_p3 + log_starts` reverted; QB starts alone, TE college ideas, RB weighted YPC, WR drafted teammates dropped. | `scripts/backtests/dec25_audit/README.md` |
| **R62 (`N150`) RB handcuff triggers** | `RB1 age >= 26.5` reversed on holdout (`−3.67`, `2/4s`); `+0.10` touch-share override reversed on holdout (`36.8%` win, `−0.21`, `1/4s`). `RB1 missed` flat on DEV (`+0.40`), strong on HO (`+12.62`). | Scratch lab note |
| **Usage Score (`US3`/`RF3`/`RF4_W`)** | All 3 missed frozen `>= 5/6` holdout bar. | `REGISTER.md` (Dec 25) |

---

## 5. Still Parked / Open on Purpose

- **Owner decisions before Jan 10:** (1) minimum pass attempts for a QB game, (2) how much recent seasons count, (3) whether to hold out the `2024` class.
- **Gemini confirmation pass pending:** PR #3 (League) and PR #5 + `f2f4c6c` (sync).
- **R62 (`N149`):** Strong Role `floor = 7` vs `5` (Pool A `DEV +0.315`, `HO +0.450`, shuffle `p = 0.010`; Deep Pool CI spans zero, Pool B negative). Not filed yet.
- **January runbook (after NFL Week 18, Jan 10):** `scripts/backtests/JANUARY_RUNBOOK.md` and `JANUARY_PROCESS.md`.
- **Operational watch:** `news.yml` scheduled runs firing rate.
