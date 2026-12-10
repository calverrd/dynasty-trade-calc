# Start / sit odds (Matchups, League → lineup check)

`startsit.py` (Claude Fable 5.2, Dec 10 2026, round-5 lab 3b) refits the normal-CDF divisors behind "how often the
higher projection scores more": 430,299 same-week pairs of players projected 6+ (QB 12+), 2022–2025, our weekly
projection made walk-forward (the projection lab's D.pkl / preds.pkl; not in the repo). Output: `startsit_out.txt`.

The site uses the fitted divisors since Dec 10: 9.6 same position, 9.6 RB / WR / TE mixed, 9.8 QB against another
position (before: 10.5, 9.75, 9.25 from an uncommitted Dec 6 fit on 71,977 pairs). The word bands (54 / 58 / 63%) and
the caps (70%, 83% for QB pairs) are unchanged.
