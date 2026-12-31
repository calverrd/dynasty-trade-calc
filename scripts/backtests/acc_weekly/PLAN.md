# J100. Numbers nobody had tested: the weekly pages (Projections, Weekly Report, Scout, Schedule Edge)

The owner, Dec 30 2026: "There are a lot of things that I don't know of they are actually accurate." and "Add 'is it needed' to your list."

Six parts, in order, each filed with its code before its own run and run once. Lab only: no page, number or model changes. Code graded: `origin/main` at 304e74c7. 2026 isn't read in any part. No prospect or rookie model is used, so no class is held back.
Each part answers: does it come true, does it beat the simple thing already on the page, keep / tuck away / cut. Nothing is tuned: where a cut-off is wrong the result says what the data supports and stops.

## Part 1. An injured player's number (filed Dec 30 2026, before its run; `lab1.py`)
**The page.** Projections gives 0 for Out. On a Tuesday it sets last week's Out or Doubtful aside and shows his **full** number, if Sleeper has him back for this game (`injLeft`, N197). The Cheat Sheet gives **half** (N196). J29 counts 2026's own Tuesdays (45 men in Weeks 14-16: 47% of
Sleeper's number) and decides after Week 18; it isn't run again here. This part is the long record behind it.

**Who.** QB, RB, WR, TE listed Out or Doubtful in the final report for his team's last game, who didn't play it (no stat line, no offensive snap). 2011-2025: 15 seasons, the injury reports on file. 3+ PPR points a game over his last 8 games (3 at the least; this season and last), QBs 10+ (a healthy backup QB doesn't play either). 3 points is J29's own line.
**What happened.** His team's next game: did he play, and his PPR points, 0 if he sat.
**His full number.** His usual, times what untagged men of his position and band of points (under 6, 6-10, 10-15, 15+) score when they play, as a share of theirs. A projection for a man who plays already allows for that. The site's own past projections don't go back to 2011, and Sleeper's archive holds the last number before kickoff, which knows who sat.

**Two looks, 97.5% ranges, whole seasons resampled.** (1) everybody; (2) men who aren't on a reserve list for that next game (2016 on: before that the file's reserve status is the season's end). (2) leans high: some went on the list after Tuesday.
**Rule, for each:** the share of his full number he scores. Whole range above 75%: **full** is nearest. Inside 25% to 75%: **half**. Under 25%: **zero**. Otherwise between two rules. (Halfway points between the site's own three answers.)
**Printed, no rule:** the average squared miss of 0, half and full by season; by games missed in a row, tag, bye, position, size; by body part with 60+ times. Also the game-day meaning of each tag.

**What it can't say.** Sleeper's return date isn't in any archive, so I can't pick out the men the page would show in full. J29's 2026 men are exactly those; this part says what an old tag means before anybody's opinion is added.

**Trials.** Dealt outcomes (tagged men get a random man's result from the same season): 92% of the full number, "full", as it should. Planted (plays 6 in 10 at 90%): 55%, "half", as it should. The code stops if a graded game isn't after the report.
**Seen before filing, by mistake:** the first trial didn't shuffle the last table, so I saw the real game-day line: Out played 0% of 3,283, Doubtful 2% of 633, Questionable 66% of 4,703 (57% of his usual), Probable 95% of 3,115. It has no rule and nothing was changed for it. Trials now stop before it.

**Where I'd look hardest for my own error:** (1) "his usual" over 8 games can hold the game he was hurt in, which makes the share read high; (2) reserve moves made by Tuesday are known to the page and not to look 1; (3) the full number's factors come from all 15 seasons at once; they are near 1; (4) a man released or traded while hurt counts as not playing for his old team's next game only if he played for nobody.
