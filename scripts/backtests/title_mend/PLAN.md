# J161: a title chance that runs true

Filed Jan 1 2027, with the code, before any league of it was collected.

**Why.** J159: the title chances worked out on `league-odds` beat the records alone in all five seasons, but a big favorite's run about 5 points high. They said 34% and 29% won.

**The idea.** The page plays the playoffs with every team as strong, against the league's middle, as it is in the regular-season weeks left. By then part of that edge is gone: injuries, rest, trades, pickups.
So in the bracket, and only there, a team's edge over the league's middle counts K of itself. The playoff chance and the bye don't move.

**Where K comes from.** J159's 981 league seasons, whose titles were read already, so K may be picked there and has to be tested elsewhere. `run.mjs` plays each season's bracket once for every option on the same draws: K from 1 down to 0.4, and another shape, one more draw of how good a team is by then.
Picked by log loss (`out/fit.txt`): **K = 0.6**: chances the page puts at 25% or more then say 30.0 and 30.0 came; the page says 33.6. Leaving a season out it is 0.6, 0.7, 0.7, 0.5 and 0.6 (2021 to 2025). Redrawing the leagues it falls between 0.5 and 0.8 in 91 of 100. The extra draw comes close at 1.5 and is no better.
Looked at after that, and nothing picked from it: 0.6 is best after Weeks 4, 6, 8 and 10 and 0.8 after Week 12 (90% of redraws 0.6 to 1); 0.6 with 12 teams, 0.9 with 10 (0.6 to 1). One number for all.

**Leagues.** Finished seasons, 2021-2025 (the rest-of-season points start in 2021), of public Sleeper dynasty leagues. Their titles were never read. 2026 isn't read.
- *The same kind*: J159's, 10 to 14 teams without divisions, found with another seed (161), up to 325 a season. A league season that is among J159's is left out by its scores.
- *The other kinds*: J158's, 15 to 32 teams and 10 to 14 in divisions, up to 143 a season of each. Their places were read in J158, never their champions. The held build shows a title chance there too, and nobody has looked at it.

**Scored.** After Weeks 4, 6, 8, 10 and 12, each team's title chance against who won the bracket:
N mended, D the page as it is (J159's N), R the records alone.
A season is graded with the K picked **without** it (0.6, 0.7, 0.7, 0.5, 0.6), since new leagues of an old season still hold the players who were hurt that December. The fixed 0.6 is printed beside it.

**Rules, set now.** For the two kinds apart. Passes if:
- (a) the 95% range of N less R in the Brier score, redrawing leagues, is under 0;
- (b) N beats R in 4 of 5 seasons;
- (c) no band of N's with 300 or more team-weeks is surely wrong: 4 points off or more, and the 99% range of the gap leaves 0 out (J159's rule);
- (d) N is closer than D: the 90% range of the difference in the Brier score, redrawing leagues, is under 0.

**What follows.**
| | Passes | No pass |
|---|---|---|
| The same kind | the 0.6 goes into the page's bracket; the words say title chances hold up; the "runs 5 points high" sentence goes | the page stays as it is, with that sentence; the owner decides if the title chance stays |
| The other kinds | the same for them | they keep the page's bracket; but if (d) passes and only a band is off, they get the 0.6 and the words say which band |

The other kinds get nothing if the same kind doesn't pass.

**Chance of a pass**, by made-up champions on J159's leagues (`out/power.txt`, 40 sets each): with 500, 750 and 1,000 leagues 23, 26 and 37 pass if the mended chances are the true ones, 0, 3 and 1 if the page's own are, and none if the records' are.
(d) was first "no further off than D". If the page's own chances were the true ones that let the mended ones through 13 times in 40, so it was made stricter before this was filed.

**Hand-set (N349).** K 0.6 and the five left-out ones: fitted, as above. 500 league seasons a kind at least; 25% for the line that compares what big chances said with what came; 90%: judgement. The rest is N347's.

**Looks.** Two: the two kinds. `lab.py --trial` runs first on made-up champions on the new leagues; if the mended chances don't pass there nearly always, the real run waits.
Fable's check 42 is reading how the page plays its bracket while this is filed. If it finds a mistake there, K was fitted with that mistake in it: this run waits and the plan is filed again.

