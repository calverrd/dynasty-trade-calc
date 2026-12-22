"""Trade 3 (plan item 10): the SELL NOW / SELL WINDOW odds, recounted. How many players at his position and age who scored 12+ PPG did it again the next season (8+ games both times), base seasons 2015-2024, split at the position's median PPG.
From NUMBERS N93 and N146 and the page's Sell table text. The age bands and which of them share a cell are taken from data/age-curves.json (N146: no rule for them is on record); every count is mine. usage: python3 tr10_sell.py"""
import re
from common import *
import panel as P, market as K
MIN = 12.; T = site("data/age-curves.json")["sell"]["table"]
band = lambda pos, a: sum(a >= e for e in T[pos]["ages"])                                       # number of edges he has reached: RB 27 (SELL WINDOW) opens a band, RB 28 (SELL NOW) the next


def base(first=2015, last=2024):
    """[(position, age on Sep 1, PPG, again?, name, year)]"""
    pp = P.people(); o = []
    for g, L in P.GAMES.items():
        x = pp.get(g)
        if not x or not x["born"]: continue
        for y in range(first, last + 1):
            ps = [q["pos"] for q in L if q["y"] == y]
            if not ps: continue
            pos = max(set(ps), key=ps.count); pos = "RB" if pos == "FB" else pos
            if pos not in T: continue
            s = P.seasons(g, pos)
            if s[y][0] >= 8 and s[y][1] >= MIN: n = s.get(y + 1, (0, 0)); o.append((pos, P.age(x["born"], y, 9, 1), s[y][1], n[0] >= 8 and n[1] >= MIN, x["name"], y))
    return o


def cells(B):
    """{(position, 'top' or 'bot', band): (hits, players)} with the bands that share a cell in the file added together; and the medians"""
    med = {p: round(st.median(b[2] for b in B if b[0] == p), 1) for p in T}; o = {}
    for p in T:
        for half in ("top", "bot"):
            raw = [[0, 0] for _ in range(6)]
            for b in B:
                if b[0] == p and (b[2] > med[p]) == (half == "top"): c = raw[band(p, b[1])]; c[0] += b[3]; c[1] += 1
            f = [tuple(c) for c in T[p][half]]; i = 0
            while i < 6:
                j = i
                while j + 1 < 6 and f[j + 1] == f[i]: j += 1
                s = (sum(c[0] for c in raw[i:j + 1]), sum(c[1] for c in raw[i:j + 1]))
                for k in range(i, j + 1): o[(p, half, k)] = s
                i = j + 1
    return o, med


def flag(pos, now, ppg, med):
    """SELL NOW / SELL WINDOW from today's age (N93): backs 27 / 28; receivers 29 under the median / 31; tight ends under the median 31 / 32"""
    if pos == "RB": return "SELL NOW" if now >= 28 else "SELL WINDOW" if now >= 27 else None
    if pos == "WR": return "SELL NOW" if now >= 31 else "SELL WINDOW" if now >= 29 and ppg <= med else None
    if pos == "TE" and ppg <= med: return "SELL NOW" if now >= 32 else "SELL WINDOW" if now >= 31 else None


def current(C, med):
    """{key: (flag, percent, hits, players, PPG, season)} for everyone over 12 PPG: this season with 8+ games, else last season"""
    o = {}
    for g, x in P.people().items():
        if not x["born"] or g not in P.GAMES: continue
        for pos in ("RB", "WR", "TE"):
            if (x["pos"] if x["pos"] != "FB" else "RB") != pos: continue
            s = P.seasons(g, pos); y = next((y for y in (NOW, NOW - 1) if s.get(y, (0,))[0] >= 8), None)
            if y is None or s[y][1] < MIN: continue
            f = flag(pos, P.age(x["born"], 2026, 12, 22), s[y][1], med[pos]); h, n = C[(pos, "top" if s[y][1] > med[pos] else "bot", band(pos, P.age(x["born"], y, 9, 1)))]; o[(pos, K.key(x["name"]))] = (f, 100 * h / n, h, n, s[y][1], y)
    return o

if __name__ == "__main__":
    B = base(); C, med = cells(B); print("   base seasons 2015-2024:", {p: sum(b[0] == p for b in B) for p in T}, "medians", med)
    compare("10 SELL odds", "every cell's repeats and players", [(f"{p} {h} band {i} {w}", C[(p, h, i)][j], T[p][h][i][j]) for p in T for h in ("top", "bot") for i in range(6) for j, w in enumerate(("repeats", "players"))], 0, exact=True, dec=0)
    compare("10 SELL odds", "the three medians", [(p, med[p], T[p]["med"]) for p in T], 0, exact=True)
    me = current(C, med)
    for tag in "ABCDEF":
        pg = {}
        for r in priv(f"cap/chart_{tag}.json")["rows"]:
            for t, why in r["tags"]:
                m = re.search(r"(SELL NOW|SELL WINDOW) \((\d+)% of similar players repeat 12\+ PPG(?:: (\d+) of (\d+))?", why)
                if m: pg[(re.match("[A-Z]+", r["chip"]).group(0), K.key(r["name"]))] = (m.group(1), int(m.group(2)), m.group(3), m.group(4))
        mine = {k: v for k, v in me.items() if v[0]}; both = sorted(set(pg) & set(mine)); print(f"   League {tag}: badges on the chart {len(pg)}, flagged by me {len(mine)}; the same badge {sum(pg[k][0] == mine[k][0] for k in both)} of {len(both)}; only on the page {sorted(k[1] for k in set(pg) - set(mine))}; only mine {sorted(k[1] for k in set(mine) - set(pg))}")
        compare("10 SELL odds", f"League {tag}: the percent on each badge", [(k[1], mine[k][1], pg[k][1]) for k in both], 0, exact=True, dec=0)
        compare("10 SELL odds", f"League {tag}: the count beside a thin cell", [(k[1] + w, mine[k][i], float(pg[k][i])) for k in both if pg[k][3] for i, w in ((2, " repeats"), (3, " players"))], 0, exact=True, dec=0)
    save("tr10")
