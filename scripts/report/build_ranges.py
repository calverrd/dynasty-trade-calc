#!/usr/bin/env python3
"""Rest-of-season finish ranges from Role Forecast v2 comps ("RB1 55% of the time").

Usage: python scripts/report/build_ranges.py REPO_DIR        (writes data/finish-ranges.json; run once a season)

Every RB / WR / TE player-week in the finished seasons of data/stats (recap weeks 4 to last-2, 3+ games, played in one of
his team's last 2 weeks). Forecast = Role Forecast v2 (V2 below, the same numbers as index.html UTIL_W2): the site's v1
formula over his last 4 games and over his season to date, blended. Outcome: his rest-of-season PPR PPG rank at his
position among players who played at least half the remaining weeks (min 2): 1-6, 7-12, 13-24, 25-36, 37+, or "missed"
(played under half the rest: injury, benching; counted, not dropped).
Table: for each position and number of weeks left (10+, 6-9, 5, 4, 3; none for 2), every 0.5 PPG of forecast from the lowest to
the highest, the tier shares of the 100 player-weeks with the nearest forecasts (for 5, 4 and 3: from the same number of weeks left, one more or one less), then smoothed so a higher forecast never
shows lower odds of a top-6 / 12 / 24 / 36 finish (pool-adjacent-violators on each cumulative share; "missed" left as is).
The site looks up the nearest step. --grade re-runs the held-out check on the shipped table recipe.
Graded on held-out seasons before shipping (Dec 8 2026, --grade on this exact recipe): Brier skill vs the band's base
rates 10.0% (tables built from earlier seasons only) / 10.3% (other seasons), positive in every season; P(top 12) within
5 / 4 points in every 10-point bin; P(top 24) within 5 / 3 points except the 90%+ bin from earlier seasons only (said 92,
got 82, 147 player-weeks). Before smoothing, the same comps beat comps on season PPG in 8 of 9 / 8 of 10 seasons
(~/v2/ranges100.py); 60 comps (the first try) ran hot at the top end.
Dec 31 2026 (J115, scripts/backtests/finish_bar/): the finish odds held at every number of weeks left, "missed" ran about double, because the season files of
2016-2025 left out most games without a touch. Built on the mended files, from 2013, with a table each for 5, 4 and 3 weeks left, it holds; at 2 it doesn't."""
import json, math, os, sys
from datetime import datetime, timezone
ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
V1 = {"RB": dict(b0=1.6999, w=[0.03253, 6.84395, 12.65552, 0.15887, 0.33757]), "WR": dict(b0=0.6621, w=[0.03233, 13.87153, 21.65826, -1.26954, 0.33745]),
      "TE": dict(b0=0.4853, w=[0.0296, 27.69977, 22.58976, 7.82827, 0.17684])}
V2 = {"RB": dict(a=0.4047, b=0.6311, c=-0.1918), "WR": dict(a=0.2547, b=0.7902, c=-0.3386), "TE": dict(a=0.3579, b=0.7084, c=-0.341)}
TIERS = ["1-6", "7-12", "13-24", "25-36", "37+", "missed"]; K = 100; STEP = 0.5
# tiers, 100 comps, 0.5 steps, weeks left: NUMBERS.md N45. Each table: shown at lo to hi weeks left, its comps from a to b weeks left (J115)
WEEKS = {"10+": (10, 99, 10, 99), "6-9": (6, 9, 6, 9), "5": (5, 5, 4, 6), "4": (4, 4, 3, 5), "3": (3, 3, 2, 4)}
def key(left): return next((k for k, (lo, hi, _, _) in WEEKS.items() if lo <= left <= hi), None)
band = lambda left: "10+" if left >= 10 else "6-9" if left >= 6 else "2-5"   # the bands of the file built Dec 9 2026; the labs that grade it read them
def ppr(r): return (0.04 * r["py"] + 4 * r["ptd"] - 2 * r["int"] + 0.1 * (r["ry"] + r["cy"]) + 6 * (r["rtd"] + r["ctd"] + r["sttd"]) + r["rec"] + 2 * (r["p2"] + r["r2"] + r["c2"]) - 2 * r["fl"])
def forecast(pos, g, tcar):
    def p1(rs):
        v = V1[pos]; m = lambda k: sum(float(r[k]) for r in rs) / len(rs)
        rsh = sum((r["car"] / tcar[(r["w"], r["tm"])]) if tcar.get((r["w"], r["tm"])) else 0 for r in rs) / len(rs)
        return v["b0"] + sum(w * x for w, x in zip(v["w"], [m("snpp"), rsh, m("tsh"), m("aysh"), m("pp")]))
    b = V2[pos]; return b["c"] + b["a"] * p1(g[-4:]) + b["b"] * p1(g)
