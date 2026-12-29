# Three ideas from Neon's second look at the weekly projections: the run (Dec 29 2026)

**None passes. Two lean the right way, too small to use.** Plan, rule and code were filed first (492df31). 23,144 player-games of 2022-2025, each season by fits on earlier ones, against S4, today's form; squared error, full-sample
differences, 98.3% ranges by redraws (`out/real.txt`; its own words say 97.5%). 2026 was fitted but no error of it was read.

| | Squared error on S4's | Seasons better | Close start / sit pairs | Rules failed |
|---|---|---|---|---|
| D, the rank's move since Wednesday carried on | -0.0137 [-0.0398, +0.0166] | 3 of 4 | 57.02% v 56.92% | 1, 2 |
| A, his age, rookie or not, his draft spot | **-0.0134 [-0.0281, -0.0001]** | 4 of 4 | 56.95% v 56.96% | 2 (under 0.02), 5 (pairs, by a hair) |
| P, pressure and yards before contact | +0.0048 [+0.0004, +0.0095], shown worse | 1 of 4 | 57.16% v 57.15% | 1, 2, 3, 5 |

- **D is real in direction.** About a quarter of a move since Wednesday carries on: the slope is 0.26 to 0.32 whichever season is left out, and with earlier seasons only 2023-2025 come out at -0.017. A move is worth 0.35 points on average,
  so there's little to win. The page reads the newest ranks at every build already, and that is worth more (Friday's to Sunday's: -0.173 to -0.207).
- **A's gain is all at receiver** (-0.028 [-0.057, -0.003]). It moves a number by 0.04 on average.
- For scale: the consensus was worth -0.137, FFToday's numbers -0.051.

**What next.** Nothing goes in. 2026 can't settle gains this small: on about 5,000 games the range would be about twice as wide as here. If the correction is refit in January for another reason, A and D may be one look together, filed first.

**Where I'd look hardest for my own error:** these four seasons have been used many times, so a lean like A's is what one look in a few would show from luck.

**Fable's check (Dec 29): recounted, no leak or bug, "none goes in" is fair.** What it adds:
- **D can't pass the floor even if it is real.** One slope on all four seasons: 0.275 [95% 0.07, 0.47]. The most a slope like that can win is 0.014. It isn't S4 leaning too little on the consensus: with S4's own shift beside it the slope stays 0.27.
- **A's first rule is a coin flip:** the range ends at -0.0001 here and at +0.0003 in its redraws. It fails the floor and the pairs either way.
- D is the better lead of the two. P is out.
- `out/real.txt` prints "97.5%" on the result lines (words from `avg.py`); they are 98.3% ranges, as its first line says.
