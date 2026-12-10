import pickle, warnings, numpy as np, pandas as pd
from scipy.stats import spearmanr
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.impute import SimpleImputer
from sklearn.linear_model import Ridge
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler
warnings.filterwarnings('ignore'); rng = np.random.default_rng(23)
F = pickle.load(open('F.pkl', 'rb')); D = pd.read_pickle('D.pkl'); P = pickle.load(open('preds.pkl', 'rb')); POS = ['QB', 'RB', 'WR', 'TE']; ISP = ['isQB', 'isRB', 'isWR']
def fit(tr, te, feats):
    r = make_pipeline(SimpleImputer(strategy='median'), StandardScaler(), Ridge(alpha=50.0)); h = HistGradientBoostingRegressor(max_depth=4, learning_rate=0.04, max_iter=300, min_samples_leaf=40, l2_regularization=5.0, random_state=42)
    r.fit(tr[feats], tr.ppr); h.fit(tr[feats], tr.ppr); return r.predict(te[feats]), h.predict(te[feats])
LG = ['snap_last', 'snap_last_vs_l4', 'tgt_last', 'car_last', 'xfp_last']; combo = pd.Series(np.nan, D.index)
for S in range(2022, 2027):
    tr_all = D[D.season < S]
    for p in POS:
        te = D[(D.season == S) & (D.position == p)]
        if p == 'QB': a, b = fit(tr_all[tr_all.position == 'QB'], te, F + LG); combo[te.index] = 0.25 * a + 0.75 * b
        elif p == 'TE': a, b = fit(tr_all, te, F + ISP); combo[te.index] = 0.5 * a + 0.5 * b
        else: a, b = fit(tr_all, te, F + ISP + LG); combo[te.index] = 0.5 * a + 0.5 * b
D['base'] = (0.5 * P['base'][0] + 0.5 * P['base'][1]).clip(lower=0); D['combo'] = combo.clip(lower=0); key = ['season', 'week', 'team']
allt = D.groupby(key).agg(act=('ppr', 'sum'), imp=('implied_team_total', 'first')).reset_index(); T = D[D.season.isin(range(2022, 2027)) & D.base.notna()].copy()
line = {}
for S in range(2022, 2027):
    tr = allt[allt.season < S]; line[S] = np.polyfit(tr.imp, tr.act, 1)
T['t_line'] = [np.polyval(line[s], i) for s, i in zip(T.season, T.implied_team_total)]
for c in ('base', 'combo'): T['sum_' + c] = T.groupby(key)[c].transform('sum'); T[c + '_td'] = T[c] * (T.t_line / T['sum_' + c]) ** 0.5
wk = T.season * 100 + T.week; st = T.baseline_ppr >= 8
def rep(nm, c):
    e = (T.ppr - T[c]).abs(); d = e - (T.ppr - T.base).abs(); blk = d.groupby(wk).mean(); bs = [blk.sample(len(blk), replace=True, random_state=int(rng.integers(1e9))).mean() for _ in range(500)]; ys = d.groupby(T.season).mean()
    rc = [spearmanr(g[c], g.ppr)[0] for _, g in T[st].groupby([wk[st], T.position[st]]) if len(g) >= 8]
    print(f'{nm:44s} miss {e.mean():.3f} ({d.mean():+.3f} [{np.percentile(bs,5):+.3f},{np.percentile(bs,95):+.3f}] better {int((ys<0).sum())}/5) | ' + ' '.join(f'{p} {e[T.position==p].mean():.2f}' for p in POS) + f' | starters {e[st].mean():.3f} | rank match among starters {np.mean(rc):.3f} | bias {np.mean(T[c] - T.ppr):+.2f}')
rep('live recipe', 'base'); rep('live recipe + top-down (half strength)', 'base_td'); rep('small changes (earlier test)', 'combo'); rep('small changes + top-down (half strength)', 'combo_td')
T[['season', 'week', 'team', 'position', 'ppr', 'base', 'base_td', 'combo', 'combo_td']].to_pickle('td_preds.pkl')
