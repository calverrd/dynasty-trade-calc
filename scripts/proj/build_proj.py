#!/usr/bin/env python3
"""Weekly player projections -> data/proj.json

Our half of the site's weekly projection. The page blends it with Sleeper's own projection (fetched live) in each
league's scoring. Backtest (scripts/proj/README.md): on 2026 weeks 1-12, the blend averaged a 4.65 PPR-point miss
per player-week vs Sleeper 4.70, ours 4.81, a shrunk average 4.96.

Model: per position (TEs trained with every position, which helped them), 50/50 ridge + gradient boosting on
leak-free features from games before the target week:
  past scoring (last game, last 3 / 4, season to date, prior season, recency-weighted across seasons, xFP),
  usage (snap %, target / carry / air-yard share), Vegas (implied team total, opponent implied total, spread,
  game total), opponent points allowed to the position, teammates out (vacated target / carry share), and the
  player's own Questionable tag.
Targets: PPR points; for QBs also 6-point passing TD scoring.

Usage: python scripts/proj/build_proj.py RAW_DIR data/proj.json   (downloads nflverse files into RAW_DIR)
"""
from __future__ import annotations

import json
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

RAW, OUT = sys.argv[1], sys.argv[2]
REL = "https://github.com/nflverse/nflverse-data/releases/download"
URL = {
    "stats": lambda y: f"{REL}/stats_player/stats_player_week_{y}.csv",
    "snaps": lambda y: f"{REL}/snap_counts/snap_counts_{y}.csv",
    "ep": lambda y: f"https://github.com/ffverse/ffopportunity/releases/download/latest-data/ep_weekly_{y}.csv",
    "inj": lambda y: f"{REL}/injuries/injuries_{y}.csv",
}
GAMES_URL = f"{REL}/schedules/games.csv"
IDS_URL = "https://raw.githubusercontent.com/dynastyprocess/data/master/files/db_playerids.csv"
POS = ["QB", "RB", "WR", "TE"]
FIRST_TRAIN = 2020
POS_PRIOR = {"QB": 15.5, "RB": 8.5, "WR": 8.5, "TE": 6.5}
BLEND = {"QB": 0.6, "RB": 0.25, "WR": 0.3, "TE": 0.45}   # our share of the blend (rest = Sleeper), fit on 2025
os.makedirs(RAW, exist_ok=True)


def get(url, name, optional=False, fresh=False):
    path = os.path.join(RAW, name)
    if os.path.exists(path) and os.path.getsize(path) > 100 and not fresh:
        return path
    for a in range(4):
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "dynasty-trade-calc-proj"})
            with urllib.request.urlopen(req, timeout=180) as r, open(path, "wb") as f:
                f.write(r.read())
            return path
        except Exception as e:  # noqa: BLE001
            if a == 3:
                if optional:
                    print(f"  [skip] {name}: {e}")
                    return None
                raise
            time.sleep(5 * (a + 1))


def read(kind, y, cur):
    p = get(URL[kind](y), f"{kind}_{y}.csv", optional=True, fresh=(y == cur))
    if not p:
        return None
    d = pd.read_csv(p, low_memory=False)
    return d if len(d) else None


def num(df, cols):
    for c in cols:
        if c in df.columns:
            return pd.to_numeric(df[c], errors="coerce").fillna(0.0)
    return pd.Series(0.0, index=df.index)


