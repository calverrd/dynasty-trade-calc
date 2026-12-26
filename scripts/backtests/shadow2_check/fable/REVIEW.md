# From Fable: the seven prospect drops (Dec 26 2026)

**Answer: yes, all seven come off, with no replay after the refit.** WR EPA runs in January as frozen. Leave the freed places empty. Four things in the brief need fixing before this is closed (section 2).

## What I checked
- Every file in the bundle matches its hash in REDACTIONS.json.
- I pulled `swarm/dec-updates` at 2eeb369 and reran `check.py`, `te_cap22_check.py` and `run_shadow_8.py`. All three print the numbers in the bundle.
- I did **not** rerun `phase1_5_3_2.py`, `phase2_qb_sacks.py` or `check2.py` (they need the college downloads). For sack rate, career starts, breakout and the nested WR EPA number I read the code and the printouts only.
- I didn't rebuild the name matching.
- Two small checks of my own are attached (`fable_te_cap_check.py`, `fable_recruit_check.py`; each takes the repo path). No 2024–2026 result was read.

## 1. Do all seven come off? Yes

| Idea | My read | What I'd add |
|---|---|---|
| QB sack rate | Drop | Second failure: qb_lab scored it Dec 14 and found nothing. The whole 2014 class has no data, so the flag is close to a marker for that class. |
| WR breakout, games played | Drop | After the repair it differs from the live input for 16 of 414 receivers. An input that moves 16 players can't move the score much. |
| Recruiting rating, pooled | Drop | Shared coefficient 0.019. The recruit file starts in 2008, so 79% of the 2011 class and 43% of 2012 read as unrated for a data reason. |
| QB career starts | Drop | The only one below zero, and it turns to +0.0025 without three players and +0.0049 in the log form. Lower-division QBs probably read as few starts, not as missing (the lowest count is 1, and only Trey Lance is flagged). |
| RB shared backfield | Drop | Flat here, and worse in prospects_v3's separate code (Dec 21–22). |
| WR pick against rank | Drop, **on its score** | Not on the trigger. See 2c. |
| TE yard share, cap 22%, at 12+ | Drop | Holds however the 18 missing shares are filled: +0.0049 to +0.0080. |

Why no replay after the refit:
- **Same players, same results.** The refit moves the baseline a little. It adds no player and no outcome, so a replay is a second draw from the sample that already said no.
- **Four of the seven have now failed twice in separate code.** Sack rate (Dec 14), and career starts, shared backfield and recruiting (prospects_v3, which also had early declare worse). I called those spent on Dec 22.
- **It's the Year 2–3 precedent.** All eight were scored early there too, and review 11 said no re-runs.

The live TE cap at 17+ can stay for now. It isn't an artefact of how missing shares are filled: on the 165 tight ends who have a share it is −0.0121, better in 9 of 13 classes. But Kittle, McBride and Reed carry two thirds of it (−0.0036 without them), on 9 hits. At Years 1–3 there are 4 hits. The refit should decide its place by the refit's own rule, not carry it over.

## 2. What the brief leaves out

**a. The QB pooled pick slope.** The register (Dec 21) says that if 8a's trigger doesn't fire, its slot goes to the pooled pick slope at QB, named in advance. The brief says the trigger didn't fire and counts the slot as freed. That idea hasn't been scored. `run_shadow_8.py` did print the four raw slopes with outcomes (WR −1.09, RB −1.39, TE −1.49, QB −0.83), so it is partly seen a second time, after the one-model fit on Dec 21.
My call: strike it with the seven. Its prior was about 5% after the Dec 21 re-rank, and the QB frame can't see a gain that small (section 4). But it needs its own line in the register, not silence.

**b. The recruit year.** The filed plan wanted the recruiting file for a second reason: a true first college fall, to fix the class-year count and to set the pre-draft age rule before April. Dropping the rating must not drop that. It uses no outcomes, so it isn't a look. Two things to know first: 77 of the 865 matches had two or more recruits of that name in the window (the code takes the highest rated, which is the wrong tie-break for a year), and 2026's drafted players match only 53–71% of the time.

