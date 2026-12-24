# Who will still be there at your pick? Plan and pass rule: PLAN.md, filed with this script before any scored run. Prints pooled numbers only.
# usage: python3 -I rookie_lasts.py KTC_WEEKLY_DIR DRAFTS_DIR LEAGUES_JSON SLEEPER_PLAYERS_JSON     (all private or public archives, not committed)
#        the same with --curve at the end     (revision 1: the plain curve on rank)
#        the same with --live at the end      (revision 2: a draft under way)
#        python3 -I rookie_lasts.py --selftest
import csv, datetime as dt, glob, json, os, re, sys
import numpy as np
from scipy.optimize import minimize
D = lambda s: dt.date.fromisoformat(s)
NFL = {2025: D('2025-04-27'), 2026: D('2026-04-26')}; NEAR = {2025: 12, 2026: 8}; POS = ['WR', 'QB', 'RB', 'TE']; NS = [4, 7, 10, 13, 16, 19, 22, 25, 31, 37]; TOP = 48; SIMS = 4000; NB = 2000
BANDS = [(0, .05), (.05, .2), (.2, .4), (.4, .6), (.6, .8), (.8, .95), (.95, 1.0001)]

def lists(d):
    L = {}
    for f in sorted(glob.glob(os.path.join(d, 'ktc_*.csv'))):
        L[D(re.search(r'ktc_(\d{4}-\d\d-\d\d)', f).group(1))] = {r['player_id']: (float(r['ktc_value'] or 0), r['position']) for r in csv.DictReader(open(f, encoding='utf-8')) if r['position'] in POS and r['player_id'] not in ('', 'NA') and float(r['ktc_value'] or 0) > 0}
    return L
def near(L, day, yr):
    k = [d for d in L if d >= NFL[yr] and d.year == yr and abs((d - day).days) <= NEAR[yr]]
    return min(k, key=lambda d: (abs((d - day).days), d)) if k else None
def load(ktc, drafts, leagues, players):
    L = lists(ktc); P = json.load(open(players)); ry = {str(i): str((p.get('metadata') or {}).get('rookie_year') or '') for i, p in (P.items() if isinstance(P, dict) else ((p['player_id'], p) for p in P))}
    lg = json.load(open(leagues)); tep = {}; own = {}
    for l in lg.values(): tep[l['id']] = tep[l['prev']] = float(l['tep'] or 0); own[l['id']] = own[l['prev']] = l['id']
    out, why = [], {}
    def no(k): why[k] = why.get(k, 0) + 1
    for f in sorted(glob.glob(os.path.join(drafts, '*.json'))):
        yr, lid = os.path.basename(f)[:-5].split('_'); yr = int(yr)
        for d in json.load(open(f)):
            pk = [p for p in sorted(d['picks']) if not p[6]]
            if d['teams'] != 12: no('not 12 teams'); continue
            if len(pk) < 24: no('under 24 picks'); continue
            if np.mean([ry.get(str(p[3])) == str(yr) for p in pk]) < .9: no('not a rookie draft'); continue
            if not d['start']: no('no start date'); continue
            day = dt.datetime.fromtimestamp(d['start'] / 1000, dt.timezone.utc).date()
            if not (NFL[yr] <= day <= D(f'{yr}-08-31')): no('outside the NFL draft to August 31'); continue
            k = near(L, day, yr)
            if not k: no('no list near'); continue
            out.append({'yr': yr, 'lg': own[lid], 'tep': tep[lid] >= .5, 'list': k, 'picks': [str(p[3]) for p in pk]})
    B = {}
    for x in out:
        k = (x['list'], x['yr'])
        if k not in B:
            b = sorted(((v, i, p) for i, (v, p) in L[x['list']].items() if ry.get(i) == str(x['yr'])), reverse=True); B[k] = {'id': [i for _, i, _ in b], 'v': np.array([v for v, _, _ in b]), 'pos': np.array([POS.index(p) for _, _, p in b])}
        x['b'] = B[k]; ix = {i: n for n, i in enumerate(x['b']['id'])}; x['seq'] = np.array([ix.get(p, -1) for p in x['picks']])
    return out, why

