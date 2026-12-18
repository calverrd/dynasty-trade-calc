"""Small rules the Year 2-3 odds builders share (y2_model.py, y2_stage2.py), kept out of the scripts' top-level code so
tests/site/check_y2_rules.py can run them on made-up inputs. Plain Python on purpose: the site checks have no pandas.
Dec 14 2026, from Gemini's Rookies tab audit (four pipeline bugs, each with a test that fails on the old rule)."""
import json
import os
import statistics


def current_season(rows):
    """The newest season with a played game. rows: (season, home_score) pairs; an unplayed game's score is None or NaN.
    Not the newest season in the schedule: nflverse posts next season's schedule in May, and that season's weekly stats
    file is a 404 until Week 1, so every rebuild would fail all summer (y2_stage2.py's `started` reads it the same way)."""
    played = [int(s) for s, sc in rows if sc is not None and sc == sc]
    return max(played)


# 16: NUMBERS.md N104. (Dec 18, R51) no longer the rule: each team's own season length (team_season_games) replaced it;
# kept only as the stand-in for a team missing from the schedule (none on 2011-2025)
SEASON_END_GAMES = 16


def team_season_games(rows):
    """{(season, team): scheduled regular-season games} from (season, home, away) rows of the schedule: 16 through
    2020, 17 from 2021, 16 for 2022's BUF and CIN (their game was cancelled). R51, Dec 18."""
    out = {}
    for s, h, a in rows:
        for t in (h, a):
            out[(int(s), t)] = out.get((int(s), t), 0) + 1
    return out


def season_end(k, last, yr, last_done, n=SEASON_END_GAMES):
    """A player's rookie-season-end row: his team's last game so far, his team's full season of games (n: its own
    season length since R51; a number or a Series), and only once his season is over (his class <= the last finished
    season). Works on numbers or on pandas Series. Without the last part every team's 16th game, after Week 17 of a
    17-game season, read as the season's end: tiers and "at season end" a week early."""
    return (k == last) & (k >= n) & (yr <= last_done)


def league_weeks(tw, season, cap):
    """For a player with no team on record: the season's week numbers, as many as the median team has played (never
    more than cap, the season's games). Not every week number seen: a bye week is a week number but not a game, so from
    Week 6 on that read one game too many, and after Week 17 it read 17 games, "season over", a week early.
    tw: {(season, team): [week, ...]} of games played."""
    lens = [len(ws) for (s, _), ws in tw.items() if s == season]
    if not lens:
        return []
    n = min(int(statistics.median(lens)), cap)
    return sorted({w for (s, _), ws in tw.items() if s == season for w in ws})[:n]


def write_json_atomic(path, obj, **kw):
    """Write path + '.tmp', read it back, then move it over path, so a failed or cut-off write leaves the old file."""
    tmp = path + ".tmp"
    with open(tmp, "w") as f:
        json.dump(obj, f, **kw)
    with open(tmp) as f:
        json.load(f)
    os.replace(tmp, path)
