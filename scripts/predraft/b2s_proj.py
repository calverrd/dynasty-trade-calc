"""Projected best two seasons (B2S) for every prospect the Prospect Models score (Dec 9 2026).

B2S = his best two of his first three NFL seasons, averaged (PPR PPG; 7+ games, weeks 1-17; a shorter season counts as
0; TE with +0.5 per catch; QB with 6-point passing TDs) - the same number the Profile Buckets and Prospects tabs show
for finished classes. This script predicts it before the draft, from inputs the models already carry in
data/predraft-{wr,rb,te,qb}.json:
  WR  log(rank among the class's WRs + 2) + Breakout Score percentile (age- and schedule-adjusted production)
      + early breakout (breakout age 20.0 or younger, 1 / 0; the WR hit odds use the same flag; patch 108)
  RB  log(draft pick) + college reception share
  TE  log(draft pick) + college receiving-yard share
  QB  log(draft pick) + college rushing share
(pre-draft: the expected pick / board rank, as the hit odds use). One ridge regression per position (alpha 1, inputs
standardised, a missing input = the training median). The hit odds answer "will he have a hit season"; this answers
"how many points a game in his best two years", which is what ranks a whole class.

Graded the way the hit odds are: every finished class (B2S known: 2011 through three seasons ago) is scored by a fit
that never saw it (leave one class out); newer classes and the upcoming class by the fit on all finished classes.
Grade = within-class Spearman with the actual B2S (mean over classes), mean absolute error, and the same for draft
capital alone and for the model's own hit odds; plus calibration by projected band. Dec 9: the free
inputs tried on top (landing spot, QB, vacated targets, draft age, target share, two-part fits) added nothing.
Dec 10 (patch 108, Fable's lab note, rechecked in scripts/backtests/b2s/eb_lab.py): the early-breakout flag added to the
WR fit, each class left out: rank 0.659 -> 0.673 (90% range +0.002 to +0.028 by resampling classes), miss 3.26 -> 3.19
PPG (-0.024 to -0.113); walk-forward (earlier classes only, 2015 on) 0.625 -> 0.651, 3.25 -> 3.18. Slot + flag without
the Breakout Score scored about the same (0.677 / 3.19) but was picked after seeing the results, so the Score stays.
Nothing comparable at RB or TE (weight, height, draft age, Speed Score, yards per team play, receiving yards per pass
attempt, a rough teammate score: all flat or worse on B2S).

Writes data/predraft-b2s.json. Runs after the four model scripts (wr-model.yml)."""
import json, os, sys
from datetime import date
import numpy as np
import pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge

sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), ".."))
import model_facts   # noqa: E402  (the marks, from model-facts.js: this model's own set, "one")

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
P = lambda *a: os.path.join(ROOT, *a)
SPEC = {
    "WR": dict(f="wr", cols=["lr", "bsp", "eb"], anchor="lr", odds="p14", label="draft slot among WRs + Breakout Score + early breakout (by age 20)"),
    "RB": dict(f="rb", cols=["lp", "rs"], anchor="lp", odds="ph", label="draft pick + college reception share"),
    "TE": dict(f="te", cols=["lp", "ms"], anchor="lp", odds="ph", label="draft pick + college receiving-yard share"),
    "QB": dict(f="qb", cols=["lp", "cs"], anchor="lp", odds="ph", label="draft pick + college rushing share"),
}
BANDS = [(0, 3), (3, 5), (5, 7), (7, 9), (9, 11), (11, 99)]


def fit(X, y):
    imp = np.nanmedian(X, axis=0)
    Z = np.where(np.isnan(X), imp, X)
    mu, sd = Z.mean(0), Z.std(0) + 1e-9
    # alpha 1: NUMBERS.md N57, no comparison on record (R32)
    return Ridge(alpha=1).fit((Z - mu) / sd, y), imp, mu, sd


def pred(m, X):
    mod, imp, mu, sd = m
    return mod.predict((np.where(np.isnan(X), imp, X) - mu) / sd)


def within(S, col):
    v = [spearmanr(g.b2s, g[col])[0] for _, g in S.groupby("yr") if g[col].nunique() > 1 and len(g) >= 5]
    return float(np.mean(v)) if v else None


