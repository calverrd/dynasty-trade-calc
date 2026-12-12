"""Round 4: confirm the one candidate that passed (TE: prospect odds for pick + all marks in one fit), and report the
same design for WR and RB. Checks: time-ordered refits, other PPG marks, calibration, who moves, today's rookies,
projected PPG from the ladder."""
from lab import *
from lab import _pairs
import json
Y = json.load(open('/home/claude/rbrepo/data/rookie-y2.json'))
CAND = {'TE': ['pdl', 'U', 'A'], 'WR': ['pdl', 'U', 'A'], 'RB': ['pdl', 'ppg', 'A']}
MARKS = {'TE': [6, 8, 10, 12, 14, 16], 'WR': [8, 10, 12, 14, 16, 18], 'RB': [8, 10, 12, 15, 18, 20]}
out = []
def ladder_fit(Htr, pos, cols, marks, C=0.3):
    Xb = design(Htr, cols); mu, sd = Xb.mean(0), Xb.std(0) + 1e-9; Z = (Xb - mu) / sd
    parts = []; ys = []
    for j, m in enumerate(marks):
        oh = np.zeros((len(Z), len(marks))); oh[:, j] = 1; parts.append(np.hstack([Z, oh])); ys.append((Htr.best.values >= m).astype(int))
    mdl = LogisticRegression(C=C, max_iter=6000).fit(np.vstack(parts), np.concatenate(ys))
    def predict(Hte, mark):
        Zt = (design(Hte, cols) - mu) / sd; oh = np.zeros((len(Zt), len(marks))); oh[:, marks.index(mark)] = 1
        return mdl.predict_proba(np.hstack([Zt, oh]))[:, 1]
    return predict
def site_fit(Htr, pos, cols, mark):
    X = design(Htr, cols); mu, sd = X.mean(0), X.std(0) + 1e-9
    m = LogisticRegression(C=0.3, max_iter=4000).fit((X - mu) / sd, (Htr.best.values >= mark).astype(int))
    return lambda Hte: m.predict_proba((design(Hte, cols) - mu) / sd)[:, 1]
def wauc(E, col):
    num = den = 0
    for c in np.unique(E.yr):
        m = E.yr == c; a, b = _pairs(E[col].values[m], E.hit.values[m]); num += a; den += b
    return num / den if den else np.nan
# ---- (a) time-ordered: each class from 2018 on scored by fits on EARLIER classes only ----
out.append('== (a) Time-ordered test: classes 2018-2023, each scored by fits that saw only earlier classes. Both models refit the same way ==')
for pos in ('TE', 'WR', 'RB'):
    H = frame(pos); H = H.copy(); H['old'] = np.nan; H['new'] = np.nan
    for c in range(2018, 2024):
        tr, te = H[H.yr < c], H[H.yr == c]
        o = np.minimum(site_fit(tr, pos, SITE[pos], HIT[pos])(te), site_fit(tr, pos, SITE[pos], ST[pos])(te))
        H.loc[te.index, 'old'] = o; H.loc[te.index, 'new'] = ladder_fit(tr, pos, CAND[pos], MARKS[pos])(te, HIT[pos])
    s = []
    for chk in CHK:
        E = rows_at(H[H.yr >= 2018].drop(columns=['p'], errors='ignore'), pos, chk); s.append(f"{'end' if chk == 'end' else 'g' + str(chk)} {wauc(E, 'old'):.3f} -> {wauc(E, 'new'):.3f} ({100 * (wauc(E, 'new') - wauc(E, 'old')):+.1f})")
    E = rows_at(H[H.yr >= 2018], pos, 'end'); y = E.hit.values
    ll = lambda q: float(-np.mean(y * np.log(np.clip(q, 1e-4, 1 - 1e-4)) + (1 - y) * np.log(np.clip(1 - q, 1e-4, 1 - 1e-4))))
    out.append(f"  {pos}: {E.gid.nunique()} rookies, {int(y.sum())} hits | within-class AUC, site design -> candidate: " + ' | '.join(s) + f" | season-end log loss {ll(E.old.values):.3f} -> {ll(E.new.values):.3f}")