# params: b, someone else's log weight (against a value of 1,000), then QB, RB, TE, TE extra in premium leagues
def logw(b, tep, q): 
    w = q[0] * np.log(b['v'] / 1000.)
    if len(q) > 2: g = np.array([0, q[2], q[3], q[4]]); w = w + g[b['pos']] + (q[5] * (b['pos'] == 3) if tep else 0)
    return w
def feats(x, pos):   # one row a rookie: log value, then QB, RB, TE, TE in a premium league (the "someone else" weight is the second parameter)
    b = x['b']; F = [np.log(b['v'] / 1000.)] + ([1. * (b['pos'] == 1), 1. * (b['pos'] == 2), 1. * (b['pos'] == 3), 1. * ((b['pos'] == 3) & x['tep'])] if pos else []); return np.stack(F, 1)
def grid_of(x):      # who is still there at each pick
    if x.get('left') is None:
        m = len(x['b']['v']); L = np.ones((len(x['seq']), m), bool)
        for t, i in enumerate(x['seq']):
            if i >= 0: L[t + 1:, i] = False
        x['left'] = L
    return x['left']
def nll(q, X, grad=False):   # log loss a pick, and its slope: a sequence of choices, each in proportion to exp(features x parameters)
    pos = len(q) > 2; th = np.r_[q[0], q[2:]]; s = 0.; n = 0; g = np.zeros(len(q))
    for x in X:
        F = feats(x, pos); W = grid_of(x) * np.exp(F @ th); o = np.exp(q[1]); tot = W.sum(1) + o; seq = x['seq']; h = seq >= 0; t = np.arange(len(seq)); s -= np.log(W[t[h], seq[h]]).sum() + (~h).sum() * q[1] - np.log(tot).sum(); n += len(seq)
        if grad: e = (W / tot[:, None]).sum(0) @ F; c = F[seq[h]].sum(0); d = e - c; g[0] += d[0]; g[1] += (o / tot).sum() - (~h).sum(); g[2:] += d[1:]
    return (s / n, g / n) if grad else s / n
def fit(X, pos):
    r = minimize(lambda q: nll(q, X, True), [3., 0.] + ([0.] * 4 if pos else []), jac=True, method='BFGS', options={'gtol': 1e-6}); return r.x
def simulate(b, tep, q, nmax, seed=5, sims=SIMS):   # -> chance that each rookie is still there at pick n (before it is made), n = 1..nmax
    r = np.random.default_rng(seed); w = np.exp(logw(b, tep, q)); m = len(w); W = np.tile(w, (sims, 1)); o = np.exp(q[1]); there = np.ones((nmax + 1, m))
    for n in range(1, nmax):
        c = np.cumsum(W, 1); u = r.random(sims) * (c[:, -1] + o); k = (c < u[:, None]).sum(1); hit = k < m; W[np.where(hit)[0], k[hit]] = 0; there[n + 1] = (W > 0).mean(0)
    return there
def cases(X, q):   # one row a (draft, pick, rookie): league, n, rank, said, strict order, there
    memo = {}; R = []
    for x in X:
        k = (x['list'], x['yr'], x['tep'])
        if k not in memo: memo[k] = simulate(x['b'], x['tep'], q, max(NS)) if q is not None else None
        when = {int(i): n + 1 for n, i in enumerate(x['seq']) if i >= 0}
        for n in NS:
            if len(x['seq']) < n - 1: continue
            for i in range(min(TOP, len(x['b']['v']))): R.append((x['lg'], n, i + 1, memo[k][n][i] if q is not None else 0, 1. if i + 1 >= n else 0., 1. if when.get(i, 999) >= n else 0.))
    return R
def curve(R): # P(there) from how far his rank is from the pick: logistic in (rank - n) / sqrt(n), fitted on 2025
    a = np.array([(r[2] - r[1]) / np.sqrt(r[1]) for r in R]); y = np.array([r[5] for r in R]); f = lambda q: np.mean(np.logaddexp(0, -(2 * y - 1) * (q[0] + q[1] * a))); return minimize(f, [0., 1.], method='Nelder-Mead').x
