# J89: dart throws, part 2 of the draft guide

Filed Dec 30 2026 with its code (`darts.py`), before any real result is scored by it (764d0bd0); mended the same day after Fable's read, still before the run (what changed is at the end). For the redraft guide only: nothing on the dynasty site reads it, and nothing changes on the live redraft site from it.

## Why
The owner, Dec 30: "i want targets, busts, and late round dart throws." The Pre-Season tab's dart throws have no edge today: 24% gave a weekly starter's points over 11 seasons, against 25% for the next players by draft position (`docs/reports/preseason-model.md` in the redraft site). Three other ways did no better there.
Two things are different here:
1. **What counts.** A late pick is dropped when he does nothing. So he isn't judged on his whole season but on **how many weeks he was a weekly starter**: among the best 12 quarterbacks, 24 backs, 30 receivers or 12 tight ends of that week, Weeks 1-15, PPR.
2. **What it looks at.** The old pick used the call made for all rounds. This uses signs that matter late: a chance at a role, and talent the draft paid for.

## The green lights
One or nothing each; what isn't known is nothing. Ideas from the owner's guides and from Gemini Neon's search, in our own words; every line below was set by judgement before the run and none was tried first (NUMBERS.md N296). The signs themselves aren't new: `experts`, `runs`, `catches` and `earns` are signals the Pre-Season tab already keeps, picked there from about 65 on these same seasons. Last season's numbers need 4 games.

