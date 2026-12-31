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

## Results (Dec 23; printouts in `out/`, each stamped with its run time)

Step 0: kdst_v2's filed runs rebuilt from the raw files first (14,344 kicker and 14,376 D/ST team-games; `forms.py dev / confirm / 2026` print the filed kicker
lines to the digit, D/ST within 0.01, the one-row fix its plan names).

| Test | Result | Verdict |
|---|---|---|
| A. Season weights (R67 (1)), 2018-2025, 3,739 team-weeks | newest 10 seasons +0.13 pairs [-0.20, +0.46], 5 of 8, squared error +0.009; half-life 6 +0.21 [-0.04, +0.44], 7 of 8, +0.006; half-life 10 +0.11 [-0.07, +0.29], 6 of 8, +0.001. 2026: +0.21 / +0.08 / +0.21. Own pace's weight by the fit through 2025: 0.36 / 0.26 / 0.24 against 0.19 | None passes: every range includes 0 and squared error is no better |
| B. Cold week (R67 (2)), 2004-2017, 6,275 | Weeks 10 / 11 / 12 / 14 against 13: -0.05 / -0.00 / -0.01 / +0.00 pairs | No week wins; Week 13 stays; 2018 on not opened |
| C. Cold by place, 2004-2017 | -0.01 pairs, 6 of 14, squared error +0.005 (weight -0.14 a game per 10 F colder) | Stops at stage 1 |
| D. Kicker pull 4 / 16, 2004-2017 | -0.01 / -0.01 pairs | Stops at stage 1 (see the first caution below) |
| E. D/ST pulls, 2004-2017, 6,276 | own 8 / 32: -0.01 / -0.01; opponent 4 / 16: +0.01 / +0.02, 8 of 14 each | All stop at stage 1 |
| F. Green or stand-in QB, D/ST | 2006-2017 +0.26 pairs, 8 of 12, squared error -0.109: goes on. 2006-2025 against the control +0.18 [-0.02, +0.38], 12 of 20; 2018-2025 +0.06, 4 of 8; against the live formula 2018-2025 -0.11. 2026 +0.36 / +0.44. Weights: green +0.28, stand-in +0.95 points | Does not pass (pooled range includes 0, 12 of 20 where 14 were needed, 4 of 8 where 5) |
| G. Screen on 2018-2025 (report) | At 3.5+: kickers under a retractable roof t +5.0 (2002-2017 +2.0); D/ST against an offense that gives up QB hits t +3.5 (+2.7); the spread for D/ST with only the implied total beside it (known, kdst_v2) | Led to amendment 1; QB hits go to January |
| H. A roof is a roof (amendment 1) | H1: 2004-2017 -0.01 pairs [-0.21, +0.18], 7 of 14, squared error -0.010 (9 of 14); 2026 +0.73 [+0.05, +1.54], squared error -0.042; where it was found, 2018-2025, +0.31 [+0.08, +0.53], 7 of 8, squared error -0.064 (8 of 8). H2: -0.05, 5 of 14; 2026 +0.93; 2018-2025 +0.29 | **Does not pass** as filed: (1) fails on 2004-2017 (no gain in order, 7 of 14 where 9 were needed); (2) holds on 2026 |
| Calibration (report) | Kickers: a projected point is 0.97 of a point on 2004-2017, 0.94 [0.76, 1.15] on 2018-2025. D/ST live formula: 0.76 [0.69, 0.83] on 2004-2017, **0.87 [0.77, 0.97] on 2018-2025**, 0.88 [0.64, 1.07] in 2026 | Kickers fine. D/ST numbers are spread about an eighth too wide; the order of D/STs is not touched by that |

**After H's verdict (`after_h.py`, `out/after_h.txt`, report only).** K2 misses low under a retractable roof in every window: +0.29 points a game on 2004-2017
(648 team-weeks), +0.59 on 2018-2025 (586), +0.78 in 2026 (56); all seasons +0.45 (standard error 0.13, 1,290). It is the place, not the five home
teams' kickers: the home kicker +0.46 (0.18), the visiting kicker +0.43 (0.18). In fixed domes K2's level is right (-0.08). H1 takes the miss to -0.10 / +0.29 / +0.40.
So the level is off there by about 0.45 a game and the order of kickers barely feels it on 2004-2017 (a 0.3-point shift on a tenth of the rows moves pairs by
less than this test can see: its range is +/-0.2). The filed rule asked for a gain in order, so H fails it. The owner decides; the default is no change.