def boot(lg, d, seed=3):
    u, ix = np.unique(np.array(lg), return_inverse=True); s = np.bincount(ix, d); c = np.bincount(ix); r = np.random.default_rng(seed); k = r.integers(0, len(u), (NB, len(u))); return np.percentile(s[k].sum(1) / c[k].sum(1), [5, 95])
def verdict(R, cv):
    lg = [r[0] for r in R]; p, s, y = (np.array([r[i] for r in R], float) for i in (3, 4, 5)); a = np.array([(r[2] - r[1]) / np.sqrt(r[1]) for r in R]); c = 1 / (1 + np.exp(-(cv[0] + cv[1] * a))); bp, bs, bc = ((z - y) ** 2 for z in (p, s, c)); q = boot(lg, bp - bs)
    band = [(lo, hi, int(m.sum()), p[m].mean() if m.any() else 0, y[m].mean() if m.any() else 0) for lo, hi in BANDS for m in [(p >= lo) & (p < hi)]]
    ok = (q[1] < 0, bp.mean() <= bc.mean() + 1e-12, all(abs(x[3] - x[4]) <= .06 for x in band if x[2] >= 200)); return {'model': bp.mean(), 'strict': bs.mean(), 'curve': bc.mean(), 'd': (bp - bs).mean(), 'q': q, 'band': band, 'ok': ok, 'n': len(R)}
def choose(X):
    lg = sorted({x['lg'] for x in X}); fold = {l: i % 5 for i, l in enumerate(np.random.default_rng(1).permutation(lg))}; cv = {}
    for pos in (False, True): cv[pos] = float(np.average([nll(fit([x for x in X if fold[x['lg']] != k], pos), [x for x in X if fold[x['lg']] == k]) for k in range(5)], weights=[sum(len(x['seq']) for x in X if fold[x['lg']] == k) for k in range(5)]))
    return cv, cv[True] < cv[False]

# ---- revision 1: the plain curve on rank
AS = (0., .25, .5, .75, 1.)
def cx(R, a): r = np.array([z[2] for z in R], float); n = np.array([z[1] for z in R], float); return (r - n) / n ** a
def cfit(R, a, two):
    x, y = cx(R, a), np.array([z[5] for z in R]); sd = np.abs(x).mean(); X = np.stack([np.ones_like(x), np.minimum(x, 0) / sd, np.maximum(x, 0) / sd] if two else [np.ones_like(x), x / sd], 1); f = lambda q: (np.mean(np.logaddexp(0, -(2 * y - 1) * (X @ q))), -((2 * y - 1) / (1 + np.exp((2 * y - 1) * (X @ q)))) @ X / len(y))
    q = minimize(f, np.zeros(X.shape[1]), jac=True, method='BFGS').x; q[1:] /= sd; return q
def cp(R, a, two, q): x = cx(R, a); return 1 / (1 + np.exp(-(q[0] + (q[1] * np.minimum(x, 0) + q[2] * np.maximum(x, 0) if two else q[1] * x))))
def cchoose(R):
    lg = sorted({z[0] for z in R}); fold = {l: i % 5 for i, l in enumerate(np.random.default_rng(1).permutation(lg))}; F = np.array([fold[z[0]] for z in R]); y = np.array([z[5] for z in R]); out = {}
    for a in AS:
        for two in (False, True):
            e = np.zeros(len(R))
            for k in range(5): tr = [z for z, f in zip(R, F) if f != k]; te = [z for z, f in zip(R, F) if f == k]; e[F == k] = (cp(te, a, two, cfit(tr, a, two)) - y[F == k]) ** 2
            out[(a, two)] = e.mean()
    return out, min(out, key=out.get)
def cverdict(R, p):
    y, s, n = (np.array([z[i] for z in R], float) for i in (5, 4, 1)); d = (p - y) ** 2 - (s - y) ** 2; q = boot([z[0] for z in R], d); band = [(lo, hi, int(m.sum()), p[m].mean() if m.any() else 0, y[m].mean() if m.any() else 0) for lo, hi in BANDS for m in [(p >= lo) & (p < hi)]]; e = n <= 12
    return {'m': ((p - y) ** 2).mean(), 's': ((s - y) ** 2).mean(), 'd': d.mean(), 'q': q, 'band': band, 'early': d[e].mean(), 'ok': (q[1] < 0, all(abs(b[3] - b[4]) <= .06 for b in band if b[2] >= 200), d[e].mean() <= .002)}

