#!/usr/bin/env python3
"""Rebuild exact role_v3 frame (2013-2026 REG, onfield RB/WR/TE) from cached /home/antigravity/dec22_raw/
plus extra raw-volume, per-snap, trade-reset, and team-environment columns (strictly causal per game w).
Also runs Step 0 baseline parity check on 2013-2019 LOSO ONLY (2020-2025 & 2026 untouched!)."""
import os, warnings
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge

warnings.filterwarnings("ignore")
RAW = "/home/antigravity/dec22_raw"
OUT = os.path.dirname(os.path.abspath(__file__))
FIX = {"OAK": "LV", "SD": "LAC", "STL": "LA", "LAR": "LA"}

# 1. Load weekly stats 2012-2026 (REG) — 2012 only used for 2013 prior-year py_ppg (stat rows)
stat_dfs = []
for y in range(2012, 2027):
    p = f"{RAW}/stats_{y}.csv"
    df = pd.read_csv(p, low_memory=False)
    tm_col = "team" if "team" in df.columns else "recent_team"
    need = [
        "player_id", "season", "week", "season_type", "position", tm_col,
        "opponent_team", "attempts", "sacks_suffered", "carries", "targets",
        "receptions", "receiving_yards", "receiving_tds", "rushing_yards",
        "rushing_tds", "receiving_air_yards", "target_share", "air_yards_share",
        "fantasy_points_ppr",
    ]
    # handle naming variants
    if "receiving_air_yards" not in df.columns and "air_yards" in df.columns:
        df["receiving_air_yards"] = df["air_yards"]
    if "sacks_suffered" not in df.columns and "sacks" in df.columns:
        df["sacks_suffered"] = df["sacks"]
    for c in need:
        if c not in df.columns:
            df[c] = np.nan
    df = df[need].rename(columns={tm_col: "team", "receiving_air_yards": "air_yards", "fantasy_points_ppr": "ppr"})
    df = df[df.season_type == "REG"].drop_duplicates(["player_id", "season", "week"])
    stat_dfs.append(df)

S_all = pd.concat(stat_dfs, ignore_index=True)
S_all["team"] = S_all.team.replace(FIX)
for c in ["attempts", "sacks_suffered", "carries", "targets", "receptions", "receiving_yards", "receiving_tds", "rushing_yards", "rushing_tds", "air_yards", "target_share", "air_yards_share", "ppr"]:
    S_all[c] = pd.to_numeric(S_all[c], errors="coerce").fillna(0.0)
S_all["player_id"] = S_all.player_id.astype(object)

# Team game-level totals from ALL positions (QB/RB/WR/TE/etc.) — strictly box score of game (season, week, team)
tm_game = S_all[S_all.season >= 2013].groupby(["season", "week", "team"], as_index=False).agg(
    tm_att=("attempts", "sum"),
    tm_sacks=("sacks_suffered", "sum"),
    tm_car=("carries", "sum"),
    tm_tgt=("targets", "sum"),
    tm_rec=("receptions", "sum"),
    tm_ay=("air_yards", lambda x: x.clip(lower=0).sum()),
    tm_ppr=("ppr", "sum"),
)
tm_game["tm_plays"] = tm_game.tm_att + tm_game.tm_sacks + tm_game.tm_car
tm_game["tm_pass_rate"] = np.where(tm_game.tm_plays > 0, (tm_game.tm_att + tm_game.tm_sacks) / tm_game.tm_plays, 0.0)

# Merge carry_share & exact air_yards_share (matching build_proj.py:320-323)
S_all = S_all.merge(
    tm_game[["season", "week", "team", "tm_car", "tm_ay"]],
    on=["season", "week", "team"], how="left"
)
# Also fill 2012 tm_car for completeness (not used for snaps)
S_all["carry_share"] = np.where(S_all.tm_car > 0, S_all.carries / S_all.tm_car, 0.0)
S_all["ay_pos"] = S_all.air_yards.clip(lower=0)

# Keep only 2013-2026 for main frame
S13 = S_all[S_all.season >= 2013].copy()

# 2. Load snap counts 2013-2026 (exact xframe.py logic)
ids = pd.read_csv(f"{RAW}/db_playerids.csv", low_memory=False).dropna(subset=["pfr_id", "gsis_id"]).drop_duplicates("pfr_id")
pl_id = pd.read_csv(f"{RAW}/players.csv", low_memory=False).dropna(subset=["pfr_id", "gsis_id"]).drop_duplicates("pfr_id")
pfr_map = {**dict(zip(pl_id.pfr_id, pl_id.gsis_id)), **dict(zip(ids.pfr_id, ids.gsis_id))}

