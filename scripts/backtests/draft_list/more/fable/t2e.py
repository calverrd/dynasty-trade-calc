import os as _os, sys as _sys; _sys.path.insert(0, _os.path.dirname(_os.path.abspath(__file__))); import paths as _P
import sys, json, numpy as np
import t2lib as T
K = json.load(open(_P.ROOT + "/ktc.json")); k = np.sort([q["oneQBValues"]["value"] for q in K["players"] if q["position"] != "RDP"])[::-1]
print("today's KTC one-QB value by overall rank: " + ", ".join(f"#{r} {k[r-1]}" for r in (1, 3, 5, 7, 10, 13, 14, 17, 20, 21, 25, 27, 32, 52)))
A = T.Data(first=2005); C = list(range(2011, 2024)); l, fmt = T.LEAGUES["C"]; O = A.orders(fmt); w = A.worth(l, 3, C); M = np.array([w[O[c][:24]].values for c in C]); rng = np.random.default_rng(3)
for s, n in ((0, "1.01"), (1, "1.02")):
    r = [M[i, s].mean() / M[i, 2:6].mean() for i in (rng.integers(0, 13, 13) for _ in range(5000))]; print(f"{n} over the 1.03-1.06 average: {M[:, s].mean()/M[:, 2:6].mean():.1f}x, classes resampled [{np.percentile(r, 5):.1f}, {np.percentile(r, 95):.1f}]; ahead of that class's 1.03-1.06 average in {int((M[:, s] > M[:, 2:6].mean(1)).sum())} of 13 classes; 2019-2023 alone {int((M[8:, s] > M[8:, 2:6].mean(1)).sum())} of 5; median {np.median(M[:, s]):.0f}")
OLD = list(range(2005, 2011)); wo = A.worth(l, 3, OLD); Oo = A.orders(fmt, real=False); Mo = np.array([wo[Oo[c][:24]].values for c in OLD]); allM = np.vstack([Mo, M])
print(f"all 19 classes, 2005-2023: 1.01 {allM[:,0].mean():.0f}, 1.02 {allM[:,1].mean():.0f}, 1.03-1.06 {allM[:,2:6].mean():.0f}, 1.07-1.12 {allM[:,6:12].mean():.0f}; top two over next four {allM[:,:2].mean()/allM[:,2:6].mean():.1f}x")
