"""PLAN.md amendment 2: the mix on early-week numbers. usage: RAW_DIR=... LAB_DIR=... python3 midweek.py (runs the frozen confirmation once more for its models)"""
import os, sys, json
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [HERE, os.path.dirname(HERE)]
from stamp import stamp
print(stamp(__file__))
import contextlib, io
from datetime import datetime, timezone
from zoneinfo import ZoneInfo
with contextlib.redirect_stdout(io.StringIO()):
    from confirm import *          # the frozen forms: G, F, FE, fr, fh, curve
from join import ids
rng = np.random.default_rng(41); BAND = [0, 3, 6, 10, 15, 60]
# 1. the real moves, first run of the week to last run before his kickoff
g = pd.read_csv(RAW_ + '/games.csv', low_memory=False); g = g[(g.season == 2026) & (g.game_type == 'REG')]; ET = ZoneInfo('America/New_York'); FIX = {'LAR': 'LA', 'OAK': 'LV'}; mv = []
for w in (13, 14, 15):
    ko = {}
    for r in g[g.week == w].itertuples(): ko[r.home_team] = ko[r.away_team] = datetime.strptime(f'{r.gameday} {r.gametime}', '%Y-%m-%d %H:%M').replace(tzinfo=ET).astimezone(timezone.utc)
    seen = {}
    for s in sorted(json.load(open(f'{REPO_}/data/projlog/2026-w{w}.json'))['snaps'], key=lambda s: s['run']):
        run = datetime.strptime(s['run'], '%Y-%m-%dT%H:%MZ').replace(tzinfo=timezone.utc)
        for sid, v in s['p'].items():
            t = ko.get(FIX.get(v[5], v[5]))
            if t is not None and run < t and v[0] is not None and v[2]: seen.setdefault(sid, []).append((s['run'], v[0], v[2], v[6]))
    for sid, L in seen.items():
        if len(L) > 1 or w == 13: mv.append((w, sid, L[0][3], L[0][1], L[-1][1], L[0][2], L[-1][2]))
M = pd.DataFrame(mv, columns=['week', 'sid', 'position', 'o1', 'o2', 's1', 's2']); M = M[M.position.isin(POS)]; T = M[M.week >= 14].assign(ds=lambda x: x.s2 - x.s1, do=lambda x: x.o2 - x.o1); T['b'] = pd.cut(T.s2, BAND, labels=False)
print(f"moves, Weeks 14-15, {len(T)} players: Sleeper within 0.05 {(T.ds.abs() <= .05).mean():.0%}, average {T.ds.abs().mean():.2f}, 2+ {(T.ds.abs() >= 2).mean():.0%}; ours average {T.do.abs().mean():.2f}")
P = {k: v[['ds', 'do']].values for k, v in T.groupby(['position', 'b'])}; PP = {k: v[['ds', 'do']].values for k, v in T.groupby('position')}


def early(x, s1, o1):
    """x with Sleeper's number s1 and ours o1 in place of the last ones; the stat line scaled with Sleeper's number"""
    y = x.copy(); k = np.where(x.sl > .3, np.clip(s1 / x.sl.clip(lower=.3), 0, 6), 1.0)
    for c in LINE: y[c] = y[c] * k
    y['sl'] = s1; y['oursf'] = np.where(x.has_ours > 0, o1, s1); y['gap'] = y.oursf - y.sl; y['inc'] = y.sl + y.w * y.gap
    for c in ('ep', 'epgap', 'ecr_sd'): y[c] = np.nan
    y['base'] = y.inc; return y


def fitted(S):
    """the season's frozen models (fit with the ranks in, as the confirmation did), as a function of the rows"""
    tr = G[G.season < S].copy(); tc = tr[tr.season >= 2020]; tr['ep'] = curve(tc, tr); tr['E'] = (tr.inc + WE * (tr.ep - tr.inc)).fillna(tr.inc); tr['base'] = tr.E; tr['epgap'] = tr.ep - tr.sl
    R = {}
    for p in POS:
        t = tr[tr.position == p]; ff = [c for c in FE if t[c].notna().any() and t[c].nunique() > 1]; R[p] = (ff, make_pipeline(SimpleImputer(strategy='median'), StandardScaler(), Ridge(alpha=3000.)).fit(t[ff], t.ppr - t.base))
    h = HistGradientBoostingRegressor(max_depth=3, learning_rate=.03, max_iter=150, min_samples_leaf=200, l2_regularization=50., random_state=42).fit(tr[FE + ['isQB', 'isRB', 'isWR']], tr.ppr - tr.base)
    def shown(te):
        o = pd.Series(0.0, index=te.index)
        for p in POS:
            m = te.position == p
            if m.any(): o[m] = R[p][1].predict(te.loc[m, R[p][0]])
        return (te.inc + np.where(te.has_ours > 0, (o + h.predict(te[FE + ['isQB', 'isRB', 'isWR']])) / 2, 0)).clip(lower=0)
    return shown


