# Outlook lab (Dec 23 2026, shadow): how good is a player forecast 1 to 3 seasons out?

Plan and pass rules: PLAN.md, filed with outlook.py before the first scored run (commit 2bd4911). One scored run:
`python3 -I outlook.py REPO RAW_DIR` -> outlook_out.txt. Self-test on made-up careers: `--selftest`, 8 of 8.
Every number below is walk-forward (fits only on outcomes known by then), full-sample point differences; ranges are season
resamples, two-sided 90% with Bonferroni 4.

## Results: none of the first four looks passes its rule
1. **A player forecast in place of the Team timeline's age curve: no.** In leagues whose teams differ in age, which is what
   the timeline is for, the two rank teams equally well: O − S +0.002 [−0.020, +0.024] at 1 year, +0.007 [−0.007, +0.021] at
   2 (rank correlation with truth, base 2004–2024 / –2023). In leagues dealt at random the forecast is better at 1 year
   (+0.042 [+0.017, +0.065]). The badges are right equally often (86% / 84% against 86% / 86%). **The curve stays.**
2. **First downs per game added: no.** +0.001 [−0.003, +0.005] for teams; no less error for single players at 1 year.
3. **Odds a starter is one again in 2 years, the WR formula's four inputs: no, by one condition.** Log loss 0.6156 against
   the table method's 0.6501, −0.0345 [−0.0555, −0.0125], better at every position and at 3 years (−0.0245). But its top
   fifth said 84% and did 78%, and the rule allowed 5 points (slope 0.85, inside 0.8–1.25).
4. **Games, career stage and draft slot added to those odds: no.** Worse at 2 years (+0.0072) and 3 (+0.0247). Once a player
   is a starter, where he was drafted no longer tells you how long he'll last.

## Look 5 (revision 1, look5_out.txt): two-part starter odds. No, by one condition, at 3 years
Odds = chance he plays 8+ games × chance he's a starter if he does, for every rostered player (n 5,387 at 2 years, 5,116 at 3).
- **At 2 years it met every condition.** Log loss 0.3871 against 0.3975 for PPG and age, −0.0104 [−0.0171, −0.0041], better at all
  four positions; slope 1.01; fifths 2 / 2, 7 / 6, 16 / 13, 33 / 29, 66 / 65 (said / did); top tenth 76 / 74. On current starters
  it beats look 3's form (0.6019 against 0.6156) and look 3's miss is gone (top fifth 81 / 76).
- **At 3 years one fifth missed:** it said 28% and 21% did it (5 points allowed). The rest held (slope 1.00, top fifth 57 / 56),
  and log loss was better (−0.0076 [−0.0141, +0.0008]).
- **The filed rule needs both years, so this is a no,** and the plan spends no eighth look on another form this year. The 2-year
  odds alone, in exactly this form, could be scored once on the 2026 season (base 2024), which nobody has seen. That is a change
  to a filed rule after a look, so it's the owner's call, with a reviewer's (NOTES J46).
- **Why two parts work:** a season with 8+ games is only 86–92% likely two years out even for the best players. One formula on
  points per game doesn't know that and runs to 94%. The WR next-year formula on the site has the same shape and its 90%+ cap
  for the same reason, so the two-part form belongs in January's next-year tests (J46).

## What it does show (reported, no rule was filed for it)
- **As a forecast of one player, the age curve is too harsh.** Two years out it said 7.4 PPG on average and the players
  averaged 9.4 (missed seasons as 0; top 24 QB / 36 RB / 48 WR / 18 TE, base 2004–2023, n 2,520). For players 29 and over it
  said 5.2 and they did 7.8. The forecast said 9.6 and 8.1.
- The forecast's order within a position beats the curve's at 1 year (+0.063 [+0.031, +0.093]) and 2 (+0.066 [+0.042,
  +0.096]), and its error is lower at every position. The page never shows the curve for one player, so nothing on it is wrong
  today; anything new about single players should not be built on the curve.

## Where I'd look hardest for my own error
See PLAN.md. The largest: PPG stands in for the page's redraft values, and these are rows lab 53 had already scored.

**January (JAN_PLAN.md, jan_check.py; filed Dec 24, not run):** look 5's 2-year odds, unchanged, on base 2024 with the 2026 season, one look, on the owner's word. Its rule
would have passed 12 of the 20 seasons already scored.
