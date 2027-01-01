# J160: Pocket, Scramble, Konami: a safer floor, a higher upside, or neither?

Filed Jan 1 2027 with its code, before any result. The owner: "Have we gone back and dug into our qb pocket, scramble, and Konami tags to see if there is anything else to that?" and "Do they provide safer floors or higher upsides?"

**What the tag is.** His share of his college team's rushing yards in his last season with 6+ games, sacks out of both: Konami 25%+, Scramble 12-25%, Pocket under 12% (N56). Prospects 2.0's odds read the share itself beside his pick.
**What was asked before.** R50 (Dec 14): 118 pairs of lines, the tag on top of the odds: worse every time. Yards a game on top of the share was screened on Dec 21 (`prospects_v3/looks/round2_qb.py`), best-season and career share on Dec 14 (`qb_lab/`). Nobody asked about floor, upside, round, speed or staying.

## Part A: draft day (150 quarterbacks, classes 2011-2023, all 13 settled)
Truth: his best season of Years 1-3 (7+ games, touchdown passes worth 6), 0 without one. Nine whose share was blank have it filled (J155).
1. **Floor or upside (a reading).** Floor = 16+, upside = 24+ (the tab's own second and top marks). A logistic on log pick and share at each mark; the number is the share's slope at 24+ less its slope at 16+. Above 0 by its whole range: "upside more than floor". Below: "floor more than upside". Else: "both alike, or too few to tell".
   Beside it: what the share is worth at 16+, 20+ and 24+ (held-out error with the pick alone less with the share), and per tag how many got there against what their picks alone said.
2. **Given that he played (a reading).** Men with a season that counts. The 20th and the 80th percentile of that best season on log pick and share: does running lift the low end, the high end, or both? And his chance to have such a season at all.
3. **Can the odds use it better? (one look, with a pass mark.)** On top of today's two inputs, `early` (share x log pick): does running count more for early picks?
   **Dropped before any result:** a bend at 25% (`cap`) and one at 12% (`start`), the tag's own lines. With a real 5-point step planted at 25% they passed 0 and 1 of 20 times, so a "no" from them would say nothing. 150 quarterbacks can't say where the lines belong; R50's 118 pairs stand.
   **Pass:** held-out log loss over the nine marks 10 to 26, form less today; the 90% range (20,000 redraws of whole classes) under 0, AND 9 of 13 classes better, AND under 0 going forward in time (2016-2023, trained on earlier classes only). Otherwise the odds stay.

## Part B: week to week (every quarterback start, regular seasons 2011-2025)
His game's points (touchdown passes worth 6) against two things taken from his OTHER starts of that season (7+ others): his average, and how often he runs. Starts come from the schedule file's own starter, so a game he left hurt counts.
- **A bad week** = the bottom quarter of that season's starts, **a big week** = the top quarter; the bottom and top tenth beside them. By season, so a high-scoring year isn't "upside". The code prints what those are in points.
- First his expected points: a straight fit on his average, its square and his runs a start. Then a logistic on expected points (and their square) and his runs. The number shown: the chance of a bad and a big week for a runner (the 90th percentile of runs a start) against a passer (the 10th), both expected to score the same.
- The same with the college tag in place of his runs, for men drafted 2011-2023.
- **Changed before any result:** the first version took the share of his POINTS that came from running, at the same average. On made-up weeks with no difference in them it found one 80 times in 100: at the same average, a man with more running points is the one whose average was unlucky. Runs a start don't carry that luck, and the expected-points step takes out the rest.
- Ranges: whole quarterbacks redrawn (2,000 times), so one man's ten seasons count as one man.

## Part C: speed and staying
1. **Speed (a reading).** Years 1, 2, 3, 4 and 5 apart: points a game (0 without 7+ games) on log pick and share. Does the share's slope fall with the year? Only seasons through 2025.
2. **Staying (a reading).** Quarterback seasons of 18+ points a game (7+ games), 2011-2024: the next season's points a game, and the chance he is at 18+ again, on his points, his age and his runs a game. Two seasons on beside it (to 2023). Base season 2025 is not read.
   18 = the middle between the tab's starter (16) and hit (20) marks. J113 left quarterbacks out, so this isn't a second look at it.

## How it will be said
- Readings: "shown" only if the 99% range leaves 0 out (five questions: A1, A2, B, C1, C2). A 90% range that does is "a lean". Else "can't tell". No number on the site changes because of a reading.
- If B is shown, the next step is a form for the weekly ranges, filed by itself.
- If only A or C is shown, it's a sentence beside the tag (held until the 2.0 switch).

## What is already known to me
How many of each tag had a 20+ season in the first three years: Konami 12 of 27, Scramble 14 of 41, Pocket 10 of 74 (ACCURACY.md; not held against their picks). I know these careers in outline. The quarterback's wildness so far says nothing about his next game's spread (`win_or_points/`), which isn't this question.

## Can it find anything?
`python lab.py --power PART` deals made-up careers and made-up weeks where running lifts only the floor, only the upside, both alike, or nothing (and, for A3, where only an early pick's running counts, or only the 25% line does), and prints how often each answer comes out. Its printouts (`out/power_*.txt`) are filed with this plan.

**What it says (60 made-up sets a kind, 20 for A3; 25 for the weeks):**
- A1 (upside less floor): a lift of the high end only is found 57 times in 100 (30 at the 99% range), a lift of the low end only 13 (3); nothing there, 5 to 7 (0). So A1 by itself can miss a floor.
- A2 (the ends of a season that counts): a low end 4.6 points higher for a 30% man than for a 7% man is found 95 times in 100 (72), a high end 70 (30), both 90 and 93.
- A3: with running that counts three times as much and only for a top-32 pick, `early` passes 20 of 40 times; with running that counts alike for all, or not at all, 0 of 40. So "no" in A3 says "nothing large", not "nothing".
- Part B: bad weeks 15% smaller for a runner are found 64 times in 100 (36), and nothing is called a difference where there is none (4, 0). Big weeks 15% bigger show up mostly as the very big ones and as more bad weeks at the same expected points, so those lines are read together.
- A "lean" at the low end in A2 comes up 13 times in 100 with nothing there (13 classes are few for a redraw), so a lean in Part A is said as one and no more.

(The careers' printouts for none, both and early were made before the fit got its half steps; the fits that settled are the same.)

**Trial runs before filing:** `--dry` (made-up best seasons, every start's points dealt to another start at random) ran three times to find crashes: a fit that didn't settle on some redraws (mended: half steps), and Part C's seasons had runners and receivers in them (mended: only men who have started at quarterback). Of the real results it printed only the lines of a bad and a big week (11.6 and 24.9 points in the middle season), which don't say who had them.

## Where I'd look hardest for my own error
1. 150 quarterbacks, about 30 hits. "Can't tell" in Part A is likely and doesn't mean "no difference".
2. In Part B his average and his runs come from the same season as the game. They use the other games only, but a man whose job changed in mid-season (hurt, benched) mixes two players. His average over 7 to 16 other games is a noisy read of his level; if runners score over their averages, the "points that day, same average" line shows it, and the expected-points step takes it out of the floor and the upside.
3. Men who start are chosen. A passer who starts as a poor scorer and a runner who does aren't there for the same reason.
4. Running quarterbacks are more common in late seasons, and scoring differs by season: Part B's lines are each season's own, and his average is taken against the season's.
