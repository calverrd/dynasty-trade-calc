#!/usr/bin/env python3
"""Role Forecast, development on 2013-2019 only (each season held out): what do hurt exits and missing teammates add to RF3 / US3? usage: SL=<folder with role_v3 + stack_lab scripts> python3 role_dev.py"""
import os, sys
sys.path[:0] = [os.environ["SL"]]; sys.argv = sys.argv[:1]
from role_confirm import *     # role_v3's own frame, features, fit and grader
M = pd.read_pickle(LAB + "/role_mates.pkl"); KEY = ["player_id", "season", "week"]; new = [c for c in M.columns if c not in A.columns]
A2 = full(A.merge(M[KEY + new], on=KEY, how="left"))
Rx = {c: c + "x" for c in RAW}
def swap(B):   # the same frame with his averages taken without the games he left hurt
    B = B.copy()
    for c, x in Rx.items(): B[c] = B[x]
    for c in RAW: B[c + "_t"] = B[c] * B.thin
    for c in ("snpp", "tsh", "rsh"): B[c + "_d"] = B[c + "_2"].where(B.x_exit == 0, B[c + "_s"]) - B[c + "_s"]; B[c + "_1d"] = np.where(B.x_exit > 0, 0.0, B[c] - B[c + "_s"])
    return B
S2 = swap(A2)
for B in (A2, S2):
    for q in "rt":
        B[f"ab_{q}_d"] = B[f"ab_{q}_1"] - B[f"ab_{q}_4"]
        for h in ("1", "4", "s"): B[f"ab_{q}_{h}_own"] = B[f"ab_{q}_{h}"] * (B.rsh_4 if q == "r" else B.tsh_4) * 5
        B[f"mh_{q}_own"] = B[f"mh_{q}"] * (B.rsh_4 if q == "r" else B.tsh_4) * 5
MR = ["ab_r_1", "ab_r_4", "ab_r_s", "mh_r"]; MT = ["ab_t_1", "ab_t_4", "ab_t_s", "mh_t"]; OW = [f"ab_{q}_{h}_own" for q in "rt" for h in ("1", "4", "s")] + ["mh_r_own", "mh_t_own"]
FORMS = {"RF3": (A2, RF3), "+exit flag": (A2, RF3 + ["x_exit"]), "averages w/o exits": (S2, RF3), "w/o exits + flag": (S2, RF3 + ["x_exit"]), "+mates": (A2, RF3 + MR + MT), "+mates hurt only": (A2, RF3 + ["mh_r", "mh_t"]),
         "+mates x own": (A2, RF3 + MR + MT + OW), "both": (S2, RF3 + ["x_exit"] + MR + MT), "both x own": (S2, RF3 + ["x_exit"] + MR + MT + OW),
         "US3": (A2, US3), "US both": (S2, US3 + ["x_exit"] + MR + MT), "US both x own": (S2, US3 + ["x_exit"] + MR + MT + OW)}
if __name__ == "__main__":
    DV = list(range(2013, 2020)); out = []
    for S in DV:
        for p in ("RB", "WR", "TE"):
            te = None
            for n, (B, cs) in FORMS.items():
                D = B[(B.season <= 2019) & (B.position == p)]; tr, t = D[D.season != S], D[D.season == S]
                if te is None: te = t.copy()
                te[n] = rfit(tr, t, cs)
            out.append(te)
    R = pd.concat(out); R.to_pickle(LAB + "/role_dev24.pkl"); print(len(R), "forecasts, 2013-2019"); score(R, list(FORMS), base="RF3")
    for lab, m in (("he left this game hurt", R.x_exit > 0), ("an exit in his last 4", R.snpp_4x != R.snpp_4), ("a teammate left hurt", (R.mh_r > .1) | (R.mh_t > .08)), ("teammates out lately (15%+ of targets or 25%+ of carries)", (R.ab_r_4 > .25) | (R.ab_t_4 > .15)), ("none of these", (R.snpp_4x == R.snpp_4) & (R.mh_r <= .1) & (R.mh_t <= .08) & (R.ab_r_4 <= .25) & (R.ab_t_4 <= .15))):
        print(f"\n{lab}: {int(m.sum())}"); score(R[m], ["RF3", "both", "both x own"], base="RF3")
    b = R.assign(d=(R["both x own"] - R.nxt) ** 2 - (R.RF3 - R.nxt) ** 2); print("\nboth x own against RF3 by season, squared error"); print(b.groupby(["season", "position"]).apply(lambda g: round(np.average(g.d, weights=g.nf), 2)).unstack().T.to_string())
