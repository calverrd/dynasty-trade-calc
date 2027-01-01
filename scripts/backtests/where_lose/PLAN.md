# Where the weekly number loses to the experts (a reading, no verdict)

The owner, Dec 31 2026: be the best projectionist, "No overfitting", "No make up numbers". Overall our live weekly number (Sleeper, our own model, team context and the experts' consensus in one) already lands closer than the consensus on its own in all four seasons (proj_dec28/out/cons.txt). This asks where it doesn't.

Filed with its code before the split is looked at. **Nothing is changed from it.** The seasons 2022-2025 have had far more looks than their yearly cap, so a form picked from this table can't be tested on them. A kind of player or week where we lose becomes a question for games nobody has read (2026 Weeks 16-18, then 2027), filed first.

**Rows.** 2022-2025, each season by a fit on the seasons before it (proj_dec28/cons.py `season`, column S4 = the live form), player-games with a consensus rank and a snap: 17,924. Experts = the consensus rank turned into points by position (stack_lab's curve, on the seasons before). 2026 isn't read.

**Measures, for each kind:** squared error, ours less the experts' (below 0: we are closer), with a 95% range (the wider of player and week clusters); in how many of four seasons we are closer; and start / sit pairs put right by each (same position, same week, `ss`). Also our average lean (our number less what came).

**The kinds,** all fixed here (31 of them, so one or two will look bad by luck alone): position; the experts' place (top 6 / 12 / 24 / 36 / after); weeks 2-4, 5-9, 10-13, 14-17; listed Questionable; missed his team's last game; under 60% or over 140% of his usual snaps in his last game; rookies; second year; his team's quarterback changed; 15% or more of his position's work newly out (team context's `mt_d_pos`); favored by 6 or more, an underdog by 6 or more; game total 48 or more, 41 or less; 10 or more days of rest (Thursday games have no ranks); last week's points double his average or more, or under half;
where the experts disagree among themselves most (top fifth of `ecr_sd` at his position); and where we are 2 or more points over the experts, 2 or more under.

A kind is called a place where we lose only if the experts are closer with the whole 95% range on their side and in at least 3 of 4 seasons. With 31 kinds about one would do that by luck.

Run: see `lab.py`'s head.

## Result (Dec 31 2026, one run; `out/run.txt`): nowhere

On the 17,924 ranked player-games our number is closer than the experts' by 1.40 in squared error [95% 1.19, 1.62], 4 of 4 seasons, and puts 58.9% of close pairs in the right order against 57.2%. **In none of the 31 kinds are the experts closer;** in every one the whole range is on our side, in at least 3 of 4 seasons.
Where the two are 2 or more points apart (951 games) ours is the one to go by: when we are over them they come in 3.9 points low on average, when we are under them 2.7 high.
Three things it doesn't say. The form was chosen on these same seasons, so the lead is a little flattered. The experts give ranks, and turning a rank into points is our curve; the pairs don't depend on it, the squared errors do. Games without a rank (Thursdays, Weeks 1 and 18) aren't here. Pairs inside a kind need both men to be of that kind, so most of those counts are small; by pairs the experts are a little ahead in two kinds, inside luck (second-year men 68.0 against 67.1, 10 or more days of rest 66.3 against 65.9), and six kinds have 7 pairs or fewer. "In none" is by squared error (the checker).
No new form is filed from this: there is no weak spot to mend.
