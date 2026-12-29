# Prospects 2.0 averaged with v3 at WR and RB: the result (Dec 29 2026, waiting for its check)

Plan, rule and code were filed first (19b5c1d); one scored run (lab.txt). after_run.txt was written after it and sets no verdict. Drafted players, classes 2011-2023 (13), each held out; target B2S; full-sample differences, 95% ranges from redrawing classes. Nothing on the site changed.

**By the filed rule neither position passes. Both fail on (c) alone.**

| | WR (414 players, 39 at 14+) | RB (283 players, 36 at 14+) |
|---|---|---|
| (a) error, six marks | .2119 to .2085: -0.0034 [-0.0059, -0.0011] yes | .2437 to .2372: -0.0064 [-0.0114, -0.0012] yes |
| (b) order against the page's, pairs in 100 | +0.12 [-0.41, +0.66] yes | +0.27 [-0.28, +0.78] yes |
| (c) every band within 8 points | NO: 14+ at 30-50%, said 38, did 48 (21) | NO: 10+ at 50-70%, said 59, did 73 (33) |
| (d) classes lower | 9 of 13 yes | 11 of 13 yes |
| (e) error at 14+ | -0.0036 yes | -0.0134 yes |

- **(c) is a noisy rule:** exactly right odds fail it 81% (WR) and 84% (RB) of the time. Both misses are inside luck. The page's own odds pass it at WR and fail it at RB, in two bands.
- **The odds get a little closer (1.6% at WR, 2.6% at RB). The order isn't shown to be better:** both ranges take in 0, and hits in the first K names go 15 to 15 of 39 at WR and 20 to 19 of 36 at RB.
- **RB's order gain leans on wrong inputs.** v3's file says eight Day 3 backs had no forty when they ran one (three in the graded classes; Marks, Blue, Miller, Davis and Laube since). With v3's flags right it is +0.06 [-0.42, +0.50]; with the page's six wrong fullback flags put right as well, +0.25 [-0.25, +0.75]. The error gain holds either way (-0.0061 and -0.0068).

**odds_RB.csv carries those wrong flags. Don't put it on a page** until rb_inputs.csv is fixed and lab.py is run again. Eight 2027 names (five WR, three RB) have no college numbers on file yet and get the average for their slot.
