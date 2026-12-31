"""J96: do first-read targets say more about a receiver's next four games than what the Role Forecast already reads? PLAN.md. Backtest only, numpy only.
usage: python3 lab.py REPO FTN_DIR PBP_DIR DRAFT_CSV [--real | --test]    --test (the default) never uses the real first reads against the real outcomes."""
import csv, gzip, json, os, sys
import numpy as np
REPO, FTN, PBP, DR = [os.path.expanduser(a) for a in sys.argv[1:5]]; REAL = '--real' in sys.argv
YRS, SCORED, POS, SEED = range(2022, 2026), (2023, 2024, 2025), ('WR', 'TE'), 96
LOOKS = 2; TAIL = 100 * .05 / LOOKS / 2          # two looks, two-sided 95% overall: 97.5% ranges
LEAST = .02                                      # points a game: a gain smaller than this isn't worth a new feed (judgement, set before the run)
# index.html UTIL_W (NUMBERS N59): the role score's points formula: snap %, rush share, target share, air-yard share, PPR points
UTIL_W = {'WR': (.6621, [.03233, 13.87153, 21.65826, -1.26954, .33745]), 'TE': (.4853, [.0296, 27.69977, 22.58976, 7.82827, .17684])}
f0 = lambda v: float(v) if v not in (None, '', 'NA') else 0.

def first_reads():
    """{(year, week, team): {player: [first-read targets, all charted targets]}} from the play-by-play's receiver and the charting's read"""
    out = {}
    for y in YRS:
        read = {(r['nflverse_game_id'], int(float(r['nflverse_play_id']))): r['read_thrown'] for r in csv.DictReader(open(f'{FTN}/ftn_{y}.csv'))}; n = m = 0
        for p in csv.DictReader(gzip.open(f'{PBP}/pbp_{y}.csv.gz', 'rt')):
            if p['season_type'] != 'REG' or not p.get('receiver_player_id') or p['receiver_player_id'] == 'NA' or p['play_type'] != 'pass': continue
            n += 1; k = read.get((p['game_id'], int(float(p['play_id']))))
            if k is None: continue
            m += 1; o = out.setdefault((y, int(p['week']), p['posteam']), {}).setdefault(p['receiver_player_id'], [0, 0]); o[0] += k == '1'; o[1] += 1
        print(f'{y}: {n} throws with a receiver, {m} charted ({100 * m / n:.1f}%), first reads {100 * sum(v[0] for k, t in out.items() if k[0] == y for v in t.values()) / max(m, 1):.1f}%')
    return out

def load(fr):
    rows, last, car = {}, {}, {}
    for y in range(2021, 2026):
        d = json.load(open(f'{REPO}/data/stats/{y}.json')); C = d['cols']; ix = {c: i for i, c in enumerate(C)}
        for p in d['players'].values():
            for r in p['rows']: k = (y, r[ix['w']], r[ix['tm']]); car[k] = car.get(k, 0) + f0(r[ix['car']])
        for pid, p in d['players'].items():
            if p['pos'] not in POS: continue
            G = []
            for r in p['rows']:
                g = {c: r[ix[c]] if c in ('tm', 'opp') else f0(r[ix[c]]) for c in C}; k = (y, r[ix['w']], g['tm'])
                g['ppr'] = .04*g['py'] + 4*g['ptd'] - 2*g['int'] + .1*(g['ry']+g['cy']) + 6*(g['rtd']+g['ctd']+g['sttd']) + g['rec'] + 2*(g['p2']+g['r2']+g['c2']) - 2*g['fl']
                g['rsh'] = g['car'] / car[k] if car.get(k) else 0.; t = fr.get(k, {}); tot = sum(v[0] for v in t.values()); me = t.get(pid, [0, 0])
                g['frs'] = me[0] / tot if tot else 0.; g['me'], g['cht'] = me; g['charted'] = bool(t); G.append(g)
            G.sort(key=lambda g: g['w'])
            if len(G) >= 8: last[(pid, y + 1)] = np.mean([g['ppr'] for g in G])
            if y >= 2022: rows[(pid, y)] = (p['pos'], G)
    return rows, last

def windows(rows, last, draft):
    W = []
    for (pid, y), (pos, G) in sorted(rows.items()):
        if len(G) < 8: continue
        b0, w = UTIL_W[pos]; X = np.array([[g[c] for c in ('snpp', 'rsh', 'tsh', 'aysh', 'ppr')] for g in G]); v = lambda a: b0 + a.mean(0) @ w; ex = y - draft[pid][1] if pid in draft else 9; lp = last.get((pid, y))
        for i in range(3, len(G) - 4):
            a, b = slice(i - 3, i + 1), slice(0, i + 1); F = np.array([g['frs'] for g in G]); young = float(ex <= 2)
            W.append(dict(pid=pid, yr=y, pos=pos, w=G[i]['w'], y=np.mean([g['ppr'] for g in G[i+1:i+5]]), later=G[i+1]['w'], c=[v(X[a]), v(X[b]), lp or 0., float(lp is None), young, np.log(draft[pid][0]) if young and pid in draft else np.log(262) * young], x=[F[a].mean(), F[b].mean()],
                          rate=sum(g['me'] for g in G[b]) / max(1, sum(g['cht'] for g in G[b])), ppg=np.mean([g['ppr'] for g in G[b]])))
    return W