# 2. 2022-2025 with those moves put back
out = []; MODEL = {}
for S in (2022, 2023, 2024, 2025, 2026):
    f = MODEL[S] = fitted(S)
    if S == 2026: continue
    te = G[G.season == S].copy(); b = pd.cut(te.sl, BAND, labels=False); z = early(te, te.sl.values, te.oursf.values); out.append(pd.DataFrame({'draw': -1, 'season': S, 'week': te.week, 'player_id': te.player_id, 'position': te.position, 'ppr': te.ppr, 'mix': f(z), 'inc': z.inc, 'sl': z.sl}))
    for d_ in range(20):
        dd = np.zeros((len(te), 2))
        for k, ix in te.groupby([te.position, b]).indices.items():
            pool = P.get(k); pool = pool if pool is not None and len(pool) >= 10 else PP[k[0]]; dd[ix] = pool[rng.integers(0, len(pool), len(ix))]
        z = early(te, (te.sl.values - dd[:, 0]).clip(.05), (te.oursf.values - dd[:, 1]).clip(0)); out.append(pd.DataFrame({'draw': d_, 'season': S, 'week': te.week, 'player_id': te.player_id, 'position': te.position, 'ppr': te.ppr, 'mix': f(z), 'inc': z.inc, 'sl': z.sl}))
Z = pd.concat(out)


def line(q, lab):
    e = (q.mix - q.ppr) ** 2 - (q.inc - q.ppr) ** 2; best = None
    for nm, key in (('player', q.player_id), ('season-week', q.season * 100 + q.week)):
        t = pd.DataFrame({'e': e.values, 'n': 1.0}).groupby(key.values).sum().values; ix = rng.integers(0, len(t), (3000, len(t))); v = t[ix].sum(1); v = v[:, 0] / v[:, 1]; lo, hi = np.percentile(v, [2.5, 97.5]); best = (lo, hi, nm) if best is None or hi - lo > best[1] - best[0] else best
    s = e.groupby(q.season).mean(); r = lambda c: ((q[c] - q.ppr) ** 2).mean() ** .5
    print(f"{lab:44s} RMSE Sleeper {r('sl'):.3f}, blend {r('inc'):.3f}, mix {r('mix'):.3f} | mix against blend {e.mean():+.4f} [{best[0]:+.4f}, {best[1]:+.4f}] ({best[2]} clusters), better in {(s < 0).sum()} of {len(s)} | " + ' '.join(f"{p} {e[q.position == p].mean():+.3f}" for p in POS)); return e.mean(), best[1], (s < 0).sum()


print("\n2022-2025"); line(Z[Z.draw < 0], "last numbers before kickoff (as confirmed)"); v = line(Z[Z.draw >= 0], "early-week numbers (20 draws)")
print("=> amendment 2:", "HOLDS, nothing changes" if v[0] < 0 and v[1] < 0 and v[2] >= 3 else "DOES NOT HOLD: the mix is for game-day runs only")
# 3. the real first runs of 2026 Weeks 13-15
m = {v: k for k, v in ids().items()}; M['player_id'] = M.sid.map(m); X = G[(G.season == 2026) & G.week.between(13, 15) & (G.has_ours > 0)].merge(M[['week', 'player_id', 'o1', 'o2', 's1', 's2']], on=['week', 'player_id']); X = X[(X.s1 > 0) & (X.s2 > 0)].reset_index(drop=True)
print("\n2026 Weeks 13-15, real snapshots (graded on the same", len(X), "player-games)")
for lab, a, c in (("the week's first run", 's1', 'o1'), ("last run before kickoff", 's2', 'o2')):
    y = early(X, X[a].values, X[c].values); line(pd.DataFrame({'season': 2026, 'week': X.week, 'player_id': X.player_id, 'position': X.position, 'ppr': X.ppr, 'mix': MODEL[2026](y), 'inc': y.inc, 'sl': y.sl}), lab)
