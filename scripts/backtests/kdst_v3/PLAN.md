# K and D/ST projections, third look: plan (filed Dec 23 2026, before any score below)

Owner, Dec 23: "Take a look at our kicker and dst projection model and try to make it better. Look at our notes to see what has been done and if there were
flaws or we missed anything." Shadow only. Nothing changes `kProjector`, `dstProjector` or `scripts/proj/kdst_log.py` unless a form passes below and the owner
says so; then the page, kdst_log.py and the redraft site's copies change together, with the parity tests.

## What the notes already cover (not re-run here)

kdst_v2 (Dec 22): some 80 inputs screened on 2002-2017 (lines, place, calendar, ratings for 28 stats, the kicker's makes over expected, a new kicker), ridge
against trees, half-lives, Sleeper and the experts in the mix, the spread for D/ST (failed). dst_lab (Dec 18): the opposing QB's sack / INT rates, an
opponent-adjusted offense, pace, weather as played. k_dome_wind (Dec 18): the dome term, wind as played. Lab F (Dec 18): last season as the early-weeks
prior, K and D/ST. Roof lab (Dec 18): retractable roofs. R12: the lines stand-in. Their verdicts stand.

## What this look found open in those notes

1. **R67 (1), season weights.** Filed for January: own pace's weight "has grown from about 0 to 0.37", so newer seasons might count more.
2. **R67 (2), the week cold starts.** Week 13 was the first week tried, never set against its neighbours.
3. **Cold is a date, not a place.** Miami in Week 15 takes the same cut as Green Bay. The 2002-2017 screen had the wind of the place, not its temperature.
4. **The pace pulls have no record of an alternative** (NUMBERS P11-P13: K 8 games, D/ST 16, D/ST opponent 8).
5. **D/ST: a green or stand-in quarterback across the field.** dst_lab's QB inputs were career sack and INT rates pulled to the league rate with 200
   dropbacks, so a passer with little history read as average. Inexperience itself was never an input.
6. **The 2002-2017 screen stops in 2017.** Inputs that only started to matter later could not have been found by it.

## What was looked at before this was written (Dec 23, `diag_era.py`, `out/diag_era.txt`)

To see whether item 1's premise is a data fault: league kicking by season (attempts, makes by distance, misses; nothing odd at any season), each team's
odd-week against even-week kicking points by season, and own pace's weight by blocks of four or five seasons (K2's inputs, plain least squares, in sample):

    2000-2004 +0.16 (t 1.3)   2005-2008 -0.18 (-1.3)   2009-2012 -0.08 (-0.6)   2013-2016 +0.26 (2.0)   2017-2020 +0.56 (4.7)   2021-2025 +0.20 (1.8)   2026 +0.22 (0.7)

    wider blocks: 2000-2012 -0.01 (-0.1)   2013-2025 +0.35 (5.0)   2018-2025 +0.29 (3.2)

So there is no data fault, and the weight did change: about 0 through 2012, positive since. It has not kept growing, though: it peaked in 2017-2020 (2017
alone has an odd-even correlation of 0.73 against 0.1-0.3 in other seasons) and the newest block is +0.20, which is what K2 carries (0.19). The note's
"0.37" is the 2017-2025 block, lifted by 2017-2020. **Expectation, written before the run:** test A could go either way; if it passes it will be by little,
since the newest five seasons sit where K2 already is. Nothing else in this plan has been scored: no candidate below has been fit or compared on any season.

## Rows, base, measure (all kdst_v2's, read from its files so nothing drifts)

`kdst_v2/forms.py table()`: 1999-2026 team-weeks, Weeks 3+, standard scoring by the site's builder with the Dec 22 fixes, closing lines, the roof as known
before kickoff. Scored: kickers 2004-2025 10,014 team-weeks and 384 in 2026 Weeks 3-15; D/ST 10,018 and 384. Every season the files carry is used to fit
(rule 5): each season S is projected by a fit on 2000..S-1.

