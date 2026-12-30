# J77. The page's own Finder: our reading of the lineup added to its score, and its other goals (filed Dec 29 2026 with its code, before any real result of it was scored)

Owner, Dec 29: "really improving the trade idea and partner finder. I want to make sure that the trade that they are recommending are good trade and that if you're a rebuilder, it truly helps your team in the long run."

**Why.** J74 put a new list of ours beside today's Finder, and today's held up: its score knows things ours doesn't (age, the need gate, the card). Our reading of the lineup ordered a contender's trades better than the card's total. So the open question is whether the two together beat today's alone.

**This is a second look at J74's leagues and summers.** J74's result was known when this was written. So the bar is higher (97.5% low end, not 95%), one weight is filed and nothing is picked, and a pass still means "worth trying on 2026 and 2027", not "proven".

Part A is that question. Part B asks about the goals J74 didn't run.

## Part A. What is added
In `partnerIdeas`, right after the page's own Hit and Hold bonuses, each trade's score gets **2 points for every 1% it adds to my lineup by our reading**. Contender: the lineup in this season's market values (the page's own "This season" number). Rebuilder: the lineup in the points a dynasty price at that position has led to in seasons two and three, fitted without any summer within two years. That is price alone, read through a lineup: a pass says the Finder makes too little of what a price says about a lineup, not that we know more than the price does. Everything after that is the page's own: warnings first, the card on each partner's 150 best, yes from me and coin flip or better from the partner, each man at most twice, 12 shown (`finder_add.mjs` runs index.html itself with that one line changed; run `s0` first, in all 108 leagues: with nothing added it must give today's list trade for trade, or it stops, and a real score stops on a league without it).
**Why 2** (N275): among a partner's 150 best trades the page's score spreads about 1 to 1.4 points for a contender and 1.8 to 2.8 for a rebuilder for each 1% of our reading. So 2 gives a rebuilder's two readings an equal say, and a contender's lineup somewhat more than that. Taken from the spreads alone, no result.

## Part A's rule (each horizon by itself, the three 12-team types; `mix.py score`)
Graded as in J74: my team's gain in league points in % of what it scored without the trade (contender this season, rebuilder seasons two and three), summers 2015-2023, against as many from the top of today's list.
1. Low end above 0, one-sided 97.5% over the nine summers.
2. Better in 7 of 9 summers.
3. Not under 0 over 2021-2023.
4. Not under 0 in any league type, the 24-team one included.
5. The partner no worse off than under today's list, or not under 0.
6. Rebuilders: what the list gains at the market two summers later is at least two thirds of what today's gains, and not under 0. (Judgement: a rebuilder can also sell, so points may not be bought with the 18% J74 found.)

**Pass:** goes on the January list as a change to the Finder. It goes live only if it is also no worse than today's list on the summer of 2024, which nobody has looked at (gradable once 2026 is final), and with the owner's yes. **Fail:** today's Finder stays as it is and I stop working on its order until 2026 can be scored. No other weight is tried on these summers.

## Part B. The Finder's goals
The Finder opens on "Closest Value Swaps" for everyone. J74 ran "Rebuild" for rebuilding teams and "Win-Now Production" for contenders, so the list most people see first has never been graded. Same leagues, same four teams each, the page as it is, only the goal set (`finder_add.mjs`, runs `closest` and `hit`).
1. **Does the goal that fits the team beat Closest?** Rebuild for rebuilders in seasons two and three, Win now for contenders this season.
2. **Does "Chance at a Hit" beat Closest,** when it reads our 2.0 odds (the owner asked for the 2.0 models)? The odds: a rookie's from Prospects 2.0 on draft day, a second- or third-year man's from Rookies 2.0 at the end of his rookie season, at the pages' own marks (QB 20, RB 14, WR 14, TE 12), each from fits that never saw his class; classes through 2023 (`mix.py odds`). Everyone else has none, as on the page. J73 found these odds add nothing to a price once age and last season are read, so I expect little.
"Upgrade Young-Core Hit Odds" isn't run: it needs the page's own list of young players for each past summer.

The odds are the models' own, before the page's holds, and a man who already had a hit season keeps his end-of-rookie-year odds (the page gives him 100%). So this grades the goal on plain 2.0 odds, close to but not the same as the page's goal today.

**Rule, each of the four by itself (the three 12-team types, average gain a trade as in J74, `mix.py score`):** (1) low end above 0 over nine summers, one-sided 97.5% for question 1 (it changes what the page opens on, and today's lists have been seen on real results), 95% for question 2 (it changes words); (2) better in 7 of 9; (3) not under 0 over 2021-2023; (4) not under 0 in any 12-team type; (5) the partner no worse off than under Closest, or not under 0; (6) rebuilders: the market two summers later gains at least two thirds of what Closest's list gains, and not under 0. 24 teams are printed beside it.
**Worse:** the high end under 0 (the same 97.5% or 95%) and down in 7 of 9.
**Question 1.** Pass: on the January list, for the owner's yes: the Finder opens on the goal that fits the team, and the other goals stay one click away. Fail: Closest stays the first goal. Worse: the owner is told in plain words that this goal did worse than Closest for that kind of team, and the page says it under the goal.
**Question 2.** Pass, fail or worse, the page says so under that goal. No goal is taken away without the owner.

**One look.** The real run is one command (`score ... r2,closest,hit`), and it stops if its answer is already there.

## Where I'd look hardest for my own error
1. A second look at the same nine summers, with an idea that came from the first one.
2. The rebuilder's reading learns from other summers of the same nine (none within two years).
3. The shuffled run isn't a null for price: a price at a position still leads to what it led to. So its figure isn't zero, and it isn't a bar either (Fable's second check, below).
4. Made-up leagues, players only, no picks; the partner says yes when the card says so, not when a person does.
5. Part B's teams are ones the page itself calls Rebuild and Contender. A team in between isn't in it.
6. The table that joins our readings to the page's trades (partner and the men on each side): a trade without a reading stops the run.

7. Six comparisons are filed here (two in part A, four in part B). On noise alone, about one time in seven at least one of them would pass, so a lone pass is weak.

## Fable's check before the real run (Dec 29): fix first
The guard was checked for only one of the two run names and had been run in one league of 108; part B had no point about the partner and no word for a goal that does worse; question 1's bar is now part A's. All taken above, with the tests Fable found missing (check_mix.py; a whole made-up league, fakelab.py). No real result had been read.

## Trial runs before filing
All on shuffled results (this season's dealt among men of one position and nearly one redraft price, later ones by dynasty price).
- Our reading added to the page's score **without** the page's card filter, weights .5 to 8: my team gained, and the partner lost about 1% (fails point 5). That's why the page's own filter is kept here.
- One league with nothing added: today's list, trade for trade. A run at weight 4 was stopped after a few leagues, ungraded, when the spreads above were read.
- Part A as filed (weight 2, the page's own card filter kept), once. Contenders: +0.20 [−0.01, +0.40] over today's list, 7 of 9, the partner −0.42 against −0.23 under today's: fails points 1 and 5. Rebuilders: +0.29 [+0.16, +0.42], 9 of 9, the partner +0.26, the market two summers later +6.1%: passes. (Error 3 above: that is what price alone gives through a lineup.)
- Part B as filed, once: Win-Now over Closest +0.05 [−0.08, +0.19], 6 of 9; Rebuild over Closest −0.09 [−0.23, +0.06], 3 of 9 (its age read is wiped out by the shuffle, as in J74); Chance at a Hit over Closest −0.14, 2 of 9 for contenders and +0.16 [−0.08, +0.41], 5 of 9 for rebuilders. All four fail, as they should. The three goals share 2 to 10 of 12 trades (one league), so none is a copy of another.

**After Fable's points (Dec 29, code d90d0b67), before the real run:**
- The guard run (`s0`) is done in all 108 leagues: with nothing added, the page's own list comes out exactly, so what changes a list is what was added.
- Shuffled results again, once: Part A contenders +0.20 [−0.01, +0.40] at 97.5%, 7 of 9 summers, and the partner loses 0.2 more than today: fails on its low end and on the partner. Rebuilders +0.29 [+0.16, +0.42], 9 of 9: passes. How a real figure is read beside it: the next part.
- Part B: Win-Now, Rebuild and Chance at a Hit over Closest all fail, as before.

## Fable's second check (Dec 29): the code closes every point; one sentence of the plan had to change before the run
I had written that a real pass "has to be read against" the shuffled +0.29. That is wrong, and this stands instead, in the checker's words:

> The shuffled +0.29 is not a bar, and nothing is subtracted from the real figure. The shuffle takes away what today's Finder itself reads (age, last season): today's list gains +0.13 for a rebuilder on shuffled results and +0.54 on real ones (J74). So +0.29 is a lead over a Finder without its own reading, and a real lead can be smaller and still be a gain. The six points on the real results decide, alone. The shuffled run shows two things only: the rule can be passed, and a price at a position is enough to pass it. A pass is reported as "the Finder makes too little of a price at a position", never as "our reading knows more than the price". The report prints the real and the shuffled lead side by side, each with today's list's own gain.

Taken with it: the real run writes its files before it checks today's averages against J74's (a mismatch there would have left results on screen and no lock); the page itself is among the files that must be committed; five breaks its checker got past check_mix.py are caught now. Plain about the seasons: the classes of 2024 and 2025 are in the season files of 2024 and 2025, so they can move the replacement level; no man of theirs is priced, traded or graded. No real result had been read.

## Result (Dec 29 2026, once, code 3715181f; out/mix.txt)
108 leagues, summers 2015-2023, 216 contending and 216 rebuilding teams, results through 2025. A gain is in % of what my team scored without the trade, 12 trades a team.

| Part A | Today's list | With our reading | Lead (97.5% each way) | Summers | Partner, today → new | Verdict |
|---|---|---|---|---|---|---|
| Contenders, this season | +0.84 | +1.06 | +0.22 [+0.02, +0.41] | 7 of 9 | −0.20 → −0.37 | **fails** on 5, the partner |
| the same, shuffled | +1.02 | +1.22 | +0.20 [−0.01, +0.40] | 7 of 9 | −0.23 → −0.42 | fails |
| Rebuilders, seasons two and three | +0.54 | +0.54 | −0.00 [−0.19, +0.19] | 5 of 9 | +0.25 → +0.14 | **fails** on 1 to 4 |
| the same, shuffled | +0.13 | +0.42 | +0.29 [+0.16, +0.42] | 9 of 9 | +0.50 → +0.26 | passes |

Contenders: what our reading adds comes out of the partner, so he'd have less reason to say yes. Rebuilders: nothing shown to add on top of what the Finder reads (−0.00 [−0.19, +0.19]). The shuffled lead is there because the shuffle takes away what the Finder reads (age, last season); on real results nothing was left to see. **Today's Finder stays, and its order isn't worked on again until 2026 can be scored.**

| Part B | This goal | Closest Value Swaps | Lead | Summers | Partner, Closest → this | Verdict |
|---|---|---|---|---|---|---|
| Win now, contenders | +0.84 | +0.85 | −0.01 [−0.10, +0.09] | 5 of 9 | −0.20 → −0.20 | **fails** |
| Rebuild, rebuilders | +0.54 | +0.48 | +0.05 [−0.12, +0.23] | 5 of 9 | +0.22 → +0.25 | **fails** |
| Chance at a Hit (2.0 odds), contenders | +0.82 | +0.85 | −0.03 [−0.15, +0.08] | 4 of 9 | −0.20 → −0.40 | **fails** |
| Chance at a Hit (2.0 odds), rebuilders | +0.94 | +0.48 | +0.45 [+0.23, +0.68] | 8 of 9 | +0.22 → −0.06 | **fails** on 5, the partner |

Ranges: 97.5% each way for the first two rows (question 1's bar), 95% for the Hit rows (question 2's); at 97.5% the last row reads [+0.17, +0.73].

- Question 1: Closest Value Swaps stays the goal the Finder opens on. The goal that fits the team does as well, no better.
- Question 2: no pass. For a rebuilder Chance at a Hit on the 2.0 odds has the largest gain of any rebuilder's list here, twice Closest's, +27.8% at the market two summers later against +13.5% (2015-2021). It misses the rule filed for it on one point: the partner ends 0.06% down where Closest leaves him 0.22% up, a swing of −0.28 against my +0.45 (his figures have no range). 2022 and 2023 were even (−0.04, +0.02). On shuffled results its lead was +0.16 and failed on more points. The rule stands: it isn't a pass. It is the first thing to look at when the summer of 2024 can be graded, with the same rule, and the owner hears both sides of it.
- I had expected little from the odds (J73 found they add nothing to a price once age and last season are read). In a list of trades they did more than that. Why isn't tested.
