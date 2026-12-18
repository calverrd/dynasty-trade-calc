#!/usr/bin/env python3
"""Stage 3 range lab, step 1 (shadow; PLAN.md): one row per scored unit with its baseline projection, its actual and the
pregame inputs. Read-only on data/ and scripts/; writes only OUT (gitignored proj_raw/).

  QB / RB / WR / TE: pl_base.py's walk-forward projection (preds.pkl + D.pkl, PL_SEASONS=2021..2026).
  K / D/ST: kdst_log.ours() with each season's closing lines from games.csv, weeks 3+ (the Stage 2 lab's baseline
            block, run_stage2_lab.py L47-75, here for every season the team-game panel has).
  Weather: the historical forecast file, Stage 1's flags() loaded from run_weather_lab.py's source.
  Blend (Dec 17 rerun): the page's number, Sleeper's archived projection (data/archive/sleeper-proj-*.csv.gz, 2022-2025)
         + BLEND[pos] x (ours - Sleeper), ours alone where Sleeper has none (blend_groups.py L18-41, build_proj.py L54).
usage: python3 -I build_panel.py REPO PANEL_DIR WX_DIR GAMES_CSV PROJ_RAW IDS_CSV
"""
import ast, glob, importlib.util, json, os, pickle, shutil, sys, tempfile, types, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
REPO, PANEL, WX, GAMES, RAW, IDS = sys.argv[1:7]
TF = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}; tf = lambda t: TF.get(t, t)
FLAGS = ["rain_heavy", "wind_20p", "cold_le20"]

# ---------------------------------------------------------------- weather (historical forecast), per game
def only(path, keep, extra):
    t = ast.parse(open(path).read())
    body = [n for n in t.body if isinstance(n, ast.FunctionDef) and n.name in keep]
    m = types.ModuleType("only"); m.__dict__.update(pd=pd, np=np, **extra)
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), m.__dict__); return m
WL = only(os.path.join(REPO, "scripts/backtests/proj_weather_lab/run_weather_lab.py"), {"flags"}, {"HOME_OPEN": {}})
G = pd.read_csv(GAMES, low_memory=False); G = G[G.game_type == "REG"]
W = pd.read_csv(os.path.join(WX, "weather_hforecast.csv.gz"))
# indoor rule and fixed-dome add-back: run_weather_lab.py L34-46
W["indoor"] = ((W.roof_lookup == "dome") | ((W.roof_lookup == "retractable") & W.roof_nflverse.isin(["dome", "closed"]))).astype(int)
for c in ("rain_mm", "snow_cm", "wind_mph", "temp_f"): W.loc[W.indoor == 1, c] = 0.0 if c != "temp_f" else 70.0
S0 = json.load(open(os.path.join(REPO, "scripts/backtests/proj_weather_lab/stadiums.json")))
Gd = G[G.home_score.notna() & G.season.isin(W.season.unique())]
sid = [S0["by_name"].get(n, i) for i, n in zip(Gd.stadium_id, Gd.stadium)]
Gd = Gd[np.array([S0["ids"].get(x, [0, 0, "open"])[2] == "dome" for x in sid]) & ~Gd.game_id.isin(W.game_id).values]
W = pd.concat([W, pd.DataFrame(dict(game_id=Gd.game_id, season=Gd.season, rain_mm=0.0, snow_cm=0.0, wind_mph=0.0, temp_f=70.0, pop_max=np.nan, indoor=1))],
              ignore_index=True).set_index("game_id")

def wx_flags(game_id):
    """Stage 1's flags for a game, or all missing when the source has no usable row (never zero: PLAN failure check)."""
    if game_id not in W.index: return {f: np.nan for f in FLAGS}
    w = W.loc[game_id]
    if any(pd.isna(w[c]) for c in ("rain_mm", "snow_cm", "wind_mph", "temp_f")): return {f: np.nan for f in FLAGS}
    f = WL.flags(w, "", True); return {k: f[k] for k in FLAGS}
