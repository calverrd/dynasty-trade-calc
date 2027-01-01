# P-04: every prospect model on Years 1–3 hit labels

Filed 2026-12-15 07:38 CST, before any run and before any code for it exists. No data or odds change from this plan:
the playoffs pause holds, and the run waits for the 2026 season's final regular-season stats (after Week 18). From
the owner's request of Dec 15 (Gemini's draft, every fact checked on the code at de86171). The changes from that draft,
and why, are listed at the end.

## Why

The WR, RB and TE labels (`up`, `safe`) count a hit season at any point so far: the owner's Hit Rates sheet tier, else
nflverse's best 8+ game season through the newest season (build.py; NUMBERS N48). A 2012 class has had a dozen seasons
to hit and a 2023 class three, so the same odds number means a different event by class. QB's labels are already Years
1–3 (qb_model.py). This puts every position on one event. It's a structural alignment, not a feature search. The
change is the owner's call on that principle, and the run reports rather than decides it (with one stop rule, step 6).

## 1. Labels

- A hit = a regular-season season with 8+ games and PPR PPG at the mark, in NFL Years 1–3: season in {yr, yr+1, yr+2}.
  Source: nflverse stats_player_week (`season_type == "REG"`), the files and code season_counts() already uses
  (wr_model.py L64).
- Marks unchanged (N47): WR 14+ (`up`) / 12+ (`safe`); RB 15+ (`up`) / 12+ (`safe`); TE 12+ (`safe`, its headline) /
  17+ (`up`). TE keeps its order: `head = ("safe", 12)`, `second = ("up", 17)` (rbte_model.py L41), so its 12+ and 17+
  columns don't swap. TE scoring keeps its `tep` setting as today (rbte_model.py L41).
