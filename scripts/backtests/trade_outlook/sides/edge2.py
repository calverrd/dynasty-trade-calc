# J102, report only (PLAN8.md, "Side checks"): run from scripts/backtests/trade_outlook, after groups.py, which keeps the rows in TRADE_LAB
import sys, os, json, numpy as np
sys.path.insert(0, os.getcwd()); import chance as H
C, W, J = H.C, H.W, H.J; raw, lab = os.path.expanduser('~/dec22_raw'), os.path.expanduser('~/trade_lab'); R = []
for k in "ACD":
    d = J.table(raw, lab); kind = J.FMT[k]; v = d[f"v{kind.replace('x', '')}"].values; V2 = {(i, z): x for i, z, x in zip(d.id, d.yr, v)}; TOP = {y: v[d.yr.values == y].max() for y in C.YEARS}; ids = d.id.values
    for f in sorted(f for f in os.listdir(f"{lab}/finds") if f[0] == k and f.endswith(".json")):
        L, F = (json.load(open(f"{lab}/{q}/{f}")) for q in ("leagues", "finds")); y = L["yr"]
        if y + 2 > C.YEARS[-1]: continue
        row, teams, free, val = W.league(L, F); kinds = F["kinds"]
        for t in F["teams"]:
            for i, A, B in t["cards"]:
                o, a_, b_ = t["raw"][i][:3]; c = A["c"]; vv = H.back(c.get("value", 0.)); F2 = H.natural(c, kinds[t["me"]])[1]; v2 = lambda q: [V2.get((ids[row[m]], y + 2), 0.) for m in q]
                R.append([y, vv, F2, W.edge(v2(b_), v2(a_), TOP[y + 2])])
A = np.array(R); e = A[:, 1] + A[:, 2]; print(len(A), "trades, summers", sorted(set(A[:, 0].astype(int))))
for lo, hi in ((-60, -20), (-20, -12), (-12, -5), (-5, 5), (5, 12), (12, 20), (20, 60)):
    t = (e >= lo) & (e < hi); s = [A[t & (A[:, 0] == z), 3].mean() for z in sorted(set(A[:, 0]))]; w = [100 * np.mean(A[t & (A[:, 0] == z), 3] > 0) for z in sorted(set(A[:, 0]))]
    print(f"  edge in 2 years said {lo:+d} to {hi:+d}: n {t.sum():6d} said {e[t].mean():+.0f}%  turned out {np.mean(s):+.0f}% ({min(s):+.0f} to {max(s):+.0f} by summer)  ahead {np.mean(w):.0f}% of the time")
print("slope", [round(np.polyfit(e[A[:, 0] == z], A[A[:, 0] == z, 3], 1)[0], 2) for z in sorted(set(A[:, 0]))], "typical miss", round(np.median(np.abs(A[:, 3] - e)), 1))
print("\nthe page's own percent (HH_FIT, N154; no hit part), against how often he was ahead")
z_ = -0.0143 + 3.3187 * np.clip(e, -45, 45) / 100; p = np.round(100 / (1 + np.exp(-z_)) / 5) * 5; won = np.where(A[:, 3] > 0, 1., np.where(A[:, 3] < 0, 0., .5))
for nm, ys in (("all seven summers", range(2015, 2022)), ("2015-2017, before the years its curve and fit were made on", range(2015, 2018)), ("2018-2021", range(2018, 2022))):
    print(" ", nm + ":", "; ".join(f"said {q:.0f} happened {100 * np.mean([won[(p == q) & (A[:, 0] == z)].mean() for z in ys if ((p == q) & (A[:, 0] == z)).sum() > 20]):.0f} (n {int(((p == q) & np.isin(A[:, 0], list(ys))).sum())})" for q in sorted(set(p)) if ((p == q) & np.isin(A[:, 0], list(ys))).sum() > 300))
