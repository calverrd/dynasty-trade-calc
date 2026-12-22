"""Sleeper's archived K / DEF projections (RAW_DIR/sleeper_all.pkl) and the weekly expert K / DST ranks (RAW_DIR/fpecr.parquet) by team-week, added to forms.py's table -> LAB_DIR/kd/mix.pkl.
Sleeper K = the team's top projected kicker (pts_std), as the live scorecard does; DEF = pts_std. Ranks: the Friday scrape before the week's Sunday, teams that had already played left out."""
import os, sys
from datetime import timedelta
import numpy as np, pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from forms import RAW, LAB, KL, walk
s = pd.read_pickle(f"{RAW}/sleeper_all.pkl"); s = s[s.spos.isin(["K", "DEF"])].copy(); s["tm"] = s.steam.map(KL.tk); s["v"] = pd.to_numeric(s.s_pts_std, errors="coerce"); k = ["season", "week", "tm"]
K = s[(s.spos == "K") & (s.v > .5)].sort_values("v").drop_duplicates(k, keep="last")[k + ["v"]].rename(columns={"v": "sl_k"}); D = s[(s.spos == "DEF") & s.v.notna()].drop_duplicates(k)[k + ["v"]].rename(columns={"v": "sl_d"})
F = pd.read_parquet(f"{RAW}/fpecr.parquet", columns=["page_type", "id", "pos", "team", "ecr", "sd", "ecr_type", "scrape_date"]); F = F[(F.ecr_type == "wp") & F.page_type.isin(["weekly-k", "weekly-dst"])].copy()
F["d"] = pd.to_datetime(F.scrape_date.astype(str)); F["tm"] = F.team.map(KL.tk); F["ecr"] = pd.to_numeric(F.ecr, errors="coerce"); G = pd.read_csv(f"{RAW}/games.csv", low_memory=False); G = G[G.game_type == "REG"].copy(); G["gd"] = pd.to_datetime(G.gameday)
wk = {}
for d in sorted(F.d.unique()):
    g = G[(G.gd > d) & (G.gd <= d + timedelta(days=4))]
    if len(g): wk[d] = (int(g.season.mode()[0]), int(g.week.mode()[0]))
F["season"] = F.d.map(lambda d: wk.get(d, (np.nan,) * 2)[0]); F["week"] = F.d.map(lambda d: wk.get(d, (np.nan,) * 2)[1]); F = F.dropna(subset=["season", "week", "ecr"]).astype({"season": int, "week": int}); F = F[F.d == F.groupby(["season", "week"]).d.transform("max")]
tg = pd.concat([G[["season", "week", "gd", "home_team"]].rename(columns={"home_team": "tm"}), G[["season", "week", "gd", "away_team"]].rename(columns={"away_team": "tm"})]); tg["tm"] = tg.tm.map(KL.tk); F = F.merge(tg, on=k); F = F[F.gd > F.d]
F = F.sort_values("ecr").drop_duplicates(k + ["page_type"]); E = [F[F.page_type == p][k + ["ecr"]].rename(columns={"ecr": c}) for p, c in (("weekly-k", "ec_k"), ("weekly-dst", "ec_d"))]
T = pd.read_pickle(f"{LAB}/kd/table.pkl"); T["k2"] = walk(T, "k", range(2018, 2027)); T["d2"] = walk(T, "d", range(2018, 2027)); T = T[T.season >= 2018]
for x in (K, D, *E): T = T.merge(x, on=k, how="left")
T.to_pickle(f"{LAB}/kd/mix.pkl"); print(T.groupby("season")[["k", "d", "sl_k", "sl_d", "ec_k", "ec_d"]].count().to_string())
