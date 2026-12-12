"""Round 2: model form. Same inputs as the site (and with prospect odds swapped in for pick at WR / TE), different fits."""
from lab import *
from sklearn.ensemble import HistGradientBoostingClassifier
from sklearn.linear_model import Ridge
def per_k(H, pos, cols, C=0.3):
    """one fit per team-game number (rows within +-1 game), instead of one pooled weekly fit"""
    y = (H.best >= HIT[pos]).astype(int).values; out = np.full(len(H), np.nan); X = H[cols].astype(float).values
    for k in range(4, 18):
        te_k = (H.k == k).values; tr_k = (H.k.between(k - 1, k + 1)).values
        for c in np.unique(H.yr):
            tr, te = tr_k & (H.yr != c).values, te_k & (H.yr == c).values
            if not te.any() or y[tr].min() == y[tr].max(): continue
            mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
            out[te] = LogisticRegression(C=C, max_iter=4000).fit((X[tr] - mu) / sd, y[tr]).predict_proba((X[te] - mu) / sd)[:, 1]
    return out
def gbm(H, pos, cols):
    y = (H.best >= HIT[pos]).astype(int).values; X = np.column_stack([H[cols].astype(float).values, H.t.values]); out = np.full(len(H), np.nan)
    for c in np.unique(H.yr):
        tr, te = (H.yr != c).values, (H.yr == c).values
        out[te] = HistGradientBoostingClassifier(max_depth=3, max_iter=120, learning_rate=0.05, min_samples_leaf=40, l2_regularization=1.0, random_state=0).fit(X[tr], y[tr]).predict_proba(X[te])[:, 1]
    return out
def reg(H, pos, cols):
    """ridge on the best Year 2-3 PPG itself (0 when no 8-game season), then a logistic on that score: uses the whole outcome, not just hit / miss"""
    X = design(H, cols); yb = H.best.values.astype(float); y = (yb >= HIT[pos]).astype(int); out = np.full(len(H), np.nan)
    for c in np.unique(H.yr):
        tr, te = (H.yr != c).values, (H.yr == c).values
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9; m = Ridge(alpha=30).fit((X[tr] - mu) / sd, yb[tr])
        s_tr, s_te = m.predict((X[tr] - mu) / sd), m.predict((X[te] - mu) / sd)
        out[te] = LogisticRegression(C=10, max_iter=2000).fit(s_tr[:, None], y[tr]).predict_proba(s_te[:, None])[:, 1]
    return out
out = []
for pos in ('WR', 'RB', 'TE'):
    H = frame(pos); S = SITE[pos]; S2 = ['pdl' if c == 'lp' else c for c in S]
    out.append(f"\n== {pos} ==")
    res = [score(H, pos, odds(H, pos, S), 'control: site inputs, site fit')]
    for C in (0.03, 0.1, 1.0, 10.0): res.append(score(H, pos, odds(H, pos, S, C=C), f'regularization C = {C} (site 0.3)'))
    res.append(score(H, pos, odds(H, pos, S, tx=False), 'no input x week terms'))
    res.append(score(H, pos, ladder(H, pos, S), 'all PPG marks in one fit (ladder)'))
    res.append(score(H, pos, ladder(H, pos, S, slopes=True), 'ladder + slope x mark'))
    res.append(score(H, pos, per_k(H, pos, S), 'one fit per game number (+-1 game)'))
    res.append(score(H, pos, gbm(H, pos, S), 'boosted trees'))
    res.append(score(H, pos, reg(H, pos, S), 'regress best PPG, then logistic'))
    if S2 != S:
        res.append(score(H, pos, ladder(H, pos, S2), 'prospect odds for pick + ladder'))
        res.append(score(H, pos, per_k(H, pos, S2), 'prospect odds for pick + one fit per game'))
        res.append(score(H, pos, reg(H, pos, S2), 'prospect odds for pick + regress best PPG'))
        for C in (0.1, 1.0): res.append(score(H, pos, odds(H, pos, S2, C=C), f'prospect odds for pick, C = {C}'))
    for o in res[:1] + sorted(res[1:], key=lambda o: -o['gain']): out.append('  ' + line(o))
print('\n'.join(out)); open('ev2.txt', 'w').write('\n'.join(out))
