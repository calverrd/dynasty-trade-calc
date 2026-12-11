"""Owner question (Dec 10): does the tier repeater rate, alone or with the B2S projection or the hit odds, pick out the
prospects most likely to repeat a hit season or last longer? Pre-draft inputs only, every class held out.
Population: drafted prospects, classes 2011-2020 (6+ NFL seasons through 2025). Season counts = data/predraft-*.json sc6
(seasons above each mark, 8+ games). Hit mark = sc6[2] (WR 14, RB 15, TE 12 at 1.5 TEP, QB 20); starter = sc6[1].
Targets: (1) 2+ hit seasons; (2) of those with 1+ hit season, a second one (the repeater question);
(3) starter-level seasons, a count (career length at a useful level).
Inputs: model hit odds (held-out), B2S projection (held-out), tier repeater rate (from the other classes' hitters in
that tier), and pairs. Usage: python3 scripts/backtests/b2s/repeater_lab.py ."""
import sys, json, numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
REPO = sys.argv[1]
b2 = json.load(open(f"{REPO}/data/predraft-b2s.json"))["pos"]
lg = lambda p: np.log(np.clip(p, 0.5, 99.5) / (100 - np.clip(p, 0.5, 99.5)))
rng = np.random.default_rng(5)
for pos, f, ok in (("WR", "wr", "p14"), ("RB", "rb", "ph"), ("TE", "te", "ph"), ("QB", "qb", "ph")):
    d = json.load(open(f"{REPO}/data/predraft-{f}.json")); R = pd.DataFrame([dict(zip(d["fields"], r)) for r in d["rows"]])
    PB = {(n, y): v for n, y, v in b2[pos]["rows"]}
    R = R[(R.st == "oof") & R.yr.between(2011, 2020) & R.pk.notna()].copy()
    R["pb"] = [PB.get((n, y)) for n, y in zip(R.n, R.yr)]; R = R[R.pb.notna()].copy()
    R["hits"] = [s[2] if isinstance(s, list) else 0 for s in R.sc6]; R["st_n"] = [s[1] if isinstance(s, list) else 0 for s in R.sc6]
    R["odds"] = lg(R[ok].astype(float).values); R["rep2"] = (R.hits >= 2).astype(int)
    # tier repeater from the other classes: of the tier's players with 1+ hit, the share with 2+ (shrunk to the position's rate)
    R["trep"] = np.nan
    for y in R.yr.unique():
        o = R[(R.yr != y) & (R.hits >= 1)]; base = (o.hits >= 2).mean()
        t = o.groupby("tier").apply(lambda g: ((g.hits >= 2).sum() + 5 * base) / (len(g) + 5))
        m = R.yr == y; R.loc[m, "trep"] = R.loc[m, "tier"].map(t).fillna(base)
    R["trep_x_hit"] = R.trep * (1 / (1 + np.exp(-R.odds)))   # tier repeater x hit odds = a "2+ hits" estimate
    print(f"\n== {pos}: {len(R)} prospects, classes 2011-2020; 2+ hit seasons {R.rep2.mean():.0%}; with 1+ hit {int((R.hits >= 1).sum())}")
    def loco_bin(D, cols, y):
        p = np.zeros(len(D)); X = D[cols].values.astype(float)
        for c in sorted(D.yr.unique()):
            tr, te = (D.yr != c).values, (D.yr == c).values; mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
            p[te] = LogisticRegression(C=1.0, max_iter=3000).fit((X[tr] - mu) / sd, y[tr]).predict_proba((X[te] - mu) / sd)[:, 1]
        return p
    def loco_cnt(D, cols, y):
        p = np.zeros(len(D)); X = D[cols].values.astype(float)
        for c in sorted(D.yr.unique()):
            tr, te = (D.yr != c).values, (D.yr == c).values; mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
            p[te] = Ridge(alpha=1.0).fit((X[tr] - mu) / sd, y[tr]).predict((X[te] - mu) / sd)
        return p
    SETS = [("hit odds", ["odds"]), ("B2S projection", ["pb"]), ("tier repeater", ["trep"]), ("tier repeater x hit odds", ["trep_x_hit"]),
            ("hit odds + B2S", ["odds", "pb"]), ("hit odds + tier repeater", ["odds", "trep"]), ("B2S + tier repeater", ["pb", "trep"])]
    for tname, D, ycol, kind in (("2+ hit seasons", R, "rep2", "bin"), ("a second hit, of those with one", R[R.hits >= 1].copy(), "rep2", "bin"),
                                 ("starter-level seasons (count)", R, "st_n", "cnt")):
        y = D[ycol].values; yrs = D.yr.values; res = {}
        for nm, cols in SETS:
            if kind == "bin":
                if y.sum() < 8 or y.sum() > len(y) - 8: continue
                p = loco_bin(D, cols, y); ll = -(y * np.log(np.clip(p, 1e-4, 1)) + (1 - y) * np.log(np.clip(1 - p, 1e-4, 1)))
                res[nm] = (roc_auc_score(y, p), ll)
            else:
                p = loco_cnt(D, cols, y.astype(float))
                rk = np.array([spearmanr(p[yrs == c], y[yrs == c]).correlation for c in sorted(set(yrs))]); res[nm] = (np.nanmean(rk), rk)
        if not res: print(f"  {tname}: too few"); continue
        print(f"  {tname} (n {len(D)}{', ' + str(int(y.sum())) + ' yes' if kind == 'bin' else ', mean ' + format(y.mean(), '.1f')}):")
        base = res["hit odds"][1]
        for nm, (a, v) in res.items():
            if kind == "bin":
                dd = v - base; cl = sorted(set(yrs)); bs = [np.concatenate([dd[yrs == c] for c in rng.choice(cl, len(cl))]).mean() for _ in range(1500)]
                print(f"    {nm:26s} AUC {a:.3f}  log loss {v.mean():.4f}  vs hit odds {dd.mean():+.4f} [{np.percentile(bs, 5):+.4f},{np.percentile(bs, 95):+.4f}]")
            else:
                dd = v - base; bs = [dd[rng.integers(0, len(dd), len(dd))].mean() for _ in range(1500)]
                print(f"    {nm:26s} rank {a:.3f}  vs hit odds {np.nanmean(dd):+.3f} [{np.nanpercentile(bs, 5):+.3f},{np.nanpercentile(bs, 95):+.3f}]")
