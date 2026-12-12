"""Lab 47 (Gemini's spec): WR odds fitted through log(1 + B2S) first (rbte_model.calibrated, the RB / TE two-stage
fit) instead of directly to the 14+ / 12+ marks. Plan and pass rule filed before any run (README). Usage: python3 l47.py"""
import json, os, sys
import numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.linear_model import Ridge

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.abspath(os.path.join(HERE, "..", "..", ".."))
sys.path.insert(0, os.path.join(ROOT, "scripts", "predraft"))
import wr_model as WR  # noqa: E402
import rbte_model as RT  # noqa: E402

RNG = np.random.default_rng(4701)
B5 = 5000
ds = pd.read_csv(os.path.join(ROOT, "data", "predraft_dataset.csv"))
w = ds[(ds.pos == "WR") & ds.pick.notna() & ds.up.notna()].copy().reset_index(drop=True)
w["eb"] = (w.breakout_age.fillna(21.5) <= 20.0).astype(float)
yrs = w.yr.values.astype(int)
UP, SAFE = w.up.values.astype(float), w.safe.values.astype(float)
B2 = np.where(w.yr <= w[w.b2s.notna()].yr.max(), np.log1p(w.b2s.fillna(0)), np.nan)   # the RB / TE rule
B2 = np.where(w.up.notna(), B2, np.nan)
RAW = np.expm1(B2)


def v3(tr):
    ba = w.breakout_age.astype(float).values
    found = ~np.isnan(ba) & (ba < 23.9)
    a = np.clip(ba, 18.5, 22.5)
    return np.where(found, a[found & tr].mean() - a, 0.0)


def cols(spec, tr):
    out = []
    for c in spec:
        out.append(v3(tr) if c == "v3" else w[c].astype(float).values)
    return np.column_stack(out)


def direct(X, y, tr, te):   # the shipped WR fit (lab 45's fitpred)
    med = np.nanmedian(X[tr], 0)
    Xf = np.where(np.isnan(X), med, X)
    m, mu, sd = WR.fit(Xf[tr], y[tr].astype(int))
    return m.predict_proba((Xf[te] - mu) / sd)[:, 1] * 100


def held(spec, how, walk_from=None):
    p14, p12 = np.full(len(w), np.nan), np.full(len(w), np.nan)
    for c in sorted(set(yrs)):
        if walk_from is not None and c < walk_from:
            continue
        te = yrs == c
        tr = (yrs < c) if walk_from is not None else (yrs != c)
        X = cols(spec, tr)
        if how == "direct":
            p14[te], p12[te] = direct(X, UP, tr, te), direct(X, SAFE, tr, te)
        else:
            (a, b), *_ = RT.calibrated(X, B2, yrs, [UP, SAFE], tr, te)
            p14[te], p12[te] = a, b
    return np.minimum(p14, p12), p12


def ll(p, y):
    p = np.clip(p / 100, 1e-6, 1 - 1e-6)
    return -(y * np.log(p) + (1 - y) * np.log(1 - p))


def cmp(base, new, y):
    k = ~np.isnan(base) & ~np.isnan(new)
    d = pd.DataFrame({"yr": yrs[k], "b": ll(base[k], y[k]), "n": ll(new[k], y[k])})
    per, cnt = d.groupby("yr")[["b", "n"]].sum(), d.groupby("yr").size()
    cl = per.index.values
    dr = np.array([(per.loc[p, "n"].sum() - per.loc[p, "b"].sum()) / cnt.loc[p].sum() for p in (RNG.choice(cl, len(cl)) for _ in range(B5))])
    return (per.n.sum() - per.b.sum()) / cnt.sum(), np.percentile(dr, [5, 95, 97.5]), int((per.n < per.b - 1e-12).sum()), len(cl), per.b.sum() / cnt.sum(), per.n.sum() / cnt.sum()


def auc(p, y):
    k = ~np.isnan(p); p, y = p[k], y[k]
    pos, neg = p[y == 1], p[y == 0]
    return float((pos[:, None] > neg[None, :]).mean() + 0.5 * (pos[:, None] == neg[None, :]).mean())


