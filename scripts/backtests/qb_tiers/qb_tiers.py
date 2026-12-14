#!/usr/bin/env python3
"""QB prospect tiers: what each tier's players went on to do (NUMBERS.md R30 / N53, NOTES J21; filed Dec 14 2026).

Question (owner, Dec 14): Blue Chip and Cornerstone look the same on the Prospects page's QB tier track records. Are
the tier lines placed well, and does the model separate the QBs it rates highest?

Population: the Prospects page's tier track-record rows, prospects.html pmLoad `m.hist` (L175): held-out rows
(st == 'oof') with a tier, in a class with 3+ finished seasons (yr <= lcs - 2) or with the QB Years 1-3 flag set.
A copy of that one-line filter (Python can't import the page's JS). Checked against the page itself on 80a5551
(Dec 14, a Playwright read of PM.QB.hist): 150 QBs; Blue Chip 10 (7 hit 20+, 10 hit 16+), Cornerstone 17 (12, 13),
Contributor 17 (4, 6), Upside 26 (3, 4), Longshot 80 (4, 5). The script stops if a tier's count drifts from the page's
without this note being updated.
Odds: ph = held-out headline odds (a 20+ PPG season in Years 1-3), p2 = held-out second odds (16+). Each class is
scored by a fit that never saw it (qb_model.py), so these are the honest track-record numbers, noisier than the live fit.
Targets: up / safe = a 20+ / 16+ season (8+ games, 6-point pass TDs) in Years 1-3; career = sc6 (any season, 8+ games);
best-2 = b2s (best two seasons in Years 1-3, averaged).
Window: every class the file scores and that has finished, 2011-2023 (13 classes; the 2024-26 classes have no Years 1-3
result yet). The file's first class is 2011 (data limit: the prospect inputs start there).

Where I'd look hardest for my own error:
- 27 QBs at 40%+ odds. One or two careers move every top-tier rate; the 95% ranges are printed beside each.
- The cut variants are graded on the same 27 players that suggested them: a variant that looks better here is a
  hypothesis for January, not a result. Any new line must be chosen by a rule written before the run (NOTES J21).
- Missing rushing share is filled with the training fold's median (qb_model.py L257). Two of the 27 have none (Carson
  Wentz, Trey Lance, both FCS); both land in Cornerstone.
- The 2023 class's Year 3 is 2025, the last finished season: its flags are final, but only just.

Usage: python3 scripts/backtests/qb_tiers/qb_tiers.py [repo root]   (output: qb_tiers_out.txt beside it)
"""
import json, os, random, subprocess, sys
from math import comb, sqrt

ROOT = sys.argv[1] if len(sys.argv) > 1 else "."
d = json.load(open(os.path.join(ROOT, "data", "predraft-qb.json")))
F = d["fields"]; rows = [dict(zip(F, a)) for a in d["rows"]]
lc, M, B = d["lcs"], d["marks"], d["b2m"]
hist = [r for r in rows if r["st"] == "oof" and r["tier"] and (r["yr"] <= lc - 2 or r["up"] is not None)]
PAGE = {"Blue Chip": 10, "Cornerstone": 17, "Contributor": 17, "Upside": 26, "Longshot": 80}   # read from the page, 80a5551
got = {t["name"]: sum(1 for r in hist if r["tier"] == t["name"]) for t in d["tiers"]}
if got != PAGE:
    sys.exit(f"tier counts {got} differ from the page's on 80a5551 {PAGE}: re-read PM.QB.hist and update the docstring")

rev = subprocess.run(["git", "-C", ROOT, "log", "-1", "--format=%h %cs"], capture_output=True, text=True).stdout.strip()
yrs = sorted({r["yr"] for r in hist})
print(f"SNAPSHOT data/predraft-qb.json at {rev or '?'} ({d.get('version')}), last finished season {lc}")
print(f"POPULATION prospects.html m.hist: {len(hist)} QBs, classes {yrs[0]}-{yrs[-1]} ({len(yrs)} classes)")
print("ODDS ph (20+ in Years 1-3) and p2 (16+), held out by class.  TARGETS up / safe = 20+ / 16+ in Years 1-3; career = sc6;"
      f" best-2 = b2s (classes through {d['last_b2s']})\n")


def wilson(k, n, z=1.96):
    p = k / n; c = (p + z * z / (2 * n)) / (1 + z * z / n); h = z * sqrt(p * (1 - p) / n + z * z / (4 * n * n)) / (1 + z * z / n)
    return 100 * (c - h), 100 * (c + h)


def fisher(a, n1, b, n2):   # two-sided exact test on a 2x2 table
    K, N = a + b, n1 + n2
    p = lambda x: comb(n1, x) * comb(n2, K - x) / comb(N, K)
    p0 = p(a); return sum(p(x) for x in range(max(0, K - n2), min(n1, K) + 1) if p(x) <= p0 + 1e-12)


def auc(s, f):
    pos = [r["ph"] for r in s if r[f] == 1]; neg = [r["ph"] for r in s if r[f] == 0]
    return sum((p > q) + 0.5 * (p == q) for p in pos for q in neg) / (len(pos) * len(neg)), len(pos), len(neg)


