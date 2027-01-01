# J102, report only (PLAN8.md, "Side checks"): run from scripts/backtests/trade_outlook, after groups.py, which keeps the rows in TRADE_LAB
import sys, os, pickle, json, numpy as np
sys.path.insert(0, os.getcwd()); import calls as C
W, J = C.W, C.J; raw, lab = os.path.expanduser('~/dec22_raw'), os.path.expanduser('~/trade_lab')
D = pickle.load(open(lab + '/calls_real_rows.pkl', 'rb')); G = {}
for k in D:
    d = J.table(raw, lab); age, pos = d.age.values, d.pos.values; g = []
    for f in sorted(f for f in os.listdir(f"{lab}/finds") if f[0] == k and f.endswith(".json")):
        L, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds")); row, teams, free, val = W.league(L, F); kinds = F["kinds"]
        for t in F["teams"]:
            for i, A, B in t["cards"]:
                o, a_, b_ = t["raw"][i][:3]
                for tm, s_, g_ in ((t["me"], a_, b_), (o, b_, a_)):
                    if kinds[tm] not in W.KIND: continue
                    s1, g1 = max(s_, key=lambda m: val[m]), max(g_, key=lambda m: val[m]); g.append([pos[row[s1]], float(age[row[s1]]), pos[row[g1]], float(age[row[g1]])])
    assert len(g) == len(D[k]); G[k] = g
ks = np.concatenate([[k] * len(r) for k, r in D.items()]); A0 = np.concatenate([np.array(r, float) for r in D.values()]); g0 = [x for k in D for x in G[k]]
sp, sa, gp, ga = (np.array([x[i] for x in g0]) for i in range(4)); main = [k for k in D if J.LG[k]['teams'] < 20]
for h in ('long', 'now'):
    q = A0[:, 3] == J.HOR.index(h); A, k_ = A0[q], ks[q]; P, _ = C.forecast(A, k_, [C.COL[c] for c in C.READS[h]], main); y = C.won(A[:, 11]); m = np.isin(k_, main); a, b, c, d_ = sp[q], sa[q], gp[q], ga[q]; print('\n', 'REBUILDER, seasons two and three' if h == 'long' else 'CONTENDER, this season')
    for n, t in {"sends an RB of 27+, gets a man under 25": (a == 'RB') & (b >= 27) & (d_ < 25), "sends an RB of 27+": (a == 'RB') & (b >= 27), "sends a WR or TE of 28+": np.isin(a, ['WR', 'TE']) & (b >= 28), "sends a QB of 30+": (a == 'QB') & (b >= 30), "gets an RB of 27+": (c == 'RB') & (d_ >= 27), "gets a WR or TE of 28+": np.isin(c, ['WR', 'TE']) & (d_ >= 28), "gets a QB of 30+": (c == 'QB') & (d_ >= 30),
                 "sends an RB, gets a WR": (a == 'RB') & (c == 'WR'), "sends a WR, gets an RB": (a == 'WR') & (c == 'RB'), "gets a QB, sends another": (c == 'QB') & (a != 'QB'), "sends a QB, gets another": (a == 'QB') & (c != 'QB'), "gets a man under 23": d_ < 23, "sends a man under 23": b < 23, "gets a TE": (c == 'TE') & (a != 'TE')}.items():
        t = t & m; gaps = [100 * (y[t & (A[:, 0] == z)].mean() - P[t & (A[:, 0] == z)].mean()) for z in C.YEARS if (t & (A[:, 0] == z)).sum() >= 10]
        print(f"  {n:42s} n {t.sum():6d}  said {100*P[t].mean():.0f} happened {100*y[t].mean():.0f}  gap {np.mean(gaps):+.0f} ({sum(g > 0 for g in gaps)} of {len(gaps)} up)  worth two summers on {np.nanmean(A[t, 12]):+.0f}%")
