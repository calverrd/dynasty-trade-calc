"""Final v2 weights for shipping: the site's v1 formula (UTIL_W) applied to his last 4 games and to his season to date,
blended by least squares on all 2016-2025 windows (~/bp/W2.pkl): pred = c + a*v1(last 4) + b*v1(season). top = 99th pct."""
import json, numpy as np, pandas as pd
from sklearn.linear_model import LinearRegression
W = pd.read_pickle('/home/claude/bp/W2.pkl'); F, S = [f'f{j}' for j in range(5)], [f's{j}' for j in range(5)]
V1 = {"RB": dict(b0=1.6999, w=[0.03253, 6.84395, 12.65552, 0.15887, 0.33757], top=20.89), "WR": dict(b0=0.6621, w=[0.03233, 13.87153, 21.65826, -1.26954, 0.33745], top=18.21),
      "TE": dict(b0=0.4853, w=[0.0296, 27.69977, 22.58976, 7.82827, 0.17684], top=14.97)}
out = {}
for pos in ('RB', 'WR', 'TE'):
    X = W[W.pos == pos]; v = V1[pos]; f = lambda c: v['b0'] + X[c].values @ np.array(v['w'])
    Z = np.c_[f(F), f(S)]; lr = LinearRegression().fit(Z, X.nxt.values); p = lr.predict(Z)
    out[pos] = dict(a=round(float(lr.coef_[0]), 4), b=round(float(lr.coef_[1]), 4), c=round(float(lr.intercept_), 4), top=round(float(np.percentile(p, 99)), 2))
    print(pos, out[pos], '| mean forecast v1', round(float(f(F).mean()), 2), 'v2', round(float(p.mean()), 2), '| sd v1', round(float(f(F).std()), 2), 'v2', round(float(p.std()), 2))
json.dump(out, open('/home/claude/v2/blend_w.json', 'w'), indent=1)
