# Lab 49: RB and QB Year 2-3 challengers (Dec 11 2026; Gemini's spec)

Plan and rule filed before the run (time and hash in the builder's lab log). Lab only. l49.py runs
scripts/y2/y2_model.py's own code up to where it writes data/rookie-y2.json (nothing written), on nflverse files cached
Dec 8, then sums the new inputs through each team game on the same counted games (checked against the shipped rows).

Step 0: held-out odds for every settled rookie at every team game match data/rookie-y2.json exactly (RB 222 players,
2,611 rows; QB 84, 892 rows).

Season-end change in log loss, each class held out (rule: hit mark with the Bonferroni percentile below zero, walk-
forward 2016+ better, starter mark not worse, Games 8 / 12 not worse):

| | hit mark | starter mark | walk-forward | Games 8 / 12 | pass |
|---|---|---|---|---|---|
| RB-1 no-TD PPG | 15+ +0.0050, 4 of 13 | +0.0015 | +0.0072 | +0.0053 | no |
| RB-2 recency blend | +0.0010, 6 of 13 | +0.0046 | +0.0084 | +0.0007 | no |
| RB-3 + targets per game | +0.0013, 7 of 13 | +0.0035 | +0.0005 | +0.0032 | no |
| RB-4 + EPA per touch | +0.0011, 7 of 13 | +0.0007 | +0.0055 | +0.0016 | no |
| QB-1 15+ attempt games | 20+ +0.0113, 4 of 13 | +0.0029 | +0.0163 | 0.0000 | no |
| QB-2 + 8-start cap | -0.0103 (98.33rd +0.0251), 7 of 13 | +0.0038 | -0.0201, 6 of 8 | +0.0002 | no |
| QB-3 + passing EPA | +0.0105, 7 of 13 | -0.0182, 9 of 13 | -0.0150 | -0.0141 | no |

QBs with 6-10 rookie games (18, 6 hit 20+): said 15% shipped, QB-1 17%, QB-2 23%, QB-3 15%; did 33%.

Files: l49.py, l49_out.txt.
