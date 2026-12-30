# January pre-work: P3 (Schedule Edge pull) and Lab F (K / D/ST early-season prior)

Drafted Dec 18 2026, **not run** (owner, Dec 18: "draft the brief test plan ... so they're ready to run after Week 18.
Don't run them"). Branch `swarm/dec-updates`, shadow mode. Nothing in `data/`, `scripts/proj/` or `index.html` changes
until Gemini has audited the results. Everything below is fixed before any run (the bar can't move after a look).

Already on the branch for this: `lab_variants.py` (one patch per variant in a copy of the live builder; out-of-sample
projections 2021 on) and its `base` run (Dec 18, the builder unchanged; reused by Gate 2, `out/gate2_range_blend.txt`).
The variants below are already defined in it (P3_k0, P3_k2, P3_k8, P3_k16); none has been run.

## P3: the Schedule Edge pull inside the projection (`sched_edge`, NUMBERS P3)

**Stopped (Dec 21, Fable review 9):** the owner's Dec 20 call dropped the weekly second looks (JANUARY_PROCESS §7), and
P3 is one. It is not run; the text below stays for the record.

- **What it is.** `build_proj.py` L300: `sched_edge = cum / (n + 4)`, the opponent's points allowed to the position
  above league average, shrunk toward 0 by 4 games. Hand-set Dec 4, never tested inside the model. The page's own
  Schedule Edge rating is a different number (index.html; its lab kept it unshrunk); P3 only moves the projection's
  input.
- **Variants:** k = 0 (no shrink), 2, 8, 16 against the live 4.
- **Rows and window (rule 5):** the live recipe's out-of-sample projections (training from 2013, N1), scored
  2022-2026 (2026 through Week 14; the seasons with a full earlier window of the 2021+ dump: 2022 is the first
  season scored, as in Stage 2.5). The shown number: the blend on 2022-2025 (Sleeper's archive).
- **Measures:** MAE (primary), RMSE, bias, Spearman within week; by position and week slice (1-4, 5-8, 9-12, 13-18).
- **Bar (Stage 2.5's, unchanged):** pass only if all hold: the MAE range (paired week-cluster bootstrap, 3,000
  resamples, 90%, Bonferroni k = 4) is below 0 on ours; better in 4 of 5 seasons; Spearman not worse on the full
  sample; and the blend's MAE on 2022-2025 not worse (full-sample difference <= 0). A variant must move at least one
  prediction by more than 0.1 (non-degenerate), or it fails.
- **Lookahead:** `sched_edge` is built with `merge_asof` on week + 0.5 (strictly before); the leakage audit
  (`tests/proj/check_asof_leakage.py`) runs on the winning copy too.
- **Result use:** a pass changes the 4 in L300 and NUMBERS P3 in the same commit; no pass writes the result into P3
  (status "Tested", the 4 kept).

## Lab F: the K / D/ST early-season prior (Stage 2.5 item F)

**Run Dec 18 2026: failed for K and D/ST** (out/lab_f.txt; NUMBERS P11, P13). This heading said "never run" until Dec 21; the January re-run below is dropped.

**Changed Dec 21 (Fable review 9; owner: K / D/ST is its own dataset).** Lab F's kicker part and the kicker lab
(k_drive_stall) both change the kicker's early-season level, and Lab F scored 2026, the kicker lab's holdout.
- Lab F's **kicker part runs first, on 2002–2025, under the kicker lab's bar**: pair order decides, with bias-matched
  MAE and raw bias as guards.
- The kicker lab then takes Lab F's result as its incumbent if it passed.
- The **D/ST part** keeps Lab F's design, scored under bias-matched MAE with the same 2026 holdout rule.
- Both count on the new K / D/ST dataset's budget (2 looks).

- **What it is.** `kdst_log.ours()` (L115, L127) and the page's mirror of it (index.html L8990 D/ST, L11368 K) shrink
  each team toward this season's league average: D/ST own pace = (points + 16 x league average) / (games + 16); K =
  (points + 8 x league average) / (games + 8). Early in the season the league average carries most of the weight.
- **Variant:** the shrink target becomes w x the team's own last-season rate + (1 - w) x this season's league average
  (last season's rate re-centred on this season's league average, so a league-wide scoring shift isn't carried over),
  for Weeks 3-8 only; Weeks 9+ unchanged. Same 16 / 8 game weights. A team with no last season (none since 2002)
  keeps the league average.
- **Weight w:** grid 0.25, 0.5, 0.75, 1.0, picked walk-forward: each test season uses the w with the lowest MAE on all
  earlier seasons from 2000 (so no season picks its own w).
- **Rows and window (rule 5):** every team-week with a K or D/ST score in data/stats (K 1999-2026, D/ST 1999-2026
  since the Dec 18 backfill), Weeks 3-8, lines from games.csv as in `scripts/backtests/k_accuracy/`. Scored 2002-2026
  (2000-2001 only train the first w). Weeks 9-18 scored too, as a no-harm check (the variant leaves them unchanged,
  so they must match base exactly: a non-zero difference there is a bug).
- **Measures:** MAE (primary), Spearman within week, and the FantasyPros accuracy gap (3-season slot average,
  top 12) for comparison with the Dec 18 FantasyPros lab.
- **Bar:** for K and D/ST separately: the MAE range (week-cluster bootstrap, 3,000, 90%, Bonferroni k = 2) below 0 on
  Weeks 3-8; better in at least two-thirds of the seasons; Spearman not worse. Non-degenerate: the variant changes at
  least one Weeks 3-8 projection by more than 0.1.
- **Failure injection (rule 4):** a team with no last season must get exactly the base projection; a season file
  without K or D/ST rows must leave that season out, not score it as 0.
- **Result use:** a pass ships in both kdst_log.py and index.html (they must stay the same model), with the K / D/ST
  checks (`tests/site/check_kdst.mjs`) and a parity test that the two give the same numbers on a played week.

## Hand-set numbers in this plan (rule 6; NUMBERS rows go in with any promotion)

| Number | Value | From |
|---|---|---|
| P3 grid | 0, 2, 8, 16 games | this plan (around the live 4; no source) |
| Lab F grid | w = 0.25, 0.5, 0.75, 1.0 | this plan (no source) |
| Lab F weeks | 3-8 | Stage 2.5 PLAN, item F |
| Bootstrap / seasons won | 3,000, 90%, 4 of 5 (P3), two-thirds (Lab F) | the lab convention (NOTES section 6), Stage 1's bar |
| Gap top N | 12 | the FantasyPros lab (a 12-team league's starters) |

## Not in this plan, ready in the harness

`lab_variants.py` also defines P2 (baseline pull 2 / 8), P1 (position priors x 0.75 / x 1.25) and R4 (ridge alpha
10 / 200, leaf size 20 / 80, ridge share 0.3 / 0.7). Not run (Dec 18); they need the same bar with their own
Bonferroni k when they are.

## January confirmation rules (owner, Dec 18; filed before any 2026 Week 15-18 result exists)

### P1 × 0.75, R4 alpha 10, R2 last 3 → 2 (the three that passed the Stage 2.5 bar)

**Changed Dec 21 (owner, after Fable review 9):** these are **re-scored under bias-matched scoring** (JANUARY_PROCESS
§7), not confirmed on four weeks of plain MAE. P1 × 0.75 lowers the projection level, which is what bias matching
exists to catch. **Closed Dec 28 2026: the owner dropped all three** (R2 after one more test, r2_last2). Nothing below runs; the rules are kept for the record. (Until then: each shipped only if it passed the January bias-matched bar.)

- Rows: 2026 Weeks 15-18, the weeks no variant search saw. Dumps from `lab_variants.py` after the season's data
  refresh: `base`, `P1_x0.75`, `R4_alpha10`, `R2_l3to2` and `COMBO_P1R4R2` (all three patches together).
- Ours: each variant's MAE on Weeks 15-18 against base's. The blend: Sleeper's pre-kickoff number from that week's
  data/projlog snapshot (the last before his kickoff, as scorecard.py) + BLEND × (variant − Sleeper).
- Each of the three ships only if **both** its ours MAE and its blend MAE on Weeks 15-18 are not worse than base's
  (full-sample difference ≤ 0; four weeks are too few for a range).
- They ship only as a set and only if `COMBO_P1R4R2` also holds: not worse than base on Weeks 15-18 (ours and blend),
  and on the blend over 2022-2026 Weeks 15-18 included (Sleeper from the archive through 2025, the projlog for 2026)
  its MAE not worse than base's. If any condition fails, today's values stay (P1, N5's alpha 50, N2's last 3).
- Reported, no rule: the same tables per position, and Weeks 15-18's ranges.

### TE ranges' lower tail (Gate 2, `qgbm_swap`)

- After the season: `gate2_range_blend.py` with 2026 added (Sleeper's 2026 numbers from the projlog snapshots). **(Dec 30: not this one any more.** The script reads 2022-2025 only; J86, `range_fix2`, asks the same of every end at every position with 2026 in.)
- If 2026 alone has 17-23% of TE games below P20, 2023's 16% was noise: `qgbm_swap` stays, nothing changes.
- If 2026 alone is also under 17%, the TE lower quantile is reopened (its own plan and rule before any change).
  Above 23% is the other direction and is reopened the same way. The pooled 2022-2026 figure is reported beside it.
