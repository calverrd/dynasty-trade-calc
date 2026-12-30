"""K and D/ST team-game rows for every season, made by the site's own builder code (scripts/build_stats.py build_def / build_k, read from the file so
the lab can't drift from the site), 1999 on. Writes LAB_DIR/kd/rows.pkl {"k": frame, "d": frame}. Needs RAW_DIR/pbp/pbp_<y>.csv.gz (nflverse
play_by_play), RAW_DIR/team/team_<y>.csv (stats_team_week) and RAW_DIR/kstats/k_<y>.csv (the kicker rows of stats_player_week)."""
import ast, math, os, sys
import numpy as np, pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, "..", "..", "..")
RAW, LAB = os.environ["RAW_DIR"], os.environ["LAB_DIR"]


def site(names, src=os.path.join(ROOT, "scripts", "build_stats.py")):
    """Functions and constants lifted from build_stats.py by name (importing it would start a build)."""
    tree = ast.parse(open(src).read()); ns = {"pd": pd, "np": np, "math": math, "os": os}
    keep = [n for n in tree.body if (isinstance(n, ast.FunctionDef) and n.name in names) or (isinstance(n, ast.Assign) and any(getattr(t, "id", None) in names for t in n.targets))]
    exec(compile(ast.Module(body=keep, type_ignores=[]), src, "exec"), ns); return ns


if __name__ == "__main__":
    B = site({"build_def", "build_k", "col", "num", "DEF_COLS", "K_COLS", "ST_PLAYS", "TEAM"})
    D, K = [], []
    for y in range(1999, 2027):
        d = B["build_def"](f"{RAW}/pbp/pbp_{y}.csv.gz", f"{RAW}/team/team_{y}.csv"); x = pd.DataFrame(d["rows"], columns=d["cols"]); x.insert(0, "season", y); D.append(x)
        w = pd.read_csv(f"{RAW}/kstats/k_{y}.csv", low_memory=False); k = pd.DataFrame(B["build_k"](w[w.season_type == "REG"]), columns=B["K_COLS"]); k.insert(0, "season", y); K.append(k)
    D, K = pd.concat(D, ignore_index=True), pd.concat(K, ignore_index=True)
    os.makedirs(f"{LAB}/kd", exist_ok=True); pd.to_pickle({"k": K, "d": D}, f"{LAB}/kd/rows.pkl"); print(len(K), "kicker team-games,", len(D), "D/ST team-games")
