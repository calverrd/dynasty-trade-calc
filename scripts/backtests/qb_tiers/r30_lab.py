#!/usr/bin/env python3
"""R30, QB tiers: T4 (TE's 50 / 25 / 10) against T5 (70 / 40 / 20 / 10). The plan is PLAN_R30.md beside this file,
committed in 54bd55d before this script was written or run. Read-only.

Population: the Prospects page's tier-table rows (prospects.html pmLoad m.hist: held out, tiered, 3+ finished seasons,
or for QBs the Years 1-3 flag set). QB: 150 QBs, classes 2011-2023, odds ph / p2 (held out), targets up / safe (a 20+ / 16+
season in Years 1-3). WR / RB / TE: context, on their own tiers and a season at the headline mark at any point (sc6).
Usage: python3 scripts/backtests/qb_tiers/r30_lab.py   (from the repo root; output: r30_lab_out.txt beside it)
"""
import json, math, os, random, subprocess

ROOT = os.getcwd()
rev = subprocess.run(["git", "log", "-1", "--format=%h %cs"], capture_output=True, text=True).stdout.strip()


def load(pos):
    d = json.load(open(os.path.join(ROOT, "data", f"predraft-{pos.lower()}.json")))
    F = d["fields"]; rows = [dict(zip(F, a)) for a in d["rows"]]
    lc = d["lcs"]
    hist = [r for r in rows if r["st"] == "oof" and r["tier"] and (r["yr"] <= lc - 2 or (pos == "QB" and r["up"] is not None))]
    return d, rows, hist


T5 = [("Blue Chip", 70), ("Cornerstone", 40), ("Contributor", 20), ("Upside", 10), ("Longshot", 0)]
T4 = [("Blue Chip", 50), ("Cornerstone", 25), ("Upside", 10), ("Longshot", 0)]
tier_of = lambda v, cuts: next(n for n, c in cuts if v >= c)

dq, rows_q, H = load("QB")
yrs = sorted({r["yr"] for r in H}); cls = {c: [r for r in H if r["yr"] == c] for c in yrs}
print(f"SNAPSHOT data/predraft-*.json at {rev} ({dq.get('version')})")
print(f"POPULATION QB: {len(H)} QBs, classes {yrs[0]}-{yrs[-1]} ({len(yrs)} classes); 20+ hits {sum(r['up'] for r in H)}, 16+ hits {sum(r['safe'] for r in H)}")
mism = [r["n"] for r in H if tier_of(r["ph"], T5) != r["tier"]]
print(f"CHECK the file's QB tiers = T5 on ph for every QB: {not mism} ({len(mism)} differ{': ' + ', '.join(mism[:5]) if mism else ''})")
assert not mism
for r in H: r["T5"], r["T4"] = r["tier"], tier_of(r["ph"], T4)

rng = random.Random(7); BOOT = [[rng.choice(yrs) for _ in yrs] for _ in range(5000)]
rate = lambda s, k: sum(r[k] for r in s) / len(s) if s else None


def separation(cuts, key, tk, pool_by_class, B=BOOT):
    names = [n for n, _ in cuts]; wins = [0] * (len(names) - 1)
    for b in B:
        s = [r for c in b for r in pool_by_class[c]]
        R = [rate([r for r in s if r[tk] == n], key) for n in names]
        for i in range(len(names) - 1):
            if R[i] is not None and R[i + 1] is not None and R[i] > R[i + 1]: wins[i] += 1
    return [w / len(B) for w in wins]


