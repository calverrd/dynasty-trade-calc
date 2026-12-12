"""Round 2 (controls). Breakpoint windows (a common "since Week 8" / "games with Herbert" samples) vs the Role Forecast's fixed last-4 window.
Target: next-4-games PPR PPG (what the site's Role Forecast is fit on). Inputs: the Role Forecast's own five (snap share, rush share,
target share, air-yard share, PPR PPG), computed over different windows. Context for a game = (team's starting QB = most pass
attempts, the set of same-position teammates with a real role who played: 2+ earlier games that season at 5+ XFP a game).
The breakpoint run = his consecutive games ending now with the same context. Variants:
  A  since the breakpoint: the whole run if it has 2+ games, else the last 4
  B  last 4, cut at the breakpoint: the last min(run, 4) games if the run has 2+, else the last 4
  C  A, and his own missed team games also break the run (return from injury)
  AB both windows' inputs side by side (10 inputs), the model decides
Scored on held-out seasons (earlier seasons only; other seasons), all windows and the windows where the breakpoint window differs,
season by season, both halves, against the fixed window, plus a placebo (the breakpoint run length shuffled within season)."""
import json, numpy as np, pandas as pd, warnings; warnings.filterwarnings('ignore')
from sklearn.linear_model import Ridge
rng = np.random.default_rng(7)
R = []
for y in range(2016, 2026):
    d = json.load(open(f'/home/claude/rbrepo/data/stats/{y}.json')); C = d['cols']
    for pid, p in d['players'].items():
        for row in p['rows']:
            r = dict(zip(C, row)); r.update(pid=pid, pos=p['pos'], yr=y); R.append(r)
df = pd.DataFrame(R); num = [c for c in df.columns if c not in ('tm', 'opp', 'pid', 'pos')]
df[num] = df[num].apply(pd.to_numeric, errors='coerce').fillna(0)
df['ppr'] = 0.04 * df.py + 4 * df.ptd - 2 * df.int + 0.1 * (df.ry + df.cy) + 6 * (df.rtd + df.ctd + df.sttd) + df.rec + 2 * (df.p2 + df.r2 + df.c2) - 2 * df.fl
tc = df.groupby(['yr', 'w', 'tm']).car.sum().rename('tcar'); df = df.join(tc, on=['yr', 'w', 'tm']); df['rsh'] = (df.car / df.tcar.replace(0, np.nan)).fillna(0)
# starting QB per team-game
qb = df[df.pos == 'QB'].sort_values('att', ascending=False).drop_duplicates(['yr', 'w', 'tm']).set_index(['yr', 'w', 'tm']).pid.rename('qb')
df = df.join(qb, on=['yr', 'w', 'tm']); df['qb'] = df.qb.fillna('none')
sk = df[df.pos.isin(['RB', 'WR', 'TE'])].sort_values(['pid', 'yr', 'w']).copy()
# real role before this game: 2+ earlier games this season (same team) at 5+ XFP a game
sk['cnt'] = sk.groupby(['pid', 'yr', 'tm']).cumcount(); sk['csum'] = sk.groupby(['pid', 'yr', 'tm']).xfp.cumsum() - sk.xfp
sk['avg'] = sk.csum / sk.cnt.replace(0, np.nan)
sk['real'] = (sk.cnt >= 2) & (sk.avg >= 5); sk['big'] = (sk.cnt >= 2) & (sk.avg >= 8)
REAL = {k: set(g.pid[g.real]) for k, g in sk.groupby(['yr', 'w', 'tm', 'pos'])}
BIG = {k: set(g.pid[g.big]) for k, g in sk.groupby(['yr', 'w', 'tm', 'pos'])}
TW = {k: sorted(g.w.unique()) for k, g in df.groupby(['yr', 'tm'])}          # team's game weeks
def ctx(r): return (r.qb, frozenset(REAL.get((r.yr, r.w, r.tm, r.pos), set()) - {r.pid}))
def ctx8(r): return (r.qb, frozenset(BIG.get((r.yr, r.w, r.tm, r.pos), set()) - {r.pid}))
def feats(a): return [a.snpp.mean(), a.rsh.mean(), a.tsh.mean(), a.aysh.mean(), a.ppr.mean()]
out = []
for (pid, yr), g in sk.groupby(['pid', 'yr']):
    g = g.reset_index(drop=True)
    if len(g) < 8: continue
    cx = [ctx(r) for r in g.itertuples()]; c8 = [ctx8(r) for r in g.itertuples()]
    miss = [False] + [len([w for w in TW[(yr, g.tm[k])] if g.w[k - 1] < w < g.w[k]]) > 0 or g.tm[k] != g.tm[k - 1] for k in range(1, len(g))]
    for i in range(3, len(g) - 4):
        run = 1
        while i - run >= 0 and cx[i - run] == cx[i] and g.tm[i - run] == g.tm[i]: run += 1
        runC = 1
        while i - runC >= 0 and cx[i - runC] == cx[i] and g.tm[i - runC] == g.tm[i] and not miss[i - runC + 1]: runC += 1
        run8 = 1
        while i - run8 >= 0 and c8[i - run8] == c8[i] and g.tm[i - run8] == g.tm[i]: run8 += 1
        last4 = g.iloc[i - 3:i + 1]; std = g.iloc[:i + 1]
        w8 = g.iloc[i - run8 + 1:i + 1] if run8 >= 2 else last4
        wa = g.iloc[i - run + 1:i + 1] if run >= 2 else last4
        wb = g.iloc[i - min(run, 4) + 1:i + 1] if run >= 2 else last4
        wc = g.iloc[i - runC + 1:i + 1] if runC >= 2 else last4
        out.append(dict(pos=g.pos[0], yr=yr, pid=pid, run=run, runC=runC, nxt=g.iloc[i + 1:i + 5].ppr.mean(),
                        **{f'f{j}': v for j, v in enumerate(feats(last4))}, **{f'a{j}': v for j, v in enumerate(feats(wa))},
                        **{f'b{j}': v for j, v in enumerate(feats(wb))}, **{f'c{j}': v for j, v in enumerate(feats(wc))}, **{f's{j}': v for j, v in enumerate(feats(std))}, **{f'e{j}': v for j, v in enumerate(feats(w8))}, run8=run8, i=i, _g=(pid, yr)))
