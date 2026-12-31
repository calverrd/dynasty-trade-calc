# Claude's read of reviews/prospect_shadow_2 (Dec 26 2026; rules in PLAN.md, filed at 876f969 before the run)

Classes 2011–2023; no 2024–2026 result read. Log loss, lower is better, 90% ranges over classes. Printout: `out.txt`. The shadow script was rerun and prints what the brief quotes, but for TE (below).

## Answer to the inbox's question: drop #4, #6, #8, early declare and the 12+ TE cap. No January replay
| Idea | Read |
|---|---|
| Recruiting rating (#4) | **Drop.** Not worse, just no help: +0.0009 [−0.0009, +0.0026], 5 of 13 classes |
| Early declare, RB + TE | **Drop.** +0.0019 [−0.0021, +0.0061], 8 of 13 |
| RB shared backfield (#6) | **Drop.** Agreed as printed |
| WR pick against rank (#8) | **Drop, on its score:** +0.0051 [+0.0012, +0.0104], 4 of 13. (Corrected after Fable: I had put it on the trigger. The check printed there reads hits, against "ever" odds, on 13 points, so it isn't the filed one) |
| TE yard share, cap 22% (#7) | **Drop at 12+.** Leave 17+ as it is live |
| WR EPA per target (#2) | **Keep, as frozen. Not a pass yet** |
| QB sack rate, WR breakout by games played, QB career starts (#1, #3, #5) | Still open for January. They need college files |

These were scored in 2026, so they count against 2026, and they can't be January evidence. The freed 2027 slots don't need filling.

## A scoring fault in #4 and early declare
The script refits the overall level on top of held-out odds and compares that with odds that weren't refit. **With no idea in it at all, that step loses +0.0017 and +0.0038,** worse in 13 of 13 classes both times. That's more than half of the reported +0.0029 and +0.0057.
Fit the way the plan filed it (one shared coefficient inside a pooled fit), both are about flat. The verdict is the same; "clearly worse" isn't right. Don't use the two-step form for another idea.

## WR EPA: weaker than the inbox says
- The honest number is the nested one: −0.0009 [−0.0023, +0.0004], 9 of 13. Its range crosses zero. "p = 0.0149" belongs to the best of five fixed settings, and covers only those five.
- It isn't the frozen form: the peak season is picked by yards, not by share of team yards. The brief says so.
- The register already has the frozen form (Dec 21–22 project): −0.0022 on 2011–2023, but **+0.0030 on 2005–2010, better in 2 of 6 classes.** The brief leaves that out. Run it in January as filed, with no change to it because of this.

## Fix in the bundle
`run_shadow_8.py` prints the TE cap at 17+ as +0.0043, worse; the brief says −0.0107, better, from a corrected run whose code isn't in the repo. Nobody can check the corrected number until it is.

## Where I'd look hardest for my own error
- My plan asked for a 0.0001 match between the pooled fit at zero and the separate models. It came out 0.0005 and 0.0002. That's likely solver tolerance, far too small to matter here, but it missed what I wrote.
- The RB part of both pooled tests uses a plain logistic, not the live ridge, as the shadow run did.
- All of this is on today's inputs, before January's refit. The new baseline could move a flat result a little, not turn it into a clear pass.

---

# Second check: the last four tests (a55cda6; rules for the one repair in PLAN2.md, filed at f5a9c70)

`check2.py`'s first run stopped on a line lost in copying, before it computed anything; the line was put back and nothing else changed. Printout: `out2.txt`. `phase1_5_3_2.py` and `phase2_qb_sacks.py` were rerun from the public files, and every number they print matches the brief.

| Idea | Result | Read |
|---|---|---|
| #1 QB sack rate | 20+: +0.0062 [+0.0043, +0.0082], better in 0 of 13 classes. Repeats year to year (+0.47) | **Drop.** It fits every input at once, so this morning's scoring fault isn't in it |
| #3 WR breakout, games played | As run: +0.0028 log loss, +0.0007 RPS. Repaired: +0.0018 [−0.0023, +0.0053], +0.0007 [−0.0001, +0.0015] | **Drop.** The run counted only games with a catch, see below |
| #5 QB career starts, 15+ attempts | 20+: −0.0013 [−0.0068, +0.0046], 8 of 13; +0.0025 without its best three | **Drop** |
| #7 TE yard share, cap 22% | 12+: +0.0050; 17+: −0.0107 on 9 hits. The committed code prints the brief's numbers, and separate code agrees | **Drop at 12+, leave 17+ as live** |
| #2 WR EPA per target, exact form | Decay picked inside each fold: −0.0013 [−0.0025, −0.0000], 9 of 13; −0.0006 without its best three | **Keep as frozen. Not a pass** |

- **Sack rate:** random numbers in the same two columns cost +0.0040 on average, and +0.0062 or worse in 41% of 200 tries. So the size is ordinary for a column with nothing in it. Losing all 13 classes is rarer (2%), but nothing here says sack rate helps.
- **Breakout:** the box score lists a receiver only when he has a catch. 14 of the 26 receivers it newly calls early breakouts had a target in a game left out, so their share was too high. Counting those games leaves 16 and the same verdict. A game played with no target still can't be seen.
- **WR EPA:** quote the −0.0013, not the −0.0022. The −0.0022 uses the decay (0.7) that did best on these same classes; picked fairly, most folds choose 0.8. The +0.0030 on 2005–2010 still stands against it.
- **Side note, not a finding:** the brief says dropping breakout altogether helps by 0.0255 walking forward. With each class held out it's 0.0000, better in 4 of 13 classes. That's a question for February's F2, not a reason to act.

**Still missing from the repo:** the code for the nested WR number and for the sack rate's no-idea check. `check2.py` now covers both.

**Budget:** all of 2027's eight filed prospect looks but WR EPA have now been scored, in 2026. None can be January evidence.

## Where I'd look hardest for my own error
- The breakout repair scales the team's yards by a ratio of game counts, because neither file says which games had a target and no catch.
- I reran their scripts and didn't rebuild the player matching. A wrong match by name would be in both.

---

# Fable's answer (Dec 26, 1:24 p.m.; `fable/REVIEW.md`, its two scripts beside it)

**All seven come off, no replay. WR EPA runs as frozen. The freed places stay empty.** Its two scripts were rerun here and print what it says. Its four fixes are right, and two are mistakes in my brief:
- **I left out the QB pooled pick slope,** which the register had named to take pick-against-rank's place. Struck, with its own line.
- **I dropped pick against rank on its trigger.** Wrong ground, right result: corrected above.
- **The recruit year** is kept as a data item for the age rule (JANUARY_PROCESS §5).
- **`run_shadow_8.py`'s printout** is committed: `run_shadow_8_out.txt`.

Two notes on the review, neither changing a verdict:
- It counts career starts as failing twice. The earlier project had it with lower error at 20+ and not at every mark, so that one is mixed.
- It says the 17+ TE cap isn't an artefact of how missing shares are filled. On the men who have a share, yes (−0.0121). But its own printout has −0.0045 with a missing flag and +0.0043 with missing as 0, so with 9 hits the size depends on it. Another reason to let the refit judge it.
- Not checked here: that lower-division quarterbacks read as few starts.
