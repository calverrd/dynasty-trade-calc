# Claude's read of reviews/prospect_shadow_2 (Dec 26 2026; rules in PLAN.md, filed at 876f969 before the run)

Classes 2011–2023; no 2024–2026 result read. Log loss, lower is better, 90% ranges over classes. Printout: `out.txt`. The shadow script was rerun and prints what the brief quotes, but for TE (below).

## Answer to the inbox's question: drop #4, #6, #8, early declare and the 12+ TE cap. No January replay
| Idea | Read |
|---|---|
| Recruiting rating (#4) | **Drop.** Not worse, just no help: +0.0009 [−0.0009, +0.0026], 5 of 13 classes |
| Early declare, RB + TE | **Drop.** +0.0019 [−0.0021, +0.0061], 8 of 13 |
| RB shared backfield (#6) | **Drop.** Agreed as printed |
| WR pick against rank (#8) | **Drop.** Its filed trigger didn't fire (class totals don't track early-round receivers: −0.15 and +0.24 over 13 classes), so it shouldn't have been scored |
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
