# Which weekly usage changes last? (J70; filed Dec 29 2026 with its code, before any real score)

Owner (Dec 29): the Weekly Report's "goal is to show players who are upgrading and downgrading their usage." Two things seen on this season's editions made this a question:
about 40–47% of a typical listed change came from points scored, not usage (the role score has PPR points a game as one of its five inputs), and most of a week's
biggest one-game usage changes never reach the list, because it averages three games. (Seen in the 2026 editions for Weeks 13–15: who was listed, never what happened after.)
Lab only; the freeze holds. **2026 isn't scored:** the Weekly Report has used its eight looks for 2026. A pass here needs one check on 2026 as a 2027 look, or on 2027.
The Dec 21 lab (report_cuts) graded lists on points and trade values. No lab has graded them on usage.

## Three looks (k = 3), each against the shipped list (A: role score, last 3 games against earlier ones, change of 8+, top 15 each way)
- **B. Usage only.** The same windows and weights with the points term taken out. Prior 55%.
- **C. A usage forecast.** Ridge (alpha 10, one per position, walk-forward) on five usage measures (snap share, carry share, target share, air-yard share, expected points) in three windows
  (earlier games, last 3, newest game), picking the players whose expected points should move most. His usage must already be moving that way. Prior 85%.
- **D. One game.** The usage-only score in his newest game against all his earlier games. Prior 30%.
Every list has the same number of players each week as A. Floor: B, C and D need a role score of 35+ in one of the three windows (A: in one of its two, as shipped).

**Outcome:** expected points a game over his next 3 games (inside 4 weeks, 2+ needed) minus **what his season average of expected points alone predicts** (a line per position, walk-forward), in the
list's direction, risers and fallers averaged. Expected points are a workload measure: what an average player scores on the same carries and targets.
**Pass:** the per-week list average is better than A's with its Bonferroni (k = 3) 90% range above 0 (seasons resampled, 10,000 draws), better in 75%+ of seasons, and the same measure on
real points not lower than A's.
**Window:** trained from 2013 (snap counts start there), scored 2016–2025 (three seasons to train on first), recap Weeks 5–13 (three earlier games are needed before, three later ones after; the same weeks as report_cuts).

## Reports: no pass or fail, no change made from them
- (a) How much of a change is still there over the next 3 games: one-game, two-game and three-game windows on the usage-only score; then one-game changes by measure and position
  (snap share 15+ points, carry share 15+, target share 8+).
- (b) One-game jumps when a same-position teammate with a real role (2+ earlier games, 5+ expected points) missed that game, against the rest.
- (c) A's own movers split by whether points made up half or more of the change.
- (d) Newest game under half his usual snaps: how many miss the team's next game, and how many are back to 80% of usual when they next play.
- (e) Trade values (2020–2025, 6 weeks, report_cuts' own helper) of each list's risers: BUY is trade advice, so a list that passes on usage still can't carry BUY unless this holds up.

## Where I'd look hardest for my own error
- C is fit on the outcome it is scored on (earlier seasons only), so it should win; the size matters more than the pass.
- A list-maker's edge can be plain drift back to average. The line on season average takes most of it out, and the shuffled run (`--dry`) should show nothing.
- Players with fewer than 2 later games are dropped from the average after the list is picked, so a riser who got hurt isn't counted against any list.
- Expected points weigh a target far more than a carry; a snap-share gain with no targets yet shows up only if targets follow.
- Weeks overlap within a season, so only seasons are resampled.

## Trial runs before filing
One shuffled run (`--dry`, out/dry.txt): no list beats A, as it should. It printed report (d) with its real numbers, because (d)'s two outcomes weren't shuffled (39% missed the next game, 34% back
to 80%); (d) has no pass or fail. No look was scored on real outcomes before this commit. Week 5 gives no rows (a 3-game window plus 3 earlier games needs 6 weeks), so the lists run from Week 6: 80 list-weeks.

## Rerun
`git clone --filter=blob:none --no-checkout https://github.com/dynastyprocess/data <clone>`, then `python3 -W ignore lab.py REPO <clone>` (`--dry` shuffles the outcomes).
