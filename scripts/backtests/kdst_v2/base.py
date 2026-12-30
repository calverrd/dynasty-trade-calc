"""The live K and D/ST formulas (scripts/proj/kdst_log.py ours(), the same as the page) on every team-week from 1999, from the fixed rows and closing lines, with the roof as it is known before kickoff
(a retractable roof is blank, so no dome credit: NUMBERS N144). Writes LAB_DIR/kd/base.pkl. usage: RAW_DIR=... LAB_DIR=... python3 base.py"""
import json, os, sys, tempfile
import pandas as pd
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from ratings import KL, RAW, LAB
R = pd.read_pickle(f"{LAB}/kd/rows.pkl"); G = pd.read_csv(f"{RAW}/games.csv", low_memory=False); G = G[(G.game_type == "REG") & (G.season >= 1999)]; tmp = tempfile.mkdtemp(); KL.DATA = tmp; out = []
KD = {y: (R["k"][R["k"].season == y].to_dict("records"), R["d"][R["d"].season == y].to_dict("records")) for y in range(1999, 2027)}; KL.load_stats = lambda s, with_players=False: KD[s]
for y in range(1999, 2027):
    g = G[G.season == y].sort_values(["week", "gameday", "gametime"]); f = lambda v: None if pd.isna(v) else float(v)
    json.dump({"season": y, "g": [[int(r.week), KL.tk(r.home_team), KL.tk(r.away_team), f(r.spread_line), f(r.total_line), "dome" if r.roof == "dome" else "outdoors", None, None] for r in g.itertuples()]}, open(f"{tmp}/lines.json", "w"))
    for w in range(2, int(max(x["w"] for x in KD[y][0])) + 1):
        out += [(y, w, t, v[0], v[1], v[2]) for t, v in KL.ours(y, w).items()]
out = pd.DataFrame(out, columns=["season", "week", "tm", "live_k", "live_d", "src"]); out.to_pickle(f"{LAB}/kd/base.pkl"); print(len(out), out.groupby("season").live_d.mean().round(2).to_dict())
