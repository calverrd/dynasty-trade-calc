# Prospect ideas for after the January refit (pre-registered Dec 20 2026, from Fable's third review)

Fable read the full record (tests 1–8, near-miss rounds, Labs A–B, P-04, the frozen WR EPA spec, the discovery run)
and proposed these. **None runs before the January refit sets the new baseline:** the Years 1–3 label, the RB cap,
and the winners. Each test is one form, scored against that baseline under JANUARY_PROCESS.md §2.

## Rules (Fable, adopted)
1. **Screen without outcomes first:** coverage, year-to-year repeatability where it applies, and overlap with the
   current inputs. A test that fails its screen isn't scored. Screens are below.
2. **One form per idea,** chosen on those grounds and written here before scoring.
3. **Cap:** at most **8 new looks per dataset per year** (hand-set, Fable's number). These eight are the 2027 prospect
   looks, and each is entered in `scripts/backtests/REGISTER.md` before it's scored.

## The tests

| # | Test | Position(s) | Form | k | Kills it | Fable's prior |
|---|---|---|---|---|---|---|
| 1 | Sack rate | QB | sacks / (pass attempts + sacks) in the season the rushing share uses, from the college play-by-play; within-season percentile; flag when the play-by-play has no sacks | 1 | fails the bar on 20+ log loss; no career or adjusted versions afterwards | 25% |
| 2 | Early declare, pooled | RB + TE | `early_declare` with one shared coefficient in a pooled RB + TE fit (position terms kept) | 1 | fails the bar on the pooled headline log loss | 20% |
| 3 | Breakout from games-played shares | WR | his receiving yards ÷ team receiving yards in the games he played (game-level usage), with the 20% / 6-game rule unchanged; one form inside F2, not a new lab | 1 | fails inside F2 | 20% |
| 4 | Career starts | QB | count of college games with 15+ pass attempts (hand-set), from ESPN player box | 1 | fails the bar | 15% |
| 5 | Recruiting rating, pooled | all four | `cfb_recruits` rating as a within-year percentile, one coefficient across positions, an unrated flag | 1 | fails the pooled bar | 15% |
| 6 | Shared backfield | RB | `teammate_dc` (already in the RB frame, never scored for RB; WR's test dropped it) | 1 | fails the bar | 15% |
| 7 | Pooled pick slope | TE, QB | each position's log-pick slope shrunk toward the four-position average | 2 | fails the bar at either position | 15% |
| 8a | Pick vs rank (conditional) | WR | `log_pick` minus the typical log pick at that `class_rank`. Runs only if January's class-total check shows totals track the count of early-round WRs | 1 | fails the bar | 15% |
| 8b | No-forty removal (conditional) | RB | `nf_d3` vs round dummies. Runs only if the within-round shuffle check fails | 1 | removal is kept if the incumbent isn't better | — |

## Outcome-free screens
- **Done Dec 20 (frames, classes 2011–2023):**
  - RB `early_declare`: 64% of RBs, correlation with log pick −0.17. TE: 70%, −0.16. Both carry information beyond pick.
  - RB `teammate_dc`: nonzero for 46% of RBs (mean 0.31, max 2), correlation with log pick −0.16 and with best
    reception share −0.05. Low overlap.
- **To do before January:**
  - **(1) Sack rate:** sacks are in the college play-by-play (CSV), not the ESPN player box. Coverage by season and
    year-to-year repeatability for QBs with 200+ attempts. The files are large (disk is tight here), so this runs in
    GitHub Actions or one season at a time.
  - **(3) Game-level shares:** coverage of game-level usage, and repeatability.
  - **(4) Career starts:** ESPN player box has `completions/passingAttempts` per game (CSV). Coverage for drafted QBs.
  - **(5) Recruiting:** `cfb_recruits` exists only as parquet, and this workspace has no parquet reader (pip is
    blocked). It runs in GitHub Actions, where `pyarrow` installs. Coverage through the roster join, and the
    unrated share.
  - **By-product of (5):** the recruit year gives a true first college fall. That fixes the class-year count the
    Dec 20 audit couldn't fix from age, and the pre-draft age rule needed before April.

## Stopped (Fable: the record already says no; not re-opened without a new kind of data)
- EPA forms beyond the frozen WR one: tests 5–6, near-miss items 5–7, TE item 3 and R2-A, RB test 7.
- Tiered fits: test 1, near-miss item 4, R2-G.
- Schedule strength: Lab A.
- Draft age, college seasons and early-declare cut neighbours: Lab B.
- Reshaped receiving shares: tests 2–3 and test 7.
- Size and speed for WR / RB / TE: `wt`, `speed_score`, `hass`, `ht` (all "drop" in the build report).
- Cap share and QB quality for young players: near-miss items 8–9, R2-E, R2-F.
- Landing spot for the prospect odds: the Dec 9 projected-PPG tests and items 8–9.
- Value-chart points for draft capital (they reorder nothing). Pick and rank together (never better than the better
  one, Rounds 1–3 included).

## Where effort goes instead
- **TE** is at its ceiling for new college inputs (best on record −0.0010 RPS; ranges ±0.004–0.005 on 27 hits).
  Effort goes to the Year 2–3 model, where NFL usage arrives.
- **RB** college inputs are nearly spent: tests 6 and 2 above, then stop.
- **A consensus-board archive:** past boards against the pick are probably the best information beyond the pick, but
  can't be backtested without them. The 2027 weekly snapshots start that record. One search for a free historical
  board archive.
