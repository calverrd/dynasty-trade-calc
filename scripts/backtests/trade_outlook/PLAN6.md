# J78. Which partner? (filed Dec 29 2026 with its code, before any real result of it was scored)

Owner, Dec 29: "really improving the trade idea and partner finder."

**Why.** League's partner matcher and the Finder's "best partners" order the other teams by a fit score (`computeFit`: how well my strong and weak positions meet theirs, by the page's values). It was set by hand and has never been graded. A good order puts the teams whose trades would help me most at the top.

**A second look at J74's leagues and summers,** like J77: J74's result was known. It is the first look at this question.

## What is graded
J74's leagues, teams and trades: 108 made-up leagues, summers 2015-2023, four teams each (two contenders, two rebuilders), players only. For each other team in the league: the five trades with it that the Finder's own score likes best, among those its need gate lets through (N276). What the partner was worth to me = the average of what those five did to my team's league points, in % of what it scored without them (contender: this season; rebuilder: seasons two and three). A team counts when eight partners or more have five such trades.

**The reads,** each a number per partner known that summer:
- **fit**: `computeFit` as it stands in index.html, run by `partner.mjs`.
- **idea**: the Finder's own score, averaged over the five.
- **ours**: what the five add to my lineup by our reading (J77's: this season's market for a contender; what a dynasty price has led to in seasons two and three for a rebuilder, no summer within two years of the one read in its fit).

**The measure:** within a team, the rank correlation between the read and what the partner's trades did, averaged by summer. Beside it, no rule: the partner's own gain, and what the top third of partners by the read did over all of them.

## The rule (each horizon by itself, the three 12-team types)
A read **passes** when: (1) the low end of the rank correlation is above 0 (one-sided 95% over nine summers); (2) it is above 0 in 7 of 9 summers; (3) not under 0 over 2021-2023; (4) not under 0 in any 12-team type. 24 teams are printed beside it (13-man teams: a rough answer).
For the idea score or ours to be **better than the fit score**: it passes, and its lead over the fit score has a low end above 0 and is up in 7 of 9.

**What follows.** The fit score passes: it stays, and the page says it was tested. It fails: the page says it wasn't shown to pick the right partner for that kind of team. Ours passes and beats the fit score: on the January list for the owner's yes, for that kind of team, as the order of the partners (the fit score's reasons, "you need RB, they have RB", stay). Nothing is tuned on these summers.

## Where I'd look hardest for my own error
1. "Ours" reads the same lineup the result is scored through, so it has a head start the fit score doesn't. That is the point of it, but it isn't a fair fight between two equal ideas.
2. The five trades are the Finder's favourites, so this grades "which partner, given the Finder's ideas", not every trade a person could make with that team.
3. The partner says yes to all five. The trades that help me most tend to help the partner least (shuffled: −0.10 and −0.08), so an order by my gain alone favours partners who'd refuse. The partner's own gain is printed for that.
4. The shuffled run isn't a null for "ours": a price at a position still leads to what it led to.
5. Average of nine summers' averages; the four teams of a league share partners.

## Trial run before filing
Shuffled results (this season's dealt among men of one position and nearly one redraft price, later ones by dynasty price), once: contenders: fit +0.046 [−0.011, +0.104], 7 of 9; idea +0.008; ours +0.254, 9 of 9. Rebuilders: fit +0.058 [+0.014, +0.103], 7 of 9; idea −0.068; ours +0.099, 8 of 9, its lead over fit +0.040, not clear. The code's own check: check_partner.py.
