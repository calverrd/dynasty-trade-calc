# Rookies 2.0 at WR and RB: v3's odds averaged into the draft-day number (Dec 29 2026)

**Read this first: the real results were seen before this plan was filed.** The trial was meant to deal the results out again inside each class. The helper processes never saw the word "trial" on the command line, so it scored the real ones (7:40 am). That printout is kept as it came, `first_run_by_mistake.txt`; its first line says TRIAL and is wrong. The question, the form and the rule below were already in lab.py when it ran (the file as it was: the same but for the shuffle and one check), and nothing in them was changed after. So this is one real look, scored by a rule written before it, but not filed before it (CLAUDE.md rule 10). It counts as one look in the register.

**The question.** Rookies 2.0 starts from his draft-day odds at six marks, and his games are added to that (Amendment 10 in rookies_v2/PLAN.md). `p2_average` (the same morning, branch `p2-average`) found that averaging those odds with prospects_v3's lowers the error of the prospect odds at both positions. Does the same average make the Rookies 2.0 odds better, on draft day and through the rookie year?

**What changes:** only the draft-day number at WR and RB. The page's odds and v3's are averaged in log-odds at the six marks, equal weights, then turned into the one number as now. Both are fit without the class being graded and without the class being scored. Everything after it is `ahead.py`'s own code. TE and QB: v3 gave nothing there (p2_refine, Dec 28), not run.

**The flag.** v3's file says eight Day 3 backs ran no forty when they did. Here a back ran if either file has his forty, as in p2_average/after_run.py.

**Window.** Drafted WR and RB, classes 2011-2022 (12, every class with a finished Year 4): 381 and 265 rookies. No 2024-2026 result is read.

**Not a confirmation.** v3 was picked on these classes (about 360 looks at WR, 90 at RB), on Years 1-3. Years 2-4 share two of those years. The gain here and the one in p2_average are the same gain seen twice, not two findings.

**The rule, all four:**
1. WR and RB together, draft day to the season's end: error lower, its 95% range wholly below 0.
2. Neither position shown worse (90%) on draft day, over games 1-3, 4-15 or at the end.
3. Order by six-mark points, together, no lower on draft day and no lower at the season's end.
4. Lower error in at least 8 of 12 classes.

**Hand-set numbers:** equal weights (p2_average's; no other was tried), 8 of 12 (as Amendment 11), 95% (one look). The marks and spans are the tab's.