# failure injection (rule 4): a row with a missing value must come back missing, not 0
W.loc["__test__"] = dict(rain_mm=np.nan, snow_cm=0.0, wind_mph=25.0, temp_f=50.0, indoor=0, pop_max=np.nan)
assert all(np.isnan(v) for v in wx_flags("__test__").values()), "missing weather became a value"
assert all(np.isnan(v) for v in wx_flags("__none__").values())
W = W.drop("__test__")
WF = {g: wx_flags(g) for g in set(G.game_id)}
print(f"weather: historical forecast, {int(sum(not np.isnan(v['rain_heavy']) for v in WF.values()))} games with flags, seasons "
      f"{int(W.season.min())}-{int(W.season.max())}; flags on: " + ", ".join(f"{f} {int(sum(v[f] == 1 for v in WF.values()))}" for f in FLAGS))

# ---------------------------------------------------------------- players
D = pd.read_pickle(os.path.join(PANEL, "D.pkl")); P = pickle.load(open(os.path.join(PANEL, "preds.pkl"), "rb"))
pr, ph = P["base"]; D["proj"] = (0.5 * pr + 0.5 * ph).clip(lower=0)
D = D[D.proj.notna() & D.ppr.notna()].copy()
D = D.sort_values(["player_id", "season", "week"])
td = 6 * (D.rushing_tds.fillna(0) + D.receiving_tds.fillna(0)) + 4 * D.passing_tds.fillna(0)
g = D.groupby(["player_id", "season"], sort=False)
cum_td = td.groupby([D.player_id, D.season]).transform(lambda s: s.shift(1).cumsum()); cum_pts = g.ppr.transform(lambda s: s.shift(1).cumsum())
D["td_dep"] = np.where(cum_pts > 0, cum_td / cum_pts, np.nan)
for f in FLAGS: D[f] = [WF.get(x, {}).get(f, np.nan) for x in D.game_id]
# the page's blend: weights from the live script itself (BLEND, build_proj.py), not a copy
import re
BLEND = ast.literal_eval(re.search(r"^BLEND = (\{[^}]*\})", open(os.path.join(REPO, "scripts/proj/build_proj.py")).read(), re.M).group(1))
ids = pd.read_csv(IDS, low_memory=False)[["gsis_id", "sleeper_id"]].dropna()
ids["sleeper_id"] = pd.to_numeric(ids.sleeper_id, errors="coerce"); ids = ids.dropna()
g2s = dict(zip(ids.gsis_id.astype(str), ids.sleeper_id.astype(int).astype(str)))
SA = pd.concat([pd.read_csv(f, dtype={"sleeper_id": str}).assign(season=int(f.split("-")[-1][:4])) for f in sorted(glob.glob(os.path.join(REPO, "data/archive/sleeper-proj-*.csv.gz")))])
SA = SA[SA.pos.isin(["QB", "RB", "WR", "TE"])].drop_duplicates(["season", "week", "sleeper_id"])
D["sid"] = D.player_id.astype(str).map(g2s)
D = D.merge(SA[["season", "week", "sleeper_id", "pts_ppr"]].rename(columns={"sleeper_id": "sid", "pts_ppr": "sl"}), on=["season", "week", "sid"], how="left")
D["proj_blend"] = np.where(D.sl.notna(), D.sl + D.position.map(BLEND) * (D.proj - D.sl), D.proj)
D.loc[~D.season.isin(SA.season.unique()), "proj_blend"] = np.nan
print(f"blend weights {BLEND}; Sleeper archive seasons {sorted(SA.season.unique())}; player rows matched to a Sleeper projection: " +
      ", ".join(f"{y} {m:.1%}" for y, m in D[D.season.isin(SA.season.unique())].groupby("season").sl.apply(lambda s: s.notna().mean()).items()))
PC = ["snap_l4", "targets_l4", "carries_l4", "xfp_l4", "ppr_sd", "games_played_std", "td_dep", "implied_team_total", "team_spread", "total_line"]
pl = D[["season", "week", "position", "proj", "proj_blend", "sl", "ppr"] + PC + FLAGS].rename(columns={"position": "pos", "ppr": "y", "implied_team_total": "implied",
                                                                                   "team_spread": "spread", "total_line": "total"})
pl["opp_implied"] = np.nan; pl["indoor"] = np.nan

