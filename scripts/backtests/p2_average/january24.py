"""One read of the class of 2024 in January: does Prospects 2.0 averaged with v3 beat the page as it is? Filed Dec 29 2026 with the odds it will grade (PLAN.md, "The January read"; Fable's rule).

    python3 january24.py --lock      # locked24.csv and its hash, written once: every drafted WR and RB of 2024 at the six marks, the page's odds and the average, fits on 2011-2023, every forty flag right on both sides. Prints no odds
    python3 january24.py --power     # what the rule says of each past class alone (classes v3 was picked on)
    python3 january24.py --grade     # run by ../open_2024.py only, once. january24.txt
    python3 january24.py --selftest  # made-up results; nothing real is scored
"""
import hashlib, importlib.util, os, sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__))
import numpy as np, pandas as pd
_s = importlib.util.spec_from_file_location("p2_average_lab", os.path.join(HERE, "lab.py")); Q = importlib.util.module_from_spec(_s); _s.loader.exec_module(Q); L = Q.L
FILE, SUM = (os.path.join(HERE, f"locked24.{x}") for x in ("csv", "sha256")); POS = ("WR", "RB"); M = [f"m{a}" for a in range(1, 7)]; out = []; sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()
def say(s=""): print(s); out.append(s)


def right(pos):
    """the lab's rows with the forty flag right on both sides: a back ran if either file has his forty (after_run.py's rule, 'every flag right in both')"""
    D, V, _ = Q.rows(pos)
    if pos == "RB":
        nf = D.nf.astype(float); have = (nf.notna() & (D.st != "proj")).values; f = np.minimum(nf[have], V.no_forty[have]).values; X = np.stack(D.X.values); d3 = (V.pick > 105).values[have]; n = [int((np.abs(X[have, 2] - f * d3) > 1e-9).sum()), int((np.abs(V.nf_d3[have] - f * d3) > 1e-9).sum())]
        assert n[0] == 6 and n[1] == 8, n; X[have, 2] = f * d3; D = D.assign(X=list(X)); V = V.copy(); V.loc[have, "nf_d3"] = f * d3      # six on the page, eight in v3's file (README)
    return D, V


def shape(pos, D, a, b): return pd.concat([pd.DataFrame(dict(pos=pos, yr=D.yr.values, pick=D.pick.values, form=n, **{m: (100 * p[:, j]).round(4) for j, m in enumerate(M)})) for n, p in (("page", a), ("average", Q.half(a, b)))])


def read(T, best, say=say):
    """the rule, a position at a time. T: odds rows; best: {(pos, yr, pick): B2S}. {position: the average may stay}"""
    ok = {}
    for pos in POS:
        S = np.array(L.SIX[pos]); h = list(S).index(L.SPEC[pos]["head"]); a, p = (T[(T.pos == pos) & (T.form == n)].sort_values(["yr", "pick"]) for n in ("average", "page")); assert (a.pick.values == p.pick.values).all(); v = np.array([best[(pos, int(y), float(k))] for y, k in zip(a.yr, a.pick)]); Y = v[:, None] >= S - 1e-9
        d = Q.P2.loss(Y, a[M].values / 100) - Q.P2.loss(Y, p[M].values / 100); step = np.r_[S[0], np.diff(S)]; e = np.ones(len(v), bool); o = lambda x: (lambda z: sum(z[c][0] for c in z) / max(sum(z[c][1] for c in z), 1e-9))(Q.pairs(x[M].values @ step, v, a.yr.values, e)); ok[pos] = bool(d.mean() <= 0 and d[:, h].mean() <= 0)
        say(f"  {pos}, {len(v)} drafted, {int(Y[:, h].sum())} at {S[h]}+: average minus page, error over six marks {d.mean():+.4f}, at {S[h]}+ {d[:, h].mean():+.4f}; order {o(p):.1%} to {o(a):.1%} (reported) -> {'NOT CONTRADICTED: to the owner' if ok[pos] else 'the average is dropped here'}")
    return ok


def past():
    T, B = [], {}
    for pos in POS:
        D, V = right(pos); t = (D.yr <= Q.LAST).values; D, V = D[t].reset_index(drop=True), V[t].reset_index(drop=True); T.append(shape(pos, D, *Q.folds(pos, D, V))); B.update({(pos, int(y), float(k)): float(b) for y, k, b in zip(D.yr, D.pick, D.best_two)})
    return pd.concat(T), B


if "--lock" in ARG:
    assert not os.path.exists(FILE), "the lock is written once"; T = []
    for pos in POS: D, V = right(pos); yr = D.yr.values; q = yr == 2024; assert D[q].best_two.isna().all() and D.best_two[yr <= Q.LAST].notna().all(); T.append(shape(pos, D[q], *Q.two(pos, D, V, yr <= Q.LAST, q)))
    T = pd.concat(T); T.to_csv(FILE, index=False); open(SUM, "w").write(f"{sha(FILE)}  locked24.csv\n"); print("locked:", T[T.form == "page"].pos.value_counts().to_dict(), sha(FILE)[:12])
if "--power" in ARG:
    T, B = past(); n = [read(T[T.yr == c], B, lambda s: None) for c in range(Q.FIRST, Q.LAST + 1)]; print(f"each past class alone ({len(n)} classes, each held out): the average would stay at " + ", ".join(f"{p} {sum(x[p] for x in n)}" for p in POS))
if "--selftest" in ARG:
    T = pd.read_csv(FILE); assert sha(FILE) == open(SUM).read().split()[0]; P = {n: T[T.form == n].reset_index(drop=True) for n in ("page", "average")}; up = (P["average"][M].sum(axis=1) - P["page"][M].sum(axis=1)).values; got = []
    for w in (1, -1): got.append(read(T, {(r.pos, r.yr, float(r.pick)): (25.0 if w * up[i] > 0 else 0.0) for i, r in enumerate(P["page"].itertuples())}, lambda s: None))      # results that go the way the average moved him, then against it
    assert got == [dict(WR=True, RB=True), dict(WR=False, RB=False)], got; print("selftest: the rule goes both ways at both positions, and the lock is whole")
if "--grade" in ARG:
    sys.path.insert(0, os.path.join(HERE, "..")); from season_final import opened, read_once; opened(); read_once(os.path.join(HERE, "january24.txt"))
    assert sha(FILE) == open(SUM).read().split()[0], "the lock has changed"; B = {}
    for pos in POS: I = pd.read_csv(os.path.join(Q.V3, f"{pos.lower()}_inputs.csv")); I = I[I.yr == 2024]; assert I.best_two.notna().all(), f"{pos}: the class of 2024 has no results on file yet"; B.update({(pos, 2024, float(k)): float(b) for k, b in zip(I.pick, I.best_two)})
    say("The class of 2024 on odds locked Dec 29 2026: Prospects 2.0 averaged with v3 against the page. Best two of Years 1-3"); read(pd.read_csv(FILE), B); open(os.path.join(HERE, "january24.txt"), "w").write("\n".join(out) + "\n")
