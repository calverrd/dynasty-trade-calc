# Questionable, no practice all week, and he plays: the run (Dec 29 2026)

**Neither form passes the filed rule. The number probably is too high for these men, and the rule was too hard for so few games.** The real score also ran before the plan was committed, by mistake (PLAN.md,
top). So this is a lead for the owner to call, not a pass. No checker has seen it.

Player-games: 259 of 176 men, 2016-2026 Week 15, who were listed Questionable with no practice for a body reason and then played. The number each season is judged against: our own model (2016-2017), the page's
form before the consensus (2018-2021), S4, today's form (from 2022). `out/score.txt`.

| | Games | Scored minus the number |
|---|---|---|
| All | 259 | **-0.95 [95% -1.65, -0.20]** |
| 2018-2025 (where the idea came from, in part) | 196 | -1.02 |
| Unseen: 2016 and 2017, our model alone | 39 | +0.18 |
| Unseen: 2026 Weeks 1-15, today's form | 24 | -2.19 |
| Unseen, together | 63 | -0.72 |

| Form | 2022-2025, squared error on his 113 games | Unseen games together | Rules |
|---|---|---|---|
| A, a flat cut (0.76 to 1.00 points) | -0.93, better in 2 of 4 seasons | -0.57 | fails 1 (seasons) and 2 (2016-2017 not below 0) |
| B, a share of his number (8 to 11%) | -1.38, better in 3 of 4 | -0.24 | fails 2 |

- **How hard the rule was** (`out/trial.txt`, made-up results): it passes 1% of the time when nothing is wrong and only 39% when the number really is a point too high. The plan said two in three for its second
  rule; all three together ask for much more than that. Failing says little.
- **What it is worth:** about 1 or 2 men a week. Start / sit pairs over everyone, 2022-2025: 57.19% against 57.16%. The page as a whole doesn't move.
- **If it is built:** form A, 1.0 points: the plan's own recipe (misses / (n + 34)) on 2018 to 2026 Week 15, 220 games. A over B is a choice made after the run: it did better on the unseen games, and it is what
  the owner described ("the injured player losing a point").

**Where I'd look hardest for my own error:** the first sight of this group was one of seven printed after three looks had failed, on games that are most of these 259. The honest evidence is the 63 unseen
games: -0.72, with luck worth about 0.8 either way.

**Correction, Dec 29, 8:19 am: "no practice all week" is too strong, here and in the plan's title.** The report's practice line is his *last* practice. The daily copies of Week 16 show it: of 26 men listed as not practising on
Saturday's copy who were on Wednesday's too, 24 were already out on Wednesday and 2 had been limited. So the group is "missed the last practice". No number changes. The live step (branch `no-practice`) says it that way.
