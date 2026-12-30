"""J73, a printed number done again: what the favoured side was still worth two summers later, now graded by the page's own formula (the bonus for the best man in). run.txt added raw prices up, which flatters the side with more men.
  python kept.py RAW TRADE_LAB      -> out/kept.txt. No rule hangs on it"""
import json, os, sys
from concurrent.futures import ProcessPoolExecutor

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from pageval import edge  # noqa: E402
from team import J  # noqa: E402


def one(a):
    raw, lab, k = a; l, d, Y, rate, gm, yr, pos, _, spot, _, _ = J.load(raw, lab, k, False); V = {(i, y): v for i, y, v in zip(d.id, d.yr, d.v)}; top = d.groupby("yr").v.max(); E = json.load(open(f"{lab}/even_{J.FMT[k]}.json")); out = {}; ids = d.id.values
    F = [("F1",), ("F1", "F2"), ("F1", "F2", "F3"), ("F1", "F2", "F3", "F4")]
    for y in range(2015, 2022):
        r = [J.z1(J.fitted(J.design(d, f, rate, gm), Y["long"], yr, pos, [z for z in J.YEARS if z != y], [y]), 0.) for f in F]; t = E[str(y)]; z = np.array([edge([V.get((ids[i], y + 2), 0.) for i in x[1]], [V.get((ids[i], y + 2), 0.) for i in x[0]], top[y + 2]) for x in t]); fl = J.fill(spot, "long", y); sg = [np.sign([x[3] - x[2] for x in t])]
        for q in r: sg.append(np.sign([sum(q[i] for i in x[1]) + fl * max(len(x[0]) - len(x[1]), 0) - sum(q[i] for i in x[0]) - fl * max(len(x[1]) - len(x[0]), 0) for x in t]))
        out[y] = [float((s * z).mean()) for s in sg]
    return k, out


if __name__ == "__main__":
    if len(sys.argv) != 3: sys.exit(__doc__)
    with ProcessPoolExecutor(4) as ex: R = dict(ex.map(one, [(sys.argv[1], sys.argv[2], k) for k in J.LG]))
    m = np.array([[R[k][y] for y in range(2015, 2022)] for k in R]).mean(0); n = ["today's Hold line", "price by position", "+ age", "+ his last season", "+ this season's price"]; s = "J73's even trades graded again two summers later by the page's formula, summers 2015-2021, leagues A-D: the favoured side's edge in %: " + "; ".join(f"{a} {m[:, i].mean():+.1f} (up in {int((m[:, i] > 0).sum())} of 7)" for i, a in enumerate(n)); print(s); open(os.path.join(HERE, "out", "kept.txt"), "w").write(s + "\n")
