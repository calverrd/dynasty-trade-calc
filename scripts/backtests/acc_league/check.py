"""J98's self-test: python check.py JAN TRADE_LAB RAW ROS LEAGUES.json SIM.json. No verdict is printed; the planted and dealt runs are the scripts' own modes."""
import json, sys
import numpy as np
A = sys.argv[1:]; sys.argv = ["leagues.py", *A[:4], "none"]
import leagues as LGS, score as SC, trades as TR  # noqa: E402
ok = []
def t(nm, x): ok.append(bool(x)); print(("ok   " if x else "FAIL ") + nm)
g = np.random.default_rng(1); pos = np.array([0, 1, 1, 2, 2, 2, 3] * 4); n = len(pos); pre = g.uniform(5, 20, n); pts = np.round(g.gamma(2, 6, (n, 18)), 1); pl = (g.random((n, 18)) < .85).astype(np.uint8); teams = [np.arange(i * 7, i * 7 + 7) for i in range(4)]; sl = np.array([1, 1, 2, 1, 1, 0], np.int32); rep = np.array([10., 6., 6., 4.])
a, b = LGS.season(teams, pos, pre, pts, pl, sl, rep); p2, q2 = pts.copy(), pl.copy(); p2[:, 8:] = 99.; q2[:, 8:] = 1; c, d = LGS.season(teams, pos, pre, p2, q2, sl, rep)
t("a later week changes no earlier lineup or score", np.allclose(a[:, :8], c[:, :8]) and np.allclose(b[:, :8], d[:, :8]) and not np.allclose(a[:, 8:], c[:, 8:])); t("no lineup beats the best possible one", (a <= b + 1e-9).all())
t("the week's own scores don't set its lineup", (a < b - 1e-9).mean() > .3)
S = LGS.schedule(12, 14, g); t("everyone plays once a week, and everyone else within 11 weeks", all(sorted(x for m in w for x in m) == list(range(12)) for w in S) and len({tuple(sorted(m)) for w in S[:11] for m in w}) == 66)
L = json.load(open(A[4])); t("270 leagues, seasons 2015-2023, 12 teams", len(L) == 270 and {x["y"] for x in L} == set(range(2015, 2024)) and all(len(x["pts"]) == 12 for x in L)); x = L[17]; T = SC.truth(x); w = LGS.wins(x); p = np.array(x["pts"])[:, :x["reg"]].sum(1); o = sorted(range(12), key=lambda i: (-w[i], -p[i]))
t("the final table, worked out a second way", [T["place"][i] for i in o] == list(range(1, 13)) and T["po"].sum() == 6 and T["last"].sum() == 1 and T["lastmx"].sum() == 1 and not (T["lastmx"] & T["po"]).any() and np.allclose(T["won"].sum(1), w))
R = json.load(open(A[5])); C = SC.COL; F = np.array([[r[C.index(k)] for k in ("po", "last", "lastmx", "last0", "lastmx0", "w", "c")] for r in R]).reshape(-1, 12, 7); t("each league's chances add up (600% playoffs, 100% last)", np.allclose(F[:, :, 0].sum(1), 600, atol=1) and all(np.allclose(F[:, :, k].sum(1), 100, atol=1) for k in (1, 2, 3, 4))); t("wins so far add up", np.allclose(F[:, :, 5].sum(1), 6 * F[:, 0, 6]))
q = dict(L[17]); r = [z for z in R if z[0] == q["id"] and z[1] == 8 and z[2] == "W"]; t("the model was given Week 8's record and points", all(abs(sum(q["pts"][z[3]][:8]) - z[5]) < .01 and abs(sum(q["best"][z[3]][:8]) - z[6]) < .01 for z in r) and len(r) == 12)
born = {"old": 0., "young": 25 * 31556952.}; now = 30 * 31556952.; t("a deal's sides are read right", TR.side(dict(players=["old"], picks=[]), now, born) == (1, 0) and TR.side(dict(players=["young"], picks=[[2024, 1, None, None]]), now, born) == (0, 2) and TR.side(dict(players=["who"], picks=[]), now, born) is None)
tb = TR.table(dict(table=[[i, 12 - i, 1000 + (50 if i == 9 else 0) * 10 + i] for i in range(1, 13)]), g, "real"); t("thirds and unlucky", [tb[i][0] for i in (1, 4, 5, 8, 9, 12)] == [0, 0, 1, 1, 2, 2] and tb[9][1] and not tb[1][1])
print(f"{sum(ok)} of {len(ok)}"); sys.exit(0 if all(ok) else 1)
