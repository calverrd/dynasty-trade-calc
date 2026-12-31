# Check of reviews/prospect_shadow_2 (filed Dec 26 2026 with its code, before it was run)

The Dec 26 shadow run scored six of the prospect looks filed for 2027 early, on classes 2011–2023. Its results were read first. No 2024–2026 result is read here.

**What looks wrong.** For the recruiting rating and for RB + TE early declare it takes each position's held-out odds, then fits a slope **and a new level** on top of them, and compares that with the odds as they were. Held-out odds run a little low for a
class with many hits and high for one with few, so refitting the level on the other classes pushes the wrong way. That can make any idea look worse. It also isn't the filed form (jan_ideas_lab/PLAN.md: one shared coefficient inside a pooled fit).

1. **Control:** the same two steps with no idea in them, only the new level. Whatever this loses isn't the idea's fault.
2. **The filed form, once each:** every position's own inputs, penalty and level, plus one shared coefficient, fit together. With the shared coefficient at zero it must give the separate models' odds to 0.0001.
   Recruiting: grade percentile and the unrated flag, all four positions. Early declare: RB + TE.
Same measure as the run (log loss on the Years 1–3 marks, each class held out, 90% range over classes, walk-forward 2016–2023). **The verdict changes only if** the filed form is better than the separate models with its range below 0 and in 8 of 13 classes.
Not a new look: these two were spent by the shadow run. This repairs how they were scored.