- QB: the marks and window are unchanged (already Years 1–3, 20+ / 16+, 6-point passing TDs; qb_model.py). **But the
  labels can move:** JANUARY_PROCESS §1's pass-attempt rule changes which QB seasons count (Fable review 9). The QB
  parity check (the rebuilt labels against qb_model.py's, every changed player listed) runs before the switch.
- The owner's Hit Rates sheet stays the source of the career hit columns on the pages. For the labels, nflverse decides.
  The run lists every player whose sheet tier and nflverse Years 1–3 flag disagree for a season inside Years 1–3
  (Gemini counted 8), so the owner can see each one.

## 2. Which classes

- **Settled** = 3 NFL seasons played: `yr <= lcs − 2`. The run sets `lcs = 2026` explicitly once the 2026 regular season's
  stats are final. Reason: the builders' own rule, `lcs = year − 1 if month >= 3 else year − 2` (qb_model.py L213),
  still says 2025 in January. So the 2024 class settles in this run only by setting it. Shipping in January means
  changing that rule in the builders too (a documented change, the owner's call at ship time). Otherwise it waits for March.
- **Window** (CLAUDE.md rule 5): every class the data supports. The files start at 2011 (build.py `PD_FIRST`). A 2009
  start (65 more WRs) is F3's test at the Feb 20 rebuild, with the input fixes it needs, so this run uses 2011–2024 for
  every position. **(Dec 28: F3 is struck. The owner set 2011 as the floor, CLAUDE.md rule 5, so a 2009 start is out and
  2011 is the start by rule. This run's window doesn't change.)** The printout states the window and its counts (classes, players, hits) per position.
- Today's 66 WR / RB / TE rows from 2024 marked `st: 'oof'` with `b2s` null (35 / 19 / 12) get labels once 2024 settles.
  The run counts them in, and says so.

## 3. Fits and scoring

- Each position's shipped fit, unchanged except for the labels: WR logistic C 0.2; TE logistic C 0.3; QB C 0.3; RB ridge
  alpha 5 on log1p(best two-year PPG), then a one-input logistic to each mark (N49, rbte_model.py L278–295). The fits
  use the production code (imported or run), not a rewrite (rule 3).
- Views: leave one class out (every settled class) and walk-forward from 2016 (train on earlier classes only: 2011–2015
  is the first five-class training set; 2016–2024 scored).
- Metrics: held-out log loss (primary), Brier, AUC, and era calibration (classes 2011–2016 vs 2017–2024; predicted vs
  actual by odds band). Ranges are 90%, from 3,000 resamples of classes (class blocks, as R30's): a class's players
  share one draft and one league environment.
- Every printout stamps the population (`st` and classes), the target (mark, Years 1–3, nflverse REG, 8+ games) and the
  snapshot (commit and file versions). Full-sample differences and resample means are labelled apart (rule 2).

## 4. Challengers (each rule written here, before the run)

**Dec 21 (owner's budget rule, Fable's priors, review 9b):** all of step 4 waits for 2028; none of it is scored in
January.
- The two RB receiving forms are struck: "reshaped receiving shares" is a stopped line.
- The TE yard-share forms (8% and 5%) and the RB fit-form swap (5%) fall below the prospect dataset's 8 slots.
- The rules below stay for when they run.

All are scored on the new labels, against the position's own new-label fit.

- **TE 12+ with receiving-yard share.** Add final-season receiving-yard share to the 12+ fit (today pick only), two
  forms: capped at 22% (N55's cap) and uncapped. **These two are the TE variants** (Dec 21, Fable review 9 found three
  lists disagreeing). The go-checklist's HaSS, weight-over-258 and 0.30-cap forms are out: size and speed are a stopped
  line (jan_ideas_lab, "Stopped"), and 0.30 was a third form of one idea. Adopt one only if 12+ held-out log loss improves with the 97.5th
  percentile of the difference below zero, walk-forward 2016+ improves (point estimate), and 17+ is not worse (point
  estimate). The bar is Bonferroni for two forms (the draft's 90% range is the bar for one test).
- **RB fit form.** Ridge(log1p(b2s)) then logistic, against a direct L2 logistic on the same inputs (C 0.3, as TE / QB).
  A same-input swap. ~~Point estimates decide~~ (struck Dec 21, Fable review 9: JANUARY_PROCESS §2 says **keep the
  ridge unless the range clears 0**). The direct fit replaces the ridge only if its 15+ held-out improvement range is
  below 0 and walk-forward 2016+ goes the same way, and it's not worse at 12+.
- **RB receiving input.** Final-season reception share (`rs`, today) against (a) best-season reception share and
  (b) best-season receiving yards per team pass attempt, from the sportsdataverse college box scores the builders
  already read. Each replaces `rs` (one at a time). Adopt only if 15+ held-out log loss improves with the 97.5th
  percentile of the difference below zero (two tests, Bonferroni, as Labs 44 / 45), walk-forward 2016+ improves, and
  12+ is not worse. Related: F9 (Lab 44's N3 retest, a different form, after the 2025 class settles) is separate and
  unchanged.
- **WR breakout, report only.** The shipped early-breakout cutoff (eb ≤ 20.0) against Form D (breakout age as a number,
  plus a no-breakout flag) on the new labels. The decision stays with F2 at the Feb 20 rebuild, after the F1 / F8 input
  fixes.

## 5. Downstream, report only

- Tiers (R30, N53): counts and class-resample separation per position on the new labels, WR / RB on five tiers and
  TE / QB on four. Includes the QB four-tier recheck with the 2024 class settled, tiered both on unrounded odds (today)
  and on odds rounded to one decimal (Ask B option 1; Jake Locker's row moves).
- The young-player BUY check (N85): which current pre-draft players move in or out of its tiers.
- Draft Capital Delta: model odds minus a pick-only fit's odds (log pick alone, same labels, held out), the spread per
  position, and the players with the largest gaps.
- What the pages would show: tier hit rates on the new labels, beside today's.

## 6. Stop rule

If a position's new-label fit loses to its current fit when both are scored on the Years 1–3 outcomes (held-out log
loss, the 90% range of the difference above zero), stop and report: that means something is wrong in the new labels
or their join, not that the change is bad.

## 7. J20 schema (spec only; built with P-04)

`yr_ppg` in data/predraft-{wr,rb,te,qb}.json: per drafted row, PPR PPG by NFL season from Year 1 to the newest complete
season, null for a season under 8 games (or not played), the same scoring as the position's marks. From it, "hit by
Year 1 / 2 / 3" cohort rates use only classes with that many finished seasons and never pool across them (J20). The
check_data shape guard learns the new field in the same commit.

## Hand-set numbers in this plan (rule 6)

| Number | Source |
|---|---|
| Years 1–3 window | QB's (qb_model.py, N48); the owner's "one window for every class" (NOTES, the hit-labels bullet) |
| 8+ games | N48, unchanged |
| Marks | N47, unchanged |
| Fit strengths, TE 22% cap | N49, N55, unchanged; C 0.3 for the RB direct fit is TE's / QB's |
| Walk-forward start 2016 | The first year with five earlier classes to train on (2011–2015); the same start as F2 / Labs 44 / 45 |
| Era split 2011–16 / 2017–24 | No source: roughly halves the window. A calibration view, not a gate |
| 3,000 resamples, 90% / 97.5% | The labs' convention (R30, R50); 97.5% = Bonferroni for two tests (Labs 44 / 45) |

Each number that ships gets a NUMBERS.md row and a comment at its line in the same commit.

## Changes from the Dec 15 draft

- **`lcs` stated (step 2).** The draft assumed the 2024 class settles after Week 18. The builders' rule says otherwise
  until March.
- **Window reason stated (step 2):** the 2009 start is F3's test in February. That's a named reason (rule 5), not a
  copied window. (Dec 28: the reason is now the 2011 floor itself; F3 is struck.)
- **TE challenger bar:** the 97.5th percentile for two forms, not a 90% range for each.
- **Class-block resamples named** as the range method.
- **Stop rule added (step 6).**
- **The draft's ">" vs ">=" fix is dropped:** all three builders already tier with `>=` (wr_model.py L45, rbte_model.py
  L406, qb_model.py L299). The only boundary change left is rounding before tiering (Ask B option 1), reported in step 5.

## Pre-flight findings (swarm Pass #3, Dec 17; `preflight.py`, output in `preflight_out.txt`)

Read-only, one run on repo 9f19515 with the nflverse combine file and the 2013 and 2024 weekly files downloaded Dec 17.
Population and target are stamped on every line of the output; the counts below are copied from it.

- **Labels must stay on nflverse (step 1 as written), not `data/stats`.** The site's stats files leave out a player's
  0-point weeks (2013: 232 nflverse REG rows only in nflverse, 2024: 203, every one 0 points), so games played and the
  8-game bar come out differently. The files' `fl` is every lost fumble (return plays too), so 26 to 35 player-weeks a
  season score 2.0 points below nflverse's `fantasy_points_ppr`. Schema otherwise clean: 28 year files (1999–2026) with
  the index's columns, no row past a file's own week count (17 through 2020, 18 from 2021), no week twice, every id in
  `players.json` inside its span; 2026 not final (14 weeks).
- **TE 17+ is thin on Years 1–3.** Drafted TEs, classes 2011–2023, from `data/stats` (which, with 0-point weeks left out,
  if anything counts more hits): 4 at 17+ in Years 1–3, against 9 on the shipped label. 12+ is 27 against 32. A fit or a
  Bonferroni bar at 17+ on 4 positives can't separate challengers. **Decided (owner, Dec 17): report-only**, see below.
- **Shipped labels vs Years 1–3** (drafted, 2011–2023; shipped = the sheet where it has the player, else nflverse any
  season): WR 12+ 95 → 79, 14+ 68 → 57; RB 12+ 87 → 74, 15+ 50 → 42; TE 12+ 32 → 27, 17+ 9 → 4. A few go the other way
  (shipped 0, Years 1–3 1): WR 14+ 2, RB 12+ 2, TE 12+ 1. Step 1's disagreement list covers these.
- **The 2024 class:** settled for Years 1–3 only once `lcs` reaches 2026 (March 2027 by the builders' rule), as step 2
  says. `CLAUDE.md`'s Post-Week 18 checklist (#4) assumes Week 18 settles it; the plan's explicit `lcs = 2026` override is
  what makes that true.
- **TE athleticism challengers (step 4):** nflverse's combine file (8,968 rows, 2000–2026) has ht, wt, forty, bench,
  vertical, broad jump, cone and shuttle. It has **no 10-yard split** and **no RAS** (a third-party composite). A HaSS vs
  RAS challenger can't run on free data, and the 10-yard split claimed for Fannin can't be checked here. Drafted TEs,
  2011–2024: 195; 167 have a combine-file row (by pfr id). Missing among those: forty 14.4%, vertical 24.6%, broad 27.5%,
  cone 38.9%, shuttle 35.3%. The dataset's forty agrees with the combine file on all 140 TEs that have both.
  **3 TEs carry `no_forty = 1` but have a combine forty** (Charles Clay 2011, Evan Rodriguez 2012, Drake Dunsmore 2012).
  Root cause below; fixed in the January rebuild before any TE no-forty or weight input is tested. Fannin (2025): forty 4.71, cone 6.97, shuttle 4.39, HaSS 100.95 in
  the dataset. Loveland (2025): at the Combine, no drills, `no_forty = 1`, no HaSS.
- **Joins:** every drafted WR / RB / TE in the combine file (810, 2011–2024) is in the dataset. 3 drafted dataset rows
  have no gsis id (late picks, sheet-labeled). 81 drafted players have no row in any stats file. They are late picks
  who never recorded a stat: 71 in rounds 6–7, the earliest pick 67.

## Decisions (owner, Dec 17; they override anything above that disagrees)

- **TE 17+ on Years 1–3 is report-only.** Descriptive counts by class only: no fit, no challenger, no bar. Years 1–3
  grading for TEs is on 12+ (and the starter marks). The shipped TE 17+ output is untouched.
- ~~**Pass bar for every challenger:** beat the `log_pick`-only baseline on both LOCO and walk-forward log loss, and
  keep the calibration slope's 90% class-block range covering 1.0.~~ **Struck Dec 21 (Fable review 9):** JANUARY_PROCESS
  §2 replaced it. A challenger beats today's model, not pick-only, with the range below 0, and the calibration-slope
  gate is dropped. §2 decides every challenger here; the Bonferroni split across a family's forms stays.
- **The combine join drops off-position workouts (root cause of the `no_forty` disagreements).** `scripts/predraft/build.py`
  L71 keeps combine rows only when the combine position is WR / RB / TE (`cb.pos.isin(POSS)`). A player drafted at one of
  those after working out as FB (or CB/WR) loses his combine row, so ht, wt, forty and the combine flag go missing and
  `no_forty` becomes 1. Run Dec 17 on the dataset against nflverse's combine file (drafted rows with a combine row,
  classes 2011–2026): **11 players**. 7 RBs listed FB (all Day 3: Owen Marecic, Anthony Sherman, Shaun Chapas, Stanley
  Havili, Bradie Ewing, Tommy Bohanon, Nick Bawden), 3 TEs listed FB (Charles Clay, Evan Rodriguez, Drake Dunsmore),
  1 WR listed CB/WR (Travis Hunter, 2025). 9 of the 11 have a forty on file but `no_forty = 1`. All 11 lack a weight.
  **This also touches the shipped RB model's no-forty input** (Day 3 picks only, N54): 6 of the 7 RBs ran. Fix (January
  rebuild, no `data/` edits during the playoffs pause): match a drafted player's combine row by pfr id whatever the
  combine position, and keep the position filter only for undrafted rows. Then rebuild the dataset and refit, and report
  the RB model's change from the fixed input on its own, before P-04's relabel, so the two effects aren't mixed.
