# J89: dart throws, part 2 of the draft guide

Filed Dec 30 2026 with its code (`darts.py`), before any real result is scored by it. For the redraft guide only: nothing on the dynasty site reads it, and nothing changes on the live redraft site from it.

## Why
The owner, Dec 30: "i want targets, busts, and late round dart throws." The Pre-Season tab's dart throws have no edge today: 24% gave a weekly starter's points over 11 seasons, against 25% for the next players by draft position (`docs/reports/preseason-model.md` in the redraft site). Three other ways did no better there.
Two things are different here:
1. **What counts.** A late pick is dropped when he does nothing. So he isn't judged on his whole season but on **how many weeks he was a weekly starter**: among the best 12 quarterbacks, 24 backs, 30 receivers or 12 tight ends of that week, Weeks 1-15, PPR.
2. **What it looks at.** The old pick used the call made for all rounds. This uses signs that matter late: a chance at a role, and talent the draft paid for.

## The green lights
One or nothing each; what isn't known is nothing. Ideas from the owner's guides and from Gemini Neon's search, in our own words; every line below was set by judgement before the run, none tried first (NUMBERS.md N296).

| | Lights |
|---|---|
| QB | **runs** (3+ rushing points a game last season) · **young** (first or second year, an NFL first-round pick) · **helpers** (two or more teammates drafted in the first five rounds) · **experts** |
| RB | **open** (no back of his team drafted in the first five rounds) · **capital** (first or second year, NFL pick 1-100) · **catches** (4+ receiving points a game last season) · **offense** · **experts** |
| WR | **capital** (years 1-3, NFL pick 1-100) · **earns** (15%+ of his team's targets last season) · **room** (25%+ of the team's targets of last season have left) · **offense** · **experts** |
| TE | **capital** (years 1-3, NFL pick 1-100) · **earns** (12%+) · **uncrowded** (fewer than two backs or receivers of his team drafted in the first five rounds) · **offense** · **experts** |

`offense`: his team was in the top half in points last season. `experts`: they have him about 10% higher at his position than the draft does.

**The list:** most lights first, ties by draft position; 3 QB, 5 RB, 5 WR and 3 TE a season, as the tab has.

## Who and when
Every QB, RB, WR and TE drafted at picks 121-200, seasons **2012-2026 (15; prices start in 2012)**, 855 men; players out before Week 1 are left out, as on the tab. 2026 is Weeks 1-15; Weeks 16-18 stay shut. No fit is made, so every season can be graded. Prices, last seasons and results are J87's rows (rebuilt there 66 of 66).

## The rule (one look; all of it has to hold)
1. More startable weeks a dart than the same number of picks straight off draft position, the low end of the 95% range over seasons above 0.
2. In 10 or more of the 15 seasons.
3. Not shown to give fewer full-season starters (the tab's old measure).
4. Not shown worse than the tab's own dart throws, 2016-2026.

**Printed beside it, no rule:** the same lights and the price weighted by a small fit on earlier seasons (2016 on); each light alone; startable weeks by number of lights; each position.

**What it can see** (results dealt to other late picks, 200 times): an edge of about 0.45 startable weeks a dart, four times in five. Smaller ones can be there and be missed. Of the 200 lists with nothing in them, 9 passed.

**If it passes:** the guide's dart throws come from the lights, with this record beside them, and are graded again on 2027. **If it doesn't:** the guide says late picks have no tested edge. It may still show a player's lights as facts, not as a reason to expect more.

## The closed classes
Late picks include men of the 2024 to 2026 draft classes. Only totals are printed, never a player's or a class's result, nothing reads the 2.0 odds, and nothing here goes to the Prospects or Rookies 2.0 work.

## What was seen before filing
- The counts of each light (`--count`), and the lights of 2023's late picks by name, to check 21 of them against public facts (`facts.json`). No result.
- Results dealt to other men (`--power`, `--selftest`). On those, the first form of rule 1 (redrawing seasons) let 4 to 5 empty lists in 100 through where it should have been 1 or 2, so it is a t range over seasons now. A fitted look was going to be a second look; dealt results showed it could only see an edge of 0.7 weeks, so it is a report.

## Where I'd look hardest for my own error
- **The ideas aren't blind.** The guides were written in 2023-2026 by people who had seen these seasons, and I know how some of these players turned out. The lines are round numbers and none was tried, but which signs made the table is hindsight in part. 2027 is the first clean season.
- **The same late picks have been asked before:** about 65 signals on all rounds, and three ways to pick darts.
- **A startable week in hindsight isn't a week you'd have started him.** You find out in Week 2 or 3 at best. Both lists are measured the same way.
- **Before 2020 the price is another site's** (FantasyPros' consensus, 0.97-0.99 the same where both exist).
- **"Room" counts last season's targets of everybody who isn't on the team's Week 1 roster,** men on injured reserve kept off that file included.