- **Kicker base: K2**, walk-forward (`forms.walk`), the shipped form (N187). **D/ST base: the live formula** (`live_d`), and beside it a **control**: the live
  formula's three inputs refit walk-forward (ridge 400), so a refit alone can't pass for a new input.
- **Measure:** `forms.compare`: pairs (of two teams the same week, the one projected higher scored more), squared error, mean-matched miss; ranges by week
  clusters, 3,000 draws. The range level is 95% divided over the candidates named in each test (Bonferroni).

## The tests (forms frozen here)

**A. Season weights for K2 (R67 (1), as filed).** Three candidates against every season alike: the newest 10 seasons only; half-lives of 6 and of 10 seasons
(weight 0.5^((S-1-season)/h)). Weighted ridge, weights scaled to average 1 over the training rows, penalty 400. Scored walk-forward on 2018-2025 (k = 3).
*Pass:* pairs gain with its range above 0, better in at least 6 of 8 seasons, squared error not worse. 2026 Weeks 3-15: vetoed if pairs and squared error
are both worse.

**B. The week cold starts (R67 (2), as filed).** cold = an outdoor stadium from Week w on, w = 10, 11, 12, 14 against 13, the rest of K2 as is. First on
2004-2017 (k = 4): a week *wins* if its pairs gain over Week 13 has a range above 0 and squared error is not worse. Only a winner is then scored on 2018-2025
(*holds:* gain above 0, at least 5 of 8 seasons, squared error not worse) and 2026 (the veto). No winner: Week 13 stays and 2018 on is not opened for this.

**C. Cold by place (new).** K2 plus one input: cold x (how much colder than the usual late outdoor site this stadium runs) / 10 F. The stadium's figure is the
mean recorded temperature of the home team's outdoor home games in Weeks 13+ over the five seasons before (at least 3 games, else the league's mean over the
same games), so it is known before the season. Hand-set for the lab: 5 seasons, 3 games.

**D. Kicker pace pull (P13).** K2 with the pull at 4 and at 16 games in place of 8 (k = 2).

**E. D/ST pulls (P11, P12).** The control with own pace at 8 and at 32 games in place of 16, and the opponent effect at 4 and at 16 in place of 8, one at a time
(k = 4), against the control.

**F. D/ST: a green or stand-in quarterback (new).** The control plus two flags for the offense across the field: *green* = its starter that game (most
dropbacks) had fewer than 250 regular-season dropbacks before it (any team, 1999 on); *stand-in* = he is not the passer with the most dropbacks for that team
in its earlier games that season. Against the control. Fit from 2002 (careers before 1999 aren't in the files), scored from 2006. Hand-set for the lab: 250.
The starter is the one who played, which is known before kickoff in nearly every game but not all: a pass here is an upper bound until the page can name
the starter (depth chart).

**Stages for C, D, E, F** (so 2018 on is opened only for what earns it):

1. **2004-2017** (F: 2006-2017): go on only if the pairs gain is above 0, it is better in at least 9 of 14 seasons (F: 8 of 12), and squared error is not worse.
2. **kdst_v2's rule**, k = the candidates of that position that reached this stage: (i) 2004-2025 pooled, pairs gain with a range above 0, at least 15 of 22
   seasons (F: 14 of 20 on 2006-2025), squared error and mean-matched miss not worse; (ii) 2018-2025 alone, gain above 0, at least 5 of 8, squared error not
   worse; (iii) 2026 Weeks 3-15: vetoed if pairs and squared error are both worse. A D/ST candidate must clear (i)-(iii) against the live formula too.

**G. The screen again on 2018-2025 (report only, no verdict, nothing ships from it).** kdst_v2's one-at-a-time screen (`explore.py` section 2, the same inputs
and base sets) on 2018-2025 in place of 2002-2017. With some 55 inputs a |t| of 3.5 or more happens by luck about 1 time in 35. Anything at 3.5+ whose sign
agrees with its 2002-2017 sign is written up as a January candidate, to be tested on 2026 and later seasons it hasn't seen. Also printed: how K2 and the
live D/ST number are calibrated by fifths of the projection, 2018-2025 and 2026 (does a projected point mean a point).

