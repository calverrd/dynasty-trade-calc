#!/usr/bin/env python3
"""Role Forecast, development on 2018-2021: a second step on RF3 (its own forecast for each season from a fit on the others). usage: SL, REPO, RAW_DIR, LAB_DIR, python3 rf_dev.py [build]"""
from rf_lib import *
if "build" in ARGV: B = build(); B.to_pickle(LAB + "/rf_rows.pkl"); print(len(B), "rows; Sleeper has his next game:", B[B.season >= 2018].groupby("position").sl1.apply(lambda s: round(s.notna().mean(), 3)).to_dict(), "edge sd", B[B.season >= 2018].groupby("position").e4.std().round(2).to_dict())
B = pd.read_pickle(LAB + "/rf_rows.pkl"); D = B[B.season <= 2021].copy(); D["rf"] = np.nan
for S in range(2018, 2022):
    for p in P3: tr, te = D[(D.season != S) & (D.position == p)], D[(D.season == S) & (D.position == p)]; D.loc[te.index, "rf"] = rfit(tr, te, RF3)
D = D[D.season >= 2018].copy()
def step(D, col):
    X = pd.DataFrame(index=D.index); d = (D[col] - D.rf).where(D[col].notna(), 0.0); X["d"] = d; X["d_t"] = d * D.thin; X["no"] = D[col].isna().astype(float); X["no_rf"] = X.no * D.rf; sh = np.clip(D.rf / 15, 0, 1.5); X["e4"] = D.e4 * sh; X["e1"] = D.e1 * sh * D[col].notna(); X["rf"] = D.rf
    X["ex"] = D.x_exit; X["ex_d"] = D.x_exit * d
    for c in ("ab_r_1", "ab_r_4", "ab_t_1", "ab_t_4", "mh_r", "mh_t"): X[c] = D[c] * sh
    return X
def fit2(tr, te, X, cs, a=30.):
    x0, x1 = X.loc[tr.index, cs].values, X.loc[te.index, cs].values; w = tr.nf.values; mu = np.average(x0, axis=0, weights=w); sd = x0.std(0) + 1e-9; return np.clip(te.rf + Ridge(alpha=a).fit((x0 - mu) / sd, tr.nxt - tr.rf, sample_weight=w).predict((x1 - mu) / sd), 0, None)
F2 = {"w": ["d"], "w + thin": ["d", "d_t"], "w + thin + none": ["d", "d_t", "no", "no_rf"], "+ schedule 4": ["d", "d_t", "no", "no_rf", "e4"], "+ schedule 4 and 1": ["d", "d_t", "no", "no_rf", "e4", "e1"], "+ level": ["d", "d_t", "no", "no_rf", "e4", "e1", "rf"],
      "+ hurt and mates": ["d", "d_t", "no", "no_rf", "e4", "e1", "rf", "ex", "ex_d", "ab_r_1", "ab_r_4", "ab_t_1", "ab_t_4", "mh_r", "mh_t"], "schedule only": ["e4"], "rescale only": ["rf"], "schedule + mates, no Sleeper": ["e4", "rf", "ex", "ab_r_1", "ab_r_4", "ab_t_1", "ab_t_4", "mh_r", "mh_t"]}
for col, lab in (("sl_e", "early-week numbers"), ("sl1", "final numbers")):
    X = step(D, col); out = []
    for S in range(2018, 2022):
        for p in P3:
            q = D[D.position == p]; tr, te = q[q.season != S], q[q.season == S].copy()
            for n, cs in F2.items(): te[n] = fit2(tr, te, X, cs)
            out.append(te)
    R = pd.concat(out); print(f"\n{lab}: {len(R)} forecasts, 2018-2021"); score(R, ["live", "rf"] + list(F2), base="rf")