def season_rows(root, y):
    d = json.load(open(os.path.join(root, f"data/stats/{y}.json"))); C = d["cols"]; P = []; tcar, tw = {}, {}
    for pid, p in d["players"].items():
        rs = sorted([dict(zip(C, [0 if v is None else v for v in r])) for r in p["rows"]], key=lambda r: r["w"])
        for r in rs:   # team carries over EVERY player in the file, QBs included (as the site and build_report count them)
            tcar[(r["w"], r["tm"])] = tcar.get((r["w"], r["tm"]), 0) + r["car"]; tw.setdefault(r["tm"], set()).add(r["w"])
        if p["pos"] not in ("RB", "WR", "TE"): continue
        for r in rs: r["pp"] = ppr(r)
        P.append((pid, p["pos"], rs))
    return d, P, tcar, tw
def main():
    # (Dec 31, J115) from 2013: the Role Forecast they bin on needs snap counts, and those start in 2013 (NUMBERS.md N20). It was 2016
    seasons = sorted(int(f[:4]) for f in os.listdir(os.path.join(ROOT, "data/stats")) if f[:4].isdigit() and f.endswith(".json") and int(f[:4]) >= 2013)
    rows = []
    for y in seasons:
        d, P, tcar, tw = season_rows(ROOT, y)
        if not d.get("final"): continue
        LW = int(d["weeks"])
        for W in range(4, LW - 1):
            left = LW - W; need = max(2, math.ceil(left / 2)); ros = {}
            for pid, pos, rs in P:
                a = [r for r in rs if r["w"] > W]
                if len(a) >= need: ros[pid] = (pos, sum(r["pp"] for r in a) / len(a))
            rank = {}
            for pos in ("RB", "WR", "TE"):
                for k, (pid, _) in enumerate(sorted([(i, v[1]) for i, v in ros.items() if v[0] == pos], key=lambda t: -t[1])): rank[pid] = k + 1
            for pid, pos, rs in P:
                g = [r for r in rs if r["w"] <= W]
                if len(g) < 3 or g[-1]["w"] not in sorted(w for w in tw[g[-1]["tm"]] if w <= W)[-2:]: continue
                rk = rank.get(pid); t = 5 if rk is None else 0 if rk <= 6 else 1 if rk <= 12 else 2 if rk <= 24 else 3 if rk <= 36 else 4
                rows.append((pos, left, forecast(pos, g, tcar), t, y))
    if "--grade" in sys.argv: grade(rows); return
    out = dict(built=datetime.now(timezone.utc).strftime("%Y-%m-%d"), seasons=f"{min(r[4] for r in rows)}-{max(r[4] for r in rows)}",
               n=len(rows), k=K, step=STEP, tiers=TIERS, bands={k: [lo, hi] for k, (lo, hi, _, _) in WEEKS.items()},
               grade=GRADE, pos=build(rows))
    path = os.path.join(ROOT, "data/finish-ranges.json")
    with open(path + ".tmp", "w") as f: json.dump(out, f, separators=(",", ":"))
    os.replace(path + ".tmp", path); print(f"wrote {path}: {len(rows)} player-weeks, seasons {out['seasons']}")
def pav(v):
    """non-decreasing least-squares fit (pool adjacent violators), equal weights"""
    blocks = []
    for x in v:
        blocks.append([x, 1])
        while len(blocks) > 1 and blocks[-2][0] > blocks[-1][0]:
            (a, na), (b, nb) = blocks[-2], blocks[-1]; blocks[-2:] = [[(a * na + b * nb) / (na + nb), na + nb]]
    return [m for m, n in blocks for _ in range(n)]
def build(rows):   # rows with the weeks left: a table for each entry of WEEKS
    return {pos: {k: table([(f, t) for p, left, f, t, _ in rows if p == pos and a <= left <= b]) for k, (_, _, a, b) in WEEKS.items()} for pos in ("RB", "WR", "TE")}
def tables(rows):  # rows with a band's name in place of the weeks left (the labs)
    return {pos: {b: table([(f, t) for p, bb, f, t, _ in rows if p == pos and bb == b]) for b in ("10+", "6-9", "2-5")} for pos in ("RB", "WR", "TE")}