## Checks (rule 4)

- Parity: with no weights, `lab.py`'s walk returns `forms.walk`'s K2 number exactly; the pull rebuild at 8 / 16 / 8 returns the table's own pace and opponent
  effect exactly; cold at Week 13 returns the table's column.
- Non-degenerate: every candidate moves at least one scored projection; counts printed.
- Failure injection: a stadium with no earlier late outdoor games gets a place term of exactly 0; an offense-week with no passer on file gets both QB flags 0
  and is counted.
- Every block prints its window, seasons and rows.

## Hand-set numbers (lab only; a NUMBERS row only with a promotion)

Half-lives 6 and 10 and "newest 10" (R67's own); weeks 10-14 (R67's own); place temperature over 5 seasons, at least 3 games; pulls 4 / 16 and 8 / 32 and 4 / 16
(half and double the live ones); 250 dropbacks (about eight starts); stage 1's 9 of 14; |t| 3.5 for the report-only screen.

## Files

`diag_era.py` (the look before the plan), `lab.py {a|b|c|d|e|f|calib}` (the tests; each writes `out/<test>.txt`), `screen2018.py` (G). Needs kdst_v2's run
first (`fetch.py`, `rows.py`, `panel.py`, `ratings.py`, `base.py`, `forms.py dev`), same RAW_DIR / LAB_DIR.

## Amendment 1 (filed Dec 23, after tests A-G were run and read, before test H was scored)

**What G showed.** For kickers, a game at a retractable-roof stadium (`ret`: Arizona, Atlanta since 2017, Dallas, Houston, Indianapolis) carries t +5.0 on
2018-2025 with the spread, dome and both kicking ratings in, and +2.0 on 2002-2017, the same sign. K2 gives those games nothing: N144 left a retractable roof
without the dome credit, and the Dec 18 roof lab kept it that way on a miss (MAE) bar, on the first formula, over 2002-2026 (MAE +0.0001; its rank
correlation rose +0.005 in every variant, which that bar didn't count). kdst_v2 then measured by pairs but took N144 as given. A roof that is shut five
times in six should play like a roof, so the missing credit is a flaw to test, not only a pattern in a screen.

**Why this is not held for January, and what that costs.** By this plan's own rule G names January candidates only. The owner asked for a better model
now, three of this week's games and three of next week's are under such roofs, and two windows exist that G's 2018-2025 look did not use up: 2004-2017
walk-forward (seen only as the in-sample t of +2.0 above) and 2026 Weeks 3-15 (not seen for this at all). 2018-2025 cannot confirm it: that is where it was
found. Anything that passes here is **chosen after looking** and says so wherever it is quoted.

**H. A roof is a roof (k = 2).** Against K2, walk-forward as everywhere here:
- **H1:** K2 with `dome` replaced by `indoor` = a fixed dome or a retractable-roof stadium (no new weight).
- **H2:** K2 plus `ret` as its own input beside `dome`.

Known before kickoff: the stadium, not whether its roof is open. *Passes* if both hold: (1) 2004-2017: pairs gain above 0, at least 9 of 14 seasons, squared
error not worse; (2) 2026 Weeks 3-15: pairs gain above 0 and squared error not worse (stricter than a veto: it is the only window G left unseen).
2018-2025 is printed for the record. If both forms pass, H1 is the one to carry (one fewer weight). Ranges are printed at 97.5%.

Checks: `ret` + `dome` + outdoors = 1 on every scored row; H1 with `ret` zeroed returns K2 exactly; the count of scored rows under a retractable roof
by window.

**Not amended in:** the D/ST input at 3.5 (the opposing offense's QB hits allowed: t +3.5 on 2018-2025, +2.7 on 2002-2017). It needs a column the site's
stats files don't carry, and kdst_v2 already scored it on 2004-2017 beside the spread (+0.09 pairs, no pass). It goes on the January list as G says.
