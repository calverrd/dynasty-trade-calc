#!/usr/bin/env python3
"""Stage 2 data step: drive endpoints and D/ST actuals per team-game from nflverse play-by-play (read-only on the repo).

Every regular-season season whose play-by-play file is in PBP_DIR (1999 on; rule 5: the fit's window is the plan's
call, the extract keeps everything the data has). Writes to OUT_DIR (keep it out of git, e.g. proj_raw/):
  drives.csv.gz     one row per offensive drive: game, team, opponent, zone, FG distance, end yard line, result
  team_games.csv.gz one row per team-game: zone counts (the six endpoints), drives, 4th-down go rate, and the D/ST
                    stat line from scripts/build_stats.py's own build_def() (the production counting, checked against a
                    real league's DEF scores) plus its standard-scoring points (scripts/proj/kdst_log.py def_points)

Zones (drive-outcome kicker curves): TD; FG50 / FG40 / FG30 / FG20 by the attempt's kick distance (50+, 40-49, 30-39,
under 30; made, missed or blocked all count as an attempt from there); Punt = every other ending (punt, turnover, downs,
end of half, safety, the opponent scoring on the drive).
usage: python3 -I extract_drives.py REPO PBP_DIR OUT_DIR
"""
import glob, importlib.util, os, sys
import pandas as pd, numpy as np

REPO, PBP, OUT = sys.argv[1:4]
os.makedirs(OUT, exist_ok=True)
def load(path, name, argv):
    a = sys.argv; sys.argv = argv
    spec = importlib.util.spec_from_file_location(name, path); m = importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
    sys.argv = a; return m
def only(path, keep):
    """Just these top-level names from a script, run from its own source (build_stats.py runs its whole build on import:
    Dec 17, an import downloaded 1.1 GB and wrote season files). Its build_def() is the production D/ST counting."""
    import ast, types
    src = open(path).read(); t = ast.parse(src)
    body = [n for n in t.body if (isinstance(n, (ast.FunctionDef, ast.ClassDef)) and n.name in keep)
            or (isinstance(n, ast.Assign) and any(isinstance(x, ast.Name) and x.id in keep for x in n.targets))]
    import math, json, gzip
    m = types.ModuleType("only"); m.__dict__.update(pd=pd, np=np, os=os, math=math, json=json, gzip=gzip, sys=sys)
    exec(compile(ast.Module(body=body, type_ignores=[]), path, "exec"), m.__dict__); return m
BS = only(os.path.join(REPO, "scripts/build_stats.py"), {"build_def", "num", "DEF_COLS", "ST_PLAYS", "TEAM"})
KL = load(os.path.join(REPO, "scripts/proj/kdst_log.py"), "kl", ["kl", PBP, OUT])        # def_points(): standard DEF scoring
TF = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}
tf = lambda t: TF.get(t, t)
USE = ["game_id", "season", "week", "season_type", "posteam", "defteam", "fixed_drive", "fixed_drive_result", "yardline_100", "play_id",
       "field_goal_attempt", "field_goal_result", "extra_point_attempt", "extra_point_result", "kick_distance", "down", "play_type",
       "fourth_down_converted", "fourth_down_failed"]
def zone(fg, res):
    if res == "Touchdown": return "TD"
    if fg is not None and not np.isnan(fg): return "FG50" if fg >= 50 else "FG40" if fg >= 40 else "FG30" if fg >= 30 else "FG20"
    return "Punt"
