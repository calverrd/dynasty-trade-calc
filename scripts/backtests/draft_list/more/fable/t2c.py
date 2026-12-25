"""6. What a top pick costs once he has a name (prices only: any class). 8. Superflex against one QB."""
import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, json, numpy as np, pandas as pd
import t2lib as T, dpv
exec(open(_P.HERE + "/t2b_fn.py").read())
Zp = _P.BT; nm = lambda s: f"{(s - 1) // 12 + 1}.{(s - 1) % 12 + 1:02d}"
names = pd.read_csv(f"{Zp}/prospects_v3/live_on_b2s.csv", usecols=["pos", "yr", "pick", "name"]); names = names[names.pick.notna()]; names["pick"] = names.pick.astype(int); mo = pd.read_csv(f"{Zp}/draft_list/market_orders.csv").merge(names, on=["yr", "pos", "pick"], how="left")
ALIAS = dict(scottymiller="scottmiller", gabedavis="gabrieldavis", joshpalmer="joshuapalmer", chigokonkwo="chigoziemokonkwo", dwayneeskridge="deeeskridge")
def june(fmt, e, years=range(2019, 2025), day="{}-06-10", slots=24):
    R = {}
    for c in years:
        s, d = dpv.players(day.format(c), e); q = mo[(mo.yr == c) & (mo.fmt == fmt)].sort_values("place").head(slots); r = []
        for n in q.name: k = dpv.norm(n); r.append(s[k] if k in s.index else (s[ALIAS[k]] if ALIAS.get(k) in s.index else np.nan))
        R[c] = (np.array(r, float), list(q.name), d)
    return R
J = june("1qb", "ecr_1qb"); pre = pick_ranks("ecr_1qb", range(2019, 2026)); yrs = list(range(2019, 2026))
print("6. ONE QB: expert rank among all players (DynastyProcess, one-QB list). 'Pick' = the pick itself on the last list before the NFL draft; 'man' = the man who went there, on about June 10")
for i, c in enumerate(yrs):
    if c in J: r, n, d = J[c]; print(f"   {c}: pick 1.01 {pre[i,0]:.0f}, 1.02 {pre[i,1]:.0f}, 1.03 {pre[i,2]:.0f}, 1.06 {pre[i,5]:.0f}  |  men in June ({d}): " + ", ".join(f"{nm(s+1)} {n[s]} {r[s]:.0f}" for s in range(6)))
    else: print(f"   {c}: pick 1.01 {pre[i,0]:.0f}, 1.02 {pre[i,1]:.0f}, 1.03 {pre[i,2]:.0f}, 1.06 {pre[i,5]:.0f}  |  (no one-QB draft order on file)")
Rj = np.array([J[c][0] for c in J]); med = np.nanmedian(Rj, axis=0); print("   median rank by slot, the men in June 2019-2024: " + ", ".join(f"{nm(s+1)} {med[s]:.0f}" for s in range(12)) + "\n   median rank by slot, the picks before the draft 2021-2025 (the table's reading): " + ", ".join(f"{nm(s+1)} {np.nanmedian(pick_ranks('ecr_1qb'), axis=0)[s]:.0f}" for s in range(12)))
kv = lambda r: by_rank(r, "oneQBValues"); print("   at today's KTC one-QB values for those ranks: " + ", ".join(f"{nm(s+1)} men {kv(med[s]):.0f} v picks {vC[s+1]:.0f}" for s in (0, 1, 2, 3, 5, 8, 11)))
# June price vector: smooth of median ranks over 24 slots, then extend with the pre-draft shape beyond 24
s = np.arange(1, 25); b = np.polyfit(np.log(s), np.log(med), 2); rj = np.maximum(np.exp(np.polyval(b, np.log(np.arange(1, 49)))), 1); vJ = np.r_[0., kv(rj)]; vJ[25:] = np.minimum(vJ[25:], vC[25:] * vJ[24] / vC[24])
print("   June price by slot (smoothed): " + ", ".join(f"{nm(i)} {vJ[i]:.0f}" for i in (1, 2, 3, 4, 6, 8, 12, 18, 24)))
A = T.Data(first=2011); C = list(range(2011, 2024)); l, fmt = T.LEAGUES["C"]; O = A.orders(fmt); w3 = A.worth(l, 3, C); full = curve(w3, O, C); rng = np.random.default_rng(1); B = [curve(w3, {i: O[C[j]] for i, j in enumerate(rng.integers(0, 13, 13))}, range(13)) for _ in range(300)]
for name, v in (("the table's prices (picks before the NFL draft)", vC), ("the men's June prices", vJ)):
    E = even(trades(v))
    print(f"   even trades on {name}: " + "; ".join(f"giving {nm(a)}-{nm(b_)} ({ratio(E, full, a, b_)[1]}) x{ratio(E, full, a, b_)[0]:.2f} [{np.percentile([ratio(E, q, a, b_)[0] for q in B], 5):.2f}, {np.percentile([ratio(E, q, a, b_)[0] for q in B], 95):.2f}]" for a, b_ in ((1, 2), (3, 6), (7, 12))))
