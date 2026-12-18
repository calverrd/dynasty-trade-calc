# J10: Waivers "Strong role" as two tags? (plan filed Dec 18 2026, before this run)

Brief 41 (R41-02, scripts/backtests/brief41/wv41.py, 2016-2025) found the tag's edge comes mostly from newcomers:
against untagged free agents with the same last-3 PPG, newcomers (under 2 earlier games, 50%+ snaps) +1.77 PPG over
the next 4 weeks (90% +1.36 to +2.21, 10 of 10 seasons), players who jumped (2+ earlier games) +0.72 (+0.48 to
+0.94, 9 of 10). NOTES J10: test the two halves as separate tags.

**Honest limit:** this run uses the same 2016-2025 player-weeks that raised the question, so it can decide how the
tag is worded and split, not prove the split on new data. The fresh check is 2026 Weeks 4-13, once the season is
final (same script, `--season 2026`).

## Rows

wv41.py's own rows, unchanged (its code is run as is): pool A (free agents outside the top 30 QB / 60 RB / 72 WR /
24 TE by points to date), every Week 4-13, 2016-2025. Outcome: PPG over the next 4 weeks.

## Questions and rules (season-bootstrap 90% ranges, 2,000 draws, as wv41.py)

1. **Each half on its own:** each half against untagged players with the same last-3 PPG (wv41's match). A half
   keeps a tag if its range is above 0 and it is above its matches in at least 7 of 10 seasons.
2. **Does the jump itself add anything:** each half against untagged players who clear the same xFP bar but did not
   jump (matched on xFP/G). Reported for each half; it decides the wording ("new role" vs "bigger role"), not
   whether a tag exists.
3. **Split or keep one tag:** the per-season difference between the halves' edges (question 1). Split into two tags
   ("New starter" for newcomers, "Bigger role" for jumps) if that difference's range is above 0 and newcomers lead
   in at least 8 of 10 seasons. Otherwise keep one "Strong role" tag, and the tooltip can give both halves' numbers.

Any page change is January's (playoffs pause) and goes through Gemini's audit.
