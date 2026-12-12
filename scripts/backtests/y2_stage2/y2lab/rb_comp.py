"""RB Year 2-3: does next-year competition add to the site's season-end odds? Read-only.
Base: site's held-out season-end odds (R_site.pkl, last row per RB, classes 2011-2023).
(a) his team drafted another RB in Rounds 1-3 the next April; (b) the team's leading other RB by rookie-year carries
is not on the team in Year 2 (no Year 2 game for that team); (c) both as counts. Known before Year 2 Week 1.
Within-class AUC, each class scored by a logistic fit on the other classes; 2,000 class bootstraps."""
import sys, glob, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, '/home/claude/mdl'); from ctx import auc_w
from sklearn.linear_model import LogisticRegression
R = pd.read_pickle('/home/claude/y2lab/R_site.pkl'); R = R[(R.pos == 'RB') & R.last].copy()
R = R[R.yr <= 2023]
wk = pd.concat([pd.read_csv(f, usecols=['player_id', 'position', 'season', 'week', 'season_type', 'team', 'carries'], low_memory=False) for f in sorted(glob.glob('/home/claude/blurb/raw/stats_20*.csv'))])
wk = wk[wk.season_type == 'REG']
TM = {'OAK': 'LV', 'SD': 'LAC', 'STL': 'LA', 'LAR': 'LA'}; wk['team'] = wk.team.replace(TM)
dp = pd.read_csv('/home/claude/blurb/raw/draft_picks.csv', low_memory=False); dp['team'] = dp.team.replace(TM)
rows = []
for r in R.itertuples():
    me = wk[(wk.player_id == r.gid) & (wk.season == r.yr)]
    if me.empty: continue
    tm = me.sort_values('week').team.iloc[-1]
    a = int(((dp.season == r.yr + 1) & (dp.team == tm) & (dp.position == 'RB') & (dp['round'] <= 3)).any())
    oth = wk[(wk.season == r.yr) & (wk.team == tm) & (wk.position == 'RB') & (wk.player_id != r.gid)].groupby('player_id').carries.sum()
    b = np.nan; top = None
    if len(oth):
        top = oth.idxmax()
        b = int(wk[(wk.season == r.yr + 1) & (wk.player_id == top) & (wk.team == tm)].empty)
    rows.append(dict(gid=r.gid, n=r.n, yr=r.yr, p=r.p, hit=r.hit, drafted=a, left=b, top_carries=oth.max() if len(oth) else 0))
X = pd.DataFrame(rows); X['lp'] = np.log(X.p.clip(.005, .995) / (1 - X.p.clip(.005, .995)))
print(f"RBs {len(X)}, hits {X.hit.sum()}; team drafted an RB in Rds 1-3 next year: {X.drafted.sum()}; leading other RB gone in Year 2: {int(X.left.sum())}")
for f in ('drafted', 'left'):
    for v in (0, 1):
        g = X[X[f] == v]; print(f"  {f}={v}: n {len(g)}, hits {g.hit.sum()} ({100*g.hit.mean():.0f}%), site odds add up to {g.p.sum():.1f}")
def loco(cols):
    ph = np.full(len(X), np.nan)
    for c in X.yr.unique():
        tr, te = X.yr != c, X.yr == c
        m = LogisticRegression(C=1.0, max_iter=2000).fit(X.loc[tr, cols].fillna(0), X.hit[tr]); ph[te.values] = m.predict_proba(X.loc[te, cols].fillna(0))[:, 1]
    return ph
base = loco(['lp'])
def wauc(df, s):
    return auc_w(s, df.hit.values, df.yr.values)
print(f"site odds alone {wauc(X, X.p.values):.3f}; refit on site odds {wauc(X, base):.3f}")
rng = np.random.default_rng(5); C = X.yr.unique()
for cols in (['lp', 'drafted'], ['lp', 'left'], ['lp', 'drafted', 'left']):
    ph = loco(cols); g = wauc(X, ph) - wauc(X, base)
    bs = []
    for _ in range(2000):
        cs = rng.choice(C, len(C)); ii = np.concatenate([np.where(X.yr.values == c)[0] for c in cs])
        yy = X.yr.values[ii] * 100 + np.repeat(np.arange(len(cs)), [ (X.yr.values == c).sum() for c in cs])
        bs.append(auc_w(ph[ii], X.hit.values[ii], yy) - auc_w(base[ii], X.hit.values[ii], yy))
    old = X.yr <= 2017
    h = [wauc(X[m], ph[m.values]) - wauc(X[m], base[m.values]) for m in (old, ~old)]
    m = LogisticRegression(C=1.0, max_iter=2000).fit(X[cols].fillna(0), X.hit)
    print(f"+ {cols[1:]}: gain {100*g:+.1f} AUC pts (90% {100*np.percentile(bs,5):+.1f} to {100*np.percentile(bs,95):+.1f}); 2011-17 {100*h[0]:+.1f}, 2018-23 {100*h[1]:+.1f}; coefs {np.round(m.coef_[0],2)}")
X.to_pickle('/home/claude/y2lab/rb_comp.pkl')
