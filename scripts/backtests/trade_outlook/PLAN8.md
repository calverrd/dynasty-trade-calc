# J102. "Would you take it?" as a chance (filed Dec 31 2026 with its code, before any real result was read)

Owner, Dec 30: "There are a lot of things that I don't know of they are actually accurate." "Add 'is it needed' to your list. We probably need to simplify some of the data we are showing." And, on odds (Dec 28): "When it says 80%, I expect that the player has an 80% chance."

**Why.** The card adds up to eleven kinds of points by weights somebody chose (N86) and says a word: Take it, Lean yes, Coin flip, Lean no, Pass. Nobody has counted how often each word came true. J74 found that few of the parts say anything about what a team went on to score: for a contender this season's lineup and the fit line, for a rebuilder the lineup, the 2-year line and the age line. Can a card of those parts alone, with weights learned from other summers, say its chance out loud, and say it better than today's total does?

## What is graded
The same 108 made-up leagues, cards and grading as J74 (`whole.py`, `team.py`, `leagues.py`; summers 2015-2023, 9 of them, results through 2025; players only; no class after 2023): 200 cards a team, both sides of each, a side in its own horizon (a contender this season, a rebuilder seasons two and three; a team in between is left out). A trade **helped** if the team's best weekly lineups scored more with it than without it. One that changes nothing is half a yes (12% and 11% of the sides).

## Two looks (one a horizon), sharing 5%
- **Today's card:** its total turned into a chance by a logistic line. Both the total as shown and the total before its caps are tried and the better one is the bar.
- **The tested parts alone:** a logistic line on `now` + `fit` (contenders), on `now` + `fut` + `age` (rebuilders), in the card's own points.
- Both lines are fitted for each summer on the summers that share no season with it (more than two years away), on the three 12-team types, each summer and type counting the same. 24 teams are scored by the same line.

