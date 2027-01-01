# J164: a projection built step by step, the way many analysts do it

The owner, Jan 1 2027: "Do normal analysts create their projections from the ground up? We aren't really doing that, right?" Right: our own model goes from a man's past usage, the betting line, the opponent and who is out straight to fantasy
points, and the page mixes that with Sleeper's number and the experts' ranks. It never says how many targets or carries he gets. Pace and pass rate as inputs (Dec 10), a team total from the betting line (Dec 10 and 11) and tight ends in two
parts (N128) had been tried; the whole chain hadn't.

**What is built (`steps.py`).** For every game: his team's throws and runs (from its past, what the other team allows, and the betting line); his share of the targets, carries and throws; catches and yards for each of those, his own record pulled toward the
average man; touchdowns from the team's expected touchdowns and his part of its likely ones; then the points. Each season from the seasons before it, from 2013. Shares aren't forced to add up to the whole team: our rows are the men who played, and making them
add up would use who was active. Nothing in it is tuned; its hand-set numbers are N352.

**The seasons.** Development reads 2018-2021 only (J153's rows: 19,370 games, men who played and have a Sleeper number). 2022-2025 would be the one real test. 2026 is never read.

**What was seen first, before this page was written (Jan 1, 5:30 to 5:48 pm), and the line it is held to.** The first run of the numbers below was the development run itself. The line is J153's own, set for ESPN's stat lines before any of this: another source has to
take at least 0.03 off the squared error to be worth more numbers in the morning build. A form that can't do that on the seasons it is developed on doesn't get to spend a look on the seasons that count.

## Result: stops here. 2022-2025 weren't read, no look is spent
`out/read.txt`.

- **By itself it is about as good as our own model.** 18,381 games: the better of two startable men higher 62.5 times in 100, our model 62.8, Sleeper 63.8. It misses by less on average (4.83 points a game, ours 5.02, Sleeper 4.75) and orders quarterbacks better than ours (59.2 to 58.3); backs, receivers and tight ends a little worse.
- **In the live mix it adds next to nothing:** -0.027 [95% -0.058, -0.003] on the squared error, under the 0.03 line; startable pairs 62.7 and 62.7 in 100. With ESPN in, as the page may be from September: -0.007 [-0.026, +0.008]. Its targets, carries, throws and touchdowns beside its points make it worse (+0.026), at tight end by 0.171.
- **Running backs, where the page is only level with Sleeper, get nothing:** +0.000.
- On the same pairs for all five (our 18,381 games): step by step 62.6, our model 62.8, Sleeper 63.8, the live mix 64.3, and the mix with the steps in it 64.3.
- **Why, most likely:** Sleeper's feed is a stat line (targets, carries, yards, touchdowns) and the live mix has read all of it since Dec 22. The steps are in the number already; ours are made from the same past games our model reads, so they say nothing new. ESPN's points helped because they are somebody else's judgment; ESPN's stat lines added nothing either (J153).

**Not tried:** the starting quarterback's own passing behind a receiver's yards; a role change a coach announced; a second set of hand-set numbers. None is promised anything here.

**Where I'd look hardest for my own error.** (a) 2018-2021 is scored by a mix fitted on 2022-2025, and the steps of 2022-2025 were learned partly on 2018-2021: that could only flatter the steps, and they gained nothing. (b) The rows are men who played, so a share is "if he plays"; the same is true of our own model's number. (c) The line was borrowed after the numbers were seen; it is an older line, and nothing here comes near ESPN's gain on the same seasons (-0.397). (d) Shares are learned with one setting for all positions.
