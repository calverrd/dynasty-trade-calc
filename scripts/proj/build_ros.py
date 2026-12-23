"""Build data/ros.json: the rest-of-season numbers behind the Cheat Sheet's Rest of season view and its later weeks (Dec 22 2026, owner).

Usage: python scripts/proj/build_ros.py RAW_DIR data/ros.json      (RAW_DIR: build_proj.py's downloads: stats_<y>.csv, ep_<y>.csv, games.csv)

The model, and what it was graded on, is in ros_model.py; its weights are in ros_coef.json (scripts/backtests/ros_tags/lab.py). Each run trains it on every
finished season since 2016, reads this season through the last week in the stats and writes for each player: position, team, his chance of playing before any
injury tag, how many of his team's games in a row he has missed, and his stats a game. The page scores those stats in the league's own settings and applies the
day's injury tags (csChance in index.html), so a player ruled out on a Friday counts as out at once, without a new build. Runs in the Tuesday refresh (stats-refresh.yml), after the projections.

Nothing is written, and it exits 0, before Week 4's games are in (the model was graded from Week 4 on) and once no regular-season games are left. The output is
checked before it replaces the old file; a failed check keeps the old one and exits 1.
"""
from __future__ import annotations

import json
import math
import os
import sys
import time
import urllib.request
from datetime import datetime, timezone

import numpy as np
import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import ros_model as M  # noqa: E402

REL = "https://github.com/nflverse/nflverse-data/releases/download"
URL = {"stats": REL + "/stats_player/stats_player_week_{y}.csv", "ep": "https://github.com/ffverse/ffopportunity/releases/download/latest-data/ep_weekly_{y}.csv"}
MIN_WEEK, LAST_REG = 4, 18                     # graded at cutoffs from Week 4; the regular season's last week since 2021
# a normal week has well over these many players; no one has averaged 45 PPR points a game over a season (NUMBERS N193)
FLOORS, TOP_PPG = {"QB": 30, "RB": 60, "WR": 80, "TE": 40}, 45


def need(raw, kind, y):
    """The season's file, downloaded if build_proj.py hasn't already."""
    p = os.path.join(raw, f"{kind}_{y}.csv")
    if os.path.exists(p) and os.path.getsize(p) > 100:
        return
    for i in range(3):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL[kind].format(y=y), headers={"User-Agent": "dynasty-trade-calc-ros"}), timeout=180) as r, open(p, "wb") as f:
                f.write(r.read())
            return
        except Exception as e:  # noqa: BLE001
            if i == 2:
                raise RuntimeError(f"{kind}_{y}.csv: {e}")
            time.sleep(5 * (i + 1))


def team_clock(reg, k):
    """Each team's finished games, its last week played and its own cutoff. In the middle of a week the stats already hold Thursday's game: a team that
    hasn't played yet is still at week k-1, or its players would all read as having missed one."""
    done = pd.concat([reg[reg.home_score.notna()][["week", c]].rename(columns={c: "team"}) for c in ("home_team", "away_team")])
    todo = pd.concat([reg[reg.home_score.isna() & (reg.week <= k)][["week", c]].rename(columns={c: "team"}) for c in ("home_team", "away_team")])
    behind = todo.groupby("team").week.min()
    n, last = done.groupby("team").size(), done.groupby("team").week.max()
    weeks = done.groupby("team").week.apply(lambda s: sorted(int(w) for w in s))
    return {t: {"games": int(n[t]), "last": int(last[t]), "k": int(min(k, behind.get(t, 99) - 1)), "weeks": weeks[t]} for t in n.index}


def project(raw, season, k, coef, games):
    """One row a player: position, team, chance of playing before injury tags, stats a game."""
    df, tg = M.load(raw, range(M.FIRST, season + 1))
    models = M.fit_models(pd.concat([M.cutoff_frame(df, tg, s, c) for s in range(M.FIRST + 1, season) for c in M.CUTOFFS]))
    f = M.cutoff_frame(df, tg, season, k, LAST_REG)
    clock = team_clock(games[(games.season == season) & (games.game_type == "REG")], k)
    at = lambda key, d: f.team.map(lambda t: clock[t][key] if t in clock else d)  # noqa: E731
    f["team_games_to"] = at("games", k)
    f["avail_to"] = (f.games / f.team_games_to).clip(0, 1)
    f["played_last"] = (f.last_week >= at("last", k)).astype(float)
    f["k"], f["k0"] = at("k", k).astype(float), k
    f["gap"] = (f.k - f.last_week).clip(lower=0).astype(float)
    f["miss"] = [sum(w > lw for w in clock[t]["weeks"]) if t in clock else 0 for t, lw in zip(f.team, f.last_week)]
    out = []
    for pos, t in M.predict(models, f).groupby("position"):
        av, st = M.apply_stack(coef["stack"][pos], t)
        sc = M.pg_scale(coef["pg"][pos], M.score({s: st[s] for s in M.PPR}))
        out.append(pd.DataFrame({"pid": t.pid.values, "pos": pos, "team": t.team.values, "avail": av, "miss": f.loc[t.index, "miss"].values, **{s: st[s] * sc for s in M.OUT_STATS}}))
    return pd.concat(out)


