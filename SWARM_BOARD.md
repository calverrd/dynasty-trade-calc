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
- Status: **Pass #2 (Trade Log + D/ST / K) and Pass #3 (pre-audit) done, Dec 17**, one commit on `swarm/dec-updates`, not
  pushed (waiting for the owner's `push`). Needs Gemini's confirmation pass (CLAUDE.md rule 7). Details in the two
  result sections below.
- Files changed: `scripts/trades/crawl_trades.py`, `trades.html`, `.github/workflows/trade-log.yml`, `index.html`,
  `.github/workflows/site-checks.yml`, `tests/site/check_trades.py` (new), `tests/site/check_trades_page.mjs` (new),
  `tests/site/check_kdst.mjs` (new), `tests/site/README.md`, `NOTES.md` (Swarm Pass 2 entry, ST-03 superseded, Audit status
  rows for Trade Log and Stats, the stale ">" line corrected), `scripts/backtests/p04_years13/PLAN.md` (Dec 15 plan
  committed, plus its pre-flight section), `scripts/backtests/p04_years13/preflight.py` + `preflight_out.txt` (new).
- Backtest deltas (Brier / AUC): none. No model, weight, odds, tier or hand-set number changed; no NUMBERS.md rows.
- Open questions for Gemini: see "Open for Gemini / the owner" at the end of the Pass #3 results.

### Pass #2 results — Claude, Dec 17

**Trade Log (Gemini's claims checked against the code and the live runs first).** Live, from the last 8 runs: the list hit
its 3,000-league cap on Dec 16 (0 found since), 6,000 reads in 1,201 s (5 a second), 0 left for the next run; Sleeper's
state says `league_create_season` "2027".
- Already right, no change: every week is read (current + previous; new leagues back-filled 1..current); 3+ team trades;
  pick-only and FAAB-only trades; de-duplication by the trade code.
- **Fixed, renewed leagues:** dynasty leagues renew for next season as soon as their own season ends, and the renewed
  league holds the offseason trades. The crawler only read `league_season` leagues, so those trades were missed until
  Sleeper rolled over (and the list was capped, so discovery had stopped). It now also discovers next-season leagues
  whenever `league_create_season > league_season` (no hand-set date gate), reads them at week 1, and archives the league
  each renewed from (`previous_league_id`) once that one is back-filled. There's no `renewed_league_id`, as Gemini's
  correction said.
- **Fixed, lost cache after a rollover:** the seeds are always in discovery's pool (before: 0 leagues found, for good).
- **Fixed, gaps:** each league stores the week it was read through; a league read late is read from that week to now. A
  failed week keeps the old marker. (Not Gemini's "> 4 days" rule: this needs no hand-set number.)
- **Fixed, `?pid=`:** the card's "See his trades" matches the Sleeper id. Live collision verified in `names.json`: one
  shared name (a WR and an LB).
- **Fixed, the Updated stamp** parses with seconds too (the crawler writes HH:MMZ, so this was latent).
- **Not done, on purpose:** RATE 5 → 8, 8 threads, MAX 3,000 → 4,000 (hand-set numbers; not needed, budget below); the
  Best ball / Scoring filters and "Match my league" chip (new features: the owner's call); a 4th seed (the owner's call on
  seeds).
- Budget (rule 4): now 6,000 reads ≈ 20 min at 5/s. Worst case once next-season leagues are found, before their old copies
  are archived: about 9,400 calls (≈ 31 min), past the crawler's own 25-minute stop, so the rest carries over (least
  recently read first, and the week marker means nothing is skipped). The workflow's timeout is 40 min.
- Tests: `check_trades.py` 22/22 (mock Sleeper API; a 500 injected on one week). The crawler before the fix fails 7 and
  finds no leagues. `check_trades_page.mjs` 7/7; the page before the fix fails 3.

**D/ST and K (the owner's Dec 15 report: D/ST missing from Schedule Edge, phone and desktop).** Cause: Dec 9's ST-03 gate.
`sfPills()`, the Projections K pill and the header search hid D/ST and K in any synced league that doesn't start them.
- Fixed: all three show in every league. `defScoringNow()` / `kScoringNow()` use the league's own keys only where it starts
  that position, else Sleeper's standard keys, labeled "(your league doesn't start a D/ST)". Before, a no-DEF league was
  scored on its own DEF keys under a "Standard DEF scoring" label, and a no-K league's kickers carried the league's
  K-scoring label. Projections' D/ST pointer shows in every league.
- Unchanged on purpose: Matchups and the lineup check count only the league's own slots (verified below); the Scout waiver
  scanner's K / D/ST section still shows only where the league starts them.
- Tests: `check_kdst.mjs` 48/48. Two made-up leagues (no K / DEF; both), 1280 and 390. League → Matchups on a played week
  is word for word the same as the page before (1,604 characters at 1280, 429 at 390). The page before fails 18.
- How it works: two Dec 17 lines in the change list.

**Verified, not fixed (next in Pass #2's list):** `stats-refresh.yml` streamers (L193) and streamer grades (L198) aren't
gated on `steps.state.outputs.proj`. Dec 15's 17:32 and 21:24 UTC runs skipped projections and then failed in
`stream_grade.py` line 77: the failure emails. The board's gate is the fix.

Full suite on this commit (local, offline): check_syntax, check_data, check_ktc_names, check_site, check_prospects,
check_rookies, check_y2_rules, check_league, check_draft_board, check_calc_picks, check_buckets, check_postdraft,
check_card_log, and the new check_trades (22), check_trades_page (7) and check_kdst (48), all pass. **check_chart fails one
check (Tier Grid: a FantasyCalc chip prints 58 in its 59–79 band).** It fails the same way on the commit before these
changes with the same data, so it's a data edge on this branch's Dec 16 values, not Pass #2. It needs a look, separately.

**Also saved on the owner's ask (Dec 17), from Gemini's drafts:**
- `tests/site/check_report.mjs`. Spec-first: its 1280 / 390 smoke runs pass. Its fixture part tests Weekly Report /
  Streamers features not built yet (the "mostly priced" pill, "also Running hot", the [data-pos] Movers toggle, "hit as
  rookie", the Streamers D/ST pill), so it stops at the first of them. Not in site-checks.yml until they're built.
  Changed from the draft: the editions path (`data/reports/`, the draft said `data/report/`), outside hosts stubbed, and
  Playwright from PW_MODULE / CHROME_PATH.
- `scripts/backtests/y2_te_r13_r15/run_te_lab.py`. Draft only, **not run** (compiled, nothing else; `load_te_panel()`
  still raises NotImplementedError by design). **Its PLAN.md isn't in the repo** (the docstring cites
  `scripts/backtests/y2_te_r13_r15/PLAN.md`), so the pre-registration it points to needs filing before any run. For
  Gemini: its hand-set numbers (C grid, FIRST_K grid, 3,000 draws, walk-forward from 2018, era split 2019, classes
  2013–2024) need NUMBERS rows and window reasons (rules 5 and 6) when the PLAN is filed.

### Pass #2 second half — Claude, Dec 17 night (e79c074 and the commit after it, not pushed)

The changed paths, what was checked and changed, and what is left are in the NOTES entry "Swarm Pass 2, second half". Checks: check_syntax,
check_data, check_site, check_report (now in CI), check_card_log, check_league (35), check_trades (22),
check_trades_page (7), check_kdst (48), check_calc_picks and the write_column.py dry run pass. check_chart: the same
single Tier Grid failure as before (22 of 23), left as a separate follow-up.

### Pass #2 follow-up — Claude, Dec 17 evening (owner's reply to the open questions)

Commits on `swarm/dec-updates`, not pushed: **fe244eb** and **the Weekly Report part-1 commit after it**.
- **Answers applied:** P-04 PLAN "Decisions" (TE 17+ report-only on Years 1–3; pass bar: beat `log_pick`-only on LOCO and
  walk-forward, with the calibration slope's 90% range covering 1.0). **The `no_forty` root cause:** build.py L71 drops combine
  rows logged at another position. That hits 11 drafted players, 7 of them Day 3 RBs that the shipped RB no-forty input reads;
  the fix waits for the January rebuild. The board is scrubbed (Patch 123; League D). CLAUDE.md's Post-Week 18 checklist
  now covers the `lcs = 2026` override and drops `rookie_prior_anchor`.
- **Batch A (fe244eb):** stream / sgrade gated; streamers keep ko / day; proj6 floored at 0; Feb–Aug guard (N119); K / D/ST
  snapshots deduped (Week 13 K ours MAE 3.669 → 3.609, D/ST 3.891 → 3.905, Week 14 unchanged); atomic writes. Paths in NOTES.
- **Weekly Report, part 1:** `write_column.py` maps the depth chart's LAR to LA (verified: Mumpfield's borrowed role, Davante
  Adams on IR, is found now; no note changes in the Week 15 column). `report.html` Streamers: the D/ST pill, D/ST listed in
  leagues without a DEF slot, no empty tag box, no offensive empty banner on D/ST, the league list cached only after a
  full load.
- **Not done yet (next session):** `build_report.py` `ktc_sf` / `rky_hit`; the price-aware takeaways; the report.html
  "mostly priced" pill, "also Running hot / cold" chips, All | RB | WR | TE toggle and Doubtful in HURT; the whole
  index.html list (SE_CACHE, scCuffs, usageRedraft, Matchups, calibrateAdj / renderTradeTake / teamArchetype, Player Card,
  How it works). check_report.mjs still stops at "mostly priced".
- **Needs an answer before "mostly priced" ships (rule 6):** where the 4,100 KTC line comes from. It's a hand-set number
  and needs a source for its NUMBERS row.
- **Duet's bundle was never attached:** the 7 PLAN files, the scrubbed board and combined_A_B_C.diff. Nothing here was
  copied from it; attach it and the plans go in as written.

### Pass #3 results — Claude, Dec 17 (read-only)

`scripts/backtests/p04_years13/preflight.py`, one run, output committed as `preflight_out.txt`. Snapshot: repo 9f19515;
nflverse combine and 2013 / 2024 weekly files downloaded Dec 17 (combine identical to the Dec 4 cache). Findings, also in
the P-04 PLAN's new pre-flight section:
1. **Combine (drafted TEs, 2011–2024: 195 in 14 classes).** 167 have a combine-file row (pfr id). Missing among them: forty
   14.4%, vertical 24.6%, broad 27.5%, cone 38.9%, shuttle 35.3%, bench 28.7%. The dataset: ht / wt 14.4%, forty / HaSS /
   speed score 26.7%; 52 `no_forty`, 24 of them at the Combine without a forty. **No 10-yard split and no RAS in nflverse**,
   so `ten_yd` and HaSS-vs-RAS can't run on free data. Dataset forty = combine forty on all 140 with both. **3 TEs with
   `no_forty = 1` but a combine forty** (Charles Clay 2011, Evan Rodriguez 2012, Drake Dunsmore 2012). Fannin (2025): 4.71
   forty, 6.97 cone, 4.39 shuttle, HaSS 100.95 (his 10-yard split can't be checked here). Loveland (2025): at the Combine,
   no drills, `no_forty = 1`.
2. **Stats files:** 28 (1999–2026), the index's columns in each, regular season only (no row past 17 / 18), no duplicate
   weeks, every id in `players.json` within its span. 2026 not final. **They leave out 0-point weeks** (2013: 232 REG
   rows only in nflverse, 2024: 203, all 0 points), so games played differ from nflverse. Their `fl` counts return-play
   fumbles, so 35 (2013) and 26 (2024) player-weeks score exactly 2.0 below nflverse. P-04's labels stay on nflverse
   (PLAN step 1).
3. **Window:** classes are settled for Years 1–3 when yr + 2 ≤ lcs. lcs = 2025 today, so 2011–2023. **The 2024 class
   settles in March 2027 by the builders' rule, not after Week 18**: the PLAN's explicit `lcs = 2026` does it.
   CLAUDE.md's Post-Week 18 checklist assumes Week 18 does.
4. **Label preview (descriptive; data/stats scoring, so approximate):** drafted, 2011–2023, shipped → Years 1–3. WR 12+
   95 → 79, 14+ 68 → 57 (411 WRs); RB 12+ 87 → 74, 15+ 50 → 42 (283); TE 12+ 32 → 27, **17+ 9 → 4** (183).
5. **Joins:** all 810 drafted WR / RB / TE in the combine file (2011–2024) are in the dataset; 3 drafted rows have no gsis
   id (late, sheet-labeled); 81 drafted never recorded a stat (71 in rounds 6–7, earliest pick 67).

**Where I'd look hardest for my own error (rule 4):**
- The label preview (the script's section 3) uses `data/stats` (0-point weeks dropped, so a game-count gap), not nflverse: a preview, not the label.
- The combine join is by pfr id only: a TE whose pfr id differs between files shows as "no combine row" (28 do; I didn't
  hand-check them).
- The crawler's next-season reads assume Sleeper files offseason trades at week 1 (as the crawler's existing off-season
  rule does); if a renewed league files them elsewhere, those trades are still missed.
- `check_kdst.mjs` uses a schedule built from the stats file (weeks to come copy week 1's pairs), so its D/ST and K rows
  are display checks, not projection checks.

**Open for Gemini / the owner:**
- TE 17+ on Years 1–3 has 4 positives in 13 classes: keep it report-only, or keep TE 17+ on its current label? (The PLAN
  doesn't pick.)
- The 3 `no_forty` disagreements: fix the dataset or keep them as they are?
- ~~Patch 123 scrub of this board~~: done Dec 17 (owner's call): outside analysts now read "public rankings" / "public
  projection research", and the league id reads League D.
- CLAUDE.md's Post-Week 18 trigger: say "after the lcs = 2026 override" instead of "after Week 18 settles 2024"?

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
- [ ] **Harold Fannin Jr.:** Verify Combine agility/burst (`1.56` 10-yd / `6.97` 3-cone) and `rec_yd_share` handling; compare 2025 TE post-draft top-6 grades vs. public rankings (why 6th vs. 4th).
- [ ] **Eli Raridon:** Check updated TE prospect model output.
- [ ] **Chris Olave:** Audit why a #11 overall pick displays a "Contributor" tag.

#### B. Pipeline & Non-Model Fixes
- [ ] **Tuesday Stat Refresh (`stats-refresh.yml`):** Diagnose duplicate/second run causing a failure email ~1 hour after stats already updated.
- [ ] **Trade Log:** Audit missing Sleeper trades (week 1/off-season, 3+ team trades, pick-only trades, `previous_league_id` chains).
- [ ] **Projections & Matchup:** Always display DST and Kicker rows/tabs even for leagues without DST/K starter slots (keep starter totals unchanged).
- [ ] **In-Season Projection Benchmark (Research):** Compare site projections against public projection research (several published weekly projection sets).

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
  - ### Pre-Registered January Plans — Projections v3, Start/Sit Variance & Schedule Edge EPA
> **Rule:** Keep playoffs pause intact (no live model weights, `index.html`, or `data/*.json` edits until after Week 18). Cite "public projection research" rather than outside analyst names (Patch 123).

#### 1. `scripts/backtests/startsit/PLAN_hetero.md` — Heteroscedastic `muCall()` Variance
- **Baseline:** Flat divisors (`9.6` non-QB, `9.8` QB vs. other) in `index.html` `muCall()`.
- **Challengers (evaluated on actual blended projections across `2022–2026`, `proj >= 12` QB / `>= 6` skill):**
  - **C1 (Primary):** 2-param global linear SD ($\sigma_i = a + b \cdot \text{proj}_i$, $\sigma_{\text{diff}} = \sqrt{\sigma_A^2 + \sigma_B^2}$); offline prior `2.77 + 0.339 * proj` beat flat divisors in `4/4` yrs PPR (`-0.00133` LOSO LL), Half-PPR (`-0.00075`), and Std (`-0.00069`), fixing `gap 8–30` and `QB–QB` overconfidence.
  - **C2:** 8-param per-position linear SD ($a_{\text{pos}} + b_{\text{pos}} \cdot \text{proj}$).
- **Pass Rule:** LOSO LL beats baseline with 90% week-bootstrap CI clearing `0`, `4/5` seasons better, all 3 pair types (`same`, `mixed`, `qb`) improved, calibrated within `2.0` pts on low (`<= 9`) and high (`>= 14`) pairs. Prefer **C1** unless **C2** beats **C1** with CI clearing `0`.

#### 2. `scripts/backtests/schedule_edge/PLAN_epa.md` — Clean `qb_epa` Blend & Estimated Multi-Week Lines
- **Step 0:** Reproduce shipped `SE_LINE` / `SE_SLOPE` (`fpa_s` and `fpa_s + dimp`) on `2016–2025`, then extend to `2016–2026`.
- **Challengers:**
  - **A (Unlined & `OW`):** `70%` pos `fpa_s` + `30%` clean `qb_epa` allowed (avoiding pass-play double-counting from summing QB + receiver `epa`; diagnostic only on `all_epa`).
  - **B (Lined Next Game Control):** `fpa_s + qb_epa + dimp` vs. shipped `fpa_s + dimp` (LOSO) to verify `qb_epa` isn't redundant with Vegas `dimp`.
  - **C (Estimated Lines on `OW`):** Test `linesIdx()` market-rating `src === 'est'` delta (games `< t`) on Next 4 Weeks.
- **Pass Rule:** Bonferroni-adjusted 90% season-week bootstrap CI clearing `0` on Spearman, `7/11` seasons won (`2016–2026`), no position's Easiest-8 vs. Hardest-8 PPG gap hurt.

#### 3. `scripts/backtests/proj_topdown/PLAN_jan2027.md` — `v3` Four-Stage Projection Pipeline
1. **Promote `J7` (`blend_tdg`):** After grading Weeks 13–17 live (`4+` of 5 wins, start/sit intact), enable Run (`RB`, `k = 1.00`) / Pass (`QB+WR+TE`, `k = 0.97`) half-strength Vegas scaling (`4/4` yrs `2022–2025`, `4.586 → 4.559` MAE, `56.89% → 57.41%` start/sit).
2. **Adopt `P-01` Component Decomposition (`build_proj.py` + `index.html` `projOf()`):** Predict `non_rec` and `rec` separately (export `[non_rec_ppr, qb6_non_rec, rec]`) and blend each with Sleeper (`4/4` yrs: `-0.010` Half-PPR, `-0.029` Std, flat Full PPR), plus pooled RB/WR training and `last-1` usage deltas (`snap_last`, `snap_last_vs_l4`, `tgt_last`, `car_last`, `xfp_last`).
3. **One-at-a-Time Play-by-Play Ablation (`play_by_play_YYYY.csv.gz`):**
   - **F-RZ:** Trailing team share of carries/targets inside the 20 and inside the 10 (`i10` / `ez`).
   - **F-Pace:** Neutral-script seconds/play, neutral `PROE`, `no_huddle` rate, and opponent-adjusted combined plays *(raw box-score `aDOT`, `catch_rate`, `YPR`, and `comb_plays` already rejected)*.
   - **F-Sit:** 3rd-down & trailing-script (`wp < 0.35`) share interacted with `team_spread`.
- **Pass Rule:** Each block enters `build_proj.py` only if, *after blending with Sleeper + `J7`*, it cuts blended MAE in `4/5` seasons with Bonferroni-adjusted 90% week-bootstrap CI clearing `0` and start/sit accuracy not worse.
- ### Additional Audit Delta — Role Forecast v3, Weekly Report & Streamers, and `v3` Caveats

#### 1. Caveats on Earlier Projection Notes (Read Before `PLAN_jan2027.md`)
- **`J7` (`blend_tdg`):** Re-run `blend_groups.py` on the patched (`R30-01`) Sleeper QB archive before promoting—the earlier `-0.027` MAE included the pre-patch QB INT bug. On live Weeks 13–14, `blend_tdg` beat `blend` on MAE (`-0.017` / `-0.079`) with start/sit tied (`63.84%` vs `63.98%`). If shipped client-side, freeze pre-kickoff team sums so Thursday Night Football/inactives don't inflate remaining teammates.
- **`P-01` (component split):** Correctness fix for Half-PPR/Standard (`0.0` change in Full PPR); re-measure on full `build_proj.py` rather than the simplified Ridge proxy.
- **Play-by-play (`F-RZ`/`F-Pace`/`F-Sit`):** Low-ceiling stretch test (~`-0.005` to `-0.008` blended MAE after the `25%–45%` Sleeper blend).
- **Highest-impact priority order:** (1) CI/UI bugfixes now, (2) TE Year 2–3 `R13`+`R15`, (3) Matchups `muCall()` scaled variance ($\sigma_i = 2.77 + 0.339 \cdot \text{proj}_i$).

#### 2. Add to Pass #2 (Non-Model CI & UI Fixes — Safe to Ship Now)
- **`index.html` (`L12779`):** Exclude `'usage'` from preserved `STV.sort` keys when switching Stats → Players to `QB` or `ALL` (reset to `STV.view === 'week' ? 'pts' : 'ppg'`).
- **`scripts/report/write_column.py` (`L106–108, 138`):** Normalize `tm` in `depth_index()` (`{"LAR": "LA"}.get(tm, tm)`) so `borrowed()` catches Rams fill-ins (live Week 15 fix: Konata Mumpfield / Davante Adams IR flips `WATCH` → `HOLD`).
- **`report.html` Streamers (`L568, 665, 670–674`):**
  - Add `['DST', 'D/ST']` pill (`L665`).
  - Include `!defOk` in `dl` filter (`L673`) so non-DEF synced leagues still show D/STs under "Free or yours".
  - Render `dstH` on `(SM.pos === 'ALL' || SM.pos === 'DST') && dl.length`, and omit empty `<div class="sm-tags">` (`L674`).
  - Suppress the offensive empty-state banner when `SM.pos === 'DST'` (`L670–671`).
  - Gate `sessionStorage.setItem(ck, ...)` on `ok.length > 0` (`L568`) so transient Sleeper failures aren't cached empty for 10 min.
- **`scripts/proj/build_streamers.py` (`L147–184, 212, 390`):** Preserve both `ko` and per-team `day` from existing `data/streamers.json` when `games.csv` is missing and `(season, week)` matches.
  - **DO NOT touch `build_proj.py:406` or `build_streamers.py:276`:** `ours`-only rows include 9 non-starting/FA QBs in Week 15; requiring Sleeper's row acts as a starter filter.

#### 3. Pre-Register Now, Run Post-Week 18: `scripts/backtests/role_forecast_v2/PLAN_v3.md`
- **Supersedes `J17` quadratic-only patch.** Full supported window: **`2013–2025`** (`13` seasons, `100%` `snpp`/`tsh`/`aysh` coverage; `2026` as unseen confirmation).
- **Challengers vs. shipped `UTIL_W2`:**
  - **C1 (`Joint10`, `alpha=100`):** `[snpp, rsh, tsh, aysh, ppr]` × `{last 4, season}`.
  - **C2 (`Joint12`, `alpha=100`):** `[snpp, rsh, tsh, aysh, ppr, non_td_ppr]` × `{last 4, season}` *(no `fd`, `tatt`, or quadratic `Q`—`Joint12` alone cut WR `MADB 0.323 → 0.182` and `B10 -0.43 → -0.20`, beating `v2` in `10/13` seasons for both WR `-0.0184` and RB `-0.0234`)*.
  - **C3 (`v2 + non_td_ppr`):** Constrained 6-feature blend for TE parsimony check (keep TE on `v2` if nothing clears).
- **Downstream sync if adopted:** Keep `UTIL_W` (`v1`) untouched in `scripts/report/build_report.py` and `index.html`; update `scripts/report/build_ranges.py` (`forecast()`), rebuild `data/finish-ranges.json`, and verify `build_ranges.py --grade`.
- 
### Final Audit Delta — Weekly Report, Trade Chart, How It Works, Trade Calc & League

#### 1. Add to Pass #2 (Non-Model CI & UI Fixes — Safe to Ship Now)
- **Weekly Report Enhancements (`build_report.py`, `write_column.py`, `report.html`, `index.html:8742`):**
  - **Price-aware risers (`ktc_sf`):** Read `ktc.json` (`superflexValues.value`) in `build_report.py` (preserving `prev`'s `ktc_sf` on same-recap reruns to avoid Wednesday churn). In `write_column.py`, prioritize a sub-`4,100` non-borrowed `BUY` riser for Takeaway #2, note `mostly priced` tier for `4,100+` risers (registering `str(int(kv))` in `C.used`), and show a `mostly priced` pill on `report.html`.
  - **Rookie-year hitters (`rky_hit`):** Flag `s2_stage != "settled"` hitters with `gp >= 8` and `ppg >= mark - 1e-9` in `build_report.py:232`; update labels in `report.html` (`L352, L506`) and Scout (`index.html:8742`) to `"another X+ PPG (hit as rookie)"`.
  - **Cross-list overlaps & position filters (`report.html`):** Add `also Running hot/cold` chips on `nMoverCard()` and mover takeaways only (`!!m && !/workload/.test(t.h || '')`). Add `All | RB | WR | TE` `[data-pos]` toggle to `Movers` and `Workload`, keeping mobile pill and `Show all N` counts synced.
  - **Tests:** Add `tests/site/check_report.mjs` (wired into `.github/workflows/site-checks.yml`).
- **Trade Chart & SELL Badges (`index.html:510, 5518`, `tests/site/check_chart.mjs`, `scripts/log_signals.py`):**
  - Update `L510` copy to note `R:SELL` replaces `SELL NOW` / `SELL WINDOW` when strategy tags are on (currently suppressed on 17/17 SELL-flagged players in both SF and 1QB) — or allow `sellBadge` to show.
  - In `check_chart.mjs`: switch to `#pmn [data-pmntab="stats"]` (`L208`), replace `closePlayerModal()` with `closePm()` (`L215`), and add FC Tier Grid range + badge-parity assertions.
  - Add `("zonovan knight", "bam knight")` to `ALIAS_PAIRS` in `scripts/log_signals.py`.
- **How It Works (`index.html:10395–11095`):**
  - Add `live: 'stream'` to `'Weekly Report: Streamers'` in `AB_GRADES` (`L10747`, keeping `name`/`test` exact for `check_data.py:540–545`); fetch `data/stream-scorecard.json` in `abLive()` (`L10876`) and weight `said` by `said_n` in `abLiveLine(g)` (`L10881–10897`).
  - Fix `Player card stats` (`L10628`): `"back to 2016"` → `"back to 1999"`.
  - Sync `L10611`, `L10635`, `L10639`, `L10640`, `L10824–10826` with always-on `D/ST`/`K`, `mostly priced`, `hit as rookie`, and position filters.
  - Fix `Stats` chip race inside `statsLoad()` (`L11092`): add `if (st.tab === 'about') renderAbout();`.
  - Prepend `Dec 12`–`Dec 16` entries to `ABOUT_CHANGES` (`L10395`) and update `AB_NEXT` (`L10852–10857`).
- **Trade Calc & League (`index.html:2815–2818, 4877, 4930, 5986–6069`):**
  - `calibrateAdj()` (`L4877`): pass `srcAdj(m)` as the 4th arg to `evalIds(...)` so `'ktc'`/`'fc'` aren't handicapped against `'blend'` in Auto mode; update `L4930` note when `st.adjAuto` is on.
  - `renderTradeTake()` (`L5986–6069`): exclude existing `res`/`tx`/`longOut` and incoming `hurtIds` from the solver pool (using `rdv` for contenders) without double-penalizing incoming IR players; declare `let nowDrop = false;` before `if (ctx)` to avoid block-scope `ReferenceError` at `L6069`.
  - `teamArchetype()` (`L2815–2818`): pass `waiverFill('rdv')` to `solveLineup()` in the `live` branch to match `winNowOf()`.

#### 2. Add to Post-Week 18 January Lab Queue (`NOTES.md` — No Live Changes Now)
- **Trade Calc:** Drop `×0.6` deep-league pick discount (`N82` → `S2`) for 24-/32-team leagues; run `Lab 62` Part B (`l62b.mjs`) before updating `ADJ_PRIOR` (`FC 0.15 → 0.25`) and widening `calibrateAdj()`'s `1.50` cap. *(Keep 12T 3rd/4th picks unchanged given `Lab 60` `control.mjs` `+17.0%` multi-piece control.)*
- **Trade Chart:** Refit `data/age-curves.json` sell table with `2025 → 2026` outcomes (`SELL_CHECK` `8/12` vs `3.7` expected); test continuous `nextYearInfo()` formulas for RB/TE; run `Lab 61 R42` to replace in-sample `C:`/`R:` cutoffs.
- **League (`playoffModel()` & `renderTimeline()`):** Run `lab59` `po_core.mjs` sweep testing (a) Week `G + 1` projected starters from `data/proj.json`, (b) early-season `mpg[i]` shrinkage (`L9304`), and (c) `wPpg` (`G / (G + 8)`), plus optional future-1sts credit on `Team timeline`.
- Double-checking the Trade Log brief against Sleeper's API documentation, scripts/trades/crawl_trades.py, trades.html, and data/trades/names.json caught five real traps in my previous draft:
Corrections & Verifications from Double-Checking
 * Sleeper's API has NO renewed_league_id field: Sleeper's /league/{league_id} object only links backward via previous_league_id (docs.sleeper.com), never forward. Asking Claude to follow renewed_league_id would have been dead code.
   * Actual fix: Discover early-renewed next_season (2027) leagues via /user/{u}/leagues/nfl/{next_season} (using managers from your existing 2026 leagues, which L164–169 already sample), and whenever a newly found next_season league has previous_league_id matching a stored 2026 league, mark that old 2026 league archived (arch: 1) so it stops being polled.
 * Accurate rollover & cache-loss behavior (crawl_trades.py:156–165): When .trade-state/leagues.json survives in the Actions cache, L164 does keep the old 2026 leagues to sample managers (it just takes 10 days at 300/day to repopulate 3,000 leagues). The real total-wipe risk is if the Actions cache expires after 2027 starts: SEEDS (2026 IDs) fail is_dynasty() at L159, leaving leagues empty and discovering 0 leagues. Falling back to src = SEEDS whenever leagues is empty makes cache recovery season-proof because /league/{old_seed}/users still returns managers who lead directly to 2027 leagues.
 * API time-budget math (5,000 × 3 would time out): 5,000 leagues × 3 rounds = 15,000 calls, which at 10 calls/sec is already 25.0 minutes before discovery or HTTP latency (and ThreadPoolExecutor(4) bottlenecks below 10 calls/sec).
   * Verified budget: Keep rounds at 2 weeks normally and add week - 2 only for leagues whose last read (r) is > 4 days old (outage recovery), poll [1] only for next_season leagues (avoiding 17 wasted calls on empty Weeks 2–18 during post), raise RATE to 8 calls/sec (480/min vs. Sleeper's 1,000/min guideline) with ThreadPoolExecutor(8), and scale MAX_LEAGUES to 4,000 (4,000 × 2 = 8,000 calls ≈ 16.7 min inside the 25-min cap).
 * Live shared-name collision verified (data/trades/names.json): There is a real live collision right now: Justin Jefferson (6794, WR MIN vs. 13524, LB CLE). Fixing ?pid= exact-ID matching in trades.html:1113 directly fixes Justin Jefferson's "See his trades →" link.
 * trades.html CSS grid catch (L36, L399): Both Classic (L36) and New Look (L399) hardcode a 5-column .filters grid (repeat(5, 1fr)). Adding fBb and fPpr (7 dropdowns) requires updating .filters / .filters-inline to repeat(auto-fit, minmax(120px, 1fr)) so desktop doesn't render an awkward 5 + 2 orphan row.
Corrected Write-Up for Claude Code
(Pure Trade Log crawler & trades.html fixes — touches zero model weights or pre-draft/Year 2–3 odds, keeping the playoffs pause intact. Paste after Claude resets tonight.)
Please audit and upgrade the Trade Log crawler (`scripts/trades/crawl_trades.py`, `.github/workflows/trade-log.yml`) and viewer (`trades.html`, `index.html:2160–2166`) — zero changes to model weights or pre-draft/Year 2–3 odds (playoffs pause stays intact):

### 1. Fix Offseason Renewal & Outage Trade Gaps (`scripts/trades/crawl_trades.py`, `.github/workflows/trade-log.yml`)
- **Crawl `season` + `next_season` (`str(int(season) + 1)`) during `post` / `off` / `pre` (`L94–97, 143–181`):**
  - Update `is_dynasty(lg, seasons)` to accept a set of active target seasons: `target_seasons = {season, next_season}` when `stype in ("post", "off", "pre")`, else `{season}`.
  - In discovery (`L169`), query `/user/{u}/leagues/nfl/{s}` for every `s` in `target_seasons`. Whenever a discovered `next_season` league has `lg.get("previous_league_id")` in `leagues`, mark the old league `leagues[prev]["arch"] = 1` so we immediately stop polling the pre-renewal copy.
  - **Fix cache-loss seed recovery (`L156–165`):** If `SEEDS` are from an older season after a cache eviction, keep `src = list(SEEDS)` as a fallback when `leagues` is empty so `/league/{seed}/users` still retrieves active managers and rediscovers current-season dynasty leagues automatically. Add `DEFAULT_LEAGUES`'s 4th league (League D) to `SEEDS`.
- **Smart round polling & safe budget scaling (`L33, 36, 143, 178–187`):**
  - Skip transaction polling for leagues with `v.get("arch") == 1` (renewed) or `v.get("s") not in target_seasons`.
  - For `next_season` (`v["s"] > season`) leagues, poll **only round `[1]`** (both on initial read and daily, avoiding 17 wasted calls on empty Weeks `2–18` during `post`).
  - For active `season` leagues: use `rounds` normally, and automatically include `max(1, week - 2)` during `regular` **only** if `now - v.get("r", 0) > 4 * 86400` (so multi-day outages recover missed weeks without adding 50% daily overhead).
  - Raise default `RATE` from `5` to `8` calls/sec (`480`/min, well under Sleeper's `1,000`/min limit) with `ThreadPoolExecutor(8)`, and raise `MAX_LEAGUES` from `3000` to `4000` (keeping `4,000 × 2 = 8,000` calls ≈ `16.7` min safely inside `TRADE_MINUTES = 25`; update `.github/workflows/trade-log.yml` comment and count active `target_seasons` leagues in `index.json`).

### 2. Fix Exact `pid` Filtering, Date Parsing, & Best Ball / PPR Filters (`trades.html`, `index.html:2160–2166`)
- **Exact Sleeper `pid` filter (`trades.html:1113`):** Store `pidFilter` when `?pid=` is present, filter trades by exact `a.id === pidFilter` (fixing the live **Justin Jefferson** WR `6794` vs. LB `13524` collision in `data/trades/names.json`), render a removable `Player: <Name> ×` chip in `renderChips()`, and clear `pidFilter` if the user edits `$('q')`.
- **Safe `IDX.updated` parsing (`trades.html:1048`):** Parse ISO timestamps safely whether seconds are present or omitted (`/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}Z$/.test(s) ? s.replace('Z', ':00Z') : s`).
- **Add Best Ball (`fBb`) & Scoring (`fPpr`) filters (`trades.html:36, 399, 922–928, 969–1028`):** Filter on `r.bb` (`Any format / Managed lineup / Best ball`) and `r.ppr` (`Any scoring / Full PPR / Half PPR / Standard`), update `.filters` (`L36`) and `.filters-inline` (`L399`) from `repeat(5, ...)` to `repeat(auto-fit, minmax(120px, 1fr))` so all 7 selects lay out cleanly on desktop, and pass `&qb=&tep=&size=` from `loadTradesFrame()` (`index.html:2165`) for a one-tap `"Match my league"` filter chip when embedded.

### Verification
- Add a local mock-API self-test (using `SLEEPER_BASE` against a local Python HTTP server) verifying: (a) early-renewed `next_season` leagues are discovered during `post`/`off` and poll only round `[1]`, (b) `previous_league_id` marks the old league `arch: 1`, (c) empty-state fallback recovers from an older-season seed, and (d) `trades.html?pid=6794` matches only Justin Jefferson (WR) and excludes `13524` (LB).
- Run `node tests/site/check_syntax.mjs .`, `python3 tests/site/check_data.py .` (with `SKIP_FRESH=1`), and `node tests/site/check_site.mjs .`.
- Update `NOTES.md`, commit locally, and stop for my review and explicit `push`.
### Second-Pass Audit Delta — Scouts, Projections Pipeline, Player Cards & `jan_models/PLAN.md`

#### 1. Add to Pass #2 (Safe Non-Model Bugfixes — Zero Weight/Odds Changes)
- **Scouts & Waivers (`index.html`):**
  - `SE_CACHE` (`L11470, 11485, 11496`): Key by position (`const SE_CACHE = {};`, `SE_CACHE[pos]`) to stop 30+ full recomputations per Waiver Scanner `All` render.
  - `scCuffs()` (`L8166`): Drop `.slice(0, 4)` so `"Open handcuffs"` matches `renderDepthCharts()` (`L9171–9180`).
  - `usageRedraft()` (`L8084`): Weight `u.last.xfpg` / `u.prior.xfpg` by `u.last.xg` / `u.prior.xg` (not `g`) when `ffopportunity` lags.
- **Stats / Projections Pipeline (`scripts/proj/`):**
  - `build_proj.py:403–406`: Subtract `pass_int` from `pts_ppr` for QBs in `snapshot()` (matching `index.html:12280–12282`, `R30-02`) so `projlog`, `scorecard.py`, and `build_streamers.py` all score QB INTs at `−2`. Clip `test["proj6"]` at `0` (`L330`).
  - `build_lines.py:20` & `build_proj.py:130`: May offseason schedule guard (use newest season with a played game unless `games.season.max()` Week 1 is within 14 days of UTC today).
  - `kdst_log.py:171–174`: Dedupe snapshots by `run` (fixes live duplicate in `2026-w13-kdst.json`).
  - Atomic `.tmp` + `os.replace` writes in `build_proj.py` (`L373, L424`), `build_lines.py` (`L31`), `scorecard.py` (`L317`), and `kdst_log.py` (`L173, L241`).
- **Weekly Report (`report.html:245`):** Add `Doubtful` to `HURT` (`/^(IR|PUP|NFI|Sus|Out|Doubtful)/i`) to match `write_column.py:41` (`OUTISH`).
- **Player Cards `#pmn` (`index.html:3899–4357, 12250–12254`):** *(all done: the `pmnPriorTable` labels and the Overview line earlier, the rest Dec 22 in the card audit, log at the end)*
  - `pmnSignalList()` (`L4187–4196`): Sync with Scout's `riserTag()` (`HOLD` / `WATCH` / `WAIT A GAME` / `MOSTLY PRICED` with `VG.up_priced_beat%` and column note).
  - `pmnRangeBlock()` / `frRanges()` (`L4320–4355`): Pass `p`, check `longOut(p.id, null)` (`null` ownerKey so stale manager IR slots on healthy players don't suppress the bar).
  - `pmnPriorTable()` (`L4238, 4277`): `QB` → `any of Years 1–3`; `WR/RB/TE` → `any season`.
  - Header injury pill (`L4149`): Amber for `Questionable`; `teamKey()` on Career `Tm` & Season `Opp` (`L3996, 4010`); `statsSpanOf()` `aliasKey()` fallback (`L3904`).
  - Overview `This season` (`L4352`): Show `Role Fcst` and `Week X proj` (`pj.v.toFixed(1)`) + `schedEdgeChip(p)`, and redraw open `#pmn` inside `projRerender()` (`L12250–12254`).

#### 2. Post-Week 18 Queue — `scripts/backtests/jan_models/PLAN.md` (No Live Changes Now)
- **Scout / Waivers:** Pre-register replacing `usageRedraft()` and Waiver `Usage` sort (`last-3 xFP`) with OOF Role Forecast `v2` / `v3` (`2013–2025`: OOF `v2` RB `+0.0317`, WR `+0.0258` `13/13`, TE `+0.0226`; `Joint12` RB `+0.0370`, TE `+0.0259`).
- **Projections:** Fix `build_proj.py:283–289` `vacated_target_share` / `vacated_carry_share` (inclusive expanding shares, `hist.week + 0.5`, exclude self) + returning-from-IR fallback (`L162`).
- **Weekly Report:** Test Role Forecast `v3` inside `Expect next` (`build_report.py:172`) and `bt_odds.py` (`starter_odds`).
- **Part A — Rookie Stage 1 (`y2_model.py`, `2013–2024`, keeping 14-slot `v` array `k >= 4`):**
  - `A1`: TE `pdl` + `R13` (`C ∈ {0.10, 0.05, 0.03}`) + `R15` (`k >= 8` hold).
  - `A2`: RB/TE `A25` active-snap game share (`offense_pct >= 0.25`, `0–1` scale).
  - `A3`: Smooth precision ramp `w(k) = (k - 1) / (k + τ)` (`τ ∈ {4, 6}`).
- **Part B — Rookie Stage 2 (`y2_stage2.py`, `2016–2025`):**
  - `B1`: WR `+xfp_shr` (load `ep_{s}.csv` from `RAW_DIR`).
  - `B2`: TE `+l4_ppg`.
- **Part C — Prospect Models (`2011–2024`):**
  - `C1`: WR `R42-01` full-career `early_declare` + `F2` breakout form *(if `COLS`/`FIELDS` change, sync `pmOdds` in `index.html`, `prospects.html`, `bucket-explorer.html`)*.
  - `C2`: RB `prior_pass` (median impute pre-draft, `draft_latest.json` post-draft) + `F9` (`Lab 44 N3`).
  - `C3`: QB joint ordinal cumulative-link (`M.up`/`M.safe` schema unchanged).
  - `C4`: TE `12+` binary outlier flag for dominant college `rec_yd_share` (`>= 0.25` / `0.30`).
- **Explicitly Ruled Out (Do Not Re-Run):** Draft-capital × production at RB/WR; joint ordinal at WR/TE; NFL `prior_pass` / incumbent depth at WR/TE; replacing `U`/`ppg` with `xFP/G` in Stage 1; `xFP/G` in TE Stage 2.
- ### Tiebreaker Rule — TE Stage 1 (`y2_model.py`: `lp` vs. `pdl`)
- Where earlier sections conflict on TE Stage 1 (`lp + U + A` vs. `pdl + U + A`), test **both** head-to-head on the exact `118/118` parity rebuild across the same `R13` (`C ∈ {0.30, 0.10, 0.05, 0.03}`) and `R15` (`FIRST_K ∈ {4, 6, 8, 10, 12}`) grid.
- Adopt whichever achieves the lower out-of-sample `LOCO` and walk-forward log loss with its Bonferroni-adjusted `90%` class-bootstrap CI clearing `0` (and keep outside analyst names out of tracked code/docs per Patch 123).
### Swarm Task: `kicker_drive_curve_v1` (Shadow / Offline Only — Respect Week 18 Data Lock)
- **Objective:** Prototype a matchup-aware drive-stopping distribution model for kickers (inspired by Subvertadown's Kicker Curve) to test whether modeling **expected extra drive stops per ±5-yard (10-yard) span vs. league average** improves weekly kicker MAE/log-loss over current projections—without touching live `data/*.json` or active weights during the Week 18 lock.
- **Data Inputs:** Historical `nflfastR` / `nflverse` play-by-play using verified core columns (`game_id`, `season`, `week`, `posteam`, `defteam`, `yardline_100`, `play_type`, `field_goal_attempt`, `field_goal_result`, `kick_distance`, `extra_point_result`). Verify drive-level columns (`drive`, `fixed_drive`, etc.) in the loaded parquet/CSV schema before aggregating, or derive drive endpoints from the last non-`no_play` play per `(game_id, drive)`.
- **Core Modeling Steps:**
  1. **League Baseline Drive-Endpoint Curve:** Compute baseline probability of drives ending at each yard-line band (`Punt`, `FG 20–39`, `FG 40–49`, `FG 50+`, `TD/PAT`).
  2. **Matchup Delta (`Offense + Defense`):** Fit a predictive model (passing, turnovers, 4th-down/red-zone aggressiveness, opponent stall/allow rates) to estimate **extra occurrences vs. league average** across each yard-line span—not simple historical averages.
  3. **Expected Points & Volatility Split:** Convert adjusted bucket counts into expected fantasy points (weighting 50+ yard FG bonuses and PAT floor) plus a simple floor/upside spread metric.
  4. **Out-of-Sample Evaluation:** Benchmark against current kicker projections and raw team-points baselines on held-out weeks/seasons (including Week 13's **`3.609`** post-dedup baseline) before proposing any post-Week-18 integration.
- **Guardrails:** Keep all work shadow/offline only under `scripts/backtests/` (no live model weights, no `data/*.json` overwrites, and respect `swarm/dec-updates` rules during the Week 18 lock).
### Swarm Task: `weather_dome_modifier_v1` (Shadow / Offline Only — Respect Week 18 Data Lock)
- **Objective:** Build and backtest a stadium/roof + pregame-forecast weather modifier module for weekly projections (QB, RB, WR, TE, K, D/ST) to test whether non-linear weather and dome adjustments reduce weekly projection MAE **residual to our existing baseline**—without modifying live `data/*.json` during the Week 18 lock.
- **Data Inputs:**
  - `nflverse` schedules (`game_id`, `season`, `week`, `gameday`, `gametime` [ET], `home_team`, `away_team`, `location`, `stadium`, `stadium_id`, `roof` [`dome`/`closed`/`open`/`outdoors`], `surface`, historical `temp`/`wind`).
  - Static venue `(lat, lon)` lookup table covering all 30 US stadiums + international/neutral-site venues (for `location == "Neutral"`), plus a retractable-roof status check (`open` vs. `closed`) and fixed-roof/open-side flag (SoFi Stadium).
  - Pregame hourly forecast window (kickoff to kickoff + 3h15m via NWS/Open-Meteo; historical validation via NOAA/IEM ASOS): sustained wind speed (mph; ignore gusts), precip type (`rain` vs. `snow`, using `<=34°F` / snow flag), expected accumulation (`mm` or `10:1` snow-to-liquid inches), precip probability (`%`), and temp (`°F`).
- **Prior Multipliers to Backtest (all on uniform own-average baseline; fit shrinkage weights residual to Vegas/existing projections and never stack overlapping penalties linearly):**
  1. **Dome / Closed Roof:** QB `+3.0%`, RB `+2.2%`, WR `+4.1%`, TE `0%` (`-0.3%`), K `+4.6%`, D/ST `-2.0%`.
  2. **Rain (non-freezing, `>34°F`):**
     - Pregame forecast `50%+` rain (primary live trigger): QB `-10.5%`, RB `-2.9%`, WR `-8.9%`, TE `-8.2%`.
     - Measured/accumulation tiers: Light (`>0–6 mm`: QB `-8.0%`, WR `-6.9%`, K `-4.1%`, TE `-8.3%`, RB `-3.8%` with receiving hit harder than rushing) vs. Heavy (`6 mm+`: QB `-26.6%`, WR `-20.8%`, K `-17.9%`, RB `-7.2%`, D/ST `+15.3%`).
  3. **Wind (sustained only):** `10–14 mph` (mild: `-3%` to `-4.5%` passing/K), `15–19 mph` (QB `-7.2%`, WR `-7.5%`, K `-7.2%`, D/ST `+5.3%`), `20+ mph` (QB `-12.8%`, WR `-10.9%`, K `-13.3%`, RB neutral; cap TE penalty near WR unless OOS proves otherwise).
  4. **Snow:** Light (`<0.5"`: RB `+8.7%`, K `-10.4%`, passing neutral) vs. Heavy (`0.5"+`: RB `+6.4%`, QB `-25.1%`, WR `-15.0%`, TE `-31.9%`, K `-33.0%`). *Note: sportsbooks historically over-lower snow totals by ~2.1 pts—check for over-penalization if Vegas totals are already an input.*
  5. **Cold (dry):** `21–39°F` (K `-7.7%`, offense near-neutral/RB `+3.6%`); `<=20°F` (QB `-17.9%`, WR `-14.7%`, K `-13.2%`).
- **Evaluation & Guardrails:** Keep all work shadow/offline under `scripts/backtests/` (respect `swarm/dec-updates` and Week 18 lock). Evaluate strictly out-of-sample (walk-forward / held-out weeks) against current weekly projection MAE—including testing whether shrinking raw multipliers (e.g., `0.25x–1.0x`) avoids double-counting Vegas totals.
- ### Swarm Batch: `oss_keepers_v1` (Shadow / Offline Only — Respect Week 18 Data Lock)
- **Guardrails:** Respect `swarm/dec-updates` and the Week 18 lock. Do **not** modify live model weights or overwrite `data/*.json` before Week 18. Keep all model experiments under `scripts/backtests/oss_keepers/` and log input hash, split definition, and positional MAE / within-±3 / Start-Sit accuracy.

1. **`test_asof_leakage_audit` (CI Unit Test — Safe to Ship Now)**
   - **Target:** `scripts/proj/build_proj.py` feature builder.
   - **Spec:** Write a pytest that selects a single historical week (e.g., 50 players in one week so cross-player `sched_edge` doesn't cross-contaminate across weeks), perturbs target-week stats (`ppr`, `xfp`, `targets`, `carries`, `snaps`, etc.), re-runs feature generation, and asserts `max_abs_diff == 0.0` on target-week features.
   - **Pass criterion:** `0` leakage or index-alignment failures across QB/RB/WR/TE.

2. **`shadow_blend_3way_rf_v1` (Weekly Projections — Post-Week-18 Candidate)**
   - **Motivation:** On the leak-free box-score core (`2024–2026`), a 3-way `Ridge(alpha=50) + HGB + RandomForestRegressor` blend beat `Champ_50_50` (`4.7626` vs. `4.7689` MAE; `41.42%` vs. `41.18%` within ±3), with the largest gains at QB (`6.3209` vs. `6.3441`) and WR (`4.7968` vs. `4.8033`).
   - **Spec:** Re-run walk-forward (`2022–2026`) on the **full** `build_proj.py` feature set (including Vegas implied totals, `is_dome`, vacated target/carry shares, and `questionable`) comparing `50/50 Ridge+HGB`, `1/3 Ridge+HGB+RF`, and per-position weights (e.g., higher tree weight on QB). Also check Sleeper-blended MAE and Start/Sit tier accuracy.
   - **Pass criterion:** Beats current shipped `50/50` on both standalone MAE and Sleeper-blended MAE across held-out seasons without hurting bias or runtime budget in `proj-refresh.yml`.

3. **`shadow_residual_quantile_bands_v1` (Floor/Ceiling UI Bands — Post-Week-18)**
   - **Motivation:** Empirical positional validation-residual quantiles (2024 → 2025–2026) hit within ~1.5% of nominal 70% coverage on RB (`68.7%`), WR (`69.1%`), and TE (`68.3%`), while QB ran narrow (`62.6%`).
   - **Spec:** Compute out-of-sample positional residual quantiles (`15th/85th` and `20th/80th`) from full `build_proj.py` walk-forward residuals—using a **2+ season rolling window for QB** to stabilize coverage—and export a lightweight lookup artifact for Start/Sit floor/ceiling display.
   - **Pass criterion:** Empirical OOS coverage within ±3% of nominal across all four positions (including QB).

4. **`startsit_policy_gate_v1` (3-State Start/Sit UI Policy — Post-Week-18)**
   - **Motivation:** Routing close decision-tier pairs (`margin < 1.0` pt) to `REVIEW` lifted clean `RECOMMEND` accuracy from `55.30%` to `57.98%` while still recommending `60.9%` of pairs (`1.5` pts → `59.45%` / `45.6%`).
   - **Spec:** Prototype a pure 3-state Start/Sit policy (`RECOMMEND` / `REVIEW` / `HOLD`):
     - `HOLD`: Missing kickoff time, unverified injury status, or invalid evidence (no threshold overrides).
     - `REVIEW`: Valid inputs with projection gap `< 1.0` pt (default; test `1.0` vs. `1.5` on full Vegas+Sleeper blend) — surface residual floor/ceiling bands instead of a forced pick.
     - `RECOMMEND`: Valid inputs with projection gap `>=` threshold.
   - **Pass criterion:** Higher Start/Sit accuracy on `RECOMMEND` calls on the full Sleeper-blended projections without over-flagging genuine edges.

- **Dropped (Do Not Re-Run):**
  - 8 extra lagged volatility/trend/EPA/route features (`ppr_vol_l6`, `xfp_vol_l6`, `ppr_trend`, `snap_trend`, `eff_over_exp`, `epa_ew`, `rt_l4`, `rt_ew`) — degraded MAE (`4.7731` vs. `4.7689`) and within-±3 (`40.87%` vs. `41.18%`).
  - Bloated 20-feature pre-draft `up == 1` classifiers (`HGB_clf`, `RF_clf`, `LogReg`) — failed to beat lean `log_pick` on `2011–2024` leave-one-class-out WR/TE backtests.
### Swarm Task: `weather_dome_modifier_v1` (Shadow / Offline Only — Respect Week 18 Data Lock)
- **Objective:** Test a lean, non-linear precipitation & extreme-weather modifier **residual to our existing Vegas-anchored `build_proj.py` baseline** (which already includes `is_dome` and already dropped raw continuous `wind`/`temp`). Do **not** modify live `data/*.json` or weights during the Week 18 lock.
- **Data Inputs:**
  - `nflverse` schedules (`game_id`, `season`, `week`, `gameday`, `gametime` [ET], `location`, `stadium`, `stadium_id`, `roof`) + static `(lat, lon)` lookup table covering all US stadiums and neutral/international sites, plus retractable-roof status (`open`/`closed`) and SoFi fixed-roof/open-side flag.
  - **Open-Meteo Forecast API** (live) and **Open-Meteo Historical Forecast / Previous Runs APIs** (backtest, kickoff to kickoff + 3h15m): hourly `precipitation_probability`, `rain`, `snowfall`, `temperature_2m`, and sustained `wind_speed_10m` (ignore gusts).
- **Phase 1 — Highest-ROI Residual Tests (Run First):**
  1. **Pregame Rain Flag (`>=50%` precip prob, `>34°F`, non-snow):** Fit shrinkage weights (`0.25x–1.0x`) residual to `build_proj.py` + Vegas totals for QB, WR, TE, K, and pass-catching RBs (plus D/ST boost only on heavy rain `>=6 mm`).
  2. **Snow RB & Kicker Adjustment (`<=34°F` + snow flag):** Prevent Vegas-driven total drops from wrongly downgrading RBs (snow boosts RB scoring), while applying kicker downgrades for light (`<0.5"`) and heavy (`>=0.5"`) snow.
  3. **Kicker Cold/Snow Hook (`kicker_drive_curve_v1`):** Feed dry cold (`21–39°F` and `<=20°F`), snow, and `20+` mph sustained wind directly into kicker FG-range conversion rates rather than skill-player baselines.
- **Phase 2 — UI & Policy Integration (`startsit_policy_gate_v1`):**
  - Surface a **Severe Weather Flag** (heavy rain `>=6 mm`, heavy snow `>=0.5"`, sustained wind `>=20 mph`, or `<=20°F`) inside the `1.0`-pt `REVIEW` Start/Sit band as a tiebreaker—do **not** apply continuous wind/temp curves to normal outdoor games.
- **Guardrails & Pass Criterion:** Keep all code under `scripts/backtests/`. Must reduce out-of-sample MAE on **both** standalone `build_proj.py` and Sleeper-blended projections (or kicker MAE vs. `3.609` baseline) without degrading clean-weather bias.
- ### Swarm Task: `player_props_devig_v1` (Logger Now / Shadow Backtest in Jan — Respect Week 18 Data Lock)
- **Objective:** Log weekly pre-kickoff NFL player props, de-vig them with `shin` into prop-implied PPR projections, and test whether adding prop-implied PPR as a feature or third blend component (with `build_proj.py` + Sleeper) reduces weekly MAE and improves Start/Sit accuracy. Do **not** alter live `data/proj.json` or weights before Week 18.
- **Phase 1 — Weekly Snapshot Logger (Safe to Run Weeks 15–18):**
  - Add `scripts/proj/fetch_props.py` (triggered by a GitHub Action on Sunday morning ~11:00 AM CT, using an API key stored in GitHub Secrets—start on The Odds API free 500-credit tier or PropLine free tier).
  - Pull main lines for `player_pass_yds`, `player_pass_tds`, `player_rush_yds`, `player_reception_yds`, `player_receptions`, and `player_anytime_td` across major US books (DraftKings, FanDuel, BetMGM, Pinnacle/Circa when available).
  - Save raw + de-vigged consensus snapshots to `data/propslog/<season>-w<week>.json` mapped to `gsis_id` / `sleeper_id` via `db_playerids.csv`.
- **Phase 2 — De-Vigging & Prop-Implied PPR (`scripts/backtests/props_lab/`):**
  - Use `shin.calculate_implied_probabilities()` to strip vig on two-way Over/Under lines (adjusting median line for asymmetric juice) and Anytime TD odds.
  - Convert consensus fair lines into `prop_implied_ppr` (and `prop_implied_qb6`) per player-week; handle missing props gracefully (fallback to `build_proj.py` + Sleeper when a player has no posted line).
- **Phase 3 — Out-of-Sample Evaluation (January Lab):**
  - Benchmark `prop_implied_ppr` standalone and blended (`ours + Sleeper + props`) on logged 2026 weeks (plus PropLine/Odds API 2026 archive if pulled) against `data/proj-scorecard.json` MAE and Start/Sit decision-tier accuracy.
- **Guardrails:** Keep API keys strictly in GitHub Secrets; fail soft if quota is exhausted or API is down (never block `proj-refresh.yml`); zero changes to live weights during Week 18 lock.
- ### Swarm Task: `player_props_devig_v1` (PropLine Free Logger Now / Shadow Backtest in Jan — Respect Week 18 Data Lock)
- **Objective:** Log pre-kickoff NFL player props weekly via **PropLine Free** (`1,000` req/day), de-vig them with `shin` into prop-implied PPR/QB6/Kicker projections, and test whether adding prop-implied projections as a third blend component (`ours + Sleeper + props`) reduces weekly MAE and improves Start/Sit accuracy. Do **not** alter live `data/proj.json` or weights before Week 18.
- **API Setup (PropLine Free):**
  - **Base URL:** `https://api.prop-line.com`
  - **Auth:** `X-API-Key: $PROPLINE_API_KEY` header (stored in GitHub Secrets; prefer header over `?apiKey=` so keys stay out of logs).
  - **Compression:** Always send `Accept-Encoding: gzip` (critical if using `urllib.request`, since raw NFL odds payloads are large and gzip ~15x smaller).
  - **Sport Key:** `football_nfl`
  - **Endpoints:**
    1. `GET /v1/sports/football_nfl/events` — fetch this week's event IDs and kickoff times (1 req).
    2. `GET /v1/sports/football_nfl/events/{event_id}/markets` — run once on first event to verify exact market keys (especially receiving yards, passing TDs, and kicking props) before hardcoding.
    3. `GET /v1/sports/football_nfl/events/{event_id}/odds?markets=...` — pull per-game player props (~16 reqs/slate; stays well under the `1,000`/day hard cap that resets at `00:00 UTC`).
  - **Target Market Keys:** `player_pass_yds`, `player_rush_yds`, `player_receptions`, `player_anytime_td`, plus verified keys from `/markets` for passing TDs, receiving yards, interceptions, and kicking (`Field Goals Made` / `Kicking Points` — feeds `kicker_drive_curve_v1`).
  - **Quota & Error Guardrails:** Log `X-Daily-Used` / `X-Daily-Remaining` headers; honor `Retry-After` on `429`; fail soft on timeout/quota exhaustion so `proj-refresh.yml` never breaks.
- **Phase 1 — Weekly Snapshot Logger (Safe to Ship Weeks 15–18):**
  - Add `scripts/proj/fetch_props.py` (scheduled Thu/Sat/Sun pre-kickoff alongside `proj-refresh.yml`, or Sunday 11:00 AM CT minimum).
  - Map player names to `gsis_id` / `sleeper_id` via `db_playerids.csv` (log unmatched names cleanly).
  - Write raw + de-vigged consensus snapshots to `data/propslog/<season>-w<week>.json`.
- **Phase 2 — De-Vigging & Prop-Implied PPR (`scripts/backtests/props_lab/`):**
  - Strip vig with `shin.calculate_implied_probabilities()` on two-way Over/Under lines (adjusting median line for asymmetric juice) and Anytime TD odds (prioritizing sharp/consensus books like Pinnacle, DraftKings, FanDuel, BetMGM).
  - Convert consensus fair lines into `prop_implied_ppr`, `prop_implied_qb6`, and `prop_implied_k`; fall back cleanly to `ours + Sleeper` when a player has no posted line.
- **Phase 3 — Out-of-Sample Blend Evaluation (January Lab):**
  - Grade logged Weeks 15–18 against `data/proj-scorecard.json` (and `data/kdst-scorecard.json` for kickers).
  - **Optional January Backfill Gate:** Only if Weeks 15–18 show a positive MAE or Start/Sit lift, consider 1 month of PropLine Hobby (`$9/mo`) to pull 2026 Weeks 1–14 via `/events/{id}/odds/closing` and `/events/{id}/results` to fit 2027 positional blend weights—then revert to Free (`$0`) for 2027 weekly pulls.
- **Guardrails:** API key in GitHub Secrets only; zero edits to live `data/proj.json` or production blend weights during the Week 18 lock.

### Log — `test_asof_leakage_audit` (Dec 18, `swarm/dec-updates`)
- Files: `tests/proj/check_asof_leakage.py`, `.github/workflows/proj-leakage.yml`, NOTES.md. No live code or data changed. Local run: all passed (2025 Week 10: 312 rows, 0 inputs moved; Week 11: 32 of 45 moved; injected leak caught).

### Log — PropLine prop logger (Dec 18, `swarm/dec-updates`; workflow file only on `main`)
- Files: `scripts/proj/fetch_props.py`, `tests/proj/test_fetch_props.py`, `.github/workflows/propslog.yml` (also on `main`, 5bf2380: checks out and commits only to this branch), NUMBERS N121–N127, `data/propslog/2026-w15.json.gz`. Nothing reads `data/propslog/`.
- First clean run 50290321302: status ok, 9 core markets (confirmed by the markets endpoint, 36 `player_` keys listed), 60,233 rows, 15 of 16 games (Thursday's game had already been played), 4 calls, 992 of 1,000 left; file 359,370 bytes. 21 offline tests pass. The first three runs failed on a non-ASCII character in the API key secret (fixed by the owner).

### Log — N1 2013 training start (Dec 18; on a `main` worktree, commit 4645d54 not pushed; same lines here)
- Files: `scripts/proj/build_proj.py` (`FIRST_TRAIN` 2020 → 2013), NUMBERS N1 / R1, NOTES J7 (Week 16 cutover). Evidence: Stage 2.5 lab (`swarm/proj-lab`), ours 2022–2026: 4.724 → 4.711, −0.013 [−0.021, −0.006], 4 of 5; QB −0.059. Not scored on the blend by itself.
- Checks on `main`'s builder: as-of leakage audit all passed (45 inputs). Week 15 rebuild, 440 players: mean change +0.02, mean |change| 0.27, max 1.95, 61 moved > 0.5. Build 68 s → 117 s.

### Log — post-Week 18 projections bundle, staged (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/proj/build_proj.py` (TE split, RB tier, weather hook), `scripts/proj/weather.py`, `scripts/proj/stadiums.json` (copied from the weather lab), `tests/proj/test_weather.py`, `tests/proj/check_asof_leakage.py` (now also checks the bundle inputs), `.github/workflows/weather-shadow.yml`, NUMBERS N128–N133.
- Before / after on the same Week 15 snapshot (`PROJ_BUNDLE_OFF=1` vs on, positions from `db_playerids.csv`): QB 52 of 52 identical; WR 186 of 187 identical (the one that moved is an RB in nflverse); RB 114 of 122 moved (mean −0.136, mean |change| 0.377, max 1.79); TE 98 of 108 moved (mean −0.040, mean |change| 0.151, max 0.72).
- Leakage audit on this builder: all passed, 55 inputs (45 + 10 bundle). Weather unit tests 9 / 9. Weather end to end with no network: 15 games tagged (10 outdoor failed soft, 3 domes, 2 retractable roofs unknown), projections byte-identical.
- WR rain (N133) stays shadow: it passed on the near-realized historical forecast, not on the day-ahead forecast. Apply only with `PROJ_WEATHER_WR=1` after a decision.
- Where I'd look hardest for my own error: (1) the RB tier ranks the target week among projected players while the lab ranked among players who played, so a late scratch not on the injury report holds a tier slot live but not in the lab; (2) the TE split trains `c_rushrest = ppr − c_rec`, which assumes nflverse's `fantasy_points_ppr` matches the component formula (2-pt conversions and fumbles fall in the rest term, as in the lab); (3) the weather log hasn't seen a real Open-Meteo response yet: the first dry run is the check of the window and units.

### Log — weather log per-game upsert (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/proj/weather.py` (`merge_log`), `scripts/proj/build_proj.py` (log write), `tests/proj/test_weather.py` (+6 tests, 15 total; 35 in tests/proj). Before this, each dry run rewrote the week's file, so Sunday's run would have erased Saturday's pre-kickoff forecasts.
- Rules: a game is replaced only before its kickoff and never by a failed fetch; games and WRs not in the new run stay; up to 12 runs listed. End to end on the committed Week 15 log with every fetch failing (no network here): 15 games kept, 13 ok and 2 roof unknown, 176 WRs, 2 runs.

### Log — predraft combine join, the `no_forty` root cause (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/predraft/build.py` (combine filter: WR / RB / TE, or a drafted player's pfr id), `tests/predraft/check_combine_join.py`, NOTES (combine join entry). No `data/` change: `data/predraft_dataset.csv` and the models wait for the January rebuild.
- Check on the real nflverse files, build.py's own pool code: all 11 (Marecic, Sherman, Chapas, Havili, Ewing, Bohanon, Bawden, Clay, Rodriguez, Dunsmore, Travis Hunter) now have combine = 1 and a weight; 9 have a forty (Bawden and Hunter didn't run); pool size unchanged; only those 11 rows change; no undrafted off-position rows; the old filter fails the check.
- Where I'd look hardest for my own error: the match is by pfr id only, so a drafted player whose pfr id differs between the draft and combine files still misses (the Dec 17 pass counted 28 TEs with no combine row by pfr id, not hand-checked).

### Log — weekly ranges and the Projections drawer (Dec 18, `swarm/dec-updates`, not pushed; owner's choices Dec 18)
- Files: `scripts/proj/ranges.py` (new), `scripts/proj/build_proj.py` (one `predict_ppr` recipe for the live number and the 2021+ history; `ppr_sd`, `td_dep`; Sleeper fetched once; `build_ranges`; proj.json `r`, `r_info`, `wx`; carried players keep their ranges), `index.html` (the drawer), `tests/proj/test_ranges.py`, `tests/site/check_proj_ranges.mjs`, `tests/proj/check_asof_leakage.py` (now 57 inputs), NUMBERS N134–N137, NOTES Audit status (Stats row).
- Methods (Stage 3 blend rerun): QB / RB / WR `qgbm_swap`; TE flat (qgbm_swap didn't pass for TEs; owner's choice); K flat; D/ST scaled. Full PPR only: the drawer hides them, with the reason, where the league scores differently (QBs: passing keys too; RB / WR / TE ignore passing keys; K / D/ST keys ignored; K: standard kicker scoring).
- Week 15 build here (no Sleeper, so centred on ours): 440 players, history 2021–2025 26,414 rows, ranges 118 s. 2025 check (fit on 2021–2024, centred on ours), below P20 / above P80: QB 24% / 21%, RB 20% / 20%, WR 22% / 19%, TE 19% / 20%. K band × 0.49 / 0.97 / 1.50; D/ST z −1.76 / −0.28 / +1.73. **Corrected Dec 18 (later):** these were fit on 1999–2015 only, not 1999–2025: `data/stats` has no D/ST rows for 2016–2025 and the first version skipped every team-week without one. Fixed: K now 1999–2025 (12,192 kicker-weeks, × 0.49 / 0.95 / 1.49); D/ST stays 1999–2015 (7,579 rows), recorded in `r_info.kdst`.
- Checks: Python unit tests 41 / 41; drawer 24 / 24 at 1280 and 390 (incl. the first version's scoring rule, which hid ranges in every synced league, injected and caught); leakage audit all passed (57 inputs); syntax 22 / 22 scripts; `check_site.mjs` offline: only Glass layer order fails, the same on the commit before (no styles load here).
- Where I'd look hardest for my own error: (1) QB below P20 was 24% on 2025, outside the lab's 17–23% bar (one season, centred on ours, not the blend); (2) the history comes from the live recipe (2013 start, TE split, RB tier) where the lab's came from a 2020 start without them, so `qgbm_swap` wasn't scored on exactly this recipe; (3) when Sleeper is down at build time the ranges centre on ours, not the shown number (the drawer then says Proj has moved); (4) the build's runtime with ranges wasn't measured on an idle machine (14 min here with tests sharing 2 cores; the ranges step alone 118 s).

### Log — kicker accuracy backtest (Dec 18, `swarm/dec-updates`, shadow, not pushed)
- Files: `scripts/backtests/k_accuracy/run_k_accuracy.py`, `out/k_accuracy_out.txt`, `out/k_accuracy_weeks_A.csv`, `out/k_accuracy_weeks_B.csv`. Nothing live changes.
- Live K model (`kdst_log.ours()`, walk-forward) vs Vegas implied total, 2002–2026 Wk 14 (377 weeks, Weeks 3+), and vs Sleeper where saved (2022–2025 archive + 2026 Wks 13–14: 66 weeks). Standard kicker scoring.
- vs Sleeper (66 weeks): Gap 3yr −5.5 [−8.4, −2.4], Gap 17wk −6.1 [−9.2, −2.9], Spearman +0.045 [+0.016, +0.076]: ours better; MAE, Pearson, Top-10 no clear difference. vs Vegas, 2022–26 (76 weeks): Gap −3.1, Spearman +0.028 better, MAE +0.033 worse; every season 2002–26: no clear difference except MAE +0.012 (worse).
- Where I'd look hardest for my own error: (1) Vegas MAE depends on my straight-line points conversion (rank measures don't); (2) the slot averages use every kicker who scored that week, but projected ranks are within each table's rows, as FantasyPros' method ranks within its own pool; (3) ours uses the closing line from games.csv, the live model uses the line on the run day, so live ours may be slightly worse than here; (4) the 2026 Sleeper part is 2 weeks.

### Log — FantasyPros K / D/ST rankings logger (Dec 18, `swarm/dec-updates`, shadow, not pushed)
- Files: `scripts/proj/fetch_fp_ecr.py`, `tests/proj/test_fetch_fp_ecr.py` (6 tests), `.github/workflows/ecrlog.yml` (needs a copy on `main` for its crons), `data/ecrlog/2026-w15.json` (first pull, 64 rows). Owner: for comparison only, not shown on the page.
- Rules: K and D/ST only; a team's best-ranked kicker (BAL and NYG each list two); a row is replaced only before its kickoff; week from the nflverse schedule (the branch's `data/proj.json` can lag main's).
- Where I'd look hardest for my own error: DynastyProcess scrapes once a day, so a Sunday-morning run may log a ranking from the day before (its `scrape_date` is saved with each row).

### Log — FantasyPros accuracy lab, all positions; ECR logger widened (Dec 18, `swarm/dec-updates`, shadow, not pushed)
- Files: `scripts/backtests/fp_accuracy/{dump_ours.py, run_fp_accuracy.py, out/}`; `scripts/proj/fetch_fp_ecr.py` and `ecrlog.yml` now log QB / RB / WR / TE / K / D/ST (Week 15: 575 rows); `scripts/proj/ranges.py` (K / D/ST constants fix above).
- FantasyPros: DynastyProcess's archive of FantasyPros' weekly position rankings (Friday scrapes, 2021–2026, teams already played left out). Ours: the live recipe's out-of-sample projections (`dump_ours.py`, each season from the seasons before; 2026 from 2025 and earlier only). Rows: players FantasyPros ranked that we projected and that played, Weeks 3+.
- Ours alone vs FantasyPros, 2021–2026 (86 weeks): worse at QB (Gap +3.7, Spearman −0.025, top-12 −0.39 pts) and WR (Gap +6.3, Spearman −0.014); RB and TE level on Gap, slightly worse on Spearman; K level; D/ST (2026, 12 weeks) better (Spearman +0.080, top-12 +0.39).
- The blend (what the page shows) vs FantasyPros, 2022–2025 (59 weeks): RB better (Gap −3.6, Spearman +0.017), TE better on Gap (−2.5), QB and WR level; overall level on Gap, Spearman +0.006.
- Where I'd look hardest for my own error: (1) the rows are FantasyPros' ranked players, about 63% of whom we matched (the rest didn't play or we didn't project them); (2) FantasyPros' Friday ranking is a day or two before lock, our live Thursday build earlier and our Sunday build later; (3) QB rankings are scored in PPR here, FantasyPros' QB page is standard (the same for nearly every QB); (4) D/ST has no gap and only 12 weeks.

### Log — D/ST 2016–2025 backfill and the prop-implied points module (Dec 18, `swarm/dec-updates`, not pushed)
- **D/ST backfill.** Why missing: build_stats.py added the `def` block after the 2016–2025 files were final, and it never rewrites a final season without `--rebuild`. `scripts/backfill_def.py` runs build_stats.py's own `build_def()` (loaded from its source) and adds only the `def` key. Parity first: rebuilt 2026 (416 team-games, Weeks 1–14) and 2015 (512) match the files exactly, 0 rows differ. Then 2016–2025 written (512 a season 2016–2020, 544 2021–2025, 542 in 2022: the cancelled game); every other key of those files unchanged. `check_data.py`: no failures but the branch's stale KTC / depth copies.
- **D/ST range band** now 1999–2025 (12,219 team-weeks): z −1.73 / −0.27 / +1.75. **D/ST vs FantasyPros**, 2021–2026, 86 weeks: Gap −2.4 [−4.5, −0.3], Spearman +0.029 [+0.013, +0.044], top-12 +0.19 [+0.04, +0.33]: ours better on all three, Spearman higher in all 6 seasons.
- **Props.** `scripts/proj/props_implied.py` (Shin de-vig; one-way prices filled to the book's overround then Shin; Poisson counts, Normal yards / kicking points with fitted spreads; anytime TD −ln(1 − p); PPR, QB6 from build_proj.py's QB6, K), 15 tests. `fetch_props.py` now keeps Yes / No prices (the compact layout dropped them: ~6,600 Week 15 Anytime TD rows lost their price); old rows padded. Smoke test, Week 15 (`scripts/backtests/props_lab/`): 464 players priced, 437 matched; complete QB 29, RB 53, WR 92, TE 47, K 25; mean |props − ours| QB 1.38, RB 1.66, WR 1.50, TE 0.99, K 1.28; vs FantasyPros 0.83 / 1.22 / 1.26 / 0.76 / 0.90; correlation with ours 0.950 (241 players); nothing outside 0–60.
- Where I'd look hardest for my own error: (1) the yardage means assume a Normal with my fitted spread; a skewed stat (rushing) may sit a little off; (2) one-way fills assume the book's usual margin, which overstates the long side on near-certain prices (a −100,000 Yes comes out at 0.974); (3) fumbles and 2-point conversions have no market, so implied points run slightly low; (4) Week 15's Anytime TD only has books that posted Over 0.5.

### Log — January pre-work: Gate 1 diff, Gate 2 ranges on the blend, P3 / Lab F PLAN (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/backtests/jan_prework/{lab_variants.py, gate2_range_blend.py, PLAN.md, out/gate2_range_blend.txt}`. Gate 1's `stats_audit.diff` (index.html + the projection / range builders vs the merge base 6539c9e) was sent to the owner, not committed.
- Gate 2 (production ranges.py, live recipe's out-of-sample history, centred on the blend, 2022–2025, 21,108 rows): below P20 / above P80 — QB 22.3% / 20.1% (pass; 2025 26% below; low third 31% below), RB 18.6% / 20.2% (pass), WR 20.0% / 21.2% (pass), TE 17.5% / **24.0% (fails the upper tail, every season 24–25%)**. Mean pinball vs flat: QB −0.074, RB −0.044, WR −0.032, TE 0 (TE is flat).
- P3 and Lab F: PLAN only, not run (owner). The variant run started earlier was stopped after `base`; no variant result exists.
- Where I'd look hardest for my own error: Gate 2's training rows are 2021 on, so 2022 is scored from one season of range history (the live fit uses 2021 to last season, the same rule).

### Log — Gate 1 cleanups, D/ST range drawer, January variant labs (Dec 18, `swarm/dec-updates`, not pushed)
- **0d2828d (Gate 1 cleanups):** index.html `projScSkip`, check_proj_ranges.mjs, ranges.py (`finally`), NOTES. 27/27.
- **4d11e1e (D/ST drawer):** index.html (`dstRangeHtml`, `PROJ_SC_DEF`, Schedule Edge → D/ST detail without a sync), check_proj_ranges.mjs section 7, NOTES Audit status. 40/40 at 1280 and 390; syntax 22/22. Diff for Gemini: `dst_drawer.diff`.
- **Backtests (this commit; nothing wired, `scripts/proj/` unchanged):** `scripts/backtests/jan_prework/{lab_variants.py (R2, M3_rf), score_variants.py, lab_f.py, kdst_labf.py, r3_pool.py, startsit_gate.py, gate2_range_blend.py (TE methods), out/*}`, `scripts/backtests/role_util_lab/`. Ours MAE base 4.7005 (2022–2026, 25,131 player-weeks, training from 2013); blend 4.5720.
  - Pass the bar: P1 × 0.75 (−0.0037), R4 alpha 10 (−0.0011), R2 last 3 → 2 (−0.0042). All under 0.1% of the miss; owner's call.
  - Fail: P3 (all 4), P2, P1 × 1.25, R4 leaf / ridge share / alpha 200, R2 l4 → 6 and career 8, 3-model blend (ours −0.0028 range crosses 0, blend +0.0012), Lab F (K +0.0034, D/ST +0.0012), Role utilization (12 of 12 position × family fail).
  - R3: 4 weeks misses 1,792 played games (186 at 10+ PPR) 2021–2025; 6 weeks 1,382 for +21 extra projections a week. Start / sit: under 1.0 point 52.3% right, 1.0+ 60.1%.
  - TE Gate 2: qgbm_swap 17.8% / 21.3% passes (2023 16% below); flat and scaled fail. Not switched.
- Checks: Python tests 62 passed; leakage audit all passed; Lab F parity (shadow copy default = live kdst_log.py, 106 weeks), Weeks 9+ unchanged, no-last-season team keeps base, non-degenerate; Role lab id join 1.0.
- Where I'd look hardest for my own error: (1) the three passes are tiny and sit inside a 10-variant family run once; a January rerun on 2026 Weeks 15–18 should confirm before any ships. (2) R2 patches keep the column names (`_l3` now holds 2 games), so a later reader of the dump must not trust the names. (3) The Role lab's current model (UTIL_W2) was fit on 2016–2025, so its 2021–2025 score is partly in-sample; the walk-forward control is the fair yardstick and every family lost to it too. (4) R3 counts a player's game as "missed" from the stats files' rows; a player listed with zero snaps isn't a game.

### Log — Stats follow-ups after Gemini's confirmation pass (Dec 18, `swarm/dec-updates`)
- Pushed 0d2828d, 4d11e1e, 3af8791 (owner's push). Gemini confirmed 0d2828d; 4d11e1e confirmed with one fix.
- Follow-up: index.html `projRerender` re-renders Schedule Edge for K **and D/ST** (a drawer opened before proj.json loaded stayed on "Loading the range…"); check_proj_ranges.mjs adds the case (fails on the old line, 43/43 now). TE ranges `flat` → `qgbm_swap`: ranges.py `FLAT_POS = set()`, build_proj.py `r_info.method`, test_ranges.py (TE uses the quantile model), NUMBERS N136. Python tests 62 passed; syntax 22/22.
- Where I'd look hardest for my own error: TE's Gate 2 pass is pooled; 2023 alone was 16% below P20 (bar 17–23%), so watch TE's lower tail in January's 2026 check.

### Log — Props id match, R59 start / sit words, roof lab, January 10 graders (Dec 18, `swarm/dec-updates`, not pushed)
- **Props id match (props_implied.py):** `id_index` (db_playerids + data/sleeper-names.json, current team kept), `match_player` (canonical first names N143, hyphenated surnames, "J.Michael" initials, one unique fuzzy spelling at 0.92 for fantasy markets only, never a known defender), `team_defense`. Week 15: 272 / 273 players with a fantasy market matched (old rule 230); 60 D/ST spellings -> 30 teams; the anytime-TD-only misses are defenders (75 known). Tests: test_props_implied.py +8; `tests/proj/check_props_match.py` (exits 1 under 98%).
- **R59** (`jan_prework/startsit_words.py`): words calibrated (52.0 -> 52.0, 56.0 -> 56.5, 60.4 -> 60.4, 73.3 -> 72.9); cutoffs hold for RB / WR / TE, QB reads one word too sure (needs 1.13 / 2.27 / 3.74 pts). index.html unchanged.
- **Roof lab** (`jan_prework/lab_roof.py`, owner's Jason Sanders question): crediting retractable roofs (closed share, always closed, even the as-played oracle) doesn't pass: MAE +0.0001 / +0.0011 / +0.0015, Spearman +0.005. NUMBERS N144. Nothing changed.
- **January 10 graders** (`scripts/backtests/jan_grade/{grade_props.py, grade_rain.py, run_jan10.sh}`, tests/proj/test_jan_graders.py 12 tests incl. late props / late snapshot / Out / not final / missing box score / failed and late forecast). One command: `bash scripts/backtests/jan_grade/run_jan10.sh RAW_DIR`.
- NOTES: Stats row done (0d2828d, 4d11e1e, ed82ff4 confirmed by Gemini).
- Checks: Python tests 82 passed; syntax 22/22; check_proj_ranges 43/43; check_kdst 40 + 4 "tailwind is not defined" (the sandbox blocks cdn.tailwindcss.com; index.html unchanged in this batch); leakage audit all passed.
- Where I'd look hardest for my own error: (1) the nickname list is fit to one week's misses; a nickname that's really two names (andy = Andrew or Andres) could merge two players, which only the market-position and team tiebreaks guard; (2) R59's season bootstrap has 4 seasons, so QB's range is rough; (3) the graders have run only on synthetic data and Weeks 13-14 (no props or ECR then), so their first real run is January 10.

### Log — J2 / J4 / J11 staged, B2S migration plan, Trade Log diff (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/age/nextyear_lib.py` (new: season table, the WR formula's fit in raw units, held-out / walk-forward / season-bootstrap helpers, games-left shrink), `scripts/age/next_year_qb.py` (new, J11; `--check` and `--write`), `scripts/backtests/jan_age/{PLAN.md, jan_age_lab.py}` (J2 A / B, J4 B2), `scripts/backtests/b2s_migration/PLAN.md`, `tests/age/{test_next_year.py, test_jan_age_lab.py}` (13 tests), NUMBERS N145, NOTES (J-list pointer, Trade Log audit row).
- No scoring: both scripts exit until the 2026 regular season is final (tested). `next_year_wr.py` unchanged. P-04 and the hit-rate models untouched (owner).
- Trade Log: `trade_log_audit.diff` (9cd3ccc~1 .. HEAD, the five Trade Log files, 419 lines) for Gemini; check_trades 22/22, check_trades_page 7/7.
- Where I'd look hardest for my own error: (1) the games-left shrink's target (last season's PPG, else the training mean) is my reading of NOTES J2; Gemini's workshop script isn't in the repo; (2) the J4 table baseline uses today's cell layout, so J1's January recount could change it; (3) the B2S plan's rule 3 compares targets that differ (Years 1-3 vs any season), so it reports rather than gates.
- Follow-up (Dec 18): Gemini confirmed the Trade Log diff (NOTES row done) and the J2 shrink's target (jan_age/PLAN.md). B2S PLAN.md scope settled: WR / RB / TE (QB out: its targets are Years 1-3 best single season, `max(y3)` in qb_model.py, not B2S), pre-draft and Year 2-3 models, TE ladder 8-18 at 1.5 PPR, tiers on 14+ B2S at all three. Docs only.

### Log — owner's four calls filed, QB start / sit divisor, J1 / J6 / J14 / J17 staged (Dec 18, `swarm/dec-updates`, not pushed)
- UI commit: index.html `muCall` QB-vs-QB gap / 11.2 (RB / WR / TE and mixed pairs unchanged), its comment, How it works, a change-log line; check_proj_ranges section 8 (48/48; fails 2 on the old page). Diff: `qb_startsit.diff`. NUMBERS N142.
- Rules filed: J11 tiebreak (jan_age/PLAN.md, next_year_qb.py prints the pick); P1 / R4 / R2 January confirmation + `COMBO_P1R4R2` variant (jan_prework/PLAN.md, lab_variants.py); TE lower-tail check.
- J1 `scripts/age/build_sell_table.py`: parity on 2015-2024 PASSED (every cell, all three medians); 2000-2024 dry run moves RB's median 14.9 → 15.4 and TE's 14.4 → 14.2 (the split is derived). ageCurves not reproducible by a recount (kept by hand). N146, R60.
- J6 `jan_prework/j6_blend_weight.py`: report in out/j6_blend_weight.txt (N6).
- J14 `scripts/backtests/j14_signals/audit.py`: dry run to Dec 16 clean; values withheld before Jan 11. (The first dry run, before the withholding was added, printed interim values to Dec 16 on my screen only; they weren't recorded or used.)
- J17 `scripts/backtests/j17_role_refit/refit.py`: chain reproduces UTIL_W2 from the site's UTIL_W exactly and Q's vertex −22.7; cap p95 = 15.87 (N147).
- Tests: tests/age 26 (sell table 3, J14 5, J17 5 new), check_proj_ranges 48/48, syntax 22/22.
- Where I'd look hardest for my own error: (1) the QB divisor was set on the same pairs that showed the problem; (2) J14's peer rule leaves most SELL NOW players ungraded, which the owner may want to widen before Jan 11, never after; (3) the sell table's band edges and pooling are still unsourced (R60).
- Follow-up (Dec 18): Gemini confirmed b99ec38 (League tab row done); J6 weights kept (owner); J14 adds a 50% fallback window for SELL NOW / SELL WINDOW, reported beside the 35% primary grade (picked on peer counts only, before Jan 11), with a test.

### Log — J13 / J3 / J7 / J5 staged (Dec 18, `swarm/dec-updates`, not pushed)
- Files: `scripts/backtests/j13_rb_odds/{j13.py, j13_candidate.json, j13_out.txt}`, `scripts/backtests/jan_age/j3_missed_season.py`, `scripts/backtests/jan_prework/{j7_betting_line.py, j5_injury_cuts.py}`, tests `tests/age/test_j7_j13.py` + J3 cases in `test_jan_age_lab.py` (age suite 36). NOTES J-list entry; NUMBERS N43.
- Step 0s: J13 reproduces write_column.py's RB odds exactly; J3 reproduces lab 50 Part D on 2011-2024. J7 and J5 read live logs (Weeks 13-14 graded; 2 prediction snapshots).
- Where I'd look hardest for my own error: (1) J13's candidate weights shift between x1 and x2 once td is in (collinear inputs), so read its gain, not its weights; (2) J7's verdict needs all five weeks, and Weeks 16-17 run on the 2013-trained projection; (3) J5's played-again outcome counts any regular-season game after the snapshot, including a one-snap return.
- D/ST lab (Dec 18, scripts/backtests/dst_lab/, PLAN.md committed first in b07b6f8): QB rates, SOS, pace, weather all fail against a refit of the live projection (4,544 team-games 2017-2026); nothing changed.
- J10 (Dec 18, scripts/backtests/j10_strong_role/, plan a1e1b68 first): split verdict on 2016-2025 (newcomers +1.77, jumps +0.72, difference +1.05, 8 of 10); 2026 check in the runbook; no page change yet.

### Log — J5 log columns + Projections D/ST view (Dec 18, `swarm/dec-updates`, not pushed)
- 460d87f (J5): `index.html` strategyTagMap carries `rdvMed` (RDV_MED) on the map (a property, not an entry, so the tags
  don't change); `scripts/log/page_log.mjs` appends `rdv` and `rdv_med` to each tag row (new last columns; j5_injury_cuts.py
  reads by name, check_data.py only reads the newest file's date). `tests/site/check_chart.mjs`: new J5 check fails on the
  old page and passes on the new one; its other 3 failures (Tier Grid, phone list, "tailwind is not defined") fail the same
  way on the old page (this sandbox blocks the Tailwind CDN).
- Projections D/ST (owner's question on League C): a D/ST pill on Stats → Projections; `projDstRows` uses `dstProjector` in
  `defScoringNow()` scoring (one row per team playing the week, floored at 0 like Matchups); the row toggle opens Schedule
  Edge's `dstRangeHtml`; roster tags only where the league starts a D/ST; away games read "@"; the stale "D/ST projections
  are on Schedule Edge" line is gone in the D/ST view; on a phone the 8 pills sit in 2 rows of 4 (44 px taps). `loadSched`
  redraws Projections when D/ST waits on the schedule. HEAT_N DEF 24 documented in NUMBERS N91.
- Tests: check_proj_ranges 72/72 (24 new: pill click, one row per team, every number = `muTeamProjFor` (Matchups), drawer
  opens/closes, tags on/off by slot, failure injection: schedule missing; at 1280 and 390). The new checks error out on the
  old page. check_kdst: same 4 Tailwind-only failures as the old page. check_syntax clean.
- Where I'd look hardest for my own error: (1) the range harness stubs Tailwind, so the "pill fits on a phone" check
  passes without CSS; the 2-row layout was checked by screenshot with Tailwind v4's browser build, not the v3 CDN the site
  loads; (2) Slp is blank for D/ST (Sleeper's DEF projections aren't fetched), so Proj = Ours by construction; (3) the
  league's own DEF keys come from `lg.defSc`, which only a fresh sync fills.

### Log — Schedule Edge Roster column (Dec 18, `swarm/dec-updates`, not pushed)
- Owner: "in the schedule edge section you have to click on a player to see who owns them ... add a roster column".
  `index.html` renderStream: in a synced league (D/ST / K: where the league starts one) each listed player gets his own
  line under the team and a Roster column beside it naming the fantasy team (yours in blue, FA in green, "—" for a starter
  with no id match). `sfCrew` keeps the Sleeper id of starters outside the value pool so their roster shows too. Desktop:
  Team | Roster | Rank | Avg/Matchup | (Proj), sticky offsets shifted by 9rem; phone cards: name left, team right.
  With no synced league the page is as before. The click-to-open team drawer and player cards are unchanged.
- Tests: new `tests/site/check_se_roster.mjs` 58/58 offline with a Tailwind browser build (46/46 with the layout checks
  skipped); on the page before the change 36 of 58 fail. Added to site-checks.yml (Tailwind live there).
  check_kdst 48/48 offline, check_proj_ranges 72/72, check_syntax clean.
- Where I'd look hardest for my own error: (1) the alignment checks used Tailwind v4's browser build; Actions uses the
  site's v3 CDN; (2) names now truncate at 9.5rem (full name in the tooltip); (3) the expected owners come from OWN /
  SID_OWNER, the same maps the page reads, so a wrong map would pass here.
- Follow-up (Dec 18, owner's screenshots): the Roster column moves to the right end of the table (after the weeks, as on
  Projections); the D/ST drawer's "SEA D/ST is on ..." line and the kicker drawer's roster line are gone where the column
  shows (the D/ST range stays). check_se_roster 62/62 offline with Tailwind (the new drawer checks fail on b5d2705's
  parent page); check_kdst 48/48, check_proj_ranges 72/72.
- Gemini (Dec 18) confirmed b5d2705's diff. 7c545fa (column moved to the right end after the owner's screenshot) and
  29f2126 (Projections D/ST) are not in that pass; the NOTES Stats row says so. Value chart row: 460d87f still open too.

### Log — Kicker dome / wind lab (Dec 18, `swarm/dec-updates`; plan 41bd081 filed before the run)
- Files: `scripts/backtests/k_dome_wind/{PLAN.md, k_dome_wind.py, k_dome_wind_out.txt}`. Shadow; nothing on the site changes.
- Window: scored 2002-2026 (25 seasons, 2026 through Week 14), Weeks 3+, standard kicker scoring; 11,243 kicker team-weeks;
  walk-forward fits on 1999+. Checks: variant copy = live kdst_log.py (91 weeks), no-wind rows get exactly 0, every variant
  moves rows.
- Results vs live (MAE diff, 90% range with k = 4; seasons better; Spearman):
  nodome −0.0028 [−0.0076, +0.0017], 14 of 25, +0.0003: no pass. dome_wf (refit ~0.48 vs live 0.573) +0.0000, no pass.
  wind_lin −0.0014 [−0.0021, −0.0008], 21 of 25, +0.0011: PASS (tiny: about −0.01 pt per mph x scale).
  wind15 −0.0038 [−0.0061, −0.0016], 20 of 25, +0.0025: PASS (about −0.5 pt x scale when wind >= 15 mph).
- Reading: Subvertadown's "no dome bonus" isn't supported (fixed-dome kickers beat the no-dome projection by +0.43 a game;
  the live term adds +0.56, a little high, but the data can't separate 0.48 from 0.573). Wind passes, but on wind as
  recorded, so it's an upper bound; shipping needs a forecast wind before kickoff.
- Where I'd look hardest for my own error: (1) as-played wind; (2) wind missing in 2022/2023/2026 dilutes it there;
  (3) the 15 mph line is a rule of thumb picked in the plan, not tuned (good: no search), but it's one of two wind forms
  tested, both inside k = 4; (4) the dome and wind fits are separate, so dome might shrink once wind is in.
- Gemini (Dec 18) on 7c545fa: one stray `</td></td>` in the Team cell (browsers drop it, so the rendered checks passed).
  Fixed; check_se_roster adds a page-source check (fails on 7c545fa, passes now; 63/63). 29f2126 still unreviewed.

### Log — forecast wind for kickers (Dec 18, `swarm/dec-updates`, not pushed)
- weather.py already logs each outdoor game's forecast wind_mph and keeps the last pull before kickoff; weather-shadow.yml
  now also runs on 5 weekly slots before kickoffs (fires once on main) and runs the new reader tests.
- `scripts/backtests/k_dome_wind/grade_forecast_wind.py`: forecast vs recorded wind and wind15 on forecast wind; parity
  (a fake log of recorded wind, 2025 Weeks 10-11: w_fc = w_rec, coefficient −0.474 = the lab's 2025 fit); today's real log
  (Week 15) has no final scores yet. tests/proj/test_forecast_wind.py 3/3 (failed, unknown roof, indoor, no wind, bad file).
- PLAN.md "Forecast step": report only until a full logged season (2027), then k = 1; then dome + wind refit together.
- Where I'd look hardest for my own error: (1) post-merge the job still writes to the branch (runbook decision);
  (2) lead time varies (Thursday games pulled ~3 h before, Sunday ones ~5 h, Saturday's run also refreshes Sunday);
  (3) retractable roofs log no wind.

### Log — R12 lines stand-in + audit rows (Dec 18, `swarm/dec-updates`, not pushed)
- NOTES: Gemini confirmed 1608215, 29f2126 and 460d87f; Stats and Value chart rows Done.
- R12 (`scripts/backtests/r12_lines_standin/`, plan cc94c50 first): 1999-2025, 27 seasons, 47,290 team-estimates 1-4 weeks
  out. Checks: live cell = kdst_log.lines_index on 4,368 estimates; failure injection asserted; every cell moves rows.
  Live (6, +0.8) MAE 2.170. Bar pick 10 / +1.2: 2.107 (−0.064, 22 of 27) but +0.021 in 2021-2025, when the lines' home
  edge is ~0.8 (it was ~1.2-1.5 before 2019). 8 / +0.8 passes (−0.037, 24 of 27) and is −0.014 in 2021-2025 (post hoc).
  No change; NUMBERS N17 has the result; owner's call. Downstream D/ST / K check waits for the pick.
- Where I'd look hardest for my own error: (1) the target is the closing line; (2) the recent-seasons split was added after
  the first printout; (3) a fixed home edge can't follow a drifting league, which is why the follow-up reads it from the
  season's own lines.
- Owner (Dec 18): keep R12's 6 / +0.8; park 8 / +0.8, the season-adaptive home edge and the "Why so high / low" drawer
  bullets until after the January merge (runbook); the weather job switches to main at the merge.

### Log — January page changes staged off (Dec 18, `swarm/dec-updates`, not pushed)
- index.html: `JAN = { j10: false, j17: false }` (`?jan=1` previews both in one tab). J10: usageBadges marks newcomers
  (`b.newbie`); with the switch on the chip reads "New starter" / "Bigger role", off "Strong role". J17: `RF_WR_Q` +
  `rfWrQ` (refit.py's out-of-fold Q, capped at 15.87) on WR ≈ PPG only; the 0-100 score, the Usage Chart's x and the
  finish-range comps keep the raw forecast. J11: a QB branch in nextYearInfo (16+ with 6-pt TDs -> odds of 16+ next
  season, no flag or cap), shown only once data/age-curves.json has nextYear.QB; QBs stay out of the roster repeat-12+
  average. scripts/refresh/refresh_rookies.py writes q6 / pv6 for QBs to ppg.json (parity with nextyear_lib's QB table:
  76 QB seasons 2024-2025, max difference 7e-15).
- Tests: new check_jan_staged.mjs 41/41 offline (zero change while off: 465 players' usage numbers, 20,213 characters of
  Stats / Scout text equal the page before; J17 on: 209 WRs on the capped curve; J11 odds and no-line cases; J10 split);
  4 of 4 screenshots (Stats WR and Scout at 1280 / 390) pixel-identical before / after. Added to site-checks.yml.
- Where I'd look hardest for my own error: (1) J17's Q numbers are refit.py's 2016-2025 fit; January re-reads them from
  `--confirm`; (2) the J10 chip words were checked in the page source, not on a rendered waiver list (the fixture has
  no tagged free agents to render); (3) ppg.json gains q6 / pv6 only at the first refresh run from main.

### Log — R51 season end at each team's own length (Dec 18, `swarm/dec-updates`, not pushed)
- scripts/y2/y2_rules.py `team_season_games` + `season_end(..., n)`; y2_model.py passes each row's team length (`tl`).
- No settled row moves: 480 team-seasons 2011-2025 (322 at 16 games, 158 at 17) give the same season-end rows; the whole
  rookie-y2.json build (old vs new script, same raw files) is identical apart from its build stamp (386,355 characters).
- tests/site/check_y2_rules.py 23/23 (new: team lengths incl. 2022 BUF / CIN at 16; failure injection: a 17-game team
  with 16 games on file is not "season over", which the old 16 got wrong); the old y2_rules.py fails the new checks.
- Where I'd look hardest for my own error: (1) the schedule must list a cancelled game as absent (nflverse does: 2022
  BUF / CIN at 16); (2) the change only matters when a finished team-season is missing games in the stats file.
- Gemini (Dec 18) passed 99bd2f0 / d75cd06 with one catch: the card's "Shown as 90%+" note read `wr && odds >= 90`, and
  `wr` includes QBs. Now `si.kind === 'wr'`; check_jan_staged adds the case (43/43; fails on 99bd2f0).

### Log — R5 / R7 / R8 Streamers lab (Dec 18, `swarm/dec-updates`, not pushed; plan 1d433e0 filed first)
- `scripts/backtests/r5_r7_r8/{PLAN.md, r5_r7_r8.py, r5_r7_r8_out.txt}`: 2022-2025, Weeks 3-18, the live blend
  (archived Sleeper + today's walk-forward ours); 21,141 candidates, 4,736 listed; band usable 32.8% (Dec 10: 33.3%).
- R5 report: ends at a drop except WR's bottom (28 / 27%). R8: all thresholds stay (closest: total top 6, +1.5, not clear).
  R7: QB / RB / TE hold; the filed rule says WR 7 -> 9 on a gap of 1.3 SE, so held for the owner. No live number changed.
- Checks: fixture asserts (blend fallback); non-degenerate variants (i10 at 4 printed as failed: changes no one);
  Questionable starters who played (429) left out of R7's graded set.
- Where I'd look hardest for my own error: (1) ours is today's recipe, not Dec 10's file; (2) Sleeper's archive knew
  Sunday's inactives; (3) R7's depth comes from projections; (4) R7's rule as filed has no noise check.

### Log — B2S migration step 1, the dataset (Dec 18, `swarm/dec-updates`, not pushed)
- `scripts/backtests/b2s_migration/{b2s_dataset.py, b2s_dataset.csv, b2s_dataset_out.txt}`: classes 2011-2023 (2024 in
  January), 880 drafted WR / RB / TE; 868 of 880 match the shipped b2s to 0.05. 10 differences are build.py's TE premium
  following the weekly file's position label (nflverse labels every season with the latest position: Jordan Matthews'
  WR years get the premium, 13.5 -> 16.0); 2 unexplained (Ingram, Titus Young, both 2011 class). Owner's call whether
  build.py moves to the drafted position. Nothing on the site changed.
- Where I'd look hardest for my own error: (1) the join on class + pick; (2) the two 2011 rows; (3) undrafted players
  aren't in the shipped settled rows, so they're out of both sides.

### Log — B2S step 2 preview (Dec 18, `swarm/dec-updates`, not pushed; preview rule filed first in d6b63e4)
- Ingram / Young explained: nflverse revised its 2011 stats (Young's shipped value = the legacy player_stats_2011 file).
- `b2s_step2.py` + `b2s_step2_out.txt`: nested leave-one-class-out, 2011-2023. No form (D1 / D2 / D3) passes the filed
  rules at WR, RB or TE; all fail rule 2 against the per-rung logistic baseline (TE clearly worse; WR / RB ranges through
  0). The sorted per-rung baseline is calibrated within a point at every rung. Nothing frozen; owner's call for January.
- Where I'd look hardest for my own error: (1) the sd line assumes Normal tails for the scale; (2) the baseline's pooled
  calibration is near exact by construction of logistic fits, so read the rule-2 RPS ranges, not that line, as the test.
- Owner (Dec 18): the per-mark monotone model is the January B2S candidate. `b2s_migration/PLAN_permark.md` filed
  (bar: calibration, beats draft capital alone on RPS, walk-forward, the unseen 2024 class not worse; TE's 14+ tier rung
  has 6 hits, so the owner picks TE's tier rung first). Runbook step 16 added.
- Owner (Dec 18): TE tier rung 12+ B2S if 2011-2024 hold 15+ TEs at 12+, else today's TE tiers (PLAN_permark.md).

### Log — two checks on unseen 2026 (Dec 18, `swarm/dec-updates`, not pushed; plan 617e528 filed first)
- Starter odds (N43): parity with the shipped fit's row counts exact; 2026 movers said 34.9% did 33.0% (+1.9, range +0.5
  to +3.3): a miss by the filed rule though within 5 points; RB hot (+5.2), WR / TE on the mark. Owner's call; January refit.
- Streamers total top 6 vs 8 on 2026 (ours alone): −0.2 (range −9.0 to +7.5); top 8 stays.
- Where I'd look hardest for my own error: (1) 5 as-of weeks make A's bootstrap coarse; (2) B ranks on ours, not the blend.

### Log — Weekly Report and Scout & Waivers audit fixes (Dec 18, `swarm/dec-updates`, not pushed)
- Gemini's full audits (plain-text bundles): WR-A1 to WR-A6, SC-A1 to SC-A7. Fixed: WR-A1-A5, SC-A1-A6, the column's
  find() / status() week note. No change: WR-A6 (the QB 6-pt grade's two sides match; documented as N151), SC-A7's tap
  targets (already 44 px in the New look, index.html line 307, outside the bundle's CSS range); SC-A7's NUMBERS rows added
  (N148-N150, rework R61-R62). SC-A6's join gained 1 FantasyCalc-KTC pair today (Zonovan / Bam Knight); KC Concepcion and
  Jamarion Miller already joined (both sites spell them alike).
- Tests: check_report.mjs + runAuditFixes (WR-A1 and WR-A2 each fail on the page without their fix); new
  check_scout_audit.mjs 18/18 (every SC check fails on the page before: 14 failures); new tests/proj/test_audit_dec18.py
  9/9 (7 fail before). The column's Week 15 output is byte-identical before / after. WR-A5 is checked by reading only:
  this run's Streamers list had no "If he sits" rows (Sleeper blocked here). check_se_roster 63/63, check_kdst 48/48,
  check_proj_ranges 72/72, check_jan_staged 39/39, check_syntax clean.
- Where I'd look hardest for my own error: (1) WR-A5 has no running test; (2) SC-A3 changes which free agents get the fluke
  tag in non-standard leagues (on purpose: the 40% cut was graded on standard PPR); (3) SC-A4's "Available" means a team
  with any unrostered player in its top 4 a slot.

### Log — How it works number check (Dec 18, `swarm/dec-updates`, not pushed)
- Checked every report-card number against its source: Proj 4.65 / 4.70 / 4.81 and 2025's 4.59 / 4.70 / 4.75 (scripts/proj/README.md,
  2026 Weeks 1–12, 3,288 player-weeks); K / D/ST 0.34 / 0.17 vs 0.31 / 0.11, 99.4% / 99.7% (README K / D/ST table); Year 2–3
  AUC_fin WR 0.91 / TE 0.89 / QB 0.80 / RB 0.79 (NOTES 6a, pinned); top-24 / top-12 skill 28 / 26 / 26 vs 28 / 25 / 22 (bt_odds.py
  rerun today: 28.1 / 26.3 / 25.9 vs 28.0 / 24.9 / 22.3). All matched.
- Added (index.html AB_GRADES): Proj note on the 2013 training start (N1: walk-forward 2022–2026, 4.711 vs 4.724, 4 of 5 seasons);
  top-24 odds note on the first unseen 2026 check (fresh2026/starter_odds_2026_out.txt: pooled said 34.9 did 33.0, skill 38.7%,
  RB +5.2). Fixed the stale code comment that said RB is unpinned in NOTES 6a (it is pinned: 0.7945).
- AB_NEXT: added B2S per-mark fit (PLAN_permark.md), the three staged JAN changes (J10, J11, J17), the odds refit, kicker
  forecast wind (k_dome_wind: wind15 −0.514 on 15+ mph rows; forecast logging from b0a2448).
- tests/site/check_site.mjs: OFFLINE=1 TW_JS=<file> serves a real Tailwind build behind the stub, so the Glass layer-order
  check reads z-index offline. With it: all passed; without TW_JS the 2 Glass layer-order failures are the stub (NaN), as before.
- check_syntax: ok.
- Where I'd look hardest for my own error: the Proj 2013 line quotes a walk-forward on ours, not the blend (N1 says so);
  the card's main 4.65 table is still the 2020-start backtest and isn't rerun on 2013.

### Log — How it works: Gemini's audit of 2e43681, cleanup (Dec 18, `swarm/dec-updates`, not pushed)
- Streamers: the "live grade only, no backtest yet" comment was stale; now cites sbt_out.txt "all listed" (5,328, 9.88 vs 10.09,
  the card's 9.9 vs 10.1) and sbt_blend_out.txt (33.3%). Verified, kept.
- Proj: the comment says the README table is the 2020 start, not rerun on 2013; the 2013 line is N1, ours not the blend.
- Top-24 odds: comment cites fresh2026 (34.9 / 33.0 / 38.7%, RB +5.2) and N43; the card keeps whole percents like its neighbours.
- Glossary drift fixed: Scout usage (SC-A3 standard-PPR TD share, SC-A5 one chip), Depth charts (SC-A4 By team filter),
  Schedule Edge names (Roster column), Streamers (D/ST nobody has, Show everyone: WR-A2).
- What's next: J10 / J11 / J17 "switched off until their 2026 checks pass"; February prospect challengers added; kicker
  forecast logging starts when the branch goes live (weather-shadow.yml's schedule is on this branch only; checked
  against origin/main). R61 / R62 left off: internal rework items, not user-facing.
- Not changed, with reason: the B2S item already describes the per-mark plan; J10 / J11 / J17 were already described as built.
- check_site.mjs: header now says the page loads the v3 Play CDN and the offline stand-in is @tailwindcss/browser 4.3.5,
  so the online CI run is the one that counts.
- Removed a committed .pyc (k_dome_wind/__pycache__) and added __pycache__ / *.pyc to .gitignore.
- Checks: check_syntax ok; check_site (OFFLINE, TW_JS) all passed.

### Log — February prospect challengers: plan filed (Dec 18, `swarm/dec-updates`, not pushed; no run yet)
- scripts/backtests/feb_prospect_challengers/PLAN.md: Lab A (RB / TE college competition level, from the WR Breakout
  Score's schedule rating), Lab B (WR college seasons vs draft age, the early-declare part of R28). Classes 2011–2023,
  2024 held back as the B2S confirmation class; walk-forward 2016–2023. Shadow only; the February B2S rerun decides.
- Wired: JANUARY_RUNBOOK (after step 16), NUMBERS R28. NOTES How it works row Done (ca1a594, Gemini confirmed 80ee989).

### Log — February prospect challengers run in shadow (Dec 18, `swarm/dec-updates`, not pushed; plan b14627d + amendment d5e0198 filed first)
- Lab B (WR college seasons vs draft age, R28): 0 of 7 pass. Window 2011–2023, 414 drafted WRs, targets 14+ / 12+.
  Parity first: 449 of 449 settled WRs (2024 in) reproduce data/predraft-wr.json's held-out odds, largest gap 0.05.
  Missing college_seasons 33 of 414, filled with the class median plus a flag (Gemini's amendment); draft age 3.
- Lab A (RB / TE competition level, R63): 0 of 6 pass. RB 283, TE 183. Parity: RB 302 / 302, TE 195 / 195, gap 0.05.
  Schedule strength found for RB 267 / 283, TE 166 / 183 (rest: pool median). A3 TE can't move the 12+ headline by
  construction (reported degenerate, as the rule says); its 17+ log loss was +0.0069 worse.
- scripts/predraft/wr_model.py: the schedule rating moved into `schedule_ratings` (no other change). The WR builder
  rerun in two scratch worktrees before and after: predraft-wr.json identical, 601 rows, 85 of them use the rating.
- Finding (not fixed, owner's call): the committed data/predraft_dataset.csv predates the Dec 11 COLLEGE_NAME fix for
  college_seasons. A rebuild fills it for 5 drafted WRs (Will Fuller, Marquise Brown, Olabisi Johnson, D'Wayne Eskridge,
  Josh Palmer); 71 final_yard_share values also move slightly (ESPN file revisions). The labs use the committed file,
  as the live fits do. The rebuild also gives 121 undrafted players new draft ages (a 1974 birth date stand-in); undrafted
  rows reach no fit.
- Also seen: on 2011–2023 held out, the shipped RB 15+ odds run +3.9 points high in 2011–16 and −3.3 in 2017–23.
- Tests: tests/predraft/test_feb_challengers.py 4 / 4 (2024 guard with an injected row, missing flag never 0,
  degenerate variant fails, schedule_ratings hand case and an unplayed game dropped).

### Log — follow-ups from Gemini's review of fb6682f (Dec 18, `swarm/dec-updates`, not pushed)
- Gemini confirmed parity, schedule_ratings, te_odds_plus, the verdict code and A3 TE's degenerate reading (a
  structural not-applicable, not a failed idea). Its caveat: parity was checked with 2024 in, not on the 2011–2023 slice.
- JANUARY_RUNBOOK: dataset rebuild with step 16 (not during the freeze), with a before / after diff of held-out odds.
- NUMBERS R64: RB 15+ calibration by era (+3.9 / −3.3), a check only.

### Log — Trade calc and Value chart re-check (Dec 18, `swarm/dec-updates`, not pushed)
- Every index.html commit since 0d410ff mapped to the functions it touches, then to the functions these two pages call.
  Already confirmed: 39fcaac, 460d87f (chart), 99bd2f0 (sideModelStats on the trade card, behind off switches). Never
  confirmed for these pages: 493310f (Dec 17): teamArchetype (chart, the trade card's takeArch, Trade Ideas, pitch) and
  calibrateAdj (Auto fit, Trade History). It was inside the Stats audit's diff range (6539c9e..343c608), not reviewed
  as calc / chart code.
- tests/site/check_arch_cal.mjs (new, in site-checks.yml): 10 / 10 at 1280 and 390; on a copy with the two 493310f
  hunks reverted, 6 fail (3 per width). The made-up league has no redraft values offline, so the check uses a stand-in
  (0.6 x dynasty value) and says so. On the made-up league the calibrateAdj change moves the source medians by under
  0.01 points (KTC x0.89, FC x0.29, Blend x0.61 vs the slider's x0.61).
- Found: check_chart's Tier Grid test failed on today's data (FantasyCalc view: Elijah Mitchell, no FC value, KTC 1,001,
  chip 58 in the 59–79 band). Same failure on 0d410ff's page with today's data, none with 0d410ff's data: a data edge on
  old code. Fix: tierScaleVal places a player with no FC value by the number his chip shows (FC_SCALE.toKtc(V)).
  check_chart's Tier Grid now passes. Its phone (390) "wide 398" failure is offline only: it fails on 0d410ff with its own
  data offline, and main's online run passed today (e325681).
- Checks: check_syntax ok; check_calc_picks 40 / 40; check_site (OFFLINE, TW_JS) all passed; check_arch_cal 10 / 10.

### Log — Trade calc and Value chart Done; never-audited pages listed (Dec 18, `swarm/dec-updates`, not pushed)
- Gemini confirmed 183deb5 (teamArchetype fill, calibrateAdj per source, tierScaleVal, check_arch_cal) and 493310f's
  player card Week N line, nothing new: Trade calc and Value chart rows Done.
- New audit rows: Keeper page, Rookie trackers, Player card. keeper.html audit bundle built (its DEFAULT_LEAGUE id and
  the built-in display name on line 1128 are replaced with placeholders in the bundle only).
- Owner (Dec 18): keeper.html is skipped; it becomes an offseason redraft / keeper project. The audit bundle is withdrawn,
  and the row says so.

### Log — Rookie trackers: Gemini's audit, RT-A3 fixed, the rest deferred (Dec 18, `swarm/dec-updates`, not pushed)
- RT-A3 verified: fetch_nflverse.py lets the current season's weekly stats and snap counts be missing; refresh_rookies.py
  read them anyway and crashed, so ppg.json, bf.json and signals.json skipped that run (the step is continue-on-error and
  the files are checked back out, so nothing was written wrong). Fix: when either file is missing, build as of the season
  before, with a warning.
- tests/refresh/check_missing_season.py (failure injection): one played game in the next season, no weekly files for
  it. Fixed: the injected run gives all six outputs byte-identical to the normal run. Old code: exit 1, FileNotFoundError.
  It needs a fetch_nflverse.py download, so it runs by hand (not in a workflow during the freeze).
- RT-A1, A2, A4–A8 and the JSON / retire decision: NOTES "Rookie trackers after January", JANUARY_RUNBOOK. Not verified
  yet.
- Keeper page: still skipped (owner, Dec 18), though Gemini's reply asked for its bundle next.

### Log — swarm/dec-updates (6797221) merged into main, locally (Dec 18, not pushed; owner chose "merge locally now, hold")
- Owner's answers: merge now (lifting the Jan 10 freeze), and the projection bundle (TE split N128, RB tier N129, ranges
  N137) merged switched ON, so it goes live with main's next weekly projection run.
- Conflicts: NUMBERS.md (the branch's rows, each a superset of main's); scripts/proj/build_proj.py (the branch's, exactly;
  FIRST_TRAIN = 2013 as on main); weather-shadow.yml (main's three pre-kickoff runs plus the branch's Thursday and Sunday
  night runs, months 9-12 and 1, and the branch's forecast-wind test step).
- ecrlog.yml, propslog.yml and weather-shadow.yml now check out and push to main (they targeted swarm/dec-updates).
- Daily data: main's (ktc.json, ktc / fc history, data/fc, depth chart, depth.json, data/proj.json all equal main's).
  From the branch: data/stats 2016-2025 and the three shadow logs.
- Not merged: 2ddf797 (the once-over nits) stays on the branch until Gemini confirms it.
- Checks on the merge: JAN switches off; report.html = 7f10c3e; check_syntax ok; pytest 134 passed; check_site all
  passed; check_jan_staged 43 / 43; check_kdst 48 / 48; check_proj_ranges passed.


### Log — Projections Range column + scaled ranges (Dec 19, `swarm/dec-updates`)
- Files: index.html (projRangeQ split out of the drawer, Range column, ratio scaling), tests/site/check_proj_ranges.mjs (sections 3 and 9), NUMBERS N152 / N153, NOTES, scripts/backtests/range_scoring_lab/. check_proj_ranges 83/83, check_site all passed, check_kdst 48/48, syntax ok. Needs Gemini's confirmation pass.
- (Dec 19, later) Gemini review of 9cfc261: rngOf D/ST null guard (unreachable: renderProj returns while PROJ.doc is null), vp looked up once, N137 note. check_proj_ranges 83/83, check_kdst 48/48, check_site all passed.
- (Dec 19, 23:20 CT) Site checks failed on d7d7e39 (main): check_se_roster's D/ST drawer test matched "Floor · P20" case-sensitively, and with the real styles the tile label is upper-case ("FLOOR · P20" in innerText). Reproduced on e00fe0c too (before the Range column), so not caused by it. Fixed with /i; check_se_roster 51/51 with and without the page styles.
- (Dec 19, 23:45 CT) Trade calculator Hold card (owner): the headline is now the 2-year edge (coloured like Market), with the change from today as a small coloured number beside it; tooltip and subline say which is which. Display only. check_card_log 23/23, check_calc_picks 40/40, check_site all passed. Needs Gemini's confirmation.
- (Dec 19, 00:05 CT Dec 20) Hold card: "right about 6 in 10" replaced by the share of similar trades ahead after 2 years (HH_ODDS, N154; hold_read/hold_hit_cells.py: by 2-year edge band x Hit, each band within ~5 pts across 2020–24 seasons); glossary line updated. check_card_log, check_calc_picks, check_site passed. Needs Gemini's confirmation.
- (Dec 20) Hold card tooltip: season-spread wording softened and the untested pick-heavy trades named (Gemini nit on ab2c35b). Wording only.
- (Dec 20) Pre-draft snapshots: scripts/predraft/snapshot_predraft.py + wr-model.yml step (weekly, N155); tested on today's files (81 players), a not-due week and a post-draft phase (skipped).

### Log — The weekly numbers rebuilt: Projections, Role Forecast, Schedule Edge (Dec 22, branch `models-dec22`; live on main since 2e0feab, Dec 22)
- Owner: check the usage score, Role Forecast, Schedule Edge and projections for accuracy, and make them better where that's possible.
- Labs (plans committed before scores): scripts/backtests/stack_lab/, role_v3/, sched_edge_v2/. Full-sample differences, 95% ranges:
  - Proj against the old fixed mix, squared error: 2022–2025 −0.136 [−0.194, −0.076], 4 of 4; 2026 Weeks 1–15 −0.162 [−0.321, −0.004]. Start / sit pairs 57.0% → 57.3% (Sleeper 56.5%).
  - Role Forecast miss, 2020–2025: RB 3.328 → 3.207, WR 3.061 → 2.918, TE 2.092 → 1.966, 6 of 6 each; 2026 3.280 → 3.130, 2.929 → 2.744, 2.024 → 1.871.
  - Schedule Edge, next 4 weeks, rank correlation, 2014–2025: 0.092 → 0.131, 12 of 12 (second look); 2026 0.103 → 0.186.
- Code: scripts/proj/mix.py + mix_model.json (new), build_proj.py (`build_mix`, `fill_roofs`, snapshot fields 9–10), build_lines.py (`fill_roofs`), build_streamers.py, scorecard.py
  ("mix" block, repeatable last digit), scripts/build_stats.py (`role_priors`, "rf"), index.html (`projOf`, `usageScore` v3, `rfComp`, `seEdges`, How it works).
- Tests: new tests/proj/test_mix.py (12), test_role_priors.py (3), tests/site/check_mix.mjs (25), check_role.mjs (24), check_se_edge.mjs (40), each new number checked against the lab's own
  fitted model; check_jan_staged and check_data updated. Mutation runs: 8 on the mix, 6 on the forecast, 7 on the Edge, all caught.
- Raw FPA / PAE × Season / Last 4 × six positions × two windows: 1,536 rows identical to the live page. As-of leakage audit: passed.
- Kickers and D/ST (same day, owner's add): scripts/backtests/kdst_v2/ (plan and both forms committed before any 2018+ score; k = 2).
  - Scoring against Sleeper's box scores, 2021–2026: kicker points the same in 94.7% → 99.8%, D/ST points allowed 97.6% → 100% (3,166 team-games). build_stats.py `build_def`, `build_k`.
  - Kicker formula K2 (spread, late-season outdoors): pairs 2004–2025 +0.58 [+0.23, +0.95], 18 of 22; 2018–2025 +0.14, 6 of 8; 2026 not vetoed. index.html `K2_W`, kdst_log.py `K2_W`.
  - D/ST with the spread: fails (2018–2025 −0.05, 3 of 8). Not built. Sleeper / experts in the mix: no weight helped on 2018–2021, so 2022–2025 wasn't scored.
  - Taken back out: the dome credit kickers would have got from `fill_roofs` (the Dec 18 roof lab had tested it: N144).
  - tests/proj/test_kdst.py (9; 11 mutations caught), check_kdst.mjs 51 (page = script for every team-game left).
- Off, waiting on the owner: the expert consensus inside the mix (N177).
- Needs Gemini's confirmation: Stats, Player card, How it works, and the small parts of Scout, League and the Weekly Report named in NOTES "Audit status".

### Log — After an outside review of `models-dec22` (Dec 22, same branch; live with it)
- Fixed: `carry_over` (a played team keeps its mix), `check_inputs` (a missing input switches the mix off for that run and is named), the page's note and comparison when a run made no mix, report cards (Proj against the
  page before; K and D/ST with 2026; Role Forecast's WR bias), the finish odds' lookup back to v2 on every game.
- Tests: test_mix.py 19 (was 12), check_mix.mjs 31 (was 25), check_role.mjs updated. New lab files: stack_lab/midweek.py, range2026.py, role_v3/finish_lookup.py, stamp.py.
- `fixes-dec22` holds the bug fixes alone. The consensus stays off: its publisher's terms want permission first (N177).
- Needs a confirmation pass on these fixes.
- After the push: GitHub's first run of the updated tests/site/check_kdst.mjs failed on a missing library (it runs scripts/proj/kdst_log.py, which needs pandas; the job never installed it). site-checks.yml installs it now; reproduced and checked in a clean
  environment (without: the same error; with: 47 of 47). The other 38 steps passed, and nothing on the site was involved.

### Log — The start/sit and trade numbers, worked out a second time (Dec 22, branch `second-build-dec22`; on main since Dec 23, the owner typed it)
- Owner: rebuild the numbers behind the weekly and trade advice from the raw data, own code, against what the page prints. Checks existing numbers only; no 2026 look used.
- Files: scripts/backtests/second_build/ (new: PLAN.md, README.md, code, out/). No live file touched, no number changed.
- Metrics: 213 comparisons (out/summary.txt). The same to the last digit: projections by the written rule (4,783 in ten scorings), kickers, D/ST in three scorings, the blend (2,892), SELL odds, pick odds, the C: / R: tags once the
  model check is read as Years 1–3 (5,784). Fitted parts, typical gap: Proj 0.12 PPG, our own number 0.299 on 40 starters, Schedule Edge 0.10, win chances 0.25 points, Year 2–3 odds 0.3 points.
- Missed: the lineup check's best total (72 of 82), League F's D/ST (0 of 32), the top 150 players' ranges (0.30 / 0.43 / 0.57).
- Found on the site's side, nothing fixed (README, "What's off"): leftover Out tags; taxi and IR players in the lineup check; "Knocked out" and Title odds before Sleeper fills its bracket; 2,184 training games lost to old team codes; fourth-down stops not scored.
- Owner, Dec 22: yes to four of the five; live Dec 23 (entries below). The training games wait for January: J30. Found Dec 23 while filing it (impact_ros.py): the Cheat Sheet's model loses 448 rows the same way, and its
  chance to play moves by itself, 7.4 points at most between two builds of the same week (J31).
- Needs: Gemini's pass on the code (second_build_review_dec22.zip).

### Log — The player card audited as one piece (Dec 22, branch `card-audit` off main 32553f2)
- Owner: "Audit the player card on my dynasty site as one piece, and fix the bugs you find." What was wrong and what's left: NOTES, the Player card audit note under "Audit status"; January items J26, J27, J28.
- Bug fixes only. No model, projection, odds or ranking changed: on the 554 cards of the made-up league, every tab read before and after, no number turned into another one
  (what left: finish odds on 6 IR cards, "0.0" for a comp with no season, old seasons that weren't his).
- Changed: index.html (the card: `statsGidOf`, `statsNameSpan`, `statsCanBe`, `valuedElsewhere`, `pmnDrafted`, `pmnWhyBoth`, `pmnResultPanel`, `pmnSeasonLbl`, `pmnLate`; shared: `riserCall`, `rptCurrent`, `y2HitTxt`,
  `y2ResTxt`, `y2Badge`, `playerByRef`, `schedEdgeNext4`, `loadTradesFrame`), bucket-explorer.html (`wrmStatComps`), NUMBERS.md (N192, N193), NOTES.md, this board.
- Tests: new tests/site/check_card.mjs, 108 checks (one added after Gemini's pass: no two men share a name, position and class): all pass, 65 of them fail on 32553f2. check_moments.mjs opens one card of each kind (was none): 4,832 passed, 0 failed (32553f2: 4,802 and 30). moments.mjs drops a finished season's `final` at a moment
  inside it, so these don't go red in January. check_jan_staged.mjs and check_site.mjs follow two wording changes. The other checks: same results as before.
- Workflow: site-checks.yml runs check_card.mjs (about 2 minutes; the job took 13 of its 20 before).
- Gemini, Dec 22: no blockers, signed off (the card, and the shared parts of the Value chart, Stats, Scout & Waivers, Profile Buckets and Trade Log named in NOTES "Audit status"). Its points were tested; what came of them is in the NOTES note, and J27 and J28.

### Log — Four fixes from a second build of the numbers (Dec 22, branch `fixes-second-build` off main 32553f2, main 1dc2b36 merged in; pushed Dec 23, the owner typed it)
- Owner: yes to building fixes 1 to 4 for Gemini to check. Fix 5 of that report (2,184 training games lost to old team codes) waits for January. Details: NOTES, "Four fixes from a second build".
- 1, old injury tags: index.html (`injLeft`, `injOf`, `projOf`, `projKRows`, the chips, the comparison, the lineup check's labels), scripts/proj/build_proj.py (projlog `back`), N197. check_mix.mjs 43 (was 31), test_mix.py 20 (was 19).
- 2, IR and taxi: index.html (`offSids`, `muLineupCheck`). New tests/site/check_matchups.mjs (its run is in site-checks.yml's second moments half).
- 3, playoff rounds Sleeper hasn't settled: index.html (`brFill`, `muBracketNow`, `muIdleOf`, `poRankOf`, `playoffNow`, `renderMatchups`, the snapshot tile). moments.mjs: `blank`, `consol`, and the made-up Toilet Bowl
  now sends the lower score on, as Sleeper does.
- 4, fourth-down stops: index.html (`defSc`, `defPoints`), scripts/build_stats.py (`stop4`), scripts/backfill_def.py (`--redo`), data/stats/2026.json. check_kdst.mjs 50 (was 47), test_kdst.py 10 (was 9).
- Before and after, the owner's leagues on Tuesday evening: 13 of the 23 real games in the four leagues whose bracket gives the pairs moved 5+ points of win chance (the most 46); the best lineup is right in 82 of 82 lineup checks (was 72); Title odds for his three playoff
  teams 6 / 17 / 16% → 7 / 13 / 28%.
- Tests on the finished branch: every script in tests/site as on main, check_moments 4,107 of 4,107, check_matchups 126 of 126 (105 fail on main's page). check_prospects_beta fails the same 2 of 484 here on main and on the
  branch; GitHub's own run of main passed. 24 deliberate breaks of the new code, all caught.
- Old page against new on three of the owner's leagues, 63 tab readings: 48 the same to the letter, the other 15 are the League tab and Projections.
- Gemini, Dec 22: no blockers; fix 1 "can't tell" until January. Its points, tested, and what came of them (NOTES, the same section): index.html (`playoffNow`'s `est` and the champion's note; `muFetchWeek` asks for the rosters on a
  refresh, `muOffOf`, `muLineupCheck`; the card's `pmnPj` and `pmnRangeBlock`), NUMBERS N197 (was N192; main has N192 to N196 now) and N189. check_matchups.mjs 129 (was 126), check_card.mjs 112 (was 108); 6 more deliberate breaks, all caught.
  January's test of the tag rule is filed as J29.
- Main's Cheat Sheet (live the same evening) takes its tag from `projOf`: merged as it stood it doubled 28 players' numbers, and no check noticed. It reads Sleeper's own tag now (`csData`), the same numbers
  as on main for all 3,111 players (the league that pays for fourth-down stops: its 32 D/STs rise with fix 4, as on Projections); check_cheat.mjs 119 (was 115), 2 more deliberate breaks, both caught.
- With main 8c08231 merged in (87ce9f6), every script in tests/site and tests/proj passes: check_moments 5,024 of 5,024. check_prospects_beta's 2 failures above were the test machine's old offline copy of the styles.
- Gemini confirmed the changes after its pass on Dec 23 (League tab, How it works, Player card, the Cheat Sheet's two lines). What those pages still wait for is other branches' work: the audit table in NOTES.
- The old-tag number stays full until January's test (NOTES, "Full or half"). Two gaps in the lineup check's wording found Dec 23: built the same day, next entry.
- Dec 23, on the morning's data: check_scout_audit.mjs SC-B3 failed here and on main as it was (Jalen Hurts, on the test's made-up team, went on IR at 0 value and took the tested starter's QB slot). The test
  leaves the depth-chart file's real tags out now; 2 deliberate breaks of the rule it checks are still caught. Every other script passes (the season moments run on GitHub with the push).
- A stats refresh that started before the push writes data/stats/2026.json without the new column. Take its file and run `python3 scripts/backfill_def.py <fresh nflverse files> data/stats --redo 2026` on it (check_kdst.mjs reads the column).

### Log — The lineup check: "If he plays", who it counts on, empty slots (Dec 23, branch `lineup-check-dec23` off main e318bdb; pushed the same day, the owner typed it)
- Owner: yes to both fixes. Details: NOTES, "The lineup check, a player who might not play and a slot with nobody in it" (in "Four fixes from a second build").
- index.html: `muLineupCheck` (words only; no projection, total, order or win chance changes), the Matchups rule, one What changed line. tests/site/check_matchups.mjs 161 (was 129), and it now waits until nothing
  is still loading: under load it could read the card before the projections were in. NOTES (audit rows: League tab, How it works), tests/site/README.md.
- Old page against new, the owner's six leagues that morning: 82 lineup checks, 22 the same, 60 that differ only by the new words. 14 deliberate breaks of the new code, all caught.
- Every script in tests/site passes, check_moments 5,024 of 5,024. Main 484d497 is merged in.
- Gemini, Dec 23, after the push: B1 to B5 confirmed, no blockers. One gap: "plays first" compared days, not kickoffs. Built the same day, last entry here.

### Log — Kickers and D/ST, a third look (Dec 23, branch `kdst-v3` off main 484d497, replayed on main 3807e8b for the push; shadow, nothing live)
- Owner: "try to make it better. Look at our notes to see what has been done and if there were flaws or we missed anything."
- Files: scripts/backtests/kdst_v3/ (PLAN.md, diag_era.py, lab.py, screen2018.py, after_h.py, out/), NOTES (the new section after the Dec 22 rebuild), NUMBERS (R67, N144, P11-P13 notes; new R68-R71).
- Commits: plan and code before any score (dfe28dc); results of A-G with amendment 1 and test H's code before its score (ce6837e); H's result (c23b5e8); then the notes.
- kdst_v2's filed runs reproduce. Tests A-F: none passes. Test H (retractable roofs, chosen after looking): does not pass as filed; K2 runs +0.45 a game low there. The owner's call (R68).
- Amendment 2, test I (the owner's follow-up: kicking by part of the field, as Subvertadown's pages describe): curve.py, out/i_build.txt, out/i.txt; plan and code committed before the score (a38793b). Neither form passes.
- No file a page reads changed: index.html, scripts/proj and data are untouched; tests/proj/test_kdst.py 10 of 10.
- Owner, Dec 23, on the roof: "Only if it makes it better." Not shown by the rule K2 passed (+0.11 pairs [-0.04, +0.26], 14 of 22 seasons), so no change; R68 holds it.
- Gemini, Dec 23: sound, no blocker, hold every candidate. Its four points checked (PLAN.md, last section); notes only changed after its read (PLAN, NOTES, NUMBERS R67).
- Pushed to GitHub as the branch `kdst-v3` on Dec 23 (the owner typed it), then to main the same morning (he typed it again, asked whether the branch should go to main as well). Lab files and notes only; no file a page reads changed.

### Log — The lineup check's "plays first" by schedule and kickoff (Dec 23, branch `kickoff-dec23` off main c0d7602; pushed the same day, the owner typed it)
- Owner: yes, now rather than January. Details: NOTES, "Which game comes first" (in "Four fixes from a second build").
- index.html: `muLineupCheck` (`soon`; `dayOf` from the schedule), `muKoOf` (new; `muLeft` reads kickoffs through it, unchanged), `MU_INACT`; the Matchups rule and one What changed line. NUMBERS N200.
  check_matchups.mjs 192 (was 161), 9 deliberate breaks, all caught. The owner's six leagues, old page against new: 82 lineup checks, 78 the same, 4 with the new note.
- Also on this branch: the audit table with Gemini's answer of Dec 23 (League tab, How it works, Player card, the Cheat Sheet's two lines confirmed).
- Gemini, Dec 23, before the push: all three changes and the 90-minute line confirmed, no blockers (League tab, How it works). What those pages still wait for is other branches' work: the audit table in NOTES.
- Tests: every script that reads the League tab or its code passes on 8ade32a, check_moments 5,024 of 5,024. After the push, all of GitHub's Site checks passed on 9dc1ff4.

### Log — The rest of the card audit (Dec 23, branch `card-dec23` off main 484d497)
- Replaces the local branch `card-nosync` (never pushed): its fix for players who changed when a load landed was found on `league-loading` the same night, and that one went live. Brought over: only what the live page still did wrong.
- Before the first load lands, or while Sleeper doesn't answer: index.html (`poolBuiltIn`, `pmOwnCard`, `ktcMissing`; `syncLiveSleeperAndFC` draws an open search list again; `statsPid`, `pmNoteTxt`, `pmnHeaderHtml`, `pmnRenderValue`,
  one toast). From a review the owner passed on, checked first (rule 8): `pmnSignalList`, `pmnWhyBoth` (Running hot quotes its record), `STATS_LATE`, `statsGidOf`, `statsNameSpan` (NUMBERS.md N192). No model, projection or ranking.
- Tests: check_card.mjs 138 (was 112; new: `nosync` 7, `resync` 15, `calls` 2, `ids` 2; 12 of the 26 fail on e318bdb).
- J27, its own commit: index.html (the Year 2-3 loader, `lifeStage`, `bucketBadge`), bucket-explorer.html (`y2Over`, `y2Res`, `liveMeta`, `renderModalModel`, Compare). It waits for the file: today 0 of 479 players and 0 of 12
  teams differ; on made-up January files 49 men of the 2024 class do, and nobody else. check_card.mjs 143 (part `settled` 5, 2 fail before), check_buckets.mjs 73 (new: 17, 5 checks, 4 fail before), moments.mjs `finishY2`.
- Not taken from that review: the Cheat Sheet's two rules for tagged players, because main already had something tested better (NOTES, "The weeks after a tag").
- Gemini, Dec 23: both commits confirmed, no blockers, J27 can go now. One guard asked for and added after its pass (`pmOwnCard`: a prospect's card can't become a valued namesake's; one check, which fails without it);
  Gemini confirmed it the same day. Its other two points are J32. The same pass confirmed Prospects' All (32553f2, fdd283e), no blockers.
- Main de66044 merged in. Pushed Dec 23 (the owner typed it).

### Log — More January plans, and gusts in the weather log (Dec 23, branch `jan-plans-dec23` off main de66044; pushed the same day, the owner typed it)
- Owner: "yes. write the plans for january."
- New: scripts/backtests/jan_more/PLANS.md (J33 to J39, drafts, nothing run or registered); NOTES §8, one entry.
- scripts/proj/weather.py: the shadow log asks for `wind_gusts_10m` and keeps the strongest in the game's window as `gust_mph`. Logged only: no term, page or projection reads it. tests/proj/test_weather.py 15 (was 14).
- Gemini reviewed the plans Dec 23. Every point was checked; the table is at the end of PLANS.md. J37's rows were wrong beyond its point (day-ahead runs start in 2024, one model's in 2021), and J38 was
  re-scored with other classes only (a second look at 2022-2026, marked as one).
- Gemini, second pass, Dec 23: the logger confirmed (nothing reads `gust_mph`), and the revised plans confirmed, J38's wider calibration bar included ("fair").
- Fable reviewed J33 to J39 on Dec 23: J35 parked, J36 moved to about April, J38's bar and odds changed, J34 scored by build day. Table at the end of PLANS.md.
- Fable's second read (J33 as rewritten, J38, the redraft site's waiver bids), Gemini agreeing: adopted whole. J33 is a correction only, J38 has two windows, J41 filed. Pushed Dec 23 (the owner typed it).
- Needs: the scoring code, one plan at a time; and J38's logging task before the NFL draft.
- Renumbered J32-J38 to J33-J39: main's J32 is a player-card item filed the same day.

### Log — Three fixes from the Dec 23 audits (Dec 23, branch `fix/dec23-top3` off main 77c9fcf)
- Owner, on building the fixes Gemini had confirmed as bugs, on a copy, packed for its confirmation pass: "yes". A fourth, Schedule Edge's Week 18, was dropped here: it went live the same afternoon from `after-audit`.
- index.html: `lineupFit`, `pickupPts`, `fitRedraw` (new), `rosLoad`, `projRerender`; the offer check's banner; How it works. scripts/build_stats.py: `offense_pos` (new). data/stats/2026.json: one player's entry (Travis Hunter), the
  other 618 the same. NOTES (J42, the audit table), NUMBERS (N201, R72). .github/workflows/proj-leakage.yml runs the new test.
- No model, weight or projection formula changed. All 60 teams of the owner's four leagues: "Starts for you" 228 tags to 108, those that don't raise the team's best projected lineup 120 to 0; fill-ins 19 to 135.
- Tests: all 41 site checks and 26 other test files pass on 1c03b01 (check_moments 5,024 of 5,024). check_scout_audit 50 (was 36), tests/proj/test_two_way.py 5 (new). Not run here: the six that need raw downloads, a props log or the
  owner's name list.
- Gemini, Dec 23, on eb1289d: all three confirmed, no blockers. Main merged in after its pass changed no file a page reads (January plans only). Pushed Dec 23 (the owner typed it).

### Log — Small risers read WATCH everywhere (Dec 23, branch `fix/small-risers` off main 98cad5e)
- Owner, asked whether small risers should read WATCH or BUY in both places (WATCH recommended): "go with that".
- index.html: `RISER_BUY` (new), `riserCall`, the Buy card's line, the card's WATCH sentence, two How it works badges, one What changed line. report.html: `upTag` (new), both mover cards. NOTES, NUMBERS (N44: no new number, its 8 is read in two more places).
- No model, projection, odds or ranking changed. The last four editions: 15 of 29 BUY tags on Scout become WATCH; no other tag on Scout moves.
- NOTES also files J44 (the audits' model ideas) and the small things they left.
- Tests: check_scout_audit 58 (was 50), check_report (one new check). Gemini, Dec 23, on 5cae7bd: confirmed, no blockers. All 41 site checks pass. Pushed Dec 23 (the owner typed it).

### Log — Scoring code for J33, J34 part A and J39 with J30 (Dec 23, branch `jan-code-dec23` off main 98cad5e)
- Owner, on starting the code now and running nothing until Week 18 is over: "yes".
- New: scripts/backtests/season_final.py (the guard), j33_rookie_order, j34_line_days, j39_neutral (PLAN.md and code in each), tests/proj/test_jan_labs.py. The plans' text moved out of jan_more/PLANS.md. JANUARY_RUNBOOK.md steps 17 to 19; NOTES J33 to J39.
- No page, builder, model or data file changed. Nothing real was scored. Run on real files, without a score of anything new: J33's and J34's step 0 (both equal today's), J39's row check, and the lines' history.
- Tests: 25, all passing; 21 deliberate breaks of the code, all caught (two weren't at first, and got better tests).
- Gemini, the same evening, on 68f55fe: nothing wrong in any of the six points. Not read: the tests, the docs, the plans and the two live builders.
- Checked against the code, all of it holds. Its note that the Raiders' 2020 "last season" falls back to the league average is right and touches 2020 only, which is reported apart. Its point on ties showed the J33 plan's words were
  loose: a player taken in exactly half the drafts has no slot either. Words fixed, code the same.
- Claude's mistake: the bundle asked Gemini for a J7 bar on four Tuesday weeks (it said 3 of 4). JANUARY_PROCESS §7 had stopped week counts on Dec 20. J7's Tuesday reading is its 2022-2025 backtest on Tuesday's lines; live weeks only veto. NOTES, the runbook and
  the J34 plan now say so.
- Owner, on writing J7's plan and script next: "yes". New: scripts/backtests/j7_lines_step (PLAN.md, lab.py), tests/proj/test_j7_lab.py (14 tests; 28 deliberate breaks, all caught, two after better tests). Runbook step 20.
- What changed from the old J7: the yardstick is the learned mix the page has shown since Dec 22, not the blend; it must pass on closing and on Tuesday's lines; 2026 and the live record can only veto.
- Run on real files: step 0 only (the step equals scorecard.py's on every saved snapshot; the shown number rebuilt equals Dec 22's printout). Nothing scored.
- Gemini, the same evening, on 372bbfe: nothing wrong in any of the seven points; the Tuesday reading is harder than a real Tuesday, the learned mix is the right yardstick, three vetoes are the right number. Not read: J7's tests, scorecard.py, lines_asof.py
  (read in the bundle before), confirm.py, slib.py, nocons.py.
- Checked on the real files, no scores: nobody is on the field twice. At most 55 player-weeks since 2022 (72 of about 216,000 projected points, 0.03%) could be counted twice, men whose Sleeper ID has no match: too few to matter. One reason it
  gave is off, its conclusion right: the mix's weight on the expert ranks is 0.35, not 0; with the ranks off there is nothing to weigh, so mixed = today's blend.
- Needs: the owner's `push`.

### Log — Every number on League, Trade Calc and Trade Chart against Sleeper (Dec 24, branch `check-dec24` off main 251b23a)
- Owner: check every number on the three tabs for the four leagues, bugs only, own branch, no push, a report for Fable and Gemini.
- index.html: `playoffRun` (new), the draft order in `syncLiveSleeperAndFC`, `noValue` and `freeCuts` (new), the trade card's roster lines, `renderWaiverDrop`, `evalIds` / `calibrateAdj` (a flag), `renderTradeHistory`, the team detail's roster, `renderSellCard`'s words, the header line, the balance chips, the card's games-without-a-snap lines, Ask AI's line on the two scales, two What changed lines.
- New: scripts/backtests/draft_order, scripts/backtests/roster_cuts, tests/site/check_order_cuts.mjs. Changed: tests/site/moments.mjs (post_season), tests/site/check_new_year.mjs (the new order; two lines that move with the day's data), tests/site/check_ask_ai.mjs (the scale line), scripts/log/card_log.mjs (a field's description), site-checks.yml, tests/site/README.md, NOTES.
- No model, weight, odds, tier or price changed; no NUMBERS rows. Backtests: draft order 1.93 picks off to 0.40 (60 picks, 9 drafts), 1.30 to 0.32 on 273 other leagues; cut and spot lines wrong 2,633 to 0 of 24,000.
- Gemini, Dec 24, on f8c046d: no blockers, keep all 13 rows. Its optional guard isn't needed (NOTES).
- Owner, Dec 24: yes to spare defenses as the first cut; the draft order as built, D's from its three drafts. "Push when ready". Pushed Dec 24.
- Still to come: Fable's pass.

### Log — Prop logger on Thursdays and Fridays (Dec 24, branch `props-thu-fri-dec24` off main 0828f8f, not pushed)
- Owner, on adding Thursday and Friday runs so those games' prop lines are saved too: "Yes". For Gemini to check first; nothing goes live until he types `push`.
- propslog.yml: three cron lines (Thu 22:07 UTC September to December, Thu 15:37 November and December, Fri 15:37 September, November and December) and the comments above them. NUMBERS: N228 (new, run times), N126 (runs a week), the section's branch name.
- New: tests/proj/test_props_schedule.py (6 tests, by hand, no network). The logger, its other three lines, every page, model and data file are unchanged.
- Kickoffs since 2020 (2026 as scheduled) with a run in the 48 hours before, old lines then new: Thursday 0 to 129 of 129, Friday 0 to 10 of 10, Saturday 39 to 51 of 51 (the 1pm games). Wednesday (5) and Tuesday (4) games still have none: the manual button.
- Tests: 6 and the logger's own 22, all passing; 12 deliberate breaks of the schedule, all caught.
- Found, not changed: a week's file also takes the next week's early games (the 7-day window, N121) and, after Week 18, playoff games; `load_week` in props_implied.py reads them all. Filter by kickoff before the January props lab.
- Gemini, Dec 24, on 90d99bc: no blockers; the wrong-week filter waits for January. Its one edge case, a 1pm Eastern Saturday game in January, would have no run in its last 48 hours: none since 2020, and the manual button covers it.
- One correction to its reply: the five Wednesday games since 2020 are 2020 (1), Christmas 2024 (2) and 2026 (2: the opener and Thanksgiving Eve). None is left this season; look again when the 2027 schedule is out.
- Pushed Dec 24 (the owner typed it).

### Log — J64: when our number and Sleeper's are far apart (Dec 24, branch `jan-gap-dec24` off main 9fd76d6, not pushed)
- Owner, on writing it up for the January list: "Yes." Plan and code in one commit, before any run on 2022–2025 (rule 10). For Gemini to check first; nothing goes up until he types `push`.
- New: scripts/backtests/j64_gap (PLAN.md, check.py, peek.py, out/peek.txt), tests/proj/test_j64_gap.py. NOTES J64, JANUARY_RUNBOOK step 21, and the line above that the prop runs were pushed.
- No page, builder, model, number or data file changed; no NUMBERS rows (the lab's own cuts are in its plan).
- Run: peek.py only, on 2026 Weeks 13–15, which had been seen. check.py hasn't touched real data: its input is rebuilt in January, and the guard stops it until the season is final.
- Tests: 12, all passing; 18 deliberate breaks of the check, all caught.
- Claude's mistake: the first quick look, given to the owner in chat, said Sleeper was closer 32 of 41 times and read it as a warning. On averages the number on the page was about right for those players. The plan reads averages and squared error for that reason.
- Gemini, Dec 24, on 20ae236: no blockers, all five points confirmed (a check rather than a look; the rule; check.py against the plan; one capped form; worth its place). Checked: the guard does run before step 0 and the bands. The 2% it quotes for a false alarm is Claude's own simulation, not a second one.
- Pushed Dec 24 (the owner typed it).

### Log — J65, the draft list (Dec 24, branch `draft-list` off main a7d2add)
- Owner: optimize rookie drafts by league settings; "Back test it. Find something that works."; "Yes. It could be a toggle that just automatically sorts the prospects."; "We better have fable and Gemini double check your work."
- New: scripts/backtests/draft_list (PLAN.md, lab.py, jan.py, sim.c, market_orders.csv, locked_2024.csv, out/), data/draft-list.json, tests/site/check_draft_list.mjs with its fixture, tests/proj/test_draft_list.py.
- draft-board.html: `DL`, `DLO`, `dlRow`, `dlCurve`, `dlWorth`, `dlValue`, `dlRank`, `byList`, `dlNote`, `dlNext`; the sort button; the note's box is a div. The three old sorts, ghost picks and odds are unchanged (check_draft_board 46 of 46). NUMBERS N229 to N231, NOTES J65 and the Draft Board entry, runbook step 22, a site-checks step.
- Result, classes 2011-2023: +17.0% over the market [+8.5, +26.0], up in 12 of 13; superflex 8-9%, one QB 22-28%. Not a clean test (PLAN.md). 2024-2026 results not opened.
- Tests: 18 page checks, 6 lab tests; the January run rehearsed on scrambled stats outside the repo.
- Fable's read (Dec 24): its own rebuild gives +17.2%, no leak found, verdict "ship labeled, with the claim cut down first". Rerun here (`lab.py --checks`, out/checks.txt) and taken: item 6's real-draft numbers were the sandbox's and wrong (+16% is +9%); the page no longer quotes a one-QB gain; superflex and one QB judged apart in January; the label stays through the 2025 class; the 14-class clause dropped.
- Branch pushed Dec 24 (the owner typed it); not on main and not live. Renumbered that afternoon: it was J64, N228 to N230 and step 21 until main took those. Pushed again that evening after the renumbering.
- Fable's second read, in another chat (S1 to S10), and Gemini's. That chat pushed its own version the same evening (0baf6ee, 4c864f4; the owner typed "Push it"), with the weight and 2005-2010 decided and not run. This branch had the same fixes and ran both, so the merge keeps this one; from the other it takes the fuller runbook step 22. Its open item, check_draft_board stopping after 7 there: all 46 pass here. The page: a rookie with no odds keeps his market place exactly, the note says what was read at the nearest, January's outcome and the off switch come from data/draft-list.json. The weight is 0.75 (the check filed first: +7.9% over the managers' own picks in 162 real drafts); `locked_2024.csv` is the 0.75 lists. older.py: 2005-2010, superflex +3.6%, no better than with draft slot; the RB odds rebuilt to the file on record.
- Found here, by neither review: "mkt N" was his rank among those left, not the market place his list place came from. Fixed, with a check.
- Gemini's one condition on the rule (the behind-the-market line has to be prominent): it prints beside "In testing", outside the fold.
- Tests: 21 page checks, 35 without a browser, 8 lab tests, the board's 46. Needs: Gemini's confirmation of what changed after its read, the 2024 class, the owner's `push`.
- Live Dec 24, evening. The owner, to the other chat (Fable): "Push everything"; asked whether that meant the draft list merged to main and live now, ahead of the January test, during the playoffs pause and before Gemini's last confirmation: "Yes". Main merged into the branch (the New layout commits, no conflicts), then main moved up to it. Changed in the merge commit: PLAN's status, NOTES (the Draft Board entry and Audit status), this log. No code. Fable also reran the weight's check and the 2005-2010 line in its own code before seeing they were here: the lock, history.json and the fixture came out byte for byte, the older classes' eight figures to the digit, and the replay on a drafts file built that evening +10.2% on 193 drafts (here +7.9% on 162). Its copies were not pushed.
- Gemini confirmed that night, on a44f658: S10's outcome from the file, the behind-the-market line outside the fold, "mkt N", the weight's words, the older classes' line and the whole note; no blockers. PLAN.md's two 0.5 leftovers it found ("half" for the two parts; the looser room's figures) checked against out/checks.txt and fixed; no code, page or number changed.
- Still owed: the 2024 class in January, by PLAN's rule.

### Log — Saved prices for the site checks on a push (Dec 24, branch `saved-prices` off main f9d25c6; pushed the same day, the owner typed it)
- Owner: stop the false alarms in the site checks; saved prices on a push, live on the daily run, tests only, no push until he types it.
- New: tests/site/prices.mjs (the one place that reads `PRICES`; run, again, save), tests/site/check_prices.mjs (74 checks), tests/site/fixtures/prices-2026-12-24 (22 files, main's own of 3bec943, byte for byte).
- Changed: .github/workflows/site-checks.yml (every page check through prices.mjs, a group for each kind of run, a last step in each job, a prices box for runs by hand), tests/site/check_data.py (stops on a folder with saved prices), tests/site/check_scout_audit.mjs (SC-B2) and
  tests/site/check_order_cuts.mjs (B), which could fail on timing; tests/site/check_matchups.mjs (part D: two teams made up whole, so neither prices nor projections move it); tests/site/README.md, NOTES.
- No page, builder, model, number or data file changed; no NUMBERS rows.
- Tests: every check on the saved prices with the site's own price files emptied; six other price sets from git; ten faults in the page and 14 in prices.mjs, all caught; five in the workflow file, all caught. Checks that still lean on the day's prices are in the NOTES entry.
- GitHub, Dec 24, run 51716069345 (on 0df7438, the commit after these): all five jobs passed, 45 steps on the saved prices and none on live. The run before it (51713616867) was cancelled by that push.
- Owner, Dec 24, asked whether to fix part D before the push: "Yes. Then push." Pushed Dec 24.
- Still owed: Gemini's pass (it went up ahead of it), and a look at the first daily run on GitHub.

### Log — AGENTS.md points every agent to CLAUDE.md (Dec 25, branch `agents-md` off main a2cfd33; branch pushed the same day, the owner typed it)
- Owner: add an AGENTS.md at the repo root that tells every agent to read and follow CLAUDE.md; a pull request, then stop for his review. Nothing goes up until he types `push`.
- New: AGENTS.md. No page, builder, model, number or data file changed; no NUMBERS rows. Wording only, allowed on main before Week 18 ends.
- Tests: none cover it (rule 9, light: text with no number and no logic).
- Branch pushed Dec 25 (the owner typed it) and a pull request to main opened. Not merged, not live. Needs: the owner's review and merge.

### Log — Fable's review files start with "fable" (Dec 25, branch `agents-md`, second commit; pushed the same day, the owner typed it)
- Owner: "anytime you need something reviewed, you start the file name with fable since that is who will be reviewing it." Asked about Gemini: "Gemini still helps. Fable is a last line of defense that gives everything a final look over".
- CLAUDE.md: rule 11 (new: `fable-<topic>-<mon><day>.zip` with `FABLE_BRIEF.md` inside, kept outside the repo; Fable's look last, after Gemini's), rule 4's bundle line. tests/check_review_zip.py: reads `FABLE_BRIEF.md` for a zip whose name starts with "fable", `FOR_GEMINI.md` otherwise.
- No page, builder, model, number or data file changed; no NUMBERS rows. Docs and a test tool, allowed on main before Week 18 ends.
- Tests: 6 of 6 as expected; old checker fails A and F (and reports the wrong reason on B, passes C), on made-up zips outside the repo.
- Pushed Dec 25 (the owner typed it) to PR #1. Not merged, not live. Needs: the owner's review and merge.
