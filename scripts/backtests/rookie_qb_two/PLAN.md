# J132: a rookie quarterback's projected points as two numbers (Rookies 2.0)

The owner, Dec 31 2026: "If we left other things around it untested, test those things." J130 passed on Prospects 2.0: a quarterback's projected points land closer as a chance to play and his points if he does. The Rookies 2.0 page shows the same kind of single number for him, over Years 2 to 4, and nobody has asked it there.

Filed with its code before any real result of it is scored. Drafted quarterbacks of 2011 to 2022, each class held out, by the page's own fits (`rookies_v2/ahead.py`, the four forms averaged). The class of 2023 has no Year 4 yet; 2024 on isn't read.
Result = his best season of Years 2 to 4 (weeks 1 to 17, the games that make a season as the page counts them; none = 0).

**Known already:** 86 of 150 drafted quarterbacks never had a season that counts in Years 1 to 3 (J130), and the page's number misses by 4.67 on average here and is reached by 29% of them (`rookies_v2/ahead.txt`). So I expect this to pass; the question is whether it holds on the page's own numbers, and by how much.

**One look.** At the three stages the page shows a quarterback (draft day, which stands until his team's 12th game; after Game 12; the season's end), all together: the two numbers, read off his odds at every mark from "a season that counts" up to 30, against today's one number with the other classes' misses around it. Scored as a whole spread of outcomes: its distance from what happened, in points.

**Passes if** the two numbers are closer, with the 95% range (classes redrawn) wholly under 0, in 8 of 12 classes or more, **and** among the men who did have a season his points-if-he-plays miss by less than today's number does.

**What follows.** A pass: the Rookies 2.0 page says it the way the Prospects page does, built on `switch-two`, held until after Week 18, the checker reading it first. No odds, order, tier or value moves. A fail: the page keeps one number.

Trials on made-up results, before this was filed (`--selftest`): drawn from our own curve it passes 4 of 4; where nearly everybody plays and lands evenly around today's number, 0 of 4.

Hand-set: the marks (the page's own, N249, and .01); 8 classes of 12.

**Where I'd look hardest for my own error.** (1) It is a better way to put the same odds, not new knowledge. (2) The chance to play says as much about his team's need as about him. (3) The three stages are the same men three times; the range redraws whole classes, so they count once. (4) 136 quarterbacks.

Run: `python3 lab.py --selftest`, then once `python3 lab.py > out/run.txt`.

## Result (Dec 31 2026, one run, 1dd36681; `out/run.txt`): passes
The two numbers against today's one: -10.8% [95% -14.5%, -6.5%], better in 11 of 12 classes. Among the 56 who had a season that counts, today's number missed by 8.41 points, his points if he plays by 5.03.
**But the chance itself isn't fit to show during the season.** After Game 12 it said 35% and 17% came, 61% and 42%; at the season's end 35% and 22%, 63% and 50%. On draft day it is right (15 / 13, 37 / 41, 63 / 53, 90 / 96).

## Amendment 1 (filed before its run): the chance to play gets a correction of its own
**Why it runs high.** The page's model ends in one slope and level "so that what it says is what happens" (`ahead.stretch`), learned on the six marks from 16 to 26 points. At "has a season at all" it was never taught anything. So that chance gets its own, learned the same way: the four forms averaged, then a slope and level from classes the fits hadn't seen, his own class out throughout. Draft day, the six marks, the odds and the order stay as they are; marks under 16 give way to both.
**One look, and it passes if** the error of the chance to play (log loss, after Game 12 and at the season's end together) is lower with the 95% range not above 0, and the two numbers still pass the plan's rule and lose no more than a point of their lead. **A pass is what gets built. A fail:** during the season the page shows his points if he plays without a percentage.
Said now: I saw the table above first. The cause was in the code before it, and no other correction is tried.

## Amendment 1's result (Dec 31 2026, one run, f5622d94; `out/own.txt`): no pass, by its range
The error of the chance to play falls from 0.4475 to 0.4152 (-0.0323), better in 9 of 12 classes, but the 95% range is [-0.0812, +0.0260] and the code asks for an upper end at or under 0. With it the chance comes true (12% said and 11% came, 34 / 39, 62 / 57, 91 / 90; all 42% / 41%, where it was 51% / 41%), and the two numbers gain a little more (-12.3% [-17.3%, -7.4%], 11 of 12).
**So, by the plan:** until a team's 12th game the page says both numbers (draft day's chance is right as it is); from then on his points if he plays, without a percentage. The class of 2023 finishes its Year 4 with this season and is the first this can be asked of again, after Week 18: about a dozen quarterbacks, so it can only speak against it. Or the owner decides: the corrected chance is the better number on everything but its range.

## The checker's read (Fable 5.2, Dec 31 2026), each point recounted here from `out/rows.csv` and true
**Not to be built: "points if he plays" alone from Game 12 on.** That is what Amendment 1's fail clause says, and the clause was written after the first table was seen. For all 136 quarterbacks it misses by 8.66 after Game 12 and 8.14 at the season's end, where today's one number misses by 4.41 and 4.14; closer in 1 and 2 of 12 classes. Most of them never have a season that counts, and a big number beside a backup reads as his projection.
**What the 10.8% is.** It is the whole spread of outcomes against one number with its usual misses around it. The two numbers as a person sees them (nothing, or his points if he plays):

| | against today's bare number | against it with its misses around it |
|---|---|---|
| all three stages | -15.2% [95% -21.4, -7.0], 10 of 12 classes | +5.0% [-1.8, +13.2] |
| draft day | -21.3% [-26.3, -14.5], 12 of 12 | -2.7% [-8.0, +3.5] |
| after Game 12 | -11.7% [-19.3, -1.0], 10 of 12 | +9.5% [+0.9, +20.6] |

**What gets built** (held until after Week 18): both numbers until his team's 12th game, where the chance is right (41% said, 41% came); from then on the one number the page has today, unless the owner picks the corrected chance. The second leg of the rule (8.41 to 5.03 among the 56) is picked on the outcome, so it says little by itself.
