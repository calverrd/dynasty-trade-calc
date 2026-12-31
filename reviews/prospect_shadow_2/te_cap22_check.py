"""Exact median-imputed TE cap22 check (matches rbte_model.py te_odds parity).

Replaces run_shadow_8.py's fillna(0) TE parity bug, which flipped TE 17+ from -0.0107 to +0.0043.
Classes 2011-2023 ONLY. Zero 2024-2026 outcomes read.
Usage: python3 reviews/prospect_shadow_2/te_cap22_check.py
"""
import json, os, re, warnings
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import log_loss

warnings.filterwarnings("ignore")

REPO = os.environ.get("REPO_DIR", os.path.abspath(os.path.join(os.path.dirname(__file__), "..", "..")))


def norm(s):
    return re.sub(r"[^a-z0-9]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\.?$", "", str(s or "").lower().strip()).strip())


def ll_vec(y, p):
    p = np.clip(p, 1e-6, 1.0 - 1e-6)
    return -(y * np.log(p) + (1.0 - y) * np.log(1.0 - p))


d = json.load(open(f"{REPO}/data/predraft-te.json"))
df = pd.DataFrame([dict(zip(d["fields"], r)) for r in d["rows"] if r[1] <= 2023])
assert (df["yr"] <= 2023).all(), "Leakage guard failed"
df["nn"] = df["n"].map(norm)

b2 = pd.read_csv(f"{REPO}/scripts/backtests/b2s_migration/b2s_dataset.csv")
assert (b2["yr"] <= 2023).all(), "B2S leakage guard failed"
b2 = b2[b2["pos"] == "TE"].assign(nn=lambda x: x["name"].map(norm))
df = df.merge(b2[["nn", "yr", "y1", "y2", "y3"]], on=["nn", "yr"], how="left")
df["y13_12"] = (df[["y1", "y2", "y3"]].max(axis=1) >= 12.0).astype(int)
df["y13_17"] = (df[["y1", "y2", "y3"]].max(axis=1) >= 17.0).astype(int)

RNG = np.random.default_rng(77)


def stats(yrs, diff):
    s = pd.DataFrame({"yr": yrs, "d": diff}).groupby("yr")["d"].mean().values
    by_y = {y: diff[yrs == y] for y in np.unique(yrs)}
    uy = np.array(list(by_y.keys()))
    bs = [np.concatenate([by_y[y] for y in RNG.choice(uy, len(uy), True)]).mean() for _ in range(3000)]
    obs = abs(s.mean())
    n = len(s)
    sfp = sum(
        abs((s * np.array([1 if (m >> i) & 1 else -1 for i in range(n)])).mean()) >= obs - 1e-12
        for m in range(1 << n)
    ) / (1 << n)
    return f"{diff.mean():+.4f} [90% {np.percentile(bs, 5):+.4f}, {np.percentile(bs, 95):+.4f}] ({(s < 0).sum()}/{n}c sfp={sfp:.3f})"


def run_te(use_cap, y, wf=False):
    yrs = df["yr"].values
    p = np.full(len(df), np.nan)
    for c in np.unique(yrs):
        if wf and c < 2016:
            continue
        tr = (yrs < c) if wf else (yrs != c)
        te = yrs == c
        wm = df.loc[tr, "wt"].median()
        mm = df.loc[tr, "ms"].median()

        def mk(sub):
            h = np.maximum(0.0, sub["wt"].fillna(wm).values - 258.0)
            cols = [np.log(sub["pk"].values), h]
            if use_cap:
                cols.append(sub["ms"].fillna(mm).clip(upper=0.22).values)
            return np.column_stack(cols)

        Xa, Xb = mk(df[tr]), mk(df[te])
        mu = Xa.mean(0)
        sd = np.where(Xa.std(0) == 0, 1.0, Xa.std(0))
        m = LogisticRegression(C=0.3, max_iter=2000).fit((Xa - mu) / sd, y[tr].astype(int))
        p[te] = m.predict_proba((Xb - mu) / sd)[:, 1]
    return p


print(f"TE rows (2011-2023): n={len(df)}, ms missing={int(df['ms'].isna().sum())}, wt missing={int(df['wt'].isna().sum())}")
print(f"Baseline parity vs shipped JSON: 12+ ph={log_loss(df['safe'], df['ph']/100):.4f}, 17+ p2={log_loss(df['up'], df['p2']/100):.4f}")
print("\nEXACT median-imputed TE cap22 (rbte_model.py parity):")
for lbl, y in [
    ("12+ EVER (n=32 hits)", df["safe"].values),
    ("12+ Y1-3 (n=30 hits)", df["y13_12"].values),
    ("17+ EVER (n=9 hits)", df["up"].values),
    ("17+ Y1-3 (n=4 hits)", df["y13_17"].values),
]:
    p0 = run_te(False, y)
    p1 = run_te(True, y)
    w0 = run_te(False, y, wf=True)
    w1 = run_te(True, y, wf=True)
    mw = np.isfinite(w0)
    print(
        f"  {lbl:22s}: {log_loss(y, p0):.4f}->{log_loss(y, p1):.4f} | "
        f"{stats(df['yr'].values, ll_vec(y, p1) - ll_vec(y, p0))} | "
        f"WF {(ll_vec(y[mw], w1[mw]) - ll_vec(y[mw], w0[mw])).mean():+.4f}"
    )
