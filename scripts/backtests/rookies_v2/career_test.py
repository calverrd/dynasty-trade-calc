"""PLAN.md, Amendment 3: the career number during a season, against Amendment 1's. python3 career_test.py  ->  career_test.txt

Classes 2011-2020 (2011-2023 for the part about this season alone), each held out, team games 4 to 15. Prints the four checks of the filed rule and PASS or FAIL. Report only, at the end: after Week 17, when WR, RB and TE have one game left and the career rule counts it
(classes 2021-2023, whose season ran that long; their Year 1 is hidden from the fit's own class)."""
import os, warnings
import numpy as np, pandas as pd
import forms as F, grade as G
from career import career, moves, states
warnings.filterwarnings("ignore"); L = []; KS = list(range(4, 16)); rows, end = [], []
def say(s=""): print(s, flush=True); L.append(s)


def before(S):
    """Amendment 1's number: one logistic on everyone"""
    h = S["head"] - 1e-9
    def f(T, Q): a, b = F.shown(T, Q, S); t = T.yr.values <= 2020; return {"career": F.chance(np.column_stack([T.prior.values, a])[t], (T.best_any.values[t] >= h).astype(int), .3)(np.column_stack([Q.prior.values, b]))[:, None]}
    return f


for pos, S in F.SPEC.items():
    R, W = G.load(pos); R, W = R[R.yr <= G.LAST].reset_index(drop=True), W[W.yr <= G.LAST]; prior = G.draft_day(pos, R); R["prior"] = 0.0; h = S["head"] - 1e-9; A, M = states(R, W, S, KS + [F.FINAL]), moves(W)
    for k in KS: n, o = F.held(A[k], career(S, M), prior), F.held(A[k], before(S), prior); rows.append(pd.DataFrame(dict(pos=pos, name=R["name"], yr=R.yr, k=k, g=A[k].gP.values, at=A[k].ppg.values >= h, old=o["career"][:, 0], new=n["career"][:, 0], one=n["season"][:, 0], did=(R.best_any >= h) * 1, now=(R.l1 >= h) * 1)))
    if S["kind"] == "two":
        for c in (2021, 2022, 2023): B = A[F.FINAL].assign(prior=prior[c]); m = (B.yr == c).values; Q = B[m].assign(l1=np.nan); end.append(pd.DataFrame(dict(pos=pos, name=Q["name"].values, yr=c, g=Q.gP.values, one=career(S, M)(B[~m], Q)["season"][:, 0], now=(R.l1[m].values >= h) * 1)))
D = pd.concat(rows, ignore_index=True); C = D[D.yr <= 2020]; say(f"The career number during a season (PLAN.md, Amendment 3). Each class held out, after team games 4 to 15; classes 2011-2020, {C.groupby(['pos', 'yr', 'name']).ngroups} rookies"); once = lambda q: q.assign(o=F.ll(q.did, q.old), n=F.ll(q.did, q.new)).groupby(["pos", "yr", "name"])[["o", "n"]].mean().reset_index()
say("\n1. error, every rookie once")
for p in [*F.SPEC, None]: e = once(C if p is None else C[C.pos == p]); c = (e.n - e.o).groupby(e.yr).sum(); lo, hi = F.boot((e.n - e.o).values, e.yr.values); say(f"  {p or 'all':4s} Amendment 1 {e.o.mean():.4f}, new {e.n.mean():.4f}: {e.n.mean() - e.o.mean():+.4f} [90% {lo:+.4f}, {hi:+.4f}], better in {(c < 0).sum()} of {len(c)} classes")
one = e.n.mean() < e.o.mean(); say("\n2. what it says adds up to, averaged over the games, against the players who did it"); two = True
for p in F.SPEC: q = C[C.pos == p]; s, o, d = q.groupby("k").new.sum().mean(), q.groupby("k").old.sum().mean(), q[q.k == 4].did.sum(); two &= abs(s - d) <= .2 * d; say(f"  {p:4s} Amendment 1 {o:.1f}, new {s:.1f}, did {d}")
say("\n3. at the mark now, 6+ games played"); three = None
for a, b in ((8, 11), (12, 15), (14, 15)): q = C[C.k.between(a, b) & (C.g >= 6) & C["at"]]; r = 100 * q[["old", "new", "did"]].mean(); say(f"  after team games {a}-{b}: {len(q)} looks at {q.groupby(['pos', 'yr', 'name']).ngroups} rookies, Amendment 1 said {r.old:.0f}%, new {r.new:.0f}%, {r.did:.0f}% did"); three = abs(r.new - r.did) <= 10 if (a, b) == (12, 15) else three
q = C[C.k.between(12, 15) & (C.g >= 6) & ~C["at"]]; r = 100 * q[["old", "new", "did"]].mean(); say(f"  below the mark, after 12-15: Amendment 1 said {r.old:.0f}%, new {r.new:.0f}%, {r.did:.0f}% did")
say(f"\n4. this season's part alone, classes 2011-2023 ({D[D.k == 4].now.sum()} rookie seasons at the mark)")
for a, b in ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, .9), (.9, 1.01)): q = D[(D.one >= a) & (D.one < b)]; say(f"  said {100 * a:.0f}-{min(100 * b, 100):.0f}%: {len(q)} looks at {q.groupby(['pos', 'yr', 'name']).ngroups} rookies, said {100 * q.one.mean():.1f}%, {100 * q.now.mean():.1f}% did")
hi, lo = D[D.one >= .9], D[D.one < .1]; four = hi.now.mean() >= .85 and lo.now.mean() <= .1; say(f"\n{'PASS' if one and two and three and four else 'FAIL'}: 1 {one}, 2 {two}, 3 {three}, 4 {four}")
say("\nThe whole number by what it said, classes 2011-2020 (report only)")
for a, b in ((0, .1), (.1, .25), (.25, .5), (.5, .75), (.75, .9), (.9, 1.01)): t = [(100 * q[c].mean(), 100 * q.did.mean(), len(q)) for c in ("old", "new") for q in [C[(C[c] >= a) & (C[c] < b)]]]; say(f"  {100 * a:.0f}-{min(100 * b, 100):.0f}%: " + "; ".join(f"{n} said {s:.0f}%, {d:.0f}% did ({m} looks)" for n, (s, d, m) in zip(("Amendment 1", "new"), t)))
E = pd.concat(end); q = E[(E.one > .02) & (E.one < .98)]; say(f"\nAfter Week 17 with Week 18 to come, WR, RB and TE of 2021-2023 (report only): {len(E)} rookies, {E.now.sum()} seasons at the mark, it said {E.one.sum():.1f}. The open ones: " + "; ".join(f"{r.name} {r.yr} {100 * r.one:.0f}% ({'yes' if r.now else 'no'})" for r in q.sort_values("one", ascending=False).itertuples(index=False)))
open(os.path.join(G.HERE, "career_test.txt"), "w").write("\n".join(L) + "\n")
