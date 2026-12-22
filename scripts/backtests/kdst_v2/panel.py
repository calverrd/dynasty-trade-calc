"""One row per offense-game from play-by-play, 1999 on: what the offense did (and so what the defense across from it did), for the K and D/ST labs. Writes LAB_DIR/kd/games.pkl.
usage: RAW_DIR=... LAB_DIR=... python3 panel.py"""
import os, sys
import numpy as np, pandas as pd
RAW, LAB = os.environ["RAW_DIR"], os.environ["LAB_DIR"]
TEAM = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}
USE = ["season", "week", "season_type", "posteam", "defteam", "play_type", "down", "ydstogo", "yardline_100", "qb_dropback", "pass_attempt", "rush_attempt", "sack", "qb_hit", "interception",
       "fumble_lost", "fumble_forced", "epa", "success", "fixed_drive", "fixed_drive_result", "field_goal_attempt", "field_goal_result", "kick_distance", "extra_point_result", "two_point_attempt",
       "passer_player_id", "kicker_player_id", "score_differential", "half_seconds_remaining", "yards_gained", "penalty", "home_team", "wp", "qtr"]


def season(y):
    p = pd.read_csv(f"{RAW}/pbp/pbp_{y}.csv.gz", usecols=lambda c: c in USE, low_memory=False); p = p[(p.season_type == "REG") & p.posteam.notna() & p.defteam.notna()].copy()
    for c in ("posteam", "defteam"): p[c] = p[c].map(lambda t: TEAM.get(t, t))
    one = lambda c: (p[c] == 1).astype(float); k = ["season", "week", "posteam", "defteam"]
    scr = p.play_type.isin(["pass", "run"]) & (p.two_point_attempt != 1)
    d = pd.DataFrame({"plays": scr.astype(float), "db": one("qb_dropback") * scr, "sk": one("sack") * scr, "hit": one("qb_hit") * scr, "it": one("interception") * scr, "fl": one("fumble_lost") * scr, "ff": one("fumble_forced") * scr,
                      "ru": one("rush_attempt") * scr, "yds": p.yards_gained.fillna(0) * scr, "epa": p.epa.fillna(0) * scr, "suc": p.success.fillna(0) * scr,
                      "pepa": p.epa.fillna(0) * scr * one("qb_dropback"), "neut": (scr & p.wp.between(.2, .8) & (p.qtr <= 3)).astype(float), "ndb": one("qb_dropback") * (scr & p.wp.between(.2, .8) & (p.qtr <= 3))})
    # kicks: attempts and makes by distance; fourth down in field-goal range (inside the 38) with the half not about to end: did they go?
    fg = p.play_type.eq("field_goal"); dist = p.kick_distance; ok = p.field_goal_result.eq("made")
    d["fga"], d["fgm"] = fg.astype(float), (fg & ok).astype(float); d["fga50"], d["fgm50"] = (fg & (dist >= 50)).astype(float), (fg & ok & (dist >= 50)).astype(float); d["fga40"] = (fg & dist.between(40, 49)).astype(float)
    d["fgm40"] = (fg & ok & dist.between(40, 49)).astype(float); d["xpa"], d["xpm"] = p.play_type.eq("extra_point").astype(float), (p.play_type.eq("extra_point") & p.extra_point_result.eq("good")).astype(float)
    f4 = (p.down == 4) & (p.yardline_100 <= 38) & (p.half_seconds_remaining > 40) & (p.qtr <= 4); d["f4"], d["go4"] = (f4 & (scr | fg | p.play_type.eq("punt"))).astype(float), (f4 & scr).astype(float); d["pun4"] = (f4 & p.play_type.eq("punt")).astype(float)
    g = pd.concat([p[k], d], axis=1).groupby(k).sum().reset_index()
    dr = p.drop_duplicates(k + ["fixed_drive"], keep="last")[k + ["fixed_drive_result"]]; best = p[scr | fg].groupby(k + ["fixed_drive"]).yardline_100.min().reset_index(); r = p.drop_duplicates(k + ["fixed_drive"], keep="last")[k + ["fixed_drive", "fixed_drive_result"]].merge(best, on=k + ["fixed_drive"], how="left")
    r = r.assign(dr=1.0, dtd=r.fixed_drive_result.eq("Touchdown").astype(float), dfg=r.fixed_drive_result.isin(["Field goal", "Missed field goal"]).astype(float), rz=(r.yardline_100 <= 20).astype(float), rztd=((r.yardline_100 <= 20) & r.fixed_drive_result.eq("Touchdown")).astype(float),
                 r38=(r.yardline_100 <= 38).astype(float), r38td=((r.yardline_100 <= 38) & r.fixed_drive_result.eq("Touchdown")).astype(float), dto=r.fixed_drive_result.isin(["Turnover", "Opp touchdown"]).astype(float))
    g = g.merge(r.groupby(k)[["dr", "dtd", "dfg", "rz", "rztd", "r38", "r38td", "dto"]].sum().reset_index(), on=k, how="left")
    qb = p[scr & (p.qb_dropback == 1) & p.passer_player_id.notna()].groupby(k + ["passer_player_id"]).agg(n=("epa", "size"), sk=("sack", "sum"), it=("interception", "sum"), e=("epa", "sum")).reset_index()
    ki = p[fg | p.play_type.eq("extra_point")].groupby(k + ["kicker_player_id"]).size().rename("n").reset_index().sort_values("n").drop_duplicates(k, keep="last")[k + ["kicker_player_id"]]
    kk = p[fg & p.kicker_player_id.notna()][["season", "week", "posteam", "kicker_player_id", "kick_distance"]].assign(made=ok[fg & p.kicker_player_id.notna()].astype(float))
    return g.merge(ki, on=k, how="left"), qb, kk


if __name__ == "__main__":
    A, Q, KK = zip(*[season(y) for y in range(1999, 2027)]); out = {"g": pd.concat(A, ignore_index=True), "qb": pd.concat(Q, ignore_index=True), "kicks": pd.concat(KK, ignore_index=True)}
    pd.to_pickle(out, f"{LAB}/kd/games.pkl"); print({k: len(v) for k, v in out.items()}); print(out["g"].groupby("season")[["db", "sk", "it", "fga", "fga50", "f4", "go4", "rz", "rztd", "dr"]].mean().round(2).to_string())