W = pd.DataFrame(out)
# placebo: a breakpoint run length borrowed from another window of the same position and season (same length mix, wrong place)
GG = {k: g.reset_index(drop=True) for k, g in sk.groupby(['pid', 'yr'])}
pl = []
for (pos, yr), idx in W.groupby(['pos', 'yr']).groups.items():
    runs = rng.permutation(W.loc[idx, 'run8'].values)
    for k, j in zip(idx, runs):
        g = GG[W.at[k, '_g']]; i = W.at[k, 'i']; j = min(j, i + 1)
        win = g.iloc[i - j + 1:i + 1] if j >= 2 else g.iloc[i - 3:i + 1]
        pl.append((k, feats(win)))
for k, f in pl:
    for j, v in enumerate(f): W.at[k, f'p{j}'] = v
W.drop(columns=['_g']).to_pickle('/home/claude/bp/W2.pkl')
F, A, S, E, Pp = [f'f{j}' for j in range(5)], [f'a{j}' for j in range(5)], [f's{j}' for j in range(5)], [f'e{j}' for j in range(5)], [f'p{j}' for j in range(5)]
print('major breakpoints (QB change, or a teammate at 8+ XFP in / out): run8 < 4 share', W.groupby('pos').apply(lambda g: round((g.run8 < 4).mean(), 3)).to_dict())
def fitpred(X, y, tr, te):
    mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9; return Ridge(alpha=1.0).fit((X[tr] - mu) / sd, y[tr]).predict((X[te] - mu) / sd)
def evalset(D, cols, mode):
    yrs = D.yr.values; X = D[cols].values; y = D.nxt.values; p = np.full(len(D), np.nan)
    for s in sorted(set(yrs)):
        tr = (yrs < s) if mode == 'fwd' else (yrs != s); te = yrs == s
        if tr.sum() < 500: continue
        p[te] = fitpred(X, y, tr, te)
    return p
mae = lambda y, p: float(np.mean(np.abs(y - p)))
r2 = lambda y, p: 1 - ((y - p) ** 2).sum() / ((y - y.mean()) ** 2).sum()
for pos in ('RB', 'WR', 'TE'):
    X = W[W.pos == pos].reset_index(drop=True); y = X.nxt.values; yrs = X.yr.values
    for mode, mlab in (('fwd', 'earlier seasons only'), ('loso', 'other seasons')):
        p0 = evalset(X, F, mode); ok = ~np.isnan(p0); seas = sorted(set(yrs[ok]))
        print(f"\n {pos}, fit on {mlab}: n {ok.sum()}, {seas[0]}-{seas[-1]} | fixed last 4: R2 {r2(y[ok], p0[ok]):.4f}, error {mae(y[ok], p0[ok]):.3f} PPG")
        for name, cols, rc in (('+ season to date (control)', F + S, 'run'), ('+ since breakpoint (any)', F + A, 'run'), ('+ since major breakpoint', F + E, 'run8'), ('+ placebo breakpoint', F + Pp, 'run8'), ('+ season to date + major bp', F + S + E, 'run8')):
            p1 = evalset(X, cols, mode)
            dif = ok & ((X[rc].values < 4) | (X[rc].values > 4))
            by = [mae(y[(yrs == s) & ok], p0[(yrs == s) & ok]) - mae(y[(yrs == s) & ok], p1[(yrs == s) & ok]) for s in seas]
            h1 = ok & (yrs <= 2020); h2 = ok & (yrs >= 2021)
            pz = p0
            print(f"   {name:32} R2 {r2(y[ok], p1[ok]):.4f} ({100 * (r2(y[ok], p1[ok]) - r2(y[ok], p0[ok])):+.2f} pts) error {mae(y[ok], p1[ok]):.3f} ({mae(y[ok], p1[ok]) - mae(y[ok], p0[ok]):+.3f}) | "
                  f"better in {sum(x > 0 for x in by)} of {len(by)} seasons | halves error {mae(y[h1], p1[h1]) - mae(y[h1], p0[h1]):+.3f} / {mae(y[h2], p1[h2]) - mae(y[h2], p0[h2]):+.3f} | "
                  f"where the window differs (n {dif.sum()}): error {mae(y[dif], p1[dif]):.3f} vs {mae(y[dif], p0[dif]):.3f}")
