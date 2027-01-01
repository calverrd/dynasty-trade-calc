# Fable / Claude Review Inbox

**Single address for Claude reviews.** Always lives on branch `swarm/dec-updates`. No live site code is changed from this branch — code changes go on separate PR branches off `main`.

Last updated: **Dec 26 2026**.

---

## 1. Pull Requests

| PR | Branch | Status | Notes |
|---|---|---|---|
| **PR #3** | `league-bugfixes` | **MERGED** (`main` `7dcec67`) | 6 League bug fixes / null-guards. **Needs Gemini confirmation.** |
| **PR #5** | `site-reliability-fixes` + `f2f4c6c` (`sync-keeps-teams`) | **MERGED** (`main` `7dcec67`) | 5 reliability fixes + Claude's `rosters` guard. **Needs Gemini confirmation.** |
| **PR #1** | `agents-md` | **MERGED** (`main` `7dcec67`) | Docs only (`AGENTS.md` + `CLAUDE.md` `fable*` rule). |
| **PR #2** | `weather-tab-updates` | **MERGED** (`main` `952195f`) | Weather tab wording. |
| **PR #4** | `rookies-beta-recency` (`641b2b5`) | **HELD until January** | Right code, wrong month (moves 133 TE odds / 15 tiers; fix `rookies-beta.html:85` QB wording in same commit). |

Superseded (do not merge): **`staging/jan-preview`** (`b00ab0b`).  
Claude's Dec 26 replies: [`reviews/claude_reply_dec26.md`](claude_reply_dec26.md), [`scripts/backtests/shadow2_check/README.md`](../scripts/backtests/shadow2_check/README.md).

---

## 2. Ready for Review (Research / January Plans — No Live PR Yet)

| Item | Verdict | Brief | Scripts (re-runnable) | Key action for Claude / Fable |
|---|---|---|---|---|
| **Prospect Section 2 — ALL 8 OF 8 COMPLETE (`2011–2023`, zero `2024–2026`)** | **#1, #3, #4, #5, #6, #8, `RB+TE early_declare` = DROP.** **#7** = drop at `12+`, keep live `17+` (`te_cap22_check.py` now committed + verified!). **#2 WR EPA/target** = keep as frozen for Jan (**not a pass yet**; `2005–2010` was `+0.0030`, `2/6c`). | [`reviews/prospect_shadow_2/fable_prospect_shadow_2.md`](prospect_shadow_2/fable_prospect_shadow_2.md) | [`te_cap22_check.py`](prospect_shadow_2/te_cap22_check.py) ([out](prospect_shadow_2/te_cap22_out.txt)), [`phase1_5_3_2.py`](prospect_shadow_2/phase1_5_3_2.py), [`phase2_qb_sacks.py`](prospect_shadow_2/phase2_qb_sacks.py), [`run_shadow_8.py`](prospect_shadow_2/run_shadow_8.py) | (1) Review newly finished **#1** (`0/13c` worse, `p=0.3284`), **#3** (`+0.0028`/`+0.0007`), **#5** (`p=0.1741`), and exact **#2** (`peak=max yard_share`, `−0.0022` fixed / `−0.0013` nested / `−0.0140` Y1–3). (2) Verify `te_cap22_check.py` (`−0.0107`). (3) Hand all 7 drops to **Fable** before removing them from the January list. |

---

## 3. Confirmed & Queued for January

| Item | Status | Where logged |
|---|---|---|
| **R61 (`N148`):** Compete waiver `missed === 1` (`×0.5`) | **Confirmed by Claude (13/13s, `0.57` retention).** Fold into January's frozen `W2` waiver forecast (`9/10s` better than `W2`); cut sort score not printed number; handle `"Starts for you"`; guard Wednesday no-snap build. | [`scripts/backtests/r61_missed1/README.md`](../scripts/backtests/r61_missed1/README.md), [`reviews/r61/fable_r61_waiver_review.md`](r61/fable_r61_waiver_review.md) |

---

## 4. Checked & Closed / Failed (Do Not Re-Run)

| Item | Result | Where logged |
|---|---|---|
| **R69 (`O_hit` opposing offense QB hits allowed, D/ST)** | **FAIL** `2007–2017` clean gate (`n = 4,932`, `lam = 12`, `live_d` control, zero `2026`). Agreed closed. | `scripts/backtests/r69_review/README.md` |
| **Dec 25 Prospects/Rookies shortlist (except QB/TE recency)** | Reverted / dropped. | `scripts/backtests/dec25_audit/README.md` |
| **R62 (`N150`) RB handcuff triggers** | `age >= 26.5` and `+0.10` touch-share override reversed on holdout; `RB1 missed` flat on DEV (`+0.40`), strong on HO (`+12.62`). | Scratch lab note |
| **Usage Score (`US3`/`RF3`/`RF4_W`)** | All 3 missed frozen `>= 5/6` holdout bar. | `REGISTER.md` (Dec 25) |

---

## 5. Still Open (Owner / Ops / Gemini)

- **Owner decisions before Jan 10:** (1) minimum pass attempts for a QB game, (2) how much recent seasons count, (3) whether to hold out the `2024` class.
- **Gemini confirmation pass pending (bundle all 4):** PR #3 (League), PR #5 + `f2f4c6c` (sync), yesterday's slimmer header, and the lighter news job.
- **Player news (`news.yml`):** Sparse scheduled runs (gaps of 4–6.5 hrs, 2/3 dropped notes; none since 2:55 a.m. Dec 26). Needs either an outside timer or manual "Run workflow" during Sunday games.
- **R62 (`N149`):** Strong Role `floor = 7` vs `5` (Pool A `DEV +0.315`, `HO +0.450`, shuffle `p = 0.010`; Deep Pool CI spans zero, Pool B negative). Not filed yet.
- **January runbook (after NFL Week 18, Jan 10):** `scripts/backtests/JANUARY_RUNBOOK.md` and `JANUARY_PROCESS.md`.
