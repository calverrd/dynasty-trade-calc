# J80. Scout's handcuffs (filed Dec 29 2026 with its code, before any real result was read)

Owner, Dec 29: "work on the scout and waivers page. Go through each feature of it and make sure it's accurate and backtested. Check the buy and sell and that they are actually good recommendations."

**Why this one.** The magnet on Depth Charts (and the strip's count) marks the first healthy free back behind a starter who is hurt or 26.5 or older; a contender's waiver list moves his own starter's backup up by 15%. NUMBERS N150 and N148 have no source for either, and R62 has never been run. It also has a hole: when a starter goes out, the chart often moves the backup up to first (Sleeper on injured reserve, the league's own charts always), and then nothing marks him, just when he starts.

## What is graded
- **Backs:** 2016-2025 (10 seasons), after Weeks 4-13, past the top 60 backs by points to date (waiver_report's free agents), who played in one of their team's last two games and aren't out themselves. Past the top 92, as in the owner's deeper leagues, printed. 2026 isn't read.
- **Why not 2013-2015** (the snap counts start in 2013): the weekly roster file for those years stamps where a man ended the season on every week, so a back "on a reserve list" in Week 3 may only have been hurt in Week 10 (59% to 73% of the backs it calls out played that week; 2% in 2016, none since). That would let the future choose who is in a group.
- **Place on the chart** for his team's next game, with who is out from the last injury report (Out, Doubtful) and the reserve lists: `lead` first on the chart himself; `hurt` first healthy one behind a listed starter who is out; `quest` next behind a starter listed Questionable (the page's magnet counts him too); `old` / `young` next behind a healthy starter of 26.5 or more / less; `rest`.
- **How old the chart is:** through 2024 the file's chart for week w is the one that stood at the game before (of men active one week and on a reserve list the next, 93-100% are still on the next week's chart; for backs alone Fable counts 75-100%, 2020 82% and 2024 75%), about what the page knows on a Tuesday. 2025 has daily charts and reads the last one before kickoff; the looks are printed without it too.
- **What he did:** PPR points a team game over his team's games in the next four weeks, a missed game 0; for look 3, over the rest of the season to Week 17 (a stash behind an older starter isn't a four-week bet).
- **Against:** what his usage said. A fit on the other seasons, on these same backs, on the inputs of the forecast frozen for January (waiver_report's W2: expected points this season, last three, last game, points over expected, snaps, games) and whether he missed games. So a place on the chart has to say more than his usage does.
- **Not in the lab:** the page's one override (a back further down with 10 points more of the last four weeks' work passes the next man), and Sleeper's own order.

## Four looks (N279; k = 4)
1. **lead** over the backs who are no starter's backup news (`young` and `rest`).
2. **hurt** over the same.
3. **old** over **young**, rest of the season: is 26.5 the reason to mark him?
4. **The x1.15:** the page gives it to the next healthy man behind your starter, whatever the starter's age or health. The list ordered by the page's usage value with those men (`hurt`, `quest`, `old`, `young`) times 1.15, against the plain list: rank match with what they did, a week at a time. It treats every starter as yours.

**Pass:** a season's average difference with a low end above 0 (one-sided 98.75%), and better in 8 of 10. A season with under 5 player-weeks of a place doesn't count for it; then it is the same share of the seasons left, 7 at the least. For 4, the top three's points not lower too. **The wrong way:** the high end under 0. **Not shown:** neither.

**What it can and can't find** (trials with a real effect put in, 100 deals):

| Look | Seasons left | Half its range | passes if really +0.5 | +1 | +2 points a game |
|---|---|---|---|---|---|
| 1 lead | 8 | 1.07 | 7 of 100 | 20 | 90 |
| 2 hurt | 7 | 1.66 | 7 | 29 | 86 |
| 3 old over young | 10 | 0.68 | 34 | 92 | 100 |

So looks 1 and 2 can only show an edge of about two points a game; "not shown" there means too few to tell.

**What follows** (nothing live changes before Week 18; a flag is a recommendation):
- 1 passes: a mark for a free back who is first on the chart goes on the January list, whatever the starter's age.
- 2 passes: the magnet's "starter out" may say so, with its size. 3 passes: the same for the age.
- Not shown: the page says it was tested and not shown, and whether it stays is the owner's call in January, with the numbers and with how little the test could see. The wrong way: on the January list to go, and the count on the strip with it.
- 4 not passed: the x1.15 goes when January's forecast replaces the order; the multipliers printed say what a place is worth, and an input for it would be a new look.

## Where I'd look hardest for my own error
1. **What was known when.** Out and Doubtful come from the last report before the game; on a Tuesday the page often knows less. That flatters `hurt` and `lead`.
2. The league's official charts aren't Sleeper's. Coaches list a "co-starter" and don't hurry to change them.
3. `hurt` is small (51 player-weeks) and so is `lead` (131): the league's charts drop a man on injured reserve, so most of those cases are in `lead`. Two or three seasons fall out as too thin.
4. "Your own starter's handcuff" is worth more to you than to others, because he scores when you have a hole. These looks grade points, not that.
5. Past the top 60 by points to date isn't a real free-agent list. A good backup is on a roster in many leagues.
6. Weeks inside a season overlap; only seasons count as separate.

