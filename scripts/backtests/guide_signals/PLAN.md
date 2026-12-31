# J90: targets, busts and summer moves, part 3 of the draft guide

Filed Dec 30 2026 with its code (`lab.py`), before any real result is scored by it. For the redraft guide only: nothing on the dynasty site reads it, and nothing changes on the live redraft site from it.

## Why
The owner, Dec 30: "i want targets, busts, and late round dart throws"; "the goal is an evolving draft guide over the summer as adp and things change with players"; "if you come up with other more predictive ideas … that's fine". Dart throws were J89 (no edge). This is the other two, and the summer.
1. **There is no bust list today.** The Pre-Season tab has Avoids (the lowest calls) and a flop chance for everybody: 2 or more points a week below his price, a missed week counted as a waiver player's. That chance knows only his price, his position and the call. The call says how good he'll be on average; nothing in it says how **uncertain** he is, and a
   flop is as much about that (an old back with a big load, a man hurt two years running, one the experts can't agree on).
2. **The calls rest on eleven signals,** picked from about 65 on 2012-2025. The guides and Gemini Neon's search bring a few that weren't among those, as far as the record says.
3. **A guide that moves all summer** has to know what a move means: is a man who rose since June still a buy, or is it paid for?

## The three looks
Picks 1-200, seasons **2012-2026 (15; prices start in 2012)**, 2,541 player seasons, QB, RB, WR and TE; men out before Week 1 left out, as on the tab; Weeks 1-15, PPR. Each season is called from the seasons before it, 2016-2026 graded (11), as the tab's record is. 2026 is Weeks 1-15; Weeks 16-18 stay shut. J87's rows, rebuilt there 66 of 66. Everything new goes in at once; nothing is picked or dropped after a look.

**Look 1, busts.** The tab's own flop odds, moved by seven signs of risk, each set against what is normal at his position and price, one weight each with a smaller one by position, pulled toward none (ridge 200, NUMBERS.md N298):
how far the experts disagree on him for his rank · age · share of games missed over the last two seasons (a season since he was drafted in which he never played, on a roster or not: all of it) · a back's touches a game · share of his points from touchdowns · how much his weeks swing · rookie.
The bust list: the highest odds in rounds 1-5 and in 6-10, as many as the tab has Avoids there. All of it has to hold:
1. A lower error (log loss) than the tab's flop odds on picks 1-120, the 95% range over seasons wholly below 0.
2. In 8 or more of the 11 seasons.
3. Its list flops more often than the Avoids. This gate is close to a coin flip when no sign helps (it held in 28 to 60% of made-up worlds) and rests on about 70 men who are on one list and not the other. A list picked by flop odds is mostly running backs whatever the signs say, so **the line "the tab's own flop odds, same number" is the one to read for what the signs add;** each list's make-up by position is printed.
4. Said and did within 8 points in every band (under 15%, 15-25, 25-35, 35 and up) of 60 men or more.
5. *(added before the run)* The signs do it, not the level: the error is also lower than that of the tab's odds with only their level learned again, the 95% range wholly below 0. The new odds may set their level freely each season; without this rule a look could pass because the tab's odds sat a little high or low, with no sign helping.

**Look 2, targets.** Eight new signals beside the eleven, in the site's own fit, nothing else changed: how much the draft expects of the other backs, receivers and tight ends on his team · how early his quarterback goes · air yards a target (WR, TE) · yards after the catch a catch · a back's share of runs of 10 or more yards · a quarterback's expected points added a pass
play · NFL draft pick, years 1-3 · his target share against the season before. All of it has to hold:
1. The call lines up better with the results (correlation within position, the tab's own measure), the 95% range over seasons wholly above 0.
2. In 8 or more of the 11 seasons.
3. The target list isn't shown worse against the price (90% range).
4. With each season of 2012-2025 called from the other 13: better in 9 or more of the 14.

**Look 3, summer.** It tests the whole move as it stands at kickoff. A move part of the way through a summer isn't tested, and the guide's words have to say so. The experts' ranks (FantasyPros, weekly from 2020): his place at his position in the first list of June against the last one before kickoff. **Seven summers, 2020-2026: a data limit;** past summers' draft prices by month aren't kept anywhere we may read. Does the move say anything beyond the kickoff price and the call? Either way counts.
1. Its correlation with what the price and the call missed: the 95% range over the seven summers leaves out 0.
2. The same way in 6 or more of the 7.

**What each can see** (`--power`, dealt signs with an effect put in; `out/power.txt`). Nothing put in: look 1 passed 0 of 60, look 2 0 of 60, look 3 6 in 100. **Passing means every rule, not only the ones on the error.** Look 1 finds a sign worth 0.4 log-odds (flops 26% against 34% for one standard deviation) 55% of the time and one of 0.3 27% of the time (62% and 32% by rules 1, 2 and 5 alone). Look 2 finds one signal worth 0.7 points a week 72% of the time and one of 0.4 only 13%: eight signals that know nothing cost the
call 0.012 of its 0.17, and they have to earn that back first. Look 3 finds 0.3 points a week for one standard deviation of the move 83% of the time and 0.2 57%. So looks 1 and 2 can miss small real gains; a fail doesn't show there is nothing.
Three looks: at 95% each, the chance that one passes on luck alone is a few in a hundred for 1 and 2 with their second conditions, and 6 in 100 for look 3. Said with any pass.

## What follows
- **Look 1 passes:** the guide's Busts are that list with its record, and the flop chance on every card is the new one. **Fails:** no bust list; the Avoids keep their name, with how often they flopped printed beside how often they fell short.
- **Look 2 passes:** the eight join the model at its yearly refit. **Fails:** the eleven stay. No smaller set of the eight is tried on these seasons.
- **Look 3 passes:** the guide says which way a summer move points and by how much, as a fact beside the player; it isn't added to the call without a test of its own. **Fails:** the guide says that a rise or fall since June has told nothing beyond today's price, and shows the move as a fact.
- Whatever passes is graded again on 2027, the first clean season.

## Result (Dec 30 2026, the one run at 36c0b663; `out/lab.txt`)
**Look 1, busts: does not pass.** The seven signs make the flop odds no better: log loss +0.0011 a man on picks 1-120 [95% -0.0007, +0.0029], better in 4 of 11 seasons; against the tab's odds with only their level learned again +0.0012 [-0.0005, +0.0029]. Their list flopped 34.4% of 244, the tab's own flop odds 33.2%, the Avoids 33.2%, everyone in rounds 1-10 25.4% of 1,226. Every weight is near nothing (0.06 log-odds at most).
**Look 2, targets: does not pass.** Nineteen signals line up no better than eleven: 0.165 to 0.157, -0.0079 [95% -0.0266, +0.0108], better in 4 of 11 seasons and 5 of 14 left out. Targets 57.6% right with eleven, 55.5% with nineteen.
**Look 3, summer: passes.** Men who rose with the experts from June to kickoff did better than the price and the call said, men who fell did worse: correlation +0.089 [95% +0.059, +0.118], the same way in 7 of 7 summers.
| Against June, his place at his position | Men | A week against the price | Beat it | Flopped |
|---|---|---|---|---|
| Rose a third or more | 72 | +0.44 | 57% | 15% |
| In between | 1,039 | -0.04 | 45% | 24% |
| Fell a quarter or more | 49 | -0.80 | 39% | 39% |

**How to read it.**
- The seven seasons lie closer together (0.03 apart) than about 166 men a season should allow (0.08), which is luck and makes the range too narrow. By the noise that size of season has, it is +0.03 to +0.15: still above 0.
- One look in three passed; look 3 passes on luck alone about 6 times in 100 (how often luck alone reaches +0.089 wasn't counted).
- It is the whole move at kickoff, against the kickoff price. Part of it may be a draft price that is slow to follow the experts in the last weeks. A move part of the way through a summer isn't tested.
- 72 and 49 men: the size of it is rough.
- **As filed:** no bust list, the Avoids keep their name, with how often they flopped beside how often they fell short; the eleven signals stay and no smaller set of the eight is tried; the guide shows a summer move with what it has meant, and it isn't added to the call without a test of its own. All of it is graded again on 2027.

## The closed classes
Rookies and young players of the 2024 to 2026 draft classes are among these rows, as in J87 and J89. Only totals and weights over all seasons are printed, never a player's or a class's result; nothing reads the 2.0 odds and nothing here goes to the Prospects or Rookies 2.0 work.

## What was seen before filing
- How many men have each sign and its spread (`--count`), and that 26.0% of picks 1-120 flopped (the tab's record has it).
- An early self-test took a sign out on real flops and showed that a back's touches moved 2021's odds by less than 0.1 point: a glimpse that this sign weighs about nothing. It stays in. The self-test uses made-up flops now.
- The tab's record on these seasons, J87's and J89's results.
- After filing and before any run (Dec 30, 5:25 p.m.): rule 5 of look 1, `--power` again for look 1 (rules 1, 2 and 5), a self-test with flop odds that are only at the wrong level: the error falls and the look doesn't pass. No real result was scored.

## Where I'd look hardest for my own error
- **The seasons have been asked a lot:** about 65 signals, three ways to pick darts, J89. The eleven were picked on them; the eight and the seven come from people who had seen these seasons. The old report lists some of the 65 by kind and not all by name: age, workload, last season against price and the experts' disagreement were tried there **for the call** and left out.
  Here three of them are asked something else, whether he flops.
- **Expert ranks are by position before 2020 and overall after,** so the disagreement is read against what is usual at his rank in that season.
- **Team in the signals is his Week 1 team.** In June it can be another one: `crowd` and `passer` move over the summer with trades and signings, and with every teammate's price.
- **A flop counts a missed week as a waiver player's.** By points a game in the games he played (the owner's favourite guide's way) an injured star isn't a flop. Both are printed.
- **The experts' June list follows the news of the spring;** a man hurt in August falls and is mostly gone from the rows if he's out by Week 1. So "fell" here is mostly lost roles, not injuries.
- **Weights learned on 2012-2015 are the thinnest,** and 2016 is called from four seasons.

## Fable's read (Dec 30, high): FIX FIRST, small mends, no rule changed
No leak found, the grade fair to the tab (its flop odds here equal the published path), rule 5 right and enough (0 of 40 passes for a wrong level by position, a bent price curve or season swings), the eleven's calls unchanged to the last digit after a fit with nineteen. Mended before the run:
1. The power figures now give the share that passes **every** rule beside the share that passes the rules on the error.
2. Each list's make-up by position is printed, and rule 3 says what it's worth.
3. 40 men who weren't rookies and had missed all of last season (24 in picks 1-120) read as "unknown" on missed games; they count as having missed it. The same for the season before: 36 more men (22 in picks 1-120). "In the league" goes by his years since he was drafted, on a roster or not: of the 40, 15 were on no team that season. A year out of football isn't "unknown".
4. The self-test runs the whole road, all three looks and the rules, on dealt signs and made-up results; it now catches a sign fed by the same season's weekly sums or totals, a rise turned round, a band that is off, a grade that takes in picks after 120. `--run` writes each line as it's printed, so a crash can't leave a result seen and nothing filed. It stops if the draft file ends before 2026.
5. N298 has the bands, 9 of 14 and 6 of 7, and the numbers inside the signs are marked at their lines.

An idea of Fable's for a later lab: ask the bust question in two parts, will he miss games and will he score too little when he plays.

**Fable's third read (the mends): RUN IT.** Old and new code grade the same to the last digit on made-up worlds; only `missed2` moved.

## Files
`lab.py --selftest` (39), `--count`, `--power`, `--run` once: `out/lab.txt`.
