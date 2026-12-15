# R50: QB type cuts (Pocket / Scramble / Konami)

The plan is NOTES F13, filed before any run (4ea5cf1, Dec 14 08:04 CT; scoring rewritten in e6b7541, 08:17 CT, from
Gemini's v4 review). Gemini ran it on the evening of Dec 14. `r50_lab.py` reproduces it on the repo's own file and writes
only its printout (`r50_lab_out.txt`).

## Result (data/predraft-qb.json at 9199178; 142 settled drafted QBs with a rushing share, classes 2011-2023)

- Target: a 20+ PPG season in Years 1-3 (29 of 142). The odds alone (held out): log loss 0.3361, Brier 0.1010.
- 118 cut pairs (lower 8-16%, upper 18-32%, every group 15+ QBs). Adding the type to the odds, each class held out,
  makes the log loss worse for all 118, and the Brier worse for all 118. Best 13 / 28: -0.0142 (90% range -0.0383 to
  +0.0100). The cuts in use, 12 / 25: -0.0240 (-0.0432 to -0.0054). Full-sample point differences; the ranges are QB
  resamples.
- Noise floor (outcomes drawn from the odds, 2,000 draws, best of the grid each draw): 95th percentile +0.0225. 93.6% of
  draws beat the real best pair. No pair counts.
- Gemini's run: the same point estimates (and the same with L2 at lambda 1 and C 0.3; 0 of 118 on the 16+ and career 24+
  outcomes too).

## Reading (F13 step 5)

The types add nothing to the odds: the model already uses rushing share as a continuous input. So they are description
only, groups for comparing like with like (the card's "QBs of his type in this tier", the Prospects QB filter, Profile
Buckets' By QB type bars). 12% / 25% stay, now with a stated reason, the drafted-QB spread. Of the 176 drafted QBs with a
share (classes 2011-2026), the median is 12.0% (Pocket under 12%: 88, the lower half), the 80th percentile 24.4%
(Konami 25%+: 34, 19.3%, about the top fifth), and Scramble 12-25% holds 54 (30.7%). The pages say the types don't
change the odds (Profile Buckets' QB blurb, How it works).

## Where I'd look hardest

- 8 settled QBs have no rushing share (no college box scores) and are left out; their type is blank on the pages too.
- The 13 / 28 lead over 12 / 25 is inside its range (-0.0070 to +0.0265), and both lose to the odds alone; the eye test
  agrees (13 / 28 would move Josh Allen, Deshaun Watson, RGIII, Mariota and Jaxson Dart out of Konami).
- The 2024 class joins when its Year 3 finishes; a rerun then is cheap (one command).