# mixed: buy the top pick at its June price with picks valued at pre-draft prices? (the buyer pays June price for the man, in picks that are still picks next year - not modelled)
# what KTC rank would make 1.01 fairly priced on points: the price at which even trades return x1.00
for target in (1, 2):
    lo, hi = vC[target], 9999.
    for _ in range(40):
        m = (lo + hi) / 2; v = vC.copy(); v[target] = m; E = [t for t in even(trades_one(v, target))]; r = ratio(E, full, target, target)[0] if E else np.nan
        if np.isnan(r) or r < 1: lo = m
        else: hi = m
    k = np.sort([q["oneQBValues"]["value"] for q in K["players"] if q["position"] != "RDP"])[::-1]; print(f"   price at which KTC-even packages for the {nm(target)} return its points: about {lo:.0f} (the table has {vC[target]:.0f}); that is the value of today's #{int((k > lo).sum()) + 1} player in one QB")
print("\n8. SUPERFLEX AGAINST ONE QB: which part of the difference is the lineup and which is the draft order (Years 1-3, 13 classes, as they fell, and the even-trade ratio at the top on that format's slot prices)")
vS = price_pre("ecr_2qb", "superflexValues")[0]; ES, EC = even(trades(vS)), even(trades(vC)); LA, LC = T.LEAGUES["A"][0], T.LEAGUES["C"][0]
for name, lg, f, E in (("League C lineup, one-QB order (the finding)", LC, "1qb", EC), ("League C lineup made superflex, superflex order", dict(LC, sf=1), "sf", ES), ("League A lineup made one QB, one-QB order", dict(LA, sf=0), "1qb", EC), ("League A lineup, superflex order (as run)", LA, "sf", ES), ("League C lineup, one QB, but drafted in superflex order", LC, "sf", ES)):
    Ox = A.orders(f); w = A.worth(lg, 3, C); M = np.array([w[Ox[c][:24]].values for c in C]); fc = curve(w, Ox, C); pos = np.array([[A.D.pos[i] for i in Ox[c][:2]] for c in C]).ravel(); qb = M[:, :2].ravel()[pos == "QB"]; rest = M[:, :2].ravel()[pos != "QB"]
    Bx = [curve(w, {i: Ox[C[j]] for i, j in enumerate(np.random.default_rng(k).integers(0, 13, 13))}, range(13)) for k in range(120)]; lo, hi = np.percentile([ratio(E, q, 1, 2)[0] for q in Bx], [5, 95])
    print(f"   {name}: 1.01 {M[:,0].mean():.0f}, 1.02 {M[:,1].mean():.0f}, 1.03-1.06 {M[:,2:6].mean():.0f}, 1.07-1.12 {M[:,6:12].mean():.0f}; top two over next four {M[:,:2].mean()/M[:,2:6].mean():.1f}x; even trades giving 1.01-1.02 x{ratio(E, fc, 1, 2)[0]:.2f} [{lo:.2f}, {hi:.2f}]; QBs among the 26 top-two men: {len(qb)}" + (f" (mean {qb.mean():.0f}, the other {len(rest)} {rest.mean():.0f})" if len(qb) else ""))