def table(R):
    """one table: R = (forecast, tier) of its comps"""
    import bisect
    R = sorted(R); fs = [f for f, _ in R]
    lo, hi = math.floor(fs[0] / STEP) * STEP, math.ceil(fs[-1] / STEP) * STEP; raw = []; x = lo
    while x <= hi + 1e-9:
        j = bisect.bisect_left(fs, x); a = max(0, min(j - K // 2, len(R) - K)); c = [0] * 6
        for _, t in R[a:a + K]: c[t] += 1
        raw.append([v / K for v in c]); x = round(x + STEP, 4)
    cum = [pav([sum(r[:k + 1]) for r in raw]) for k in range(4)]          # top 6 / 12 / 24 / 36, each non-decreasing
    tab = []
    for i, r in enumerate(raw):
        played = 1 - r[5]; c = [min(cum[k][i], played) for k in range(4)]
        for k in range(1, 4): c[k] = max(c[k], c[k - 1])                  # nested: top 6 <= top 12 <= ...
        sh = [c[0], c[1] - c[0], c[2] - c[1], c[3] - c[2], played - c[3], r[5]]
        sh = [100 * max(0.0, v) for v in sh]; tot = sum(sh) or 1; sh = [100 * v / tot for v in sh]
        fl = [int(v) for v in sh]; rem = 100 - sum(fl)
        for k in sorted(range(6), key=lambda k: -(sh[k] - fl[k]))[:rem]: fl[k] += 1     # whole percents that add to 100
        tab.append(fl)
    return dict(lo=lo, n=len(R), p=tab)
GRADE = dict(skill=[10.0, 10.3], every_season=True, top12_worst=[5, 4], top24_worst=[5, 3], note="--grade, Dec 8 2026: held out on earlier seasons only / other seasons; P(top 24) 90%+ from earlier seasons only said 92, got 82 (147 player-weeks)")
def grade(rows):
    yrs = sorted({r[4] for r in rows})
    for mode in ("fwd", "loso"):
        tot = dict(b=0.0, b0=0.0, n=0); cal = {k: [] for k in ("top12", "top24", "missed")}; per = []
        for s in yrs:
            tr = [r for r in rows if (r[4] < s if mode == "fwd" else r[4] != s)]; te = [r for r in rows if r[4] == s]
            if len(tr) < 3000: continue
            te = [r for r in te if key(r[1])]; T = dict(pos=build(tr), step=STEP); base = {}
            for pos in ("RB", "WR", "TE"):
                for b, (_, _, x, y) in WEEKS.items():
                    sub = [r for r in tr if r[0] == pos and x <= r[1] <= y]; base[(pos, b)] = [sum(1 for r in sub if r[3] == t) / len(sub) for t in range(6)]
            bs = b0s = 0.0
            for pos, left, f, t, _ in te:
                b = key(left); tb = T["pos"][pos][b]; i = max(0, min(int(round((f - tb["lo"]) / STEP)), len(tb["p"]) - 1)); p = [v / 100 for v in tb["p"][i]]
                o = [1.0 if k == t else 0.0 for k in range(6)]
                bs += sum((p[k] - o[k]) ** 2 for k in range(6)); b0s += sum((base[(pos, b)][k] - o[k]) ** 2 for k in range(6))
                cal["top12"].append((p[0] + p[1], t <= 1)); cal["top24"].append((p[0] + p[1] + p[2], t <= 2)); cal["missed"].append((p[5], t == 5))
            tot["b"] += bs; tot["b0"] += b0s; tot["n"] += len(te); per.append((s, 1 - bs / b0s))
        print(f"{mode}: Brier skill vs base rates {100 * (1 - tot['b'] / tot['b0']):.1f}% over {tot['n']} player-weeks; by season " + " ".join(f"{s}:{100 * k:.1f}" for s, k in per))
        for k, v in cal.items():
            line = []
            for lo in range(0, 100, 10):
                g = [(p, o) for p, o in v if lo <= 100 * p < lo + 10]
                if len(g) >= 50: line.append(f"{lo}s said {100 * sum(p for p, _ in g) / len(g):.0f} got {100 * sum(o for _, o in g) / len(g):.0f} (n {len(g)})")
            print(f"   {k}: " + " | ".join(line))
def lookup(R, pos, left, f):
    """Tier shares (whole percents) for a forecast f with `left` weeks to go, or None."""
    b = next((k for k, (lo, hi) in R["bands"].items() if lo <= left <= hi), None) if R else None
    if b is None or pos not in R["pos"]: return None
    t = R["pos"][pos][b]; i = int(round((f - t["lo"]) / R["step"])); i = max(0, min(i, len(t["p"]) - 1)); return t["p"][i]
if __name__ == "__main__": main()