| | Lights |
|---|---|
| QB | **runs** (3+ rushing points a game last season) · **young** (first or second year, an NFL first-round pick) · **helpers** (two or more teammates drafted in the first five rounds) · **experts** |
| RB | **open** (no back of his team drafted in the first five rounds) · **capital** (first or second year, NFL pick 1-100) · **catches** (4+ receiving points a game last season) · **offense** · **experts** |
| WR | **capital** (years 1-3, NFL pick 1-100) · **earns** (15%+ of his team's targets last season, averaged over the weeks he played) · **room** (25%+ of the team's targets of last season went to men who aren't on its roster now) · **offense** · **experts** |
| TE | **capital** (years 1-3, NFL pick 1-100) · **earns** (12%+) · **uncrowded** (fewer than two backs or receivers of his team drafted in the first five rounds) · **offense** · **experts** |

`offense`: his team was in the top half in points last season. `experts`: they have him about 10% higher at his position than the draft does.

**The list:** most lights first, ties by draft position; 3 QB, 5 RB, 5 WR and 3 TE a season, as the tab has.

## Who and when
Every QB, RB, WR and TE drafted at picks 121-200, seasons **2012-2026 (15; prices start in 2012)**, 855 men (**2014's prices stop at pick 158**: 30 men there and not about 60, four quarterbacks for three places, and 12 of the 16 darts are the same on both lists); players out before Week 1 are left out, as on the tab. 2026 is Weeks 1-15; Weeks 16-18 stay shut. No fit is made, so every season can be graded. Prices, last seasons and results are J87's rows (rebuilt there 66 of 66).

## The rule (one look; all of it has to hold)
1. More startable weeks a dart than the same number of picks straight off draft position, the low end of the 95% range over seasons above 0.
2. In 10 or more of the 15 seasons.
3. Not shown to give fewer full-season starters (the tab's old measure): the top of the 90% range is at or above 0.
4. Not shown worse than the tab's own dart throws, 2016-2026: the same 90% range.

**Printed beside it, no rule:** the same lights and the price weighted by a small fit on earlier seasons (2016 on); each light alone; startable weeks by number of lights; each position; the look without 2023, on 2012-2022 and on 2023-2026; startable weeks until he'd have been dropped (four straight weeks without one end it) and in Weeks 1-5; and rule 1's low end if the four ways now asked of these late picks shared the 5%.

**What it can see** (results dealt to other late picks, 200 times): an edge of about 0.46 startable weeks a dart, four times in five, about a seventh of the 3.24 a late pick gives. Smaller ones can be there and be missed. 8.5 of the 16 men a season are on both lists, so any edge comes from about 7. Of the 200 lists with nothing in them, 6 passed; Fable dealt 20,000 (before the mending) and 2.2% did.

**If it passes:** the guide's dart throws come from the lights, with this record beside them, called a backtest whose ideas came after the seasons and the fourth way tried on these picks, and are graded again on 2027. **If it doesn't:** the guide says late picks have no tested edge. It may still show a player's lights as facts, not as a reason to expect more.

## The closed classes
Late picks include men of the 2024 to 2026 draft classes. Only totals are printed, never a player's or a class's result, nothing reads the 2.0 odds, and nothing here goes to the Prospects or Rookies 2.0 work.

## What was seen before filing
- The counts of each light (`--count`), and the lights of 2023's late picks by name, to check 21 of them against public facts (`facts.json`). No result.
- Results dealt to other men (`--power`, `--selftest`). On those, the first form of rule 1 (redrawing seasons) let 4 to 5 empty lists in 100 through where it should have been 1 or 2, so it is a t range over seasons now. A fitted look was going to be a second look; dealt results showed it could only see an edge of 0.64 weeks, so it is a report.

## Where I'd look hardest for my own error
- **The ideas aren't blind.** The guides were written in 2023-2026 by people who had seen these seasons, and I know how some of these players turned out. The lines are round numbers and none was tried, but which signs made the table is hindsight in part. 2027 is the first clean season.
- **The same late picks have been asked before:** about 65 signals on all rounds, and three ways to pick darts.
- **A startable week in hindsight isn't a week you'd have started him.** You find out in Week 2 or 3 at best. Both lists are measured the same way.
- **Before 2020 the price is another site's** (FantasyPros' consensus, 0.97-0.99 the same where both exist).
- **"Room" is read off nflverse's weekly rosters.** A man on injured reserve is on them and counts as staying. From 2016 the file's status says who has left (cut, unsigned, retired, traded). Before 2016 that status is the season's end, so it isn't read. 2016's roster is rebuilt: its Week 1 file is the summer roster (80 men a team) and its Week 2 file still lists men gone since the spring. So Week 2, without the men who are on no team after it (Cotchery, Daniels, Colston and others), with the summer list's men who are back on the same team by Week 6 (Brady, McFadden) and Le'Veon Bell by hand. From 2017 a man moved to the practice squad is in the file and counts as staying; in 2012-2016 he mostly isn't and counts as gone, so the light isn't quite the same across the seasons. It is a common light: 60% of late receivers have it.
- **A teammate who's drafted early but already known out before Week 1 still counts** for `open`, `helpers` and `uncrowded` (12 late picks have one).
- **The five men nobody had signed at kickoff** (Winslow 2012, Dwyer 2013, Bryant 2018, Brown 2020, Hunt 2023) get no team's lights. The last three come from the file; the first two are from public news, by hand.

## Mended after Fable's read (Dec 30, before the run)
`room` reads the roster's status from 2016 on (2020 had listed men under teams they'd left), each team's first week in the file (Tampa Bay and Miami have none in Week 1 of 2017, so everybody looked gone there), and a rebuilt roster in 2016 (Fable's second read: Week 2 alone still had 21 men who had left; the 16 darts are the same men in every season either way). The five unsigned men. The 4 games, the 90% and 2014's short list are now written down. The report lines after "each position" are new. No light's line moved and no result was read.

## Result (Dec 30, the one run, on f969b0a5; `out/darts.txt`)
**Does not pass.** The lights gave 3.65 startable weeks a dart against 3.85 for the same number of picks straight off draft position: -0.19 [90% -0.40, +0.01], better in 6 of 15 seasons. Rules 1 and 2 fail; 3 and 4 hold, 3 only just (full-season starters 21% against 26%, -4.6 points [-9.3, +0.2]).
- Not better in any other way it was cut: without 2023 -0.19, 2012-2022 -0.14, 2023-2026 -0.33 (0 of 4), until dropped -0.14, Weeks 1-5 -0.06. The fitted report did no better (-0.26).
- By position only quarterbacks lean the right way (+0.27 [-0.18, +0.71]), which shows nothing. No single light stands out, and most differ by less than half a week.
- **What follows, as filed:** the guide says late picks have no tested edge over taking the next man by draft position, and shows the lights as facts at most. This was the fourth way asked of these picks. No fifth on the same seasons.
