# Register of every variant scored, by dataset (JANUARY_PROCESS.md §2; started Dec 20 2026)

The search-replay shuffle replays this list. Add a line before a variant is scored. Earlier entries were rebuilt from
the lab plans and outputs on Dec 20, so a variant scored but never written down can't be here: treat the counts as
lower bounds.


## Budget for 2027 (Dec 21, Fable review 9; owner's rulings the same day)
- **A look counts in the year it's scored**, not the year it's filed (owner).
- **Cap:** 8 looks per dataset per year (Fable's rule, jan_ideas_lab).
- **Overflow:** a dataset over 8 runs the looks with **the highest chance of passing first** (owner). The rest wait
  for 2028.
  - The chance is the look's pre-registered prior where one is filed (jan_ideas_lab's "Fable's prior" column).
  - Fable is asked for a prior on each look that lacks one. Until then the order isn't set, and nothing over the cap
    is scored.
- **K / D/ST points are their own dataset** (owner), separate from weekly player projections.

| Dataset | Registered (Fable's count, Dec 21) | Over 8 |
|---|---|---|
| Prospect classes 2011–2023 | jan_ideas_lab 8, plus 2 conditional (8a, 8b), plus P-04 step 4's 5, plus the WR EPA test | about 16 |
| Year 2–3 odds | 7 from review 4, plus the TE lab's 2 (cut from 6, Dec 21) | about 9 |
| Weekly player projections | active odds 3, review 5's 6, label width 1 | 10 |
| K / D/ST (new) | kicker lab 3, Lab F 2 (newly registered) | 5 of 8 |
| Hold values | 5, plus the rookie-odds look | about 6 |
| 2028 list (college-stage rows) | 6 | 6 of 8 |

- **Lab F, K / D/ST:** the kicker part and the D/ST part, 1 each. Registered Dec 21; run under the kicker lab's bar
  first (jan_prework).
- The weekly count no longer includes the kicker lab's 3, which moved to K / D/ST.

## Prospect classes 2011–2023 (WR 414, RB 283, TE 183, QB 150)

**WR** (prospect_ideas_lab unless named)
- Test 1: tiered (cumulative logit) vs separate fits.
- Tests 2–3: age-weighted production, college shrinkage, class-year production, TE ratio.
- Test 4: catch composite, catch rate over expected, EPA per target, yards per target, explosive per target,
  catch composite × rank.
- Test 4 follow-ups: z-scored within season, career EPA, raw half.
- Near-miss items 5–7: catch, composite, yards per target, EPA × rank, EPA residual, new profile × draft capital.
- Test 5: EPA from the peak, latest, last two or all seasons, QB-adjusted peak, QB-adjusted latest.
- Test 6: z × factor, percentile × factor, raw × factor then z, z + factor.
- Test 8: early breakout vs EPA groups (report).
- JANUARY_SPEC step 2: the decay grid {1.0, 0.9, 0.8, 0.7, 0.6} for the frozen form.
- Years 1–2 / Year 1 shortened labels.

**RB**
- Test 1: tiered.
- Near-miss item 4: tiered with EPA, early declare, or both.
- R2-G: tiered C = 0.5, tiered + pick × rush share.
- Test 7: career rec yards / game, best-season rec yards / game, EPA per target, explosive / game, receiving composite.

**TE**
- Test 1: tiered.
- Tests 2–3: ratio 4.
- Near-miss item 3 and R2-A: EPA with 15+ / 30+ target gates, raw, in place of yard share, career, z within season,
  EPA × yard share, last two pooled.

**QB:** none since Dec 17.

**Pre-registered for after the January refit** (jan_ideas_lab/PLAN.md; not scored yet; at most 8 new looks a year):
- QB sack rate; RB + TE early declare pooled; WR breakout from game-level shares (inside F2); QB career starts;
  recruiting rating pooled; RB shared backfield; TE / QB pooled pick slope (k 2);
  conditional: WR pick vs rank, RB no-forty removal.

**Stopped lines:** see jan_ideas_lab/PLAN.md.

## Next-year odds (age / Year 1–3 players)
- contracts_lab: own cap share, new paid competition, both (WR, TE).
- Near-miss items 8–9 and R2-E / R2-F: young WR / TE cap share, log pick, Years 1–4, QB quality, QB change.

## Weekly projections 2013–2026
- **Dec 20 (owner, after Fable's fifth review): weekly second looks dropped.** January re-scores only the weekly items
  that passed, under bias-matched scoring (JANUARY_PROCESS §7), on 2026 as the unseen season:
  - nearmiss item 1: ESPN in the blend for WR (fitted 0.25–0.3) and TE (a third each; fitted 0.3), after the ESPN
    pregame check;
  - item 2: WR garbage-free target shares (0.10–0.90).
- **Dropped, not run:**
  - QB ESPN 0.25 shift (near miss), and RB;
  - the other share bands and TE-only training (R2-B);
  - QB simulated ranks (item 10 / R2-D);
  - team-range leans (item 11);
  - te_own_fit_lab's variants (none passed).
- active_odds_lab: Stage A a, b (c dropped before any run); Stage B projection × P(active).

- **Dec 21 (owner): kicker "where drives stall" lab** (scripts/backtests/k_drive_stall/PLAN.md; January, shadow; a
  new lab with a new kind of input, not a second look). k = 3, Bonferroni 3:
  - Block A, fourth-down go rate in field goal range, close games (win probability 20–80%) (1);
  - Block B, red-zone stall share, offense and opponent defense (1);
  - Block D, component model (attempts by band × make rates); runs whether or not A and B pass (1).
  - Revision 1 (Fable 8c): W per input estimated in each fold, scrimmage plays only for B, incumbent refit
    walk-forward.
  - Block C (spread, total, pace) is not run: Fable's Dec 9–10 kicker check already stopped it.

## Year 2–3 odds and the Hold panel (Fable's fourth review, Dec 20; k = looks)
- Hold: the 2-year multiplier for Year 1–3 players scaled by their Years 1–3 hit odds (owner, Dec 20: the edge uses one
  age curve for every player, so a rookie the model rates far above or below his price gets the average multiplier). Graded
  on the 2-year value change, leaving one season out, against the age curve alone (1).
- Hold: value level added to the 2-year curve (1); a pieces term, 2-for-1 and up (1); league fit vs the default
  curve (1); a replication on a second market's history (1).
- Year 2–3: usage per game played (2); late-season usage (1); target and air-yard share (1); routes at season end (2);
  QB passing quality (1).

- **TE Year 2–3 lab** (scripts/backtests/y2_te_r13_r15/PLAN.md, filed Dec 21; January, shadow): pdl prior (1); C 0.1
  and 1.0 (2); start game 2, 6, 8 (3). k = 6, Bonferroni 6. It replaces the script's 40-cell grid.
- The Hold rookie-odds look above now has its plan: scripts/backtests/hold_read/ROOKIE_PLAN.md (filed Dec 21).

## Weekly projections (Fable's fifth review, Dec 20; k = looks)
- Blend weights refit walk-forward on earlier seasons only, 2023–2026 (1).
- A weekday fit with the status inputs off, for Tuesday–Thursday runs (1).
- "Teammate out" from the reserve list too, in training and live (1).
- Start/sit odds with spread from the ranges (1).
- Drop `baseline_ppr` (1); if nothing changes, the priors are moot.
- League-scoring gap scaled by the N153 ratio (1).

## Advice signals (Fable's sixth review, Dec 20; k = looks)
- Age-matched peers (±2 years) for R: tags (tag backtest, 1).
- C: tags against peers at the same redraft rank (tag backtest, 1).
- ± xFP label width scaled by games played (weekly, 1).
- Streamers against the same slots picked by Sleeper rank alone (streamers, 1).
- Show a tag only after it has held N days, N fixed first (signal log, 1).
- To do: total the tag looks already spent (first trim, gapvar, cuts) here.

## League tab (Fable's seventh review, Dec 20; k = looks)
- Redraw each team's mean once per simulated season (1).
- Max PF so far as a past stand-in for Win Now, to test the weight of 8 (1).
- Win-chance spread from projection error (about 19 points for a 9-starter superflex lineup) (1).
- Team type from the page's own playoff odds (1).
- Last season's league mean and spread in place of 110 and 22 (1).

## Prospects from outside models (Dec 20; not registered as looks yet)
- WR early declare on 2020–23: a check of the shipped term (JANUARY_PROCESS §10). Free unless it changes the model,
  then 1.
- Projected outcomes for unfinished careers (isotonic, from early seasons): a sensitivity check only, never the grading
  label.
- Underclassman pre-draft odds (career-stage rows, plus the first 4 games): only if the owner wants odds before players
  declare. A large build with its own label problem (drafted at all).


## 2028 prospect watch list (owner, Dec 21; its own dataset, cap 8 for 2027; k = looks)
Plan: scripts/backtests/prospects_2028/PLAN.md, revision 4 after Fable's reviews 8, 8b, 8c and 8d (filed before any run). It
replaces the "underclassman pre-draft odds" note above. The baselines (base rate, production only, stars only)
aren't looks. Looks 1–3 are each judged once across the four positions (owner, Dec 21): buffered held-out log loss, the wider
bootstrap range at 96.7% (Bonferroni 3, 20,000 draws) clears zero, walk-forward may not go the other way; added in
order.
- Look 1: recruit log national rank (from grade) + no-file / unrated flags, draft-slot model (1).
- Look 2: team talent percentile, draft-slot model (1).
- Look 3: NIL / portal term for 2021+ snapshots, draft-slot model; COVID handled by rule (1).
- Look 4: direct hit model from college inputs, the challenger to slot-based hit odds (1). Scored after
  jan_ideas_lab test 5, as is the stars-only hit baseline. It also needs a free slot on the prospect hit-label cap
  (full with jan_ideas_lab's eight), so it runs in 2027 only if 8a or 8b doesn't run.
- Look 5: WR cohort breakout count, reported beside the WR class test (1).
- Look 6: do class hit totals vary more than chance once slots are known? Run first; it decides what goes beside
  the count test, not whether it runs (1).