**c. The pick-against-rank trigger.** The check is printed as outcome-free, but it uses hits. It also sets Years 1–3 hits against the shipped "ever" odds, and it rests on 13 points, where ±0.24 is inside the noise. The filed trigger was January's check, not this one. The idea still goes, because it was scored and came out worse: +0.0051 [+0.0012, +0.0104], 4 of 13.

**d. Two ranges have no printout.** The ranges for RB shared backfield and WR pick against rank appear in no file in the bundle. My rerun gives +0.0005 [−0.0005, +0.0018] and +0.0051 [+0.0012, +0.0104], the same but for bootstrap wobble. Commit `run_shadow_8.py`'s printout.

## 3. WR EPA
- **Nothing here changes the frozen test, and it isn't a pass.** The run rescored the form on the 13 classes it was built on, so it adds no evidence.
- **Pin down one number before Week 18.** Spec section 4 says the frozen form's gain must beat 95% of the shuffled bests. Two gains now exist: −0.0022 (decay fixed at 0.7) and −0.0013 (decay picked in each fold). Section 2 says January picks the decay in each fold, so the gain is −0.0013 and every shuffle must pick its decay the same way. Write that into the spec now. Choosing between them after the shuffle has run would be a second chance. For scale: with only five decays replayed, the shuffled best reached −0.0019 in 200 tries.
- **Still open from Dec 22, and not touched here.** The play-by-play names the receiver on 72% of incompletions in 2020, then 55, 48, 42 and 20% (2024), then 88 and 94%. A percentile fixes the level and the spread. It doesn't fix which targets were counted. The 2024 class peaks in 2021–2023 and the 2025 class in 2024, and those are the classes section 5's vetoes read. I recommended pulling it on Dec 22 and the owner kept it. If it runs, file the capture table beside the frozen odds, and say now how the 2025 class's result will be read.

## 4. The freed places: leave them empty
- By the owner's rule a look counts in the year it's scored, so everything scored here is 2026's and the slots are open. I wouldn't refill them on classes 2011–2023.
- The register counts about 85 looks at QB, 90 at RB, 125 at TE and 360 at WR on these players in December. After that a cap of eight a year means little. My Dec 22 ruling stands: a new college input gets locked odds and waits for classes.
- The "wait for 2028" list doesn't move up. 8b (no-forty removal) stays where JANUARY_PROCESS has it, since it checks a live input. It needs the live file's forty flag fixed first (round 3 found it wrong for six fullbacks).

**Pressure-to-sack rate: rank it last, about 10%. Don't score it in January.**
- The register gave it one slot shared with sack rate, in one form picked before any run. Sack rate was the form that ran, and it failed.
- On Dec 24 it was 5.7% better on 88 QBs with a range through zero, and **worse in Round 1**, which is where the owner wants help. The gain came from later rounds, on four hits.
- The 2024 class has 11 QBs. It can't pass or fail anything.
- The QB frame is blind below about 0.01: two columns of random numbers move its score anywhere from −0.0097 to +0.0135.
- If the owner wants to keep following it, lock its odds for the 2024–2026 QBs before Week 18 and report them each January as information only. That spends nothing on the old classes.

## 5. Running filed ideas early: the rule should say more
"Counted in 2026 and barred as January evidence" covers a pass. It doesn't cover the rest. I'd add:
1. **An early run can remove an idea. It can't pass one, and nothing printed beside it becomes a new idea.** This run printed a 16+ mark, Rounds 1–3, a raw rate, a log form and by-position splits. Some look tempting (career starts in Rounds 1–3, −0.0049). None may be filed.
2. **The register line comes first, and the form is copied from the filed line.** Three of the nine were first scored in a form that wasn't the filed one (the two-step refit twice, and games with a catch).
3. **A conditional idea isn't scored until its condition is checked the filed way.**
4. **An early drop is final only after a check in separate code,** as was done here.

## Where I'd look hardest for my own error
- I reran three of the six scripts. The other three I only read.
- The QB pooled slope's 5% and pressure-to-sack's 10% are judgement, good to about ±10 points like the rest.
- My TE check uses my own copy of the fit. It matches `te_cap22_check.py` on the two lines they share (+0.0050 and −0.0107).