def main():
    games = pd.read_csv(get(GAMES_URL, "games.csv", fresh=True), low_memory=False)
    games = games[games.game_type == "REG"].copy()
    cur = int(games.season.max())
    g_cur = games[games.season == cur]
    unplayed = g_cur[g_cur.home_score.isna()]
    if unplayed.empty:
        print("Regular season over; nothing to project.")
        return
    wk = int(unplayed.week.min())
    todo = unplayed[unplayed.week == wk]
    teams_todo = set(todo.home_team) | set(todo.away_team)
    seasons = list(range(FIRST_TRAIN - 1, cur + 1))
    print(f"Projecting {cur} week {wk} ({len(todo)} games not yet played)")

    stats = pd.concat([d for y in seasons if (d := read("stats", y, cur)) is not None], ignore_index=True)
    if "season_type" in stats.columns:
        stats = stats[stats.season_type == "REG"]
    stats = stats[stats.position.isin(POS)].copy()
    tcol = next(c for c in ["team", "recent_team"] if c in stats.columns)
    stats["team"] = stats[tcol].astype(str)
    stats = stats[~((stats.season == cur) & (stats.week >= wk))]   # partial target-week rows (Thursday games) out
    s = stats
    s["pass_yd"] = num(s, ["passing_yards"]); s["pass_td"] = num(s, ["passing_tds"])
    s["pass_int"] = num(s, ["passing_interceptions", "interceptions"]); s["attempts"] = num(s, ["attempts"])
    s["carries"] = num(s, ["carries"]); s["rush_yd"] = num(s, ["rushing_yards"]); s["rush_td"] = num(s, ["rushing_tds"])
    s["targets"] = num(s, ["targets"]); s["air_yards"] = num(s, ["receiving_air_yards"])
    s["target_share"] = num(s, ["target_share"]); s["wopr"] = num(s, ["wopr"])
    s["fl"] = num(s, ["rushing_fumbles_lost"]) + num(s, ["receiving_fumbles_lost"]) + num(s, ["sack_fumbles_lost"])
    s["ppr"] = num(s, ["fantasy_points_ppr"])
    s["qb6"] = s.pass_yd * 0.04 + s.pass_td * 6 - s.pass_int * 4 + s.rush_yd * 0.1 + s.rush_td * 6 - s.fl * 2
    s["fut"] = 0

    # target-week rows: everyone who played in the last 4 weeks for a team that still plays this week
    recent = s[(s.season == cur) & (s.week >= wk - 4)].sort_values("week").groupby("player_id").tail(1)
    if wk <= 2:   # early season: last season's players too
        prev = s[s.season == cur - 1].sort_values("week").groupby("player_id").tail(1)
        recent = pd.concat([recent, prev[~prev.player_id.isin(recent.player_id)]])
    fut = recent[["player_id", "player_display_name", "position", "team"]].copy() if "player_display_name" in recent else recent[["player_id", "position", "team"]].copy()
    fut = fut[fut.team.isin(teams_todo)]
    fut["season"], fut["week"], fut["fut"] = cur, wk, 1
    df = pd.concat([s, fut], ignore_index=True)
    for c in ["pass_yd", "pass_td", "pass_int", "attempts", "carries", "rush_yd", "rush_td", "targets", "air_yards",
              "target_share", "wopr", "fl"]:
        df[c] = df[c].fillna(0.0)
    df["season"] = df.season.astype(int); df["week"] = df.week.astype(int); df["player_id"] = df.player_id.astype(str)

    # xFP
    ep = [d for y in seasons if (d := read("ep", y, cur)) is not None]
    if ep:
        ep = pd.concat(ep, ignore_index=True)
        xc = "total_fantasy_points_exp" if "total_fantasy_points_exp" in ep.columns else None
        ep["xfp"] = pd.to_numeric(ep[xc], errors="coerce") if xc else 0.0
        ep = ep[["season", "week", "player_id", "xfp"]].dropna(subset=["player_id"])
        ep["season"] = pd.to_numeric(ep.season).astype(int); ep["week"] = pd.to_numeric(ep.week).astype(int)
        ep["player_id"] = ep.player_id.astype(str)
        df = df.merge(ep.drop_duplicates(["season", "week", "player_id"]), on=["season", "week", "player_id"], how="left")
    else:
        df["xfp"] = np.nan
    df["xfp"] = df.xfp.fillna(df.ppr)

    # schedule / Vegas
    sc = games[games.season.isin(seasons)]
    hm = pd.DataFrame({"season": sc.season, "week": sc.week, "team": sc.home_team, "opp": sc.away_team,
                       "is_home": 1.0, "team_spread": sc.spread_line, "total_line": sc.total_line, "roof": sc.roof})
    aw = pd.DataFrame({"season": sc.season, "week": sc.week, "team": sc.away_team, "opp": sc.home_team,
                       "is_home": 0.0, "team_spread": -sc.spread_line, "total_line": sc.total_line, "roof": sc.roof})
    ts = pd.concat([hm, aw]).drop_duplicates(["season", "week", "team"])
    ts["is_dome"] = ts.roof.isin(["dome", "closed"]).astype(float)
    ts["implied_team_total"] = (ts.total_line + ts.team_spread) / 2
    ts["opp_implied"] = ts.total_line - ts.implied_team_total
    df = df.merge(ts.drop(columns="roof"), on=["season", "week", "team"], how="left")

    # snaps
    ids = pd.read_csv(get(IDS_URL, "db_playerids.csv", fresh=os.environ.get("PROJ_LOCAL_IDS") is None), low_memory=False)
    pfr = ids[["pfr_id", "gsis_id"]].dropna().drop_duplicates("pfr_id")
    sn = [d for y in seasons if (d := read("snaps", y, cur)) is not None]
    sn = pd.concat(sn, ignore_index=True)
    sn = sn[sn.game_type == "REG"].merge(pfr, left_on="pfr_player_id", right_on="pfr_id")
    sn = sn.groupby(["season", "week", "gsis_id"], as_index=False)["offense_pct"].max().rename(columns={"gsis_id": "player_id"})
    df = df.merge(sn, on=["season", "week", "player_id"], how="left")
    df["snap"] = df.offense_pct.fillna(0.0)

    tc = df.groupby(["season", "week", "team"])["carries"].transform("sum").replace(0, np.nan)
    df["carry_share"] = (df.carries / tc).fillna(0.0)
    ta = df.groupby(["season", "week", "team"])["air_yards"].transform(lambda x: x.clip(lower=0).sum()).replace(0, np.nan)
    df["ay_share"] = (df.air_yards.clip(lower=0) / ta).fillna(0.0)

    df = df.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
    py = df[df.fut == 0].groupby(["player_id", "season"], as_index=False).agg(
        prior_yr_ppr=("ppr", "mean"), prior_yr_xfp=("xfp", "mean"), prior_yr_games=("week", "count"))
    py["season"] += 1
    df = df.merge(py, on=["player_id", "season"], how="left")
    g = df.groupby(["player_id", "season"], sort=False)
    df["games_played_std"] = g.cumcount()
    key = [df.player_id, df.season]
    for c in ["ppr", "xfp", "targets", "target_share", "carries", "carry_share", "attempts", "air_yards", "wopr",
              "qb6", "snap", "ay_share"]:
        sh = g[c].shift(1)
        df[f"{c}_l4"] = sh.groupby(key).transform(lambda x: x.rolling(4, min_periods=1).mean())
        df[f"{c}_std"] = sh.groupby(key).transform(lambda x: x.expanding(min_periods=1).mean())
        df[f"{c}_l3"] = sh.groupby(key).transform(lambda x: x.rolling(3, min_periods=1).mean())
        df[f"{c}_ew"] = df.groupby("player_id")[c].transform(lambda x: x.shift(1).ewm(halflife=4, min_periods=1).mean())
    pg = df.groupby("player_id", sort=False)
    df["ppr_career_l6"] = pg["ppr"].shift(1).groupby(df.player_id).transform(lambda x: x.rolling(6, min_periods=1).mean())
    df["xfp_career_l6"] = pg["xfp"].shift(1).groupby(df.player_id).transform(lambda x: x.rolling(6, min_periods=1).mean())
    df["last_ppr"] = g["ppr"].shift(1)
    prior = df.position.map(POS_PRIOR).fillna(8.0)
    anchor = df.prior_yr_ppr.fillna(prior)
    w = df.games_played_std / (df.games_played_std + 4.0)
    df["baseline_ppr"] = w * df.ppr_std.fillna(anchor) + (1 - w) * anchor

    # opponent points allowed to the position, before this week (shrunk)
    ow = df[df.fut == 0].groupby(["season", "week", "opp", "position"], as_index=False)["ppr"].sum()
    lg = ow.groupby(["season", "week", "position"])["ppr"].transform("mean")
    ow["raw"] = ow.ppr - lg
    ow = ow.sort_values(["season", "opp", "position", "week"])
    og = ow.groupby(["season", "opp", "position"], sort=False)
    ow["n"] = og.cumcount() + 1
    ow["cum"] = og["raw"].cumsum()
    # edge known going into the NEXT game: cum through this week / (n + 4); carried forward by merge_asof
    ow["sched_edge"] = ow.cum / (ow.n + 4.0)
    q = df[["season", "week", "opp", "position"]].drop_duplicates().dropna()
    q = q.sort_values("week")
    ow2 = ow[["season", "week", "opp", "position", "sched_edge"]].sort_values("week")
    ow2 = ow2.assign(week=ow2.week + 0.5)   # strictly before
    m = pd.merge_asof(q.assign(week=q.week.astype(float)), ow2, on="week", by=["season", "opp", "position"], direction="backward")
    m["week"] = m.week.astype(int)
    df = df.merge(m, on=["season", "week", "opp", "position"], how="left")
    df["sched_edge"] = df.sched_edge.fillna(0.0)

    # injuries: teammates Out/Doubtful (their season shares), own Questionable
    inj = [d for y in seasons if (d := read("inj", y, cur)) is not None]
    df["vacated_target_share"] = 0.0; df["vacated_carry_share"] = 0.0; df["questionable"] = 0.0
    if inj:
        inj = pd.concat(inj, ignore_index=True)
        inj = inj.dropna(subset=["season", "week", "gsis_id"])
        inj["season"] = pd.to_numeric(inj.season).astype(int); inj["week"] = pd.to_numeric(inj.week).astype(int)
        inj["player_id"] = inj.gsis_id.astype(str)
        out = inj[inj.report_status.isin(["Out", "Doubtful"])][["season", "week", "player_id"]].drop_duplicates()
        # his latest real game before that week; only teammates who played in the last 3 weeks count (a player out
        # longer has had his targets absorbed into teammates' recent shares already; tested: MAE -0.003, n.s.)
        hist = df[df.fut == 0][["season", "week", "player_id", "team", "target_share_std", "carry_share_std"]].assign(lastw=lambda x: x.week).sort_values("week")
        iv = pd.merge_asof(out.sort_values("week"), hist, on="week", by=["season", "player_id"], direction="backward").dropna(subset=["team"])
        iv = iv[iv.week - iv.lastw <= 3]
        vac = iv.groupby(["season", "week", "team"], as_index=False)[["target_share_std", "carry_share_std"]].sum()
        vac.columns = ["season", "week", "team", "vts", "vcs"]
        df = df.merge(vac, on=["season", "week", "team"], how="left")
        df["vacated_target_share"] = df.vts.fillna(0.0); df["vacated_carry_share"] = df.vcs.fillna(0.0)
        qq = inj.assign(q=(inj.report_status == "Questionable").astype(float)).groupby(["season", "week", "player_id"], as_index=False)["q"].max()
        df = df.merge(qq, on=["season", "week", "player_id"], how="left")
        df["questionable"] = df.q.fillna(0.0)
        # anyone ruled Out / Doubtful for the target week gets no projection
        out_now = set(out[(out.season == cur) & (out.week == wk)].player_id)
        df = df[~((df.fut == 1) & df.player_id.isin(out_now))]

    F = ["baseline_ppr", "ppr_l4", "ppr_std", "ppr_career_l6", "xfp_l4", "xfp_std", "xfp_career_l6", "prior_yr_ppr",
         "prior_yr_xfp", "prior_yr_games", "games_played_std", "targets_l4", "targets_std", "target_share_l4",
         "target_share_std", "carries_l4", "carries_std", "carry_share_l4", "attempts_l4", "air_yards_l4", "wopr_l4",
         "implied_team_total", "team_spread", "total_line", "is_home", "is_dome", "sched_edge",
         "vacated_target_share", "vacated_carry_share",
         "snap_l3", "snap_l4", "snap_std", "ay_share_l4", "ay_share_std", "ppr_l3", "xfp_l3", "ppr_ew", "xfp_ew",
         "snap_ew", "target_share_ew", "carry_share_ew", "ay_share_ew", "last_ppr", "opp_implied", "questionable"]
    for p in ["QB", "RB", "WR"]:
        df[f"is{p}"] = (df.position == p).astype(float)
    played = (df.attempts + df.carries + df.targets > 0) | (df.ppr != 0)
    train = df[(df.fut == 0) & played & df.implied_team_total.notna() & (df.season >= FIRST_TRAIN)]
    test = df[(df.fut == 1) & df.implied_team_total.notna()].copy()

    def fit(tr, te, feats, y):
        r = make_pipeline(SimpleImputer(strategy="median"), StandardScaler(), Ridge(alpha=50.0))
        h = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.04, max_iter=300, min_samples_leaf=40,
                                          l2_regularization=5.0, random_state=42)
        r.fit(tr[feats], tr[y]); h.fit(tr[feats], tr[y])
        return 0.5 * r.predict(te[feats]) + 0.5 * h.predict(te[feats])

    test["proj"] = np.nan; test["proj6"] = np.nan
    for p in POS:
        te = test.position == p
        if not te.any():
            continue
        if p == "TE":
            test.loc[te, "proj"] = fit(train, test[te], F + ["isQB", "isRB", "isWR"], "ppr")
        else:
            tr = train[train.position == p]
            test.loc[te, "proj"] = fit(tr, test[te], F, "ppr")
            if p == "QB":
                test.loc[te, "proj6"] = fit(tr, test[te], F, "qb6")
    test["proj"] = test.proj.clip(lower=0)

    sl = ids[["gsis_id", "sleeper_id"]].dropna().drop_duplicates("gsis_id")
    sl["sleeper_id"] = pd.to_numeric(sl.sleeper_id, errors="coerce").dropna().astype(int).astype(str)
    test = test.merge(sl, left_on="player_id", right_on="gsis_id", how="left")
    P = {}
    for r in test.itertuples():
        if not isinstance(r.sleeper_id, str):
            continue
        v = [round(float(r.proj), 2)]
        if r.position == "QB" and pd.notna(r.proj6):
            v.append(round(float(r.proj6), 2))
        P[r.sleeper_id] = v
    doc = {"season": cur, "week": wk, "built": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"),
           "blend": BLEND, "teams": sorted(teams_todo),   # teams still to play this week (others' players are locked)
           "note": "ours: [PPR, QB 6-pt-TD points]; the page blends with Sleeper's projection",
           "p": P}
    if len(P) < 150:
        # late in the week (Sunday night, Monday) only a few teams are left: that is normal, not a failure. Keep the file
        # from earlier in the week and let the rest of the workflow run (scorecards, Year 2 odds). 9+ players a team is
        # what a healthy run produces (57 for 4 teams on Dec 6 2026); fewer than that, or many teams left, is a real problem
        if len(teams_todo) <= 8 and len(P) >= 9 * len(teams_todo):
            print(f"Only {len(teams_todo)} teams left this week ({len(P)} players); keeping the existing file.")
            sys.exit(0)
        print(f"Only {len(P)} players projected for {len(teams_todo)} teams; not writing.")
        sys.exit(1)
    with open(OUT, "w") as f:
        json.dump(doc, f, separators=(",", ":"), allow_nan=False)
    # line snapshot for this run (closing lines vs run-day lines, checked next offseason)
    log = os.path.join(os.path.dirname(OUT), "lines-log.csv")
    snap = todo[["season", "week", "home_team", "away_team", "spread_line", "total_line"]].copy()
    snap.insert(0, "run", doc["built"])
    snap.to_csv(log, mode="a", header=not os.path.exists(log), index=False)
    print(f"Wrote {OUT}: {len(P)} players, {cur} week {wk}")
    snapshot(doc, todo)