def problems(doc):
    errs, count = [], {}
    for sid, p in doc["players"].items():
        count[p["pos"]] = count.get(p["pos"], 0) + 1
        if len(p["pg"]) != len(doc["stats"]) or any(not isinstance(v, (int, float)) or math.isnan(v) or v < 0 for v in p["pg"]):
            errs.append(f"{sid}: bad stat line")
        elif M.score(dict(zip(doc["stats"], p["pg"]))) > TOP_PPG:
            errs.append(f"{sid}: {M.score(dict(zip(doc['stats'], p['pg']))):.1f} PPR points a game")
        if not 0 < p["avail"] <= 1:
            errs.append(f"{sid}: chance of playing {p['avail']}")
        if not isinstance(p.get("miss"), int) or not 0 <= p["miss"] <= LAST_REG:
            errs.append(f"{sid}: games missed {p.get('miss')}")
    errs += [f"only {count.get(p, 0)} {p}s" for p, n in FLOORS.items() if count.get(p, 0) < n]
    c = doc["inj"]
    if set(c.get("base", {})) != set(M.POS) or any(len(w) != 3 for w in c["base"].values()) or any(not c.get(q) or not all(0 < v <= 1 for v in c[q]) for q in ("out", "ir")) or not c.get("ir_min"):
        errs.append("injury numbers missing")
    return errs


def main() -> int:
    raw, out = sys.argv[1], sys.argv[2]
    coef = json.load(open(os.path.join(HERE, "ros_coef.json")))
    games = pd.read_csv(os.path.join(raw, "games.csv"), low_memory=False)
    reg = games[games.game_type == "REG"]
    season = int(reg[reg.home_score.notna()].season.max())
    left = reg[(reg.season == season) & reg.home_score.isna()]
    if left.empty:
        print(f"{season}: no regular-season games left, nothing to project")
        return 0
    for y in range(M.FIRST, season + 1):
        need(raw, "stats", y)
        need(raw, "ep", y)
    cur = pd.read_csv(os.path.join(raw, f"stats_{season}.csv"), usecols=["season_type", "week"])
    k = int(cur[cur.season_type == "REG"].week.max())
    if k < MIN_WEEK:
        print(f"{season} Week {k}: the model starts once Week {MIN_WEEK} is in")
        return 0
    # nflverse id -> Sleeper id: as the Stats tab has them (data/stats/<season>.json, built just before this in the refresh), then the depth charts'
    data = os.path.dirname(out)
    ids = {g: p["sl"] for g, p in json.load(open(os.path.join(data, "stats", f"{season}.json")))["players"].items() if p.get("sl")}
    try:
        for rows in json.load(open(os.path.join(data, "depth-chart.json")))["teams"].values():
            for r in rows:
                if r[5]:
                    ids.setdefault(r[5], r[0])
    except (OSError, KeyError, ValueError, IndexError) as e:
        print(f"depth charts not read for ids ({e})")
    p = project(raw, season, k, coef, games)
    doc = {"updated": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%MZ"), "season": season, "through": k, "stats": M.OUT_STATS,
           "inj": coef["tags"], "players": {}}
    skipped = []
    for r in p.sort_values(["pos", "pid"]).itertuples():
        sid = ids.get(r.pid)
        if not sid:
            skipped.append(r.pid)
            continue
        doc["players"][str(sid)] = {"pos": r.pos, "team": r.team, "avail": round(float(r.avail), 3), "miss": int(r.miss), "pg": [round(float(getattr(r, s)), 3) for s in M.OUT_STATS]}
    errs = problems(doc)
    if errs:
        print(f"::error::{out} not written: " + "; ".join(errs[:10]))
        return 1
    with open(out + ".tmp", "w") as fh:
        json.dump(doc, fh, separators=(",", ":"))
    os.replace(out + ".tmp", out)
    print(f"{out}: {season} after Week {k}, {len(doc['players'])} players ({len(skipped)} without a Sleeper id left out)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
