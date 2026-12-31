# J109: fullbacks out of the running back sample

Filed Dec 31 2026 with its code, before the run.

The owner decided on Dec 11 to "take fullbacks out of the RB sample at the February pre-draft refresh, not mid-season" (NOTES, R37-02). That refresh was of the old models, which are dropped (Dec 30), and the decision never reached the 2.0 plan. Prospects 2.0 learns its late-round odds from 189 Day 3 backs, 11 of them fullbacks who were never going to carry the ball.
**A fullback:** listed FB in the Combine file or in the league's player file. The eleven are named in lab.py. For a new class it is what the Combine lists him as.

## The rule
The sample is what the owner said it should be, so the burden is turned round, as in J107 and J108: they come out unless the odds of the **other 272** get worse: log loss on 2011-2023, each class held out, may not rise by more than 0.0010 (N311) over the nine marks (4 to 20) or at 14+. A fullback who is drafted isn't given odds. J108's right Combine flags are used on both sides. One look.

**The rule can hardly fail, and that is on purpose.** On made-up results, even with fullbacks as the best late backs there are, taking them out cost 0.0007. So this isn't evidence for the owner's decision; it is a look at what the decision does before January does it.

## Already seen
Brief 37 (Dec 11) took them out for the old model and the old label: the no-forty flag still helped. J108 ran on this data tonight; it showed that none of the five fullbacks with a wrong flag came to 8 points.

## Where I'd look hardest for my own error
1. Eleven men of 283. Any difference will be small, and late backs' odds should rise a touch.
2. The league's player file is today's: a back who was turned into a fullback later would count as one from the start (Juszczyk was drafted as one). Bannon, Small and Cox weren't in the Combine file at all; they were fullbacks in college.
