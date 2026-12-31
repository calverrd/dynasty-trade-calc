# Team types in winter: by last season's record, or by the lineup? (filed Dec 24 2026 with winter_types.py, before any scored run; shadow)

**Owner (Dec 23):** look for ways to make the dynasty side better, "such as upgrading models and other features". Nothing here ships before Week 18 ends, and nothing
ships without his say.

## Why
Contender, Retool and Rebuild steer the Finder, the trade card's weights and Scout. With four or more games played they go mostly by the record (`teamArchetype`, NUMBERS N94);
before that, by where the best lineup ranks. Lab 61 checked the cut points in season. From January to the first Sunday of September the record is last season's, and nobody has checked whether it's
the better guide to the season that's coming. Tonight's new-year fix keeps last season's record in a renewed league until its draft, because that's what the page does the day before a renewal.
This asks whether that's right.

## Already seen, before this plan
Counts only: 826 public dynasty league records found through a few dozen managers and back through each league's previous one; 654 finished seasons from 2020 to 2025 with their rosters. After the filters below: 414 pairs, 152 chains, 4,892
teams (15, 42, 90, 124 and 143 pairs by base season). No record, points or rank of any team has been read. Lab 61's results (in season) are in NOTES.

## Data and window (rule 5)
- **Leagues:** Sleeper's public answers for those leagues (kept privately; only counts and averages are printed). A pair is a league's season Y and its next one.
- **Kept:** dynasty, both seasons complete, the same number of teams (8 or more), no defensive players in the lineup, 15 or more players on every roster, the new league made between Dec 1 of Y and Mar 1 (so the old
  league's rosters, which freeze then, are January's), and every team with games and Max PF in both seasons.
- **Base seasons 2020 to 2024** (next seasons 2021 to 2025): expert dynasty ranks are on file from 2020 on. **Base 2025 is left out:** its next season is 2026, which stays unseen until January.
- Players' points: nflverse weekly stats, regular season, in the league's own scoring (passing, rushing, receiving, fumbles, tight end premium). Dynasty values: the expert consensus file nearest Jan 10 (superflex or 1QB ranks), read off
  the KTC scale by rank, as in the value labs.

## The guides, each worked out for every team in January
- **R, the record:** last season's share of wins (a tie is half).
- **L, the lineup:** the best starting lineup the roster can fill, by points a game last season (4+ games; the season before if he had fewer; 0 without either). It stands in for the page's Win Now.
- Reported beside them: M, last season's Max PF; S, the best lineup by dynasty value (the page's stand-in when Win Now values don't load); V, the whole roster's dynasty value.

## The one look
Inside each league, the rank correlation (Spearman) of a guide with next season's (1) share of wins and (2) Max PF, averaged over league pairs. **Test: L minus R.**

**Pass = all three, for both outcomes:** the average difference is above 0; its whole range is above 0 (5,000 draws of whole league chains, two-sided 90%); and it's above 0 in at least 4 of the 5 base seasons.
- **A pass** makes "by the lineup from the day the season's over" January's candidate. It's then checked once on base 2025 against 2026, with the page's own Win Now values (FantasyCalc's list of Feb 1 2026 is in a public archive), before the owner sees it.
- **Anything else:** the record stays until the league's draft.

**Reported, no rule:** the page's two rules as written (record rule and lineup rule): next season's average share of wins and Max PF rank for each type, and how many teams each calls a contender; the same by superflex and 1QB; R and L
averaged; the correlations by base season.

## Where I'd look hardest for my own error
- **The sample.** Leagues reached through a few dozen managers are livelier than most, and one manager's leagues can share habits. Chains are resampled whole, managers aren't.
- **L stands in for Win Now.** Points a game last season know nothing about next season; FantasyCalc's winter values do (rookies' second years, new teams, age). So a pass here is, if anything, too hard for the lineup.
- **Rosters keep changing.** Between January and September come a rookie draft and the trades. That blurs every guide, and maybe the lineup's more than the record's, since the best traders fix their lineups.
- **Max PF** in Sleeper's answer covers the weeks a league counts; playoff weeks may be in it for some.

## Hand-set numbers (rule 6; NUMBERS rows only if something ships)
| Number | Value | Source on record |
|---|---|---|
| 4+ games for points a game | 4 | no source: enough that one big day isn't his average |
| January's values | Jan 10 | no source: after the season, before most renewals are a month old |
| 15 players a team | 15 | no source: leaves out empty and orphan teams |
| Range | 90%, 5,000 draws | this repo's labs |

# Revision 1: January's one check (filed Dec 24 2026, after the look above, before the 2026 season is over)
The look passed on base 2020–2024, with points a game standing in for the page's Win Now. This checks the page's own rule on the season nobody has scored.
- **Leagues:** the same filters, base season 2025, next season 2026. Their 2026 rosters and records are fetched again after Jan 5 2027 (`--jan` refuses to run before that, or under 80 pairs).
- **Guide W:** the best starting lineup by FantasyCalc's redraft values of Feb 1 2026 (from a public archive of its own answers, the field the page calls Win Now), on January's rosters. IR players count, as `dec24` has it.
- **One look: W minus R.** Pass = above 0 for both outcomes, with the whole 90% range above 0 (5,000 draws of whole chains). On made-up leagues with a lead of about the size seen above, it passes 17 times in 20; with no lead, 0 in 20.
- **A pass:** team types go by the lineup from the day the season is over (`seasonDone`) until four games of the next one, in every league, on the owner's say. **Anything else:** nothing changes, and the renewed leagues' types stay as they are.
- **Reported:** the lineup by points a game, the lineup and the roster by dynasty value, and Max PF. If the dynasty lineup beats W by as much as it beat points a game here, that's a new plan for next winter, not a switch.
- **Command:** `python3 -I winter_types.py REPO SLEEPER_RAW DP_CLONE PLAYERIDS_CSV STATS_DIR --jan FC_JSON`. The archive's file and the leagues' raw answers are private copies; the owner's chat has them, and both can be fetched again.
