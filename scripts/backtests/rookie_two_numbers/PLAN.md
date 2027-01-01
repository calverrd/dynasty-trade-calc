# J140: Rookies 2.0 averaged with the plainest model there is. Designed Jan 1 2027, NOT run on real results

**Why it came up.** `scoreboard/two.txt`, a reading of the same night: one logistic fit a mark on two things anybody can look up, a rookie's draft slot and his points a game, puts 88.1 of 100 pairs of the classes of 2011 to 2022 in the right order; Rookies 2.0 puts 88.5 (+0.35 [95% -0.39, +1.08], 7 of 12 classes), and the error of its odds is 1.5% lower (not shown either). Two models that close, one of them very plain, are often best averaged.

**The form.** At the end of the rookie year, half Rookies 2.0's log-odds and half the two-number model's, mark by mark. Half isn't fitted.
**What would have passed.** The squared error over the six marks lower than both, no position more than 2% worse than 2.0, and more pairs in the right order than both.

**Why it isn't run** (`out/trial.txt`; results dealt 400 times from each side, on the real men and their real odds). The two agree almost wholly (r = 0.97 at the third mark). If the average really were the truth it would lower the error by 1.3% and put 0.15 more pairs of 100 in order, and the rule would find it 36 times in 100. That is too little to gain and too rarely found: a pass and a fail would both say next to nothing. Not to be tried in another form on these classes.

**Hand-set:** half; odds kept in 0.2% to 99.8% before averaging; 2%. Lab only.

**Where I'd look hardest for my own error.** The trial deals results from fixed odds and refits nothing, so the real chance to find it would be lower still.
