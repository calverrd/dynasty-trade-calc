#!/usr/bin/env python3
"""Does every finished game have its stats yet? Runs in the Tuesday refresh, after the download and before the first build.

Usage: python scripts/refresh/check_games.py RAW_DIR [--stale-ok]     (RAW_DIR: the folder fetch_nflverse.py fills)

The schedule can have a final score before the weekly stats have the game: nflverse rebuilds the stats overnight (3 to 5 am Eastern),
so a night that job fails leaves a gap. Built then, both teams' players look as if they sat the game out, and the rookie tabs keep that
until the next day's build (Dec 22 2026, owner; found when the Rookies 2.0 Beta was first built from files of two different days).
So every finished regular-season game of the newest season played needs, for both teams:
  stats         MIN_ROWS rows, whose touchdowns, kicks and safeties add up to the final score (SHORT). A row count alone can't
                tell half a game from a whole one
  snap counts   MIN_SNAPS rows
A game with no final score (not played yet, moved to midweek, called off) is not a gap.

Written to $GITHUB_OUTPUT when it is set:
  missing=...   the games and what they lack; empty when everything is in
  go=false      something is missing: the workflow builds nothing and the next slot tries again
  go=true       everything is in, or --stale-ok (the week's last slot, or a box ticked on a manual run): build with what is there
A file that can't be read, or a column that is gone, ends in an error with no go= line: the workflow then builds as it always did
and ends red.

no_stats() is the stats half for y2_model.py and y2_stage2.py, which also run on Monday, Thursday, Friday, Saturday and Sunday: a game counts for
the Year 2-3 odds once its stats are in. Standard library only, so tests/site/check_tuesday_games.py runs it without pandas.
"""
import collections
import csv
import os
import sys

# NUMBERS.md N175, all from every regular-season team game on file (14,376 since 1999; snap counts 7,262 since 2013)
MIN_ROWS = 15    # stat rows: the fewest in a real one is 23
MIN_SNAPS = 25   # snap-count rows: the fewest in a real one is 34
SHORT = 3        # points missing from the stats, a field goal or more: since 2011 no team's stats are more than 2 short of its score
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX"}


def code(t):
    return TEAM.get(t, t)


def rows(path):
    if not path or not os.path.exists(path):   # not posted yet (the first week of a season)
        return
    with open(path, newline="", encoding="utf-8") as f:
        yield from csv.DictReader(f)


def points(r):
    """what one player's row put on the board (a pass and its catch are one touchdown: the catch has it)"""
    n = lambda c: float(r[c]) if r[c] not in ("", "NA") else 0.0
    return (6 * (n("rushing_tds") + n("receiving_tds") + n("special_teams_tds") + n("def_tds") + n("fumble_recovery_tds"))
            + 3 * n("fg_made") + n("pat_made")
            + 2 * (n("rushing_2pt_conversions") + n("receiving_2pt_conversions") + n("def_safeties")))


def finished(games, season=None):
    """(season, [its finished regular-season games]); the newest season with one unless told"""
    done = [r for r in rows(games) if r["game_type"] == "REG" and r["home_score"] not in ("", "NA")]
    if season is None:
        season = max((int(r["season"]) for r in done), default=0)
    return season, [r for r in done if int(r["season"]) == season]


def no_stats(games, stats, season=None):
    """[(game, [teams])]: finished games whose stats aren't in, or only partly, for one team or both"""
    have, pts = collections.Counter(), collections.Counter()
    for r in rows(stats):
        k = (int(r["week"]), code(r["team"]))
        if r["season_type"] == "REG":
            have[k] += 1
            pts[k] += points(r)
    out = []
    for g in finished(games, season)[1]:
        lack = []
        for side in ("away", "home"):
            k = (int(g["week"]), code(g[f"{side}_team"]))
            if have[k] < MIN_ROWS or float(g[f"{side}_score"]) - pts[k] >= SHORT:
                lack.append(k[1])
        if lack:
            out.append((g, lack))
    return out


def no_snaps(games, snaps, season=None):
    """the same for the snap counts"""
    have = collections.Counter((int(r["week"]), code(r["team"])) for r in rows(snaps) if r["game_type"] == "REG")
    out = []
    for g in finished(games, season)[1]:
        lack = [code(g[k]) for k in ("away_team", "home_team") if have[(int(g["week"]), code(g[k]))] < MIN_SNAPS]
        if lack:
            out.append((g, lack))
    return out


def name(g):
    return f"{code(g['away_team'])} at {code(g['home_team'])}, Week {int(g['week'])}"


def main():
    raw, stale_ok = sys.argv[1], "--stale-ok" in sys.argv
    games = os.path.join(raw, "games.csv")
    season, done = finished(games)
    if not done:
        raise SystemExit("no finished regular-season game in games.csv")
    lacks = collections.defaultdict(list)
    for what, gaps in (("stats", no_stats(games, os.path.join(raw, f"stats_player_week_{season}.csv"), season)),
                       ("snap counts", no_snaps(games, os.path.join(raw, f"snap_counts_{season}.csv"), season))):
        for g, _ in gaps:
            lacks[name(g)].append(what)
    missing = "; ".join(f"{g} ({' and '.join(w)})" for g, w in lacks.items())
    go = not missing or stale_ok
    if not missing:
        print(f"{season}: all {len(done)} finished games (through Week {max(int(g['week']) for g in done)}) have stats and snap counts for both teams")
    elif go:
        print(f"::warning::Not in yet: {missing}. Going ahead with what is there.")
    else:
        print(f"::warning::Not in yet: {missing}. Nothing is rebuilt on this run; the next one tries again.")
    if os.environ.get("GITHUB_OUTPUT"):
        with open(os.environ["GITHUB_OUTPUT"], "a", encoding="utf-8") as f:
            f.write(f"missing={missing}\ngo={'true' if go else 'false'}\n")


if __name__ == "__main__":
    main()