## Where I'd look hardest for my own error

- **D's stage 1 could not have seen a kicker pull.** Own pace carried no weight before 2013 (`out/diag_era.txt`), so 4, 8 or 16 games of pull all gave the same
  numbers on 2004-2017. The plan stopped it there and 2018 on was not opened: the pull is untested on the seasons where pace counts, not shown harmless. It
  belongs with R67 in January.
- **H was found on 2018-2025 and its rule was written by the one who found it.** The rule's first half leans on an era when the dome's own weight was unsteady
  (kdst_v2 `out/era.txt`: -0.02 on 2009-2016), and pairs has little power for a term that touches a tenth of the rows. That argues the bar was the wrong shape,
  not that it was met. The level miss is the stronger evidence, and it was measured after the verdict.
- **2026 is 13 weeks:** 384 team-weeks, 56 under a retractable roof. H's +0.73 there has a range that starts at +0.05.
- **G's t values take no account of 167 looks.** The roof's 5.0 survives that count; QB hits' 3.5 does not on its own (it also showed 2.7 on 2002-2017).
- **Closing lines throughout,** as in kdst_v2; the page has the posted line at its last build.
- **F used the quarterback who played.** Even with that head start it did not pass, so the page not knowing the starter costs nothing here.
- **Weighted ridge in A:** weights scaled to average 1 with the penalty left at 400, so the half-life fits are shrunk a little more than the plain fit (fewer
  effective rows). A lighter penalty was not tried.
- **Roof by stadium:** `ret` is the roof field reading open or closed after the game, which marks the five stadiums (and three 2020 San Francisco home games
  moved to Arizona). An upcoming game is named by the lines file's stand-in ("closed").

## Amendment 2 (filed Dec 23, before any score of test I)

Owner, Dec 23, after the results above: "Have we checked kicking from different parts of the field like [a streaming site] does?"

**What his public pages describe** (read Dec 23; none of his numbers or rankings are used or stored here): a curve, for this offense against this defense, of how many
drives are expected to stop at each yard line against the league's, so 30-yard, 40-yard and 50-yard kicks each have their own drivers; and that long field goals are the
kind that repeats while medium and very short ones do not.

**What the notes had checked, and hadn't.** kdst_v2's screen (2002-2017) and test G (2018-2025) rated, for the offense and the defense across from it: all field-goal tries,
tries from 50+, drives reaching the 38, red-zone drives and touchdowns, drives ending in a try, fourth-down choices, and the kicker's makes over expected by distance.
None reached |t| 3 in either window, and kdst_v2's "parts" sets ordered kickers worse than pace alone. **Not checked:** the field cut into bands. Tries from the 40s
were counted by the panel and never rated; where drives stall short of a try was never an input; no curve was ever turned into points.

**I. Where drives stop (k = 2).** Against K2, walk-forward as everywhere here. Bands by the kick they would mean: under 30 yards (line of scrimmage inside the 13), the
30s (13-22), the 40s (23-32), 50+ (33-43).
- **I1, the curve:** K2 plus one input. For each band, opponent-adjusted ratings (kdst_v2's `ratings()`: this season's earlier games, last season carried in) of the
  offense's and the defense's stalls there a game (a drive ending in a field-goal try, a punt or a turnover on downs with its last snap in the band), and of touchdown drives.
  The input is the sum over bands of (offense rating + defense rating) x the league's kicker points per such drive in all earlier seasons (so the league's own choice to
  kick or go, and its make rate from there, set each band's worth).
- **I2, tries by band:** K2 plus six inputs: the same ratings of field-goal tries from under 40, the 40s and 50+, offense and defense.

Each rating's pull is picked as kdst_v2 picked its own: the one of 3 / 6 / 12 / 24 / 48 games that predicts that stat best on 2002-2017.

