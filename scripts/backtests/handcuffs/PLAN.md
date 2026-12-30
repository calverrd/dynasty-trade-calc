# J80. Scout's handcuffs (filed Dec 29 2026 with its code, before any real result was read)

Owner, Dec 29: "work on the scout and waivers page. Go through each feature of it and make sure it's accurate and backtested. Check the buy and sell and that they are actually good recommendations."

**Why this one.** The magnet on Depth Charts (and the strip's count) marks the first healthy free back behind a starter who is hurt or 26.5 or older; a contender's waiver list moves his own starter's backup up by 15%. NUMBERS N150 and N148 have no source for either, and R62 has never been run. It also has a hole: when a starter goes out, the chart often moves the backup up to first (Sleeper on injured reserve, the league's own charts always), and then nothing marks him, just when he starts.

## What is graded
- **Backs:** 2013-2025 (13 seasons: snap counts, which the baseline needs, start in 2013), after Weeks 4-13, past the top 60 backs by points to date (waiver_report's free agents), who played in one of their team's last two games and aren't out themselves. Past the top 92, as in the owner's deeper leagues, printed. 2026 isn't read.
- **Place on the chart** for his team's next game (the league's weekly charts through 2024, the last daily one before kickoff in 2025), with who is out from the last injury report (Out, Doubtful) and the reserve lists: `lead` first on the chart himself; `hurt` first healthy one behind a listed starter who is out; `old` / `young` next behind a healthy starter of 26.5 or more / less; `rest`.
- **What he did:** PPR points a team game over his team's games in the next four weeks, a missed game 0.
- **Against:** what his usage said. A fit on the other seasons, on the inputs of the forecast frozen for January (waiver_report's W2: expected points this season, last three, last game, points over expected, snaps, games) and whether he missed games. So a place on the chart has to say more than his usage does.

## Four looks (N279; k = 4)
1. **lead** over the backs in no group (`young` and `rest`).
2. **hurt** over the same.
3. **old** over **young**: is 26.5 the reason to mark him?
4. **The x1.15:** the list ordered by the page's usage value, with the magnet's backs (`hurt`, `old`) times 1.15, against the plain list: rank match with what they did, a week at a time.
**Pass:** a season's average difference with a low end above 0 (one-sided 98.75%, 13 seasons), and better in 10 of 13. For 4, the top three's points not lower too.

**What follows** (nothing live changes before Week 18; a flag is a recommendation):
- 1 passes: a mark for a free back who is first on the chart goes on the January list, whatever the starter's age.
- 2 passes, 3 fails: the magnet keeps "starter out" and loses the age. Both fail: it goes, and the count on the strip with it. Until then the page says what was tested.
- 4 fails: the x1.15 goes when January's forecast replaces the order; the multipliers printed say what a place is worth, and an input for it would be a new look.

## Where I'd look hardest for my own error
1. **What was known when.** Out and Doubtful come from the last report before the game; on a Tuesday the page often knows less. That flatters `hurt` and `lead`.
2. The league's official charts aren't Sleeper's. Coaches list a "co-starter" and don't hurry to change them.
3. `hurt` is small (114 player-weeks): the league's charts drop a man on injured reserve, so most of those cases are in `lead`.
4. "Your own starter's handcuff" is worth more to you than to others, because he scores when you have a hole. These looks grade points, not that.
5. Past the top 60 by points to date isn't a real free-agent list. A good backup is on a roster in many leagues.
6. Weeks inside a season overlap; only seasons count as separate.

## Seen before filing
Twenty trials with the points dealt among eight backs next to each other in usage the same week: averages within 0.07 of 0 (0.001 for the order), no pass in 80. Player-weeks by place: rest 3,484, young 836, old 568, lead 165, hurt 114. No real points were read.
