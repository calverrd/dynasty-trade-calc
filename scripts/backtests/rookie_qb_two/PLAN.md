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
