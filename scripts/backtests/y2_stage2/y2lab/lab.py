"""Evaluation harness for Year 2 model candidates. Same rows, target, held-out-by-class scoring and pooled weekly design
as scripts/y2/y2_model.py. Base = the site's published held-out odds (R_site.pkl, from data/rookie-y2.json).
Primary measure: within-class AUC (pairs inside one draft class), averaged over game 8, game 12 and season end.
Interval: 2,000 class bootstraps of that average gain. A gain must also show in both halves (2011-17, 2018-23)."""
import numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
D = pd.read_pickle('/home/claude/y2lab/D.pkl'); R = pd.read_pickle('/home/claude/y2lab/R_site.pkl')
HIT = {'WR': 14, 'RB': 15, 'TE': 12}; ST = {'WR': 12, 'RB': 12, 'TE': 10}; SITE = {'RB': ['pdl', 'ppg', 'A'], 'WR': ['lp', 'U', 'A'], 'TE': ['lp', 'U', 'A']}
rng = np.random.default_rng(11)

def frame(pos, first=None):
    P = D[(D.pos == pos) & (D.snapdata | (pos != 'TE'))]
    H = P[P.done & (P.yr <= 2023)].reset_index(drop=True)
    if first: H = H[H.yr >= first].reset_index(drop=True)
    return H

def design(H, cols, tx=True):
    X = H[cols].astype(float).copy(); t = H.t.values
    if tx:
        for c in cols: X[c + '_t'] = X[c] * t
    X['t'], X['t2'] = t, t * t
    return X.values

def loco(H, y, cols, C=0.3, tx=True, w=None):
    X = design(H, cols, tx); out = np.full(len(H), np.nan)
    for c in np.unique(H.yr):
        tr, te = (H.yr != c).values, (H.yr == c).values
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
        m = LogisticRegression(C=C, max_iter=4000).fit((X[tr] - mu) / sd, y[tr], sample_weight=None if w is None else w[tr])
        out[te] = m.predict_proba((X[te] - mu) / sd)[:, 1]
    return out

def odds(H, pos, cols, C=0.3, tx=True, cap=True):
    """held-out hit odds, capped at the candidate's own starter odds (the site's rule)"""
    p = loco(H, (H.best >= HIT[pos]).astype(int).values, cols, C, tx)
    if cap: p = np.minimum(p, loco(H, (H.best >= ST[pos]).astype(int).values, cols, C, tx))
    return p

def ladder(H, pos, cols, C=0.3, slopes=False, marks=None):
    """one fit for every PPG mark at once: rows stacked per mark, shared slopes, one intercept per mark (optionally slope x mark)"""
    marks = marks or ([6, 8, 10, 12, 14, 16] if pos == 'TE' else [8, 10, 12, 14, 16, 18] if pos == 'WR' else [8, 10, 12, 15, 18, 20])
    Xb = design(H, cols); out = np.full(len(H), np.nan); hm = HIT[pos]; mc = np.array(marks, float); mc = (mc - mc.mean()) / mc.std()
    def stack(X, idx):
        parts = []
        for j, m in enumerate(marks):
            oh = np.zeros((len(idx), len(marks))); oh[:, j] = 1
            extra = [X[idx][:, :len(cols)] * mc[j]] if slopes else []
            parts.append(np.hstack([X[idx], oh] + extra))
        return np.vstack(parts)
    for c in np.unique(H.yr):
        tr, te = np.where(H.yr != c)[0], np.where(H.yr == c)[0]
        mu, sd = Xb[tr].mean(0), Xb[tr].std(0) + 1e-9; Z = (Xb - mu) / sd
        Xtr = stack(Z, tr); ytr = np.concatenate([(H.best.values[tr] >= m).astype(int) for m in marks])
        m_ = LogisticRegression(C=C, max_iter=6000).fit(Xtr, ytr)
        j = marks.index(hm); oh = np.zeros((len(te), len(marks))); oh[:, j] = 1
        Xte = np.hstack([Z[te], oh] + ([Z[te][:, :len(cols)] * mc[j]] if slopes else []))
        out[te] = m_.predict_proba(Xte)[:, 1]
    return out

