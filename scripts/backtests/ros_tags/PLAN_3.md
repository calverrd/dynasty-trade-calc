# J29. An Out tag left over from the last game: full number or half? (filed Dec 30 2026, before Weeks 17 and 18)

**Today** a player whose Out or Doubtful tag is left from his last game shows two numbers on a Tuesday. Projections, Matchups and Title odds give him his full number while Sleeper has him back for this game (N197). The Cheat Sheet gives him half (N196). It matters for about a day: by
Wednesday morning nearly every such tag has changed.

**The question:** which one is nearer to what they go on to score? One rule for both places.

**The count:** `leftover_count.py --jan`, once, after Week 18. The first projection run of a week, when it was a Tuesday (Weeks 14 to 18). Men tagged Out or Doubtful that morning, whose team plays that week, at 3 or more points from Sleeper. What they scored, 0 if they sat, as a share of
Sleeper's number, points added up over men.

**The rule (N286):**
- 75% or more, on all five weeks and on Weeks 17 and 18 alone: **full** in both places. 75% is halfway between the two choices.
- Under 75% on both: **half** in both places.
- The two don't agree, fewer than 30 men, or fewer than 10 of them from Weeks 17 and 18: **both stay as they are.** (The 10 was added Dec 30 after Fable's read, before Week 17 was played out: as filed, one man could have been "the unseen weeks agree".)

**What's been seen:** Weeks 14 and 15 (27 men, 19 played, 56%), which chose the half. **And Week 16, by my mistake:** checking on Dec 30 that the old count still ran, I printed Weeks 14 to 16 together (45 men, 27 played, 47%). The first draft of this rule called Week 16 unseen; the 75%, the 3 points and
the 30 men were already set and didn't move. So only Weeks 17 and 18 are fresh: perhaps 30 men. Expect "half". **"Full" is all but out of reach** (Fable, Dec 30): if the 45 are all 3-point men, with 47% behind them, 30 fresh men would have to score about 117% of Sleeper's number. So in practice this says half, or leaves things as they are. The gap between the choices is big and the men are few: a true 65% would read as 75% or more now and then.

**Not a look at the projection:** no weight is fit and no player's Wednesday number moves. It isn't counted against the year's eight.

**Where I'd look hardest for my own error:** (1) Sleeper's own number on a Tuesday may already be cut for some of them; then "full" is half already. (2) Men with no stats all season are left out (the script counts them). (3) If the whole answer is one star who sat or played, points added up will follow him; the men's
count is printed beside it.
