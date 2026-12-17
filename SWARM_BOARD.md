# Dynasty Trade Calc — Swarm Board

## Guardrails (Do Not Violate)
- **Active branch:** `swarm/dec-updates` (never commit directly to `main`)
- **Stop condition:** Halt if a change fails out-of-sample Brier/AUC checks or two consecutive passes go circular.
- **No silent refactors:** Log exact file paths changed and any metric deltas.

## Active Queue
- [ ] **Non-model fixes first:** Sleeper trade log missing trades, DST/kicker display on projections/matchup.
- [ ] **Shadow-score P-04 hit window:** Switch to Years 1–3 in shadow mode and compare drift on prospects/buckets before promoting.

## Handoff Log
### Pass 1 — Gemini (Auditor / Spec)
- Status: Ready
- Notes: (Write exact spec, formula checks, or red-team edge cases here.)

### Pass 2 — Claude (Builder / Verification)
- Status: Waiting for reset
- Files changed:
- Backtest deltas (Brier / AUC):
- Open questions for Gemini:

### Pass — Non-Model Fixes (#2): Sleeper Trade Log & DST/Kicker Display

#### 1. Trade Log — Missing Sleeper Trades
- **Goal:** Ensure all completed Sleeper trades (including older weeks, multi-team/3-way trades, and pick-only trades) appear in the Trade Log instead of being silently dropped.
- **What to audit & fix:**
  1. Check the Sleeper `/transactions/{week}` loop to confirm it iterates through every week (`1..maxWeek`, including off-season/preseason week `1` where Sleeper logs early dynasty trades) rather than stopping at the current active week or missing earlier league IDs in `previous_league_id` chains.
  2. Confirm the trade parser handles:
     - **3+ team trades** (don't assume `roster_ids.length === 2`).
     - **Draft-pick-only trades** where `adds`/`drops` are `null` or empty.
     - **Deduplication keys** (`transaction_id`) so merging historical league years doesn't drop distinct trades or duplicate existing ones.
  3. Log a concise count of trades fetched per league/season in the console or test output so missing weeks are obvious during audits.

#### 2. Projections & Matchup — Always Show DST & Kicker
- **Goal:** Always display **DST** and **Kicker (K)** rows/tabs on the Projections and Matchup pages, even when a synced Sleeper league does not start a DST or Kicker in its roster settings.
- **What to audit & fix:**
  1. Find where position filters or `roster_positions` hide `DEF`/`DST` or `K` when the synced league omits them.
  2. Decouple the **display/filter toggle** from the league's active starter slots: render `K` and `DST` rows/tabs by default with a clear subtle indicator if the synced league doesn't start that position, rather than hiding the data completely.
  3. Verify matchup totals still calculate strictly from the league's *actual* starter slots so showing `DST`/`K` in the reference tables never distorts a user's projected score.

#### 3. Verification (Before Committing to `swarm/dec-updates`)
- Run `node tests/site/check_syntax.mjs` and `node tests/site/check_site.mjs`.
- Spot-check a non-DST synced league to confirm `DST` and `K` are visible without altering matchup starter totals.
- Log exact changed file paths and verification results in `SWARM_BOARD.md`.

- ### Pass — Read-Only Data Schema Pre-Audit (#3)

> **Constraint:** Read-only inspection only. Do **not** modify `data/`, `wr_model.py`, `rbte_model.py`, `qb_model.py`, or `refresh_rookies.py`.

#### 1. `nflverse` Combine CSVs (TE Athleticism Audit)
- **Goal:** Verify coverage and missingness before running `HaSS` vs. `RAS` challengers in `p04_lab.py`.
- **Checks to print & log:**
  1. Exact row/TE prospect count across settled drafted classes (`2011–2024`).
  2. Missingness rates by field for TEs: `ht`, `wt`, `forty`, `ten_yd` (10-yd split), `vertical`, `broad_jump`, `cone` (3-cone), `shuttle`.
  3. Confirm how many TEs skip the `40` (`no_40 = 1`) vs. skip the entire Combine (`no_combine = 1`), and verify draft-slot imputation values so missing testers aren't silently penalized or inflated.
  4. Spot-check **Harold Fannin Jr.** (short-area burst/agility profile) and **Colston Loveland** to confirm their Combine/height-weight entries match expected fields.

#### 2. `data/stats/1999.json` – `data/stats/2026.json` (P-04 Years 1–3 Alignment)
- **Goal:** Confirm season-by-season regular-season PPG pulls cleanly for `Years 1–3` (`season in {yr, yr+1, yr+2}`) instead of accidentally falling back to `predraft_dataset.csv`'s "any season so far" columns.
- **Checks to print & log:**
  1. Verify key schema parity across `data/stats/index.json`, `data/stats/players.json`, and individual year files (`1999.json`–`2026.json`), specifically checking player ID join keys, `games_played`, and regular-season week filtering (no playoffs/Week 18+ leakage).
  2. Confirm `settled_max = lcs - 2` produces exact completed `Years 1–3` windows for `WR` (`14+/12+`), `RB` (`15+/12+`), and `TE` (`12+/17+`) matching `qb_model.py`.
  3. Flag any players missing from `data/stats/*.json` who appear in `predraft_dataset.csv` (or vice versa) across `2011–2024`.

#### 3. Output
- Log the summary counts, missingness percentages, and any schema mismatches directly in `SWARM_BOARD.md` (and note them as pre-flight findings for `scripts/backtests/p04_years13/PLAN.md`).

### Override — Provisional Early Run (Pre-Week 18, `2011–2023`)
> **Goal:** Upgrade the rookie and prospect models on `swarm/dec-updates` before January using the fully settled `2011–2023` classes instead of waiting for Week 18 to settle `2024`.

- **Execution Order (after Passes #2 and #3 complete):**
  1. `p04_lab.py` — Unify WR (`14+/12+`), RB (`15+/12+`), and TE (`12+/17+`) onto Years 1–3 regular-season `8+`-game PPG on `2011–2023` (shadow mode).
  2. TE challengers — Test `HaSS` and `RAS` (with `no_40` / `no_combine` flags) vs. `wt > 258`, plus `rec_yd_share` (`uncapped`, `0.30`, `0.22`).
  3. RB challengers — Test `Ridge(log1p(b2s)) -> logistic` vs. `L2 logistic` (`C = 0.3`) and best-season receiving metrics.
  4. `rookie_prior_anchor` — Compare Baseline vs. Challenger A (Bayesian prior offset) vs. Challenger B (prior offset + Empirical-Bayes early-usage shrinkage) on `G2–G17` / `G2–G6`, plus `2025` rookie trajectories for Colston Loveland and Harold Fannin Jr.
- **Promotion Rule:** Merge winning updates from `swarm/dec-updates` → `main` only if they clear Bonferroni-adjusted `90%` bootstrap bars on `2011–2023` `LOCO` log loss and pass `RED_TEAM_CHECKLIST.md`.
- **Follow-up Tag:** Mark the December merge as **provisional** and re-run `p04_lab.py` and `rookie_prior_anchor` on `2011–2024` after Week 18 settles to verify no drift.
- - **Additional Pre-Registered Checks to Include in This Run:**
  - **WR breakout preview:** Compare `eb <= 20.0` vs. continuous `Form D` (`bo + no_bo`) on `2011–2023` Years 1–3 (preview only; final decision held for February `F1` transfer fixes).
  - **Missed-games usage adjustment:** Test `usage / (games_played + 2)` on early-season WR (`G1–G4`, `G1–G8`) and RB Brier scores vs. `rookie_prior_anchor`.
  - **Rookie sample expansion (`R37`):** Check adding `2013–2014` rookie classes to the evaluation window.
  - **Correctness & tier sweep:** Log `R30` QB 4-tier recheck (with round-to-1-decimal tiering), Jake Locker rounding, `>` vs. `>=` boundary edges, `J22` Profile Buckets Compare ranking, and `R31`/`R32`/`R34` RB/TE values.
  - ### Master Backlog — Full Site & Model Audit Checklist

#### A. Specific Player / Label Sanity Checks (Do Alongside P-04 / Rookie Prior Runs)
- [ ] **Colston Loveland:** Confirm `G2..G17` prior anchoring keeps him realistically anchored in September given his 90s prospect score.
- [ ] **Harold Fannin Jr.:** Verify Combine agility/burst (`1.56` 10-yd / `6.97` 3-cone) and `rec_yd_share` handling; compare 2025 TE post-draft top-6 grades vs. JJ Zachariason's ranks (why 6th vs. 4th).
- [ ] **Eli Raridon:** Check updated TE prospect model output.
- [ ] **Chris Olave:** Audit why a #11 overall pick displays a "Contributor" tag.

#### B. Pipeline & Non-Model Fixes
- [ ] **Tuesday Stat Refresh (`stats-refresh.yml`):** Diagnose duplicate/second run causing a failure email ~1 hour after stats already updated.
- [ ] **Trade Log:** Audit missing Sleeper trades (week 1/off-season, 3+ team trades, pick-only trades, `previous_league_id` chains).
- [ ] **Projections & Matchup:** Always display DST and Kicker rows/tabs even for leagues without DST/K starter slots (keep starter totals unchanged).
- [ ] **In-Season Projection Benchmark (Research):** Compare site projections against Sean Koerner, Patrick Thorman, Joe Bond, Tyler Orginski, Jeff Ratcliffe, Nathan Jahnke, and Kevin Hanson.

#### C. Remaining Page Audits (Post-Core Fixes)
- [ ] Stats page & Role Forecast
- [ ] Weekly Report & Streamers
- [ ] Scout Tab, Scouts & Waivers
- [ ] Player Cards
- [ ] Trade Calc, Trade Chart & League pages *(skip AI/DeepSeek trade prompt for now)*
- [ ] Keeper *(side project audit/update)*
### Latest Delta (Supersedes Earlier `rookie_prior_anchor` & `p04` Feature Grids)
- **Replace `rookie_prior_anchor` with `scripts/backtests/y2_te_r13_r15/PLAN.md`:** Do **not** swap `lp -> pdl` or add `EB(6,6)` shrinkage. Test TE regularization (`R13`: `C in {0.1, 0.05, 0.03}` + per-player weights on `lp + U + A`) and switch-point (`R15`: `FIRST_K in {4, 6, 8, 10, 12}`) after Step 0 `118/118` TE parity rebuild.
- **`p04_years13/PLAN.md`:** Keep all four shipped feature sets (`TE 12+`: `lbs_over_258`, `TE 17+`: `rec_yd_share_cap_0.22`, `RB`: `Ridge(alpha=5)`, `WR`: `eb <= 20`, `QB`: `log_pick + cs`); run structural Years 1–3 alignment + `R30`/`N85`/`Ask B`/`J20` audit outputs only.
- **Add to Pass #2 (Non-Model CI & UI Fixes):**
  - `stats-refresh.yml` (L192–200): gate `stream` and `sgrade` on `steps.state.outputs.proj == 'true' || inputs.force_proj`.
  - `build_streamers.py`: preserve existing `ko` when `games.csv` is missing.
  - `D/ST` & `K` full 5-site update: `sfPills()`, `renderProj()`, header search (`L13017–13018`), and `defScoringNow()`/`kScoringNow()` label-vs-scoring parity (`L11259–11274`).
  - `index.html` fixes: Matchups kickoff flip (`L9689`), `muLineupCheck()` bye-week lock + flex order (`L9539–9553`), `lastWk` clamp (`L9634`), `projOf()`/`projCmpHtml()` ruled-out handling (`L12288–12357`), `projKRows()` injured kicker tie-break (`L12303–12311`), `USAGE_TIP` (`L11154`), `LA`/`LAR` Team Environment (`L12054–12056, 12598`), `usagePred1()` snap-lag (`L11165`), and offseason guard (`build_proj.py:130`, `build_lines.py:20`).
