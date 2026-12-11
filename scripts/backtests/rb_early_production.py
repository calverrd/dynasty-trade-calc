#!/usr/bin/env python3
"""RB prospect model, early college production (Dec 10 2026, owner question): does a big season early in college add
to the shipped RB model (ridge on log(pick) + reception share + nf_d3, calibrated to P(15+) and P(12+))?

The owner's "elite RB" profile included "a 1,500-yard season as a true sophomore". A quick lab (each profile item added
to the model's held-out odds) found it the only item that helped: RBs with 1,500+ scrimmage yards in one of their first
two college seasons were given 26% for a 15+ season and 42% hit. This is the proper test, inside the model's own fit.

Early production, from ESPN box scores (sportsdataverse espn_cfb_player_box, 2005 on, read through wr_model.csv into
the workflow's .cache/cfb): his rushing + receiving yards in each season, in the six seasons before the draft. His
"first two seasons" are the first two seasons he appears in (any game). Matching: name; if several players share it,
the one whose team matches his school (data/predraft_dataset.csv), else the most productive; if the name finds nobody,
last name + school when exactly one player fits. Inputs tried:
  e1500      1 if 1,500+ scrimmage yards in one of his first two seasons, else 0
  e_log      log(1 + his best scrimmage-yard total of his first two seasons)
  (and e1000 / e1250 / e1750, to see whether 1,500 is a knife edge)
Classes 2011-2024 (the model's settled classes; a 2011 draftee's first season can be 2005). A first run on 2015-2024
only, with 2010+ box scores, gave 15+ AUC 0.821 -> 0.839 and log loss 0.3502 -> 0.3369.

Tests (as rb_no_forty.py): each class held out in turn; walk-forward (each class from earlier classes only); within
class AUC; calibration of the flagged group; permutation (the flag moved to random RBs of the same class, same count,
200 times). Plus a true holdout: fit on 2015-2024 (where the flag was found) and predict 2011-2014.
Result (Dec 10): not shipped; recorded as not shown, to retest when the 2025 and 2026 classes settle. Fable's review
(brief 25): the 2011-2014 holdout is too small to call (94 backs, 11 hits; its 15+ log-loss change +0.006, 90% range
-0.006 to +0.018), and so is the whole-period gain (-0.003, range -0.009 to +0.003 with classes resampled). Most of the
effect is 13 flagged backs in 2015-2019. "First two seasons on file" is not always early: 7 of the flagged backs began
at 20+ (six junior-college transfers), and a version by age (1,500 in a season begun before 20 or 21) shows nothing.
The name fallback (R25-01) adds two flagged backs, both misses, and moves every number slightly against the flag.
Readings closer to the post's "1,500-yard season by true sophomore" add nothing either (Fable's addendum, 15+ log-loss
change): scrimmage yards in a season begun before 20 +0.0016; rushing yards only, first two seasons -0.0006 (range
-0.0028 to +0.0019); rushing only, before 20 +0.0002.
Usage: python3 scripts/backtests/rb_early_production.py [repo root]
"""
import os, sys
import numpy as np, pandas as pd
from sklearn.metrics import roc_auc_score, log_loss

ROOT = os.path.abspath(sys.argv[1] if len(sys.argv) > 1 else ".")
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import rbte_model as M   # noqa: E402

CF = os.path.join(ROOT, ".cache", "cfb")
ds = pd.read_csv(os.path.join(ROOT, "data", "predraft_dataset.csv"))
w = ds[(ds.pos == "RB") & ds.pick.notna() & ds.up.notna()].copy().reset_index(drop=True)
rsh = pd.read_csv(os.path.join(ROOT, "data", "rb-rs.csv"))
w["rs"] = (w.name.map(M.norm) + "|" + w.yr.astype(int).astype(str)).map(dict(zip(rsh.name.map(M.norm) + "|" + rsh.yr.astype(str), rsh.rs)))
w["log_pick"] = np.log(w.pick.astype(float)); w["d3"] = (w.pick > M.D3_FROM).astype(float); w["nf_d3"] = w.no_forty * w.d3

# ---- player-seasons from the box scores
cols = ["category", "athlete_id", "athlete_name", "team_id", "game_id", "season", "receivingYards", "rushingYards"]
parts = []
for y in range(2005, 2027):
    p = M.csv("espn_cfb_player_box", "player_box", y)[cols]
    p = p[p.category.isin(["receiving", "rushing"])]
    p["yd"] = np.where(p.category == "receiving", pd.to_numeric(p.receivingYards, errors="coerce"), pd.to_numeric(p.rushingYards, errors="coerce"))
    g = p.groupby(["season", "athlete_id"]).agg(name=("athlete_name", "first"), team_id=("team_id", "last"), yd=("yd", "sum")).reset_index()
    t = M.csv("espn_cfb_team_box", "team_box", y)[["team_id", "team_name", "team_abbreviation"]].drop_duplicates("team_id")
    parts.append(g.merge(t, on="team_id", how="left"))