def table(cuts, tk, key, okey, pool, pool_by_class, label):
    names = [n for n, _ in cuts]
    print(f"\n{label}")
    print(f"   {'tier':<12}{'n':>4} {'odds':>6} {'actual':>7}  actual - odds (90% class range)")
    for n in names:
        s = [r for r in pool if r[tk] == n]
        if not s: print(f"   {n:<12}{0:>4}"); continue
        mo, ac = sum(r[okey] for r in s) / len(s) / 100, rate(s, key)
        D = []
        for b in BOOT:
            z = [r for c in b for r in pool_by_class[c] if r[tk] == n]
            if z: D.append(rate(z, key) - sum(r[okey] for r in z) / len(z) / 100)
        D.sort(); lo, hi = D[int(0.05 * len(D))], D[int(0.95 * len(D)) - 1]
        print(f"   {n:<12}{len(s):>4} {100 * mo:5.1f}% {100 * ac:6.1f}%  {100 * (ac - mo):+5.1f} ({100 * lo:+.1f} to {100 * hi:+.1f}){'  under 15' if len(s) < 15 else ''}")
    sep = separation(cuts, key, tk, pool_by_class)
    print("   separation (share of 5,000 class resamples the higher tier's rate is above the next):",
          " | ".join(f"{names[i]} > {names[i + 1]} {100 * v:.1f}%" for i, v in enumerate(sep)))
    return sep


# ---------------------------------------------------------------- 1-3, QB
res = {}
for nm, cuts, tk in [("T5", T5, "T5"), ("T4", T4, "T4")]:
    for key, okey, lab in [("up", "ph", "20+ in Years 1-3"), ("safe", "p2", "16+ in Years 1-3")]:
        res[(nm, key)] = table(cuts, tk, key, okey, H, cls, f"QB {nm} ({' / '.join(str(c) for _, c in cuts[:-1])}), {lab}")

# ---------------------------------------------------------------- 4, resolution (leave one class out)
def loco(tk, key):
    out = []
    for c in yrs:
        oth = [r for r in H if r["yr"] != c]; base = rate(oth, key)
        tr = {}
        for r in oth: tr.setdefault(r[tk], []).append(r[key])
        for r in cls[c]:
            v = tr.get(r[tk]); f = sum(v) / len(v) if v else base
            out.append((c, r[key], f, base))
    return out
def scores(L, which):
    cl = lambda p: min(max(p, 1e-3), 1 - 1e-3)
    br = sum((x[which] - x[1]) ** 2 for x in L) / len(L)
    ll = -sum(x[1] * math.log(cl(x[which])) + (1 - x[1]) * math.log(1 - cl(x[which])) for x in L) / len(L)
    return br, ll
print("\n4. RESOLUTION: each QB's forecast = his tier's hit rate in the other 12 classes (leave one class out)")
for key, okey, lab in [("up", "ph", "20+ in Years 1-3"), ("safe", "p2", "16+ in Years 1-3")]:
    L5, L4 = loco("T5", key), loco("T4", key)
    odds = [(r["yr"], r[key], r[okey] / 100, None) for c in yrs for r in cls[c]]
    b5, l5 = scores(L5, 2); b4, l4 = scores(L4, 2); bb, lb = scores(L5, 3); bo, lo_ = scores(odds, 2)
    sk = lambda b: (bb - b) / (bb - bo) if bb > bo else float("nan")
    # class resample of T4 - T5 (per-player Brier, fixed leave-one-class-out forecasts)
    per = {c: [((x4[2] - x4[1]) ** 2 - (x5[2] - x5[1]) ** 2) for x4, x5 in zip(L4, L5) if x4[0] == c] for c in yrs}
    D = sorted(sum(sum(per[c]) for c in b) / sum(len(per[c]) for c in b) for b in BOOT)
    print(f"   {lab}: Brier base {bb:.4f} | T5 {b5:.4f} | T4 {b4:.4f} | raw odds {bo:.4f}; log loss base {lb:.4f} | T5 {l5:.4f} | T4 {l4:.4f} | odds {lo_:.4f}")
    print(f"      share of the odds' skill kept: T5 {100 * sk(b5):.0f}%, T4 {100 * sk(b4):.0f}%; T4 - T5 Brier {b4 - b5:+.4f} (full sample),"
          f" class-resample 90% range {D[250]:+.4f} to {D[4749]:+.4f}")
    res[("brier", key)] = (b4 - b5, D[250], D[4749])

