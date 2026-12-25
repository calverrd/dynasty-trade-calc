"""One QB, value instead of points: what the men at each slot were worth one and two years on (classes 2019-2023 only; expert ranks read at today's KTC one-QB values)."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, numpy as np, pandas as pd
import dpv
exec(open(_P.HERE + "/t2b_fn.py").read())
Zp = _P.BT; nm = lambda s: f"{(s - 1) // 12 + 1}.{(s - 1) % 12 + 1:02d}"
names = pd.read_csv(f"{Zp}/prospects_v3/live_on_b2s.csv", usecols=["pos", "yr", "pick", "name"]); names = names[names.pick.notna() & (names.yr <= 2023)]; names["pick"] = names.pick.astype(int); mo = pd.read_csv(f"{Zp}/draft_list/market_orders.csv"); mo = mo[(mo.yr <= 2023) & (mo.fmt == "1qb")].merge(names, on=["yr", "pos", "pick"], how="left")
ALIAS = dict(scottymiller="scottmiller", gabedavis="gabrieldavis", joshpalmer="joshuapalmer", chigokonkwo="chigoziemokonkwo", dwayneeskridge="deeeskridge"); kv = lambda r: by_rank(r, "oneQBValues")
def val(c, day, slots=48):
    s, d = dpv.players(day, "ecr_1qb"); q = mo[mo.yr == c].sort_values("place").head(slots); out = []
    for n in q.name: k = dpv.norm(n); r = s[k] if k in s.index else (s[ALIAS[k]] if ALIAS.get(k) in s.index else np.nan); out.append(0.0 if np.isnan(r) else float(kv(r)))
    out = np.array(out + [0.0] * (slots - len(out))); return out, d
Cs = list(range(2019, 2024)); V0, V1, V2 = [], [], []
for c in Cs: a, d0 = val(c, f"{c}-06-10"); b, d1 = val(c, f"{c+1}-02-15"); e, d2 = val(c, f"{c+2}-02-15"); V0.append(a); V1.append(b); V2.append(e)
V0, V1, V2 = map(np.array, (V0, V1, V2)); V0n = np.where(V0 == 0, np.nan, V0)
print("men at each one-QB slot, classes 2019-2023 (5): value in June of the rookie year, the next February, and the February after (0 if off the list)")
for a, b in ((1, 1), (2, 2), (1, 2), (3, 6), (7, 12), (13, 18), (19, 24)): print(f"   {nm(a)}-{nm(b)}: {np.nanmean(V0n[:, a-1:b]):.0f} -> {V1[:, a-1:b].mean():.0f} -> {V2[:, a-1:b].mean():.0f}   (kept {100*V1[:, a-1:b].mean()/np.nanmean(V0n[:, a-1:b]):.0f}% and {100*V2[:, a-1:b].mean()/np.nanmean(V0n[:, a-1:b]):.0f}%)")
E = [t for t in even(trades(vC)) if t[0] <= 2]; R1, R2, W1, W2 = [], [], [], []
for ci in range(5):
    for k, i, j, *_ in E: R1.append((V1[ci, i-1] + V1[ci, j-1], V1[ci, k-1])); R2.append((V2[ci, i-1] + V2[ci, j-1], V2[ci, k-1]))
R1, R2 = np.array(R1), np.array(R2)
print(f"even trades giving 1.01-1.02 ({len(E)} trades x 5 classes), raw value of the two over the one: a year on x{R1[:,0].sum()/R1[:,1].sum():.2f}, two years on x{R2[:,0].sum()/R2[:,1].sum():.2f}; at the trade itself the two add up to x{np.mean([(vC[i]+vC[j])/vC[k] for k,i,j,*_ in E]):.2f} of the one in raw value")
# the same after KTC's own adjustment: is the package still 'even' a year later? count the share of trades where the calculator would now favour the one
fav1 = np.mean([evalv([max(o, 1)], [max(x, 1) for x in two])[0] > evalv([max(o, 1)], [max(x, 1) for x in two])[1] for ci in range(5) for k, i, j, *_ in E for o, two in [(V1[ci, k-1], (V1[ci, i-1], V1[ci, j-1]))]])
fav2 = np.mean([evalv([max(o, 1)], [max(x, 1) for x in two])[0] > evalv([max(o, 1)], [max(x, 1) for x in two])[1] for ci in range(5) for k, i, j, *_ in E for o, two in [(V2[ci, k-1], (V2[ci, i-1], V2[ci, j-1]))]])
print(f"by KTC's calculator, the one man was the better side of the same trade a year on in {100*fav1:.0f}% of cases and two years on in {100*fav2:.0f}%")
print("the ten men: " + "; ".join(f"{c} {n1} {V0[ci,0]:.0f}->{V1[ci,0]:.0f}->{V2[ci,0]:.0f}, {n2} {V0[ci,1]:.0f}->{V1[ci,1]:.0f}->{V2[ci,1]:.0f}" for ci, c in enumerate(Cs) for n1, n2 in [tuple(mo[mo.yr == c].sort_values('place').name.head(2))]))
