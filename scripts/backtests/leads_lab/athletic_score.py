#!/usr/bin/env python3
"""Leads lab, lead 7 (Dec 19; a public athleticism score's claim that half of this year's 500+ yard receivers scored in
its top 20%): does an athletic composite add to the draft pick in our prospect odds? A RAS-like score built from
nflverse's free combine file: each drill's percentile within position over every combine since 2000 (faster / higher /
farther = better; height and weight included, as the public score does), averaged over the drills a player ran; fewer
than 3 drills = "didn't test" (missing plus a flag, never 0). Tested on each builder's own frame (dcd_lab/dump_frames.py)
at its headline mark, each class held out, L2 logistic C 1.0 like the draft-capital lab:
  pick  vs  pick + score + didn't-test flag  (and the live model's other inputs + score, against the live inputs alone).
A lead needs a held-out log-loss range below 0 (class bootstrap, 90%, Bonferroni k = 2).
usage: python3 -I athletic_score.py FRAME_DIR COMBINE_CSV PLAYERS_CSV OUT_TXT   (players.csv maps gsis -> pfr for the QB frame)
"""
import sys, numpy as np, pandas as pd
from sklearn.linear_model import LogisticRegression
FR, CB, PLC, OUT = sys.argv[1:5]; rng = np.random.default_rng(29)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
HEAD = {"WR": "up", "RB": "up", "TE": "safe", "QB": "up"}
PROF = {"WR": ["early_declare", "eb"], "RB": ["rs", "nf_d3"], "TE": ["tewt"], "QB": ["cs"]}
c = pd.read_csv(CB); c["pos"] = c.pos.replace({"FB": "RB"})
def inch(h):
    try: f, i = str(h).split("-"); return int(f) * 12 + int(i)
    except Exception: return np.nan
c["htin"] = c.ht.map(inch)
DR = {"forty": -1, "cone": -1, "shuttle": -1, "vertical": 1, "broad_jump": 1, "bench": 1, "htin": 1, "wt": 1}
for d, sgn in DR.items():
    c[d + "_p"] = c.groupby("pos")[d].transform(lambda x: (sgn * x).rank(pct=True))
ran = c[[d for d in ("forty", "cone", "shuttle", "vertical", "broad_jump", "bench") if d in c]].notna().sum(1)
c["ath"] = np.where(ran >= 3, c[[d + "_p" for d in DR]].mean(1, skipna=True), np.nan)
c["ath"] = c.groupby("pos").ath.rank(pct=True) * 10   # rescaled so 8+ = the top 20% of testers at the position, as the public score reads
A = dict(zip(c.pfr_id, c.ath))
ll = lambda y, p: -(y * np.log(np.clip(p, 1e-6, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-6, 1)))
def loco(X, y, yrs):
    p = np.full(len(y), np.nan)
    for k in sorted(set(yrs)):
        tr, te = yrs != k, yrs == k; med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
        p[te] = LogisticRegression(C=1.0, max_iter=2000).fit((Xf[tr] - mu) / sd, y[tr]).predict_proba((Xf[te] - mu) / sd)[:, 1]
    return p
say("# Athletic composite (RAS-like, 0-10, from nflverse combine.csv) vs the draft pick; drafted players, settled classes")
for pos in ["WR", "RB", "TE", "QB"]:
    w = pd.read_pickle(f"{FR}/frame_{pos}.pkl"); lab = HEAD[pos]; w = w[w[lab].notna() & w.pick.notna()].reset_index(drop=True)
    if "pfr" not in w:
        pl = pd.read_csv(PLC, usecols=["gsis_id", "pfr_id"], low_memory=False).dropna(); w["pfr"] = w.gsis.map(dict(zip(pl.gsis_id, pl.pfr_id)))
    w["ath"] = w.pfr.map(A); w["notest"] = w.ath.isna().astype(float)
    if pos == "TE": w["tewt"] = np.maximum(w.wt.astype(float) - 258, 0)
    y = w[lab].astype(int).values; yrs = w.yr.astype(int).values; lp = np.log(w.pick.astype(float).values)
    hits = w[y == 1]; t8 = w.ath >= 8
    say(f"\n## {pos} ({lab}): {len(w)} drafted, classes {yrs.min()}-{yrs.max()}; tested {1 - w.notest.mean():.0%}; "
        f"score 8+ among hits {(hits.ath >= 8).mean():.0%} vs all drafted {t8.mean():.0%}; hit rate score 8+ {w[t8][lab].mean():.0%}, under 8 {w[w.ath < 8][lab].mean():.0%}, didn't test {w[w.notest == 1][lab].mean():.0%} (n {int(w.notest.sum())})")
    sets = {"pick": [lp], "pick+ath": [lp, w.ath.values, w.notest.values], "live": [lp] + [w[x].astype(float).values for x in PROF[pos]],
            "live+ath": [lp] + [w[x].astype(float).values for x in PROF[pos]] + [w.ath.values, w.notest.values]}
    P = {k: loco(np.c_[tuple(v)], y, yrs) for k, v in sets.items()}
    for a, b in (("pick+ath", "pick"), ("live+ath", "live")):
        d = ll(y, P[a]) - ll(y, P[b]); keys = sorted(set(yrs)); byc = {k: d[yrs == k] for k in keys}; bs = []
        for _ in range(3000):
            pk = rng.choice(len(keys), len(keys)); bs.append(np.concatenate([byc[keys[i]] for i in pk]).mean())
        lo, hi = np.percentile(bs, [2.5, 97.5]); won = sum(byc[k].mean() < 0 for k in keys)
        say(f"  {a} vs {b}: Δlog loss {d.mean():+.4f} [{lo:+.4f},{hi:+.4f}] better in {won}/{len(keys)} classes -> {'LEAD' if hi < 0 else 'no lead'}")
open(OUT, "w").write("\n".join(lines) + "\n")
