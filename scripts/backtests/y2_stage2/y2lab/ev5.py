"""Round 5: the odds never update after the rookie season. Test updating them with what the player has done since.
Stage A (during / after Year 2): rookie-end odds + Year 2 PPG and games to date -> hit in Year 2 or 3.
Stage B (during Year 3, players who did not hit in Year 2): + Year 3 PPG and games to date -> hit in Year 3.
Base = the site's published season-end odds, which is what the site shows through Year 3. Held out by class."""
import json, glob, numpy as np, pandas as pd, warnings
warnings.filterwarnings('ignore')
from sklearn.linear_model import LogisticRegression
from lab import HIT, ST, rng
from lab import _pairs
Y = json.load(open('/home/claude/rbrepo/data/rookie-y2.json'))
wk = pd.concat([pd.read_csv(f, usecols=['player_id', 'season', 'week', 'season_type', 'receptions', 'fantasy_points_ppr'], low_memory=False) for f in sorted(glob.glob('/tmp/y2raw2/stats_20*.csv'))])
wk = wk[wk.season_type == 'REG']; wk['tep'] = wk.fantasy_points_ppr + .5 * wk.receptions.fillna(0)
G = {k: d.sort_values('week') for k, d in wk.groupby(['player_id', 'season'])}
def todate(gid, season, w, pos):
    d = G.get((gid, season))
    if d is None: return 0, 0.0
    d = d[d.week <= w]; n = len(d)
    return n, (float((d.tep if pos == 'TE' else d.fantasy_points_ppr).mean()) if n else 0.0)
lg = lambda p: np.log(np.clip(p, .005, .995) / (1 - np.clip(p, .005, .995)))
WKS = [4, 8, 12, 18]
rows = []
for pos in ('WR', 'RB', 'TE'):
    for p in Y['pos'][pos]['players']:
        if p['now'] is None: continue
        y2n, y2p = todate(p['gid'], p['yr'] + 1, 18, pos); y3n, y3p = todate(p['gid'], p['yr'] + 2, 18, pos)
        hit2 = y2n >= 8 and y2p >= HIT[pos]; hit3 = y3n >= 8 and y3p >= HIT[pos]
        for w in WKS:
            a = todate(p['gid'], p['yr'] + 1, w, pos); b = todate(p['gid'], p['yr'] + 2, w, pos)
            rows.append(dict(pos=pos, gid=p['gid'], n=p['n'], yr=p['yr'], settled=p['settled'], p0=p['now'] / 100, l0=lg(p['now'] / 100), w=w, t=w / 18,
                             g2=a[0], ppg2=a[1], sh2=a[0] / w if w < 18 else a[0] / 17, g3=b[0], ppg3=b[1], sh3=b[0] / w if w < 18 else b[0] / 17,
                             y2n=y2n, y2ppg=y2p, hit2=int(hit2), hit3=int(hit3), hit=int(hit2 or hit3), rook_ppg=p['ppg'], rook_gp=p['gp']))
T = pd.DataFrame(rows); T.to_pickle('T_update.pkl')
def loco(H, y, cols, C=0.3):
    X = H[cols].astype(float).copy(); t = H.t.values
    for c in cols: X[c + '_t'] = X[c] * t
    X['t'] = t; X = X.values; out = np.full(len(H), np.nan)
    for c in np.unique(H.yr):
        tr, te = (H.yr != c).values, (H.yr == c).values
        mu, sd = X[tr].mean(0), X[tr].std(0) + 1e-9
        out[te] = LogisticRegression(C=C, max_iter=4000).fit((X[tr] - mu) / sd, y[tr]).predict_proba((X[te] - mu) / sd)[:, 1]
    return out
def wauc(s, y, c):
    num = den = 0
    for cl in np.unique(c): a, b = _pairs(s[c == cl], y[c == cl]); num += a; den += b
    return num / den if den else np.nan
def boot(base, cand, y, c, B=2000):
    U = np.unique(c); per = {cl: (_pairs(base[c == cl], y[c == cl]), _pairs(cand[c == cl], y[c == cl])) for cl in U}; g = []
    for _ in range(B):
        pk = rng.choice(U, len(U)); nb = sum(per[k][0][0] for k in pk); nc = sum(per[k][1][0] for k in pk); d = sum(per[k][0][1] for k in pk)
        if d: g.append((nc - nb) / d)
    return 100 * np.percentile(g, 5), 100 * np.percentile(g, 95)