## Seen before the run
1. Twenty trials of the first version (2013-2025), points dealt among eight backs next to each other in usage the same week: averages within 0.07 of 0, no pass in 80.
2. **Fable read that version (Dec 29): fix first.** Taken: the start in 2016, the x1.15's real rule, the age of the chart, Questionable starters as a group of their own, the fit on the looks' own rows, look 3 over the rest of the season, "not shown" between a pass and the wrong way, thin seasons left out, and a test for `rows()` and each of the 16 breaks that had got past.
3. **A faint look at the real answer, by accident.** After those changes I looked at why the trials lean (150 deals; look 2 by +0.41, look 1 by -0.13, look 3 by +0.05). A deal among eight leaves a man his own points one time in eight, so a place whose men really did better, or worse, leans the trial that way. So I have a hint that `hurt` did better than its usage. Nothing was changed after it; the trials below are the same code.
4. **The code as filed:** player-weeks by place: rest 2,701, young 640, old 341, lead 131, quest 69, hurt 51. A hundred trials: look 1 -0.13 on average, look 2 +0.43, look 3 +0.07, look 4 -0.001; passes 0, 5, 1 and 0 of 100, the wrong way 3, 0, 1 and 5. Look 2's five are the lean of point 3, so its true rate by luck isn't known exactly; a x1.15 for nothing stirs the order a little, which is look 4's.
5. **Fable's second reading (Dec 30, on 0eef2e21): run it, with this note first.** No rule or code changed for it. It ran 100 deals in which no back keeps his own points: look 1 -0.39 (standard error 0.03), look 2 +0.07 (0.05), look 3 -0.05, look 4 -0.003. As filed a back keeps his own 13.1% of the time. So **look 2's lean is the real answer showing through, probably near +3 points a game, and look 1's is probably above 0 too** (the deal itself leans against `lead`, because it goes by the season's usage and the fit reads the last game: the reading of -0.13 in point 4 as nothing was wrong). Builder and checker both half know looks 1 and 2 now; that's why nothing may change.
6. From the same reading: the fit is too high for `rest` backs by about 0.3 points a game (more after a big last game), so looks 1 and 2 are easy by about 0.2 to 0.3. A x1.15 for nothing reads "the wrong way" 18 times in 100 there, so look 4's wrong way says no more than "not shown". If look 2 passes, its size is against `young` and `rest` backs and uses Friday's report; the page says both.

## Result (Dec 30 2026, once, commit aaa0918e, after Fable's RUN; out/)
3,933 player-weeks of 375 free backs, Weeks 4-13 of 2016-2025. Points are PPR a team game over his team's next four, beyond what his usage said.

| Look | Difference | Low end | Seasons | Verdict |
|---|---|---|---|---|
| 1. First on the chart now, over other free backs | +1.35 | -0.84 | 6 of 8 | not shown |
| 2. Next behind a starter who is out | **+2.19** | +0.16 | 7 of 7 | **passes** |
| 3. Next behind a starter of 26.5+, over behind a younger one | +0.41 | -0.76 | 6 of 10 | not shown |
| 4. The x1.15, order of the whole list (rank match) | +0.0078 | +0.0008 | 8 of 10 | **passes**; the top three +0.06 points |

- **A free back behind a starter who is out is the real find:** 6.5 points a game over the next four against 4.3 by his usage, 24% of them had a starter's month (10+), against 3% of the backs further down. 51 player-weeks of 40 backs.
- **First on the chart himself:** 6.6 a game against 5.1 by usage, 27% a starter's month. Likely right and not shown: the rule wanted 8 of 8 seasons' worth of luck out of the way and these ranges are wide. The page has no mark for him at all.
- **The starter's age isn't a reason** that shows. Backs behind an older starter did 0.4 a game better over the rest of the season than those behind a younger one, too close to call. Both kinds did a little better than their usage said (x1.20, x1.11), which is what the x1.15 picks up.
- **The x1.15 earns its place, barely:** the order of the list is a little better in 8 of 10 seasons. By place: behind an out starter x1.53, first on the chart x1.28, behind an old one x1.20, a young one x1.11, a Questionable one x1.08, everyone else x0.88. One number for all of them leaves most of it on the table; giving each place its own would be a new look.
- Builder and checker half knew looks 1 and 2 before the run (points 3 and 5 above). Look 2's size is against `young` and `rest` backs, uses Friday's report, and is flattered by about 0.2 to 0.3.
- "Deeper leagues" printed nothing (nan): past the top 92 no season had five player-weeks of either place.

**What follows, by the rule above** (nothing live before Week 18; a flag is a recommendation). January list: the magnet's "starter out" may say what it was worth, with the size and both warnings. The 26.5 line says it was tested and not shown; whether it stays is the owner's call. The x1.15 stays until January's forecast replaces the order. A mark for the free back who is now first on the chart isn't earned by the rule; Depth Charts can still say plainly that he is first, which is a fact, not a call.
