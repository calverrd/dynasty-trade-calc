# J91: each position by itself, part 4 of the draft guide

Filed Dec 30 2026 with its code (`lab.py`), before its run. For the redraft guide only: nothing on the dynasty site reads it, and nothing on the live redraft site changes from it.

## Why
The owner, Dec 30, on the guide's mock-up: "That looks like a good start. Continue to think on the preseason draft guide. Take a look at each position." The tab's record is one number for all four positions. A drafter asks other things of a quarterback than of a running back: when to take him, how long he can wait, what goes wrong with the early ones, and whether our calls are any good there.

## What it prints
J87's rows: picks 1-200, **2012-2026 (15 seasons; prices start in 2012)**, 2,541 player seasons, Weeks 1-15, PPR, 12 teams; men out before Week 1 left out, as on the tab. 2026 is Weeks 1-15; Weeks 16-18 stay shut. Points are his roster spot's: a week he missed counts as a waiver player's.

- **A. What each part of the draft has bought:** points a week over a waiver player, how often a weekly starter, a top finish (QB and TE 5, RB and WR 12), a flop (2+ a week under his price), and 4 or more of 14 games missed (filed as "5+ of 15": the bye was in the 15; see Fable's read); by rounds 1-2, 3-4, 5-7, 8-10 and 11 on.
- **B. What waiting two rounds costs** at the position, from six places in the draft.
- **C. Why picks in rounds 1-5 flop:** missed games or too few points.
- **D. How the tab's calls have done at each position,** 2016-2026 (11 seasons, each called from the ones before it).

A to C are facts, no test. D has a rule, below. No new signal is in it: these are the tab's own calls and prices.

## The rule for D
1. **Each position gets one of three words,** from the correlation of the call with the result over the 11 seasons: *has held up* (its 90% range is above 0), *can't tell* (0 is in it), *has pointed the wrong way* (below 0).
2. **Do the positions differ at all?** How far apart they are against 400 made-up worlds in which the calls are equally right at all four; they differ if fewer than 10% of those are as far apart.

What the guide does with it:
- **They don't differ:** the guide keeps one record for all positions and says so. A position's own counts are shown as a fact beside it, never as "our tight end calls are better".
- **They differ:** a position that *has pointed the wrong way* gets no targets or busts; one where we *can't tell* says so on its page; the others carry their own record.
- Whichever it is, no call, list or odds changes from this. Fitting a position its own way would need a lab of its own.

**What it can see** (`--power`, made-up results, 300 tries each; `out/power.txt`). When a call is worth its full points, running backs and receivers are seen to hold up 98 to 100 times in 100, tight ends 70, quarterbacks 55: they're fewer. So *can't tell* at quarterback or tight end is weak evidence of anything. A position where the calls know nothing is wrongly said to hold up 3 to 6 times in 100, so with four positions that happens to one of them about one time in six.
A dead position beside three live ones is seen as a difference 50 to 56 times in 100; when nothing differs, 11 in 100. **So "no" can hide a dead position half the time.** The guide says "no clear difference", not "the same".

## Seen before filing
- The tab's own record for all positions together (targets 58%, avoids 61%, darts 24% against 25%), its report, J87's and J89's results. J89's rows were by position in its working, and its printout has totals only.
- The self-test and `--power` use the calls and the prices with made-up results, and the tab's published counts to check that the lists are the same. A first version of the difference test called "different" too often (17 in 100 of 100 tries) because the smaller positions are noisier; it was replaced by the made-up worlds before any real result by position was printed.

## Result (Dec 30 2026, one run at 713c9f45; `out/lab.txt`)
**D. The positions don't differ more than luck** (as far apart in 77% of 400 worlds where the calls are equally right at all four). So the guide keeps one record for all four, with each position's own counts beside it as a fact. Quarterback +0.200 [90% +0.054, +0.346], running back +0.151 [+0.078, +0.224] and receiver +0.186 [+0.141, +0.231] have held up; tight end +0.114 [-0.012, +0.240] can't tell (250 men in the 11 seasons; a live position of that size is seen 70 times in 100). These are the seasons the eleven signals were picked on, 2026 apart, so "held up" is kinder than a new season will be. Darts by position: none clearly beats the draft order (QB 14 and 12 of 33, RB 5 and 8 of 55, WR 11 and 10 of 55, TE 12 and 14 of 33).

**A to C, what the guide can say** (2012-2026, points a week over a waiver player):
- **Quarterback:** rounds 1-2 gave +5.2, rounds 3-4 +2.9, rounds 5-7 +2.3. The first few stand apart; between rounds 3 and 7 the price buys little more. The tab's draft tests: a quarterback in round 6 came out level in the 12-team shape (0.0, standard error 0.4) and 1.5 a week worse in the 10-team one (0.6).
- **Running back:** the most points early (+7.0) with the most flops (36% in rounds 1-2). 45% of the early flops missed 4 or more games. From round 11 on 11% became weekly starters.
- **Receiver:** 88% of rounds 1-2 were weekly starters, 81% of backs. Half still were in rounds 5-7.
- **Tight end:** the middle buys little extra. Rounds 5-7 gave +1.3 and rounds 8-10 +1.0. In the tab's draft tests one in round 6 cost 0.9 a week (standard errors 0.4 and 0.5 in the two shapes); one in round 10 cost 0.5 (0.2) in the 12-team shape and nothing in the 10-team one (+0.1, 0.3).

**Fable's read (Dec 30, high): the numbers right, the words to mend, and they are.** Its copy of the run matches the printout byte for byte, and "no clear difference" stands. What it found:
- **"Missed 5+ of 15 games" counted the bye.** A team plays 14 games in Weeks 1-15, so the line is 4 or more games. The words are put right and `out/lab.txt` is printed again with them; no number changed. With a true 5 or more of 14 the hurt share of the early flops is QB 26%, RB 38%, WR 31%, TE 22%.
- The quarterback and tight end sentences leaned further than the tab's draft tests; both shapes stand beside them now.
- "None beats" the draft order is "none clearly beats"; the tight ends' 347 was the 15-season count.
- An idea for a later lab: ask the bust question in two parts, will he miss games and will he score too little when he plays.

These are averages of what happened, not a tested plan: of the tab's eleven draft plans none was clearly better than taking the best player.

## The closed classes
Rookies and young players of the 2024 to 2026 classes are among the rows, as in J87, J89 and J90. Totals only; nothing here goes to the Prospects or Rookies 2.0 work. J90 is filed and not run; its rules and signs don't change from what this prints.

## Where I'd look hardest for my own error
- **The waiver level** (QB and TE 13th to 20th, RB 37th to 50th, WR 49th to 65th, last three seasons) sets how far "over a waiver player" is at each position. The four columns can't be read against each other as value: a team starts one quarterback and two or three backs. The tab's tested draft plans answer that, and none was clearly better.
- **Waiting's cost comes from a straight line in the log of the price,** so it is always highest early. The bands in A are the check on it.
- **The parts of the draft and the line for a hurt season are my choice** (N299).
- **Before 2020 the prices are another source's,** probably easier to beat; the record since 2020 is weaker.
- **Quarterbacks and tight ends are few:** about 24 and 23 a season, against 57 backs and 65 receivers.

## Files
`lab.py --selftest` (10), `--power`, `--run` once (done): `out/lab.txt`.