# ---------------------------------------------------------------- K / D/ST (Stage 2 baseline block)
T = pd.read_csv(os.path.join(RAW, "team_games.csv.gz"))
gk = G.set_index("game_id")
home = np.array([tf(t) == tf(gk.home_team.get(gid, "")) for gid, t in zip(T.game_id, T.team)])
sp = np.array([gk.spread_line.get(x, np.nan) for x in T.game_id], dtype=float); tot = np.array([gk.total_line.get(x, np.nan) for x in T.game_id], dtype=float)
T["spread"] = np.where(home, sp, -sp); T["total"] = tot; T["implied"] = (tot + T.spread) / 2; T["opp_implied"] = (tot - T.spread) / 2
T["indoor"] = [1.0 if gk.roof.get(x) in ("dome", "closed") else 0.0 for x in T.game_id]
sys.argv = ["k", tempfile.mkdtemp(), tempfile.mkdtemp()]
spec = importlib.util.spec_from_file_location("kl", os.path.join(REPO, "scripts/proj/kdst_log.py")); KL = importlib.util.module_from_spec(spec); spec.loader.exec_module(KL)
tmp = tempfile.mkdtemp(); os.makedirs(os.path.join(tmp, "stats"))
DEF_COLS = ["w", "tm", "opp", "pa", "ya", "sack", "int", "fr", "ff", "dtd", "sfty", "blk", "d2pt", "sttd", "stfr", "stff"]
KL.DATA = tmp; base = []
for y in sorted(T.season.unique()):
    sf = os.path.join(REPO, f"data/stats/{y}.json")
    if not os.path.exists(sf): continue
    src = json.load(open(sf))
    if not (isinstance(src.get("def"), dict) and src["def"].get("rows")):
        t = T[(T.season == y) & T.pa.notna()]; src["def"] = {"cols": DEF_COLS, "rows": [[int(r.week), r.team, r.opp] + [int(getattr(r, c)) for c in DEF_COLS[3:]] for r in t.itertuples()]}
    json.dump(src, open(os.path.join(tmp, "stats", f"{y}.json"), "w"))
    gy = G[G.season == y].sort_values(["week", "gameday", "gametime"])
    rows = [[int(r.week), tf(r.home_team), tf(r.away_team), None if pd.isna(r.spread_line) else float(r.spread_line), None if pd.isna(r.total_line) else float(r.total_line),
             r.roof if isinstance(r.roof, str) else None, None if pd.isna(r.home_score) else int(r.home_score), None if pd.isna(r.away_score) else int(r.away_score)] for r in gy.itertuples()]
    json.dump({"season": int(y), "cols": ["w", "home", "away", "spread", "total", "roof", "hs", "as"], "g": rows}, open(os.path.join(tmp, "lines.json"), "w"))
    K, Dd = KL.load_stats(y)
    ak = {}
    for r in K: ak[(r["w"], KL.tk(r["tm"]))] = ak.get((r["w"], KL.tk(r["tm"])), 0.0) + KL.k_points(r)
    ad = {(r["w"], KL.tk(r["tm"])): KL.def_points(r) for r in Dd}
    for wk in sorted({r[0] for r in rows if r[6] is not None}):
        if wk < 3: continue
        for t, o in KL.ours(int(y), wk).items():
            if (wk, t) not in ad: continue
            base.append(dict(season=int(y), week=wk, team=t, k_base=o[0], dst_base=o[1], k_y=ak.get((wk, t), np.nan), dst_y=ad[(wk, t)]))
shutil.rmtree(tmp, ignore_errors=True)
B = pd.DataFrame(base); T["team"] = T.team.map(tf)
T = T.merge(B, on=["season", "week", "team"], how="inner")
for f in FLAGS: T[f] = [WF.get(x, {}).get(f, np.nan) for x in T.game_id]
KC = ["season", "week", "implied", "opp_implied", "spread", "total", "indoor"] + FLAGS
k = T[KC + ["k_base", "k_y"]].rename(columns={"k_base": "proj", "k_y": "y"}).assign(pos="K").dropna(subset=["proj", "y"])
d = T[KC + ["dst_base", "dst_y"]].rename(columns={"dst_base": "proj", "dst_y": "y"}).assign(pos="DST").dropna(subset=["proj", "y"])
out = pd.concat([pl, k, d], ignore_index=True)
out.to_csv(os.path.join(RAW, "range_panel.csv.gz"), index=False)
print("panel rows by position and first-last season:")
for p, grp in out.groupby("pos"): print(f"  {p}: {len(grp)} rows, {grp.season.min()}-{grp.season.max()}, weather flags present on {int(grp.rain_heavy.notna().sum())}")
print(f"wrote {RAW}/range_panel.csv.gz")
