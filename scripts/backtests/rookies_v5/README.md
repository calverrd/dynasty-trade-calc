# Rookies 2.0: a better order for what comes next (run once, Dec 28 2026)

**Answer: ranking on expected points in his next years clears the filed rule at TE by a hair (a lead, not a finding) and leans the same way at WR and RB without passing. QB should keep today's order.** Plan, rule and code were filed before the run (PLAN.md). Fable ran it clean and found no leak (Dec 28); the wording below is corrected after that check.
Classes 2011-2023, rookies with 2+ games, each class held out. Share of pairs within a class put in the right order, each pair counted by the points a game between them. 2026 and the classes of 2024 on were not read.

## The four tests (98.75% ranges)
| | Today's order | New | Gain | Classes better | Verdict |
|---|---|---|---|---|---|
| WR (327) | 87.3% | 87.9% | +0.5 [-0.2, +1.6] | 8 of 13 | no |
| RB (228) | 84.4% | 85.9% | +1.5 [-0.2, +3.4] | 9 of 13 | no: the range just reaches 0 |
| **TE (138)** | 76.1% | 80.2% | **+4.2 [+0.1, +10.3]** | 8 of 13 | **passes, barely** |
| QB (84) | 90.3% | 88.9% | -1.4 [-6.3, +1.6] | 1 of 13, 8 the same | no |

## What seems to work (the reason is a guess, not shown)
- **Changing the question, not adding inputs.** The tab sorts by the odds of a hit over Years 1-3, which counts a rookie year that is over. A plain line on draft-day odds and his points a game, fit to his next years, does as well as anything here: WR +0.7, RB +1.4, TE +4.1, QB -0.8 (out/after.txt). **But the plain line is not what passed.** Put through the filed rule itself, it fails at every position: WR on rule 1, RB on rule 2, TE on rule 3, QB on all. Draft slot and the Late-Round inputs add next to nothing on top.
- **Fitting on Years 2-4 is no better than fitting on Years 2-3** (+0.1 at WR, -0.2 at RB and TE, 0 at QB; the two lines tie at 0.998 or higher). **Grading on them does matter at TE:** graded on Years 2-3, TE is +2.9 [-0.9, +8.2] and fails.
- **The TE pass is thin.** The class of 2011 alone is 55% of the gain: +2.1 without it, +1.4 without 2011 and 2012. Flipping the sign of each class's gain at random does as well 2% of the time, and four tests ask for about 0.6%. It leans on tight ends of 2011 and 2012 who hardly played as rookies: without Julius Thomas, Jordan Cameron and Ladarius Green it is +1.1; without those and the three that hold it back most, +1.8.
- **WR's gain is all in placing the washouts**, not in sorting the players anyone starts. With every pair counted evenly, RB looks better than TE.

## Against the Late-Round Year 2 Model (classes 2022 and 2023, the players he scored)
| | His | The tab today | New |
|---|---|---|---|
| WR, 33 players | 88.3% | 84.9% | 86.0% |
| RB, 17 players | 75.3% | 74.2% | 77.5% |

At RB the new order is ahead of his; at WR it closes about a third of the gap. **Neither gap is more than luck** (new minus his, 90%: WR -6.3 to +0.7, RB -3.4 to +9.3), so this can't show we are as good or better, only that we are close. WR is where he still leads. His scores aren't in the repo.

## Next: January
Overtaken the same day: the owner asked for the tab itself to answer Years 2-4, so the build on branch `rookies-whats-next` does that (rookies_v2/PLAN.md Amendments 6 and 7 there) and no separate "What's next" sort is planned. One class can't settle an order either way (25 WR, 18 RB, 11 TE in 2024): it can only fail to contradict it. JANUARY_PROCESS section 15 has the plan.

## Where I'd look hardest for my own error
1. The plain line was picked as the simplest after seeing the parts. It wasn't one of the filed tests; the filed procedure chose among six. Looks at these classes in all: the six orders, six variants in after.py, and Fable's own probes.
2. TE rests on a few players. RB and WR didn't pass.
3. The tab's order wasn't built for this question, so part of the gain is the question.
4. These classes have been used many times, and I knew the head to head for 2022 and 2023.
