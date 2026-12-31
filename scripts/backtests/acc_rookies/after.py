"""J99, written after the result was seen: why, not whether. No verdict rests on it. python3 -W ignore after.py WORK"""
import sys
import lab
from lab import *
lab.WORK = sys.argv[1]; out = open(f"{HERE}/out/after.txt", "w")
def say(*a): print(*a); print(*a, file=out)
say("Seen after the run (Dec 30 2026); no verdict.")
# a. why today's odds keep moving the same way: did he play the last game?
F = frame().sort_values(["gid", "k"]).copy(); F["last"] = F.groupby("gid").p.shift(1); F["next"] = F.groupby("gid").p.shift(-1); F["pg"] = F.groupby("gid").gp.shift(1); F["ng"] = F.groupby("gid").gp.shift(-1)
F = F[(F.gp > 5) & F["last"].notna() & F.next.notna()]; F["d"] = F.p - F["last"]; F["n"] = F.next - F.p; s = lambda q: 10 * (q.d * q.n).sum() / (q.d ** 2).sum(); a, b = F.gp > F.pg, F.ng > F.gp
say(f"a. Today's odds, the next move for each 10 points: every game {s(F):+.1f}; played both the last game and the next {s(F[a & b]):+.1f} ({(a & b).sum()} games); missed the last or the next {s(F[~(a & b)]):+.1f} ({(~(a & b)).sum()})")
say(f"   A man who missed his last game moved {F[~a].d.mean():+.2f} and then {F[~a].n.mean():+.2f} (missed the next one too {100 * (~b[~a]).mean():.0f}%); after a game he played {F[a].d.mean():+.2f}, then {F[a].n.mean():+.2f}")
say("   By position, played both: " + "; ".join(f"{p} {s(F[a & b & (F.pos == p)]):+.1f}" for p in POS))
# b. MENDED: the printed hit lines of part 5 (2.0) used the wrong hit; the verdicts didn't. The right ones, and part 1's 2.0 line made a second way
D = moves("2.0"); D["w"] = 1 / D.groupby("gid").gid.transform("size"); D["lo"] = lgt(D.p); D["d"] = (D.p - D["last"]) / 10; lab.P = say
say("b. Part 5's 2.0 hit lines with the right hit (out/part5.txt prints them with a wrong one), and part 1's 2.0 line made a second way:"); adds(D, ["lo"], "d", 5 / LOOKS["5"], say="does he hit: the last move on top of his 2.0 odds now")
for side, w in ((1, "Biggest rise"), (-1, "Biggest drop")): q = D[(D.d * side) > .05].copy(); q["a"] = q.d.abs(); q = q.sort_values("a", ascending=False).drop_duplicates(["yr", "k", "pos"]); say(f"    {w}: {len(q)} men-weeks, said {q.p.mean():.0f}%, {100 * q.y.mean():.0f}% hit")
M = models(); K = {(r.pos, r.yr, int(r.pick)): (r.p_head, r.best_two) for r in oh_draft().itertuples()}; rows = []; jobs = []; at = []
for p in POS:
    R = M[p]; asks = [(i, [j for j, x in enumerate(R) if x["yr"] != r["yr"]]) for i, r in enumerate(R) if (p, r["yr"], r["pk"]) in K and r["b2s"] is not None]; jobs.append(dict(pos=p, rows=R, asks=asks)); at.append((p, asks))
for (p, asks), res in zip(at, node(dict(comps=jobs))["comps"]):
    for (i, _), c in zip(asks, res): r = M[p][i]; k = K[(p, r["yr"], r["pk"])]; rows.append(dict(pos=p, yr=r["yr"], lo=lgt(k[0]), b2=np.mean([M[p][j]["b2s"] for j in c]) / HEAD[p], y=hit2(p, k[1], r["up"]), w=1.0))
q = pd.DataFrame(rows); q = q[q.lo.notna()].reset_index(drop=True); adds(q, ["lo"], "b2", 5 / LOOKS["1"], say=f"comps' best two seasons on top of the 2.0 draft-day odds, {len(q)} men, {q.y.sum()} hits"); lab.P = lambda *a: None
# c. part 2's waiting, squared: the page shows an average, and a plain miss favours a whole answer
keep = {}; f0 = lab.P; lab.P = lambda *a: None; src = open(f"{HERE}/lab.py").read(); i = src.index("def part2("); j = src.index("# ---------- 3."); body = src[i:j].replace("    T = np.array(T); up =", "    KEEP.update(y=y, pg=pg, cr=cr, rl=rl)\n    T = np.array(T); up ="); G = {**vars(lab), "KEEP": keep}; exec(body, G); G["part2"]("real"); lab.P = f0
y, pg, cr, rl = (keep[k] for k in ("y", "pg", "cr", "rl")); r = lambda z, i: math.sqrt(((z - rl)[i] ** 2).mean())
say("c. What waiting costs, root of the squared miss, the page against crossing off: " + "; ".join(f"{c} {r(pg, y == c):.0f} / {r(cr, y == c):.0f}" for c in np.unique(y)))
g = np.sort(pg, 1); big = g[:, -1] - g[:, -2] >= 500; top = pg.argmax(1); hit = rl[np.arange(len(rl)), top] >= rl.max(1) - 1e-9; say(f"   'Costs most' was right {100 * np.mean([hit[(y == c) & big].mean() for c in np.unique(y)]):.0f}% of the time when it led by 500 or more ({big.sum()} moments), {100 * np.mean([hit[(y == c) & ~big].mean() for c in np.unique(y)]):.0f}% when it led by less")
# d. "cheap for his odds" with a gap of 10 or more (J81's), and without each class
Q = cheap("real")[1]
for t, q in (("a gap of 10 or more", Q[~Q.tag | (Q.gap >= 10)]), ("a gap under 10", Q[~Q.tag | (Q.gap < 10)])): d, lo, hi, n = tagged(q, 5); say(f"d. Tagged with {t}, against pairs not tagged: {100 * d:+.0f} points [90% {100 * lo:+.0f}, {100 * hi:+.0f}], {int(q.tag.sum())} pairs, {len(set(q[q.tag].b))} men tagged cheap")
say("   All tags, without one class: " + "; ".join(f"without {c} {100 * tagged(Q[Q.yr != c], 5, 50)[0]:+.0f}" for c in range(2020, 2024)) + "; by position: " + "; ".join(f"{p} {100 * tagged(Q[Q.pos == p], 5, 50)[0]:+.0f} ({int(Q[Q.pos == p].tag.sum())})" for p in POS))
