"""J100, shared pieces: player games, the league's schedule, ranges by season. Reads ~/dec22_raw only; nothing before 2011 is graded.

FIX puts every season's team names on today's (OAK LV, SD LAC, STL LA). A season's rows are read with the few columns named here, to stay small in memory."""
import os
import subprocess

import numpy as np
import pandas as pd

RAW = os.environ.get("RAW_DIR", os.path.expanduser("~/dec22_raw"))
TMP = os.environ.get("ACC_TMP", "/private/tmp/claude-501/acc_d/cache")
HERE = os.path.dirname(os.path.abspath(__file__))
LIVE = "304e74c7"          # origin/main when these tests were written: the code that is graded
SEASONS = list(range(2011, 2026))     # the floor (2011) to the last finished season; 2026 isn't read
POS = ["QB", "RB", "WR", "TE"]
FIX = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}
os.makedirs(TMP, exist_ok=True)


def live(path):
    """a file as it is on the live site's commit"""
    return subprocess.run(["git", "-C", HERE, "show", f"{LIVE}:{path}"], capture_output=True, text=True, check=True).stdout


def stats(y):
    c = ["player_id", "player_display_name", "position", "season", "week", "season_type", "team", "opponent_team", "targets", "receptions", "carries", "attempts",
         "receiving_tds", "rushing_tds", "passing_tds", "receiving_yards", "fantasy_points_ppr"]
    d = pd.read_csv(f"{RAW}/stats_{y}.csv", usecols=c, low_memory=False)
    d = d[(d.season_type == "REG") & d.position.isin(POS)].drop(columns="season_type").rename(columns={"player_id": "pid", "player_display_name": "name", "position": "pos", "season": "yr", "week": "w", "opponent_team": "opp", "fantasy_points_ppr": "pts"})
    d["team"], d["opp"] = d.team.replace(FIX), d.opp.replace(FIX)
    d["pts"] = d.pts.fillna(0.)
    return d.reset_index(drop=True)


def schedule():
    """{(season, team): [(week, date, opponent, home)]}, regular season, in order"""
    g = pd.read_csv(f"{RAW}/games.csv", low_memory=False)
    g = g[(g.game_type == "REG") & (g.season >= 2010) & (g.season <= 2025)].sort_values(["season", "week"])
    S = {}
    for r in g.itertuples():
        h, a = FIX.get(r.home_team, r.home_team), FIX.get(r.away_team, r.away_team)
        S.setdefault((r.season, h), []).append((int(r.week), pd.Timestamp(r.gameday), a, 1))
        S.setdefault((r.season, a), []).append((int(r.week), pd.Timestamp(r.gameday), h, 0))
    return S


def snap_games(y):
    """{(week, gsis id)} with an offensive snap, 2013 on (matched by the id table)"""
    f = f"{RAW}/snaps_{y}.csv"
    if y < 2013 or not os.path.exists(f):
        return set()
    ids = pd.read_csv(f"{RAW}/db_playerids.csv", usecols=["gsis_id", "pfr_id"], low_memory=False).dropna()
    m = dict(zip(ids.pfr_id, ids.gsis_id))
    d = pd.read_csv(f, usecols=["game_type", "week", "pfr_player_id", "offense_snaps"], low_memory=False)
    d = d[(d.game_type == "REG") & (d.offense_snaps > 0)]
    return {(int(w), m[p]) for w, p in zip(d.week, d.pfr_player_id) if p in m}


def by_season(yr, x, n=4000, a=.05, seed=7):
    """mean of the seasons' means, its range from resampling whole seasons, seasons above 0"""
    s = pd.Series(np.asarray(x, float)).groupby(np.asarray(yr)).mean().dropna()
    v = s.values
    ix = np.random.default_rng(seed).integers(0, len(v), (n, len(v)))
    lo, hi = np.percentile(v[ix].mean(1), [100 * a / 2, 100 * (1 - a / 2)])
    return dict(m=v.mean(), lo=lo, hi=hi, up=int((v > 0).sum()), n=len(v), s=s)


def ratio_by_season(yr, num, den, n=4000, a=.05, seed=7):
    """sum(num) / sum(den), all rows; the range resamples whole seasons"""
    d = pd.DataFrame(dict(y=np.asarray(yr), a=np.asarray(num, float), b=np.asarray(den, float))).groupby("y")[["a", "b"]].sum()
    ix = np.random.default_rng(seed).integers(0, len(d), (n, len(d)))
    r = d.a.values[ix].sum(1) / np.maximum(d.b.values[ix].sum(1), 1e-9)
    lo, hi = np.percentile(r, [100 * a / 2, 100 * (1 - a / 2)])
    return dict(m=d.a.sum() / d.b.sum(), lo=lo, hi=hi, s=d.a / d.b)


def stamp():
    c = subprocess.run(["git", "-C", HERE, "log", "-1", "--format=%h %cI"], capture_output=True, text=True).stdout.strip()
    dirty = subprocess.run(["git", "-C", HERE, "status", "--porcelain", "--", HERE], capture_output=True, text=True).stdout
    code = [l for l in dirty.splitlines() if l.strip().endswith((".py", ".mjs", ".md"))]
    return f"commit {c}" + (f", UNCOMMITTED: {code}" if code else ", clean")


class Log:
    def __init__(self, f, dry):
        self.f = None if dry else open(os.path.join(HERE, "out", f), "w")

    def __call__(self, *a):
        t = " ".join(str(x) for x in a)
        print(t, flush=True)
        if self.f:
            self.f.write(t + "\n"); self.f.flush()


def rows_of(name, build, trial):
    """a lab's rows: built fresh for the run; a trial may reuse the ones it saved (faster, same rows)"""
    f = f"{TMP}/{name}.pkl"
    if trial and os.path.exists(f):
        return pd.read_pickle(f)
    x = build(); pd.to_pickle(x, f)
    return x
