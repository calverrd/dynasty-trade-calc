# J162: this year's first by its chances, in a league that drafts by lowest Max PF

Filed Jan 1 2027, with the code, before any Max PF of the leagues it's scored on was lined up with a price.

**Why.** From September 2027 a first is priced by its team's chance at every slot (J152, J158): 20% closer after Weeks 4 to 12 than by today's order. Leagues that draft by lowest Max PF were left out, because nothing was tested there. They still get today's order, as if the season were over.

**The draft asked about.** As the page orders it: the teams that miss the playoffs by Max PF, lowest first; then the playoff teams, worst record first. In a league with divisions each division's best team is in (J158).

**The price, E.** The redraft pages' simulator plays out 2,000 seasons, as in J152. A team's Max PF at the end of one of them = its Max PF so far + the points it scores in that season from here on + what it leaves on the bench in those weeks.
The bench part is one number a team: the league's average gap a week between Max PF and points, plus k / (k + 10) of the team's own distance from it, k = weeks played. E = the sum over slots of (the share of seasons the team gets it) x (what it brings at the end, the 1.01 at its own price).

**Where the 10 comes from.** J143's leagues (405 of them fit here), read for this and not scored: a team's bench gap so far carries over to the rest of its season by 0.29 after 4 weeks and 0.46 after 8, which is what k / (k + 10) gives. On those leagues (`out/look.txt`) E is 22.6% closer than today's price after Weeks 4 to 12 and 9.1% after Weeks 1 to 3; without any team gap, or with the whole of it, it's a little worse (range under 0 both times).
And a team's Max PF moves as much from week to week as its points do (0.195 and 0.194 of an average week), so it needs no luck of its own.