# ---- revision 2: a draft under way
KS, MS = (3, 6, 12, 18, 24), (2, 4, 6, 9, 13)
def states(X):   # league, picks made, picks from now, overall pick, rank among those left, there, strict order
    R = []
    for x in X:
        seq = x['seq']; when = {int(i): t + 1 for t, i in enumerate(seq) if i >= 0}; m0 = min(TOP + 24, len(x['b']['v']))
        for k in KS:
            gone = {int(i) for i in seq[:k] if i >= 0}; left = [i for i in range(m0) if i not in gone][:30]
            for m in MS:
                n = k + m
                if len(seq) < n - 1: continue
                for r, i in enumerate(left): R.append((x['lg'], k, m, n, r + 1, 1. if when.get(i, 999) >= n else 0., 1. if r + 1 >= m else 0.))
    return R
def lx(R, a, c): r, m, n = (np.array([z[i] for z in R], float) for i in (4, 2, 3)); return (r - m) / (m ** a * n ** c)
def lfit(R, a, c):
    x, y = lx(R, a, c), np.array([z[5] for z in R]); sd = np.abs(x).mean(); X = np.stack([np.ones_like(x), np.minimum(x, 0) / sd, np.maximum(x, 0) / sd], 1); f = lambda q: (np.mean(np.logaddexp(0, -(2 * y - 1) * (X @ q))), -((2 * y - 1) / (1 + np.exp((2 * y - 1) * (X @ q)))) @ X / len(y)); q = minimize(f, np.zeros(3), jac=True, method='BFGS').x; q[1:] /= sd; return q
def lp(R, a, c, q): x = lx(R, a, c); return 1 / (1 + np.exp(-(q[0] + q[1] * np.minimum(x, 0) + q[2] * np.maximum(x, 0))))
def lchoose(R):
    lg = sorted({z[0] for z in R}); fold = {l: i % 5 for i, l in enumerate(np.random.default_rng(1).permutation(lg))}; F = np.array([fold[z[0]] for z in R]); y = np.array([z[5] for z in R]); out = {}
    for a in (.25, .5, .75, 1.):
        for c in (0., .25, .5):
            e = np.zeros(len(R))
            for k in range(5): tr = [z for z, f in zip(R, F) if f != k]; te = [z for z, f in zip(R, F) if f == k]; e[F == k] = (lp(te, a, c, lfit(tr, a, c)) - y[F == k]) ** 2
            out[(a, c)] = e.mean()
    return out, min(out, key=out.get)
def lbands(R, p): y = np.array([z[5] for z in R]); return [(lo, hi, int(m.sum()), p[m].mean() if m.any() else 0, y[m].mean() if m.any() else 0) for lo, hi in BANDS for m in [(p >= lo) & (p < hi)]]
def lverdict(R, p):
    y, s = (np.array([z[i] for z in R]) for i in (5, 6)); d = (p - y) ** 2 - (s - y) ** 2; q = boot([z[0] for z in R], d); live = lbands(R, p); return {'m': ((p - y) ** 2).mean(), 's': ((s - y) ** 2).mean(), 'd': d.mean(), 'q': q, 'live': live, 'ok': (q[1] < 0, all(abs(x[3] - x[4]) <= .06 for x in live if x[2] >= 200))}