sn_dfs = []
for y in range(2013, 2027):
    sn = pd.read_csv(f"{RAW}/snaps_{y}.csv", low_memory=False)
    sn = sn[(sn.game_type == "REG") & (pd.to_numeric(sn.offense_snaps, errors="coerce") > 0)].copy()
    sn["player_id"] = sn.pfr_player_id.map(pfr_map).astype(object)
    sn["offense_snaps"] = pd.to_numeric(sn.offense_snaps, errors="coerce").fillna(0.0)
    sn["offense_pct"] = pd.to_numeric(sn.offense_pct, errors="coerce").fillna(0.0)
    sn_dfs.append(sn[["player_id", "season", "week", "team", "offense_pct", "offense_snaps"]])
SN = pd.concat(sn_dfs, ignore_index=True)

ps_pos = S13.groupby(["player_id", "season"]).position.last().to_dict()
pa_pos = S13.groupby("player_id").position.last().to_dict()
SN["position"] = [ps_pos.get((a, y)) or pa_pos.get(a) for a, y in zip(SN.player_id, SN.season)]
SN = SN.dropna(subset=["player_id", "position"]).drop_duplicates(["player_id", "season", "week"])
SN["team"] = SN.team.replace(FIX)

# 3. Outer join stat rows + snap rows (exact xframe.py lines 42-47)
stat_cols = ["player_id", "season", "week", "team", "position", "ppr", "attempts", "carries", "targets", "receptions", "air_yards", "ay_pos", "target_share", "air_yards_share", "carry_share", "rushing_yards", "receiving_yards", "rushing_tds", "receiving_tds"]
X = S13[stat_cols].assign(has_stat=1).merge(
    SN.rename(columns={"team": "tm2", "position": "pos2"}),
    on=["player_id", "season", "week"], how="outer"
)
X["has_stat"] = X.has_stat.fillna(0).astype(int)
X["team"] = X.team.fillna(X.tm2)
X["position"] = X.position.fillna(X.pos2)
X = X.drop(columns=["tm2", "pos2"])
X = X[X.position.isin(["RB", "WR", "TE"])].copy()

for c in ["ppr", "attempts", "carries", "targets", "receptions", "air_yards", "ay_pos", "target_share", "air_yards_share", "carry_share", "offense_pct", "offense_snaps", "rushing_yards", "receiving_yards", "rushing_tds", "receiving_tds"]:
    X[c] = X[c].fillna(0.0)
X["touch"] = (X.attempts + X.carries + X.targets > 0) | (X.ppr != 0)
X["onfield"] = (X.offense_snaps > 0) | X.touch
X = X[X.onfield].copy()

# Match role_build.py variable names
X["snpp"] = X.offense_pct * 100.0
X["tsh"] = X.target_share
X["aysh"] = X.air_yards_share
X["rsh"] = X.carry_share

# Attach team box-score stats for each player's game (season, week, team) — known AFTER game w finishes!
X = X.merge(tm_game, on=["season", "week", "team"], how="left")
# Also compute strictly causal team expanding/L4 stats through week w (on team's own schedule, deduped!)
tg = tm_game.sort_values(["team", "season", "week"]).copy()
gg = tg.groupby(["team", "season"], sort=False)
for c in ["tm_plays", "tm_att", "tm_car", "tm_tgt", "tm_ppr", "tm_pass_rate"]:
    tg[f"{c}_4"] = gg[c].transform(lambda x: x.rolling(4, min_periods=1).mean())
    tg[f"{c}_s"] = gg[c].transform(lambda x: x.expanding().mean())
X = X.merge(
    tg[["season", "week", "team"] + [f"{c}_{h}" for c in ["tm_plays", "tm_att", "tm_car", "tm_tgt", "tm_ppr", "tm_pass_rate"] for h in ("4", "s")]],
    on=["season", "week", "team"], how="left"
)

# Attach games.csv total_line/implied (just for checking if needed, NOT used in US3/RF3)
games = pd.read_csv(f"{RAW}/games.csv", low_memory=False)
games = games[games.game_type == "REG"].copy()
games["home_team"] = games.home_team.replace(FIX)
games["away_team"] = games.away_team.replace(FIX)
gh = pd.DataFrame({"season": games.season, "week": games.week, "team": games.home_team, "imp": (games.total_line + games.spread_line) / 2.0})
ga = pd.DataFrame({"season": games.season, "week": games.week, "team": games.away_team, "imp": (games.total_line - games.spread_line) / 2.0})
g_imp = pd.concat([gh, ga]).drop_duplicates(["season", "week", "team"])
X = X.merge(g_imp, on=["season", "week", "team"], how="left")

