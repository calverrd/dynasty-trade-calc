# J77. The page's own Finder: our reading of the lineup added to its score, and its other goals (filed Dec 29 2026 with its code, before any real result of it was scored)

Owner, Dec 29: "really improving the trade idea and partner finder. I want to make sure that the trade that they are recommending are good trade and that if you're a rebuilder, it truly helps your team in the long run."

**Why.** J74 put a new list of ours beside today's Finder, and today's held up: its score knows things ours doesn't (age, the need gate, the card). Our reading of the lineup ordered a contender's trades better than the card's total. So the open question is whether the two together beat today's alone.

**This is a second look at J74's leagues and summers.** J74's result was known when this was written. So the bar is higher (97.5% low end, not 95%), one weight is filed and nothing is picked, and a pass still means "worth trying on 2026 and 2027", not "proven".

Part A is that question. Part B asks about the goals J74 didn't run.

## Part A. What is added
In `partnerIdeas`, right after the page's own Hit and Hold bonuses, each trade's score gets **2 points for every 1% it adds to my lineup by our reading**. Contender: the lineup in this season's market values (the page's own "This season" number). Rebuilder: the lineup in the points a dynasty price at that position has led to in seasons two and three, fitted without any summer within two years. Everything after that is the page's own: warnings first, the card on each partner's 150 best, yes from me and coin flip or better from the partner, each man at most twice, 12 shown (`finder_add.mjs` runs index.html itself with that one line changed; with nothing added it must give today's list, or it stops).
**Why 2** (N275): among a partner's 150 best trades the page's score spreads about 1 to 1.4 points for a contender and 1.8 to 2.8 for a rebuilder for each 1% of our reading. So 2 gives a rebuilder's two readings an equal say, and a contender's lineup somewhat more than that. Taken from the spreads alone, no result.

## Part A's rule (each horizon by itself, the three 12-team types; `mix.py score`)
Graded as in J74: my team's gain in league points in % of what it scored without the trade (contender this season, rebuilder seasons two and three), summers 2015-2023, against as many from the top of today's list.
1. Low end above 0, one-sided 97.5% over the nine summers.
2. Better in 7 of 9 summers.
3. Not under 0 over 2021-2023.
4. Not under 0 in any league type, the 24-team one included.
5. The partner no worse off than under today's list, or not under 0.
6. Rebuilders: what the list gains at the market two summers later is at least two thirds of what today's gains, and not under 0. (Judgement: a rebuilder can also sell, so points may not be bought with the 18% J74 found.)

**Pass:** goes on the January list as a change to the Finder, for the owner's yes. **Fail:** today's Finder stays as it is and I stop working on its order until 2026 can be scored. No other weight is tried on these summers.

## Part B. The Finder's goals
The Finder opens on "Closest Value Swaps" for everyone. J74 ran "Rebuild" for rebuilding teams and "Win-Now Production" for contenders, so the list most people see first has never been graded. Same leagues, same four teams each, the page as it is, only the goal set (`finder_add.mjs`, runs `closest` and `hit`).
1. **Does the goal that fits the team beat Closest?** Rebuild for rebuilders in seasons two and three, Win now for contenders this season.
2. **Does "Chance at a Hit" beat Closest,** when it reads our 2.0 odds (the owner asked for the 2.0 models)? The odds: a rookie's from Prospects 2.0 on draft day, a second- or third-year man's from Rookies 2.0 at the end of his rookie season, at the pages' own marks (QB 20, RB 14, WR 14, TE 12), each from fits that never saw his class; classes through 2023 (`mix.py odds`). Everyone else has none, as on the page. J73 found these odds add nothing to a price once age and last season are read, so I expect little.
"Upgrade Young-Core Hit Odds" isn't run: it needs the page's own list of young players for each past summer.

**Rule, each of the four by itself (the three 12-team types, average gain a trade as in J74, `mix.py score ... closest,hit`):** (1) one-sided 95% low end above 0 over nine summers; (2) better in 7 of 9; (3) not under 0 over 2021-2023; (4) not under 0 in any 12-team type. 24 teams are printed beside it. First look at these two goals, so 95% as in J74; the lists they're held against have been seen.
**Pass for 1:** on the January list, for the owner's yes: the Finder opens on the goal that fits the team, and the other goals stay one click away. **Fail:** Closest stays the first goal. **2:** pass or fail, the page says so under that goal; no goal is taken away without the owner.

## Where I'd look hardest for my own error
1. A second look at the same nine summers, with an idea that came from the first one.
2. The rebuilder's reading learns from other summers of the same nine (none within two years).
3. The shuffled run isn't a null for price: a price at a position still leads to what it led to. So its figure is what price alone gives through a lineup, not zero.
4. Made-up leagues, players only, no picks; the partner says yes when the card says so, not when a person does.
5. Part B's teams are ones the page itself calls Rebuild and Contender. A team in between isn't in it.
6. The table that joins our readings to the page's trades (partner and the men on each side): a trade without a reading stops the run.

## Trial runs before filing
All on shuffled results (this season's dealt among men of one position and nearly one redraft price, later ones by dynasty price).
- Our reading added to the page's score **without** the page's card filter, weights .5 to 8: my team gained, and the partner lost about 1% (fails point 5). That's why the page's own filter is kept here.
- One league with nothing added: today's list, trade for trade. A run at weight 4 was stopped after a few leagues, ungraded, when the spreads above were read.
- Part A as filed (weight 2, the page's own card filter kept), once. Contenders: +0.20 [−0.01, +0.40] over today's list, 7 of 9, the partner −0.42 against −0.23 under today's: fails points 1 and 5. Rebuilders: +0.29 [+0.16, +0.42], 9 of 9, the partner +0.26, the market two summers later +6.1%: passes. (Error 3 above: that is what price alone gives through a lineup.)
- Part B as filed, once: Win-Now over Closest +0.05 [−0.08, +0.19], 6 of 9; Rebuild over Closest −0.09 [−0.23, +0.06], 3 of 9 (its age read is wiped out by the shuffle, as in J74); Chance at a Hit over Closest −0.14, 2 of 9 for contenders and +0.16 [−0.08, +0.41], 5 of 9 for rebuilders. All four fail, as they should. The three goals share 2 to 10 of 12 trades (one league), so none is a copy of another.