def selftest():
    ok = n = 0
    def t(m, c, x=''):
        nonlocal ok, n; n += 1; ok += bool(c); print(('ok   ' if c else 'FAIL ') + m + (f'  ({x})' if x != '' else ''))
    r = np.random.default_rng(2); mk = lambda s: {'v': np.sort(np.random.default_rng(s).lognormal(7.6, .55, 60).clip(500, 9000))[::-1].copy(), 'pos': np.random.default_rng(s + 9).integers(0, 4, 60), 'id': [str(i) for i in range(60)]}
    def world(q, yr, m, b, seed):
        r = np.random.default_rng(seed); X = []
        for g in range(m):
            tep = bool(g % 2); lw = logw(b, tep, q); w = np.exp(lw - lw.max()); o = np.exp(q[1] - lw.max()); seq = []
            for _ in range(48):
                c = np.cumsum(w / w.max() if w.max() > 0 else w); u = r.random() * (c[-1] + o / max(w.max(), 1e-300)); k = int((c < u).sum())
                if k < 60: w[k] = 0; seq.append(k)
                else: seq.append(-1)
            X.append({'yr': yr, 'lg': f'L{g}', 'tep': tep, 'list': yr, 'b': b, 'seq': np.array(seq)})
        return X
    true = [4., -1.5, .3, -.2, -.3, .4]; A, B = world(true, 2025, 60, mk(1), 3), world(true, 2026, 120, mk(2), 4); q = fit(A, True); t('the fit finds the people it was made from', abs(q[0] - 4) < .3 and all(abs(q[i] - true[i]) < .3 for i in (2, 3, 4, 5)), ', '.join(f'{z:.2f}' for z in q)); e = 1e-5; g = nll(q + .3, A[:5], True)[1]; t('the slope is right', all(abs((nll(q + .3 + e * np.eye(6)[i], A[:5]) - nll(q + .3 - e * np.eye(6)[i], A[:5])) / (2 * e) - g[i]) < 1e-5 for i in range(6)))
    cv, pos = choose(A); v = verdict(cases(B, q), curve(cases(A, None))); t('position factors are chosen when they are real', pos, f'{cv[True]:.4f} against {cv[False]:.4f}'); t('drafts like the ones it learned from pass all three', all(v['ok']), f"{v['model']:.4f} against {v['strict']:.4f} strict, {v['curve']:.4f} curve")
    w = verdict(cases(world([1.2, -1.5, 0, 0, 0, 0], 2026, 120, mk(2), 5), q), curve(cases(A, None))); t('drafts far looser than the ones it learned from fail the bands', not w['ok'][2]); z = verdict(cases([{**x, 'seq': np.arange(48), 'left': None} for x in B], q), curve(cases(A, None))); t('drafts in strict KTC order fail the first check', not z['ok'][0] and z['strict'] < 1e-9, f"{z['strict']:.4f}")
    S = simulate(mk(2), False, q, 37); t('nobody gone before pick 1; one player a pick goes, or someone else', np.allclose(S[1], 1) and all(0 <= (60 - S[k].sum()) <= k - 1 + 1e-9 for k in range(1, 38)) and all((S[k + 1] <= S[k] + 1e-12).all() for k in range(1, 37)))
    RA, RB = cases(A, None), cases(B, None); o, (a, two) = cchoose(RA); cq = cfit(RA, a, two); cv2 = cverdict(RB, cp(RB, a, two, cq)); t('the curve: chosen and fitted on one class, passes on drafts of the same kind', all(cv2['ok']) and len(set(o.values())) == len(o), f"a {a}, {'two slopes' if two else 'one'}; {cv2['m']:.4f} against {cv2['s']:.4f}"); RL = cases(world([1.2, -1.5, 0, 0, 0, 0], 2026, 120, mk(2), 5), None); t('the curve: far looser drafts fail its bands', not cverdict(RL, cp(RL, a, two, cq))['ok'][1]); RS = cases([{**x, 'seq': np.arange(48), 'left': None} for x in B], None); t('the curve: strict drafts fail it', not cverdict(RS, cp(RS, a, two, cq))['ok'][0])
    rk = np.arange(1, 61); wob = lambda n, seed: [{**B[0], 'lg': f'L{g}', 'seq': np.argsort(rk + .45 * rk ** .75 * np.random.default_rng(seed + g).logistic(size=60))[:48], 'left': None} for g in range(n)]; SA, SB = states(wob(120, 100)), states(wob(200, 900)); o3, (a3, c3) = lchoose(SA); q3 = lfit(SA, a3, c3); v3 = lverdict(SB, lp(SB, a3, c3, q3)); t('a draft under way: passes on drafts that wobble around KTC\'s order, more the later it gets', all(v3['ok']) and len(set(o3.values())) == 12, f"a {a3}, c {c3}; {v3['m']:.4f} against {v3['s']:.4f}"); SL = states(world([1.2, -1.5, 0, 0, 0, 0], 2026, 120, mk(2), 5)); t('a draft under way: far looser drafts fail its bands', not lverdict(SL, lp(SL, a3, c3, q3))['ok'][1])
    x0 = {**B[0], 'seq': np.array([2, 0, -1, 1, 5, 3, 4] + list(range(6, 30))), 'left': None}; Z = [z for z in states([x0]) if z[1] == 6]; t('ranks count from what is left, and someone else\'s pick takes nobody off the board', [z[4] for z in Z[:3]] == [1, 2, 3] and Z[0][5] == (1. if x0['seq'][6] != 4 else 0.) and len({(z[2], z[4]) for z in Z}) == len(Z), str(Z[0][2:6]))
    LL = {D('2026-04-21'): {}, D('2026-05-02'): {}, D('2026-05-05'): {}}; t('the list: never one from before the NFL draft, never more than 8 days off', near(LL, D('2026-04-28'), 2026) == D('2026-05-02') and near(LL, D('2026-05-20'), 2026) is None and near(LL, D('2026-05-04'), 2026) == D('2026-05-05'))
    print(f'{ok} of {n} passed'); sys.exit(0 if ok == n else 1)

