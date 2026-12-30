# Prospects 2.0 averaged with v3 at WR and RB: the result (Dec 29 2026; Fable checked it the same morning: the numbers stand, use it at neither position yet)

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
- **RB's full-sample order gain leans on wrong inputs.** v3's file says eight Day 3 backs had no forty when they ran one (three in the graded classes; Marks, Blue, Miller, Davis and Laube since). For the three graded ones the page's flag is the only record: `rb_inputs.csv` has no time for them. With v3's flags right it is +0.06 [-0.42, +0.50]; with the page's six wrong fullback flags put right as well, +0.25 [-0.25, +0.75]. The error gain holds either way (-0.0061 and -0.0068). Forward in time, 2016-2023, the order gain holds with v3's flags right too: +0.62 [+0.19, +1.22] (Fable; no rule rests on it).

**odds_RB.csv carries those wrong flags. Don't put it on a page** until rb_inputs.csv is fixed and lab.py is run again. Eight 2027 names (five WR, three RB) have no college numbers on file yet and get the average for their slot.

## Fable's check (Dec 29 2026)
- **The files come back byte for byte,** and a separate count agrees. No leak in the held-out odds.
- **The choosing could be most of the gain.** v3 was picked over about 360 looks at WR and 90 at RB on these classes. By a rough calculation that is worth between half of the gain and all of it. Averaging with a partner that has no college inputs gives nothing (WR +0.0001, RB +0.0041), so the gain is v3's inputs and form, the part that was chosen. About two thirds of RB's gain is there without its newest input.
- **It isn't just more careful odds.** The page's own odds, stretched or shrunk by a number learned out of class, do worse.
- **v3 alone has lower error than the average** at both (WR .2077 against .2085, RB .2365 against .2372), not separably.
- **RB's gain is mostly recent:** classes 2011-2019 -0.0043 [-0.0104, +0.0023], 2020-2023 -0.0122 [-0.0178, -0.0052]. WR's is even.
- **View: neither now.** RB is probably real (about 70%), WR less so (about 55%). The class of 2024 first, then RB before WR.
- `lab.py` is left as it ran. The three hand-set numbers it lacked a row for are NUMBERS N259.

## January
`january24.py` grades the class of 2024 once, on odds locked now (PLAN.md, "The January read"). The flags in `rb_inputs.csv` get mended in January's rebuild; the lock already has them right.