**Where I'd look hardest for my own error.**
1. Five seasons only, and the same five. A December in which the favorites' stars were hurt pulls K down for every league of that year; the left-out K's are the guard. 2026's finished leagues are the first real new season: read them in January, and say on the page if the chances don't hold.
2. The same player-weeks sit in many leagues, so a range that redraws leagues is a little narrow.
3. The edge is cut toward the middle of the whole league, not of the playoff teams.
4. Two-week rounds and finals are few (they're counted). K was fitted almost only on one-week rounds.
5. The trade strip shows how a trade moves the title chance. With K it moves less. Nothing here grades a move, only the chance itself.
6. In the other kinds, a league's divisions are read as they stood when the season ended.

## Before the run (Jan 1 2027)
- **Fable's check 42 found no mistake in how the page plays the bracket**, so the run goes ahead. Two things in the page changed since K was fitted, neither for J159's kind of league: with more divisions than places the best division winners are in, and a first goes by the slot. The code path of the title chance in a league without divisions is the same.
- **Put right:** this plan says the title chance "stays". It isn't shown before the playoffs start, on the live page or on the held one. So a pass means it may come back on the card, if the owner wants it; a no pass means it stays hidden.
- J159's gap went the other way in 2024 (7.4 points low; 4.8 to 9.2 high in the other four), which K can't mend. Each season is graded with a K picked without it, as filed.
- **Who gets the byes with divisions (`byes.mjs`, `out/byes.txt`, a reading on the real brackets of the leagues collected for this run; no champion read):** of 628 league seasons whose field the page's rule names right, division winners first names the teams with a bye in 620, the overall table in 420. Where they differ, 203 to 3. So the page's rule stands.
- **Divisions turned off leave their numbers behind.** 23 of 434 finished leagues without divisions still have one on every roster, and their brackets go by the table (21 where both rules agree, 2 to 0 where they don't). The held page would have put their division winners first. It asks the league's own setting now.

## Trial (`out/trial.txt`, Jan 1 2027)
On made-up champions of the new leagues, 40 sets each. The mended chances, when they are the true ones, pass 38 (the same kind) and 39 (the others). When the page's own are the true ones they pass 1 and 1, when the records' are 0 and 0. So the real run went ahead.

## Result (`out/run.txt`, Jan 1 2027): no pass, for either kind
| | The same kind | The other kinds |
|---|---|---|
| League seasons, team-weeks | 1,484, 87,790 | 1,225, 96,260 |
| (a) Mended less records, Brier score | -0.00113 [95% -0.00165, -0.00062], holds | -0.00192 [-0.00232, -0.00154], holds |
| (b) Seasons better than the records | **3 of 5, fails** (2022 +0.00049, 2023 +0.00047) | 5 of 5, holds |
| (c) Bands surely 4 points off | none, holds | none, holds |
| (d) Mended less the page as it is | -0.00037, 90% range under 0 (-0.00020), holds | **+0.00008, fails** |

Chances the page puts at 25% or more: in the same kind it says 33.8, mended 30.3, and 28.3 came; in the others 33.0, 28.8 and 30.2.

**What it means.**
- The fault is real. In leagues of 10 to 14 teams without divisions the page's big title chances ran high again on 1,484 new leagues: said 34, did 28; said 46, did 35. Both bands are surely off.
- The mend takes that away there, and beats the page in three seasons of five. But in two seasons the records alone did as well as either, so a title chance before the playoffs isn't shown to be worth more than the standings every year. J159 had it ahead in all five; on new leagues of the same seasons that didn't come back.
- In big leagues and leagues with divisions the page as it is had no band surely off and the mend doesn't help. Nothing was filed for the page alone there, so nothing follows from it.

**What follows, as filed.** The page stays as it is. No title chance before the playoffs start. These leagues' champions are spent: no other K, shape or split is read on them. 2026's finished leagues are the next new season (January), for the page as it is and for K 0.6 as it stands.
