# METHODS.md: how each model works and how it was checked

One section per model: what goes in, what it predicts, how it's fit, which seasons, how it was tested, what the tests
found, and where it is weakest. Every hand-set number is in [NUMBERS.md](NUMBERS.md) by its N / P number. Lab folders
are under `scripts/backtests/`. Results quoted here are the ones recorded in the repo; the source is named beside each.

**House rules behind every test** (CLAUDE.md):
- The plan and pass rule are written and committed before any run.
- Step 0 reproduces the shipped numbers exactly before anything new is tried.
- Each season or draft class is held out in turn, with a walk-forward view once enough seasons exist.
- Resampling is by season or class, never by row, since rows within a season overlap.
- Every season the data supports from 2011 on is used, or the plan says why not (the floor: CLAUDE.md rule 5, Dec 28 2026).
- Anything chosen after looking at results is labelled as such.

**Terms:**
- **Held out:** scored on a season or class the fit never saw.
- **Brier:** mean squared error of a probability.
- **Skill:** 1 − model Brier / baseline Brier.
- **AUC:** how often the model ranks a hit above a miss.
- **MAE:** mean absolute miss.

---

## 1. Trade values (calculator, chart, Trade Finder)

- **What it is:** not a predictive model of ours. Values are the market's: KeepTradeCut and FantasyCalc, refreshed
  daily. FantasyCalc is put on KTC's scale by rank-matching (N79). Its 12-team values are used for every league size
  (N75), and its own TE premium is applied (N80).
- **Our layers:**
  - **Consolidation adjustment:** KTC's formula, with constants fitted to KTC's own calculator; three reference trades
    match exactly (N78).
  - **Per-league auto adjustment:** starts at KTC ×1.00 / Blend ×0.50 / FC ×0.15 and moves toward the league's own fit
    (P15, the owner's setting).
  - **Pick curve:** interpolated between the published anchors (N81–N83).
- **Weak spots:**
  - the pick-curve caps (R40);
  - (the 24-team multipliers of 5 trades are gone: Lab 60 retired them, R41 closed Dec 13).

## 2. Weekly projections (Projections, Lineup, Streamers)

- **Inputs:** recent and season usage and scoring, career form, recency weighting, teammates out, injury status (N2–N4).
- **Target:** next-week fantasy points.
- **Fit:**
  - a ridge regression and a boosted-tree model, averaged 50/50 (N5);
  - then blended with Sleeper's projection by position: our share QB 0.6, RB 0.25, WR 0.3, TE 0.45 (N6). The blend
    weights are the owner's call.
- **Seasons:** trained from 2020 (N1, no reason recorded).
- **Tested:**
  - walk-forward by week;
  - adding the usage, recency and injury inputs as a group cut the miss from 4.74 to 4.72 PPR (2022–2025, N2);
  - the blend weights were fit on 2025.
- **Typical miss, 2026 Weeks 1–12:** QB 6.1, RB 4.7, WR 4.7, TE 3.9 points (N90).
- **Weak spots:**
  - the priors are untested (P1–P5, including the QB 15.5, NOTES J16; the test needs files only GitHub Actions can
    download);
  - the training window (N1);
  - input windows and fit settings not compared (N2, N5).
- **Streamers** (`scripts/proj/build_streamers.py`): a rank band on the week's slate (N8, backtested 2022–2025: 33% of
  listed players usable), with backup floors and reason thresholds (N10–N12). D/ST and K pace priors: P11–P13.

## 3. Role Forecast ("Role Fcst" and "≈ PPG" on the Stats tab)

- **Inputs:** snap share, rush share, target share, air-yard share and PPR PPG, over his last 4 games and over his
  season to date.
- **Target:** PPR PPG over his next 4 games.
- **Fit:**
  - five fixed base weights from a Dec 4 offline ridge fit (N59);
  - a least-squares blend of the last-4 and season reads (N60, about two thirds season);
  - shown as 0–100, where 100 is the 99th-percentile forecast.
- **Seasons:** 2016–2025.
- **Tested** (labs 55–57, held out by season, 5,000 season resamples or a jackknife):
  - **Average miss:** RB 3.39, WR 3.16, TE 2.45 PPG.
  - **Against xFP/G** fitted the same way, it's closer at every position (RB +0.118, WR +0.053, TE +0.086 PPG).
  - **Adding xFP/G, volume counts, or unfreezing the blend:** nothing passes.
  - **Noise floor (descriptive):** it is within 0.02–0.15 PPG of a forecast that knows the player's whole season.
