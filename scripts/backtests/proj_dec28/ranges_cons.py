#!/usr/bin/env python3
"""Do the weekly 20-80 ranges still hold when they sit around the consensus build's number? (PLAN.md, Amendment 3; report only, nothing is chosen.)
stack_lab/ranges_check.py's method, with two centres on the same rows: the number the page shows today (the Dec 24 form, `live`) and the number as built
(`built`: the consensus model in a season-week with any rank, today's in one with none; export_cons.as_built). Range models: the live build's (scripts/proj/ranges.py
of the branch being checked), fit on 2021 to S-1 on players with a stat line, our own out-of-sample number as the projection input, then that input swapped for the centre.
Bar, the range lab's: each tail 17-23%. Window: 2022-2025 and 2026 Weeks 1-15 (both used). 2026 Weeks 16-18 are not read.
usage: REPO=<checkout of consensus-team> RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab SL=~/proj_lab/sl PYTHONPATH=~/proj_lab/sl python3 ranges_cons.py run"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE); RUN = sys.argv[1] if len(sys.argv) > 1 else "run"; sys.argv = [sys.argv[0], "check"]
import numpy as np, pandas as pd
import cons as C   # rows(), season(): the lab's own fits, each season by a fit on earlier ones
REPO = os.environ["REPO"]; LAB = os.environ.get("LAB_DIR", os.path.expanduser("~/dec22_lab")); sys.path.insert(0, os.path.join(REPO, "scripts", "proj"))
import ranges as RG
lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
K3 = ["season", "week", "player_id"]; POS = ["QB", "RB", "WR", "TE"]; BAR = (17.0, 23.0)   # the range lab's bar for each tail (stack_lab/ranges_check.py; METHODS on main)

G, F = C.rows(); FN = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW; FE0 = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.CONS; FE1 = FN + C.CONS
assert not ((G.season == 2026) & (G.week > 15)).any(), "a 2026 row past Week 15 is in the lab's rows"
R = pd.concat([C.season(G, s, FN, FE0, FE1) for s in range(2022, 2027)]).reset_index(drop=True)
has = R.groupby(["season", "week"]).ecr.transform(lambda x: x.notna().any()).astype(bool); R["built"] = np.where(has, R.S4, R.live)   # export_cons.as_built
d = (R.built - R.ppr) ** 2 - (R.live - R.ppr) ** 2; q = R.season < 2026
say(f"# Ranges around the consensus build's number; {pd.Timestamp.now(tz='UTC'):%Y-%m-%d %H:%MZ}; {len(R)} player-games, 2022-2025 and 2026 Weeks 1-15")
say(f"check, the centres are the build's: as built against today's number, squared error {d[q].mean():+.4f} on 2022-2025 ({int(q.sum())} games), {d[~q].mean():+.4f} on 2026 Weeks 1-15 ({int((~q).sum())}) (export_cons.txt: -0.1443, -0.1765)")
assert abs(d[q].mean() + 0.1443) < 0.002 and abs(d[~q].mean() + 0.1765) < 0.002, "the centres are not the ones export_cons.py scored"

S = pd.read_pickle(LAB + "/stack.pkl"); S["player_id"] = S.player_id.astype(object)
T = pd.read_pickle(LAB + "/frame.pkl")["train"][K3 + ["td_dep"]].drop_duplicates(K3); T["player_id"] = T.player_id.astype(object)
S = S.merge(T, on=K3, how="left").sort_values(["player_id", "season", "week"]); g = S.groupby(["player_id", "season"]).td_dep; S["td_dep"] = g.bfill().fillna(g.ffill())   # ranges_check.dep()
H = S[S.has_stat.astype(bool) & S.ours.notna() & S.ppr.notna()].copy(); H["proj"] = H.ours
Rm = R[K3 + ["live", "built", "has_ours", "ecr"]].copy(); Rm["player_id"] = Rm.player_id.astype(object)
Z = S.drop(columns=[c for c in ("has_ours", "ecr") if c in S.columns]).merge(Rm, on=K3, how="inner"); Z = Z[Z.has_ours > 0]
say(f"rows: {len(R)} scored, {len(Z)} of them with a number of ours and the range model's inputs ({Z.has_stat.astype(bool).mean():.0%} with a stat line)")
moved = int((np.abs(Z.built - Z.live) > 1e-9).sum()); assert moved > 0, "the two centres are the same on every row"   # non-degenerate
say(f"the two centres differ on {moved} of {len(Z)} rows, by {np.abs(Z.built - Z.live).mean():.2f} points on average")

out = []
for s in range(2022, 2027):
    h = H[(H.season >= RG.RANGE_FIRST) & (H.season < s)]; assert (h.season < s).all() and len(h); M = RG.fit_quantiles(h); t = Z[Z.season == s]
    for n, c in (("today", "live"), ("as built", "built")):
        P = RG.player_ranges(h, t.assign(proj=t[c]), t[c].values, M); y = t.ppr.values
        pin = sum(np.maximum(k * (y - P[:, i]), (k - 1) * (y - P[:, i])) for i, k in enumerate(RG.QS)) / 3
        out.append(pd.DataFrame({"c": n, "s": s, "p": t.position.values, "stat": t.has_stat.values.astype(bool), "rk": t.ecr.notna().values, "lo": y < P[:, 0], "hi": y > P[:, 2], "pin": pin, "w": P[:, 2] - P[:, 0]}))
    say(f"  {s}: range models fit on {h.season.min()}-{h.season.max()} ({len(h)} games), {len(t)} games ranged")
O = pd.concat(out); flags = []
def show(lab, Gq):
    for yr, g in (("2022-2025", Gq[Gq.s < 2026]), ("2026 Weeks 1-15", Gq[Gq.s == 2026])):
        say(f"\n## {lab}, {yr}: share below P20 / above P80 (target 20 / 20, bar {BAR[0]:.0f}-{BAR[1]:.0f}), pinball loss, width")
        t = g.groupby(["p", "c"])[["lo", "hi", "pin", "w"]].mean()
        for p in POS + ["ALL"]:
            a, b = (t.loc[(p, n)] if p != "ALL" else g[g.c == n][["lo", "hi", "pin", "w"]].mean() for n in ("today", "as built")); n = int(((g.p == p) | (p == "ALL")).sum() / 2)
            say(f"  {p:3} today {100 * a.lo:.1f} / {100 * a.hi:.1f}  {a.pin:.4f}  w {a.w:.1f}   as built {100 * b.lo:.1f} / {100 * b.hi:.1f}  {b.pin:.4f}  w {b.w:.1f}   pinball {b.pin - a.pin:+.4f}   n {n}")
            for end, x, y in (("below P20", a.lo, b.lo), ("above P80", a.hi, b.hi)):
                inside = lambda v: BAR[0] <= 100 * v <= BAR[1]
                if p != "ALL" and inside(x) and not inside(y): flags.append(f"{lab}, {yr}, {p} {end}: {100 * x:.1f}% -> {100 * y:.1f}%")
show("players with a stat line (the range lab's rows)", O[O.stat]); show("everyone with a number of ours", O)
show("players with a stat line and a consensus rank (the rows the build moves most)", O[O.stat & O.rk])
say("\n## An end that was inside the bar around today's number and is outside it around the build's:")
say("\n".join("  " + f for f in flags) if flags else "  none")
if RUN == "run": open(os.path.join(HERE, "out", "ranges_cons.txt"), "w").write("\n".join(lines) + "\n")
