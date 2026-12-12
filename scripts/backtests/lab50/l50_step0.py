"""Lab 50 step 0: the sell table's RB / TE / WR cells recounted on base seasons 2015-2024 must match
data/age-curves.json exactly, and the WR next-year formula refitted on 2011-2024 must match nextYear.WR."""
import sys
import numpy as np
import l50_common as L

ss = L.seasons(sys.argv[1])
ok_all = True
for pos, tep in (("RB", 0.0), ("WR", 0.0), ("TE", 0.5)):
    d = ss[ss.position == pos].copy()
    d["ppg"] = (d.pts + tep * d.rec) / d.gp
    ok = d[d.gp >= 8]
    P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
    B = ok[(ok.ppg >= 12) & ok.season.between(2015, 2024) & ok.age.notna()].copy()
    B["y"] = [int(P.get((p, s + 1), 0) >= 12) for p, s in zip(B.player_id, B.season)]
    B["key"] = [L.cell_key(pos, a, p) for a, p in zip(B.age, B.ppg)]
    for key, (k, n) in L.cell_groups(pos).items():
        g = B[B.key == key]
        same = (int(g.y.sum()), len(g)) == (k, n)
        ok_all &= same
        print(f"{pos} {key[0]} ages {key[1]}: recount {int(g.y.sum())}/{len(g)}, shipped {k}/{n}{'' if same else '  <-- MISMATCH'}")
# WR formula, as scripts/age/next_year_wr.py fits it (base seasons 2011-2024)
d = ss[ss.position == "WR"].copy(); d["ppg"] = d.pts / d.gp
ok = d[d.gp >= 8]; P = {(p, s): v for p, s, v in zip(ok.player_id, ok.season, ok.ppg)}
B = ok[(ok.ppg >= 12) & ok.season.between(2011, 2024) & ok.age.notna()].copy()
B["y"] = [int(P.get((p, s + 1), 0) >= 12) for p, s in zip(B.player_id, B.season)]
B["prev"] = [P.get((p, s - 1), np.nan) for p, s in zip(B.player_id, B.season)]
B["noprev"] = B.prev.isna().astype(float)
pm = float(B.prev.mean())
X = B[["ppg", "age", "prev", "noprev"]].astype(float).fillna({"prev": pm})
from sklearn.linear_model import LogisticRegression
mu, sd = X.mean(), X.std() + 1e-9
m = LogisticRegression(C=1.0, max_iter=3000).fit((X - mu) / sd, B.y)
b = m.coef_[0] / sd.values
got = {"intercept": round(float(m.intercept_[0] - (b * mu.values).sum()), 4), "ppg": round(b[0], 4), "age": round(b[1], 4),
       "prev": round(b[2], 4), "noprev": round(b[3], 4), "n": len(B), "hits": int(B.y.sum())}
same = all(abs(got[k] - L.WRF[k]) < 1e-4 for k in ("intercept", "ppg", "age", "prev", "noprev")) and got["n"] == L.WRF["n"] and got["hits"] == L.WRF["hits"]
ok_all &= same
print(f"WR formula refit: {got} | shipped {dict((k, L.WRF[k]) for k in got)} -> {'match' if same else 'MISMATCH'}")
print("STEP 0", "PASSED" if ok_all else "FAILED")
