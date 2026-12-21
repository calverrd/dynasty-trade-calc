# 2028 prospect watch list: plan (filed Dec 21 2026, before any run)

Owner (Dec 21): add future prospects (the 2028 class) to the site. That means pulling their names, how likely
they are to hit, and how likely they are to enter the draft. Owner: "Let's push this one ahead of January. It
wouldn't effect any of our current models." Owner, same day: "You might want to look into high school recruit
grade for it."

This is a lab. It doesn't touch any live model, value, tier or the Hold card. Nothing reaches the page until the
lab passes its bar (section 6), Fable has reviewed it, and Gemini has confirmed the display (CLAUDE.md rule 7).

## 1. What the board shows

For each college WR, RB, TE and QB who could be in the 2028 NFL draft:
- **P(drafted in 2028).** Leaving after 2027 and being picked, rather than going in 2027, staying past 2028, or
  going undrafted.
- **P(Years 1–3 hit | drafted).** The same label the live prospect models use (P-04 section 1: WR 14+ / 12+, RB
  15+ / 12+, TE 12+ / 17+, QB 20+ / 16+; 8+ games, nflverse REG, seasons yr to yr+2), but from college-stage
  inputs only. No draft capital, combine or board rank exists two years out.
- **The product**, P(2028 hit) = P(drafted 2028) × P(hit | drafted). This is what the board sorts by.
- A 90% range on each number, and a plain "early read" label. Ranges will be wide; the page says so.

The board covers drafted players only. Undrafted players are counted as "not drafted" in the timing label. Among
2011–2024 WRs, no undrafted player ever had a 14+ season (wr_model.py, the drafted-only note).

## 2. The stage

The board is read **two seasons before the draft**. The 2028 draft follows the 2027 season, so the 2028 board uses
the 2026 season, which is just finishing. Every training row is built the same way: the snapshot season `s`, with
the target draft `D = s + 2`, and only data from season `s` and earlier.
- The 2026 snapshot waits for the last 2026 game (the title game, January 2027). Until then the board is a draft
  stamped with the date of the last game it includes.
- **Hand-set:** the D − 2 stage. It's the owner's question (2028, asked in the 2026 season), not a fitted
  choice. It goes in NUMBERS.md with the code commit.

## 3. Sources and windows (rule 5: every season the data supports)

| Data | Source (free, already used or catalogued) | Seasons | Use |
|---|---|---|---|
| Player usage | sportsdataverse `espn_cfb_usage_players` (csv) | 2004+ | production shares (build_fbs_pool.py, wr_model.py already read it) |
| Player box scores | `espn_cfb_player_box` (csv) | 2004+ | games played, per-game yards, the Breakout Score inputs |
| Rosters | `ncaa_mfb_rosters` (csv.gz): `player_class` Fr/So/Jr/Sr, height, weight, games played | 2013+ (heights empty before 2015; checked Dec 21) | class year, size |
| Recruiting | `cfb_recruits` (parquet only): recruit id, name, position, stars, grade, team, class year | 2010+ classes (files for 2010–2026 found Dec 21; columns read from the file footer, not yet the rows) | the owner's recruit-grade input, and years since high school |
| Team talent | `cfb_team_talent` (parquet) | 2004+ | a challenger only (section 5) |
| Draft | nflverse `draft_picks.csv` (`cfb_player_id`, college) | 2011+ in our labels | the timing label |
| NFL outcomes | nflverse stats_player_week, as P-04 | settled classes | the hit label |

**Windows.**
- Hit model: drafted classes **2011–2023**, the settled ones today. The 2024 class settles after Week 18 (its
  Year 3 is 2026; the January runs set `lcs = 2026`, PLAN p04 step 2). **2024 is held back on purpose** as an
  unseen confirmation class: scored once, after Week 18, with the model frozen.
- Timing model: snapshot seasons **2013–2024** (target drafts 2015–2026). 2013 is the first roster season with a
  class year, and 2024 is the last snapshot whose D = s + 2 draft (2026) has happened. Only the timing label is
  needed here, not a settled NFL outcome, so the timing model gets more seasons than the hit model.