SLEEPER = "https://api.sleeper.com/projections/nfl/{s}/{w}?season_type=regular&position[]=QB&position[]=RB&position[]=WR&position[]=TE"
QB6 = {"pass_yd": 0.04, "pass_td": 6, "pass_int": -4, "rush_yd": 0.1, "rush_td": 6, "fum_lost": -2}
TEAM_FIX = {"LAR": "LA"}   # Sleeper code -> nflverse code


def snapshot(doc, todo):
    """Freeze this run's projections for the live scorecard (scripts/proj/scorecard.py): ours + Sleeper's projection
    and injury status per player, appended to data/projlog/<season>-w<week>.json. The scorecard grades each team
    from its last snapshot before kickoff, and the week's first snapshot separately (weekday vs closing lines)."""
    try:
        req = urllib.request.Request(SLEEPER.format(s=doc["season"], w=doc["week"]), headers={"User-Agent": "dynasty-trade-calc-proj"})
        with urllib.request.urlopen(req, timeout=120) as r:
            sl = json.loads(r.read())
    except Exception as e:  # noqa: BLE001
        print(f"  Sleeper projections not available ({e}); snapshot has ours only")
        sl = []
    S = {}
    for x in sl if isinstance(sl, list) else []:
        st, pl = x.get("stats") or {}, x.get("player") or {}
        if x.get("player_id") and st.get("pts_ppr") is not None:
            q6 = sum(v * float(st.get(k) or 0) for k, v in QB6.items())
            S[str(x["player_id"])] = [round(float(st["pts_ppr"]), 2), round(q6, 2) if pl.get("position") == "QB" else None,
                                      pl.get("injury_status") or "", TEAM_FIX.get(x.get("team") or "", x.get("team") or ""), pl.get("position") or ""]
    rows = {}
    for sid in set(doc["p"]) | set(S):
        o = doc["p"].get(sid) or [None]
        s_ = S.get(sid) or [None, None, "", "", ""]
        rows[sid] = [o[0], o[1] if len(o) > 1 else None, s_[0], s_[1], s_[2], s_[3], s_[4]]
    d = os.path.join(os.path.dirname(OUT), "projlog")
    os.makedirs(d, exist_ok=True)
    f = os.path.join(d, f"{doc['season']}-w{doc['week']:02d}.json")
    log = json.load(open(f)) if os.path.exists(f) else {"season": doc["season"], "week": doc["week"], "blend": doc["blend"],
                                                          "fields": ["ours_ppr", "ours_qb6", "sleeper_ppr", "sleeper_qb6", "status", "team", "pos"], "snaps": []}
    log["snaps"].append({"run": doc["built"], "teams": doc["teams"], "p": rows})
    with open(f, "w") as fh:
        json.dump(log, fh, separators=(",", ":"), allow_nan=False)
    print(f"  snapshot {doc['built']}: {len(rows)} players ({len(S)} with Sleeper) -> {f}")


if __name__ == "__main__":
    main()
