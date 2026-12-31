"""Near-miss round 2, R2-B (PLAN.md round 2): TE garbage-free target shares, new angles. Built on item 2, every position (owner, Dec 20: "check all of the positions"; written after the WR result, so a follow-up,
not pre-registered). Item 2 (nearmiss_lab/PLAN.md): WR garbage-time shares, four reworks. Built on leads_lab/garbage_time.py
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
        if k == "w10":
            cr = e[(e.rush_attempt == 1) & (e.qb_dropback != 1) & e.rusher_player_id.notna()]
            ct = cr.groupby(["season", "week", "posteam"]).size().rename("ct"); pc = cr.groupby(["season", "week", "posteam", "rusher_player_id"]).size().rename("pc")
            pc.index.names = ["season", "week", "team", "player_id"]; ct.index.names = ["season", "week", "team"]
            z = pc.reset_index().merge(ct.reset_index(), on=["season", "week", "team"], how="left"); z["cs_w10"] = z.pc / z.ct.where(z.ct > 0)
            out = out.merge(z[["season", "week", "player_id", "cs_w10"]], on=["season", "week", "player_id"], how="outer")
    P.append(out)
P = pd.concat(P)
D = D.sort_values(["player_id", "season", "week"]).reset_index(drop=True).merge(P, on=["season", "week", "player_id"], how="left")
key = [D.player_id, D.season]; NEWS = {}
for k in list(WINS) + ["sd16", "cw10"]:
    c = "ts_" + k if k != "cw10" else "cs_w10"; D[c] = D[c].fillna(0); sh = D.groupby(["player_id", "season"])[c].shift(1)
    D[c + "_l4"] = sh.groupby(key).transform(lambda x: x.rolling(4, min_periods=1).mean())
    D[c + "_std"] = sh.groupby(key).transform(lambda x: x.expanding(min_periods=1).mean()); NEWS[k] = [c + "_l4", c + "_std"]
fg = (D.groupby(["player_id", "season"]).cumcount() == 0).values
assert D.loc[fg, "ts_w10_l4"].isna().all(), "lookahead"
K = 3
def run(fe, p, own=False):
    pred = pd.Series(np.nan, D.index)
    for S in SEASONS:
        tr_all = D[D.season < S]; te = D[(D.season == S) & (D.position == p)]
        tr, f2 = (tr_all, fe + ISP) if p == "TE" and not own else (tr_all[tr_all.position == p], fe)
        a, b = fit(tr, te, f2); pred[te.index] = 0.5 * a + 0.5 * b
    return pred.clip(lower=0)
RAWT = ["target_share_l4", "target_share_std"]
p = "TE"; T = D[D.season.isin(SEASONS) & (D.position == p)]; y = T.ppr.values; w = (T.season * 100 + T.week).values
e0 = np.abs(y - run(F0, p)[T.index].values)
say(f"# {p}: scored {SEASONS[0]}-{SEASONS[-1]}, {len(T)} player-weeks; base MAE {e0.mean():.3f} (today's TE fit: all positions + position flags); Bonferroni k = {K}")
V = {"a) + garbage-free target shares (0.20-0.80)": (F0 + NEWS["w20"], False), "b) 0.10-0.90 in place of raw target shares": ([f for f in F0 if f not in RAWT] + NEWS["w10"], False),
     "c) + 0.10-0.90, TE fit trained on TEs only": (F0 + NEWS["w10"], True)}
for nm, (fe, own) in V.items():
    d = np.abs(y - run(fe, p, own)[T.index].values) - e0
    W_ = pd.DataFrame(dict(w=w, d=d)).groupby("w").d.agg(["sum", "count"]); s_, c_ = W_["sum"].values, W_["count"].values
    ix = rng.integers(0, len(s_), (3000, len(s_))); bs = s_[ix].sum(1) / c_[ix].sum(1); al = 0.10 / K
    lo, hi = np.percentile(bs, [100 * al / 2, 100 - 100 * al / 2]); bys = pd.Series(d).groupby(T.season.values).mean(); won = int((bys < 0).sum())
    say(f"  {nm:46} Δ{d.mean():+.4f} [{lo:+.4f},{hi:+.4f}] {won}/{len(SEASONS)} (" + " ".join(f"{k}:{v:+.3f}" for k, v in bys.items()) + f") -> {'PASS' if hi < 0 and won >= 4 else 'no'}")
# reference only (not one of the k): TE-only training without the new shares, so (c) isn't just the training change
d = np.abs(y - run(F0, p, True)[T.index].values) - e0; say(f"  (reference: TE-only training, no new shares: Δ{d.mean():+.4f})")
open(OUT, "w").write("\n".join(lines) + "\n")
