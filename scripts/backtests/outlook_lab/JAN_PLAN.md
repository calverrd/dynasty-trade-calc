# 2-year starter odds on the 2026 season (filed Dec 24 2026 with jan_check.py, before any 2026 result is in reach; J46 (b))

**On hold since Dec 28 2026 (the 2011 floor; CLAUDE.md rule 5, JANUARY_PROCESS section 13). The owner's call.** Look 5's model is trained on
base seasons from before 2011 as well (PLAN.md: scored base seasons run from 2004), and its 2-year conditions were met on base seasons 2004–2023,
seven of them before 2011. Under the floor that isn't the model to score. Two ways on: (a) refit it on base seasons from 2011 and count the
conditions again on 2011–2023 first, which is a new form and a new look; (b) drop the check. `jan_check.py` is unchanged.

**Runs only if the owner says so, after a reviewer has read this.** Look 5 failed on its 3-year half. The 2-year half met every
2-year condition on base seasons 2004–2023. This asks whether that half alone holds on a season nobody has scored.

**What's scored, once:** base season 2024, outcome 2026. The model is look 5's, unchanged: `outlook.py`'s `odds_all` and
`two_part`, trained on base seasons through 2022 (their outcomes were known by the end of 2024). Same pool (8+ games and top 45 QB /
90 RB / 108 WR / 36 TE by PPG in 2024), same outcome (12+ PPG at RB, WR and TE, 16+ at QB, in 8+ games), same baseline (one
logistic on PPG and age).

**Not before** `stats_2026.csv` holds the whole regular season (Week 18): the script stops otherwise.

**Pass = all three:**
1. log loss below the baseline's;
2. all players together: said and did within 1.96 standard errors;
3. every fifth of players by odds: said and did within 2.33 standard errors (five bands at once, so about 1 in 20 fail by luck).

Standard errors come from the odds themselves (binomial), so no bar is set by hand. For about 270 players that's roughly 4 points
for everyone together and 15 for the top fifth: one season can rule out a bad miss, not prove a small edge. That's what the 20
seasons before it are for.

**How often a model this good passes:** `--power` applies the same rule to each of the 20 base seasons look 5 already scored. It's a
count on old results to know the rule's strength, not a new look; nothing about the model or the rule changes after it.

**If it passes:** a mock of one line on the player card ("starter in two seasons: 62%") goes to the owner. Nothing ships without him.
**If it fails:** no line. The 2027 season is the next chance, on the same model.

**Budget:** 1 look, counted in 2027.

**The count (Dec 24, jan_power_out.txt):** the rule passes on 12 of the 20 base seasons, 2004–2023. Log loss was better in 16, everyone
together in band in 16 (whole seasons drift: 2011, 2015, 2016 and 2020 missed), every fifth in band in all 20. So odds as good as
these have been would still fail this check about 2 times in 5. A pass means something; one failure alone wouldn't prove them wrong.
If the reviewer wants a stronger test, the time to change the rule is before the 2026 season is in, not after.

## Where I'd look hardest for my own error
- **2026 rookies and 2025 rookies aren't in it.** Base 2024 means players who had 8 games in 2024.
- **8 games by the end of Week 18** counts a late-season injury as playing. That's how the odds were trained.
- **The stats file's scoring** must be the one the lab read (nflverse weekly player stats): the script checks that base 2024's
  players and points are what the lab had before it scores anything.
