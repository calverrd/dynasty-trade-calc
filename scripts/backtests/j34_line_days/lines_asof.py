#!/usr/bin/env python3
"""J34, the lines as they stood at each build of the page, out of the git history of nflverse's schedule file (nflverse/nfldata, data/games.csv). Lines only: nothing is projected or scored here.
usage: python3 -I lines_asof.py NFLDATA_CLONE GAMES_CSV OUT_CSV [FIRST LAST]     (a clone with full history; --filter=blob:none is enough)
One row a game and build day: the line in the last commit at or before that moment. A game that has kicked off by then keeps the line of the last build before it (the page can't project it any more)."""
import bisect, io, os, subprocess, sys
from datetime import datetime, timedelta, timezone
from zoneinfo import ZoneInfo

import pandas as pd

# (day, days from the week's Sunday, UTC hour, minute): when the page's projections are built. Tue, Wed: stats-refresh.yml; Thu, Sat, Sun: proj-refresh.yml (the last run before the early games' inactives are in)
BUILDS = [("tue", -5, 20, 13), ("wed", -4, 13, 13), ("thu", -3, 14, 23), ("sat", -1, 15, 23), ("sun", 0, 16, 41)]
ET = ZoneInfo("America/New_York")


def kickoff(gameday, gametime):
    t = gametime if isinstance(gametime, str) and ":" in gametime else "13:00"
    return datetime.strptime(f"{gameday} {t}", "%Y-%m-%d %H:%M").replace(tzinfo=ET).astimezone(timezone.utc)


def week_sunday(gamedays):
    """The Sunday the week is built around: the one with the most games."""
    d = pd.to_datetime(pd.Series(list(gamedays))); s = d[d.dt.dayofweek == 6]
    return (s.mode().iloc[0] if len(s) else d.mode().iloc[0]).to_pydatetime().replace(tzinfo=timezone.utc)


def commit_at(times, when):
    """Index of the last commit at or before `when` (epoch seconds, ascending), or None. The commit's own time decides, never a date inside the file."""
    i = bisect.bisect_right(times, when.timestamp()) - 1
    return i if i >= 0 else None


def pick_build(ko, moments):
    """For each build day: the day whose line that build uses for a game kicking off at ko. None if no build came before kickoff."""
    out, last = {}, None
    for day, t in moments:
        if t < ko: last = day
        out[day] = last
    return out


def as_of(games, times, load, seasons):
    """games: today's schedule file. load(i): the schedule file at commit i. Returns season, week, game_id, day, used, commit_time, spread_line, total_line."""
    rows, cache = [], {}
    for (s, w), g in games[(games.game_type == "REG") & games.season.isin(seasons)].groupby(["season", "week"]):
        sun = week_sunday(g.gameday); mom = [(d, sun + timedelta(days=off, hours=h, minutes=m)) for d, off, h, m in BUILDS]; snap = {}
        for d, t in mom:
            i = commit_at(times, t)
            if i is None: continue
            if i not in cache: cache = {k: v for k, v in cache.items() if k >= i - 40}; cache[i] = load(i).set_index("game_id")[["spread_line", "total_line"]]
            snap[d] = (i, cache[i])
        for r in g.itertuples():
            for d, used in pick_build(kickoff(r.gameday, r.gametime), mom).items():
                sp = to = tm = None
                if used in snap:
                    i, f = snap[used]; tm = times[i]
                    if r.game_id in f.index: sp, to = f.loc[r.game_id, "spread_line"], f.loc[r.game_id, "total_line"]
                rows.append((s, w, r.game_id, r.home_team, r.away_team, d, used, tm, sp, to))
    return pd.DataFrame(rows, columns=["season", "week", "game_id", "home_team", "away_team", "day", "used", "commit_time", "spread_line", "total_line"])


def report(A, games):
    c = games.set_index("game_id")[["spread_line", "total_line"]]; A = A.merge(c, left_on="game_id", right_index=True, suffixes=("", "_close"))
    imp = lambda t, s: (t + s) / 2; mv = (imp(A.total_line, A.spread_line) - imp(A.total_line_close, A.spread_line_close)).abs(); A = A.assign(mv=mv, have=A.spread_line.notna() & A.total_line.notna())
    print("share of games with a line, by season and build day"); print(A.pivot_table(index="season", columns="day", values="have")[[b[0] for b in BUILDS]].round(3).to_string())
    print("average move in the home team's implied points from that build to today's file"); print(A.pivot_table(index="season", columns="day", values="mv")[[b[0] for b in BUILDS]].round(2).to_string())
    print("games not yet built before kickoff (no line used):", int(A.used.isna().sum()))


if __name__ == "__main__":
    if len(sys.argv) not in (4, 6): sys.exit(__doc__)
    repo, gpath, out = sys.argv[1:4]; a, b = (int(x) for x in sys.argv[4:6]) if len(sys.argv) == 6 else (2020, 2026)
    git = lambda *x: subprocess.run(["git", "-C", repo, *x], capture_output=True, text=True, check=True).stdout
    log = [l.split() for l in git("log", "--format=%ct %H", "--", "data/games.csv").splitlines()]; log = sorted((int(t), h) for t, h in log); times = [t for t, _ in log]
    print(f"{len(log)} commits, {datetime.fromtimestamp(times[0], timezone.utc):%Y-%m-%d} to {datetime.fromtimestamp(times[-1], timezone.utc):%Y-%m-%d}")
    load = lambda i: pd.read_csv(io.StringIO(git("show", f"{log[i][1]}:data/games.csv")), low_memory=False)
    games = pd.read_csv(gpath, low_memory=False); A = as_of(games, times, load, range(a, b + 1)); A.to_csv(out, index=False); report(A, games)
