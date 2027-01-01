"""The rest-of-season model behind the Cheat Sheet (Dec 22 2026, owner): each player's stats a game and his chance of playing over the games left.

(Jan 1 2027) The labs' copy: the site's number comes from redraft/scripts/proj/build_ros.py now, one file for both sites, with the experts' rest-of-season ranks heard
(the owner's yes, Jan 1; their gain: scripts/backtests/rest_ranks, J142). That build has this model's two mends (Halves, MOVED). The return rates in chance() go into it
as "returns" (redraft/scripts/proj/ros_coefficients.json), and the page's csChance is still checked against chance() here.
It is the redraft site's model (its ROS lab, runs 1, 3 and 4) without the expert ranks. scripts/backtests/ros_tags/lab.py grades it. The steps:
  1. per position, a ridge model for each stat a game over the rest of the season (from season-to-date, last-4 and last-season rates, expected stats, team
     volume and shares) and boosted models for the share of his team's games he plays (20 on halves of the players, averaged: class Halves); trained on every season
     since 2016 at six cutoffs;
  2. each stat capped, then combined with his season-to-date rate; the chance of playing combined with the share he has played so far (ros_coef.json);
  3. his injury tag sets the chance game by game (chance(), PLAN_2.md in scripts/backtests/ros_tags): ruled out, how often such players were back 1, 2, 3 … games
     later; on IR, nobody before four games out, then how often they were back after that. The page applies this step with that day's tags (csChance in
     index.html), so a Friday "Out" counts at once.
Hand-set numbers and where they come from: NUMBERS N195.
"""
from __future__ import annotations

import hashlib
import re
import warnings

import numpy as np
import pandas as pd

warnings.filterwarnings("ignore")
POS = ["QB", "RB", "WR", "TE"]
FIRST = 2015                                   # the first season of expected stats this model reads: the prior season of the first training year, 2016
CUTOFFS = [4, 6, 8, 10, 12, 14]                # after these weeks: what it was trained and graded on
LAST_WEEK = 17                                 # fantasy seasons end by Week 17
STATS = ["pass_att", "pass_yd", "pass_td", "pass_int", "carries", "rush_yd", "rush_td", "targets", "rec", "rec_yd", "rec_td", "fum_lost", "two_pt", "rec_1d", "rush_1d"]
OUT_STATS = STATS[:13]                         # the ones a league scores
MOVED = {"OAK": "LV", "SD": "LAC", "STL": "LA"}  # J30: the schedule file calls these teams by that year's name, the stats files by today's in every season; without this their players had no games left and were dropped (448 of the 30,548 rows of 2016-2025)
XSTATS = ["x_rec", "x_rec_yd", "x_rec_td", "x_rush_yd", "x_rush_td", "x_pass_yd", "x_pass_td", "x_pass_int"]
PPR = dict(pass_yd=.04, pass_td=4, pass_int=-2, rush_yd=.1, rush_td=6, rec=1, rec_yd=.1, rec_td=6, fum_lost=-2, two_pt=2)
CAP = 2.0                                      # a stat may reach twice his best rate (season, last four, last season) plus his position's average
MEAN_GAMES = 2                                 # that average is over players with 2+ games, as graded (the redraft site's build uses everyone; it moves a few stats by a hair)
AV_LO, AV_HI, SCALE_LO, SCALE_HI = .01, 1.0, .25, 4.0   # guards against wild inputs, wide enough to matter for fringe players only

FITS = 20                                      # (Dec 28 2026, J31) boosted fits a position for the chance of playing, each on about half the player-seasons. Hand-set; tested against one fit, no other count tried (N195)


def score(st, s=PPR):
    return sum(st[k] * v for k, v in s.items())


