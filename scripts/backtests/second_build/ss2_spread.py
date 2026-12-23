"""Item 2 sits a thousandth under its line (0.299 against 0.30), so: the same comparison with ten other random holdouts in my fit. Printed for the record; the result in the table stays the first one. usage: python3 ss2_spread.py"""
from common import *
import ss1_proj as S1, weekly as W
if __name__ == "__main__":
    F = W.cached("frame2", W.frame); s, w, k = W.masks(F); FEED, PJ = S1.FEED, S1.PJ
    forty = [q for p, n in (("QB", 8), ("RB", 12), ("WR", 14), ("TE", 6)) for q in [z for z, x in sorted(FEED.items(), key=lambda z: -(z[1]["stats"].get("pts_ppr") or 0)) if x["player"]["position"] == p and z in PJ["p"]][:n]]; G = []; al = collections.defaultdict(list)
    for sd in range(10):
        o = {F["g2s"].get(F["M"][i][0]): v[0] for i, v in W.ours(F, k == 1, k == 2, seed=sd).items()}; d = [abs(o[q] - PJ["p"][q][0]) for q in forty if q in o]; G.append(sum(d) / len(d)); [al[q].append(o[q]) for q in forty if q in o]
    d = [abs(sum(v) / len(v) - PJ["p"][q][0]) for q, v in al.items()]
    print("40 starters, typical gap with ten other random holdouts:", [round(g, 3) for g in G], f"average {sum(G) / 10:.3f}, over 0.30 in {sum(g > .3 for g in G)} of 10; the ten averaged first: {sum(d) / len(d):.3f}, biggest {max(d):.2f}")
