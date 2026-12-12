"""Independent re-grade of the Weekly Report's lists (Dec 8, 2026). Does NOT import build_report.py: reads data/stats
directly and rebuilds each list from the rules as written in build_report.py's docstrings / code, then grades.

Lists (every season 2016-2025, every recap week W = 5..13, RB / WR / TE):
  hot / cold  season-to-date PPR PPG minus XFP per game, players with max(3, ceil(W/2)) games, 10+ XFP per game and
              a game in one of his team's last 2 games; top / bottom 12 by the gap.
  up / down   role score (Role Forecast weights, build_report.py UTIL_W) over his last 3 games inside the last 4 weeks
              vs his earlier games (3+), change of 8+ points, top 15 each way; risers must have played one of the last 2.
Outcome     his next games: weeks W+1..W+5, first 4 (hot / cold) or weeks W+1..W+4, first 3 (up / down); 2+ needed.
Added checks (not in the original grading):
  control     for hot / cold: every other 10+ XFP player that week whose PPG so far is within 1.5 of the flagged
              player's; is "scored less from here" just regression to the mean of PPG?
Usage: python regrade.py <repo>   -> prints a report, writes flags.csv (every flagged player-week, for the market test)
"""
import json, math, sys, os, csv
import statistics as st
ROOT = sys.argv[1]
UTIL_W = {"RB": dict(b0=1.6999, w=[0.03253, 6.84395, 12.65552, 0.15887, 0.33757], top=20.89),
          "WR": dict(b0=0.6621, w=[0.03233, 13.87153, 21.65826, -1.26954, 0.33745], top=18.21),
          "TE": dict(b0=0.4853, w=[0.0296, 27.69977, 22.58976, 7.82827, 0.17684], top=14.97)}


def pts(r):   # full PPR, the scoring every report table uses
    return (0.04 * r["py"] + 4 * r["ptd"] - 2 * r["int"] + 0.1 * (r["ry"] + r["cy"]) + 6 * (r["rtd"] + r["ctd"] + r["sttd"])
            + r["rec"] + 2 * (r["p2"] + r["r2"] + r["c2"]) - 2 * r["fl"])


def load(season):
    d = json.load(open(os.path.join(ROOT, f"data/stats/{season}.json"))); C = d["cols"]; out = []
    for pid, p in d["players"].items():
        if p["pos"] not in ("RB", "WR", "TE"): continue
        rows = []
        for raw in p["rows"]:
            r = {c: (0 if v is None else v) for c, v in zip(C, raw)}; r["pp"] = pts(r); rows.append(r)
        rows.sort(key=lambda r: r["w"])
        out.append(dict(id=pid, n=p["n"], pos=p["pos"], sl=p.get("sl"), rows=rows))
    return out


def grade(season, PL, R, F):
    tw, tcar = {}, {}
    for p in PL:
        for r in p["rows"]:
            tw.setdefault(r["tm"], set()).add(r["w"]); tcar[(r["w"], r["tm"])] = tcar.get((r["w"], r["tm"]), 0) + r["car"]
    for W in range(5, 14):
        mg = max(3, math.ceil(W / 2)); lines = []
        for p in PL:
            g = [r for r in p["rows"] if r["w"] <= W]
            if len(g) < mg: continue
            f = sum(r["pp"] for r in g) / len(g); x = sum(r["xfp"] for r in g) / len(g)
            last2 = sorted(w for w in tw.get(g[-1]["tm"], ()) if w <= W)[-2:]
            act = any(r["w"] in last2 and r["tm"] == g[-1]["tm"] for r in g)
            if x >= 10 and act: lines.append((p, f, x))
        lines.sort(key=lambda t: t[1] - t[2])
        flagged = {"cold": lines[:12], "hot": lines[-12:]}
        for lab, L in flagged.items():
            ids = {id(t[0]) for t in L}
            for p, f, x in L:
                nx = [r for r in p["rows"] if W < r["w"] <= W + 5][:4]
                if len(nx) < 2: continue
                n = sum(r["pp"] for r in nx) / len(nx)
                ctl = [(q, fq, xq) for q, fq, xq in lines if id(q) not in ids and abs(fq - f) <= 1.5]
                cl = []
                for q, fq, xq in ctl:
                    nq = [r for r in q["rows"] if W < r["w"] <= W + 5][:4]
                    if len(nq) >= 2: cl.append((sum(r["pp"] for r in nq) / len(nq), fq))
                R[lab].append(dict(season=season, W=W, f=f, x=x, nx=n, cl_less=(sum(a < b for a, b in cl) / len(cl)) if cl else None, cl_drop=(st.mean(b - a for a, b in cl)) if cl else None))
                F.append(dict(list=lab, season=season, W=W, n=p["n"], pos=p["pos"], id=p["id"], f=round(f, 2), x=round(x, 2), nx=round(n, 2)))
        # role movers
        mov = []
        for p in PL:
            M = UTIL_W[p["pos"]]; rows = [r for r in p["rows"] if r["w"] <= W]
            now = [r for r in rows if W - 3 <= r["w"]][-3:]
            if len(now) < 2 or now[-1]["w"] < W - 1: continue
            before = [r for r in rows if r["w"] < now[0]["w"]]
            if len(before) < 3: continue
            def role(rs):
                m = lambda k: sum(float(r[k] or 0) for r in rs) / len(rs)
                rsh = sum((r["car"] / tcar[(r["w"], r["tm"])]) if tcar.get((r["w"], r["tm"])) else 0 for r in rs) / len(rs)
                pred = M["b0"] + sum(w * v for w, v in zip(M["w"], [m("snpp"), rsh, m("tsh"), m("aysh"), m("pp")]))
                return max(0, min(100, 100 * pred / M["top"])), m("pp"), m("xfp")
            a, b = role(now), role(before)
            if max(a[0], b[0]) < 35: continue
            mov.append((p, a[0] - b[0], a[1], b[1], rows))
        up = sorted([m for m in mov if m[1] >= 8], key=lambda m: -m[1])[:15]; dn = sorted([m for m in mov if m[1] <= -8], key=lambda m: m[1])[:15]
        for lab, L in (("up", up), ("down", dn)):
            for p, dd, fnow, fwas, rows in L:
                nx = [r for r in p["rows"] if W < r["w"] <= W + 4][:3]
                if len(nx) < 2: continue
                n = sum(r["pp"] for r in nx) / len(nx); sea = sum(r["pp"] for r in rows) / len(rows)
                R[lab].append(dict(season=season, W=W, now=fnow, was=fwas, nx=n, sea=sea))
                F.append(dict(list=lab, season=season, W=W, n=p["n"], pos=p["pos"], id=p["id"], f=round(sea, 2), x="", nx=round(n, 2)))