def load(raw, seasons):
    """(one row a player-game, one row a team-game) from proj_raw's stats_<y>.csv, ep_<y>.csv and games.csv."""
    rows = []
    for y in seasons:
        s = pd.read_csv(f"{raw}/stats_{y}.csv", low_memory=False)
        s = s[(s.season_type == "REG") & s.position.isin(POS)]
        d = pd.DataFrame({
            "pid": s.player_id, "name": s.player_display_name, "position": s.position, "season": s.season, "week": s.week, "team": s.team, "opp": s.opponent_team,
            "pass_att": s.attempts, "pass_yd": s.passing_yards, "pass_td": s.passing_tds, "pass_int": s.passing_interceptions, "carries": s.carries,
            "rush_yd": s.rushing_yards, "rush_td": s.rushing_tds, "targets": s.targets, "rec": s.receptions, "rec_yd": s.receiving_yards, "rec_td": s.receiving_tds,
            "fum_lost": s.rushing_fumbles_lost.fillna(0) + s.receiving_fumbles_lost.fillna(0) + s.sack_fumbles_lost.fillna(0),
            "two_pt": s.passing_2pt_conversions.fillna(0) + s.rushing_2pt_conversions.fillna(0) + s.receiving_2pt_conversions.fillna(0),
            "rec_1d": s.receiving_first_downs, "rush_1d": s.rushing_first_downs, "st_td": s.special_teams_tds.fillna(0)})
        e = pd.read_csv(f"{raw}/ep_{y}.csv", low_memory=False).rename(columns={"player_id": "pid"})
        e = e[["pid", "season", "week", "receptions_exp", "rec_yards_gained_exp", "rec_touchdown_exp", "rush_yards_gained_exp", "rush_touchdown_exp",
               "pass_yards_gained_exp", "pass_touchdown_exp", "pass_interception_exp"]]
        e.columns = ["pid", "season", "week"] + XSTATS
        rows.append(d.merge(e.groupby(["pid", "season", "week"], as_index=False).sum(), on=["pid", "season", "week"], how="left"))
    df = pd.concat(rows, ignore_index=True)
    for c in STATS + ["st_td"]:
        df[c] = pd.to_numeric(df[c], errors="coerce").fillna(0.0)
    for x in XSTATS:                           # a missing expected stat: the actual one stands in
        df[x] = df[x].fillna(df[x[2:]])
    df["pts"] = score(df) + 6 * df.st_td
    g = pd.read_csv(f"{raw}/games.csv", low_memory=False)
    g = g[(g.game_type == "REG") & g.season.isin(list(seasons))]
    a, b = (g[["season", "week", x, y]].set_axis(["season", "week", "team", "opp"], axis=1) for x, y in (("home_team", "away_team"), ("away_team", "home_team")))
    tg = pd.concat([a, b]).replace({"team": MOVED, "opp": MOVED})
    lost = sorted({(int(y), str(t)) for y, t in zip(df.season, df.team) if pd.notna(t)} - set(zip(tg.season, tg.team)))
    if lost:   # the next team to move, or a team name the two files spell differently: say so, since its players would drop out without a word
        print(f"  WARNING ros_model: no games on the schedule for {lost}; their players have no rest-of-season number")
    return df, tg


def cutoff_frame(df, tg, season, k, last=LAST_WEEK):
    """Every player with a game by Week k: his inputs, and what he then did through Week `last`."""
    cur, prev = df[(df.season == season) & (df.week <= k)], df[df.season == season - 1]
    fut = df[(df.season == season) & (df.week > k) & (df.week <= last)]
    tgs = tg[tg.season == season]
    team = cur.groupby(["team", "week"])[["pass_att", "carries", "targets"]].sum().groupby("team").mean()
    team.columns = ["tm_pass_att", "tm_carries", "tm_targets"]
    agg = cur.sort_values("week").groupby("pid")
    base = agg.agg(name=("name", "last"), position=("position", "last"), team=("team", "last"), games=("week", "size"), last_week=("week", "max"))
    std = agg[STATS + XSTATS].sum().div(base.games, axis=0).add_prefix("std_")
    l4 = cur.sort_values("week").groupby("pid").tail(4).groupby("pid")[STATS + XSTATS].mean().add_prefix("l4_")
    pg = prev.groupby("pid")
    pr = pg[STATS + XSTATS].sum().div(pg.size(), axis=0).add_prefix("pr_")
    pr["pr_games"] = pg.size()
    f = base.join(std).join(l4).join(pr).join(team, on="team")
    f["team_games_to"] = f.team.map(tgs[tgs.week <= k].groupby("team").size()).fillna(k)
    f["avail_to"] = (f.games / f.team_games_to).clip(0, 1)
    f["played_last"] = (f.last_week == f.team.map(tgs[tgs.week <= k].groupby("team").week.max())).astype(float)
    f["gap"] = (k - f.last_week).astype(float)
    mine = cur.merge(cur.groupby(["team", "week"])[["targets", "carries", "pass_att"]].sum().add_prefix("t_").reset_index(), on=["team", "week"])
    sh = mine.groupby("pid")[["targets", "carries", "pass_att", "t_targets", "t_carries", "t_pass_att"]].sum()
    for a, b in (("tgt_share", "targets"), ("car_share", "carries"), ("att_share", "pass_att")):
        f[a] = (sh[b] / sh["t_" + b].replace(0, np.nan)).fillna(0)
    f["pr_missing"] = f.pr_games.isna().astype(float)
    f["k"] = float(k)
    f["ros_team_games"] = f.team.map(tgs[(tgs.week > k) & (tgs.week <= last)].groupby("team").size()).fillna(0)
    ft = fut.groupby("pid")
    f["ros_games"] = ft.size()
    f["ros_games"] = f.ros_games.fillna(0)
    for s in STATS:
        f[f"y_{s}"] = ft[s].sum() / f.ros_games.replace(0, np.nan)
    f["ros_pts"] = ft.pts.sum()
    f["ros_pts"] = f.ros_pts.fillna(0)
    f["std_pts"] = agg.pts.sum() / f.games
    f["season"] = season
    return f[f.ros_team_games > 0].reset_index()


