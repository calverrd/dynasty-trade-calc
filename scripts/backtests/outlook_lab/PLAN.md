# Outlook lab: a player forecast 1, 2 and 3 seasons out (filed Dec 23 2026 with outlook.py, before any scored run; shadow)

**Owner (Dec 23):** look for ways to make the dynasty side better, "such as upgrading models and other features".
Nothing here ships before Week 18 ends, and nothing ships without his say.

## Why
The site looks past this season in three places:
- **Team timeline** multiplies each player's value now by an age curve (data/age-curves.json, NUMBERS N95). The curve knows
  his position and age and nothing else. A first-round receiver after a good rookie year and a 23-year-old who came from
  nowhere get the same multiplier, and since every curve is below 1, nobody can improve.
- **Next-year odds** on the player card (WR formula, RB / TE table) stop at one year.
- **Est. in 2 yrs** is about price, not points (AGE_2Y; its own January looks).

Nothing on the site says how likely a veteran is to still be a starter two or three years from now, which is the question a
dynasty trade turns on.

## Already seen, before this plan
- Brief 41's and lab 53's printouts (the curve against plain PPG, a flat ratio and a rebuilt curve), and NOTES J10.
- What failed for next-year odds: touchdown share and QB rushing share (Nov 26), cap share and new deals (contracts lab),
  QB change, first downs per route for rookies. None of those is rerun here.
- Coverage only, no outcomes: every row has a birth date and a rookie season; 17% have no draft pick (undrafted). First
  downs are on file every season from 1999; targets are missing 2003–2008, so targets aren't an input.
- **Step 0, done:** lab53/l53.py, unchanged, on today's nflverse files reproduces l53_out.txt exactly (0 lines differ).

## Data and window (rule 5)
- nflverse weekly player stats, regular season, 1999–2025, and players.csv (birth date, rookie season, draft pick).
- Rows, truth and made-up leagues are lab 53's own code, run from its file: player-seasons with 8+ games; truth = PPG one
  (two, three) seasons later if he played 8+ games then, else 0; 200 leagues per base season and mode, seed 41.
- **Walk-forward is the main view:** each base season is scored by fits whose outcomes were all known by then. Base
  2004–2024 for one year (21 seasons), 2004–2023 for two (20), 2004–2022 for three (19). 2004 is lab 53's walk-forward start
  (five training seasons).
- **Base season 2025 is left out.** Its outcome (2026) is January's one unseen season for J2, J4, J10 and J11.
- Next-year (one-year) odds aren't scored here either: J2, J4 and J11 own them. One year ahead is scored only as team
  order and PPG.

## The forecast (`O`)
One ridge regression per position and per number of years ahead, on his truth above. Inputs, all known at the end of the base
season:
- PPG this season; share of his team's games played;
- last season's PPG (8+ games), this season's in its place when there isn't one, plus a flag for a veteran without one;
- age on Sep 1 (a smooth curve: knots at the 10th, 50th and 90th percentile of the training rows), and age × PPG;
- career stage: rookie, second year, third or fourth year;
- draft pick (log), with its own slope for the first two years, years 3–4, and later.