B = pd.concat(parts, ignore_index=True); B["nk"] = B.name.map(M.norm)
BY = {k: g for k, g in B.groupby("nk")}
B["lk"] = B.nk.str.split(" ").str[-1]
BYL = {k: g for k, g in B.groupby("lk")}


def school_hit(g, school):
    sk = M.norm(school)
    return g[g.team_name.fillna("").map(M.norm).map(lambda t: bool(sk) and (sk in t or t in sk or t.split(" ")[0] == sk.split(" ")[0]))]


def first_two(name, yr, school):
    g = BY.get(M.norm(name))
    g = g[(g.season >= yr - 6) & (g.season <= yr - 1)] if g is not None else None
    if g is None or g.empty:
        # (Fable R25-01) a box score under another first name (LaMike / LaMichael James, Kenny / Kenneth Gainwell, Matt
        # Dayes, Daniel Herron): last name + school, inside the same window, only if exactly one player fits
        L = BYL.get(M.norm(name).split(" ")[-1])
        L = school_hit(L[(L.season >= yr - 6) & (L.season <= yr - 1)], school) if L is not None else None
        if L is None or L.athlete_id.nunique() != 1:
            return np.nan, "none"
        return L[L.season <= L.season.min() + 1].yd.max(), "last name + school"
    how = "name"
    if g.athlete_id.nunique() > 1:
        hit = school_hit(g, school)
        aid = hit.athlete_id.iloc[0] if len(hit) else g.groupby("athlete_id").yd.sum().idxmax()
        how = "school" if len(hit) else "most productive"
        g = g[g.athlete_id == aid]
    return g[g.season <= g.season.min() + 1].yd.max(), how


got = [first_two(n, int(y), s) for n, y, s in zip(w.name, w.yr, w.school)]
w["e_best"] = [g[0] for g in got]; w["match"] = [g[1] for g in got]
w["e_log"] = np.log1p(w.e_best.fillna(0))
for t in (1000, 1250, 1500, 1750):
    w[f"e{t}"] = (w.e_best.fillna(0) >= t).astype(float)
yrs = w.yr.values.astype(int)
b2 = np.where(w.b2s.notna(), np.log1p(w.b2s.fillna(0).values), np.nan)
ys = [w.up.astype(float).values, w.safe.astype(float).values]
BASE = ["log_pick", "rs", "nf_d3"]


def run(cols, mode="loco"):
    X = w[cols].astype(float).values; ph = np.full(len(w), np.nan); p2 = np.full(len(w), np.nan)
    for yr in sorted(set(yrs)):
        te = yrs == yr; tr = (yrs != yr) if mode == "loco" else (yrs < yr)
        if mode == "fwd" and len(set(yrs[tr])) < 4:
            continue
        (a, b), _, _, _ = M.calibrated(X, b2, yrs, ys, tr, te); ph[te], p2[te] = a, b
    return ph, p2


def score(p):
    k = ~np.isnan(p[0])
    return (roc_auc_score(ys[0][k], p[0][k]), roc_auc_score(ys[1][k], p[1][k]),
            log_loss(ys[0][k], np.clip(p[0][k] / 100, 1e-4, 1 - 1e-4)), log_loss(ys[1][k], np.clip(p[1][k] / 100, 1e-4, 1 - 1e-4)))


print("flagged share by era: " + ", ".join(f"{a}-{b} {w.e1500[(w.yr >= a) & (w.yr <= b)].mean():.0%} (no box seasons {w.e_best[(w.yr >= a) & (w.yr <= b)].isna().mean():.0%})" for a, b in ((2011, 2014), (2015, 2019), (2020, 2024))))
print(f"{len(w)} drafted RBs, classes {yrs.min()}-{yrs.max()}; box-score match: {w.match.value_counts().to_dict()}; "
      f"1,500+ in first two seasons: {int(w.e1500.sum())} (15+ hits among them {int(w.up[w.e1500 == 1].sum())})")
base = run(BASE); B = score(base)
print(f"  base (log pick + rec share + nf_d3)  15+ AUC {B[0]:.3f}  12+ AUC {B[1]:.3f}  log loss {B[2]:.4f} / {B[3]:.4f}")
res = {}
for f in ["e1000", "e1250", "e1500", "e1750", "e_log"]:
    res[f] = run(BASE + [f]); s = score(res[f])
    print(f"  + {f:6s}                           15+ AUC {s[0]:.3f}  12+ AUC {s[1]:.3f}  log loss {s[2]:.4f} / {s[3]:.4f}")