SHIP = ["log_rank", "early_declare", "eb"]
if __name__ == "__main__":
    # step 0
    J = json.load(open(os.path.join(ROOT, "data", "predraft-wr.json"))); fi = J["fields"]
    site = {(WR.norm(r[fi.index("n")]), int(r[fi.index("yr")])): (r[fi.index("p14")], r[fi.index("p12")]) for r in J["rows"]}
    s14, s12 = held(SHIP, "direct")
    dd = [max(abs(round(a, 1) - site[(WR.norm(n), int(y))][0]), abs(round(b, 1) - site[(WR.norm(n), int(y))][1])) for a, b, n, y in zip(s14, s12, w.name, w.yr)]
    print(f"step 0: shipped WR odds rebuilt for {len(w)} settled WRs; max |diff| vs data/predraft-wr.json {max(dd):.2f}")
    if max(dd) > 0.11:
        sys.exit("step 0 failed")
    ws14, ws12 = held(SHIP, "direct", 2016)
    print(f"B2S known for {int(np.isfinite(B2).sum())} of them (classes {w[np.isfinite(B2)].yr.min()}-{w[np.isfinite(B2)].yr.max()})\n")
    for name, spec in (("B1 two-stage, shipped inputs", SHIP), ("B2 two-stage, V3 for early breakout", ["log_rank", "early_declare", "v3"])):
        n14, n12 = held(spec, "two")
        w14, _ = held(spec, "two", 2016)
        a = cmp(s14, n14, UP); b = cmp(s12, n12, SAFE); c = cmp(ws14, w14, UP)
        ok = a[1][2] < 0 and c[0] < 0 and b[0] <= 0
        print(f"{name}:")
        print(f"   14+ held out {a[4]:.4f} -> {a[5]:.4f} ({a[0]:+.4f}; 90% {a[1][0]:+.4f} to {a[1][1]:+.4f}; 97.5th pct {a[1][2]:+.4f}), {a[2]} of {a[3]} classes; AUC {auc(s14, UP):.3f} -> {auc(n14, UP):.3f}")
        print(f"   12+ held out {b[4]:.4f} -> {b[5]:.4f} ({b[0]:+.4f}; 90% {b[1][0]:+.4f} to {b[1][1]:+.4f}), {b[2]} of {b[3]} classes")
        print(f"   14+ walk-forward 2016-2024 {c[4]:.4f} -> {c[5]:.4f} ({c[0]:+.4f}; 90% {c[1][0]:+.4f} to {c[1][1]:+.4f}), {c[2]} of {c[3]} classes")
        print(f"   -> {'PASS (a lead: must hold on the 2025 class in February)' if ok else 'no'}")
    # secondary: B2S itself
    k = np.isfinite(B2)
    print("\nSecondary, B2S out of sample (414 WRs, 2011-2023), within-class rank / RMSE / MAE:")
    for lab, spec in (("log_rank", ["log_rank"]), ("+ early_declare", ["log_rank", "early_declare"]),
                      ("+ early_breakout", SHIP), ("+ V3", ["log_rank", "early_declare", "v3"])):
        row = []
        for walk in (None, 2016):
            for fit in ("log", "raw"):
                p = np.full(len(w), np.nan)
                for c in sorted(set(yrs[k])):
                    if walk and c < walk:
                        continue
                    te = k & (yrs == c); tr = k & ((yrs < c) if walk else (yrs != c))
                    X = cols(spec, tr)
                    if fit == "log":
                        p[te] = RT.scores(X, B2, yrs, tr, te)[0]
                    else:
                        med = np.nanmedian(X[tr], 0); Xf = np.where(np.isnan(X), med, X); mu, sd = Xf[tr].mean(0), Xf[tr].std(0) + 1e-9
                        p[te] = np.maximum(Ridge(alpha=1.0).fit((Xf[tr] - mu) / sd, RAW[tr]).predict((Xf[te] - mu) / sd), 0)
                q = k & ~np.isnan(p)
                pv = np.maximum(np.expm1(p), 0) if fit == "log" else p
                rk = np.mean([spearmanr(RAW[q & (yrs == c)], p[q & (yrs == c)])[0] for c in sorted(set(yrs[q]))])
                row.append(f"{rk:.3f} / {np.sqrt(np.mean((pv[q] - RAW[q]) ** 2)):.2f} / {np.mean(np.abs(pv[q] - RAW[q])):.2f}")
        print(f"   {lab:18s} held out: log fit {row[0]}, raw fit {row[1]} | walk-forward 2016-23: log fit {row[2]}, raw fit {row[3]}")
