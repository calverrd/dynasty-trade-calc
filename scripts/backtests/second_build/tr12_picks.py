"""Trade 5 (plan item 12): what a rookie pick becomes. Hit / Starter only / Bust by slot, counted again from draft results and seasons. METHODS section 8, NUMBERS N69-N71, the page's Pick odds text.
Order: each class of 2015-2023 by NFL pick, backs moved up 18; for 1QB leagues quarterbacks moved down until about one a class is in the first 12. Best season with 8+ games through 2025. Later groups pooled so a hit never gets likelier. usage: python3 tr12_picks.py"""
import re
from common import *
import panel as P
GR = ((1, 4), (5, 8), (9, 12), (13, 18), (19, 24), (25, 36), (37, 48), (49, 9999))


def table(down, D):
    """[(hit %, starter only %, bust %)] a group, pooled; and quarterbacks a class in the first 12"""
    c = [[0, 0, 0] for _ in GR]; q12 = 0
    for y in range(2015, 2024):
        L = sorted((k + (down if p == "QB" else -18 if p == "RB" else 0), k, g, p) for (yy, k), (g, p, n) in D.items() if yy == y and p in P.MARK)                    # same slot after the moves: the higher NFL pick first (mine)
        for i, (_, k, g, p) in enumerate(L):
            j = next(j for j, (a, b) in enumerate(GR) if a <= i + 1 <= b); b = P.best(g, p, range(2015, NOW)) if g else None; c[j][2] += 1; q12 += p == "QB" and i < 12
            if b is not None and b >= P.MARK[p]: c[j][0] += 1
            elif b is not None and b >= P.START[p]: c[j][1] += 1
    B = []
    for j, x in enumerate(c):
        B.append([list(x), [j]])
        while len(B) > 1 and B[-1][0][0] / B[-1][0][2] > B[-2][0][0] / B[-2][0][2]: x_, j_ = B.pop(); B[-1][0] = [a + b for a, b in zip(B[-1][0], x_)]; B[-1][1] += j_
    o = {}
    for x, js in B:
        for j in js: h, b = fix(100 * x[0] / x[2], 0), fix(100 * (x[2] - x[0] - x[1]) / x[2], 0); o[j] = (h, 100 - h - b, b)                                          # the three add to 100: the middle one takes the rounding (mine)
    return [o[j] for j in range(len(GR))], q12 / 9, c

if __name__ == "__main__":
    D = P.drafted(); print("   drafted QB / RB / WR / TE, classes 2015-2023:", sum(1 for (y, k), v in D.items() if 2015 <= y <= 2023 and v[1] in P.MARK), "without an id:", sum(1 for (y, k), v in D.items() if 2015 <= y <= 2023 and v[1] in P.MARK and not v[0]))
    sf, _, raw = table(0, D); tries = {n: table(n, D)[1] for n in (0, 16, 24, 32, 40, 48, 64, 96)}; down = min(tries, key=lambda n: abs(tries[n] - 1)); qb, _, raw1 = table(down, D); print("   quarterbacks a class in the first 12, by picks moved down:", {k: round(v, 2) for k, v in tries.items()}, "->", down)
    for tag, T, lab in (("A", sf, "superflex"), ("C", qb, "1QB")):
        t = priv(f"cap/chart_{tag}.json")["picks"]; pg = []
        for x in re.split(r"\n(?=(?:Early|Mid|Late|3rd|4th|5th|Later|Round|Undrafted)[^\n]*)", t[t.find("Bust"):]):
            h = re.search(r"rookie picks? (\d+)", x); n = [int(v) for v in re.findall(r"^(\d+)%$", x, re.M)]; hit = re.search(r"(\d+)% hit", x)
            if h and hit: pg.append((int(h.group(1)), int(hit.group(1)), n))
        prs = []
        for lo, hit, n in pg:
            j = next(j for j, (a, b) in enumerate(GR) if a == lo); prs.append((f"picks {GR[j][0]}-{GR[j][1]} hit", T[j][0], hit)); rest = n[1:] if n and n[0] == hit else n
            if len(rest) == 2: prs += [(f"picks {GR[j][0]}-{GR[j][1]} starter only", T[j][1], rest[0]), (f"picks {GR[j][0]}-{GR[j][1]} bust", T[j][2], rest[1])]
            elif len(rest) == 1: prs.append((f"picks {GR[j][0]}-{GR[j][1]} bust", T[j][2], rest[0]))                                                                 # a small bar prints no number of its own
        compare("12 pick odds", f"{lab}: every number on the chart's fold", prs, 0, exact=True, dec=0)
        f = site("data/pick-odds.json")["sf" if lab == "superflex" else "oneQb"]; compare("12 pick odds", f"{lab}: the file behind it, all 8 groups", [(f"picks {a}-{b} {w}", T[j][i], f[j][i + 2]) for j, (a, b) in enumerate(GR) for i, w in enumerate(("hit", "starter only", "bust"))], 0, exact=True, dec=0)
    save("tr12")
