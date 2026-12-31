# J102, report only (PLAN8.md, "Side checks"): run from scripts/backtests/trade_outlook, after groups.py, which keeps the rows in TRADE_LAB
import sys, os, pickle, json, numpy as np
sys.path.insert(0, os.getcwd()); import calls as C
from concurrent.futures import ProcessPoolExecutor
raw, lab = os.path.expanduser('~/dec22_raw'), os.path.expanduser('~/trade_lab')
if __name__ == '__main__':
    pk = lab + '/calls_real_rows.pkl'
    if not os.path.exists(pk):
        with ProcessPoolExecutor(3) as ex: D = dict(ex.map(C.one, [(raw, lab, k, False) for k in C.J.LG]))
        pickle.dump(D, open(pk, 'wb'))
    D = pickle.load(open(pk, 'rb')); ks = np.concatenate([[k] * len(r) for k, r in D.items()]); A0 = np.concatenate([np.array(r, float) for r in D.values()])
    main = [k for k in D if C.J.LG[k]['teams'] < 20]
    for h in ('long', 'now'):
        j = C.J.HOR.index(h); q = A0[:, 3] == j; A, k_ = A0[q], ks[q]; P, _ = C.forecast(A, k_, [C.COL[c] for c in C.READS[h]], main); y = C.won(A[:, 11]); m = np.isin(k_, main); print('\n', h)
        cuts = dict(long=([-9, -.8, -.01, .01, .8, 9], [-26, -12, -3, 3, 12, 26]), now=([-16, -4, -.01, .01, 4, 16], [-26, -1.4, -.5, .5, 1.4, 26]))[h]
        for a, b in zip(cuts[0], cuts[0][1:]):
            for c, d in zip(cuts[1], cuts[1][1:]):
                t = m & (A[:, 7] >= a) & (A[:, 7] < b) & (A[:, 9] >= c) & (A[:, 9] < d)
                if t.sum() < 150: continue
                gaps = [100 * (y[t & (A[:, 0] == z)].mean() - P[t & (A[:, 0] == z)].mean()) for z in C.YEARS if (t & (A[:, 0] == z)).sum() >= 10]
                print(f"now {a:+.1f}..{b:+.1f} fut {c:+.0f}..{d:+.0f}: n {t.sum():6d} said {100*P[t].mean():.0f} happened {100*y[t].mean():.0f}  gap by summer {np.mean(gaps):+.0f} ({sum(g>0 for g in gaps)} of {len(gaps)} up) worth later {np.nanmean(A[t,12]):+.0f}%")
