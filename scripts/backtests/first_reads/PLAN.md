# J96: do first-read targets help the Role Forecast?

Filed Dec 30 2026 with its code, before any real result. The owner asked for the next season's edges to be looked for now ("Continue to look for edges", Dec 30) and for tests we can run ourselves to be run ("if you think you can test it ahead of time do it"). Built and run by Opus; Fable hasn't read the plan.

**The question.** A quarterback's first read is where the play is meant to go. nflverse's free charting says on each throw which read it was. Does a receiver's share of his team's first-read targets say more about his next four games than what the Role Forecast already reads?

**What was tried before.** Routes and catchable targets (role_inputs, Dec 21): neither helped. usage_moves/PLAN3 named first reads and left them out: they start in 2022, too late for that design.

**Window.** 2022 to 2025: the charting starts in 2022 (a data limit). Trained on the seasons before, so graded on 2023, 2024 and 2025 only. 2026 is not read: January's confirmation needs it unseen.

**Rows.** WR and TE seasons with 8 or more games; one forecast after each game from his 4th that has 4 games after it. Truth: his PPR points a game over those next four games. The same windows as role_inputs, and the same counts (3,050 WR and 1,459 TE forecasts graded).

**What it has to beat.** A ridge fit (alpha 10, as in role_inputs) on what the forecast reads today: the role score's points number over his last 4 games and over the season (index.html UTIL_W), last season's points a game with a flag for none, and the log of his draft pick in Years 1 to 3. The page also leans toward Sleeper's projection for his next game; that isn't in here, so a pass would still have to be shown against the full forecast before anything changes.

**The new input.** His first-read targets as a share of his team's, averaged over his last 4 games and over the season. One form. No others were tried.

**Two looks: WR, TE. The rule, all four:** the typical miss goes down and its 97.5% range (whole player-seasons drawn again, two looks) stays below 0; it goes down in each of the three seasons; the order isn't worse; and the gain is at least 0.02 points a game (smaller isn't worth a new feed; my judgement, set before the run).

A pass changes nothing by itself: it goes on January's list, to be shown again on 2026 and against the full forecast. A fail closes it: no second form on these seasons.

**Reported, no rule:** what men whose own targets are mostly first reads do against men with the same average.

**Seen before filing:** the charting's counts by season (52% to 58% of throws are first reads), the number of forecasts, and the self-test on scrambled outcomes with a planted signal. No real outcome beside a first read.

## Where I'd look hardest for my own error
- Three graded seasons, and the first is learned from one. A small real gain could be missed.
- First reads rose from 52% to 58% of throws: that may be the charters and not the teams. A share within one team's game should mostly cancel it.
- A man's games with no target count as a zero share, but games he didn't play aren't there at all.

## Run again, Dec 31 2026: the first run read a wrong file (written before the second run)
The first run was given `~/more_raw/draft_picks.csv`, a stand-in I had made for a rehearsal on Dec 29, with every draft class moved three years later and nobody drafted after 2022. So "the log of his draft pick in Years 1 to 3" was wrong on **both** sides of the comparison: men in Years 4 to 6 had it, and the rookies of 2023 to 2025 didn't.
First-read targets themselves, the forecasts and the results were right.
**The second run changes one thing, the file** (nflverse's draft picks, `~/draft_lab/raw/draft_picks.csv`); the plan and the rule are the same, and lab.py has one line more, which stops it on a draft file without the first two picks of 2025. It counts, whatever it says, and the first run stays in out/run_wrong_file.txt. Seen beforehand: the first run's numbers (neither position passed).
The stand-in is renamed so that nothing can read it by its name.
