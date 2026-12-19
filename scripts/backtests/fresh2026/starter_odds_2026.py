#!/usr/bin/env python3
"""A. Starter odds on unseen 2026 (PLAN.md in this folder): the column's live ODDS (write_column.py, fit by bt_odds.py on
2016-2025 movers) applied to 2026 movers, as-of Weeks 5-9, said vs did. Rows built exactly as bt_odds.py builds them.
usage: python3 -I starter_odds_2026.py REPO OUT_FILE"""
import collections, math, os, sys
import numpy as np

REPO, OUT = sys.argv[1:3]
sys.path.insert(0, os.path.join(REPO, "scripts", "report"))
import build_report as br  # noqa: E402
from write_column import ODDS  # noqa: E402
H = 5; K = {"RB": 24, "WR": 24, "TE": 12}; ROLE = {"TE"}; NB = 3000
rng = np.random.default_rng(43)
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))


def cut(vals, k): vals = sorted(vals, reverse=True); return vals[k - 1] if len(vals) >= k else None


def rows_for(season, weeks):   # bt_odds.py's loop body, unchanged
    rows = []
    d, P = br.load_stats(REPO, season); SK = [p for p in P.values() if p["pos"] in K]; tcar = br.team_carries(P)
    by = collections.defaultdict(list)
    for p in SK: by[(p["n"], p["pos"])].append(p)
    for W in weeks:
        mg = max(3, math.ceil(W / 2)); now, fut = {}, {}
        for pos, k in K.items():
            a, b = [], []
            for p in SK:
                if p["pos"] != pos: continue
                g = [r for r in p["rows"] if r["w"] <= W]; f = [r for r in p["rows"] if W < r["w"] <= W + H]
                if len(g) >= mg: a.append(sum(r["fp"] for r in g) / len(g))
                if len(f) >= 2: b.append(sum(r["fp"] for r in f) / len(f))
            now[pos], fut[pos] = cut(a, k), cut(b, k)
        for m in br.movers(SK, W, tcar):
            if abs(m["d"]) < 8 or now[m["pos"]] is None or fut[m["pos"]] is None: continue
            cand = [p for p in by[(m["n"], m["pos"])] if any(r["w"] <= W and r["tm"] == m["tm"] for r in p["rows"])]
            if len(cand) != 1: continue
            p = cand[0]; f = [r for r in p["rows"] if W < r["w"] <= W + H]
            if len(f) < 2: continue
            g = [r for r in p["rows"] if r["w"] <= W]
            rows.append(dict(s=season, W=W, n=m["n"], pos=m["pos"], x1=m["exp"] - now[m["pos"]], x2=sum(r["fp"] for r in g) / len(g) - now[m["pos"]],
                             x6=(m["now"] - 50) / 10, y=int(sum(r["fp"] for r in f) / len(f) >= fut[m["pos"]])))
    return rows


def said(r):
    M = ODDS[r["pos"]]; x = [r["x1"], r["x2"]] + ([r["x6"]] if r["pos"] in ROLE else [])
    return 1 / (1 + math.exp(-(M["b0"] + sum(w * v for w, v in zip(M["w"], x)))))


say("# A. Starter odds on unseen 2026 (shadow; PLAN.md filed first)")
# parity: the same loop on 2016-2025, as-of Weeks 5-13, gives the shipped fit's row counts
par = [r for y in range(2016, 2026) for r in rows_for(y, range(5, 14))]
cnt = {p: sum(r["pos"] == p for r in par) for p in K}
say("check (parity): rows on 2016-2025 as bt_odds.py builds them: " + ", ".join(f"{p} {cnt[p]} (shipped fit n {ODDS[p]['n']})" for p in K)
    + (" -> match" if all(cnt[p] == ODDS[p]["n"] for p in K) else " -> DIFFERENT (stats files changed since the fit? see below)"))
R = rows_for(2026, range(5, 10))
say(f"window: season 2026, as-of Weeks 5-9 (each with Weeks W+1..W+5 played; data through Week 14); rows {len(R)}: " +
    ", ".join(f"{p} {sum(r['pos'] == p for r in R)}" for p in K))
for r in R: r["p"] = said(r)
Ws = sorted({r["W"] for r in R})
def gap_boot(S):
    by = {w: [r for r in S if r["W"] == w] for w in Ws}; ix = rng.integers(0, len(Ws), (NB, len(Ws))); out = []
    for row in ix:
        rr = [r for i in row for r in by[Ws[i]]]
        out.append(100 * (np.mean([r["p"] for r in rr]) - np.mean([r["y"] for r in rr])) if rr else np.nan)
    return np.nanpercentile(out, [5, 95])
for grp, S in [(p, [r for r in R if r["pos"] == p]) for p in K] + [("pooled", R)]:
    if not S: say(f"{grp}: no rows"); continue
    p_, y_ = np.array([r["p"] for r in S]), np.array([r["y"] for r in S])
    b, b0 = np.mean((p_ - y_) ** 2), np.mean((y_.mean() - y_) ** 2)
    lo, hi = gap_boot(S)
    say(f"{grp}: n {len(S)}, said {100 * p_.mean():.1f}% did {100 * y_.mean():.1f}% (gap {100 * (p_.mean() - y_.mean()):+.1f}, 90% range {lo:+.1f} to {hi:+.1f}); "
        f"Brier {b:.4f} vs base rate {b0:.4f} (skill {100 * (1 - b / b0):.1f}%)")
    bins = [(0, .25), (.25, .5), (.5, .75), (.75, 1.01)]
    say("   by band: " + "  ".join(f"{lo_:.0%}-{min(hi_, 1):.0%} said {100 * p_[(p_ >= lo_) & (p_ < hi_)].mean():.0f}% did {100 * y_[(p_ >= lo_) & (p_ < hi_)].mean():.0f}% (n {((p_ >= lo_) & (p_ < hi_)).sum()})"
                             for lo_, hi_ in bins if ((p_ >= lo_) & (p_ < hi_)).sum() >= 15))
P_ = np.array([r["p"] for r in R]); Y_ = np.array([r["y"] for r in R]); lo, hi = gap_boot(R)
ok = abs(100 * (P_.mean() - Y_.mean())) <= 5 and lo <= 0 <= hi
say(f"\nrule (PLAN): pooled within 5 points and the range contains 0 -> {'the odds hold on 2026' if ok else 'MISS: to the owner (refit with 2026 in January)'}")
say("\n## Where I'd look hardest for my own error")
say("- As-of weeks are few (5) and rows within a week share players, so the week bootstrap is coarse.")
say("- 2026 movers are scored with today's stats file; a stat correction since a week was written would differ from what the page showed.")
say("- The odds the page printed may differ slightly from this recomputation if the page's role score or cut line used a different snapshot.")
open(OUT, "w").write("\n".join(lines) + "\n")
