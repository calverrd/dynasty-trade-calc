# Fable / Claude Review Inbox

**Single address for Claude reviews.** Always lives on branch `swarm/dec-updates`. No live site code is changed from this branch — code changes go on separate PR branches off `main`.

Last updated: **Dec 26 2026**.

---

## 1. Open PRs (ready to review / merge into `main`)

| PR | Branch | Head | Scope | Status |
|---|---|---|---|---|
| **PR #3** | `league-bugfixes` | `09ed1d7` | 6 League section bug fixes / null-guards (`index.html`: `T[o].pk` `origKey` + `renderPickGrid`, Blend uneven-trade count, `draftOrderFrom`/`By`/`Word` guards, `lgSnap` `'Opponent'` fallback, `renderSellCard` contender check, `renderPlayoffNow` guard) | Open — ready |
| **PR #5** | `site-reliability-fixes` | `f732c5d` | 5 runtime/reliability fixes (`index.html`: Sleeper `.catch()` fallbacks, News 15s failed-load retry backoff, `lgEmpty?.focus` guard, `fetch` `r.ok` checks, `localStorage.removeItem` `try/catch`) | Open — ready |
| **PR #4** | `rookies-beta-recency` | `641b2b5` | Rookies 2.0 Beta pulled recency (`λ = 0.15`) for QB & TE (standalone off `main`; QB stays `shows="live"`, TE `shows="new"` with 13-hit / `no3` caveat; `NUMBERS.md N235`, `PLAN.md Amendment 5`) | Open — ready |
| **PR #1** | `agents-md` | `6d6b35b` | Docs only (`AGENTS.md` + `CLAUDE.md` rule for `fable*` review filenames) | Open — ready |

Already merged: **PR #2** (`weather-tab-updates`, `376ca2e` → `main` `952195f`).  
Superseded (do not merge): **`staging/jan-preview`** (`b00ab0b`) — replaced for Rookies 2.0 Beta by **PR #4**.

---

## 2. Ready for Review (Research / January Plans — No Live PR Yet)

| Item | Verdict | Brief | Scripts (re-runnable) | Key question for Claude |
|---|---|---|---|---|
| **R61 (`N148`):** Compete waiver `missed === 1` discount on unpriced `est` free agents | **PASS (13/13s Top-5, `p = 0.0050` shuffle)** — waits for January (post-Week 18) | [`reviews/r61/fable_r61_waiver_review.md`](r61/fable_r61_waiver_review.md) | [`r61_full_audit.py`](r61/r61_full_audit.py), [`r61_all13.py`](r61/r61_all13.py) | (1) Keep `est`-only scope? (2) `×0.5` vs reusing `N148`'s `×0.3`? (3) Is `ACT_0snp` safe on Tuesday `data/stats`? (4) Freeze `2026` W4–14 as one-shot January veto? |

*(Pass `<RAW_DIR>` containing public nflverse `ros_2013..2025.csv` and `inj_2013..2025.csv` when running the R61 scripts. Zero `2026` data was read.)*

---

## 3. Checked & Closed / Failed (Do Not Re-Run)

| Item | Result | Where logged |
|---|---|---|
| **R69 (`O_hit` opposing offense QB hits allowed, D/ST)** | **FAIL** `2007–2017` clean gate (`n = 4,932`, `lam = 12`, `live_d` control, zero `2026`): pairs `+0.12 [−0.05, +0.28]` (`7/11s`), **sq `+0.021 [−0.088, +0.120]` (worse)**, **mm `5.153` vs `5.151` (worse)**, 200-trial shuffle `40/201` (`p = 0.199`), clustered `t = +1.60`. Optional data-only `qbh` column (last after `stop4`, `None` pre-2006) left unbuilt unless requested. | Closed Dec 26 2026 |
| **Dec 25 Prospects/Rookies shortlist (except QB/TE recency)** | QB `cmp_z_p3 + log_starts` reverted (all 11 QBs on 2027 board missing both inputs; 6-mark flat; `2005–2010` regresses). QB college starts, TE college ideas, RB weighted YPC, WR drafted teammates dropped. | `scripts/backtests/dec25_audit/README.md` |
| **R62 (`N150`) RB handcuff triggers** | `RB1 age >= 26.5` reversed on holdout (`−3.67`, `2/4s`; `27.5+`: `−7.35`, `0/4s`). `+0.10` touch-share override reversed on holdout (`36.8%` win, `−0.21`, `1/4s`). `RB1 missed` was flat on DEV (`+0.40`, `3/6s`) and strong on HO (`+12.62`, `4/4s`). | Scratch note (can be added to `reviews/r62/` on request) |
| **Usage Score (`US3`/`RF3`/`RF4_W`)** | All 3 missed frozen `>= 5/6` holdout bar. | `REGISTER.md` (Dec 25) |

---

## 4. Still Parked / Open on Purpose

- **R62 (`N149`):** Strong Role `floor = 7` vs `5` (Pool A `DEV +0.315`, `HO +0.450`, 200-trial shuffle `p = 0.010`; Deep Pool CI spans zero, Pool B negative). Not filed yet.
- **Minor site note (post-PR #4):** `rookies-beta.html:86` wording nit on the other 73 QBs (with `lam = 0.15` in background, new model is `0.011` ahead rather than behind, still too thin to flip off `shows="live"`).
- **January runbook (after NFL Week 18, Jan 10):** `scripts/backtests/JANUARY_RUNBOOK.md`.
- **Operational watch:** `news.yml` scheduled runs were firing sparsely on Dec 25; check workflow logs.