def feats(f):
    cols = [c for c in f.columns if c.startswith(("std_", "l4_", "pr_")) and c not in ("std_pts", "pr_missing", "pr_games")]
    cols += ["pr_games", "tm_pass_att", "tm_carries", "tm_targets", "tgt_share", "car_share", "att_share", "games", "avail_to", "played_last", "gap", "k", "pr_missing"]
    X = f[cols].copy()
    for c in [c for c in cols if c.startswith("pr_") and c not in ("pr_games", "pr_missing")]:   # no last season (rookies): this season's rate stands in
        X[c] = X[c].fillna(X["std_" + c[3:]])
    return X.fillna(0.0)


def halves(pid, season):
    """Which of the FITS fits a player-season is in: one bit each of MD5("player id|season"). It depends on nothing else, so the same data gives the same fits, and one
    player more or less leaves everyone else's draw alone."""
    h = int(hashlib.md5(f"{pid}|{int(season)}".encode()).hexdigest(), 16)
    return [bool((h >> b) & 1) for b in range(FITS)]


class Halves:
    """The average of FITS boosted fits. One fit takes another path when its data changes at all: with no new games the chances moved 1.3 points on average and up to 6;
    these move 0.3 and 1.5, and miss by no more (scripts/backtests/ros_steady on the notes branch; NOTES J31)."""

    def __init__(self, t, X, y):
        from sklearn.ensemble import HistGradientBoostingRegressor
        inn = {k: halves(*k) for k in set(zip(t.pid, t.season))}
        m = np.array([inn[k] for k in zip(t.pid, t.season)], bool)
        # early_stopping off: on, it holds out a random tenth of a big training set, so the same data gave a different model every run
        self.fits = [HistGradientBoostingRegressor(max_iter=150, learning_rate=0.05, min_samples_leaf=40, early_stopping=False).fit(X[m[:, b]], y[m[:, b]]) for b in range(FITS)]

    def predict(self, X):
        return np.mean([f.predict(X) for f in self.fits], axis=0)


def fit_models(train):
    """{position: {stat: ridge model, "_avail": boosted models}}, weighted by the games each player went on to play."""
    from sklearn.linear_model import RidgeCV
    from sklearn.pipeline import make_pipeline
    from sklearn.preprocessing import StandardScaler
    models = {}
    for pos in POS:
        t = train[train.position == pos]
        X, played, m = feats(t), t.ros_games > 0, {}
        for s in STATS:
            m[s] = make_pipeline(StandardScaler(), RidgeCV(alphas=np.logspace(-2, 3, 12)))
            m[s].fit(X[played], t.loc[played, f"y_{s}"].values, ridgecv__sample_weight=t.loc[played, "ros_games"].values)
        m["_avail"] = Halves(t, X, (t.ros_games / t.ros_team_games).clip(0, 1).values)
        models[pos] = m
    return models


