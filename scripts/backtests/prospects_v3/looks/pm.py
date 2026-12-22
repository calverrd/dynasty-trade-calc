"""Shared pieces for the RB and TE models: the receiver model's form (wr_model_v3.py) with the inputs, marks and tier mark passed in, the comparison models, and the grading."""
import os, numpy as np, pandas as pd, warnings
from scipy.optimize import brentq
from scipy.stats import spearmanr
from sklearn.linear_model import LogisticRegression, Ridge
from sklearn.metrics import roc_auc_score
warnings.filterwarnings('ignore')
FIRST, FORWARD, CHECK = 2011, 2015, (2005, 2010)
MARKS = {'RB': [4, 6, 8, 10, 12, 14, 16, 18, 20], 'TE': [4, 6, 8, 10, 12, 14, 16, 18], 'WR': [4, 6, 8, 10, 12, 14, 16, 18, 20]}
HEAD = {'RB': 14, 'TE': 12, 'WR': 14}
SPAN, C0 = 2, .2


def load(pos, f=None):
    D = pd.read_csv(f or os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', f'{pos.lower()}_inputs.csv')); D['lp'] = np.log(D.pick); D['lr'] = np.log(D['rank'] + 2); D['sq'] = np.sqrt(D.pick); D['best'] = D.best_two
    D['rs'] = D.site_rs.where(D.site_rs.notna() | (D.yr >= FIRST), D.rs6) if 'site_rs' in D else np.nan; D['ms'] = D.site_ms.where(D.site_ms.notna() | (D.yr >= FIRST), D.ys6) if 'site_ms' in D else np.nan
    D['nf_d3'] = D.no_forty.fillna(.3) * (D.pick > 105); D['heavy'] = (D.wt - 258).clip(lower=0); D['ms_cap'] = D.ms.clip(upper=.22)
    return D


def odds_form(X, best, Y, marks, C=C0, span=SPAN, pen=None):
    """one L2 logistic per mark, weights averaged with the marks within `span` steps, level reset so the training odds add up to the training hits, odds never rise with the mark"""
    mu, sd = X.mean(0), X.std(0) + 1e-9; s = np.ones(X.shape[1]) if pen is None else np.asarray(pen, float); A, B = (X - mu) / sd * s, (Y - mu) / sd * s; n = [int((best >= k - 1e-9).sum()) for k in marks]
    w = [LogisticRegression(C=C, max_iter=3000).fit(A, best >= k - 1e-9).coef_[0] if m >= 2 else None for k, m in zip(marks, n)]; P = []
    for j, m in enumerate(n):
        near = [i for i in range(max(0, j - span), min(len(marks), j + span + 1)) if w[i] is not None] or [max(i for i in range(len(marks)) if w[i] is not None)]; b = np.mean([w[i] for i in near], 0)
        a = brentq(lambda a: (1 / (1 + np.exp(-(a + A @ b)))).sum() - max(m, .5), -25, 25); P.append(1 / (1 + np.exp(-(a + B @ b))))
    return np.minimum.accumulate(np.column_stack(P), 1)


def draft(T, Q, form='mix'):
    if form == 'lp': return T.lp.values, Q.lp.values
    z = lambda D, c: (D[c] - T[c].mean()) / T[c].std(); return tuple(((z(D, 'lr') + z(D, 'sq')) / 2).values for D in (T, Q))


def design(T, Q, cols, form='mix'):
    """draft score plus the listed inputs; a missing input is the average for his draft score (training rows only)"""
    x, y = draft(T, Q, form); X, Y = [x], [y]
    for c in cols:
        k = T[c].notna().values; f = np.polyfit(x[k], T[c].values[k].astype(float), 1); X.append(np.where(T[c].notna(), T[c], np.polyval(f, x))); Y.append(np.where(Q[c].notna(), Q[c], np.polyval(f, y)))
    return np.column_stack(X).astype(float), np.column_stack(Y).astype(float)


def model(cols, marks, form='mix', C=C0, span=SPAN, pen=None):
    def f(T, Q): X, Y = design(T, Q, cols, form); return odds_form(X, T.best.values, Y, marks, C, span, None if pen is None else [1.] + list(pen))
    return f


def january(cols, marks):
    """b2s_migration/PLAN_permark.md: one L2 logistic a mark (C 1), missing = training median, odds sorted so they can't rise with the mark"""
    def f(T, Q):
        md = T[cols].median(); X, Y = T[cols].fillna(md), Q[cols].fillna(md); mu, sd = X.mean(), X.std(ddof=0) + 1e-9; P = []
        for k in marks:
            y = T.best.values >= k - 1e-9; P.append(LogisticRegression(C=1.0, max_iter=3000).fit(((X - mu) / sd).values, y).predict_proba(((Y - mu) / sd).values)[:, 1] if y.any() else np.full(len(Q), .5 / (len(y) + 1)))
        return -np.sort(-np.column_stack(P), 1)
    return f


def current_rb(marks):
    """rbte_model.py's RB form on B2S: ridge (alpha 5) on log(1 + B2S) from log pick, reception share, no forty on Day 3, turned into odds by a logistic on scores held out inside the training classes"""
    cols = ['lp', 'rs', 'nf_d3']
    def ridge(T, Q): md = T[cols].median(); X, Y = T[cols].fillna(md), Q[cols].fillna(md); mu, sd = X.mean(), X.std(ddof=0) + 1e-9; return Ridge(alpha=5).fit((X - mu) / sd, np.log1p(T.best)).predict((Y - mu) / sd)
    def f(T, Q):
        s = np.full(len(T), np.nan)
        for y in T.yr.unique(): k = (T.yr == y).values; s[k] = ridge(T[~k], T[k])
        q = ridge(T, Q); P = []
        for k in marks: y = T.best.values >= k - 1e-9; P.append(LogisticRegression(C=1.0).fit(s[:, None], y).predict_proba(q[:, None])[:, 1] if y.any() else np.full(len(Q), .5 / (len(y) + 1)))
        return np.minimum.accumulate(np.column_stack(P), 1)
    return f


def current_te(marks):
    """rbte_model.py's TE form on B2S: L2 logistic (C 0.3) on log pick and pounds over 258; the marks above 12 add his yard share capped at 22%"""
    def f(T, Q):
        P = []
        for k in marks:
            cols = ['lp', 'heavy'] + (['ms_cap'] if k > 12 else []); md = T[cols].median(); X, Y = T[cols].fillna(md), Q[cols].fillna(md); mu, sd = X.mean(), X.std(ddof=0) + 1e-9; y = T.best.values >= k - 1e-9
            P.append(LogisticRegression(C=.3, max_iter=2000).fit((X - mu) / sd, y).predict_proba((Y - mu) / sd)[:, 1] if y.any() else np.full(len(Q), .5 / (len(y) + 1)))
        return np.minimum.accumulate(np.column_stack(P), 1)
    return f


def slot(marks, C=C0):
    """draft position alone: log pick, log positional rank and sqrt pick are tried by the caller; this is log pick"""
    def f(T, Q):
        X, Y = T[['lp']], Q[['lp']]; mu, sd = X.mean(), X.std(ddof=0) + 1e-9; P = []
        for k in marks: y = T.best.values >= k - 1e-9; P.append(LogisticRegression(C=1.0, max_iter=3000).fit((X - mu) / sd, y).predict_proba((Y - mu) / sd)[:, 1] if y.any() else np.full(len(Q), .5 / (len(y) + 1)))
        return np.minimum.accumulate(np.column_stack(P), 1)
    return f


def held_out(A, f, forward=None):
    P = None
    for c in sorted(A.yr.unique()):
        if forward and c < forward: continue
        te = (A.yr == c).values; tr = (A.yr < c).values if forward else ~te; p = f(A[tr], A[te]); P = np.full((len(A),) + p.shape[1:], np.nan) if P is None else P; P[te] = p
    return P


def loss(y, p): p = np.clip(p, 1e-4, 1 - 1e-4); return -(y * np.log(p) + (1 - y) * np.log(1 - p))
def grade(A, P, marks): L = np.column_stack([loss(A.best.values >= k - 1e-9, P[:, j]) for j, k in enumerate(marks)]); return {**{k: L[:, j] for j, k in enumerate(marks)}, 'all': L.mean(1)}
def auc(A, p, marks, k): return roc_auc_score(A.best >= k - 1e-9, p[:, marks.index(k)])
def compare(a, b, yr, draws=5000, seed=11):
    d = a - b; u = np.unique(yr); g = [d[yr == c] for c in u]; rng = np.random.default_rng(seed); s, n = np.array([x.sum() for x in g]), np.array([len(x) for x in g]); i = rng.integers(0, len(u), (draws, len(u))); m = s[i].sum(1) / n[i].sum(1)
    return d.mean(), np.quantile(m, .05), np.quantile(m, .95), int((s < 0).sum()), len(u)
def order(A, p, col=None): return np.mean([spearmanr(p[A.yr == y], A.best[A.yr == y])[0] for y in sorted(A.yr.unique())])
def top(A, p, n, k): return int((A.best.values[np.argsort(-p, kind='stable')[:n]] >= k - 1e-9).sum())
def split(D): return D[D.yr.between(FIRST, 2023)].reset_index(drop=True), D[D.yr.between(*CHECK)].reset_index(drop=True)
