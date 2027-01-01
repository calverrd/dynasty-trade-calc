# J148: what is a better lineup worth after a trade? (a reading)

Filed Jan 1 2027 with its code, before the run. Builder: Opus 5.6.

**The gap.** J147 read how far the lineup moves each team's playoff odds, and its plan said a trade is treated alike by the code. It isn't on the League tab: in the odds the lineup counts 8 / (G + 8) beside the points so far, while a trade adds the lineup's change in full (`tradeOddsImpact`, index.html). The redraft site counts a trade at 0.57 of its projected points (`STRENGTH.now`), the weight that was fit across teams, beside the points so far. Those are two different questions: points already scored say something about the lineup a team has had, and nothing about the man it just got. Nobody has measured what a move brings.

**The reading**, on J143's 960 finished public leagues, 2021-2025. For each team after Weeks 6, 8, 10 and 12: its best lineup by rest-of-season points (past stats and the page's injury rule, in the league's scoring), once with the men it held two weeks earlier and once with the men it holds now, both at today's numbers. The difference is the move. Points a week over the rest of the regular season, above the league's own average, are fit on the points so far, the old lineup and the move (weights: weeks left). **The weight on the move is what a projected point brings.** Once for every move, once for men who went from one team to another.

**What it decides** when J143's formula is built: a range that holds 1 and not 0.57, a trade counts in full; one that holds 0.57 and not 1, as the redraft site has it; both or neither, the middle of the range is written down as not settled and the page keeps the redraft site's. Range: 1,000 draws of leagues.

**Trial first:** seasons made up with a point worth 1 and worth 0.57 must be told apart.

**Hand-set numbers (N336).** Two weeks between the lineups; 1,000 draws; bands of 0.5, 3 and 8 points.

**Where I'd look hardest for my own error.** (1) Managers pick up men whose numbers just went up, and those fall back: that is part of what a move brings, and it lowers the weight. (2) A team that trades for now may also set its lineup with more care; one that sells may stop. (3) Sleeper's week list is as of the next Tuesday or later. (4) Kickers and defenses aren't in the lineup. (5) The League tab takes the lineup from market prices live; this is on points. (6) Spent rows, a new question.

**The trial** (4:02 am; noise of 25 points a team-week and 8 a team for the rest of the season):
- trial, move, a point worth 1.0: range on average [0.98, 1.01]; called right 10 of 10
- trial, move, a point worth 0.57: range on average [0.56, 0.59]; called right 8 of 10
- trial, trade, a point worth 1.0: range on average [0.94, 1.05]; called right 9 of 10
- trial, trade, a point worth 0.57: range on average [0.51, 0.63]; called right 10 of 10
