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

## Result (Jan 1 2027, once, commit 4d6e4dda; out/lab.txt)
**Both a better floor and a higher ceiling than his draft spot says; which of the two gains more can't be told. Week to week no tighter and no wilder as far as this can see, but a runner scores a bit more than his average says.** (Words put right after Fable's check 41, below.)

**Draft day.** 150 quarterbacks of 2011-2023, best season of Years 1-3. "Said" = what his pick alone said, each class held out.

| | Men | 16+ (said) | 20+ (said) | 24+ (said) |
|---|---|---|---|---|
| Konami | 27 | 13 (8.1) | 10 (6.5) | 7 (2.8) |
| Scramble | 46 | 15 (15.3) | 14 (12.0) | 3 (5.3) |
| Pocket | 77 | 10 (14.8) | 6 (11.6) | 3 (5.0) |

- A1: 10 more points of share lift the chance of 16+ (+0.64 on the log-odds scale [99% +0.17, +1.32], shown) and of 20+ (+0.63 [+0.06, +1.53], shown); of 24+ by more, on fewer men (+0.98 [-0.21, +2.56], a lean). Upside less floor +0.34 [90% -0.20, +1.18]: can't tell.
- A2: among the 64 who had a season that counts, the low end and the high end rise alike: +2.4 and +2.5 points a game per 10 points of share, both leans.
- A3: running doesn't count more for an early pick: +0.0033 [-0.0047, +0.0115], 6 of 13 classes, forward +0.0033. **No.** The odds stay as they are.

**Week to week.** 6,677 starts by 119 quarterbacks, 2011-2025. A runner (6.2 runs a start) against a passer (1.4), both expected to score the same: bad weeks 24.0 v 24.2 in 100, big weeks 24.5 v 23.8, the usual miss 7.7 v 7.4 points. No difference shown in any line.
By the college tag, Konami men had more very bad weeks (the bottom tenth) at the same expected points: 13 v 8 in 100, shown. Plainly counted they had fewer (8 in 100; Pocket 12), because they score more: 22.7 points a start against 18.6.
At the same average in his other starts a Konami man scores 1.7 points more that day [99% +0.5, +3.1]: his kind scores more, so a middling average is more often bad luck.

**Speed and staying.** Nothing shown in Year 1 (+0.2 points a game per 10 points of share); from Year 2 on +1.6, +1.5, +1.3, +1.4 (Year 2 shown, 3 to 5 leans). No sign of fading through Year 5. Of 267 seasons at 18+ points, those of men who run more were followed by another as often as others' at the same points and age (0.00 [90% -0.65, +0.61]).

**For the eye only** (fifths of the share, not a test): 24% and up did far better than their picks; 15-24% as their picks said; under 5%, 0 of 30 reached 16 where their picks said 4.3. That last one is a lead, seen after the fact: to be read once on the classes of 2024 and 2025 when their three years are in, not before.

**What changes.** No odds, tier or order. One sentence beside the tag on the 2.0 pages, held with them.

### Put right after the run
- **"7+ games" in Part A is wrong in the words:** the tab's best season for a quarterback counts years of 8+ games (`prospects_v3/qb_build_inputs.py`). Part A reads the tab's own file, so its numbers are the tab's. Parts B and C use 7+ as written. That is why 9 of 150 men differ (Watson's 2017, Locker's 2013 and seven others with exactly 7 games).
- `after.py` (run after the result, a description): leaving out starts of under 20 plays, Konami's very bad weeks are 13 v 9 in 100 and no longer "shown". They come from the ordinary scorers among them (Mariota 25 in 100, Kizer 40, Dobbs 25), not from Allen, Jackson or Newton (2 to 4).
- The selection in Part B: Konami men with seven other starts are 16 of the 27.
- `arm_legs.py` (Jan 1 2027, after the result; the owner: "Konami have high ceilings but oftentimes can also be too dependent on their legs. Scramble can sometimes be the sweet spot."). A description; nothing is to be picked from it. Starts of Years 1 to 5, men with 7 or more:
  Konami 15.1 points a start from throwing and 5.5 from running, Scramble 14.3 and 2.8, Pocket 13.6 and 1.5. Konami men with a 20+ season threw for 17.6 and ran for 6.0; the seven starters without one 11.5 and 4.8: the arm parts them, not the legs. In round 1, 8 of 10 Konami, 9 of 19 Scramble
  and 5 of 12 Pocket reached 20; later 2 of 17, 5 of 27 and 1 of 65. The tab's odds, each class held out, had said 9.6, 12.3 and 8.1 in all against 10, 14 and 6, so nothing changes.

### After Fable's check 41 (Jan 1 2027)
The counts came out the same from the raw files (0 of 150 men differ). What the words had too strong:
- **"No safer from week to week."** The run asked at the same expected points, and can't see a gap under about 2 bad weeks in 100; a higher ceiling of 15% it finds 12 times in 100. Asked at the same average in his other starts (`same_avg.py`, a description; Fable's own count agrees), the runner has 23.1 bad weeks in 100 against 25.5
  (-2.4 [90% -4.5, -0.5]), 26.1 big ones against 22.6 (+3.6 [+1.1, +6.0]) and 0.7 points more a start [+0.3, +1.2]; each a lean (the 99% ranges hold 0). The spread itself is no smaller.
- **"Not one of them" / "as much as".** Upside less floor is "can't tell", and a lift of the floor alone would be found 13 times in 100: "as well as", not "as much as".
- **"Doesn't fade".** True of the draft-day lift through Year 5. Whether a good season is followed by another can't be told (-0.65 to +0.61 is 52 to 79 in 100), and only 5 of the 57 runner seasons are at 30 or older, by 4 men: nothing is known about ageing.
- **The lead under 5%.** Against the pick alone 4.3 were said; the odds as they stand, which count his running, said 2.4 of the 30, and none at all would happen 7.5 times in 100. The classes of 2024 and 2025 hold 5 such men whose picks say 1.0 between them, so that read can knock the lead down and can't confirm it.
- **Konami's very bad weeks:** three men make 39 of the 89; one line of 17 at the 99% range. Not a finding.
- "12 of 27, 14 of 41, 10 of 74" in the questions above came from an older count with other rules (its source isn't at hand); the run's own counts are the ones to use.