- **Calibration (lab 57):** at WR it reads low at both ends and high in the middle. A quadratic curve fixes that
  (passes; a January candidate, NOTES J17). RB and TE: no fix passed.
- **Weak spots:**
  - the base weights don't reproduce from the repo's refit (R33, to be refit in January);
  - the decile bias at WR until J17 ships.

## 4. Rookie tabs: usage, tags and hit odds

- **Inputs:** usage per game (WR 2.2 × targets + catches + 0.12 × yards + 0.5 × TDs; RB carries + 2.5 × targets; TE
  targets + 10 × snap share; N61) and log draft pick (undrafted = 262, P16).
- **Target:**
  - WR / RB: a 12+ PPG season in Years 1–3;
  - TE: a 12+ season in any year (TEs at 1.5 a catch);
  - elite odds are a rescale of the 12+ score.
- **Fit:** logistic per position and window (Weeks 1–4, 1–8, season), trained on settled classes (N66).
- **Classes:** 2015 on (N68).
- **Tested:**
  - **Leave-one-class-out** for the usage scores. Refitting the WR weights did worse; TE's ×10 was flat from 5 to 30.
  - **Walk-forward 2019–23** for the odds model's target choice (N66).
  - **Tags:**
    - BUY: 13 of 21 hit, against about 7 expected.
    - MISSED: Round 1–3 WRs 5 of 35.
    - JUMPED: RB 11 of 14 (N63–N65).
  - **Scout tests 1–5 (Dec 8):** no rookie tag beat the odds the site already shows, so the tags were retired from
    Buys & sells. They still show on the tabs.
- **Weak spots:**
  - RB's 2.5 weight (R34);
  - the tag cut points (R35);
  - the comps weighting (R36);
  - the 2013–2014 classes not used (R37).

## 5. Year 2–3 odds (player card, Rookies tab)

- **Inputs:**
  - WR / RB / QB: our prospect odds (`pdl`); TE: log draft pick;
  - plus rookie usage or PPG and games share (N23–N24).
- **Target:** best PPG of Years 2–3 at the hit mark: WR 14, RB 15, TE 12 (1.5 a catch), QB 20 (6-point TDs) (N28).
- **Fit:**
  - L2 logistic, C 0.3 (QB 0.03; N22);
  - a stage 2 in-season update from his team's game 4 (N25, N31–N34);
  - a median regression for projected PPG (N30).
- **Classes:** 2011–2023 (TE 2013–2023: snap data; N21).
- **Tested:** leave-one-class-out. The canonical scorecard is NOTES 6a (pinned Dec 7; do not re-derive): AUC at season
  end (one row per player) WR 0.914, TE 0.893, RB 0.795, QB 0.805.
- **Weak spots:**
  - RB is the weakest; Day 3 backs with productive rookie years are over-rated, with no fix clearing zero (Fable
    brief 34, NOTES);
  - QB odds were over-spread (brief 35), fixed with C 0.03 (N22); rookie QBs with 6–10 games are still under-read, and
    lab 54's recency input passed and is queued (NOTES F6);
  - seven settings have no source (R13–R19).

## 6. Prospect models (Prospects tab, Draft Board)

- **Inputs:**
  - WR: rank among the class's WRs, early declare, early breakout (N50–N51);
  - RB: log pick, college reception share, a Day-3 no-forty flag (N54);
  - TE: log pick, pounds over 258, capped receiving-yard share for 17+ (N55);
  - QB: log pick, college rushing-yard share (N56).
- **Target:**
  - WR / RB / TE: a hit season (WR 14+, RB 15+, TE 12+, with a second mark) at any point once a class has 2 NFL
    seasons;
  - QB: Years 1–3 (N47–N48).
- **Fit:** L2 logistic (RB: ridge then a one-input logistic); fit strengths in N49.
- **Classes:** settled classes from 2011.
- **Tested:**
  - leave-one-class-out for every settled class's odds;
  - **TE v2:** 12+ AUC 0.857 against 0.840 for pick alone (N55);
  - **RB no-forty flag:** 15+ AUC 0.796 → 0.817 (N54);
  - **audit:** about 50 changes were tested leave-one-class-out against the live odds, and none helps WR, TE or QB
    (NOTES, prospect models). The limit is the number of hits, not the choice of stat.
- **Best-two-seasons projection (`b2s_proj.py`):** ridge, graded each class held out (N57).
- **Weak spots:**
  - the hit-season rule (R26);
  - fit strengths recorded without their tested values (R27);
  - the WR input forms (R28; NOTES F2 decides the breakout form in February);
  - the Breakout Score terms (R29);
  - the tier cut points (R30).

