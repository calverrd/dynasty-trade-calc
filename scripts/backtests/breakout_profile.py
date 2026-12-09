#!/usr/bin/env python3
"""Breakout profile backtest (the Usage Chart's "Breakout profile" filter and Scout's chip; Dec 9 audit R11-01: the
numbers quoted on the page had no script in the repo).

The profile, as the page applies it (index.html boProfile): a WR drafted in round 1-2 (data/player-context.json), in his
NFL seasons 1-3 (season - draft year + 1), who over a window of weeks averaged 60%+ of snaps and an 18%+ target share
(games he played, at least MIN_G of them) while scoring under 12 PPR points a game over his season to date (standard
PPR, games played). Outcome: 12+ PPR PPG next season in 8+ games (fewer than 8 games counts as a miss); 14+ as well.
Seasons 2018-2024 (the 2025 cohort's next season isn't finished). Also: round 3+ WRs with the same usage, and every
year 1-3 WR with 60%+ snaps.
Usage: python3 scripts/backtests/breakout_profile.py [repo root]
"""
import json, os, re, sys, unicodedata

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
MIN_G = 2


def norm(s):
    s = unicodedata.normalize("NFKD", str(s or "")).encode("ascii", "ignore").decode().lower()
    s = re.sub(r"['’.]", "", s); s = re.sub(r"\b(jr|sr|ii|iii|iv|v)\b", "", s)
    return re.sub(r"\s+", " ", re.sub(r"[^a-z ]", " ", s)).strip()


ctx = json.load(open(os.path.join(ROOT, "data", "player-context.json")))
F = ctx["fields"]; DR = {}
for row in ctx["rows"]["WR"]:
    r = dict(zip(F, row)); DR.setdefault(norm(r["n"]), []).append((r["yr"], r["rd"]))


def draft(name, season):   # the latest draft class at or before this season with that name
    c = [x for x in DR.get(norm(name), []) if x[0] <= season]
    return max(c) if c else None


ppr = lambda r: (0.04 * r["py"] + 4 * r["ptd"] - 2 * r["int"] + 0.1 * (r["ry"] + r["cy"]) + 6 * (r["rtd"] + r["ctd"] + r["sttd"])
                 + r["rec"] + 2 * (r["p2"] + r["r2"] + r["c2"]) - 2 * r["fl"])
SEAS = {}
for y in range(2018, 2026):
    d = json.load(open(os.path.join(ROOT, "data", "stats", f"{y}.json"))); C = d["cols"]; S = {}
    for pid, p in d["players"].items():
        if p["pos"] != "WR":
            continue
        rows = [dict(zip(C, [x if x is not None else 0 for x in row])) for row in p["rows"]]
        S[pid] = (p["n"], [r for r in rows if (r.get("snp") or 0) > 0])
    SEAS[y] = S


def nxt(pid, y):   # next season: PPR PPG if 8+ games, else None (a miss)
    n = SEAS.get(y + 1, {}).get(pid)
    if not n or len(n[1]) < 8:
        return None
    return sum(ppr(r) for r in n[1]) / len(n[1])


def cohort(lo, hi, rds, usage=True, minG=MIN_G, undrafted=False):
    hit = hit14 = n = 0
    for y in range(2018, 2025):
        for pid, (name, rows) in SEAS[y].items():
            dr = draft(name, y)
            if not dr or not (0 <= y - dr[0] <= 2) or (dr[1] not in rds and not (undrafted and dr[1] is None)):
                continue
            win = [r for r in rows if lo <= r["w"] <= hi]; std = [r for r in rows if r["w"] <= hi]
            if len(win) < minG or not std:
                continue
            snp = sum(r["snpp"] for r in win) / len(win); tsh = 100 * sum(r["tsh"] for r in win) / len(win)
            sppg = sum(ppr(r) for r in std) / len(std)
            if snp < 60 or sppg >= 12 or (usage and tsh < 18):
                continue
            n += 1; v = nxt(pid, y)
            hit += v is not None and v >= 12; hit14 += v is not None and v >= 14
    return n, hit, hit14


for lab, lo, hi, mg in (("Weeks 9-12", 9, 12, MIN_G), ("Season to date, Week 4", 1, 4, 4), ("Season to date, Week 8", 1, 8, 4),
                        ("Season to date, Week 12", 1, 12, 4), ("Season to date, Week 17", 1, 17, 4)):
    n, h, h14 = cohort(lo, hi, {1, 2}, minG=mg)
    print(f"Round 1-2, years 1-3, {lab}: {h} of {n} reached 12+ next season ({100 * h / max(n, 1):.0f}%); 14+: {h14} ({100 * h14 / max(n, 1):.0f}%)")
for lab, lo, hi, mg in (("Weeks 9-12", 9, 12, MIN_G), ("Season to date, Week 17", 1, 17, 4)):
    n, h, _ = cohort(lo, hi, {3, 4, 5, 6, 7}, minG=mg)
    print(f"Round 3+, same usage, {lab}: {h} of {n} ({100 * h / max(n, 1):.0f}%)")
    n, h, _ = cohort(lo, hi, {1, 2, 3, 4, 5, 6, 7}, usage=False, minG=mg, undrafted=True)
    print(f"Every year 1-3 WR (any round or undrafted) with 60%+ snaps and under 12 PPG, any target share, {lab}: {h} of {n} ({100 * h / max(n, 1):.0f}%)")
