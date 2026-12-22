# QB prospect model: test plan
Written Dec 22 2026, about 12:50 am Chicago, before any QB candidate was scored here. Read first: the repo's QB notes (15 college inputs tried Dec 14, none passed) and a public model's statement that nothing beat draft position for QBs.
So the honest expectation is little or no gain.

**Target.** His best single season of Years 1-3, 8+ games, 6-point passing touchdowns (the owner's Dec 18 rule for QBs; not B2S). Marks 10 to 26 by 2, tier mark 20+.
**Players.** 150 drafted QBs, classes 2011-2023 (30 at 20+), each class held out. Classes 2005-2010 (75 QBs, 2 at 20+, 10 at 16+) are the one sealed look, scored on all marks because 20+ is too thin there.
**To beat.** Draft slot alone; the current model (log pick + rushing share, C 0.3). January's plan for QB is the current model: the owner kept its target, and its one filed QB input, sack rate, was already inside the noise. The outside guides have no QB model.
**Form.** The receiver form with C 0.5 and weights averaged with the marks one step either side; draft score = log pick, or the three-way average RB and TE use; plus rushing share.
**Candidates, one at a time, each with its sign:** pass = average of best adjusted yards per attempt, final completion rate and final touchdown rate (+); aya_best (+); int_final (-); log_starts (+); age (-); seasons (-); ed3 (+); log_hs (+); wt (+).
**Keep one only if** it has its sign, lowers the error at 20+ and on all marks, and helps in most classes. Then one sealed look at the final form. If it's worse than the current model there on all marks, the current model stays the recommendation.

## Amendment (Dec 22, about 1:10 am Chicago): the form fixed before the sealed look
Three rounds on 2011-2023 only, about 70 looks, all printed (round1_qb.py to round3_qb.py). Two things differ from the plan. Log pick was the better draft score for QBs. And one input that wasn't on the candidate list by itself,
the completion rate inside `pass`, did the work: his final college completion rate minus that season's FBS average (rates rose from 58% in 2004 to 63% in 2025). College starts lowered the error at 20+ but not on all marks, so by the rule it stays out.
Recruiting rank had the wrong sign and stays out.
**Fixed now:** log pick + rushing share + completion rate over average; C 0.5; weights averaged with the marks one step either side. Next, one look at 2005-2010 against draft slot and the current model, on all marks.

## Amendment 2 (Dec 22, 12:20 am Chicago): the results
Clock times above were guesses. By the files' own times, this plan and its amendment were written before 11:45 pm on Dec 21, and the sealed look ran at 11:45 pm.
- **The form with completion rate failed the sealed look** (75 QBs, 2005-2010): all marks .3017, against .2577 for draft slot and .2743 for the current model, worse in 5 of 6 classes. It had looked like the best result of the night on 2011-2023 (8% lower error at 20+, AUC .905).
  By this plan's rule **the current model stays the QB recommendation**.
- Then one more round on all 19 classes (round4_qb.py). Completion rate came out and college starts went in: log pick + rushing share + log of games with 15+ passes, C 0.5, one step of averaging. On 2011-2023 it is 2.0% better than the current model at 20+ and 0.5% on all marks, with both ranges
  including zero. It was picked after every class had been seen, so it has no clean test before January.
- January decides it: january_exam_pos.py, same rule and same locked file as RB and TE.


## Amendment 3 (Dec 22, 5:32 am Chicago): after the review
QB is withdrawn as a candidate to replace the live model: if v3 were exactly right its expected exam lead would be .003 against noise of .010. It stays on the Beta tab and is graded for the record (EXAM_AMENDMENT.md).