# ---- (b) held out by class: every mark, calibration, movers ----
for pos in ('TE', 'WR', 'RB'):
    H = frame(pos).copy(); marks = MARKS[pos]
    P = {m: np.full(len(H), np.nan) for m in marks}
    for c in np.unique(H.yr):
        tr, te = H[H.yr != c], H[H.yr == c]; f = ladder_fit(tr, pos, CAND[pos], marks)
        for m in marks: P[m][te.index] = f(te, m)
    H['new'] = P[HIT[pos]]; H['new_st'] = P[ST[pos]]
    out.append(f"\n== (b) {pos}: candidate held out by class ==")
    out.append('  ' + line(score(H, pos, H.new.values, f'{pos} hit mark {HIT[pos]}+ vs the site')))
    E = rows_at(H, pos, 'end'); y = E.hit.values
    # starter mark vs the site's own starter odds (file: now12 at season end)
    site12 = {p['gid']: p['now12'] for p in Y['pos'][pos]['players'] if p['now12'] is not None}
    E['s12'] = E.gid.map(site12) / 100; E['hit12'] = (E.best >= ST[pos]).astype(int)
    a0 = sum(_pairs(E.s12.values[E.yr == c], E.hit12.values[E.yr == c])[0] for c in np.unique(E.yr)); d0 = sum(_pairs(E.s12.values[E.yr == c], E.hit12.values[E.yr == c])[1] for c in np.unique(E.yr))
    a1 = sum(_pairs(E.new_st.values[E.yr == c], E.hit12.values[E.yr == c])[0] for c in np.unique(E.yr))
    out.append(f"  starter mark {ST[pos]}+ at season end: within-class AUC {a0 / d0:.3f} -> {a1 / d0:.3f} ({100 * (a1 - a0) / d0:+.1f}); hit odds above starter odds in the candidate: {int((H.new > H.new_st + 1e-9).sum())} rows (one fit, so none by construction)")
    for lab, col in [('site     ', 'p'), ('candidate', 'new')]:
        s = []
        for lo, hi in [(0, 10), (10, 25), (25, 50), (50, 75), (75, 101)]:
            b = E[(E[col] * 100 >= lo) & (E[col] * 100 < hi)]
            if len(b): s.append(f'{lo}-{min(hi, 100)}%: {b.hit.sum()}/{len(b)} = {100 * b.hit.mean():.0f}% (avg {100 * b[col].mean():.0f}%)')
        ll = float(-np.mean(y * np.log(np.clip(E[col], 1e-4, 1 - 1e-4)) + (1 - y) * np.log(np.clip(1 - E[col], 1e-4, 1 - 1e-4))))
        out.append(f"  calibration, season end, {lab}: " + ' | '.join(s) + f" | odds add up to {E[col].sum():.1f} vs {int(y.sum())} hits | log loss {ll:.3f} | Brier {np.mean((E[col] - y) ** 2):.4f}")
    E['d'] = 100 * (E.new - E.p); mv = E.reindex(E.d.abs().sort_values(ascending=False).index).head(10)
    out.append('  biggest moves at season end (site -> candidate, then what happened): ' + '; '.join(f"{r.n} {r.yr} {100 * r.p:.0f}->{100 * r.new:.0f}% ({'HIT' if r.hit else 'miss'} {r.best:.1f})" for r in mv.itertuples()))
    good = int(((E.d > 5) & (E.hit == 1)).sum() + ((E.d < -5) & (E.hit == 0)).sum()); bad = int(((E.d > 5) & (E.hit == 0)).sum() + ((E.d < -5) & (E.hit == 1)).sum())
    out.append(f"  moves of 5+ points: {good} in the right direction, {bad} in the wrong direction")
    # projected PPG from the ladder: the PPG mark where the odds cross 50% (fine grid), vs the site's quantile fit
    grid = list(range(2, 27)); Pg = {m: np.full(len(H), np.nan) for m in grid}
    for c in np.unique(H.yr):
        tr, te = H[H.yr != c], H[H.yr == c]; f = ladder_fit(tr, pos, CAND[pos], grid)
        for m in grid: Pg[m][te.index] = f(te, m)
    M = np.column_stack([Pg[m] for m in grid]); M = np.minimum.accumulate(M, axis=1)
    med = np.zeros(len(H))
    for i in range(len(H)):
        r = M[i]
        if r[0] < .5: med[i] = grid[0] * r[0] / .5
        elif r[-1] >= .5: med[i] = grid[-1]
        else:
            j = int(np.argmax(r < .5)); med[i] = grid[j - 1] + (r[j - 1] - .5) / max(1e-9, r[j - 1] - r[j]) * (grid[j] - grid[j - 1])
    H['med'] = med
    S = {p['gid']: p for p in Y['pos'][pos]['players'] if p['settled'] and p['fin'] and p['gp'] > 5}
    E2 = rows_at(H, pos, 'end'); E2 = E2[E2.gid.isin(S)]; E2['sp'] = E2.gid.map(lambda g: S[g]['proj'])
    out.append(f"  projected PPG at season end (n {len(E2)}): site mean abs miss {np.mean(np.abs(E2.sp - E2.best)):.2f}, ladder median {np.mean(np.abs(E2.med - E2.best)):.2f}; highest projection: site {E2.sp.max():.1f}, ladder {E2.med.max():.1f}; actual above projection: site {100 * np.mean(E2.best > E2.sp):.0f}%, ladder {100 * np.mean(E2.best > E2.med):.0f}%")
# ---- (c) today's classes under the candidate (full fit on 2013/2011-2023) ----
out.append('\n== (c) What would change on the page for the classes still in play (candidate fit on all finished classes) ==')
for pos in ('TE', 'WR'):
    P = D[(D.pos == pos) & (D.snapdata | (pos != 'TE'))]; Hh = P[P.done & (P.yr <= 2023)].reset_index(drop=True); N = P[~P.yr.isin(Hh.yr.unique())].reset_index(drop=True)
    f = ladder_fit(Hh, pos, CAND[pos], MARKS[pos]); N['new'] = 100 * f(N, HIT[pos]); N['new12'] = 100 * f(N, ST[pos])
    last = N.sort_values('k').groupby('gid').tail(1).set_index('gid')
    for yr in (2026, 2025, 2024):
        S = [p for p in Y['pos'][pos]['players'] if p['yr'] == yr and p['now'] is not None]
        rows = sorted([(p['n'], p['now'], float(last.loc[p['gid'], 'new']), p['pd'], p['pk'], p['gp']) for p in S if p['gid'] in last.index], key=lambda r: -max(r[1], r[2]))
        ch = [r for r in rows if abs(r[2] - r[1]) >= 5]
        out.append(f"  {pos} {yr}: {len(rows)} players; moves of 5+ points: {len(ch)}; mean abs change {np.mean([abs(r[2] - r[1]) for r in rows]):.1f} pts")
        out.append('      ' + '; '.join(f"{n} {a:.0f}->{b:.0f}% (pick {pk}, pre-draft {pdv:.0f}%, {gp}g)" for n, a, b, pdv, pk, gp in rows[:9]))
print('\n'.join(out)); open('ev4.txt', 'w').write('\n'.join(out))