**The measure** is the Brier miss (x100; a coin's is 25), averaged by summer and league type. **The tested parts pass if:** (1) the one-sided 97.5% low end of the difference over nine summers is above 0; (2) better in 7 of 9; (3) not worse in any of the four league types; (4) in each fifth of the chances, said and happened are within 5 points; for rebuilders (5) better on the summers that share no season.

**Reported, no rule:** how often each of today's five words came true, with the average gain in points.

## What follows (nothing live before Jan 10, then the owner's say and `push`)
- **Contenders pass:** their card leads with the chance ("trades like this one helped 62 times in 100"), and its word goes by the chance: 60+ Take it, 55 to 60 Lean yes, 45 to 55 Coin flip, 40 to 45 Lean no, under 40 Pass (N305, judgement). Value stays beside it as its own line, and the page's caps stay: a side both markets have losing never gets a yes. The untested parts lose their points and stay as words, if the owner wants them at all.
- **Rebuilders pass:** the same, and the card says it speaks for points, not for what the team is worth after. **They fail:** their card stays as it is.
- Either way the record of today's five words goes into ACCURACY.md.

## Seen before the run
- J74's result, on these same summers: the parts were chosen there (+0.283 and +0.059 for contenders; +0.983, +0.030 and the age line for rebuilders) and its order test says the contender's lineup number alone beats the total (0.29 against 0.24). **So this is no independent test of which parts matter.** What it can still say: whether the chance is right in a summer the weights never saw, and what the words are worth.
- **One shuffled run** (results dealt among men of a position at nearly one price): contenders +0.36 [low end +0.12], 8 of 9, all four types up: passes; rebuilders +0.16 [-0.03], 6 of 9: fails. The shuffle leaves in what a price leads to, which is most of what the lineup number reads, so **a pass for contenders is expected** and close to known. Its fifths: said 31, 43, 47, 50, 60, happened 31, 39, 47, 52, 62.
- The self-test: `check_calls.py`, 16 checks (the parts as the truth pass, today's score as the truth fails, nothing at all comes out level, one league type the other way round stops it, a league by hand, a summer's own results never reach its chances).

## Where I'd look hardest for my own error
1. **Made-up leagues** (PLAN2, points 1 to 6): the partner always says yes, rosters stand still, nobody sits the wrong man.
2. **Nearly even trades only.** All cards sit inside the page's fair range by value, so nothing here says what a chance is worth when a side overpays by 30%. That is why value keeps its own line and the caps stay.
3. **Summer trades only.** The lineup number in October is a rest-of-season number; how often it's right then hasn't been counted.
4. **Both sides of a trade are in the table.** They aren't independent; only the nine summers count as separate.
5. "Helped" says nothing of how much. The average gain is printed beside it.

## Result, part 1 (Dec 31 2026, run once on commit 54813830; `out/calls.txt`)
**Both pass.** Miss x100, lower is better:

| | Today's total | The tested parts alone | Better by | Summers | Said and happened, in fifths |
|---|---|---|---|---|---|
| Contenders, this season | 20.46 | 20.06 | +0.41 [low end +0.07] | 7 of 9 | 30-30, 43-40, 48-48, 50-52, 61-63 |
| Rebuilders, seasons two and three | 21.44 | 20.91 | +0.53 [+0.14] | 7 of 9 | 39-39, 47-46, 52-51, 56-56, 65-64 |

Every league type is up in both, the 24-team one too. How often today's words came true (12-team types, 90% range over summers):

| | Take it | Lean yes | Coin flip | Lean no | Pass |
|---|---|---|---|---|---|
| Contender | 61% [59, 63] | 55% [53, 58] | 48% [46, 49] | 42% [41, 44] | 34% [30, 37] |
| Rebuilder | 58% [56, 59] | 58% [57, 60] | 51% [49, 54] | 49% [46, 52] | 46% [43, 50] |

So a contender's words are in the right order and mean something. A rebuilder's say little: his Take it is no better than his Lean yes, and a Pass still helped 46 times in 100. What the total gets wrong for him is this season's lineup, which it counts at 15%: the men who make a lineup better now are mostly the ones who still score in seasons two and three.

## Part 2 (filed after part 1's result, before its own run): is a chance bought with trade value?
Part 1 grades points alone, and a rebuilder also has to own something afterwards (PLAN2's point 9). The same chances against the market two summers later, by the page's formula, on the summers whose later prices are in the table (2015-2021, 7).
**Rule, each horizon:** the chance may set the word alone if (1) trades with a chance of 55 or more aren't behind at that market on average and (2) within a team's own trades the chance's order doesn't run against that worth (rank correlation not under 0 on average). If either fails, the word needs both: the chance and the 2-year value line. No look at a new form: it only decides what stands beside the chance.
**Seen before this run:** one shuffled run (contenders +2.2% and +0.03, rebuilders +3.5% and +0.01: both may speak alone), and J74's figures on the lists (a list picked by price alone was 5.5% behind after two summers, today's Finder 18% ahead), which say this isn't settled. Self-test: three more checks, 19 in all; part 1's output is the same to the digit after the change to `calls.py` (the shuffled run, compared).

## Result, part 2 (Dec 31 2026, run once on commit a6edcdc6; `out/calls_worth.txt`)
**The chance may speak alone, in both horizons.** Worth at the market two summers later, my side less theirs in % of the bigger, summers 2015-2021:

| Chance | under 40 | 40 to 45 | 45 to 55 | 55 to 60 | 60 and up |
|---|---|---|---|---|---|
| Rebuilder | -23.8% (0 of 7 summers) | -19.8% (0 of 7) | -3.9% (0 of 7) | +9.4% (7 of 7) | +13.0% (6 of 7) |
| Contender | +1.1% (3 of 7) | +0.1% (2 of 7) | +2.8% (7 of 7) | +4.5% (6 of 7) | +1.4% (3 of 7) |

For a rebuilder the two go together: the trades likeliest to add points later also kept their price. For a contender the chance says nothing about the price. The page's 2-year line alone orders that worth best of all: 0.25 for contenders and 0.24 for rebuilders, above 0 in 7 of 7 summers both (today's total 0.06 and 0.22, the chance 0.02 and 0.18). (The 90% ranges in the printout use the t value for nine summers; seven would make them 4% wider.)

