# J131: Prospects 2.0 mixed with where real rookie drafts took him

The owner, Dec 31 2026: "Your goal would be to beat adp, [guide A]'s model, and our 2.0 model. No overfitting. View this ad a challenge." and "No make up numbers. I expect what you do to be accurate. Use the 2.0 for prospect and rookie to be the model to beat alongside [guide A] and draft capital."

Filed with its code before any real result of it is scored. Classes 2011 to 2023, each held out; 13 classes, 1,019 drafted players (QB 150, RB 272, WR 414, TE 183). The class of 2024 on is not read.
Result = best two seasons of Years 1 to 3 averaged (a quarterback's best one; 7+ games, a shorter season 0; tight ends 1.5 a catch), as on the page.

**Why this one.** New college stats have been tried many times and don't help (REGISTER). What our model can't see is what came after the draft: the landing spot, the film, the camps. The people in rookie drafts do. Two forecasts that miss for different reasons usually do better averaged than either alone, and a plain half and half needs nothing fitted.

**What is known already, so this isn't a fresh look at these classes.** (1) The Draft Board's list mixes the market's price with our odds and beat the market in 13 of 13 classes on starter points (J65, J72; these same classes and orders), so some gain over ADP is expected. (2) The experts' dynasty ranks beside Prospects 2.0 didn't pass on 2019-2023 (+0.0010 [-0.0053, +0.0094]), a near cousin of this on five classes. (3) Nobody has asked whether ADP makes the odds themselves, or their order inside a position, better.

## The form (one, no other)
- **The room:** his overall place in the class's one-quarterback rookie drafts, the one kind that is real in every year (MyFantasyLeague 2011-2018, `draft_list_v2/orders.csv`; public values 2019-2020 and Sleeper 2021-2023, `draft_list/market_orders.csv`). A drafted man on no list counts as 1.25 times the list's length (N215's). 993 of 1,019 are listed.
- **The room's odds:** at each of the position's six marks one logistic line on log place, learned on the other 12 classes.
- **The average:** half the room's log-odds, half Prospects 2.0's, mark by mark. Half isn't fitted and no other weight is tried.
- **The order:** the six odds added up in points, as on the page.

## What passes (one look)
All of it, four positions together, each counting the same:
1. the error of the odds (squared, over the six marks) is lower than Prospects 2.0's **and** lower than the room's own odds, and no position is more than 2% worse than 2.0;
2. more pairs of one class and position in the right order than Prospects 2.0, than ADP **and** than draft order.

It is called **shown** only if the 95% range against 2.0 (whole classes redrawn) is also wholly under 0.

**Why points and not ranges for the pass.** Trials on made-up results, before this was filed (360 worlds on the real players, real places and real inputs): when the average really is best, its edge over 2.0 is only 2.7% of the error and 0.6 pairs in 100, and a rule asking both 95% ranges under 0 finds it 13 times in 100. The rule above finds it 58 times in 100. When only our odds carry the truth, averaging costs 1.9% and the rule passes 1 time in 100; when only the room does, 1 in 100. So a pass is rarely luck, and a fail is not proof that the idea is wrong.

**What follows.** A pass makes it the challenger for the class of 2024 in January (its rookie-draft order and our odds are both already on file, unread against results) and sends it to the checker. Nothing goes on a page from this alone. A fail ends it: no other weight, no other room, no other curve on these classes.
The comparison with guide A's paid scores (classes 2022 and 2023, the ones his version hadn't seen) stays on the owner's Mac and decides nothing: two classes.

Hand-set: half; log place; 1.25; odds kept in .2% to 99.8% before averaging; 2%.

**Where I'd look hardest for my own error.** (1) The room's places are the whole summer's, August news included; our odds are draft night's. A gain may be camp news, which the owner can't have on the Saturday of the draft, only in drafts weeks later. (2) 2011, 2012 and 2018 go by dynasty and keeper drafts, in which rookies wait behind veterans. (3) 2019 and 2020 are public values, not drafts. (4) One-quarterback rooms squeeze the quarterbacks together. (5) These classes have been looked at many times and our odds were designed on them, which flatters 2.0, not the average.

Run: `python3 lab.py --selftest`, then once `python3 lab.py > out/run.txt`.

## Result (Dec 31 2026, one run, cfb4295d; `out/run.txt`): no pass

| | error of the average's odds against it (95%) | pairs in the right order: it / the average (90% on the gain) |
|---|---|---|
| Prospects 2.0 | +0.6% [-3.1%, +3.6%], better in 6 of 13 | 85.1% / 85.5% (+0.37 [-0.34, +1.12]) |
| The room (ADP) | -5.4% [-7.7%, -2.7%], 11 of 13 | 83.5% / 85.5% (+2.01 [+1.11, +2.93]) |
| Draft order | | 84.3% / 85.5% (+1.20 [+0.64, +1.85]) |

The order rule passes, the error rule fails: quarterbacks' odds get 4.5% worse (one-quarterback rooms squeeze them together, weak spot 4 above), tight ends' 0.7%; backs' and receivers' are 1.5% and 1.4% better. By the plan that ends it: no other weight, room or set of positions on these classes.

What it does say: **ADP by itself orders a position worse than draft order does (83.5% against 84.3%), and Prospects 2.0 better than both (85.1%).** Our 2.0 already beats ADP: nothing needs mixing in for that.

**After the checker's read (Dec 31):** that last line is too strong. The lead over ADP is +1.64 pairs in 100 [95% -0.11, +3.38], 8 of 13 classes: ahead, not shown. And by its own trials this rule misses a real gain 42 times in 100, so the "no" closes the idea on these classes without proving there is nothing in it.