ZONES = ["Punt", "FG50", "FG40", "FG30", "FG20", "TD"]
drives_all, tg_all, log = [], [], []
for f in sorted(glob.glob(os.path.join(PBP, "play_by_play_*.csv.gz"))):
    y = int(f[-11:-7])
    p = pd.read_csv(f, usecols=lambda c: c in USE, low_memory=False)
    p = p[(p.season_type == "REG") & p.posteam.notna() & p.fixed_drive.notna()]
    p["posteam"] = p.posteam.map(tf); p["defteam"] = p.defteam.map(tf)
    fga = p[p.field_goal_attempt == 1].groupby(["game_id", "posteam", "fixed_drive"]).kick_distance.max()
    last = p.sort_values("play_id").groupby(["game_id", "posteam", "fixed_drive"]).agg(week=("week", "first"), opp=("defteam", "first"),
                                                                                       res=("fixed_drive_result", "last"), end_yl=("yardline_100", "last"))
    d = last.join(fga.rename("fg_dist"), how="left").reset_index(); d["season"] = y
    d["zone"] = [zone(a, b) for a, b in zip(d.fg_dist, d.res)]
    drives_all.append(d)
    # 4th-down go rate: 4th downs run as a play (converted or failed) over all 4th downs with a snap, punts and FGs included
    f4 = p[p.down == 4]; go = f4.fourth_down_converted.fillna(0) + f4.fourth_down_failed.fillna(0)
    g4 = pd.DataFrame({"game_id": f4.game_id, "team": f4.posteam, "go": go, "n": 1}).groupby(["game_id", "team"]).sum()
    zc = d.pivot_table(index=["game_id", "posteam", "week", "opp"], columns="zone", values="fixed_drive", aggfunc="count", fill_value=0)
    zc = zc.reindex(columns=ZONES, fill_value=0).reset_index().rename(columns={"posteam": "team"})
    zc["drives"] = zc[ZONES].sum(1); zc["season"] = y
    zc = zc.merge(g4.reset_index(), on=["game_id", "team"], how="left"); zc["go4"] = zc.go / zc.n.where(zc.n > 0)
    # kicking actuals per team-game: FG attempts / makes by band (the K_STD_SC bands: 0-39, 40-49, 50+), PATs
    fg = p[p.field_goal_attempt == 1]; band = np.where(fg.kick_distance >= 50, "50", np.where(fg.kick_distance >= 40, "40", "0"))
    fk = pd.DataFrame({"game_id": fg.game_id, "team": fg.posteam, "b": band, "a": 1, "m": (fg.field_goal_result == "made").astype(int)})
    fk = fk.pivot_table(index=["game_id", "team"], columns="b", values=["a", "m"], aggfunc="sum", fill_value=0)
    fk.columns = [f"fg{x}_{y}" for x, y in fk.columns]; fk = fk.reset_index()
    xp = p[p.extra_point_attempt == 1]
    xk = pd.DataFrame({"game_id": xp.game_id, "team": xp.posteam, "xpa": 1, "xpm": (xp.extra_point_result == "good").astype(int)}).groupby(["game_id", "team"]).sum().reset_index()
    zc = zc.merge(fk, on=["game_id", "team"], how="left").merge(xk, on=["game_id", "team"], how="left")
    for c in ["fga_0", "fga_40", "fga_50", "fgm_0", "fgm_40", "fgm_50", "xpa", "xpm"]:
        zc[c] = zc[c].fillna(0).astype(int) if c in zc else 0
    zc["k_pts"] = 3 * zc.fgm_0 + 4 * zc.fgm_40 + 5 * zc.fgm_50 - (zc.fga_0 + zc.fga_40 + zc.fga_50 - zc.fgm_0 - zc.fgm_40 - zc.fgm_50) + zc.xpm - (zc.xpa - zc.xpm)   # K_STD_SC
    # D/ST: the production counting from the same file (no stats_team: yards allowed from play-by-play net yards)
    db = BS.build_def(f)
    if db:
        dd = pd.DataFrame(db["rows"], columns=db["cols"]); dd["tm"] = dd.tm.map(tf)
        dd["dst_pts"] = [KL.def_points(r) for r in dd.to_dict("records")]
        zc = zc.merge(dd.rename(columns={"w": "week", "tm": "team"}).drop(columns=["opp"]), on=["week", "team"], how="left")
    tg_all.append(zc)
    log.append((y, len(d), zc.game_id.nunique(), d.zone.value_counts(normalize=True).reindex(ZONES).round(3).to_dict(), int(zc.get("dst_pts", pd.Series(dtype=float)).notna().sum())))
    print(f"{y}: {len(d)} drives, {zc.game_id.nunique()} games, D/ST rows {log[-1][4]}", flush=True)
D = pd.concat(drives_all, ignore_index=True); T = pd.concat(tg_all, ignore_index=True)
D.to_csv(os.path.join(OUT, "drives.csv.gz"), index=False, compression="gzip"); T.to_csv(os.path.join(OUT, "team_games.csv.gz"), index=False, compression="gzip")
print("\npopulation: nflverse play-by-play, regular season, offensive drives (fixed_drive) with a possession team; snapshot: files downloaded Dec 17 2026")
print("season | drives | games | zone shares (Punt, FG50, FG40, FG30, FG20, TD) | team-games with D/ST")
for y, n, g, z, dn in log: print(f"{y} | {n} | {g} | {', '.join(f'{k} {v:.3f}' for k, v in z.items())} | {dn}")
print(f"wrote {OUT}/drives.csv.gz ({len(D)} rows) and team_games.csv.gz ({len(T)} rows)")
