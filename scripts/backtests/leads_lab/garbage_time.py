#!/usr/bin/env python3
"""Leads lab, lead 6 (Dec 19; from a public game model that drops garbage-time plays): target and carry shares counted
only on plays with the offense's win probability between 0.10 and 0.90 (the cut: a common convention, no source),
lagged like the live shares (last 4 games and season to date, weeks before the game only), added to the live weekly
recipe. One look: a lead needs an MAE range below 0 (Bonferroni k = 4 positions), 4 of 5 seasons.
Run from a frame folder (train from 2013). usage: python3 garbage_time.py PL_BASE PBP_DIR OUT_TXT
"""
import os, sys, warnings
import numpy as np, pandas as pd
warnings.filterwarnings("ignore")
PLB, PBPD, OUT = sys.argv[1:4]
src = open(PLB).read().split("\nrun('base'); score('base')")[0]; NS = {"__name__": "pl_base"}; exec(compile(src, PLB, "exec"), NS)
D, F0, fit, POS, ISP, SEASONS = NS["D"], list(NS["F"]), NS["fit"], NS["POS"], NS["ISP"], NS["SEASONS"]
rng = np.random.default_rng(19); lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
LO, HI = 0.10, 0.90
TF = {"OAK": "LV", "LVR": "LV", "SD": "LAC", "SDG": "LAC", "STL": "LA", "LAR": "LA", "JAC": "JAX", "WSH": "WAS"}
P = []
for y in range(int(D.season.min()) - 1, int(D.season.max()) + 1):
    f = os.path.join(PBPD, f"play_by_play_{y}.csv.gz")
    if not os.path.exists(f): continue
    d = pd.read_csv(f, usecols=["season", "week", "season_type", "posteam", "wp", "pass_attempt", "rush_attempt", "qb_dropback", "receiver_player_id", "rusher_player_id"], low_memory=False)
    d = d[(d.season_type == "REG") & d.wp.between(LO, HI)]; d["posteam"] = d.posteam.replace(TF)
    t = d[(d.pass_attempt == 1) & d.receiver_player_id.notna()]; c = d[(d.rush_attempt == 1) & (d.qb_dropback != 1) & d.rusher_player_id.notna()]
    tt = t.groupby(["season", "week", "posteam"]).size().rename("tt"); ct = c.groupby(["season", "week", "posteam"]).size().rename("ct")
    pt = t.groupby(["season", "week", "posteam", "receiver_player_id"]).size().rename("pt"); pc = c.groupby(["season", "week", "posteam", "rusher_player_id"]).size().rename("pc")
    pt.index.names = pc.index.names = ["season", "week", "team", "player_id"]; tt.index.names = ct.index.names = ["season", "week", "team"]
    x = pd.concat([pt, pc], axis=1).fillna(0).reset_index().merge(tt.reset_index(), on=["season", "week", "team"], how="left").merge(ct.reset_index(), on=["season", "week", "team"], how="left")
    P.append(x)
P = pd.concat(P); P["ts_c"] = P.pt / P.tt.where(P.tt > 0); P["cs_c"] = P.pc / P.ct.where(P.ct > 0)
D = D.sort_values(["player_id", "season", "week"]).reset_index(drop=True)
D = D.merge(P[["season", "week", "player_id", "ts_c", "cs_c"]], on=["season", "week", "player_id"], how="left")
D[["ts_c", "cs_c"]] = D[["ts_c", "cs_c"]].fillna(0)   # a played game with no clean-window touch counts 0 (the frame only holds played games)
key = [D.player_id, D.season]
for c in ("ts_c", "cs_c"):
    sh = D.groupby(["player_id", "season"])[c].shift(1)
    D[c + "_l4"] = sh.groupby(key).transform(lambda x: x.rolling(4, min_periods=1).mean())
    D[c + "_std"] = sh.groupby(key).transform(lambda x: x.expanding(min_periods=1).mean())
fg = (D.groupby(["player_id", "season"]).cumcount() == 0).values
assert D.loc[fg, "ts_c_l4"].isna().all(), "lookahead"
NEW = ["ts_c_l4", "ts_c_std", "cs_c_l4", "cs_c_std"]
def run(fe):
    pred = pd.Series(np.nan, D.index)
    for S in SEASONS:
        tr_all = D[D.season < S]
        for p in POS:
            te = D[(D.season == S) & (D.position == p)]
            tr, f2 = (tr_all, fe + ISP) if p == "TE" else (tr_all[tr_all.position == p], fe)
            a, b = fit(tr, te, f2); pred[te.index] = 0.5 * a + 0.5 * b
    return pred.clip(lower=0)
pb, pv = run(F0), run(F0 + NEW)
T = D[D.season.isin(SEASONS)]; y = T.ppr.values; w = (T.season * 100 + T.week).values
say(f"# garbage-time shares (win probability {LO}-{HI}), scored {SEASONS[0]}-{SEASONS[-1]}, train from {int(D.season.min())}, {len(T)} player-weeks; Bonferroni k = 4")
for p in POS + ["ALL"]:
    m = np.ones(len(T), bool) if p == "ALL" else (T.position == p).values
    e0 = np.abs(y - pb[T.index].values)[m]; e1 = np.abs(y - pv[T.index].values)[m]; d = e1 - e0
    W_ = pd.DataFrame(dict(w=w[m], d=d)).groupby("w").d.agg(["sum", "count"]); s, c = W_["sum"].values, W_["count"].values
    ix = rng.integers(0, len(s), (3000, len(s))); bs = s[ix].sum(1) / c[ix].sum(1); lo, hi = np.percentile(bs, [100 * 0.10 / 4 / 2, 100 - 100 * 0.10 / 4 / 2])
    won = int((pd.Series(d).groupby(T.season.values[m]).mean() < 0).sum())
    say(f"  {p:4} base {e0.mean():.3f}  Δ{d.mean():+.4f} [{lo:+.4f},{hi:+.4f}] {won}/5 -> {'LEAD' if hi < 0 and won >= 4 else 'no lead'}")
open(OUT, "w").write("\n".join(lines) + "\n")
