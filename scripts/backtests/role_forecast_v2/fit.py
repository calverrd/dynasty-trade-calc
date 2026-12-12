"""Role Forecast v2: the same five inputs (snap share, rush share, target share, air-yard share, PPR PPG) over his last 4 games
AND over his season to date -> next-4-games PPR PPG. Ridge (alpha 1 on standardized inputs, as bp2.py), per position.
Windows: ~/bp/W2.pkl (2016-2025, players with 8+ games, window end at game 4 to n-5). Also re-scores v1 (UTIL_W) on the same
windows to confirm the baseline, and reports the 99th-percentile forecast (the 100 on the 0-100 scale)."""
import json, numpy as np, pandas as pd
from sklearn.linear_model import Ridge
W = pd.read_pickle('/home/claude/bp/W2.pkl')
F, S = [f'f{j}' for j in range(5)], [f's{j}' for j in range(5)]
V1 = {"RB": dict(b0=1.6999, w=[0.03253, 6.84395, 12.65552, 0.15887, 0.33757], top=20.89), "WR": dict(b0=0.6621, w=[0.03233, 13.87153, 21.65826, -1.26954, 0.33745], top=18.21),
      "TE": dict(b0=0.4853, w=[0.0296, 27.69977, 22.58976, 7.82827, 0.17684], top=14.97)}
r2 = lambda y, p: 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()
out = {}
for pos in ('RB', 'WR', 'TE'):
    X = W[W.pos == pos]; y = X.nxt.values; A = X[F + S].values
    mu, sd = A.mean(0), A.std(0) + 1e-9; m = Ridge(alpha=1.0).fit((A - mu) / sd, y)
    w = m.coef_ / sd; b0 = m.intercept_ - (m.coef_ * mu / sd).sum(); p2 = b0 + A @ w
    v1 = V1[pos]; p1 = v1['b0'] + X[F].values @ np.array(v1['w'])
    top = float(np.percentile(p2, 99))
    out[pos] = dict(b0=round(float(b0), 4), w=[round(float(x), 5) for x in w], top=round(top, 2))
    print(f"{pos}: n {len(X)} | in-sample R2 v1 {r2(y, p1):.4f} (site weights) · v2 {r2(y, p2):.4f} | v1 99th pct forecast {np.percentile(p1, 99):.2f} (site top {v1['top']}) · v2 {top:.2f}")
    print(f"   last 4:        snap {w[0]:+.5f} rush {w[1]:+.4f} tgt {w[2]:+.4f} air {w[3]:+.4f} ppg {w[4]:+.4f}")
    print(f"   season to date: snap {w[5]:+.5f} rush {w[6]:+.4f} tgt {w[7]:+.4f} air {w[8]:+.4f} ppg {w[9]:+.4f}   b0 {b0:+.4f}")
    print(f"   PPG weight: last 4 {w[4]:.3f} + season {w[9]:.3f} = {w[4] + w[9]:.3f} (v1 {v1['w'][4]:.3f})")
json.dump(out, open('/home/claude/v2/util_w2.json', 'w'), indent=1); print(json.dumps(out))
