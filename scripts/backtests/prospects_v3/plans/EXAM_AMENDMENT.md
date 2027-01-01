# Exam amendment (Dec 22 2026, 5:30 am Chicago, before Week 18)

Filed after Fable's review of these models. No result of a 2024-2026 player was read to write it: the margins come from the locked odds alone (simulate_exam.py, simulate_exam.txt).
The models and the two files locked Dec 21 don't change.

## Why
The rule filed Dec 21 (less error than the current model over all marks, and in 2 of the 3 classes) passes a model that is no better about 4 times in 10. The rehearsals don't help: 7 of 7 at RB was on the classes the form was picked on.

## The rule now
| | Players | Margin over all marks | A no-better model reaches it | v3 reaches it if its odds are exactly right |
|---|---|---|---|---|
| RB against the current model | 56 | .0156 | 1 in 10 | 31% |
| RB against January's plan | 56 | .0219 | 1 in 10 | 44% |
| WR against the current model | 102 | .0083 | 1 in 10 | 32% |
| TE against the current model | 50 | .0197 | 1 in 10 | 42% |
| QB against the current model | 35 | .0118 | 1 in 10 | 17% |

1. **Lower by the margin, and lower in 2 of the 3 classes.** RB only: it goes to the owner as a possible replacement.
2. **Lower, but inside the margin.** It stays on the Beta tab, the live model stays, and next January grades it again with the 2027 class added. Even a model that is exactly right lands here or lower more often than not.
3. **Not lower.** Withdrawn.

- RB is also graded against January's plan, and against its own form with no college input (below).
- **WR, TE and QB are graded for the record.** Their live models stay whatever this prints. QB is withdrawn as a candidate: if v3 were exactly right its expected lead would be .003 against noise of .010, so the exam can't see it.

## One more locked file
frozen_draft_score_2024_2026.csv, sha256 7fb290c7991e94f9fbfd0b733072cfb44e89561e76c7940c6d97306992d9d44f. v3's form with no college input, for RB, TE and WR: fit on classes 2011-2023 with the same Years 1-3, 1-2 and 1 windows as the other locked odds.
At RB the college inputs were worth .0251 at 14+ on 2011-2023, the classes they were picked on, and .0023 on 2005-2010 (90% range -.0318 to +.0270). If v3 can't beat this file either, its college inputs have shown nothing in two tries.

## When
Once, after Week 18, and only after the January list's own tests are finished, so nothing it prints can steer them.

## The January list
Owner, Dec 22: "Don't pull anything from our January list. This is a side project I wanted you to work on." Nothing in this folder changes JANUARY_PROCESS.md, its queue, its label, its looks or its order.

## What was checked before applying the review
- Every RB, TE and QB number in it was recomputed from these files and matched. The exam table was simulated again with separate code: pass rates within 1 point, margins within .0005.
- **One reading of it is narrower here.** The review counts 13 backs from pick 50 on who got 35% or better, 3 of them hits. That depends on the cut. By round, the backs of 2011-2023 at 35% or better were given 71%, 44% and 42% in Round 1, Round 2 and
  Round 3 or later, and hit 10 of 14, 7 of 13 and 2 of 5.
- RB's Blue Chip line moved from 35% to 50% the same morning (README). Tiers aren't in the exam or in the locked files.

## Amendment 2 (Dec 22, 6:19 am Chicago, before Week 18; no 2024-2026 result read)
Fable's second review: rule 1 didn't say which of RB's two comparisons counts.
- RB is a candidate only if it clears the margin against the model that is live at RB once the January list's tests are finished: the current model's column if January's plan didn't ship, January's plan's column if it did. The other verdict is printed for the record.
- v3 isn't on the Beta tab any more. The owner chose the live models retrained on B2S for it (Dec 22, live_on_b2s.py). So "inside the margin" means nothing changes and RB is graded again next January.

## Amendment 3 (Dec 22, 7:07 am Chicago, before Week 18; no 2024-2026 result read)
Fable's third review: some of the locked odds carry a wrong input. The Combine file has no id for some players, and the lab finds a player's row by id, so it missed them.
- **Five backs were locked as having no Combine forty, and all five ran one:** Isaiah Davis (4.57) and Dylan Laube (4.54) of 2024, Woody Marks (4.54) and Jaydon Blue (4.38) of 2025, Jam Miller (4.42) of 2026.
  Their odds at 14+ are too low by 0.5 to 3.9 points in v3's columns and by 1.2 to 3.7 in the current model's.
- **One tight end from the same cause:** Will Kacmarek (2026) went in at a roster weight of 264; he was 261 at the Combine. It moves his odds by 0.3 points or less.
- **The locked files stay as they are, and they decide.** v3 and the current model carry the same mistake. January's plan has no forty input, so against it the mistake counts only on v3's side.
- right_flags_2024_2026.csv (sha256 92075777e5589d28bcffc41c724a5de61a8d5fd94661fa4f642f69621f76f91f) holds RB and TE with those rows put right. `january_exam_pos.py grade` prints it after the exam, for the record only.
- How much it matters on finished classes: under .002 in RB error at every mark (looks/combine_ids.txt).

## Amendment 4 (Dec 31, 6:37 am Chicago, before Week 18; no 2024-2026 result read)
The exams' own guard asked only that the file holds a line from Week 18, which is true from Saturday night on. Both now ask what the other January tests ask (`season_final.py`): every game of 2026 has its score, and the
file they grade from has both teams of every game. Nothing about the odds, the marks, the margins or the rule changes. Practised the same morning on seasons 2024 to 2026 with every man's lines handed to another man at his
position, at random: both run to the end, and both stop on a file with one team's Week 18 taken out.

## Amendment 5 (Dec 31, 9:00 pm Chicago, before Week 18; no 2024-2026 result read)
Found by Fable. The odds were frozen on Dec 21 by the rule filed that day: a game is a week with a stat line. On the morning of Dec 31 the builders beside the exams took the owner's rule for a game (a week with a snap), and the
exams called the builders' function, so they would have been graded by a rule nobody filed: it moves the best two seasons of 174 of the 414 finished receivers, 64 of them by half a point or more, and of 76 backs and 119 tight ends.
**Both exams now carry the filed rule themselves** (`january_exam.py` `filed_ppg`). Proof that it is that rule: with it, fitting both models again on the classes of 2011-2023 gives every one of the 345 frozen rows back to the last digit.
Nothing about the odds, the marks, the margins or the rule changes. The exams read one file a season again (`nfl_week`), which is what their guard asks for.

## Amendment 6 (Jan 1 2027, 2:10 am Chicago, before Week 18; no 2024-2026 result read)
`grade` printed as it went and filed nothing, so one that stopped half way would have shown part of its answer and could have been run again. Both exams now keep what they say until the last position is worked out, file it
(`exam_wr.txt`, `exam_pos.txt`), then show it, and won't start once that file is there. A folder of made-up results is only printed, never filed. Nothing about the odds, the marks, the margins or the rule changes.
