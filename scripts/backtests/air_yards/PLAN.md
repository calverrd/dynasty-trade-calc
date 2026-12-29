# Rookies 2.0 at receiver: air yards (filed Dec 28 2026 with its code, before any score)

Owner, Dec 28: "Try testing air yards like you recommended." Builder: Opus 5.6. Checker: Fable 5.2. Lab only.

**Question.** At the end of a receiver's rookie year, do his air yards (how far downfield his targets were thrown, added up) help put receivers in the right order for Years 2-4, beyond draft-day odds and points a game? The Late-Round model led ours at WR on 33 players of 2022-23, and a throw his way counts even when it isn't caught.

**The baseline** is the new Rookies 2.0 model (branch `rookies-whats-next`, ahead.py), season end, each class held out. The new inputs move its odds; they don't replace anything.

**The test, one look.** Two inputs together: his share of his team's air yards, and air yards a game, in games he has a stat line in. Each is pulled toward the average (1,000 team air yards; 4 games), cut down to what draft-day odds and points don't already say, may only push up, and is held small (rookies_v4's hold).
**Passes** if all five hold: 1) at least 1 more pair in 100 right; 2) 95% range above 0; 3) better in 7+ of 13 classes; 4) error over the six marks no higher; 5) beats air yards dealt out to other receivers (5%).
Also printed, no verdict: each alone, the target-and-air-yards mix (1.5 and 0.7, its usual weights), yards per air yard, depth of target both ways, and the head to head (paid scores: totals only).

**Pass:** goes to Fable, then waits for January's 2023 class; nothing changes before that. **Fail:** closed for receivers.

**Rows.** WR only. Classes 2011-2023, 399 of 414 drafted (2+ games available). The order is graded on all 13, the 2023 class on Years 2-3; the odds on classes to 2022. 2011 is the floor. 2026 isn't read. No walk-forward view: every class is held out.

**Seen before filing (out/check.txt).** Today's odds match the filed file. Air-yard share runs at +0.79 with points a game. A made-up input worth about 1.4 more pairs passes 16 of 20 times; one worth 0.5 never does; noise never does. No score with air yards was looked at.

**My odds of a pass: 10%.** Target share, first downs and expected points all failed here before, and all are close kin.

## Where I'd look hardest for my own error
1. These classes have been used for 30-odd forms.
2. 14% have no receiving line as rookies: no push, so nothing is learned about them.
3. Air yards leave out throws the feed didn't chart; a throw to nobody counts for no one.
4. Inside the choosing step the points shown were still shrunk with the held-out class in; that touches both sides alike.
