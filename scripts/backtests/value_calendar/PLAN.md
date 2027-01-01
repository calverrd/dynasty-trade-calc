# Value calendar: is there a best time of year to buy and sell? (filed Dec 23 2026 with calendar_lab.py, before any run; shadow)

**The idea.** Everyone in dynasty has a rule about timing: sell older backs before the season, buy veterans in spring, rookies
peak in May. The site's curves say how much value a player loses in a year or two. Nothing says when. If the timing repeats
from year to year, it's a page of its own ("hold him to August, then sell"). If it doesn't, the rules are folklore.

**Not tested here before.** NOTES has a rough look at rookie picks over the year (J9) and the 30-day trend notes. Neither is about
players by position and age.

**Seen before this plan:** coverage only: which weekly files exist near each date, that rookies are flagged late in the files'
own draft-year column (so draft year and birth date come from the public player-ID table, which has everyone in the top 200), and that
FantasyCalc's public player endpoint returns daily values for 2026. No change in value has been read.

## Data
- **To learn from:** DynastyProcess superflex consensus ranks, weekly, May 2020 – Dec 2026 (its git history).
- **Held back:** FantasyCalc's own daily values for 2026, which come from real trades. Different source, one year.
- **Value** = KTC's current superflex value at the player's rank among players already in the league, so a new rookie class entering
  the list doesn't read as every veteran falling. Someone off the list is worth the 300th player's value.

## The four stretches
| | From | To | |
|---|---|---|---|
| Spring | Feb 15 | May 20 | free agency and the draft |
| Summer | May 20 | Sept 1 | camp |
| Season | Sept 1 | Dec 20 | |
| Winter | Dec 20 | Feb 15 | playoffs, coaching changes |

The file nearest each date is used, within 25 days either way. That leaves spring 2021–26, summer 2020–26, season 2021–26 and winter 2021–25
(the Dec 2020 file is missing).

## Groups (at the start of each stretch, top 150)
QB to 25 / 26–30 / 31+; RB to 23 / 24–25 / 26+; WR to 24 / 25–27 / 28+; TE to 25 / 26+; and that year's rookies, from May to February.

**Measure:** a player's log change in value over the stretch, minus the average of all 150. So it's about moving against the
market, not the market moving. Each group's average in a stretch is one cell.

## The look (1 look, its own dataset)
- **Even calendar (baseline):** each group gains or loses at one steady rate all year, learned from the other years. That's what the
  site's curves assume.
- **Learned calendar:** the group's average in that stretch in the other years, pulled toward the even calendar by m / (m + 4), m = how many
  other years have it.
- **Score:** squared error over cells, weighted by players, leaving one year out.
- **Chance check:** within each year the four stretches are shuffled together for every group (scaled for their length), 5,000 times.
- **Pass = all three:**
  1. the learned calendar has less error than the even one, and at most 5% of shuffles do as well;
  2. it's better in at least 5 of the 7 years;
  3. learned on 2020–2025 only, it beats the even calendar on FantasyCalc's 2026, and at most 10% of shuffled calendars do as well.
- **If it passes,** the owner sees the table and decides whether it becomes a page. **If it fails,** the site says nothing about timing.

## Where I'd look hardest for my own error
- **Expert ranks follow the market** by weeks or months (hold_read, H3), so a stretch's move can show up in the next one. Four long
  stretches blunt that; the held-back source doesn't have the lag, so test 3 is the one that counts.
- **Six or seven years** is few. The shuffle handles that honestly, but a real, small pattern could be missed.
- **FantasyCalc's history can only be asked for players still on its list,** so someone who fell off during 2026 is missing.
- **Age groups change members.** A back who turns 26 in the spring is in another group by summer. Groups are set at the start of
  each stretch, as someone reading the page would.

## Hand-set numbers
| Number | Value | Source on record |
|---|---|---|
| Stretch dates, 25 days, top 150, floor at the 300th | as above | no source: judgement about the football calendar and what gets traded |
| Age groups | as above | close to where the site's value curve bends (AGE_2Y); no test behind the exact cuts |
| Pull toward even | m / (m + 4) | no source |
