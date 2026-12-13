"""After Lab 57's run, descriptive only (not part of any pass rule): the WR quadratic fit the way a January ship would
fit it (on out-of-fold RF forecasts, every season held out once, all 10 seasons), and what it adds at a few forecasts."""
import sys, numpy as np
src = open(__import__("os").path.join(__import__("os").path.dirname(__import__("os").path.abspath(__file__)), "l57.py")).read().split("# ---------------------------------------------------------------- step 0")[0]
sys.argv = ["l57.py", "."]; exec(src)
from sklearn.linear_model import LinearRegression
X = W[W.pos == "WR"].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values; oof = np.full(len(X), np.nan)
for s in sorted(set(yrs)): oof[yrs == s] = rf_fit(X, y, yrs != s)(yrs == s)
q = LinearRegression().fit(np.c_[oof, oof ** 2], y); c0, (c1, c2) = q.intercept_, q.coef_
print(f"WR Q on out-of-fold RF forecasts, 2016-2025 ({len(X)} windows): Q = {c0:.3f} + {c1:.4f} y + {c2:.5f} y^2; vertex {-c1 / (2 * c2):.1f}; "
      f"slope at 0 {c1:.3f}")
print(f"forecast range {oof.min():.2f} to {oof.max():.2f}; 99th percentile {np.percentile(oof, 99):.2f}; 90th {np.percentile(oof, 90):.2f}")
for v in (2, 5, 8, 10, 12, 15, float(np.percentile(oof, 99)), 20, 22, 24):
    print(f"  forecast {v:5.2f} -> Q {c0 + c1 * v + c2 * v * v:5.2f} ({c0 + (c1 - 1) * v + c2 * v * v:+.2f})")
print("\nWR top end, out-of-fold RF (pooled 2016-2025): mean forecast - actual by forecast band, and what Q adds there")
for lo, hi in ((80, 90), (90, 95), (95, 98), (98, 99), (99, 100.01)):
    a, b = np.percentile(oof, lo), np.percentile(oof, min(hi, 100))
    m = (oof >= a) & (oof <= b) if hi > 100 else (oof >= a) & (oof < b)
    bias = float(np.mean(oof[m] - y[m])); add = float(np.mean(c0 + (c1 - 1) * oof[m] + c2 * oof[m] ** 2))
    print(f"  {lo:>2}-{min(hi, 100):.0f}th pct (forecast {a:5.2f}-{b:5.2f}, {int(m.sum()):4d} windows, {X[m].pid.nunique():3d} players): RF bias {bias:+.2f}, Q adds {add:+.2f}, left after Q {bias + add:+.2f}")
