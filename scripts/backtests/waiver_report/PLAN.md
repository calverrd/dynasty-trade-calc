# Scout → Waivers order and the Weekly Report's forecasts (filed Dec 21 2026, before any score)

Owner (Dec 21): look at the Weekly Report and the waiver section, "ideas to make things more predictive", from the January list.
Lab only; the freeze holds. **2026 isn't touched:** it is the January confirmation for anything that passes.
Never run before: R61 (waiver order and multipliers). R24 / R20 stay open.

## Part W: the waiver order (its own dataset; looks W1–W4, k = 4)
**What the page does (Contender).** FantasyCalc's redraft value when he has one (no history to test). Otherwise a usage value: season
xFP a game × games / (games + 1) × a per-position rate. Within a position the rate doesn't change the order, so the test is within position.
**Pool:** wv41.py's pool A: outside the top 30 QB / 60 RB / 72 WR / 24 TE by points to date, after Weeks 4–13. Also the page's
own rule: he played in one of his team's last 2 games (else × 0.3; see the report below).
**Outcome:** PPR points over the next 4 weeks ÷ his team's games in them; a game he missed counts 0.
**Control:** the page's usage value (P14).
- **W1. Recent weight:** half season xFP a game, half last-3 xFP a game, same discount. No fit. 2006–2025 (xFP starts 2006). Prior 55%.
- **W2. Fitted forecast:** ridge (alpha 10) per position on season xFP/g, last-3 xFP/g, last-game xFP, season PPG − xFP, last-3 snap %,
  last-game snap %, games (as g / (g+1)). Walk-forward, snaps start 2013, three training seasons first: scored 2016–2025. Prior 75%.
- **W3. Track record:** W2 + last season's PPG (8+ games) and a flag for none, against W2. Prior 45%.
- **W4. Teammate out:** W2 + the xFP a game of same-position teammates (3+ games, 5+ xFP) who played earlier for his team this season and missed its
  newest game, against W2. Prior 50%.
**Score:** mean Spearman within season × week × position (10+ players), the average of position-weeks. Second: mean points of the top 3.
**Pass:** Spearman up with its Bonferroni (k = 4) 90% range above 0 (seasons resampled, 5,000 draws), better in 75%+ of
seasons, and the top 3's points not lower.
**Reports, no pass or fail:** (a) the × 0.3 for 2+ missed team games: next-4 points of those players against active ones with the same usage value;
(b) results by position; (c) the Rebuild × 0.4 for age is not tested here (needs dated values).

## Part R: the Weekly Report (its own dataset; looks R1–R2, five verdicts, k = 5)
Rows: build_report.py's own movers() and bt_odds.py's rows. Snaps and shares are usable from 2013 (aysh, tsh, snpp), so 2013–2025, not
bt_odds.py's 2016–2025 (no reason on record for 2016).
- **R1. Starter odds + last season's PPG** (relative to this week's cut; 0 and a flag when he has none), for RB, WR and TE on its own (3 verdicts),
  walk-forward logistic (C = 1), scored 2016–2025. Control: the shipped inputs refit the same way. It passed for the WR role forecast
  this afternoon. Priors: WR 65%, TE 45%, RB 35%.
- **R2. "Expect next"** (risers and fallers apart, 2 verdicts): ridge (alpha 10) on xFP before, xFP now, PPG before, PPG now, last-game xFP, snap % before / now
  and position, against the shipped line: xFP before + 0.46 (risers) or 0.58 (fallers) of the change. Target: PPG over his next 3 games (2+
  needed), as graded. Walk-forward, scored 2016–2025. The control's 0.46 / 0.58 were fit on 2016–2022, so it has seen seven of the ten
  scored seasons and the challenger hasn't: any lean is toward the control. Prior 65%.
**Pass:** Brier (R1) or MAE (R2) down with its Bonferroni (k = 5) 90% range below 0 (players resampled within the scored rows, 3,000 draws), better in
75%+ of seasons, average prediction not further from the truth by more than 1 point (R1) or 0.15 PPG (R2).

## Where I'd look hardest for my own error
- Pool A is "not a top scorer", not a real free-agent list. Most of our leagues are deeper, so the real pool is worse players.
- A player with zero future games counts 0 in W. That is what a pickup gets you, but it mixes "got hurt" with "wasn't good".
- W4 reads the newest game only; it doesn't know whether the teammate returns next week.
- Weeks inside a season overlap (next-4 windows), so only seasons are resampled in W; R's player resampling is the narrower choice.
- R1's TE control already has the role score; R1 and the staged RB candidate (J13) are separate changes and haven't been tested together.