## Part 3 (filed after parts 1 and 2, before its own run): the simplest card, for every team
Eleven kinds of points could be two chances. **One line for each horizon, the same for every kind of team:** this season from the change in the lineup alone; seasons two and three from the change in the lineup and the 2-year value change. The fit line (0.016 a point) and the age line (0.069 a point) hardly move part 1's chances and are left out. The inputs are read back from each card's points into plain percentages (`natural()`; the two sides of a trade must agree on the 2-year change). Each goes in as its square root with its sign, so a small change counts for more than its size.
**Passes if** (1) in both horizons, for the teams part 1 graded (contenders this season, rebuilders later), its miss is no more than 0.1 above part 1's longer form, and it beats today's total by part 1's points 1 to 3; (2) said and happened are within 5 points in every fifth **for all three kinds of team in both horizons** (six rows; the in-between teams, and the horizon a team isn't playing for, weren't graded before); (3) both seats agree in 98% of the cards. No new choice of parts; the lines January would use are then fitted on all nine summers.
**What follows a pass:** the January card shows every team the same three lines: its chance this season, its chance in the two seasons after, and value today with the 2-year change. A contender's word goes by the first, a rebuilder's by the second (part 1's lines, N305); **an in-between team gets both chances and no word of its own**, because no horizon has been graded as its goal. The other lines become words without points. A fail: part 1's forms stand, for contenders and rebuilders only.
**Seen before this run:** parts 1 and 2; and shuffled runs of this part. The first, with straight percentages, said 45 where 38 happened for small losses. Four shapes were tried on those same shuffled rows: straight (furthest apart 6.7 points), square root of the lineup change (3.1), of both (3.1), power 0.7 (4.4). The square root of both was kept: one shape for both, best or level on every line. With it the shuffled run passes, just (the rebuilders' low end is +0.00). So the shape was chosen on shuffled data, never on a real result, and **a pass says that the chance is honest and as good as the long form, not that it knows more than the prices do**: prices carry most of it.
**Where I'd look hardest here:** the shuffled rows keep what a price leads to, so choosing a shape on them isn't blind to everything real; a lineup change under 1% is shown as 0 by the page and so here; and "scaled" means the page's own scale for a league's size (`lineupScale`).

## Result, part 3 (Dec 31 2026, run once on commit d17cb177; `out/chance.txt`)
**FAILS, on point 1 alone and by a hair.** Rebuilders: over today's total +0.48, low end -0.01, 7 of 9 summers, every league type up; contenders +0.45 [+0.10], 8 of 9. Its miss is level with part 1's form (20.02 against 20.06; 20.96 against 20.91). Points 2 and 3 hold: said and happened in fifths, all six rows, never more than 2.7 apart:

| | This season | Seasons two and three |
|---|---|---|
| Contender | 32-30, 40-40, 50-49, 54-53, 64-63 | 38-39, 45-46, 50-51, 55-54, 62-61 |
| In between | 33-33, 43-43, 50-50, 58-57, 68-68 | 39-39, 46-45, 51-52, 56-53, 63-61 |
| Rebuilder | 34-37, 45-47, 54-55, 62-62, 71-72 | 38-39, 46-47, 52-51, 57-56, 64-64 |

So by the rule part 1's forms stand, for contenders and rebuilders only (`calls.py --lines` fits them on all nine summers, `out/lines.json`; no test in it), and an in-between team's card stays as it is.

## Once more, on a summer nobody has read (January 2027; filed now)
All of J73 to J79 and this plan read the summers of 2015 to 2023. **The summer of 2024 is the first unseen one:** its seasons two and three are 2025 and 2026, over on Jan 10. Its leagues hold the draft class of 2024, so it waits until that class's one-time tests are done (JANUARY_PLAN step 3), and it is graded before March 1.
- 27 made-up leagues a type at the summer of 2024's prices, drawn and run through the page as J74's were (`leagues.py`, `finder.mjs`), more drafts instead of more summers, no line fitted again: part 1's lines from `out/lines.json` and part 3's from `out/chance.json`.
- **Part 1's forms go live only if** their miss is below today's total's in both horizons and no fifth is more than 8 points off (one summer is noisier: 8 is judgement). **Part 3's form takes their place if** its miss is no more than 0.1 above theirs in both horizons and its six rows are within 8 points too.
- One summer can't show an edge by itself; it can stop one that was luck.

**Built and locked Dec 31 2026 (`summer24.py`; no result of the seasons 2024 to 2026 was opened).** The paragraph above had no code. What a trade card says in the summer of 2024 is no result, so all of it is done now and January only scores it:
- **Prices** (`--prices`): as J73's, with 2024 in. 145 real dynasty startup drafts, Aug 3 to Sep 1; 124 men matched, the rest of the 303 estimated as before (misses 22 places over the first 100). Fewer drafts and men than any summer before.
- **Leagues and cards** (`--leagues`, `finder.mjs`): 27 a type, 108 in all, today's page. Run again on one of J74's leagues, today's page finds the same 44,540 trades with the same scores and says the same on all 640 cards both runs drew.
- **Lines** (`--lines`): part 1's and part 3's as filed. Today's total needs a line too, so it gets one from the same nine summers (`out/summer24_lines.json`, sha256 `90dbb078ed2dd98fd1ecbb89345410efdcb27bcbeae5703800eed77cf89bde77`).
- **One read:** `python summer24.py RAW LAB`, after step 3 of JANUARY_PLAN.md, before March 1. It refuses if the season isn't final, or a league, a card or a line isn't the locked one (`out/summer24_lock.txt`, sha256 `91e52dd5386d0e63883f4ed237d88165ecf30d6af4ec833fcaaa422ee6ca929d`).
- **What the rule would have done to single past summers,** each by lines from the summers that share no season with it (3 leagues a type): part 1's forms, better on average, **would have held in only 4 of 9**, and part 3's would have taken their place in 1. Both horizons beat today's total in 6 of 9; in two of those a fifth was more than 8 points off (9.2, 11.2). Both were worse in one (2018).
- **So a third answer, added now, before the read:** *hold* stays as filed (below today's total in both horizons, no fifth more than 8 off). *Stopped* means worse in both. Anything in between goes to the owner, with the ten-summer average beside it and the reminder that the first nine chose the parts.
- **Practised** (`--practice`): every man plays the seasons 2021 to 2023 of the man at his position and place in the summer of 2021, so no season after 2023 was opened. It runs to the end in 17 seconds, on about 71,000 sides a kind of team, with every man placed. Its answer means nothing (it came out *stopped*, on 2021's luck again); it showed the *stopped* and the ten-summer lines print.
- Self-test `check_summer24.py`, 8 checks. `lab.py`, `team.py` and `prices.py` learned to take one more season; their own checks pass and J102's shuffled run comes out the same to the digit.

## Side checks (Dec 31, after the results; report only, no rule; `sides/`, `out/sides.txt`)
Looked at once each on the same rows, so none of them is a test.
- **By kind of trade.** Inside 14 kinds of trade by position and age, said and happened are mostly within 5 points. A rebuilder who sends a running back of 27 or older for a man under 25: said 56, happened 58, 32% ahead at the market two summers later.
- **One blind spot.** A rebuilder who gets a running back of 27 or older and whose lineup goes up 10% or more by it (1,026 sides): said 62, happened 51, too high in 8 of 9 summers; at 29 and older 63 and 43. The other way round (252 sides): said 40, happened 48. The card counts this season's lineup as if it lasted. PLAN9.md (J103) tests a lineup read as it will be.
- **The page's "edge in 2 years"** (50,400 trades, summers 2015-2021): said -24, -16, -9, 0, +9, +16, +24%, turned out -26, -13, -10, +1, +12, +14, +26%. The favoured side was ahead 66 to 69% of the time at the two ends. One trade's typical miss is about 50 points.
- **The page's "ahead about X%" (N154)** on the same trades: within 5 points of what happened at every step from 25 to 70; in 2015-2017, before the years its curve was made on, 5 to 11 points too sure at the ends.