ll = lambda y, q: float(-np.mean(y * np.log(np.clip(q, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(np.clip(1 - q, 1e-4, 1 - 1e-4))))
out = []
out.append('== Stage A: during and after Year 2. Target: hit in Year 2 or 3. Base: the rookie-season odds the site keeps showing ==')
for pos in ('WR', 'RB', 'TE'):
    H = T[(T.pos == pos) & T.settled].reset_index(drop=True); y = H.hit.values
    H['cand'] = loco(H, y, ['l0', 'ppg2', 'sh2'])
    out.append(f"  {pos}: {H.gid.nunique()} players, {int(H[H.w == 18].hit.sum())} hits")
    for w in WKS:
        E = H[H.w == w]; yy, c = E.hit.values, E.yr.values; cand = E.cand.values.copy()
        if w == 18: cand = np.where(E.hit2 == 1, 1.0, cand)   # Year 2 is over: a hit is known
        lo, hi = boot(E.p0.values, cand, yy, c)
        out.append(f"     Year 2 {'final' if w == 18 else 'week ' + str(w):8s}: within-class AUC {wauc(E.p0.values, yy, c):.3f} -> {wauc(cand, yy, c):.3f} ({100 * (wauc(cand, yy, c) - wauc(E.p0.values, yy, c)):+.1f}; 90% {lo:+.1f} to {hi:+.1f}) | log loss {ll(yy, E.p0.values):.3f} -> {ll(yy, cand):.3f} | Brier {np.mean((E.p0.values - yy) ** 2):.4f} -> {np.mean((cand - yy) ** 2):.4f}")
    # after Year 2, players who did NOT hit in Year 2: what are the odds for Year 3?
    E = H[(H.w == 18) & (H.hit2 == 0)]; yy, c = E.hit3.values, E.yr.values
    out.append(f"     after Year 2, the {len(E)} who did not hit in Year 2 ({int(yy.sum())} then hit in Year 3): site odds add up to {E.p0.sum():.1f}, updated {E.cand.sum():.1f}; within-class AUC {wauc(E.p0.values, yy, c):.3f} -> {wauc(E.cand.values, yy, c):.3f}; log loss {ll(yy, E.p0.values):.3f} -> {ll(yy, E.cand.values):.3f}")
    s = []
    for lo_, hi_ in [(0, 10), (10, 25), (25, 50), (50, 101)]:
        b = E[(E.p0 * 100 >= lo_) & (E.p0 * 100 < hi_)]
        if len(b): s.append(f"site {lo_}-{min(hi_, 100)}%: {int(b.hit3.sum())}/{len(b)} hit in Year 3 = {100 * b.hit3.mean():.0f}% (site avg {100 * b.p0.mean():.0f}%, updated avg {100 * b.cand.mean():.0f}%)")
    out.append('        ' + ' | '.join(s))
out.append('\n== Stage B: during Year 3, players who did not hit in Year 2. Target: hit in Year 3 ==')
for pos in ('WR', 'RB', 'TE'):
    H = T[(T.pos == pos) & T.settled & (T.hit2 == 0)].reset_index(drop=True); y = H.hit3.values
    H['cand'] = loco(H, y, ['l0', 'y2ppg', 'ppg3', 'sh3'])
    for w in (4, 8, 12):
        E = H[H.w == w]; yy, c = E.hit3.values, E.yr.values; lo, hi = boot(E.p0.values, E.cand.values, yy, c)
        out.append(f"  {pos} Year 3 week {w:2d}: n {len(E)}, hits {int(yy.sum())} | within-class AUC {wauc(E.p0.values, yy, c):.3f} -> {wauc(E.cand.values, yy, c):.3f} ({100 * (wauc(E.cand.values, yy, c) - wauc(E.p0.values, yy, c)):+.1f}; 90% {lo:+.1f} to {hi:+.1f}) | log loss {ll(yy, E.p0.values):.3f} -> {ll(yy, E.cand.values):.3f} | odds add up: site {E.p0.sum():.1f}, updated {E.cand.sum():.1f}, actual {int(yy.sum())}")
# ---- today's players ----
def fit_full(H, y, cols, C=0.3):
    X = H[cols].astype(float).copy(); t = H.t.values
    for c in cols: X[c + '_t'] = X[c] * t
    X['t'] = t; X = X.values; mu, sd = X.mean(0), X.std(0) + 1e-9; m = LogisticRegression(C=C, max_iter=4000).fit((X - mu) / sd, y)
    def pr(N):
        Z = N[cols].astype(float).copy(); tt = N.t.values
        for c in cols: Z[c + '_t'] = Z[c] * tt
        Z['t'] = tt; return m.predict_proba((Z.values - mu) / sd)[:, 1]
    return pr
out.append('\n== What the page would show today (2026 through Week 12). Fits on all finished classes ==')
for pos in ('WR', 'RB', 'TE'):
    HA = T[(T.pos == pos) & T.settled]; fA = fit_full(HA, HA.hit.values, ['l0', 'ppg2', 'sh2'])
    HB = T[(T.pos == pos) & T.settled & (T.hit2 == 0)]; fB = fit_full(HB, HB.hit3.values, ['l0', 'y2ppg', 'ppg3', 'sh3'])
    N25 = T[(T.pos == pos) & (T.yr == 2025) & (T.w == 12)].copy(); N25['new'] = 100 * fA(N25)
    N24 = T[(T.pos == pos) & (T.yr == 2024) & (T.w == 12)].copy(); N24['new'] = np.where(N24.hit2 == 1, 100.0, 100 * fB(N24))
    for lab, N, f2, f3 in [('2025 class (Year 2, 12 weeks in)', N25, 'ppg2', 'g2'), ('2024 class (Year 3, 12 weeks in)', N24, 'ppg3', 'g3')]:
        N = N.sort_values('p0', ascending=False)
        out.append(f"  {pos} {lab}: {len(N)} players; site odds add up to {N.p0.sum():.1f} hits, updated {N.new.sum() / 100:.1f}; moves of 10+ points: {int((abs(N.new - 100 * N.p0) >= 10).sum())}")
        out.append('      ' + '; '.join(f"{r.n} {100 * r.p0:.0f}->{r.new:.0f}% ({getattr(r, f2):.1f} PPG in {getattr(r, f3)}g{', Y2 ' + format(r.y2ppg, '.1f') if lab.startswith('2024') else ''})" for r in N.head(9).itertuples()))
print('\n'.join(out)); open('ev5.txt', 'w').write('\n'.join(out))
