# Rookies 2.0: a better order for what comes next (filed Dec 28 2026 with its code, before any new order is scored)

Owner, Dec 28, on grading over Years 2-4: "Yes. Test it to see what you find. Also, I want you to work on making our ordering better so it is as good as [guide A]'s or better." Builder: Opus 5.6. Checker: Fable 5.2. Lab only: a ranking can't change on the site before Week 18 ends.

## Why the order may have room
- The tab sorts by the odds of a hit over Years 1-3. That counts the rookie year, which is already over. Guide A's Year 2 model ranks on what comes next.
- Odds of clearing one mark say little about two players who are both far from it. Points say something about every pair, and all 777 rookies teach, not only the 116 hits.
- In rookies_v4 his order led ours at WR (.74 to .69) and trailed at RB (.50 to .55) on 50 players, inside luck.

## What it is graded on
**Pairs in the right order.** Take two rookies of one position and class. Is the one who did better from here ranked higher? Each pair counts by how many points a game apart they finished, so a star over a bust matters and two scrubs don't. A tie is half right.
"From here" = the best two of Years 2-4 averaged (QB: the best one), by the tab's own season rule. That is the Years 2-4 idea, from his 2026 guide. The class of 2023 has no finished fourth year, so it is graded on Years 2-3. **2026 is not read;** 2025 is read only for the classes of 2022 and 2023.

## The orders to choose from
| Name | Order |
|---|---|
| `today` | the tab's: odds at the hit mark |
| `proj` | the points the tab's six marks add up to |
| `line23` | a straight line on draft-day odds, points shown and draft slot, fit to Years 2-3 |
| `line24` | the same line fit to Years 2-4 (classes to 2022 can teach it) |
| `inputs` | `line24` plus rookies_v4's inputs for the position, one direction each, held small (half a point) |
| `blend` | `today` and `line24`, half each |

**The choice is made inside the training classes, one position at a time.** For each class graded, the other twelve pick the order that got the most pairs right among themselves. What is scored is that whole procedure. "Today" can be picked: then nothing changes.

## The four tests (k = 4, one a position; 98.75% ranges)
A position passes if all three hold: 1) at least 1 more pair in 100 right; 2) range above 0; 3) better in at least 7 of 13 classes.
**A pass changes only the order, never the odds, and nothing before Week 18 ends.** It would be shown beside the odds, after Fable, the 2024 class and the owner's yes. **A fail:** the tab keeps its order. Also printed with no verdict: each order alone, Years 2-4 against Years 2-3, and the head to head with his model.

**"As good as his or better" can't be proved on 50 players.** What can be shown is whether we beat our own order over 13 classes, and then where that puts us beside his. His scores stay off the repo; only totals are printed.

**My odds of a pass:** WR 25%, RB 20%, TE 20%, QB 10%.

## Rows
Classes 2011-2023, rookies with 2+ games, season end: WR 327, RB 228, TE 138, QB 84. 2011 is the floor. No walk-forward view: every class is held out instead.

## Seen before filing (out/check.txt)
Years 1-3 match the tab's file. The tab's order today gets 87.3% (WR), 84.4% (RB), 76.1% (TE) and 90.3% (QB) of pairs right; rookie points a game alone 84.9, 82.0, 72.1 and 83.8. Made-up inputs: a gain of about 5 in 100 passes 20 of 20 times at RB and 19 at TE; about 2 to 3 in 100 passes 13 of 20 at WR and QB and 11 at RB; noise never did.
**No new order was scored.** I also know the rookies_v4 head to head, so the 2022 and 2023 classes aren't fresh.

## Where I'd look hardest for my own error
1. These classes have been used for about 28 forms. This is a new yardstick on old players.
2. The tab's order was built for another question (Years 1-3). Beating it here may only say the question changed.
3. A season under 7 games counts as 0, so an injury can flip many pairs.
4. When a class is held out inside the choosing step, the points shown and the draft-day odds were still shrunk with it in. That touches all orders alike.
