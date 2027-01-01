# How far off a prospect's projected points are before the draft (a reading, no verdict)

J130's usual misses (RB 3.5, WR 3.0, TE 2.5, a quarterback's points 4.3) are for men at their real pick. From now to the draft the page uses a board rank as a stand-in for the pick. The owner was told on Dec 31 2026 that this had never been measured; this measures it.

Filed with its code before the numbers are seen. Nothing on the page is picked from it: if the miss is bigger, the page says so.

**Rows.** ESPN's last board before each draft, classes 2011-2021 (the same public file as prospect_scouts look F; the page's own board is an average of boards, so it should be a little closer than this). Every quarterback, running back, receiver and tight end with an overall rank.
**What is projected.** Each class held out; fits as on the page (classes 2011-2023 but his own, real picks). The same man twice: at his real pick, and with the board's rank in place of the pick (at most 262; a receiver's place among the board's receivers; the backs' Day 3 cut fading in as on the page). His other inputs are left as they are.
**Result.** His best two seasons of Years 1-3 averaged (a quarterback's best one). Men on the board who weren't drafted aren't in the site's files; their number and what the page would have said of them are printed, with no result.
**Printed:** the usual miss at the real pick and at the board's rank, by position and by board round; the lean; the quarterbacks' chance to play, said and came true; how far the pick was from the rank; the pairs put right inside a class each way.

Names are matched with the site's own normalizer. Anybody whose name doesn't match is counted as not drafted: the printout lists drafted men in rounds 1-2 with no board rank, which should be few.

## Result (Dec 31 2026, one run; `out/read.txt`)

757 drafted men with a rank on ESPN's last board, classes 2011-2021. Usual miss at his real pick, and with the board's rank in its place:

| | at his pick | at the board's rank | the rank costs (95%) |
|---|---|---|---|
| Quarterbacks who had a season (52), points if he plays | 4.2 | 4.9 | on all 118: +1.19 [+0.62, +1.73] |
| Running backs (201) | 3.5 | 4.0 | +0.42 [+0.22, +0.63] |
| Receivers (311) | 3.1 | 3.4 | +0.27 [+0.11, +0.45] |
| Tight ends (127) | 2.7 | 3.0 | +0.31 [+0.09, +0.55] |

The lean hardly moves. Inside a class and position 75.5% of pairs stand right at the real picks and 71.8% at the ranks. Early picks cost least: among a board's first 32, nothing at back and 0.2 at receiver. The pick lands a middle distance of 11 to 16 places from the rank.
What goes on the page: one clause in the small print under the cards, until the draft is over (`grade.miss.early`, make_beta_json.py).
Not covered: 426 men on those boards who weren't drafted (or whose name doesn't match); the page would have shown them projections too, nearly all of them low. The page's own board averages several boards, so it should be a little closer than this. ESPN's file is a public copy; its ranks may have been touched after the draft, which would flatter the right-hand column.