# Exact role_build.py windows
A = X.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
g = A.groupby(["player_id", "season"], sort=False)
A["n"] = g.cumcount() + 1
A["N"] = g.week.transform("size")

IN = ["snpp", "rsh", "tsh", "aysh", "ppr"]
for c in IN + ["carries", "targets", "receptions", "ay_pos", "air_yards", "offense_snaps"]:
    A[f"{c}_4"] = g[c].transform(lambda x: x.rolling(4, min_periods=1).mean())
    A[f"{c}_s"] = g[c].transform(lambda x: x.expanding().mean())
A["snpp_2"] = g.snpp.transform(lambda x: x.rolling(2, min_periods=1).mean())
A["tsh_2"] = g.tsh.transform(lambda x: x.rolling(2, min_periods=1).mean())
A["rsh_2"] = g.rsh.transform(lambda x: x.rolling(2, min_periods=1).mean())

# Target: mean PPR over next 1-4 onfield games that season
f = np.column_stack([g.ppr.shift(-k).values for k in (1, 2, 3, 4)])
cnt = np.isfinite(f).sum(1)
A["nf"] = cnt
A["nxt"] = np.where(cnt > 0, np.nansum(f, 1) / np.maximum(cnt, 1), np.nan)

# Exact live formula from role_build.py
UW = {"RB": (1.6999, [0.03253, 6.84395, 12.65552, 0.15887, 0.33757]),
      "WR": (0.6621, [0.03233, 13.87153, 21.65826, -1.26954, 0.33745]),
      "TE": (0.4853, [0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}
W2 = {"RB": (0.4047, 0.6311, -0.1918), "WR": (0.2547, 0.7902, -0.3386), "TE": (0.3579, 0.7084, -0.341)}
def v1(s):
    b0 = A.position.map(lambda p: UW[p][0])
    return b0 + sum(A.position.map(lambda p, i=i: UW[p][1][i]) * A[f"{c}_{s}"] for i, c in enumerate(IN))
A["v4"] = v1("4"); A["vs"] = v1("s")
a_w, b_w, c_w = [A.position.map(lambda p, i=i: W2[p][i]) for i in range(3)]
A["live"] = (c_w + a_w * A.v4 + b_w * A.vs).clip(lower=0)
A["old_pop"] = (A.N >= 8) & (A.n >= 4) & (A.nf == 4)

# Prior year (py_ppg, py_g) — for 2014+ uses onfield games; for 2013 uses 2012 stat rows (no snaps in 2012)
ps_on = A.groupby(["player_id", "season"], as_index=False).agg(py_ppg=("ppr", "mean"), py_g=("ppr", "size"), py_snp=("snpp", "mean"))
ps_on["season"] += 1
s12 = S_all[S_all.season == 2012].groupby(["player_id", "season"], as_index=False).agg(py_ppg=("ppr", "mean"), py_g=("ppr", "size"))
s12["py_snp"] = np.nan
s12["season"] = 2013
ps_all = pd.concat([s12, ps_on], ignore_index=True).drop_duplicates(["player_id", "season"])

pl = pd.read_csv(f"{RAW}/players.csv", low_memory=False)[["gsis_id", "rookie_season", "draft_pick", "draft_round", "birth_date"]].rename(columns={"gsis_id": "player_id"}).drop_duplicates("player_id")
A = A.merge(ps_all, on=["player_id", "season"], how="left").merge(pl, on="player_id", how="left")
A["yr"] = (A.season - A.rookie_season + 1).clip(lower=1).fillna(4.0)
A["pick"] = A.draft_pick.fillna(262.0)

# Build exact role_v3 features
k = 4.0
s = k / (A.n + k)
A["thin"] = s
A["has_py"] = (A.py_g.fillna(0) >= 4).astype(float)
py = A.py_ppg.where(A.py_g >= 4)
A["lp"] = np.log(A["pick"])
A["young"] = (A.yr <= 3).astype(float)
A["py0"] = py.fillna(0.0); A["py_t"] = A.py0 * s
A["nopy"] = 1.0 - A.has_py; A["nopy_t"] = A.nopy * s
A["lp_y"] = A.lp * A.young; A["lp_yt"] = A.lp_y * s
A["lp_n"] = A.lp * A.nopy; A["lp_nt"] = A.lp_n * s
A["young_t"] = A.young * s
RAW_F = [f"{c}_{h}" for c in IN for h in ("4", "s")]
for c in RAW_F:
    A[c + "_t"] = A[c] * s
A["snpp_d"] = A.snpp_2 - A.snpp_s
A["tsh_d"] = A.tsh_2 - A.tsh_s
A["rsh_d"] = A.rsh_2 - A.rsh_s
for c in ("snpp", "tsh", "rsh"):
    A[c + "_1d"] = A[c] - A[c + "_s"]

A = A[A.nf >= 1].copy().reset_index(drop=True)
A.to_pickle(f"{OUT}/usage_frame.pkl")
print(f"Saved {OUT}/usage_frame.pkl: {len(A)} rows (2013-2026 REG, onfield, nf>=1)")
print("Counts by season (checking 2013-2019 dev):", A[A.season.between(2013, 2019)].groupby(["season", "position"]).size().unstack().to_string())

# === STEP 0: Baseline Parity Check on 2013-2019 LOSO ONLY (2020-2025 & 2026 UNTOUCHED!) ===
def rfit(tr, te, cs, a=30.0):
    X0 = tr[cs].values.astype(float); X1 = te[cs].values.astype(float); w = tr.nf.values
    mu = np.average(X0, axis=0, weights=w)
    sd = np.sqrt(np.average((X0 - mu) ** 2, axis=0, weights=w)) + 1e-9
    return np.clip(Ridge(alpha=a).fit((X0 - mu) / sd, tr.nxt, sample_weight=w).predict((X1 - mu) / sd), 0, None)

PRI = ["py0", "py_t", "nopy", "nopy_t", "young", "young_t", "lp_y", "lp_yt", "lp_n", "lp_nt"]
TH = ["thin"] + [c + "_t" for c in RAW_F]
TR = ["snpp_d", "tsh_d", "rsh_d"]
L1 = ["snpp_1d", "tsh_1d", "rsh_1d"]
US3 = RAW_F + TH + TR + L1
RF3 = RAW_F + TH + PRI + TR + L1
DEV_FULL = RAW_F + TH + PRI + TR  # exact dev2 "full+trend" for apples-to-apples check vs dev2_2013_2019.txt!

D = A[A.season.between(2013, 2019)].copy()
out = []
for S in range(2013, 2020):
    for p in ("RB", "WR", "TE"):
        tr = D[(D.season != S) & (D.position == p)]
        te = D[(D.season == S) & (D.position == p)].copy()
        te["full_trend"] = rfit(tr, te, DEV_FULL)
        te["US3"] = rfit(tr, te, US3)
        te["RF3"] = rfit(tr, te, RF3)
        out.append(te)
R = pd.concat(out)

print(f"\n=== STEP 0 BASELINE PARITY CHECK (2013-2019 LOSO, n={len(R)}, onfield, nf>=1, nxt=1-4g PPR PPG, Dec 25 2026) ===")
print(f"{'model':20s}" + "".join(f"{p:>28s}" for p in ("RB", "WR", "TE")))
print(f"{'':20s}" + "   dMSE    miss   bias  rank " * 3)
for c in ["live", "full_trend", "US3", "RF3"]:
    o = f"{c:20s}"
    for p in ("RB", "WR", "TE"):
        g = R[R.position == p]; w = g.nf; e = g[c] - g.nxt; b = g["live"] - g.nxt
        o += f" {np.average(e**2 - b**2, weights=w):+7.3f} {np.average(np.abs(e), weights=w):6.3f} {np.average(e, weights=w):+6.2f} {spearmanr(g[c], g.nxt)[0]:.3f}"
    print(o)
print("\nReference from origin/main:scripts/backtests/role_v3/out/dev2_2013_2019.txt (thin=4):")
print("live                 +0.000  3.474  +0.17 0.702  +0.000  3.151  -0.01 0.741  +0.000  2.223  +0.27 0.741")
print("full+trend           -1.145  3.373  -0.01 0.713  -1.226  3.052  -0.03 0.753  -0.552  2.115  -0.03 0.753")
print("\nold_pop check (8+g, n>=4, nf==4), n=", int(R.old_pop.sum()), "(ref: 15803)")
for p in ("RB", "WR", "TE"):
    g = R[R.old_pop & (R.position == p)]; w = g.nf
    print(f"  {p} live miss={np.average(np.abs(g.live-g.nxt), weights=w):.3f} | full_trend miss={np.average(np.abs(g.full_trend-g.nxt), weights=w):.3f}")