- Recruiting: classes 2010+. A player who signed before 2010 gets the unrated flag (section 5), not a dropped row.
  Recruiting rows cover most drafted players from about the 2013 draft on. The run prints the share per class.
- Every printout stamps its window, its count of seasons, and its players per position (rule 2).

**Parquet.** `cfb_recruits` and `cfb_team_talent` are parquet-only, and this workspace can't read parquet (no
pyarrow, pip blocked). The same limit applies to January's recruiting test (jan_ideas_lab test 5). One small
data-only GitHub Actions step converts both to csv under `data/college/`. It runs once, then yearly, and the owner
approves it like any workflow change. Both labs read the same csv.

## 4. Joins (the riskiest part; rule 3)

No shared id links these sources:
- ESPN usage and box scores use ESPN `athlete_id`. It follows a player through transfers.
- Rosters use an NCAA `player_id`.
- Recruits use a 247 `recruit_id`.
- nflverse draft picks use a sports-reference slug (`cfb_player_id`, missing for 7.1% of 2013+ picks).

The joins are name + school + season, using the production `norm()` (wr_model.py L37), not a new normalizer:
1. **ESPN ↔ roster:** name + team + season. This gives class year and size.
2. **ESPN ↔ recruit:** name + position group + first college team. When the first team doesn't match (a
   transfer, a JUCO, a prep year), fall back to name + recruit class within two years of his first ESPN season.
   That fallback goes only through a printed list.
3. **ESPN ↔ draft pick:** name + college + the draft falling within five years of his first ESPN season.
   College names need a crosswalk (nflverse "Miami (FL)" vs ESPN team names). It's built from the 2011–2026
   picks and kept as a reviewed csv.

**Outcome-free checks before any scoring:**
- the match rate per join, per season, per position;
- every drafted round 1–3 skill player since 2015 with no ESPN match, listed by name (a missed early pick is a
  false "not drafted" label);
- 50 random matches per join read by hand;
- same-name collisions, printed and settled on the most yards, as wr_model.py does now.

Bar: 95%+ of drafted round 1–3 skill players matched, or the misses explained one by one.

## 5. Models and looks

Both models are L2 logistic fits, as in y2_model.py. Each is graded **leave-one-class-out** (the hit model by
draft class, the timing model by snapshot season), with walk-forward from the fourth class on.

**Hit model, P(Years 1–3 hit | drafted), one fit per position.** A position with under 20 positives is pooled
with the others, keeping its own intercept. The run prints positives per position first.
- **Base:** the position's production share in season `s` (WR/TE: receiving-yard share; RB: scrimmage yards per
  team play; QB: the qb_model.py rushing share and YPA), plus years since high school.
  - Years since high school comes from the recruit class. It falls back to the count of college seasons in ESPN
    when there's no recruit row, with a flag.
