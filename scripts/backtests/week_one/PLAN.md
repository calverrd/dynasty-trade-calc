# J138: the first week's projection as a sign for the draft guide's Targets and Avoids

Filed Dec 31 2026 with its code (`lab.py`), before any real result is scored by it. For the redraft guide only. Nothing live changes from it.

**Why.** The owner, tonight: "Are there other edges in our website we need to research more such as … redraft/keeper pre season draft report". The guide's call rests on eleven signs picked from about 65. Season projections were never among them because Sleeper rewrites them after the season (+0.89 with the results in 2020). The projection for **Week 1** doesn't have that fault: it is one game's number, made before the season. It says how the people who set projections see his role on the day the season starts, in points, which a draft price only says roughly. Nobody has set it against the price here before (REGISTER, `docs/reports/preseason*.md` of the redraft site, J87 to J93: none).

**The data.** Sleeper's Week 1 projections, points per reception, summers **2018 to 2026 (nine: they start in 2018)**, `~/dec22_raw/sleeper_all.pkl`, the same files the weekly labs use. Picks 1 to 200, QB, RB, WR, TE, men out before Week 1 left out, results over Weeks 1 to 15 against what his position at his price gave: J87's rows and the tab's own code. The sign: his Week 1 number less what men of his position at his price are given that summer (a curve in the log of the price), in standard deviations. A man without a number gets no sign.

**Two parts, each range 97.5%.**

Part 1. Does it say something the price and today's call don't? Correlation, within position, with what the two missed.
1. Over the nine summers the whole range is above 0.
2. That way in 7 or more of the 9.
3. At least half of it is still there without the men on Week 1's injury report (2018 to 2025). A draft price at kickoff is an average of weeks of drafts and is slow to take in news; this is the check that the sign isn't only late injuries.

Part 2, read only if part 1 passes. J90 found that the experts' move from June to kickoff says something too (+0.089, seven of seven summers) and said it mustn't join the call without its own test. This is that test, with both signs: today's call plus the two, each with one weight learned from the summers before (from 2020, when the June lists start; ridge 200 as in N298), graded on 2021 to 2026.
1. The call lines up better with the results, the whole range of the difference above 0.
2. In 5 or more of the 6 summers.
3. Targets and Avoids together (the tab's own rule: top and bottom fifth in rounds 1 to 5 and 6 to 10) right at least as often.

**The trial** (`--selftest 200`, `out/selftest.txt`; the signs dealt to other men of the same summer, position and price range, an effect of known size put into the results): 200 tries. Part 1 passes 4% of the time with nothing there, 62% at 0.2 points a week for a standard deviation, 91% at 0.3. Part 2: 0%, 8% at 0.2 for each sign, 31% at 0.3, 91% at 0.5. So part 1 can see a small effect and part 2 only a fair-sized one: a fail of part 2 after a pass of part 1 says "not shown", not "no".

**What a pass means.** Part 1 alone: the guide may show it as a fact beside a man, with what it has meant. Both parts: the two signs join the call at the spring refit, with the record re-run from earlier summers only. Either way 2027 is the first summer that hasn't been looked at. Before August 2027 someone has to check when Sleeper first posts Week 1's numbers; before that day the guide has no such sign. **A fail:** not tried again in another form on these summers.

Passing part 1 on luck alone happens about 4 times in 100.

**Hand-set numbers** (NUMBERS.md N324): 7 of 9, 5 of 6, 97.5%, the ridge of 200 (N298's), a sign capped at 3 standard deviations, a curve of the second degree. None picked from results.

**What was seen before filing.** How many men have a number (`--count`), that the sign goes with the call at 0.30 and with the summer move at 0.16. J90's result on the summer move, on these same summers: part 2 is half made of a sign already known to have worked there, so its pass is worth less than it reads. 2026's Weeks 1 to 15 have been read by J87 to J93 for this guide.

**Where I'd look hardest for my own error.** (a) Timing: Sleeper's files carry the last number before kickoff, and for 2024 and 2025 the stamp on them is later (a bulk rewrite); the weekly labs found no sign of results in them, but a role named in the last days before Week 1 is in the number and not in an August price. Somebody drafting in late August wouldn't have all of it. Rule 3 covers injuries, not roles. (b) The 2018 and 2019 prices are the experts' consensus drafts, later ones Sleeper's. (c) Backs and receivers hold most of the men.

## Result (Dec 31 2026, one run; `out/run.txt`)
**Part 1 passes, by a hair.** Correlation with what the price and the call missed +0.072 [97.5% +0.000, +0.144], 7 of 9 summers (2020 and 2021 went the other way), +0.070 without the men on the injury report.

| His Week 1 number against what his price is given | Men | A week against the price | Beat it | Flopped |
|---|---|---|---|---|
| Well over (1 standard deviation) | 169 | +0.50 | 49.7% | 21.3% |
| In between | 1,022 | +0.12 | 47.7% | 22.6% |
| Well under | 187 | -0.72 | 37.4% | 32.1% |

**Part 2 doesn't pass.** With both signs in, the call lines up a little better (+0.170 to +0.190, +0.020 [97.5% -0.010, +0.049], 5 of 6 summers), and the Targets and Avoids are right as often as before (155 of 267, 156 of 268). By the trial a true effect of this size would pass about one time in ten to one in three, so this is "not shown", not "no".

What it's good for: a fact beside a man in the last days before the season, mostly a warning (well under his price's usual number flopped 32% of the time against 23%). It makes no list better. The two signs don't join the call; they are read again on 2027 as they stand. No other form on these summers.

**Fable's check (Jan 1 2027): the record stands, and the pass is thinner than "by a hair" sounds.** The lower end is +0.00017, 7 of 9 summers is exactly the bar, and leaving out one man puts the lower end at 0 or below for 329 of the 1,378 (24%). Nobody should quote Part 1 as a tested sign. Every Week 1 number of 2024, 2025 and 2026 is stamped after its game day (the plan named the first two); against the results they are no more accurate than other years' (correlation 0.50 to 0.55 for men projected 5 or more, other summers 0.41 to 0.58).