for f in ["e1500", "e_log"]:
    fb, fe = run(BASE, "fwd"), run(BASE + [f], "fwd"); k = ~np.isnan(fb[0]); a, b = score(fb), score(fe)
    print(f"Walk-forward {f} ({yrs[k].min()}-{yrs[k].max()}, {k.sum()} RBs): 15+ AUC {a[0]:.3f} -> {b[0]:.3f}, 12+ {a[1]:.3f} -> {b[1]:.3f}; "
          f"log loss {a[2]:.4f} -> {b[2]:.4f}, {a[3]:.4f} -> {b[3]:.4f}")
    pairs = []
    for yr in sorted(set(yrs)):
        m = yrs == yr
        for i in (0, 1):
            if ys[i][m].min() != ys[i][m].max():
                pairs.append(roc_auc_score(ys[i][m], res[f][i][m]) - roc_auc_score(ys[i][m], base[i][m]))
    print(f"  within class ({f}, class x target): better {sum(x > 1e-9 for x in pairs)}, worse {sum(x < -1e-9 for x in pairs)}, same {sum(abs(x) <= 1e-9 for x in pairs)}")
for lab, m in (("1,500+ early", w.e1500.values == 1), ("not", w.e1500.values == 0)):
    print(f"Calibration, {lab} ({m.sum()}): 15+ said {base[0][m].mean():.1f}% -> {res['e1500'][0][m].mean():.1f}%, got {100 * ys[0][m].mean():.1f}% | "
          f"12+ said {base[1][m].mean():.1f}% -> {res['e1500'][1][m].mean():.1f}%, got {100 * ys[1][m].mean():.1f}%")
for lab, m in (("Day 1-2", w.d3.values == 0), ("Day 3", w.d3.values == 1)):
    for i, t in ((0, "15+"), (1, "12+")):
        if ys[i][m].min() != ys[i][m].max():
            print(f"  {lab} {t}: AUC {roc_auc_score(ys[i][m], base[i][m]):.3f} -> {roc_auc_score(ys[i][m], res['e1500'][i][m]):.3f} (n {m.sum()})")
# holdout: fit on 2015-2024 (where the flag was found), predict 2011-2014 (never used to pick it)
tr, te = yrs >= 2015, yrs <= 2014
out = {}
for nm, cols in (("base", BASE), ("+e1500", BASE + ["e1500"])):
    X = w[cols].astype(float).values
    (a, b), _, _, _ = M.calibrated(X, b2, yrs, ys, tr, te); out[nm] = (a, b)   # test rows only
y0, y1 = ys[0][te], ys[1][te]
for nm, (a, b) in out.items():
    print(f"Holdout 2011-2014 ({te.sum()} RBs), {nm:7s}: 15+ AUC {roc_auc_score(y0, a):.3f} log loss {log_loss(y0, np.clip(a / 100, 1e-4, 1 - 1e-4)):.4f} | "
          f"12+ AUC {roc_auc_score(y1, b):.3f} log loss {log_loss(y1, np.clip(b / 100, 1e-4, 1 - 1e-4)):.4f}")
f = w.e1500.values[te] == 1
print(f"  flagged in 2011-2014: {f.sum()}, 15+ said {out['base'][0][f].mean():.1f}% -> {out['+e1500'][0][f].mean():.1f}%, got {100 * y0[f].mean():.1f}%; "
      f"12+ said {out['base'][1][f].mean():.1f}% -> {out['+e1500'][1][f].mean():.1f}%, got {100 * y1[f].mean():.1f}%")
print("  flagged 2011-2014 backs: " + ", ".join(f"{n} ({int(p)}, {'hit' if h else 'miss'})" for n, p, h in zip(w.name[te][f], w.pick[te][f], y0[f])))
E = score(res["e1500"]); obs = [E[i] - B[i] for i in range(4)]
rng = np.random.default_rng(11); G = []
n_by = {yr: int(w.e1500.values[yrs == yr].sum()) for yr in sorted(set(yrs))}
for _ in range(200):
    perm = np.zeros(len(w))
    for yr, n in n_by.items():
        ix = np.where(yrs == yr)[0]
        if n:
            perm[rng.choice(ix, n, replace=False)] = 1
    w["e_p"] = perm; s = score(run(BASE + ["e_p"])); G.append([s[i] - B[i] for i in range(4)])
G = np.array(G)
print(f"Permutation, 200 random flags (same count per class): 15+ AUC gain observed {obs[0]:+.3f} vs random 95th pct {np.percentile(G[:, 0], 95):+.3f} "
      f"(as good {np.mean(G[:, 0] >= obs[0]):.1%}); 12+ {obs[1]:+.3f} vs {np.percentile(G[:, 1], 95):+.3f} ({np.mean(G[:, 1] >= obs[1]):.1%}); "
      f"log loss 15+ {obs[2]:+.4f} vs best random {G[:, 2].min():+.4f}; 12+ {obs[3]:+.4f} vs {G[:, 3].min():+.4f}")
# who moves most
w["b15"], w["e15"] = base[0], res["e1500"][0]
mv = w.assign(d=w.e15 - w.b15).sort_values("d")
print("Biggest moves on 15+ odds (base -> with e1500), hit = a 15+ season:")
for r in pd.concat([mv.head(5), mv.tail(8)]).itertuples():
    print(f"  {r.name:24s} {int(r.yr)} pick {int(r.pick):3d}  {r.b15:4.0f}% -> {r.e15:4.0f}%  early {r.e_best if r.e_best == r.e_best else 0:5.0f}  hit {int(r.up)}")
