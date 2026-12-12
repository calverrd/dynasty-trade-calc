"""Is a simple blend as good as the 10-input ridge? Within each held-out fold: fit the 5-input Role Forecast on the training
seasons' last-4 windows (as v1), apply it to his last 4 AND to his season to date, then fit pred = c + a*f(last 4) + b*f(season)
on the training seasons. Compare with the 10-input ridge and the last-4-only baseline. Error = mean absolute miss, next-4 PPG."""
import numpy as np, pandas as pd
from sklearn.linear_model import Ridge, LinearRegression
W = pd.read_pickle('/home/claude/bp/W2.pkl'); F, S = [f'f{j}' for j in range(5)], [f's{j}' for j in range(5)]
mae = lambda y, p: float(np.mean(np.abs(y - p)))
def ridge(Xtr, ytr):
    mu, sd = Xtr.mean(0), Xtr.std(0) + 1e-9; m = Ridge(alpha=1.0).fit((Xtr - mu) / sd, ytr); return lambda X: m.predict((X - mu) / sd)
for pos in ('RB', 'WR', 'TE'):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    for mode in ('fwd', 'loso'):
        P = {k: np.full(len(X), np.nan) for k in ('base', 'blend', 'ridge10', 'std_only')}; AB = []
        for s in sorted(set(yrs)):
            tr = (yrs < s) if mode == 'fwd' else (yrs != s); te = yrs == s
            if tr.sum() < 500: continue
            f5 = ridge(X.loc[tr, F].values, y[tr])
            P['base'][te] = f5(X.loc[te, F].values); P['std_only'][te] = f5(X.loc[te, S].values)
            Z = np.c_[f5(X.loc[tr, F].values), f5(X.loc[tr, S].values)]; lr = LinearRegression().fit(Z, y[tr]); AB.append((s, *lr.coef_, lr.intercept_))
            P['blend'][te] = lr.predict(np.c_[f5(X.loc[te, F].values), f5(X.loc[te, S].values)])
            P['ridge10'][te] = ridge(X.loc[tr, F + S].values, y[tr])(X.loc[te, F + S].values)
        ok = ~np.isnan(P['base']); seas = sorted(set(yrs[ok])); h1, h2 = ok & (yrs <= 2020), ok & (yrs >= 2021)
        r2 = lambda a, b: 1 - ((a - b) ** 2).sum() / ((a - a.mean()) ** 2).sum(); line = f"{pos} {mode:4} base {mae(y[ok], P['base'][ok]):.3f} R2 {r2(y[ok], P['base'][ok]):.4f} blendR2 {r2(y[ok], P['blend'][ok]):.4f} ppgR2 n/a"
        for k in ('std_only', 'blend', 'ridge10'):
            by = sum(mae(y[(yrs == s)], P['base'][yrs == s]) > mae(y[yrs == s], P[k][yrs == s]) for s in seas)
            line += f" | {k} {mae(y[ok], P[k][ok]):.3f} ({mae(y[ok], P[k][ok]) - mae(y[ok], P['base'][ok]):+.3f}; {by}/{len(seas)} seasons; halves {mae(y[h1], P[k][h1]) - mae(y[h1], P['base'][h1]):+.3f} / {mae(y[h2], P[k][h2]) - mae(y[h2], P['base'][h2]):+.3f})"
        print(line)
        a = np.array([r[1:] for r in AB]); print(f"     blend weights across folds: last 4 {a[:, 0].mean():.2f} (range {a[:, 0].min():.2f}-{a[:, 0].max():.2f}), season {a[:, 1].mean():.2f} ({a[:, 1].min():.2f}-{a[:, 1].max():.2f}), intercept {a[:, 2].mean():+.2f}")