def main():
    out = dict(version=f"b2s-v1 {date.today().isoformat()}", pos={},
               note="Projected best two seasons (Years 1-3, PPR PPG; TE +0.5/catch). Finished classes are scored by a "
                    "fit that never saw their class; newer classes by the fit on every finished class.")
    for pos, sp in SPEC.items():
        f = P("data", f"predraft-{sp['f']}.json")
        if not os.path.exists(f):
            continue
        d = json.load(open(f))
        R = pd.DataFrame([dict(zip(d["fields"], r)) for r in d["rows"]])
        R["lr"] = np.log(R.rk.astype(float) + 2) if "rk" in R else np.nan
        R["lp"] = np.log(R.ep.astype(float)) if "ep" in R else np.nan
        for c in ("bsp", "rs", "ms", "cs", "eb"):
            R[c] = R[c].astype(float) if c in R else np.nan
        S = R[R.b2s.notna() & (R.st == "oof")].copy()
        if len(S) < 60:
            continue
        X = R[sp["cols"]].astype(float).values
        R["pb"] = np.nan
        loso, base = pd.Series(np.nan, index=S.index), pd.Series(np.nan, index=S.index)
        for c in sorted(S.yr.unique()):
            tr, te = S[S.yr != c], S[S.yr == c]
            m = fit(tr[sp["cols"]].astype(float).values, tr.b2s.values)
            loso[te.index] = pred(m, te[sp["cols"]].astype(float).values)
            m0 = fit(tr[[sp["anchor"]]].astype(float).values, tr.b2s.values)
            base[te.index] = pred(m0, te[[sp["anchor"]]].astype(float).values)
        full = fit(S[sp["cols"]].astype(float).values, S.b2s.values)
        rest = ~R.index.isin(S.index)
        R.loc[rest, "pb"] = pred(full, X[rest])
        R.loc[S.index, "pb"] = loso
        # no projection where the hit odds have none (an upcoming prospect without a big-board rank)
        R.loc[R[sp["odds"]].isna() & (R.st == "proj"), "pb"] = np.nan
        R["pb"] = R.pb.clip(lower=0)
        S["pb"], S["pick"] = R.loc[S.index, "pb"], base.clip(lower=0)
        S["odds"] = S[sp["odds"]].astype(float)
        head = d.get("head") or model_facts.facts("one", "prospect")[pos]["hit"]   # the receivers' file names no mark of its own
        bands = []
        for lo, hi in BANDS:
            g = S[(S.pb >= lo) & (S.pb < hi)]
            if len(g):
                bands.append([lo, hi if hi < 99 else None, int(len(g)), round(float(g.pb.mean()), 1), round(float(g.b2s.mean()), 1),
                              round(100 * float((g.b2s >= 10).mean()), 1), round(100 * float((g.b2s >= head).mean()), 1)])
        mod, imp, mu, sd = full
        out["pos"][pos] = dict(
            label=sp["label"], cols=sp["cols"], head=head, classes=[int(S.yr.min()), int(S.yr.max())], n=int(len(S)),
            model=dict(coef=np.round(mod.coef_, 5).tolist(), intercept=round(float(mod.intercept_), 5), mu=np.round(mu, 5).tolist(),
                       sd=np.round(sd, 5).tolist(), impute=np.round(imp, 5).tolist(),
                       note="pb = intercept + sum(coef * (x - mu) / sd), x missing = impute, floor 0; lr = log(rank among the class's WRs + 2), lp = log(pick), eb = early breakout 1 / 0"),
            grade=dict(rank=round(within(S, "pb"), 3), rank_pick=round(within(S, "pick"), 3), rank_odds=round(within(S, "odds"), 3),
                       mae=round(float((S.pb - S.b2s).abs().mean()), 2), mae_pick=round(float((S.pick - S.b2s).abs().mean()), 2),
                       mean_actual=round(float(S.b2s.mean()), 2), bands=bands,
                       band_fields=["lo", "hi", "n", "avg projected", "avg actual", "% best-2 avg 10+", f"% best-2 avg {head}+"]),
            rows=[[r.n, int(r.yr), round(float(r.pb), 1)] for r in R.itertuples() if not pd.isna(r.pb)])
        g = out["pos"][pos]["grade"]
        print(f"{pos}: n {len(S)} ({S.yr.min()}-{S.yr.max()}) | within-class rank {g['rank']:+.3f} (pick alone {g['rank_pick']:+.3f}, "
              f"hit odds {g['rank_odds']:+.3f}) | MAE {g['mae']:.2f} (pick alone {g['mae_pick']:.2f}) | rows {len(out['pos'][pos]['rows'])}")
    new = json.dumps(out, separators=(",", ":"), allow_nan=False)
    fo = P("data", "predraft-b2s.json")
    old = open(fo).read() if os.path.exists(fo) else ""
    strip = lambda s: s.split('"pos":', 1)[-1]
    if strip(old) == strip(new):
        print("predraft-b2s.json: no change")
        return
    open(fo, "w").write(new)
    print(f"wrote {fo} ({len(new) // 1024} KB)")


if __name__ == "__main__":
    main()
