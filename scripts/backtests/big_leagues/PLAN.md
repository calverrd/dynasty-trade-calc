# J158: the League tab's new odds, and this year's first by its chances, in big leagues and in leagues with divisions

Filed Jan 1 2027, with the code, before any league of these kinds was collected.

**Why.** Two things are built and held: the League tab's playoff odds on the lineups (`league-odds`, N345; J149) and the price of this year's first from the chance of every finish (`first-by-chance`, N343, N344; J152).
Both were tested on leagues of 10 to 14 teams without divisions. The odds are built for every league; the first's price stays the standings' elsewhere, because nothing says what happens there. This asks both questions where they weren't asked.

**Leagues.** Finished seasons of public Sleeper dynasty leagues, 2021-2025, five seasons: the rest-of-season points behind the lineups start in 2021 (the ranks' archive begins in October 2020). 2026 isn't read.
- *Big*: 15 to 32 teams, with or without divisions.
- *Divisions*: 10 to 14 teams in two or more divisions.
- Everything else as in `one_odds`: 4 or more playoff teams, the playoffs from Week 14, 15 or 16, a quarterback and five or more other lineup spots, every week played by every team (`played`). None was in the first three sets: those left both kinds out.
- Up to 110 leagues a season a kind. Fewer than 150 in a kind in all: that kind isn't run.
- `collect.py` keeps no league, manager or team id or name. Its file stays outside the repo.

**What is scored.** The code the page runs (`run.mjs`), after Weeks 4, 6, 8, 10 and 12 for the odds, and 1, 2, 3 as well for the first.
The truth in both is the overall table when the regular season ends: the places that make the playoffs, and the place a team's own first follows.
1. *Odds.* N: the lineups (`league-odds`). D: the older weights, **fed the same lineups**. The League tab live today feeds them market prices, which no lab has tried, so "better than D" isn't "better than the live tab". D0: the older weights without lineups. R: records alone.
2. *A first.* S: the page's price today, by the standings. E: by the chances. A: the played-out place. T: the price of the place he finished in. KeepTradeCut's superflex prices of Dec 24 2026 for every season, so only the place differs.
3. *Who is in a division league's bracket.* The top of the overall table, or every division's best first and then the rest by record. Counted in leagues where the two rules name different teams.

**Rules, set now.** For each kind apart.
- *Odds pass* if (a) the 95% range of N less D in the Brier score, redrawing leagues, is under 0; (b) N is better in 4 of 5 seasons; (c) no band of N's chances (with enough rows, as in J149) is more than 4 points off; (d) N is better than D0, range under 0.
  *Harm* if the range of N less D is above 0.
- *A first passes* (Weeks 1 to 3 and Weeks 4 to 12 apart) on J152's rules: (a) range under 0 against S; (b) 4 of 5 seasons; (c) under both the standings with the 1.01 at its own price and the played-out place; (d) every week; (e) at least 5% closer. And
  (f) for the big ones, closer in every size (15-16, 17-23, 24-32 teams) with 30 or more leagues.
- *The bracket*: division winners first is used for a division league if it names the exact bracket 10 points more often than the overall table, in 30 or more leagues where the two differ, and in 4 of 5 seasons.

**What follows.**
| | Passes | Doesn't pass | Harm |
|---|---|---|---|
| Odds | the page says they were tested in such leagues | the one formula stays, the page says it isn't shown to be better there | such leagues keep the older formula |
| A first | such leagues get the price by the chances (`FIRST_TEAMS`, `byStandings`) | they keep the standings' price | the same |
| The bracket | built next, as its own change | the page keeps its sentence on divisions | |

Both looks at a first must pass for a kind before its Weeks 1 to 3 use it; if only Weeks 4 to 12 pass, it starts in Week 4.

**Hand-set (N346).** 3,500 people at most to ask for leagues; 150 leagues a kind; 30 a size; 10 points; 32 teams: the largest league Sleeper allows. All judgement. The 4 points, 5% and 4 of 5 are J149's and J152's.
Chance of an odds pass if the gain here is J149's, by redrawing J149's leagues: 50% with 150 leagues, 68% with 200, 77% with 300, 91% with 400. A first passes every time with 30.

**Looks.** Seven (two kinds by three, and the count). `lab.py --trial` runs first on made-up finishes: drawn from N's chances it should pass, drawn from D's it shouldn't. If either fails, the real run waits.

**Where I'd look hardest for my own error.**
1. The pool is found through managers, starting from a few leagues, so leagues that share managers aren't independent. Ranges redraw leagues and may be a little narrow.
2. Three, four or more copies of a scoring week in one league share the same players; `one_odds` has the same limit.
3. A league may draft by lowest Max PF, or not by the standings at all. The test grades the place in the table, not the slot a team really got.
4. In big leagues the free agent a team could start is worth almost nothing: `line` (the third best free man) is often 0. That is the page's own rule.
5. Old settings: Sleeper gives a league's settings as they stood when the season ended; a bracket changed by hand afterwards counts as it stands.
6. The bracket's rule is only counted where the divisions and the bracket are both there; leagues with more divisions than places are left out.

## Before the run (Jan 1 2027; Fable's read of this plan, check 40: nothing voids the run)
- **Leagues kept:** the plan says up to 110 a season a kind. `collect.py` reads 1.3 times that, because some fail the later checks, and keeps every one that passes: 583 big leagues (111 to 125 a season) and 642 with divisions (121 to 133). All of them are used; none was picked.
- `collect.py`'s bracket line would stop on a bracket place that isn't a team number. None came.
- The made-up check (`lab.py --trial`): outcomes drawn from the lineups' own chances pass 25 of 25 times in both kinds, from the older weights' chances 0 of 25; a first passes 5 of 5 where the chances are true, 0 of 10 by lot.

## After the result: the page as it's built, against the real brackets (Jan 1 2027; `field.mjs`, `field.py`, `out/field.txt`; a reading, no rule is picked from it)
The rule (each division's best in and seeded first) came from the brackets of these same leagues, so this only says what it does to the chances. After Weeks 4, 8 and 12, a team in the real bracket or not:
- 15 or more teams with divisions (324 league seasons): Brier score 0.0994 with the rule, 0.1134 by the overall table, -12.4% [95% of the difference -0.0180, -0.0100], better in 5 of 5 seasons. By the table a 94% chance came in 87 times in 100; with the rule 92.
- 10 to 14 teams with divisions (641): 0.1037 and 0.1044, -0.7% [-0.0016, +0.0003]: too close to call, 4 of 5 seasons. Six places in a league of 12 hold nearly every division winner anyway.

## After Fable's check 42 (Jan 1 2027; `slots.mjs`, `slots.py`, `out/slots.txt`; a reading, no form is picked from it)
Two mends to the page, both of Sleeper's own rule:
- **More divisions than places.** The page fell back to the overall table. In the 10 such league seasons here (32 teams, 8 divisions, 4 to 7 places) the best of the division winners were the real field 9 times, the top of the table once. Now the best winners are in.
- **A first is priced by the slot, not the place.** 276 teams in 151 of the 324 big division league seasons got in from below the table's cut, and 57 in 53 of the 641 small ones; they pick after every team that missed. This test graded the place in the table. Against the slot really got, root mean squared, Weeks 4 to 12:

| | Today's price | By the chance of each place | By the chance of each slot |
|---|---|---|---|
| 15 or more teams with divisions | 710 | 621 | **616** |
| 10 to 14 teams with divisions | 645 | 531 | **531** |

The gain over the place is small (0.9% [0.4, 1.3] in the big ones, better in 5 of 5 seasons; nothing in the small ones), because nobody knows early which weak division will send a team. For those teams the price falls from 3,854 to 3,690; the slot was worth 3,146.
The skill over records alone with 15 or more teams is 7.52% before rounding: 7.5%, not the 7.6% first written on the page.
