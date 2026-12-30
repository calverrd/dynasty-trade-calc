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
A read **passes** when: (1) the low end of the rank correlation is above 0 (one-sided over nine summers: 95% for the fit score and the ideas, a first look at both; 97.5% for ours, which J74's result suggested); (2) it is above 0 in 7 of 9 summers; (3) not under 0 over 2021-2023; (4) not under 0 in any 12-team type. 24 teams are printed beside it (13-man teams: a rough answer). **Ours** also has to (5) not point at partners who lose: its order against the partner's own gain not under 0, or not under the fit score's.
For the idea score or ours to be **better than the fit score**: it passes, and its lead over the fit score has a low end above 0 (the same 95% or 97.5%) and is up in 7 of 9.

**What follows.** The five trades are the score's favourites before the page's warnings and its card, so not the ideas a reader would see; every sentence on the page says "the Finder's highest-scored trades with that team", not "the ideas shown". The fit score passes: it stays, and the page says what was tested, with its size (a correlation of 0.05 is a small lean, and is called that). It fails: the page says it wasn't shown to pick the right partner for that kind of team. Ours passes and beats the fit score: on the January list for the owner's yes, for that kind of team, as the order of the partners (the fit score's reasons, "you need RB, they have RB", stay). Before anything goes live it also has to hold on the summer of 2024 (gradable once 2026 is final). Nothing is tuned on these summers. The real run is once: `mix.py adds` on real results first, then `partner.py`, which stops if its answer is there.

## Where I'd look hardest for my own error
1. "Ours" reads the same lineup the result is scored through, so it has a head start the fit score doesn't. That is the point of it, but it isn't a fair fight between two equal ideas.
2. The five trades are the Finder's favourites, so this grades "which partner, given the Finder's ideas", not every trade a person could make with that team.
3. The partner says yes to all five. The trades that help me most tend to help the partner least (shuffled: −0.10 and −0.08), so an order by my gain alone favours partners who'd refuse. The partner's own gain is printed for that.
4. The shuffled run isn't a null for "ours": a price at a position still leads to what it led to.
5. Average of nine summers' averages; the four teams of a league share partners.
6. The roster rule after an uneven trade (cheapest man cut, dearest free man added) is made up, and ours reads lineups through the same rule, which helps it on uneven trades.
7. That ours passes is close to J74's result said again (our reading went with real gains, +0.15 and +0.29 a trade). What's new here: whether the fit score passes, and whether ours leads it. Six passes are possible; on noise alone at least one shows up about one time in six.

## Fable's check before the real run (Dec 29): fix first
Ours could pass by pointing at partners who lose (shuffled: −0.10 and −0.08 against the partner's own gain, the fit score's +0.06 and +0.04), and the plan spoke of ideas the page wouldn't show. Both fixed above; ours and its lead are held to 97.5%; the tests Fable found missing are in check_partner.py. No real result had been read.

## Trial run before filing
Shuffled results (this season's dealt among men of one position and nearly one redraft price, later ones by dynasty price), once: contenders: fit +0.046 [−0.011, +0.104], 7 of 9; idea +0.008; ours +0.254, 9 of 9. Rebuilders: fit +0.058 [+0.014, +0.103], 7 of 9; idea −0.068; ours +0.099, 8 of 9, its lead over fit +0.040, not clear. The code's own check: check_partner.py.

After Fable's points (Dec 29, code d90d0b67), the same trial once more: the order figures don't move (fit +0.046 and +0.058, ours +0.254 and +0.099), and ours now fails for both kinds of team on "not at the partner's cost". The fit score passes for rebuilders and fails for contenders.

**Fable's second check (Dec 29):** nothing to fix here. A note it asked for: the fit score passes for rebuilders on shuffled results too, so the shuffle is no null for it either (a price at a position still leads to what it led to). Nothing is subtracted from a real figure; the rule on the real results decides alone, and the report prints both.

## Result (Dec 29 2026, once, code 3715181f; out/partner.txt)
432 teams were read, summers 2015-2023: 324 in the 81 12-team leagues (11 partners each) and 108 in the 27 24-team ones. The averages are the 12-team leagues' alone; B is printed beside them. The figure is the rank correlation between the read and what a partner's five trades did for my team.

| Read | Contenders, this season | Shuffled | Rebuilders, seasons two and three | Shuffled |
|---|---|---|---|---|
| The page's fit score | +0.016 [−0.030, +0.062], 5 of 9: **fails** | +0.046, 7 of 9 | +0.078 [+0.014, +0.142], 6 of 9: **fails** on 7 of 9 | +0.058, 7 of 9 |
| The Finder's own score | +0.032 [−0.008, +0.072], 5 of 9: **fails** | +0.008, 2 of 9 | +0.031 [−0.020, +0.082], 6 of 9: **fails** | −0.068, 1 of 9 |
| Our lineup reading | +0.237 [+0.175, +0.298], 9 of 9: **fails** on the partner's cost (−0.106) | +0.254, 9 of 9 | +0.053 [−0.022, +0.129], 7 of 9: **fails** | +0.099, 8 of 9 |

Nothing passes, so nothing replaces the fit score, and it wasn't shown to pick the right partner for either kind of team. For rebuilders it leans the right way (its top third of partners did 0.19 points of % better than all of them) without getting to 7 of 9 summers. Ours finds the partners a contender gains most from, and they lean towards losing (rank correlation −0.11). **What follows, as filed:** the page says the fit score wasn't shown to pick the right partner; its reasons ("you need RB, they have RB") stay.