**Leagues.** Saved league seasons of 2021-2025. Their Max PF was never read. Every one is treated as if it drafted by lowest Max PF: Sleeper has no setting that says which do.
- *The same kind*: J149's, J152's and J159's, 10 to 14 teams, no divisions: 1,474 league seasons (39 sat in two of those sets and count once; 14 were among J143's and are left out: `apart.py`).
- *The other kinds*: J158's, 15 to 32 teams or 10 to 14 in divisions: 258 (64 and 194). The playoff teams at the end are the real bracket's where it was kept.
- Left out: a league with a kicker, a defense or defenders in its lineup, and one where more than 2% of the team-weeks scored over the best lineup I can build (it pays for something the stats file doesn't give).

**Max PF** is worked out from what the players on the squad really scored (`act.py`, `maxes.mjs`). Checked on four finished seasons of two real leagues: with Sleeper's own player points the order is Sleeper's in all four, taxi and IR included, regular season only. From the stats file it's the same in two, and up to one and two places off in the others (24 teams).

**Rules, set now: J152's.** Two looks a kind, squared error: after Weeks 4 to 12 and after Weeks 1 to 3. Each passes if: (a) E is under S, today's price, the 95% range drawing leagues under 0; (b) in 4 or more of 5 seasons;
(c) under both L (today's order with the 1.01 at its own price) and A (the price of the played-out place), both ranges under 0; (d) under S after every one of its weeks; (e) at least 5% closer than S, root mean squared.
The same kind needs 400 league seasons, the other kinds 150 (J158's).

**What follows.** A kind that passes both looks gets the price by its chances from September 2027, on the owner's yes to J152's. If only Weeks 4 to 12 pass it starts in Week 4. A kind that fails keeps today's price. The sentence "its chances by the final table" on the pick's card says Max PF there.

**Hand-set (N350).** 2% (judgement), 10 (read off J143's leagues, above). The rest is N339's and N346's.

**Looks.** Four. Before filing it was tried on J143's rows only. `lab.py --trial` runs first on made-up finishes: drawn from the played-out seasons they should pass, equal to today's order or by lot they shouldn't.

**Where I'd look hardest for my own error.**
1. The squads are those of the week the price is asked. From here on a rebuilding team sells its veterans and its Max PF falls; the simulator can't see that. It's the reason leagues use Max PF, and it pushes real last places lower than played out.
2. The leagues mostly draft by the standings, so nobody in them was playing for a low Max PF.
3. The rest-of-season points price the lineup a team would start; its Max PF has hindsight. The bench part carries that, and it's the same in every week left.
4. The 2% rule keeps leagues with plain scoring. Half the offense-only leagues pay first downs or bonuses and are left out.
5. Few leagues of 24 teams or more fit (4 league seasons), so for that size the answer is the one for 15 teams and more.
6. The same five NFL seasons as the sets before.

## Result (run once, Jan 1 2027; `out/run.txt`)

Both kinds pass both looks, every rule, in 5 of 5 seasons and after every week.

| Kind | Weeks 4 to 12: today -> by the chances | Weeks 1 to 3 |
|---|---|---|
| 10 to 14 teams, no divisions (1,474 league seasons) | 638 -> 492 (22.8% closer) | 861 -> 780 (9.4%) |
| 15 to 32 teams, or divisions (258) | 656 -> 537 (18.2%) | 913 -> 831 (9.0%) |

Root mean squared points off what the pick brings at the end. The chance of the 1.01 runs true: said 22%, 39%, 62% and 94%, happened 22%, 38%, 58% and 92% (the same kind, Weeks 4 to 12).
The gain is bigger than in leagues that draft by the standings (20%): Max PF is less a matter of who a team happened to play, so more of the end is known already.
Only 4 of the league seasons have 24 teams or more (687 -> 572): too few to say anything about that size by itself.

**What the test can't say** (1 and 2 above): in a league that really drafts this way, teams out of it sell or sit their veterans. No league here had a reason to.

## Built (held on `league-odds`, for September 2027)

- `firstOdds`, `draftOf` and `benchLeft` in index.html: a league that drafts by lowest Max PF gets its firsts by their chances, with Sleeper's own Max PF. No chances while Sleeper sends none for a team. Once the regular season is over the order of the teams that missed the playoffs stands, and the 1.01 is at its own price.
- **The playoff card's "Lowest Max PF" chance was far too sure of itself.** It had its own guess: a team's weekly average so far again every week left. Now it uses the same Max PF as the firsts. A reading on the same 1,474 league seasons (`card.mjs`, `card.py`, `out/card.txt`), after Weeks 4 to 12: where it said 81% it happened 55% of the time, and where it said 99%, 88%; now 81% and 78%, 98% and 96%. Brier score 0.0337 to 0.0294 (-12.7%), 5 of 5 seasons.
  The live page has the old guess. It shows only while a regular season is on.

## After Fable's check 43 (Jan 1 2027): READY, recounted with its own code, every figure the same

- **Where the 0.29 and 0.46 come from:** I didn't keep the code. Fable gets the same two with the median of the teams' ratios, and 0.33 and 0.50 with one slope over all of them. On the test's leagues the median gives 0.25 and 0.41. It hardly matters: 491 points off with the 10, 496 with no team gap at all.
- **Filing order:** the scored leagues' Max PF files were built minutes before the plan was committed (the 2% rule needs them), so "their Max PF was never read" is too strong: how many leagues that rule drops was known. No price, finish or chance of theirs had been worked out.
- **None of the 1,732 league seasons is known to draft by Max PF.** Each was scored as if it did. The page's words and METHODS say so now.
- The lineup solver starts a man with negative points where an empty spot is better: 228 of 72,896 team-weeks Fable looked at, 4.3 points at most. Left.
- **Not known: whether Sleeper moves a team's points and its Max PF at the same moment during a week.** The bench part is the one less the other. If the points move on Sunday and the Max PF only once the week is closed, it's off from Thursday to Tuesday. Nothing saved can say; look on a Sunday in September 2027 (WAITING.md).
- Three faults it got past the tests are caught now: the card in such a league with divisions, a league with rules of its own, one with the lottery switch on too. The card shows no "Lowest Max PF" chance while Sleeper sends no Max PF for a team, as the firsts do.