def _pairs(s, y):
    p, n = s[y == 1], s[y == 0]
    return ((p[:, None] > n[None, :]).sum() + 0.5 * (p[:, None] == n[None, :]).sum(), len(p) * len(n)) if len(p) and len(n) else (0.0, 0)

CHK = [4, 8, 12, 'end']
def rows_at(H, pos, chk):
    S = R[R.pos == pos]
    S = S[S['last']] if chk == 'end' else S[S.k == chk]
    return H.reset_index().merge(S[['gid', 'k', 'p', 'hit']], on=['gid', 'k'])

def score(H, pos, p, label, quiet=False):
    """compare candidate odds p (aligned to H rows) with the site's published odds at each checkpoint"""
    Hh = H.copy(); Hh['cand'] = p
    res = {}; per = {}   # per[chk][class] = (num_base, num_cand, den)
    for chk in CHK:
        E = rows_at(Hh, pos, chk); E = E[E.cand.notna()]
        y, c = E.hit.values, E.yr.values; per[chk] = {}
        for cl in np.unique(c):
            m = c == cl; nb, d = _pairs(E.p.values[m], y[m]); nc, _ = _pairs(E.cand.values[m], y[m]); per[chk][cl] = (nb, nc, d)
        nb, nc, d = map(sum, zip(*per[chk].values()))
        ll = lambda q: float(-np.mean(y * np.log(np.clip(q, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(np.clip(1 - q, 1e-4, 1 - 1e-4))))
        res[chk] = dict(n=len(E), hits=int(y.sum()), base=nb / d, cand=nc / d, ll0=ll(E.p.values), ll1=ll(E.cand.values))
    classes = sorted(set().union(*[per[k].keys() for k in per]))
    def avg_gain(cls_list, chks=(8, 12, 'end')):
        g = []
        for k in chks:
            v = [per[k][c] for c in cls_list if c in per[k]]; nb, nc, d = map(sum, zip(*v)) if v else (0, 0, 0)
            if d: g.append(nc / d - nb / d)
        return float(np.mean(g)) if g else np.nan
    gain = avg_gain(classes); bs = np.array([avg_gain(list(rng.choice(classes, len(classes)))) for _ in range(2000)]); bs = bs[~np.isnan(bs)]
    old, new = avg_gain([c for c in classes if c <= 2017]), avg_gain([c for c in classes if c >= 2018])
    out = dict(label=label, pos=pos, gain=100 * gain, lo=100 * np.percentile(bs, 5), hi=100 * np.percentile(bs, 95), pb=100 * (bs > 0).mean(), old=100 * old, new=100 * new,
               g4=100 * (res[4]['cand'] - res[4]['base']), g8=100 * (res[8]['cand'] - res[8]['base']), g12=100 * (res[12]['cand'] - res[12]['base']), ge=100 * (res['end']['cand'] - res['end']['base']),
               dll=float(np.mean([res[k]['ll1'] - res[k]['ll0'] for k in (8, 12, 'end')])), n=res['end']['n'], hits=res['end']['hits'], base_end=res['end']['base'], cand_end=res['end']['cand'])
    return out

def line(o):
    flag = 'PASS' if (o['gain'] >= 1.5 and o['lo'] > 0 and o['old'] > 0 and o['new'] > 0) else 'lean' if (o['gain'] >= 1.0 and o['pb'] >= 85 and o['old'] > 0 and o['new'] > 0) else ''
    return (f"{o['label'][:46]:46s} avg {o['gain']:+5.1f} (90% {o['lo']:+5.1f} to {o['hi']:+5.1f}; up in {o['pb']:3.0f}%) | g4 {o['g4']:+5.1f} g8 {o['g8']:+5.1f} g12 {o['g12']:+5.1f} end {o['ge']:+5.1f} | 2011-17 {o['old']:+5.1f} 2018-23 {o['new']:+5.1f} | log loss {o['dll']:+.3f} {flag}")
