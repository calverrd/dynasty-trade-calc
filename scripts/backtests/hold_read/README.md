# Trade card: the Hold read (58% / 61%), and the value age curves (AGE_2Y) (committed Dec 11 2026, patch 124; R41-05)

bt3.py, bt3b.py, bt3c.py: 54,000 simulated near-even trades (1-3 for 1-3 within 15%, Market within 5 points) on real
2020-2025 values; does the side the Hold read favours end up ahead after 1 and 2 years (bt3_a/b/c.txt; bt3_c.txt row 7 =
curves refit without the test season, the report card's 58% / 61%). Input M / T pickles (not committed) come from the
signal backtest's market table (../scout_trade_values/sig_backtest.py) and the age fits below.
Age fits: dp_hist.py reads DynastyProcess history by git commit; fit_age.py, fit2.py, fit2b.py, shape.py, tail.py fit
the 2-year value curves the site ships as AGE_2Y.
Paths are the builder's sandbox; saved inputs are not committed.

## Hold + Hit together (Dec 19 2026; hold_hit.py, hold_hit_out.txt)
bt3's same 108,000 simulated trades (same seed; run from a scratch folder holding M.pkl / T.pkl), read with the card's new
headline (2-year edge = Market + Hold) and Hit split at ±0.15 hits. 24 months, trades with a positive 2-year edge
(n 45,072): ahead 62.4%; with Hit plus 70.3% (+16.8 pts), Hit even 61.1%, Hit minus 55.5% (+3.9 pts). Hit plus vs minus
+14.8 points [+11.5, +18.7] (snapshot bootstrap, 90%). Near-even trades: 67.5% / 59.2% / 53.9%. A negative 2-year edge
with Hit plus: 44.6%. Hit here is the Year 2 model's held-out odds for WR / RB / TE in Years 1-2 (the card counts more).

## Hold odds refit (filed Dec 20, before the run; Fable's fourth review)
The card's `HH_ODDS` (18 cells) has three problems:
- it used the shipped in-sample 2-year curve (`h`), not the leave-season-out one (`hc24`);
- the cells jump at band edges ("+15 or more" averages about +25);
- the panel is simulated player-only packages, so it says nothing about picks.

**One form, fixed now:** a logistic of "ahead at 24 months" on the 2-year edge e2 = m + hc24 and the Hit read d,
clipped to ±0.5. That is three numbers: intercept, edge slope and Hit slope, with no bands and no interaction.
- **Scoring:** fit leaving one season out (2020–2024). Printed:
  - held-out log loss against the 18 cells rebuilt on hc24 (also out of season);
  - calibration by edge tenth;
  - the by-season spread at e2 = 0, +10 and +25.
- **Ships if:** the held-out log loss is no worse than the hc24 cells, and calibration stays within 3 points in every
  tenth with 2,000+ trades. The page then gets the three coefficients and the season range, rounded to the nearest 5.
- **Card wording:** it states the support ("simulated player-for-player trades on 2020–2024 values; not tested with
  picks").

## Hold on KTC's own prices (Dec 23 2026; KTC_PLAN.md, ktc_check.py, ktc_check_out.txt)
Two looks on KTC's preseason superflex values 2020–2026 (a public archive, not committed), each year on the 2026 scale by rank, the
top 200 at the start. Plan and code were committed before the one run (af8b59c).

- **H1, the live curve: it holds.** In near-even simulated trades, Hold's side was ahead **60%** of the time after one year (n 4,017;
  starts 2020–2025) and **62%** after two (n 3,395; starts 2020–2024). The page says 58% and 61%, from expert values. Above 50% in
  every start year (lowest: 53%, 2025), Hold weight above 0 in every one, and 52% / 50% with the ages shuffled.
  - Where the curve and KTC part ways, top 139, 2 years on (said / did, as a share of what 21–23-year-olds keep): RB 27+ 0.63 / 0.77 (36
    players), QB 30+ 0.69 / 0.82 (30), QB 21–25 1.00 / 0.91 (71), RB 25–26 0.80 / 0.72 (60). WR and TE match within 0.05 at every
    age. For January's refit, not a change now: five overlapping starts and small cells.
- **H2, the forecast gap: no.** Knowing that a player's forecast points (outlook lab) are worth more than his price doesn't say
  anything about his price later: squared error +0.0006 [−0.0019, +0.0031] at 24 months, −0.0002 [−0.0013, +0.0010] at 12. By
  September the market already has what last season's numbers say. No "cheap for his forecast" list.
- The 2027 list's "replication on a second market" is this look, so that slot is free.
- **H3, experts against KTC (revision 1, ktc_h3_out.txt): no.** The expert consensus says a little about KTC's price a year or two later, not
  enough to pass: −0.0001 [−0.0010, +0.0009] at 12 months, −0.0015 [−0.0039, +0.0009] at 24, better in 4 of 5 start years (n 1,198 / 998). The
  other direction is the finding: over the next year the experts' price moves **0.67** of the gap toward KTC's, and KTC's moves **0.21** toward
  theirs. KTC leads. So the experts don't belong in the calculator as a third source, and the year of logging the leads lab
  planned (lead 5) isn't needed.
- **H4, the best player or more pieces (revision 2, shape.mjs, shape_out.txt): no lean.** One player for two or three, at a price the page's own
  KTC grade calls even within 5% (36,000 simulated trades, starts 2020–2025). The side that got the one player was ahead 48% after a
  year and 48–50% after two, and between 45% and 55% in every start year. Counting players who fell off the list as 0 moves it to
  48–49% and 49–53%. So the value adjustment is a fair price for a star over time, not only what people accept, and "get the best
  player in the deal" is already in the grade.
  - Reported, not a rule: his age is what splits it. One player aged 24 or under was ahead 55% / 57% (1 / 2 years, 16,721 trades); 25–27,
    45% / 46%; 28 or over, 38% / 36% (6,766). That is the Hold read (H1) seen from another side.
- **H5, rookies on Sept 1 against players of the same price (revision 3, ktc_h5_out.txt): no.** They did gain more on average, 10% over a
  year and 13% over two (57% and 61% beat like players; n 228 / 184), but not reliably enough: −0.0020 [−0.0045, +0.0004] at 12 months,
  −0.0023 [−0.0065, +0.0022] at 24, better in 4 of 6 and 4 of 5 start years. It has faded: +21%, +6%, +16%, +15%, +5% and +1% for the 2020 to 2025
  starts. The top-50 rookies did best (81% of 31 ahead after two years), a small group picked out after looking. Nothing to
  change; the 2026 class is the next clean reading, in Sept 2027.
- **H6, a likely range for a price a year out (revision 4, ktc_h6_out.txt): no, by one check of four.** Five quantile regressions on position,
  age curve and price, one start year left out, 1,200 player-years. On KTC's prices the likely range (25th–75th percentile) held **50%** of players
  and the wide one (10th–90th) **80%**; 48–53% in every start year, 43–53% in every position, price and age group; pinball loss −0.0036
  [−0.0054, −0.0016] against each position's own percentiles, better in 6 of 6 start years. The fourth check read it from December on
  the experts' prices, and it held 62% (60 was the most allowed): too wide there.
- **H7, a diagnostic (revision 5, ktc_h7_out.txt): the source was the problem, not the date.** The same ranges on FantasyCalc's own prices, Jan 1 to
  Dec 23 2026, held 53% and 86%, inside H6's limits. The experts' ranks move less than a market does. Read the low end with care: 12% ended
  under the likely range and 35% over it, because players who fell off FantasyCalc's list during 2026 can't be asked for.
- **H8, the same ranges on KTC's own winters (revision 6, ktc_h8_out.txt): pass.** A weekly archive of KTC's list turned up the same night, so January's re-run could be done on the source the ranges were learned from. From December to December, with
  ranges learned only on what was over by then, the likely range held **56%** and the wide one **86%** of 400 players (57 / 88 in 2024–25, 54 / 85 in 2025–26; 40–60 and 70–90 allowed). By position 44–62%. A little wide, if anything: 18% ended
  under the likely range and 27% over it. With H6's other three checks, all four have now been met, the fourth on KTC itself.
  - **For the owner, after Week 18:** a line on the player card, "in a year, half of players like him are worth X to Y". What it would say today, 12 months out: a 23-year-old receiver priced at 6,000, 4,580 to 6,083; a 27-year-old back,
    3,806 to 5,961; a 32-year-old quarterback, 3,809 to 6,217. KTC's eight looks for 2026 are used up: the next clean reading is December 2027.