def ridge(X, y, Q, al=10.):
    mu, sd = X.mean(0), X.std(0) + 1e-9; Z = (X - mu) / sd; m = y.mean(); return (Q - mu) / sd @ np.linalg.solve(Z.T @ Z + al * np.eye(X.shape[1]), Z.T @ (y - m)) + m
rank = lambda v: np.argsort(np.argsort(v, kind='stable'), kind='stable').astype(float)
spear = lambda a, b: np.corrcoef(rank(a), rank(b))[0, 1]

def look(W, pos, name, extra='x', draws=4000):
    W = [r for r in W if r['pos'] == pos]; yr = np.array([r['yr'] for r in W]); C = np.array([r['c'] for r in W]); X = np.array([r[extra] for r in W], float).reshape(len(W), -1); y = np.array([r['y'] for r in W]); A, B, T, G, S = [], [], [], [], []
    for s in SCORED:
        tr, te = yr < s, yr == s; assert yr[tr].max() < s
        A.append(ridge(C[tr], y[tr], C[te])); B.append(ridge(np.c_[C, X][tr], y[tr], np.c_[C, X][te])); T.append(y[te]); G += [W[i]['pid'] + str(s) for i in np.flatnonzero(te)]; S += [s] * te.sum()
    A, B, T, S = np.concatenate(A), np.concatenate(B), np.concatenate(T), np.array(S); d = np.abs(B - T) - np.abs(A - T); gi = np.unique(G, return_inverse=True)[1]; q = np.c_[np.bincount(gi, d), np.bincount(gi)]; rng = np.random.default_rng(SEED); z = q[rng.integers(0, len(q), (draws, len(q)))].sum(1); lo, hi = np.percentile(z[:, 0] / z[:, 1], [TAIL, 100 - TAIL])
    by = [d[S == s].mean() for s in SCORED]; sp = spear(B, T) - spear(A, T); ok = hi < 0 and all(v < 0 for v in by) and sp >= 0 and -d.mean() >= LEAST
    print(f'{pos} {name:<26} {len(d)} forecasts, {len(q)} player-seasons: typical miss {np.abs(A - T).mean():.3f} -> {np.abs(B - T).mean():.3f} ({d.mean():+.4f} [{lo:+.4f}, {hi:+.4f}]), by season {", ".join(f"{s} {v:+.3f}" for s, v in zip(SCORED, by))}, order {sp:+.4f}  {"PASS" if ok else "no"}'); return ok

if __name__ == '__main__':
    fr = first_reads(); draft = {}
    for r in csv.DictReader(open(DR)):
        if r['gsis_id']: draft.setdefault(r['gsis_id'], (int(r['pick']), int(r['season'])))
    assert draft.get('00-0040676') == (1, 2025) and draft.get('00-0040718') == (2, 2025), 'not the real draft file'      # (Dec 31) the first run was given a stand-in with every class three years late
    rows, last = load(fr); W = windows(rows, last, draft); rng = np.random.default_rng(SEED)
    print('forecasts:', {(p, y): sum(r['pos'] == p and r['yr'] == y for r in W) for p in POS for y in YRS}); assert all(r['later'] > r['w'] for r in W)
    miss = sum(not g['charted'] for _, G in rows.values() for g in G); print('player-games with no charting for his team:', miss, 'of', sum(len(G) for _, G in rows.values()))
    if REAL:
        res = [look(W, p, 'first-read share') for p in POS]
        for p in POS:   # report only, no rule: his own first reads as a share of his targets, among men with the same points
            Q = [r for r in W if r['pos'] == p and r['yr'] in SCORED]; a = np.array([[r['rate'], r['ppg'], r['y']] for r in Q]); e = a[:, 2] - np.polyval(np.polyfit(a[:, 1], a[:, 2], 1), a[:, 1]); hi = a[:, 0] >= np.percentile(a[:, 0], 75); lo = a[:, 0] <= np.percentile(a[:, 0], 25); print(f'{p} (report) most of his targets first reads {e[hi].mean():+.2f} points a game against his average, fewest {e[lo].mean():+.2f}')
        print('PASS' if any(res) else 'Neither passes.')
    else:
        # the outcomes are scrambled among men of one position and season, so nothing real is seen
        for p in POS:
            for y in YRS: I = [i for i, r in enumerate(W) if r['pos'] == p and r['yr'] == y]; v = [W[i]['y'] for i in I]; rng.shuffle(v); [W[i].__setitem__('y', q) for i, q in zip(I, v)]
        for r in W: r['c'][0] = r['y'] * .5 + rng.normal(0, 3) + 4; r['fake'] = [r['y'] + rng.normal(0, 6), 0.]     # the usual inputs know something, a planted one knows something more
        a = [look(W, p, 'scrambled: nothing there') for p in POS]; b = [look(W, p, 'planted: something there', 'fake') for p in POS]; assert not any(a) and all(b); print('self-test ok: a planted signal passes, scrambled ones don\'t')