# ---------------------------------------------------------------- context: WR / RB / TE on their own tiers
print("\nCONTEXT: the other positions' tiers on their headline outcome (a season at the mark at any point, sc6)")
for pos in ["WR", "RB", "TE"]:
    d, _, Hp = load(pos); M, hd = d.get("marks") or [10, 12, 14, 16, 18, 20], d.get("head") or 14; ok = "p14" if pos == "WR" else "ph"   # the page's defaults (prospects.html pmLoad)
    for r in Hp: r["hit_any"] = 1 if (r["sc6"] or [0] * 6)[M.index(hd)] >= 1 else 0
    cl_p = {c: [r for r in Hp if r["yr"] == c] for c in sorted({r["yr"] for r in Hp})}
    cuts = [(t["name"], t["min"]) for t in d["tiers"]]
    table(cuts, "tier", "hit_any", ok, Hp, cl_p, f"{pos} ({len(Hp)} players, classes {min(cl_p)}-{max(cl_p)}), {hd}+ at any point")

# ---------------------------------------------------------------- 5, impact
print("\n5. IMPACT (described, not scored)")
S = dq["current"]["season"] if isinstance(dq.get("current"), dict) else max(r["yr"] for r in rows_q)
cur = [r for r in rows_q if r["yr"] == S and r.get("ph") is not None]
moves = [(r["n"], r["tier"], tier_of(r["ph"], T4), r["ph"]) for r in cur]
print(f"   the {S} QBs with odds ({len(cur)}):")
for n, a, b, p in sorted(moves, key=lambda x: -x[3]): print(f"      {n:<24} {p:5.1f}%  {a:<11} -> {b}")
gate5 = lambda r: r["T5"] in ("Blue Chip", "Cornerstone"); gate4 = lambda r: r["T4"] in ("Blue Chip", "Cornerstone")
print(f"   BUY gate (a Blue Chip / Cornerstone tier before 2 NFL games): {S} QBs in it, T5 {sum(1 for x in moves if x[1] in ('Blue Chip', 'Cornerstone'))}, T4 {sum(1 for x in moves if x[2] in ('Blue Chip', 'Cornerstone'))}")
for nm, g in [("T5", gate5), ("T4", gate4)]:
    i = [r for r in H if g(r)]; o = [r for r in H if not g(r)]
    print(f"   2011-2023, {nm}: in the gate {len(i)} QBs, 20+ {100 * rate(i, 'up'):.0f}% / 16+ {100 * rate(i, 'safe'):.0f}%; out {len(o)}, 20+ {100 * rate(o, 'up'):.0f}% / 16+ {100 * rate(o, 'safe'):.0f}%")
band = [r for r in H if 25 <= r["ph"] < 40]
print(f"   the band T4 adds (odds 25-40%): {len(band)} QBs, 20+ {sum(r['up'] for r in band)} ({100 * rate(band, 'up'):.0f}%), 16+ {sum(r['safe'] for r in band)} ({100 * rate(band, 'safe'):.0f}%),"
      f" mean odds {sum(r['ph'] for r in band) / len(band):.1f}%: {', '.join(f'{r['n']} {r['yr']}' for r in sorted(band, key=lambda r: -r['ph']))}")

# ---------------------------------------------------------------- the plan's reading
s4, s5 = res[("T4", "up")], res[("T5", "up")]; bd = res[("brier", "up")]
n4 = [sum(1 for r in H if r["T4"] == n) for n, _ in T4]
c1 = all(v >= 0.90 for v in s4); c2 = s5[0] < 0.90; c3 = all(n >= 15 for n in n4); c4 = bd[1] <= 0   # T4 not worse beyond its range
print(f"\nREADING (PLAN_R30.md): every T4 neighbour pair separates 90%+ on 20+: {c1} ({', '.join(f'{100 * v:.0f}%' for v in s4)}); "
      f"T5's top pair doesn't: {c2} ({100 * s5[0]:.0f}%); every T4 tier 15+ QBs: {c3} ({n4}); T4's Brier not worse beyond its range: {c4} "
      f"(T4 - T5 {bd[0]:+.4f}, {bd[1]:+.4f} to {bd[2]:+.4f})")
print(f"-> {'T4 is the January starting point' if c1 and c2 and c3 and c4 else 'not all conditions met: reported as found'}")