if __name__ == '__main__':
    if sys.argv[1] == '--selftest': selftest()
    X, why = load(*sys.argv[1:5]); A = [x for x in X if x['yr'] == 2025]; B = [x for x in X if x['yr'] == 2026]; pct = lambda z: f'{100 * z:.0f}%'
    print(f"WHO WILL STILL BE THERE. {len(X)} rookie drafts of public 12-team superflex leagues: {len(A)} of 2025 to learn from ({sum(len(x['seq']) for x in A)} picks), {len(B)} of 2026 to test on ({sum(len(x['seq']) for x in B)} picks)\n  left out: " + ', '.join(f'{k} {v}' for k, v in sorted(why.items(), key=lambda z: -z[1])))
    if '--live' in sys.argv:
        SA, SB = states(A), states(B); o, (a, c) = lchoose(SA); q = lfit(SA, a, c); p = lp(SB, a, c, q); v = lverdict(SB, p)
        print('  2025, five folds, squared error: ' + ', '.join(f'a {k[0]:g} c {k[1]:g} {e:.5f}' for k, e in o.items()) + f"\n  -> a {a:g}, c {c:g}: {', '.join(f'{z:.3f}' for z in q)}")
        print(f"LOOK 3, the 2026 drafts under way: {len(SB)} cases. Squared error {v['m']:.4f}, strict KTC order {v['s']:.4f} ({v['d']:+.4f} [{v['q'][0]:+.4f}, {v['q'][1]:+.4f}])")
        for lo, hi, m, s0, z in v['live']: print(f"  said {pct(lo)} to {pct(min(hi, 1))}: {m} cases, said {pct(s0)}, there {pct(z)}")
        print(f"  checks: beats strict order {v['ok'][0]}, every band within 6 points {v['ok'][1]}\n  RULE -> {'PASS' if all(v['ok']) else 'no'}")
        for k in KS: print(f'  after {k} picks, squared error: ' + ', '.join(f"{m} from now {np.mean([(pp - z[5]) ** 2 for z, pp in zip(SB, p) if z[1] == k and z[2] == m]):.3f} (strict {np.mean([(z[6] - z[5]) ** 2 for z in SB if z[1] == k and z[2] == m]):.3f})" for m in MS))
        sys.exit(0)
    if '--curve' in sys.argv:
        RA, RB = cases(A, None), cases(B, None); o, (a, two) = cchoose(RA); q = cfit(RA, a, two); p = cp(RB, a, two, q); v = cverdict(RB, p); y = np.array([z[5] for z in RB]); n_ = np.array([z[1] for z in RB]); rk = np.array([z[2] for z in RB])
        print('  2025, five folds, squared error: ' + ', '.join(f"a {k[0]:g} {'two slopes' if k[1] else 'one'} {e:.5f}" for k, e in o.items()) + f"\n  -> a {a:g}, {'two slopes' if two else 'one slope'}: {', '.join(f'{z:.3f}' for z in q)}")
        print(f"LOOK 2, the plain curve on the 2026 class: {len(RB)} cases. Squared error {v['m']:.4f}, strict KTC order {v['s']:.4f} ({v['d']:+.4f} [{v['q'][0]:+.4f}, {v['q'][1]:+.4f}]); picks 1 to 12 {v['early']:+.4f} against strict")
        for lo, hi, m, s, z in v['band']: print(f"  said {pct(lo)} to {pct(min(hi, 1))}: {m} cases, said {pct(s)}, there {pct(z)}")
        print(f"  checks: beats strict order {v['ok'][0]}, every band within 6 points {v['ok'][1]}, picks 1 to 12 {v['ok'][2]}\n  RULE -> {'PASS' if all(v['ok']) else 'no'}")
        for n in (4, 7, 10, 13, 19, 25, 37): print(f'  at pick {n}, there when his KTC rank is: ' + ', '.join(f"{k} {pct(y[(n_ == n) & (rk == k)].mean())} (said {pct(p[(n_ == n) & (rk == k)].mean())})" for k in range(max(1, n - 6), n + 7, 2)))
        sys.exit(0)
    cv, pos = choose(A); q = fit(A, pos); print(f"  2025, five folds, log loss a pick: value only {cv[False]:.4f}, with positions {cv[True]:.4f} -> {'with positions' if pos else 'value only'}; b {q[0]:.2f}, someone else {q[1]:.2f}" + (f", QB x{np.exp(q[2]):.2f}, RB x{np.exp(q[3]):.2f}, TE x{np.exp(q[4]):.2f} (premium leagues x{np.exp(q[4] + q[5]):.2f}), WR x1" if pos else ''))
    R = cases(B, q); c = curve(cases(A, None)); v = verdict(R, c)
    print(f"THE LOOK, the 2026 class: {v['n']} cases. Squared error: this {v['model']:.4f}, strict KTC order {v['strict']:.4f} ({v['d']:+.4f} [{v['q'][0]:+.4f}, {v['q'][1]:+.4f}]), a plain curve on rank {v['curve']:.4f}")
    for lo, hi, m, s, y in v['band']: print(f"  said {pct(lo)} to {pct(min(hi, 1))}: {m} cases, said {pct(s)}, there {pct(y)}")
    print(f"  checks: beats strict order {v['ok'][0]}, no worse than the curve {v['ok'][1]}, every band within 6 points {v['ok'][2]}\n  RULE -> {'PASS' if all(v['ok']) else 'no'}")
    def best_taken(Y, lo, hi):
        h = n = 0
        for x in Y:
            gone = set()
            for t0, i in enumerate(x['seq'][:hi]):
                if t0 >= lo: k = next((j for j in range(len(x['b']['v'])) if j not in gone), None); h += i == k; n += 1
                if i >= 0: gone.add(int(i))
        return h / n
    print('REPORTED. The best left by KTC is the pick: ' + '; '.join(f"{yr} round 1 {pct(best_taken(Y, 0, 12))}, round 2 {pct(best_taken(Y, 12, 24))}, round 3 {pct(best_taken([x for x in Y if len(x['seq']) >= 36], 24, 36))}" for yr, Y in ((2025, A), (2026, B))))
    p, y, n_, rk = (np.array([r[i] for r in R]) for i in (3, 5, 1, 2))
    for a, b in ((1, 13), (13, 25), (25, 38)): m = (n_ >= a) & (n_ < b); print(f"  picks {a} to {b - 1}: squared error {np.mean((p[m] - y[m]) ** 2):.4f}, strict {np.mean((np.array([r[4] for r in R])[m] - y[m]) ** 2):.4f}")
    for n in (7, 13, 25): print(f'  at pick {n}, there when his KTC rank is: ' + ', '.join(f"{k} {pct(y[(n_ == n) & (rk == k)].mean())} (said {pct(p[(n_ == n) & (rk == k)].mean())})" for k in range(max(1, n - 5), n + 6, 2)))
