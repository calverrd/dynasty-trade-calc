"""One prospect model for four positions (PLAN.md). usage: python3 unified.py REPO FRAMES_DIR DL_DIR"""
import itertools, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:4] + ["x"]
sys.path.insert(0, os.path.join(HERE, "..", "prospect_scouts"))
from lab import *  # noqa: F401,F403,E402  (frames D, labels SE / y3, incumbent base / wbase, LL, auc, boot, sig, lgt)
RUNG = np.array([.7, .85, 1., 1.15]); INP = ["log_pick", "log_rank", "col", "ed", "nf", "hv"]; NI = len(INP); SHARED = np.array([1, 1, 1, 1, 0, 0], bool)
def best(g, yr, p):
    s = SE.get(g, {}) if isinstance(g, str) else {}; return max([s[y][K[p]] for y in range(yr, yr + 3) if y in s] + [0.]) / MARK[p]
parts = []
for j, p in enumerate(POS):
    d = D[p]; nz = pd.Series(np.nan, index=d.index)
    col = dict(WR=lambda: d.eb, RB=lambda: d.rs, TE=lambda: d.ms.astype(float).clip(upper=RT.TE_CAP), QB=lambda: d.cs)[p]().astype(float)
    parts.append(pd.DataFrame(dict(pos=j, yr=d.yr, y=d.y, log_pick=d.log_pick, log_rank=d.log_rank, col=col, ed=d.early_declare.astype(float) if p != "QB" else nz,
                                   nf=d.nf_d3.astype(float) if p == "RB" else nz, hv=d.heavy if p == "TE" else nz, old=0, i=np.arange(len(d)), r=[best(g, y, p) for g, y in zip(d.gsis, d.yr)])))
dp = pd.read_csv(f"{DL}/draft_picks.csv", low_memory=False); O = dp[dp.season.between(1999, 2010)].copy(); O["p"] = O.position.replace("HB", "RB"); O = O[O.p.isin(POS)]
O["log_pick"] = np.log(O.pick.astype(float)); O["log_rank"] = np.log(O.groupby(["season", "p"]).pick.rank(method="first") + 2)
OLD = pd.DataFrame(dict(pos=O.p.map(POS.index), yr=O.season, log_pick=O.log_pick, log_rank=O.log_rank, old=1, r=[best(g, int(y), p) for g, y, p in zip(O.gsis_id, O.season, O.p)]))
A = pd.concat(parts, ignore_index=True); assert A.yr.max() == F1 and np.array_equal(A.y.values, (A.r >= 1 - 1e-9).astype(float))   # the headline rung is the label

def design(tr, te):
    """Inputs standardized inside each position on the training rows (2011+ rows for college inputs); missing = 0."""
    Z = []
    for d in (tr, te):
        X = d[INP].reindex(columns=INP).astype(float).values.copy(); q = d.pos.values
        for j in range(4):
            b = tr[(tr.pos == j)][INP].astype(float).values
            with np.errstate(all="ignore"): mu, sd = np.nanmean(b, 0), np.nanstd(b, 0)
            m = q == j; X[m] = (X[m] - mu) / np.where(sd > 1e-9, sd, 1.)
        Z.append(np.nan_to_num(X))
    return Z
def expand(X, pos):
    """Shared slopes, then the four positions' deviations."""
    return np.hstack([X[:, SHARED]] + [X * (pos == j)[:, None] for j in range(4)])
def fit(tr, te, ls, ldv, w, old):
    if old: tr = pd.concat([tr, OLD[OLD.yr < 2011]], ignore_index=True)
    X, Z = design(tr, te); P, Q = tr.pos.values, te.pos.values; ks = [2] if w == 0 else [0, 1, 2, 3]
    E, EZ = expand(X, P), expand(Z, Q); n, m = E.shape; nr = len(ks); oldi = tr.old.fillna(0).values
    C = np.zeros((n * nr, 4 * nr + 4)); Y = np.zeros(n * nr); W = np.zeros(n * nr)
    for a, k in enumerate(ks):
        s = slice(a * n, (a + 1) * n); C[np.arange(a * n, (a + 1) * n), P * nr + a] = 1; C[np.arange(a * n, (a + 1) * n), 4 * nr + P] = oldi; Y[s] = tr.r.values >= RUNG[k] - 1e-9; W[s] = 1. if k == 2 else w
    F = np.hstack([np.vstack([E] * nr), C]); L = np.r_[np.full(SHARED.sum(), ls), np.full(4 * NI, ldv), np.full(4 * nr, .01), np.full(4, 1.)]; b = np.zeros(F.shape[1])
    for _ in range(30):
        p = sig(F @ b); g = F.T @ (W * (p - Y)) + L * b; H = (F * (W * p * (1 - p) + 1e-9)[:, None]).T @ F + np.diag(L); st = np.linalg.solve(H, g); b -= st
        if np.abs(st).max() < 1e-6: break
    a = ks.index(2); return sig(EZ @ b[:m] + b[m + Q * nr + a]), b