def predict(models, f):
    """Step 1 and the cap: p_avail and c_<stat> on every row."""
    out = []
    for pos in POS:
        t = f[f.position == pos].copy()
        if t.empty:
            continue
        X = feats(t)
        for s in STATS:
            t[f"p_{s}"] = np.clip(models[pos][s].predict(X), 0, None)
        t["p_avail"] = np.clip(models[pos]["_avail"].predict(X), .02, 1)
        out.append(t)
    p = pd.concat(out)
    for s in OUT_STATS:
        best = p[[f"std_{s}", f"l4_{s}", f"pr_{s}"]].max(axis=1).fillna(p[f"std_{s}"])
        p[f"c_{s}"] = np.minimum(p[f"p_{s}"], CAP * best + p[f"std_{s}"].where(p.games >= MEAN_GAMES).groupby([p.season, p.k0, p.position]).transform("mean"))
    return p


def lstsq(X, y, w=None):
    X1 = np.column_stack([X, np.ones(len(X))])
    sw = np.ones(len(X)) if w is None else np.sqrt(np.asarray(w, float))
    return np.linalg.lstsq(X1 * sw[:, None], np.asarray(y, float) * sw, rcond=None)[0]


def fit_stack(tr):
    """Step 2's weights for one position from out-of-sample rows: {"avail": [3], "stats": {stat: [3]}}."""
    a = lstsq(tr[["p_avail", "avail_to"]].values, tr.ros_games / tr.ros_team_games)
    t = tr[tr.ros_games > 0]
    return {"avail": a.tolist(), "stats": {s: lstsq(t[[f"c_{s}", f"std_{s}"]].values, t[f"y_{s}"].fillna(0), t.ros_games).tolist() for s in OUT_STATS}}


def apply_stack(c, t):
    """(chance of playing, {stat: per game}) for rows of one position."""
    a = c["avail"]
    st = {s: np.clip(t[f"c_{s}"].values * w[0] + t[f"std_{s}"].values * w[1] + w[2], 0, None) for s, w in c["stats"].items()}
    return np.clip(t.p_avail.values * a[0] + t.avail_to.values * a[1] + a[2], .02, 1), st


def flags(tag):
    """(on a long-absence list, Out / Doubtful / suspended, Questionable), Sleeper's words or the league report's."""
    t = str(tag or "")
    return tuple(float(bool(re.match(p, t, re.I))) for p in ("IR|PUP|NFI", "Out|Doubtful|Sus", "Questionable"))


def chance(c, pos, avail, tag, miss, t, bye=False, again=False):
    """Step 3: his chance of playing his team's game number t from here; 0 is this week's, whose own number is Proj and not this.

    c: ros_coef.json's "tags". avail: the chance before tags. miss: team games in a row he had missed when the file was built. bye: his team has no game this
    week, so game 0 is next week's. again: he may be back this week with the tag still on (it is left over from the last game, or Sleeper projects him off IR).
    An Out, a Doubtful and a suspension share one line; a kicker (no "base" for his position) has no chance of his own before tags."""
    res, out, q = flags(tag)
    b = c["base"].get(pos)
    u = 1.0 if b is None else float(np.clip(b[0] * avail + (b[1] if q and not again else 0) + b[2], AV_LO, AV_HI))
    if not (res or out):
        return u
    if res and not again:
        j, line, cap = t + bye - max(0, c["ir_min"] - 1 + bye - miss), c["ir"], 1.0
    else:
        j, line, cap = t + (bye or again), c["out"], u
    return 0.0 if j < 1 else min(cap, line[min(j, len(line)) - 1])


# Step 3 as first filed (PLAN.md): one shift over all the games left. lab.py fits it, and port_check.py and chance()'s "base" still use it for players with no tag
def tag_X(avail, tags, left):
    """Step 3's inputs. left: his team's games still to come through Week 17, the next one included. The caller leaves old game tags out."""
    res, out, q = np.array([flags(t) for t in tags]).reshape(-1, 3).T
    left = np.asarray(left, float)
    return np.column_stack([np.asarray(avail, float), res, res * left, out, out * left, q])


def tag_avail(w, avail, tags, left):
    w = np.asarray(w, float)
    return np.clip(tag_X(avail, tags, left) @ w[:-1] + w[-1], AV_LO, AV_HI)


def pg_scale(w, ppg):
    """What to multiply a stat line by: its points a game after step 3's straight-line correction over the points before it."""
    ppg = np.asarray(ppg, float)
    return np.clip(np.clip(ppg * w[0] + w[1], .1, None) / np.maximum(ppg, .5), SCALE_LO, SCALE_HI)
