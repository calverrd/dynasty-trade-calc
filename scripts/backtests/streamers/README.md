# Streamers backtest (Dec 10 2026)

The Weekly Report → Streamers pick rule (scripts/proj/build_streamers.py) replayed on 2022–2025, twice, by two
sessions that didn't share code:

- `bt_stream.py` (builder session) → `bt_stream_out.txt`
- `sbt.py` (Claude Fable 5.2, round-5 audit) → `sbt_out.txt`; `hand.py` recomputes six Week 14 players by an
  independent path (nflverse box scores + the raw projection snapshot)

Both rank on our own weekly projection fit walk-forward (each season projected by models fit only on earlier
seasons; the site's recipe, ridge + boosting 50/50, PPR with 4-point passing TDs). Neither has Sleeper's archived
projections, so this is not the exact blend the live list uses. `sbt.py` also counts Questionable players who then sat
(0 points, a miss), as the live grade does; `bt_stream.py` sees only games that were played (about a point higher).

Inputs live outside the repo (the projection lab's D.pkl / preds.pkl / td_preds.pkl, nflverse box scores, injury
reports, play-by-play for the inside-the-10 rebuild, and the role-riser flags from the Scout lab), so the scripts
document the method and the numbers; they don't run from the repo as they are.

## What the site uses from this

| Result | Where it shows |
| --- | --- |
| 33% of listed players usable (QB 30, RB 30, WR 37, TE 32); above the band 53–62%, below 9–19% | About → Report card; the tab's fold |
| Usable rate by slot of the band (`ODDS` in build_streamers.py, from `sbt_out.txt` section 1) | each card's "% usable" |
| Questionable listed players 25% vs 33% (a third sat) | `Q_ODDS` = 0.75; sorted last |
| Each reason about +2 points of usable rate, none clearly alone; 3+ reasons 42% vs 30% with none | the fold |
| Reasons by position (both scripts lean the same way) | `KEY_POS`: usage QB / RB / WR, usage up QB / WR, matchup QB / WR, total QB / WR / TE, legs QB, i10 RB, riser all |
| If he sits, starter sat: RB 50%, TE 37%, WR 18%, QB 17%; a Questionable starter played 7 times in 10 | backup cards and the fold |
| WR backups projected 5–7 usable 15% even with the starter out (202 cases) | WR `CONT_FLOOR` 5 → 7 |

Owned-% tiers can't be backtested: there is no history of Sleeper's rostered %.