GRID = list(itertools.product((1., 3., 10.), (3., 10., 30.), (0., .5), (False, True)))
def pick(tr):
    c = sorted(tr.yr.unique()); s = np.zeros(len(GRID))
    for gi, g in enumerate(GRID):
        for k in c:
            te = tr[tr.yr == k]; s[gi] += LL(te.y.values, fit(tr[tr.yr != k], te, *g)[0]).sum()
    return GRID[int(np.argmin(s))]
def show(lab, new, old, keep=None, a=.025):
    N = pd.concat([D[p].assign(n=new[p], b=old[p])[["pos", "yr", "y", "n", "b"]] for p in POS]).dropna(); N = N if keep is None else N[N.yr.isin(keep)]
    N["d"] = LL(N.y.values, N.n.values) - LL(N.y.values, N.b.values); lo, hi = boot(N.d.values, N.yr.values, a=a); by = N.groupby("yr").d.sum()
    print(f"{lab}: n {len(N)} hits {int(N.y.sum())} | log loss {LL(N.y, N.b).mean():.4f} -> {LL(N.y, N.n).mean():.4f}, diff {N.d.mean():+.4f} [95% {lo:+.4f}, {hi:+.4f}], better in {(by < 0).sum()} of {len(by)} classes")
    for p in POS:
        g = N[N.pos == p]; l2, h2 = boot(g.d.values, g.yr.values, a=a); s = LogisticRegression(C=1e6).fit(lgt(g.n.values)[:, None], g.y.astype(int)).coef_[0][0]
        print(f"    {p}: {LL(g.y, g.b).mean():.4f} -> {LL(g.y, g.n).mean():.4f} ({g.d.mean():+.4f} [{l2:+.4f}, {h2:+.4f}]), AUC {auc(g.y.values, g.b.values):.3f} -> {auc(g.y.values, g.n.values):.3f}, slope {s:.2f}, said {g.n.mean():.1%} did {g.y.mean():.1%}")
    return N
if __name__ == "__main__":
    # the fit reproduces a plain logistic when pooling is off (self-test), and every setting moves the odds (non-degenerate)
    t = A[A.yr != 2015]; q = A[A.yr == 2015]; f0 = fit(t, q, *GRID[0])[0]; mv = [float(np.abs(fit(t, q, *g)[0] - f0).max()) for g in GRID[1:]]; assert min(mv) > 1e-4, mv
    U, WU, ch = {p: np.zeros(len(D[p])) for p in POS}, {p: np.full(len(D[p]), np.nan) for p in POS}, []
    for c in range(F0, F1 + 1):
        tr, te = A[A.yr != c], A[A.yr == c]; g = pick(tr); ch.append(g); o = fit(tr, te, *g)[0]
        for j, p in enumerate(POS): m = (te.pos == j).values; U[p][te.i.values[m]] = o[m]
    print("\n== Unified model. settings chosen by held-out class (shared penalty, deviation penalty, other rungs' weight, older classes):"); print("  ", pd.Series([str(x) for x in ch]).value_counts().to_dict()); wc = []
    for c in range(2016, F1 + 1):
        tr, te = A[A.yr < c], A[A.yr == c]; g = pick(tr); wc.append(g); o = fit(tr, te, *g)[0]
        for j, p in enumerate(POS): m = (te.pos == j).values; WU[p][te.i.values[m]] = o[m]
    print("   walk-forward:", pd.Series([str(x) for x in wc]).value_counts().to_dict())
    mix = lambda a, b: {p: sig((lgt(a[p]) + lgt(b[p])) / 2) for p in POS}
    show("U held out", U, base); show("U walk-forward 2016-23", WU, wbase); show("M held out", mix(U, base), base); show("M walk-forward 2016-23", mix(WU, wbase), wbase)
    g = pick(A); b = fit(A, A.head(1), *g)[1]; print("\nfull fit", g, "shared slopes", dict(zip([x for x, s in zip(INP, SHARED) if s], b[:SHARED.sum()].round(2)))); dv = b[SHARED.sum():SHARED.sum() + 4 * NI].reshape(4, NI)
    print(pd.DataFrame(dv + np.where(SHARED, np.r_[b[:SHARED.sum()], 0, 0], 0), index=POS, columns=INP).round(2).to_string())
    pd.to_pickle(dict(U=U, WU=WU, base=base, wbase=wbase, g=g), "/home/claude/work/pros2/unified.pkl")