*Passes* by kdst_v2's rule, with no 2004-2017 gate this time, because the question is about today's game and the long kick is new (made 50+ a team-game: 0.09 in 2004,
0.19 in 2013, 0.35 in 2026; out/diag_era.txt): (i) 2004-2025 pooled, pairs gain with its range above 0 (95% over k = 2), at least 15 of 22 seasons, squared error and
mean-matched miss not worse; (ii) 2018-2025 alone, gain above 0, at least 5 of 8, squared error not worse; (iii) 2026 Weeks 3-15: vetoed if pairs and squared error are both worse.
This opens 2018-2025 for kickers once more (after K2 itself, test A, the report-only screen and H's for-the-record line).

Checks: stalls and tries a team-game by season printed (tries must match out/diag_era.txt's to 0.05 or so; the play-by-play and the stat file count a few blocked kicks apart);
each band's rating pull and how well it predicts itself; both forms move every scored row; an offense-game with no drive on file gets ratings from its earlier games only and is counted.

Files: `curve.py build` (drives by band from play-by-play into LAB_DIR/kd/curve.pkl), `curve.py test` (writes out/i.txt).

## Result of test I (Dec 23; `out/i_build.txt`, `out/i.txt`)

| Form | 2004-2025 | 2018-2025 | 2026 Weeks 3-15 | Verdict |
|---|---|---|---|---|
| I1 the curve | -0.03 pairs [-0.11, +0.04], 8 of 22 seasons, squared error -0.001 | +0.03, 3 of 8 | +0.29, squared error +0.006 | Does not pass |
| I2 tries by band | -0.07 [-0.25, +0.09], 9 of 22, squared error +0.012 | +0.03, 4 of 8 | +0.27, squared error +0.061 | Does not pass |

Why: where a team's drives stall does not repeat. Opponent-adjusted ratings of stalls in each kicking band predict the next game's stalls there worse than the league
average does, in both eras (-0.2% to -0.7% of the stat explained, at the heaviest pull tried). Touchdown drives repeat (+9%, +8%), and the implied total already carries
them. Tries from 50+ repeat faintly (+0.30% on 2002-2017, +0.45% on 2018-2025) and take the largest weights in I2 (offense +2.47, defense +1.57 points per try a game),
which agrees with what his pages say about long kicks; it is too thin to reorder kickers.

**Where I'd look hardest:** this is not his model. His pages say each band has its own predictive model with other inputs (passing, turnovers, aggressiveness); here each
band is predicted from its own past counts, opponent-adjusted. A band model fed by other inputs could find what past counts don't, and nothing here rules that out.
The bands' worth is the league's (one go-or-kick habit and make rate for everyone). The pull for each rating was picked on 2002-2017; all eight took the heaviest (48 games)
except touchdown drives, and a heavier one still was not tried.

## Gemini's read (Dec 23, the whole branch as one diff) and what was checked against it

Verdict: sound as a shadow lab; hold every candidate; H1 does not ship now, R68 as filed. No blocker. Its four points, each tested before anything was changed (rule 8):

- **`qbflags()`: the "starter" is the passer with the most dropbacks, which is what happened, not who was named.** True, and measured: against the schedule file's listed starter
  (2006-2025, Weeks 3+, 9,122 offense-games) the two agree in 96.7%; in 302 the listed starter was outthrown by his relief, and 22 games have a tie for most dropbacks (one is kept, by
  sort order). Those 302 make the stand-in flag know something of the game, which helps test F, and it still did not pass. If F is ever run again: the listed starter (`home_qb_id` /
  `away_qb_id`), then a depth-chart key for the page. The part of its note about the frame's order does not hold: the function sorts by week, team and dropbacks before it takes the last row.
  The dropbacks counted as "before" leave the game's own out, as it says.
- **`fitw()`: the penalty stays at 400 while half-life weights leave fewer effective rows,** so those fits are pulled a little harder. Already in the cautions above; R67 now says to try the
  penalty scaled to the effective rows in January's run. It would not have turned test A: squared error was no better for any weighting.
- **`place()` keys a stadium's temperature by the home team.** A move changes the place under the same code. Checked the cases: San Francisco's three 2020 home games in Arizona were under a
  roof, so they are in no temperature pool; the Rams' and Chargers' first outdoor seasons in Los Angeles fall back to the league figure or carry San Diego's. Test C stopped at stage 1; a lab caveat only.
- **`screen2018.py` runs explore.py by its text up to a heading.** If that heading changes the script stops with an error at once (`str.index`), so it cannot run on the wrong lines quietly.
  A helper in explore.py would be cleaner; left for January's tidy-up.

Its list of what it could not check names the printouts both as missing and as present; all thirteen files under out/ were in the diff it read.

