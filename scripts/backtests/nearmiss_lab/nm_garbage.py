"""Near-miss item 2 (nearmiss_lab/PLAN.md): WR garbage-time shares, four reworks. Built on leads_lab/garbage_time.py
(its frame, lags, fit and scoring), WR only. usage: run from a frame folder: nm_garbage.py PL_BASE PBP_DIR OUT_TXT"""

import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
PLB, PBPD, OUT = sys.argv[1:4]
src = open(PLB).read().split("\nrun('base'); score('base')")[0]; NS = {"__name__": "pl_base"}; exec(compile(src, PLB, "exec"), NS)
D, F0, fit, POS, ISP, SEASONS = NS["D"], list(NS["F"]), NS["fit"], NS["POS"], NS["ISP"], NS["SEASONS"]
rng = np.random.default_rng(20); lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
LO, HI = 0.10, 0.90
TF = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}

WINS = {"w10": (0.10, 0.90), "w05": (0.05, 0.95), "w20": (0.20, 0.80)}
P = []
for y in range(int(D.season.min()) - 1, int(D.season.max()) + 1):
    f = os.path.join(PBPD, f"play_by_play_{y}.csv.gz")
    if not os.path.exists(f): continue
    d = pd.read_csv(f, usecols=["season", "week", "season_type", "posteam", "wp", "qtr", "score_differential", "pass_attempt", "rush_attempt", "qb_dropback", "receiver_player_id", "rusher_player_id"], low_memory=False)
    d = d[d.season_type == "REG"]; d["posteam"] = d.posteam.replace(TF)
    flags = {k: d.wp.between(a, b) for k, (a, b) in WINS.items()}
    flags["sd16"] = (d.qtr < 4) | (d.score_differential.abs() <= 16)   # PLAN: one score plus two, 4th quarter only
    out = None
    for k, fl in flags.items():
        e = d[fl]; t = e[(e.pass_attempt == 1) & e.receiver_player_id.notna()]
        tt = t.groupby(["season", "week", "posteam"]).size().rename("tt"); pt = t.groupby(["season", "week", "posteam", "receiver_player_id"]).size().rename("pt")
        pt.index.names = ["season", "week", "team", "player_id"]; tt.index.names = ["season", "week", "team"]
        x = pt.reset_index().merge(tt.reset_index(), on=["season", "week", "team"], how="left"); x["ts_" + k] = x.pt / x.tt.where(x.tt > 0)
        x = x[["season", "week", "player_id", "ts_" + k]]
        out = x if out is None else out.merge(x, on=["season", "week", "player_id"], how="outer")
    P.append(out)
P = pd.concat(P)
D = D.sort_values(["player_id", "season", "week"]).reset_index(drop=True).merge(P, on=["season", "week", "player_id"], how="left")
key = [D.player_id, D.season]; NEWS = {}
for k in list(WINS) + ["sd16"]:
    c = "ts_" + k; D[c] = D[c].fillna(0); sh = D.groupby(["player_id", "season"])[c].shift(1)
    D[c + "_l4"] = sh.groupby(key).transform(lambda x: x.rolling(4, min_periods=1).mean())
    D[c + "_std"] = sh.groupby(key).transform(lambda x: x.expanding(min_periods=1).mean()); NEWS[k] = [c + "_l4", c + "_std"]
fg = (D.groupby(["player_id", "season"]).cumcount() == 0).values
assert D.loc[fg, "ts_w10_l4"].isna().all(), "lookahead"
K = 4
def run(fe):
    pred = pd.Series(np.nan, D.index)
    for S in SEASONS:
        tr = D[(D.season < S) & (D.position == "WR")]; te = D[(D.season == S) & (D.position == "WR")]
        a, b = fit(tr, te, fe); pred[te.index] = 0.5 * a + 0.5 * b
    return pred.clip(lower=0)
T = D[D.season.isin(SEASONS) & (D.position == "WR")]; y = T.ppr.values; w = (T.season * 100 + T.week).values
pb = run(F0); e0 = np.abs(y - pb[T.index].values)
say(f"# Item 2, WR garbage-time shares, scored {SEASONS[0]}-{SEASONS[-1]}, {len(T)} WR-weeks; base MAE {e0.mean():.3f}; Bonferroni k = {K}")
RAW = ["target_share_l4", "target_share_std"]
V = {"a) 0.10-0.90 in place of raw target shares": [f for f in F0 if f not in RAW] + NEWS["w10"],
     "b) window 0.05-0.95 (added)": F0 + NEWS["w05"], "c) window 0.20-0.80 (added)": F0 + NEWS["w20"],
     "d) 4th quarter within 16 points (added)": F0 + NEWS["sd16"], "(the original: 0.10-0.90 added)": F0 + NEWS["w10"]}
for nm, fe in V.items():
    d = np.abs(y - run(fe)[T.index].values) - e0
    W_ = pd.DataFrame(dict(w=w, d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W_["sum"].values, W_["count"].values
    ix = rng.integers(0, len(s), (3000, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); al = 0.10 / K
    lo, hi = np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2]); won = int((pd.Series(d).groupby(T.season.values).mean() < 0).sum())
    say(f"  {nm:46} Δ{d.mean():+.4f} [{lo:+.4f},{hi:+.4f}] {won}/{len(SEASONS)} -> {'PASS' if hi < 0 and won >= 4 else 'no'}")
open(OUT, "w").write("\n".join(lines) + "\n")