pc = lambda s, k: f"{sum(r[k] for r in s)}/{len(s)} {100 * sum(r[k] for r in s) / len(s):3.0f}%" if s else "-"
print("1. TIER TRACK RECORDS (the page's matrix, plus the mean odds each tier was given)")
print(f"{'tier':<12}{'n':>3} {'odds':>6} | career " + " ".join(f"{m:>4}" for m in M) + " | Years 1-3 20+ / 16+ | best-2 " + " ".join(f"{m:>4}" for m in B))
for t in d["tiers"]:
    s = [r for r in hist if r["tier"] == t["name"]]; n = len(s); b2 = [r["b2s"] for r in s if r["b2s"] is not None]
    print(f"{t['name']:<12}{n:>3} {sum(r['ph'] for r in s) / n:5.1f}% | career " + " ".join(f"{100 * sum(1 for r in s if (r['sc6'] or [0] * 6)[k] >= 1) / n:4.0f}" for k in range(len(M)))
          + f" | {100 * sum(r['up'] for r in s) / n:9.0f}% / {100 * sum(r['safe'] for r in s) / n:3.0f}%  | best-2 " + " ".join(f"{100 * sum(1 for x in b2 if x >= m - 1e-9) / len(b2):4.0f}" for m in B))

bc = [r for r in hist if r["tier"] == "Blue Chip"]; cs = [r for r in hist if r["tier"] == "Cornerstone"]
print("\n2. BLUE CHIP AGAINST CORNERSTONE")
for f, o, lab in [("up", "ph", "20+ in Years 1-3"), ("safe", "p2", "16+ in Years 1-3")]:
    a, b = sum(r[f] for r in bc), sum(r[f] for r in cs); wa, wb = wilson(a, len(bc)), wilson(b, len(cs))
    print(f"   {lab}: Blue Chip {a}/{len(bc)} (95% {wa[0]:.0f}-{wa[1]:.0f}%), Cornerstone {b}/{len(cs)} ({wb[0]:.0f}-{wb[1]:.0f}%);"
          f" full-sample point difference {100 * (a / len(bc) - b / len(cs)):+.1f} pts; Fisher exact p = {fisher(a, len(bc), b, len(cs)):.3f};"
          f" hits the odds expected: {sum(r[o] for r in bc) / 100:.1f} and {sum(r[o] for r in cs) / 100:.1f}")
random.seed(7); D = []
for _ in range(5000):
    x = [random.choice(bc) for _ in bc]; y = [random.choice(cs) for _ in cs]
    D.append(100 * (sum(r["up"] for r in x) / len(x) - sum(r["up"] for r in y) / len(y)))
D.sort()
print(f"   bootstrap (5,000 player resamples within each tier, seed 7), 20+ difference: bootstrap mean {sum(D) / len(D):+.1f} pts,"
      f" 95% {D[125]:+.0f} to {D[4874]:+.0f}; Blue Chip ahead in {100 * sum(v > 0 for v in D) / len(D):.0f}% of resamples")

top = [r for r in hist if r["ph"] >= 40]
print(f"\n3. RANKING INSIDE THE TOP GROUP (odds 40%+, n = {len(top)}) against the whole population (diagnostic only;"
      " the pinned scorecard is NOTES section 6)")
for f, lab in [("up", "20+"), ("safe", "16+")]:
    a1, p1, n1 = auc(top, f); a2, p2_, n2 = auc(hist, f)
    print(f"   AUC of ph for {lab} in Years 1-3: top group {a1:.3f} ({p1} hits, {n1} misses); all {len(hist)}: {a2:.3f} ({p2_}, {n2})")
med = lambda v: sorted(v)[len(v) // 2] if v else None
for f, lab in [(1, "hit 20+"), (0, "missed 20+")]:
    s = [r for r in top if r["up"] == f]; cs_ = [r["cs"] for r in s if r["cs"] is not None]
    print(f"   {lab:<10} n={len(s):>2}: median pick {med([r['pk'] for r in s])}, median rushing share {med(cs_):.1f}% ({len(s) - len(cs_)} missing)")

print("\n4. CUT VARIANTS for the Blue Chip line, inside the top group (graded on the same 27: hypotheses, not results)")
for c in [55, 60, 65, 70, 75, 80]:
    hi = [r for r in top if r["ph"] >= c]; lo = [r for r in top if r["ph"] < c]
    mv = sum(1 for r in top if (r["ph"] >= c) != (r["ph"] >= 70))
    if c != 70 and mv == 0:
        sys.exit(f"cut {c} moves no player against 70: a degenerate variant (CLAUDE.md rule 4)")
    print(f"   {c}%: above {pc(hi, 'up'):>11} | below {pc(lo, 'up'):>11} | 16+ above {pc(hi, 'safe'):>11} below {pc(lo, 'safe'):>11} | moved vs 70: {mv}")

print("\n5. ODDS AGAINST OUTCOMES, whole population (ph bins -> 20+ in Years 1-3)")
for lo_, hi_ in [(0, 10), (10, 20), (20, 40), (40, 55), (55, 70), (70, 80), (80, 101)]:
    s = [r for r in hist if lo_ <= r["ph"] < hi_]
    if s: print(f"   {lo_:>2}-{min(hi_, 100)}%: n={len(s):>3}  mean odds {sum(r['ph'] for r in s) / len(s):5.1f}%  actual {100 * sum(r['up'] for r in s) / len(s):5.1f}%")

print("\n6. THE TOP GROUP, PLAYER BY PLAYER (tier, odds, pick, rushing share, 20+ / 16+ in Years 1-3, career 20+ seasons, best-2)")
for r in sorted(top, key=lambda r: -r["ph"]):
    rs = f"{r['cs']:5.1f}%" if r["cs"] is not None else "  none"
    print(f"   {r['tier']:<12}{r['n']:<22}{r['yr']}  {r['ph']:5.1f}%  pick {r['pk']:>3}  rush {rs}  {r['up']} / {r['safe']}  {(r['sc6'] or [0] * 6)[2]}  {r['b2s']}")