## 7. WR next-year odds and the sell table (player card)

- **WR next-year odds** (`scripts/age/next_year_wr.py`, N72): logistic on this season's PPG, age on Sep 1, last
  season's PPG and a no-last-season flag. Picked in advance and tested three ways (each season held out, walk-forward,
  and older seasons). Log loss 0.627 → 0.593, AUC 0.63 → 0.73 against the age table. RB and TE keep the table.
- **Sell table and flags** (N93): next-year 12+ rates by age and PPG band from data/age-curves.json; SELL NOW / SELL
  WINDOW ages are the owner's rules. The table is refit each January (NOTES J1).

## 8. Rookie pick odds (Trade Chart, Draft Board, pick cards)

- **What:** Hit / Starter only / Bust rates by rookie-draft slot, superflex and 1QB (N69–N71).
- **Method:**
  - NFL draft classes in rookie-draft order (RBs moved up 18 picks; the 1QB QB shift chosen from the data);
  - grouped by slot;
  - pooled so a later group never shows better odds.
- **Classes:** 2015–2023 until the January rebuild, when the first class becomes 2011 (the owner's 2011 floor, Dec 28 2026; NUMBERS N69, R75); the last class is still open (NOTES F7).
- **Weak spots:**
  - the outcome is a career best, so older classes had more seasons (F7);
  - the TE Starter mark and the RB shift have no source (R38–R39).

## 9. Playoff odds (League tab)

- **Method:**
  - 2,000 seeded season simulations from today's records;
  - each team's scoring mean blends its points per game with a Win Now lineup term (P6, P10); spread and stand-ins are
    P7–P9;
  - league division rules apply (N87).
- **Tested** (Dec 10 backtest, then lab 59 with the page's own code; skill over a records-only baseline, Week 3 to the
  second-to-last regular-season week):
  - **No divisions (6 league-seasons):** playoffs +15.4%.
  - **All 10:** +8.5% equal-season, +6.9% pooled.
  - **Seasons where a league's division rules match Sleeper (2):** about even (−1.7%).
- **Weak spots:**
  - division leagues need their own plan (NOTES J8);
  - P6–P10 untested;
  - the Win Now term can't be backtested (no stored past lineup values).

## 10. Weekly Report (risers / fallers, hot / cold, starter odds, finish ranges)

- **Role risers / fallers:** a change in the role score between his last 3 games and earlier games (N36–N38). Expect
  next uses keep shares fit on 2016–2022 and tested on 2023–2025: miss 3.59 / 3.54 against 3.96 / 4.03 for season PPG
  (N39).
- **Starter odds:** a logistic of finishing at starter level over the next 5 weeks, fit 2016–2021 and tested 2022–2025.
  Brier skill RB 28%, WR 26%, TE 26% (N43).
- **Finish ranges:** the 100 nearest past player-weeks. Brier skill 10.0% / 10.3%, positive every season (N45).
- **Weak spots:** the list cut points were compared Dec 21 (report_cuts/): most settings read the same, and BUY doesn't clearly beat WATCH on trade values (74% against 67%, range −6 to +21), because price does the separating. Still open: the starter-level definition (R23), the teammate-back and odds-mover cuts (R21, R22), the finish-range cuts (R25).

## 11. Schedule Edge (matchup rating)

- **Method:** points allowed against the league average, plus the offense's implied total against its own average
  where a line is posted (N89).
- **Tested:** fitted 2016–25 on closing lines; rank correlation 0.098 → 0.141, better in 10 of 10 seasons.

## 12. Strategy tags (C: / R: BUY / SELL on the chart and card)

- **Method:** redraft rank against dynasty rank, starter ranges, value floors, injury and age rules (N85).
- **Tested:**
  - the rules were trimmed after a 2020–2025 backtest;
  - the rebuilder's young BUY passed a pre-registered test (62% right, edge +6.6);
  - each tag shows its own record on the page.
- **Weak spots:** the individual cut points (R42); the team-type labels the tags use (N94, R44).

---

**Not models:** the trade card's "Would you take it?" weights are stated on the card as judgment calls (N86). Scout's
lists filter on injury reports and depth charts (N97). Display choices are listed as such in NUMBERS.md.

**Where to start an audit:**
1. NUMBERS.md's rework list. Every hand-set number with no comparison on record is there, with the test it needs.
2. NOTES.md section 8 and the January / February lists, for what is queued.
3. The lab folders. Each has its plan (filed before the run), its script, its printout and a README with a "Where I'd
   look hardest" section.