Fit on the players a 12-team league rosters: the top 45 QB, 90 RB, 108 WR and 36 TE by PPG (1.5 × lab 53's league pools).
The ridge strength is chosen inside each training set by season folds. Predictions are cut off at 0.

## Looks (4 here; lab 53's F and R were 2, so 6 of 8 for this dataset in 2026)
Ranges are season-cluster, 5,000 draws, two-sided 90% with Bonferroni 4 (the 1.25th and 98.75th percentiles).

1. **O against the shipped curve (S), as the Team timeline.** Lab 53's rule, with walk-forward as the main view:
   - tilted leagues, 1 year: O − S above 0 with the 1.25th percentile above 0;
   - random leagues, 1 year: O − S at least 0; tilted leagues, 2 years: at least 0;
   - the same two tilted differences above 0 on S's held-out seasons alone (2004–2013, 2024). S was built on 2015–2024, so
     on the other seasons it is scored on data it has seen; that helps S, not O;
   - single players (lab 53's top 24 / 36 / 48 / 18): the order within a position beats S's at 1 and 2 years.
   - **Pass = all of them.** O then becomes J10's January challenger, re-graded once on base 2025.
2. **O plus first downs per game (`OF`) against O.** Rushing and receiving first downs (and passing, for QBs) per game this
   season. Pass: tilted, 1 year, OF − O above 0 with the 1.25th percentile above 0, and lower squared error for single players
   at 1 and 2 years. Otherwise first downs stay out.
3. **Odds he's a starter 2 years out, short form.** Players who are starters now (12+ PPG RB / WR in PPR, 12+ TE with 1.5 a
   catch, 16+ QB with 6-point passing touchdowns; 8+ games). The outcome is the same mark, 8+ games, that many seasons on.
   Form: the shipped WR formula's four inputs (PPG, age, last season's PPG, no-last-season flag; L2, C 1), one fit per
   position. Baseline: the sell table recounted at that distance on the training seasons (RB / WR / TE; its shipped bands and
   pooling, each cell read as (hits + 1) / (players + 2) so an all-miss cell isn't scored as certain); the training seasons'
   share (QB, which has no table). Pass:
   - pooled log loss at 2 years below the baseline's with the whole range below 0;
   - no position worse than its baseline at 2 years; pooled 3 years better;
   - calibration slope 0.8–1.25 and the top and bottom fifths within 5 points of what happened, at 2 years.
4. **Long form against short.** The short form plus games share, career stage and the three draft-pick slopes. Pass: pooled
   log loss at 2 years below the short form's with the whole range below 0, and better at 3 years. Otherwise the short form
   is the candidate.

**Reported, no rule:** errors by position and by age group; timeline badges right (lab 53's table) for S and O; what each
position's fit leans on; leave-one-season-out versions of looks 1 and 2.

## Where I'd look hardest for my own error
- **PPG stands in for the page's value.** The page ages FantasyCalc redraft values, which are a market's view of this season
  and may already hold some of what O adds (draft slot, last season). So O's gain here is an upper guess for the page. If look
  1 passes, the same test runs with preseason expert ranks as the "now" (2016 on, if the archive allows) before anything ships.
- **The leagues draft by this season's PPG.** A star who missed the season isn't in them. On the page he'd need last season's
  values, which this doesn't test.
- **Seasons overlap.** A player's rows repeat from year to year, so seasons are resampled whole, and two- and three-year results
  hold fewer independent seasons than the count says.
- **Four looks at rows lab 53 has scored twice.** January's base 2025 is the only clean check.

## Hand-set numbers (rule 6; NUMBERS rows only if something ships)
| Number | Value | Source on record |
|---|---|---|
| Fit rows | 1.5 × lab 53's pools (45 / 90 / 108 / 36) | no source: about a 12-team league's rosters |
| Undrafted | pick 263 (one past the last pick); older drafts' picks past 262 set to 262 | no source |
| Career stages | rookie, second, third–fourth, later | the site's own Year 1–3 models end there; the grouping has no source |
| Ridge strength | the best of 1, 10, 100, 1,000 by season folds in training | chosen inside each fit |
| Age knots | 10th / 50th / 90th percentile | the usual restricted cubic spline placement |
| Marks | 12+ RB / WR / TE, 16+ QB, 8+ games | the sell table and J11 (N146, N145) |
| Bar | lab 53's rule, Bonferroni 4 | lab 53's plan; four looks |

# Revision 1 (filed Dec 23 2026, after looks 1–4 and before look 5 runs)

**Seen first:** where look 3's miss sits. At 2 years, players it gave 90%+ (94% on average, n 78) did it 76% of the time, and only
86% of them played 8 games that season at all. The same at 3 years (94% said, 71% did, 79% played). So one formula on points
per game runs past the ceiling that availability sets.

## Look 5 (7 of 8 for this dataset in 2026): two-part starter odds, for every rostered player
**Odds = chance he plays 8+ games that season × chance he's a starter if he does.** Two logistic fits per position and distance.
- **Rows:** 8+ games this season and in the top 45 QB / 90 RB / 108 WR / 36 TE by PPG (position's scoring, as looks 3–4), base
  2000 on. Not only current starters: a 9-point receiver has odds too.
- **Outcome:** as look 3 (12+ RB / WR / TE, 16+ QB, 8+ games), 2 and 3 seasons later.
- **Inputs, both parts:** PPG, age (the smooth curve), last season's PPG (this season's when missing, with the veteran flag).
  Games share, career stage and the draft slopes come in at a weight of 0, 0.1, 0.3 or 1, chosen by season folds inside the
  training rows, so they can drop out. L2, C 1.
- **Baseline:** one logistic on PPG and age (C 1), fit on the same rows.
- **Walk-forward from base 2004.** Ranges: season resamples, two-sided 90% with Bonferroni 5.

**Pass = all of these:**
1. pooled log loss at 2 years below the baseline's with the whole range below 0; better at 3 years; no position worse at 2;
2. calibration at 2 and at 3 years: slope 0.8–1.25 and every fifth within 5 points; at 2 years the top tenth within 5 too;
3. on look 3's own rows (current starters): log loss at 2 years no worse than look 3's short form, and the top fifth within 5.

**If it passes** it's a January candidate for a new player-card line ("still a starter in 2 / 3 seasons") and nothing more: it
is scored once on the 2026 season (base 2024 at 2 years, base 2023 at 3), which nobody has seen, and that result goes to the
owner before anything ships.
**If it fails,** the card gets no such line. The eighth look isn't spent on another form this year.

| Number | Value | Source on record |
|---|---|---|
| Weights tried | 0 / 0.1 / 0.3 / 1 | no source; chosen inside each fit |
| C | 1 | the shipped WR formula |
| Bars | as look 3, plus the top tenth | look 3's miss was at the top |
