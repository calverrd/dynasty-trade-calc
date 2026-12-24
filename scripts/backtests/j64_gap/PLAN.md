# J64. When our number and Sleeper's are far apart

Filed Dec 24 2026 with its code, in one commit, before any run on 2022–2025 (rule 10). Owner, on writing it up: "Yes." Nothing is scored before the 2026 regular season is final (season_final.py stops the script).

**Where it came from.** A public beginner's guide to an NFL betting model reports that the further its model was from the market, the more often the model was wrong. Is that true of ours against Sleeper's, and does the number the page shows still carry it?

**The question.** For players whose two numbers are 3 or more points apart, is the shown number off on average, on the side the gap points to or the other?

**It may well be nothing.** The learned mix (Dec 22) has the gap among its inputs and was fit on what the old blend missed, so it had the chance to learn this. And the quick look below is weaker than it first read.

## Seen before this was written (`peek.py`, out/peek.txt)
2026 Weeks 13–15, scorecard.py's own rows: 956 player-games on the field with both numbers, 627 with one of the two at 5+. RB, WR and TE, ours 3+ above Sleeper's, 41 player-games:

| | Ours | Sleeper | Old blend (what the page showed then) |
|---|---|---|---|
| Projected minus actual, average | +3.15 | −0.87 | +0.30 |
| Average miss | 5.60 | 3.50 | 3.93 |

- **Our half alone ran 3 points too high there. The number on the page didn't:** 0.3 high, with a standard error near 0.9.
- **"Sleeper was closer 32 of 41 times" is true and misleads.** These players scored 4.8 on average and 3.2 in the middle: most land low and a few land high, so the lower number is usually closer even when it is too low on average. That is why the check reads averages and squared error, and prints the count of who was closer without using it.
- Ours 3+ below (23 player-games): the old blend ran 1.28 too high. Too few to say anything.
- One cut (3 points) and one floor (5 points) were used, both set before the first number was printed. The first version of this look, on a simpler match of names, had the same 41 and 32.

## The check (`check.py`). Not a look: no new form is scored
**Rows.** `wk_page.pkl`, from dec24_day/wk_page.py on `swarm/dec-updates`: the shown number with team context, each season by a fit on earlier ones, 2022–2025. Players on the field whom Sleeper projected above 0, with a number of our own, and one of the two at 5+. No stat line = 0 points; a QB's
interception is −2 on every side. Earlier seasons aren't used: the mix was developed on 2018–2021 (rule 5).

**Bands.** Ours 3+ above; ours 3+ below; within 3.

**The measure.** The *lean*: shown minus actual, averaged over a band, after taking out the average lean of the within-3 band at the same position. So a number that runs high for everybody can't be blamed on the gap.

**A far band fires if both hold:**
1. its lean is at least 0.5 points either way, and its 97.5% range (3,000 draws of whole players or whole season-weeks, whichever range is wider) leaves out 0. 97.5% because two bands are read;
2. the lean has the same sign in at least 3 of the 4 seasons.

**What follows, decided now.**
- **Neither fires:** J64 is closed. The gap is written down as already in the number, and no cap, weight or cut is tried on these seasons.
- **One or both fire:** one form, and only this one: our number is capped at 3 points above (or below) Sleeper's, on the side that fired, everywhere the projection reads it, and the mix is refit as it is. That is a look on the weekly projections, whose eight places for 2027 are taken (REGISTER.md), so it needs the
  owner's word and a place in Fable's order. Its plan and code go in one commit before any run, under dec24_day part W's five conditions.

**Printed beside it, decides nothing:** Sleeper's and our own lean in each band; squared error of the shown number against Sleeper's; who was closer; each position; each season; the same with no 5-point floor; 2026 (Weeks 1–15 have been used twice as a veto for this tool, so they aren't fresh).

**My odds, before any run:** about 10% that a band fires.

**Can it see it?** 41 in three weeks is about 950 over four seasons. With misses spreading 5.6 points, the standard error is near 0.2 before clustering, so a true lean of 0.5 would be caught about half the time and one of 1 point nearly always.

**Order.** After the stack_lab and dec24_day files are rebuilt for January. If J7 or another January change moves the shown number, run this on the new one. It takes a minute.

**Hand-set.** The 3-point gap, the 5-point floor and the 0.5-point bar: no source, set by hand (3 and 5 before the first quick look, 0.5 here). 97.5%: two bands. 3 of 4 seasons and 3,000 draws: the Dec 22 lab's. They live in this lab only and change nothing on the site.

**Where I'd look hardest for my own error**
- **Sleeper's stored number is its last before kickoff.** It knows late news that ours may not, so part of a gap can be news. On a Tuesday a gap means something else, and this check can't see that.
- **On-field rows only.** A player who sat isn't here, in any band.
- **The within-3 band as the yardstick.** If the number leans there too, the far band's lean is read against that. Both are printed.
- **The weather step** (Dec 23) isn't in these rows.
- **2022–2025 have been read by several weekly labs.** Nothing here was chosen on them, but they aren't untouched.

## The code
- `check.py --step0 LAB`: the rebuilt rows against wk_page.py's printout of Dec 24 (23,144 player-games; RMSE 5.836 shown, 5.891 Sleeper). Stops if the count is off by 1% or an RMSE by 0.02. **Not run yet:** the files aren't in the repo.
- `check.py --run LAB RAW`: step 0, the bands and one verdict line.
- `peek.py RAW REPO`: the quick look, on scorecard.py's own rows.
- tests/proj/test_j64_gap.py: made-up seasons where the shown number is right (must not fire), runs high for everybody (must not fire), is off in one far band (that one must fire), or is off in one season only (must not fire); the rows, the guard and step 0.
