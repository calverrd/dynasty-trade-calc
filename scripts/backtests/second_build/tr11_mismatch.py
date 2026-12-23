"""Item 11, the owner's question: how many players show odds of a hit season that don't fit their projected best season (a 2026 back: 61% for 15+ PPG, projected 12.6)?
The projection is meant to be the middle outcome, so odds of 50% or more should go with a projection at or over the mark, and lower odds with one under it. Counted on the page's own numbers; what past rookies did says which of the two was nearer.
It grades numbers the site already shows and changes nothing. usage: python3 tr11_mismatch.py"""
import re
from common import *
import panel as P
F = {p: v["players"] for p, v in site("data/rookie-y2.json")["pos"].items()}
odd = lambda p, x: "high odds, low projection" if x["now"] >= 50 and x["proj"] < P.MARK[p] else "low odds, high projection" if x["now"] < 50 and x["proj"] >= P.MARK[p] else None

if __name__ == "__main__":
    pg = priv("cap/rookies.json"); out = {}
    for y in (2026, 2025):
        L = []; n = 0
        for p in ("QB", "RB", "WR", "TE"):
            for r in pg[f"{p}|{y}"]["rows"]:
                c = r["c"]; h = re.match(r"(\d+)%", c[2])
                if not h or not re.match(r"[\d.]+$", c[4]): continue
                n += 1; k = odd(p, dict(now=float(h.group(1)), proj=float(c[4])))
                if k: L.append((k, p, next(x["n"] for x in F[p] if x["gid"] == r["id"]), int(h.group(1)), float(c[4]), P.MARK[p], round(float(c[4]) - P.MARK[p], 1)))
        print(f"   {y} rookies on the page with both numbers: {n}; don't fit: {len(L)}"); out[y] = L
        for l in sorted(L, key=lambda l: l[-1] if l[0][0] == "h" else -l[-1]): print("      ", l)
    L = []
    for p in ("QB", "RB", "WR", "TE"):                                                          # the 2025 class also shows a live number, while the projection stays where it was when his rookie year ended
        for r in pg[f"{p}|2025"]["rows"]:
            lv = re.search(r"live (\d+)%", r["c"][2])
            if lv and re.match(r"[\d.]+$", r["c"][4]):
                k = odd(p, dict(now=float(lv.group(1)), proj=float(r["c"][4])))
                if k: L.append((k, p, next(x["n"] for x in F[p] if x["gid"] == r["id"]), "end of rookie year " + r["c"][2].split("%")[0] + "%, live " + lv.group(1) + "%", float(r["c"][4]), P.MARK[p]))
    print(f"   2025 rookies whose live odds don't fit the projection beside them: {len(L)}"); [print("      ", l) for l in L]
    # past classes, end of the rookie year, each scored by a fit that never saw it
    E = [(p, x) for p in F for x in F[p] if x["yr"] <= P.LAST and x.get("now") is not None and x.get("settled")]; hit = lambda p, x: (x["best"] or 0) >= P.MARK[p]
    print(f"   past rookies (classes 2011-2023) with both numbers: {len(E)}")
    for k in ("high odds, low projection", "low odds, high projection"):
        for p in ("QB", "RB", "WR", "TE", "all"):
            S = [(q, x) for q, x in E if (p == "all" or q == p) and odd(q, x) == k]
            if S: print(f"      {k}, {p}: {len(S)} players, average odds {sum(x['now'] for q, x in S) / len(S):.0f}%, hit {sum(hit(q, x) for q, x in S)} ({100 * sum(hit(q, x) for q, x in S) / len(S):.0f}%); projected {sum(x['proj'] for q, x in S) / len(S):.1f} on average, median best season {st.median((x['best'] or 0) for q, x in S):.1f}")
    print("   how far the projection leans, by the odds beside it (past rookies): share whose best Year 2-3 season beat the projection; 50% is a fair middle")
    for p in ("QB", "RB", "WR", "TE", "all"):
        for lo, hi in ((0, 10), (10, 25), (25, 50), (50, 101)):
            S = [(q, x) for q, x in E if (p == "all" or q == p) and lo <= x["now"] < hi]
            if len(S) >= 8: print(f"      {p} odds {lo}-{min(hi, 100)}%: {len(S)} players, projected {sum(x['proj'] for q, x in S) / len(S):.1f}, did (median) {st.median((x['best'] or 0) for q, x in S):.1f}, beat it {100 * sum((x['best'] or 0) > x['proj'] for q, x in S) / len(S):.0f}%; odds said {sum(x['now'] for q, x in S) / len(S):.0f}%, hit {100 * sum(hit(q, x) for q, x in S) / len(S):.0f}%")
    with open(os.path.join(OUT, "tr11_mismatch.json"), "w") as h: json.dump({str(k): v for k, v in out.items()}, h, indent=1)