R = dict(hot=[], cold=[], up=[], down=[]); F = []
for s in range(2016, 2026): grade(s, load(s), R, F)
pc = lambda v: f"{100 * v:.0f}%"
print("Independent re-grade, 2016-2025, recap weeks 5-13 (report's published numbers in brackets)\n")
for lab, pub in (("hot", "n 1019, gave back 71%, scored less 72%"), ("cold", "n 1003, closed 21%, scored more 50%")):
    L = R[lab]; gap = st.mean(r["f"] - r["x"] for r in L); ng = st.mean(r["nx"] - r["x"] for r in L)
    less = sum(r["nx"] < r["f"] for r in L) / len(L)
    cl = [r for r in L if r["cl_less"] is not None]
    print(f"{lab}: n {len(L)}; gap so far {gap:+.2f}, next {ng:+.2f}: {'gave back' if lab == 'hot' else 'closed'} {pc(1 - ng / gap)}; scored {'less' if lab == 'hot' else 'more'} from here {pc(less if lab == 'hot' else 1 - less)}   [{pub}]")
    print(f"   control (same week, PPG so far within 1.5, 10+ XFP, not on the list): scored less {pc(st.mean(r['cl_less'] for r in cl))}, average drop {st.mean(r['cl_drop'] for r in cl):+.2f} PPG"
          f"  vs flagged: scored less {pc(sum(r['nx'] < r['f'] for r in cl) / len(cl))}, average drop {st.mean(r['f'] - r['nx'] for r in cl):+.2f} PPG  (n with controls {len(cl)})")
    for h, lo, hi in (("2016-20", 2016, 2020), ("2021-25", 2021, 2025)):
        Q = [r for r in L if lo <= r["season"] <= hi]; g2 = st.mean(r["f"] - r["x"] for r in Q); n2 = st.mean(r["nx"] - r["x"] for r in Q)
        print(f"   {h}: n {len(Q)}, {'gave back' if lab == 'hot' else 'closed'} {pc(1 - n2 / g2)}, scored {'less' if lab == 'hot' else 'more'} {pc(sum((r['nx'] < r['f']) == (lab == 'hot') for r in Q) / len(Q))}")
for lab, pub in (("up", "n 1119, kept 44%, beat own season avg 54%"), ("down", "n 1043, kept 53%, under own season avg 63%")):
    L = R[lab]; kept = sum(r["nx"] - r["was"] for r in L) / sum(r["now"] - r["was"] for r in L)
    side = sum((r["nx"] > r["sea"]) if lab == "up" else (r["nx"] < r["sea"]) for r in L) / len(L)
    u8 = sum(r["nx"] < 8 for r in L) / len(L)
    print(f"{lab}: n {len(L)}; kept {pc(kept)} of the change; {'beat' if lab == 'up' else 'under'} own season average {pc(side)}; under 8 PPG next {pc(u8)}   [{pub}]")
with open("flags.csv", "w", newline="") as fh:
    wr = csv.DictWriter(fh, fieldnames=list(F[0].keys())); wr.writeheader(); wr.writerows(F)
print(f"\nflags.csv: {len(F)} flagged player-weeks")