- **Look 1, recruit grade (the owner's idea):** the grade as a within-class, within-position percentile, plus an
  unrated flag. One coefficient. The case for it: two years out, a recruit grade carries more than it does at
  draft time, when draft capital has already priced it in. Production at 19 is noisy.
- **Look 2, team talent:** `talent_composite` percentile. A depth-chart proxy ("producing behind blue-chip
  teammates").

**Timing model, multinomial: drafted in D − 1 / drafted in D / later or never:**
- **Base:** position, class year (roster) and years since high school, production percentile.
- **Look 3, recruit grade:** the same form as Look 1.
- **Look 4, era term:** one indicator for 2021+ snapshots (transfer portal, NIL money, the COVID extra year).
  - Kept only if it beats the base on held-out log loss. The run also prints the 2013–20 vs 2021+ calibration
    with and without it.

**Baselines every model must beat:**
- the position base rate;
- stars only (recruit grade alone);
- production only.

A model that can't beat stars-only isn't shown. In that case the page would just be recruiting rankings.

**Look budget:** this is a new dataset (college-stage rows), so it gets its own cap of 8 looks for 2027 (Fable's
rule from jan_ideas_lab). This plan uses 4 and leaves 4 unused. Each look goes in REGISTER.md before it's scored.

**Ordering with January:** jan_ideas_lab test 5 (recruiting rating in the draft-time models) is scored first.
Many of the same players are in both datasets. If this lab scored recruiting first, test 5's verdict would be
made already knowing how recruiting did. Everything else here can run before January.

## 6. The bar to reach the page

1. **Held-out log loss:** the hit and timing models each beat all three baselines (section 5). The 3,000-draw
   90% bootstrap range must clear zero, with draws resampled by class.
2. **Calibration:** in held-out deciles, predicted and observed rates agree within the bootstrap range. The top
   decile is checked on its own, since that's where the board's names are.
3. **The 2024 confirmation class (after Week 18):** the frozen model is scored once on the 2024 hit class and
   the 2025–2026 timing labels. These are reported as they come. A miss here keeps the board off the page until a
   fix is pre-registered.
4. Fable reviews the plan, the join checks and the scored results, and Gemini audits the page (rule 7).

If a position fails, the board leaves that position out and says why, rather than showing a weak number.

## 7. Display (only after section 6)

- A "2028 watch list" section on the prospects page, apart from the 2027 board. It sorts by P(2028 hit) and shows
  the three numbers with ranges, school, class and recruit stars.
- Coarse tiers only (watch / maybe / longshot). Their lines are hand-set, go in NUMBERS.md with the code, and are
  chosen before the scored run.
- Feeds no other part of the site: no trade values, no pick values, no Hold card, no team grades.
- Refreshed yearly after the title game. In-season refreshes only move production, and the page says which week
  it includes.

## 8. Hand-set numbers to document (NUMBERS.md rows go with the code commit, rule 6)

- the D − 2 stage;
- the 5-year draft window in the pick join;
- the 2-year recruit-class fallback;
- the 95% round 1–3 match bar;
- the 20-positive pooling line;
- the 6-game minimum for a production season (reused from wr_model.py N52);
- the 2021 era line;
- the watch / maybe / longshot lines;
- 3,000 draws and 90%, reused from p04.

Each row gets a source or "no source". The era line comes from the portal and NIL rules starting in 2021 (an
outside fact), not from the data.

## 9. Where I'd look hardest for my own error

- **The draft-pick join.** A missed pick turns a drafted player into a "not drafted" row. That biases the timing
  model and drops a positive from the hit model. Names change (nicknames, Jr. / II, transfers to a school with a
  different name format). Section 4's round 1–3 list is the guard. Rounds 4–7 misses are likelier and less
  visible, so the run prints their match rate too.
- **Class year in the COVID years.** 2020 didn't count against eligibility, so 2021–2024 rosters carry "Sr."
  players with years left, and the meaning of "Jr." shifts. Years since high school, from the recruit class, is
  steadier than the roster label, which is why both are in the base. A recruit row with the wrong class year (a
  reclassified or prep-school player) would shift that player's eligibility by a year.
- **Recruit-grade coverage isn't random.** Unrated players are mostly walk-ons, JUCOs and small schools.
  International players and position switchers are rated at a different position. The unrated flag absorbs the
  average gap but not position switchers: a high school QB rated as an "ATH" who now plays WR. The percentile is
  taken within the position he signed at, with a printed count of switchers.
- **Survivorship at the snapshot.** Only players with an ESPN usage row in season `s` are in the training set.
  A rarely used freshman with a high grade has no row and drops out. If the board then lists such players for
  2026, it's scoring a population the model never saw. Fix: the training and board populations use the same rule
  (on an FBS roster at the position in season `s`). Players without usage get production 0 with a flag, in both.
- **Leakage through team talent.** `talent_composite` for season `s` counts that season's roster, which is
  fine. A version recomputed later with transfers added would leak. The run checks the file's timestamp and
  per-season row counts against a second pull.
- **The 2026 snapshot isn't final yet.** Bowl and playoff games are still being played. Training rows include
  bowls. If the board is built before the last bowl, the shares differ slightly. The board is stamped with the
  last game it includes, and it's built after the title game.
- **Small hit counts at TE and QB.** P-04 already found TE 17+ thin (4 positives in Years 1–3, 2011–2023). TE
  shows only its 12+ line. QB's 20+ count gets printed before deciding whether QB is shown at all.
