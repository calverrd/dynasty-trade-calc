"""Amendment 14 (PLAN.md): the class of 2024, read once in January, on odds locked before its Years 2 and 3 are opened here. Filed with the plan and the lock.

    python3 january24.py --lock      # locked24.csv and its hash: every 2024 rookie's odds after each game of 2024 and at the end, by the averaged and the picked forms, and his draft-day odds. Written once; prints no odds
    python3 january24.py --power     # what the rules would have done on past classes, two at a time (classes already read)
    python3 january24.py --grade     # run by ../open_2024.py only, once. january24.txt
    python3 january24.py --selftest  # the grader on made-up outcomes; nothing real is scored
"""
import hashlib, itertools, json, os, sys, warnings; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]
import numpy as np, pandas as pd
import ahead as H, forms as F, grade as G
from nextup import LEARN, against, future, pairs
warnings.filterwarnings("ignore"); HERE = G.HERE; FILE, SUM = (os.path.join(HERE, f"locked24.{x}") for x in ("csv", "sha256")); KS = list(range(1, 16)) + ["e"]; OLD = {"mean": "mean_run", "pick": "pick_run"}; L = []
def say(s=""): print(s); L.append(s)
sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest()


def lock():
    assert not os.path.exists(FILE), "the lock is written once"; o = []
    for pos, S in F.SPEC.items():
        R, W = G.load(pos); W = W.copy(); R["prior"] = G.draft_day(pos, R)[0]; q = (R.yr == 2024).values; assert q.any() and R[q][["y2", "y3"]].isna().all().all(); v = future(pos, R)[1]; assert np.isnan(v[R.yr > LEARN]).all()
        D = H.season(R, W, S, H.KS); first = H.draft_day(pos, R)[0]; var = H.spread(W, R, S); i = np.where(q)[0]; E = D[D.i.isin(i)]; flat = H.plain(first, v, ~np.isnan(v), S["rungs"])(first)
        o += [dict(pos=pos, yr=2024, pick=int(R.pick[j]), form="draft", k="0", **{f"m{a + 1}": round(100 * x, 4) for a, x in enumerate(flat[j])}) for j in i]
        for form, f in (("mean", H.blend), ("pick", H.learn)):
            p = f(D, first, var, v, R.yr.values, S)[0](E, first)
            for (j, k), x in zip(E[["i", "k"]].itertuples(index=False), p):
                if k: o.append(dict(pos=pos, yr=2024, pick=int(R.pick[j]), form=form, k="e" if k == F.FINAL else str(int(k)), **{f"m{a + 1}": round(100 * y, 4) for a, y in enumerate(x)}))
    pd.DataFrame(o).to_csv(FILE, index=False); open(SUM, "w").write(f"{sha(FILE)}  locked24.csv\n"); print(f"locked: {len({(x['pos'], x['pick']) for x in o})} rookies of 2024, {len(o)} rows, {sha(FILE)[:12]}")


def old(classes):
    """past classes in the lock's shape, from the two runs' held-out odds"""
    o = []
    for pos, S in F.SPEC.items():
        for form, d in OLD.items():
            C = pd.read_csv(os.path.join(HERE, d, f"{pos.lower()}_ahead.csv")); C = C[C.yr.isin(classes)]
            for k in KS + ([0] if form == "mean" else []): o.append(pd.DataFrame(dict(pos=pos, yr=C.yr, pick=C.pick, form=form if k else "draft", k=str(k), **{f"m{a + 1}": C[f"{k if k else 'd'}_{r}"] for a, r in enumerate(S["rungs"])})))
    return pd.concat(o, ignore_index=True)


def results(classes):
    """each man's Years 2 and 3 alone (best two averaged; QB the better one): all the class of 2024 has in January, so the class of 2023 is read the same way"""
    o = {}
    for pos, S in F.SPEC.items():
        R = pd.read_csv(os.path.join(HERE, f"{pos.lower()}_rookies.csv")); R = R[R.yr.isin(classes)]; assert R[["y2", "y3"]].notna().all().all(), f"{pos}: Years 2 and 3 aren't in yet"; v = R[["y2", "y3"]].max(axis=1) if S["kind"] == "one" else R[["y2", "y3"]].mean(axis=1); o.update({(pos, int(y), int(p)): x for y, p, x in zip(R.yr, R.pick, v)})
    return o


def read(T, V, out=say):
    """the two rules on the classes in T. Returns (the averaged form stays, tight ends' games count at the season's end)"""
    T = T.assign(v=[V[(a, int(b), int(c))] for a, b, c in zip(T.pos, T.yr, T.pick)]); Z = []; M = [f"m{a}" for a in range(1, 7)]
    for pos, S in F.SPEC.items(): t = T[T.pos == pos]; Y = (t.v.values[:, None] >= np.array(S["rungs"]) - 1e-9) * 1; P = t[M].values / 100; Z.append(t.assign(ll=F.ll(Y, P).mean(1), six=P @ np.r_[S["rungs"][0], np.diff(S["rungs"])]))
    Z = pd.concat(Z); A = Z[Z.form != "draft"].groupby(["form", "pos", "yr", "pick"]).ll.mean(); d = A["mean"] - A["pick"]; c = d.groupby("yr").mean(); g = d.groupby("pos").mean(); one = bool(d.mean() < 0)
    out(f"1. Averaged against picked, both from Game 1 to the season's end: error {d.mean():+.4f} on {len(d)} rookies ({', '.join(f'{y} {x:+.4f}' for y, x in c.items())}; {', '.join(f'{p} {x:+.4f}' for p, x in g.items())}): the averaged form {'STAYS' if one else 'COMES OFF, the picked one goes back'}")
    e, f = (Z[(Z.pos == "TE") & (Z.form == a) & (Z.k == b)].sort_values(["yr", "pick"]) for a, b in (("mean", "e"), ("draft", "0"))); u = np.ones(len(e), bool); x = against([pairs(e.six.values, e.v.values, e.yr.values, u)], [pairs(f.six.values, e.v.values, e.yr.values, u)], .025); r = (e.ll.values - f.ll.values).mean(); worse, better = r > 0 and x["now"] <= x["was"], r < 0 and x["now"] > x["was"]
    out(f"2. Tight ends at the season's end, moving against held: error {r:+.4f}, order {x['was']:.1%} held and {x['now']:.1%} moving, {len(e)} men: " + ("both worse: HOLD them all season" if worse else "both better: let them move AFTER the season" if better else "split: the owner's choice stands"))
    for pos, b in (("TE", 1), ("QB", 3), ("QB", 12)): m = Z[(Z.pos == pos) & (Z.form == "mean") & (Z.k != "e")]; m = m[m.k.astype(int) >= b]; w = m.merge(Z[(Z.pos == pos) & (Z.form == "draft")][["yr", "pick", "ll"]], on=["yr", "pick"], suffixes=("", "_d")); out(f"   report only: {pos} moving from Game {b}, games {b}-15 against draft-day odds {(w.ll - w.ll_d).mean():+.4f}")
    return one, "hold" if worse else "after" if better else "split"


if "--lock" in ARG: lock()
if "--power" in ARG:
    ys = list(range(2011, 2023)); T, V = old(ys), results(ys); n = [read(T[T.yr.isin(c)], V, lambda s: None) for c in itertools.combinations(ys, 2)]; t = pd.Series([b for _, b in n]).value_counts().to_dict(); print(f"past classes two at a time ({len(n)} pairs of 2011-2022, on Years 2 and 3): the averaged form stays in {sum(a for a, _ in n)}; tight ends: {t}")
if "--selftest" in ARG:
    T = old([2021, 2022]); r = np.random.default_rng(3); S = {p: s for p, s in F.SPEC.items()}; key = T[["pos", "yr", "pick"]].drop_duplicates(); q = lambda form, k: {(a, b, c): x for a, b, c, x in T[(T.form == form) & (T.k == k)].assign(s=lambda d: d[[f"m{j}" for j in range(1, 7)]].sum(axis=1))[["pos", "yr", "pick", "s"]].itertuples(index=False)}; mv, dr = q("mean", "e"), q("draft", "0"); got = set()
    for w in (1, -1):      # tight ends' results made to follow his games, then to go against them
        top = {p: s["rungs"] for p, s in S.items()}; V = {tuple(x): float(r.choice([0, top[x[0]][2]])) for x in key.itertuples(index=False)}; te = [k for k in V if k[0] == "TE"]; te.sort(key=lambda k: w * (mv[k] - dr[k])); V.update({k: (0.0 if j < len(te) * .75 else 17.0) for j, k in enumerate(te)}); got.add(read(T, V, lambda s: None)[1])
    assert got == {"hold", "after"}, got; P = T[T.form == "pick"]; near = T.copy(); near.loc[near.form == "pick", [f"m{j}" for j in range(1, 7)]] = .1; far = T.copy(); far.loc[far.form == "mean", [f"m{j}" for j in range(1, 7)]] = .1; V = {tuple(x): 30.0 for x in key.itertuples(index=False)}; assert read(near, V, lambda s: None)[0] and not read(far, V, lambda s: None)[0]
    if os.path.exists(FILE): assert sha(FILE) == open(SUM).read().split()[0]
    try: results([2024]); print("2024's Years 2 and 3 are in: --grade can run")
    except AssertionError as e: print(f"--grade is shut: {e}")
    print("selftest: each rule can go both ways, and the lock is whole")
if "--grade" in ARG:
    sys.path.insert(0, os.path.join(HERE, "..")); from season_final import opened, read_once; opened(); read_once(os.path.join(HERE, "january24.txt"))
    assert sha(FILE) == open(SUM).read().split()[0], "the lock has changed"; T = pd.concat([pd.read_csv(FILE, dtype={"k": str}), old([2023])], ignore_index=True); V = results([2023, 2024]); say("The class of 2024 on odds locked in December 2026, with the class of 2023 (its odds held out; read once before, fresh23.txt), both on Years 2 and 3 alone. PLAN.md, Amendment 14"); read(T, V); say("\nThe class of 2024 alone"); read(T[T.yr == 2024], V); open(os.path.join(HERE, "january24.txt"), "w").write("\n".join(L) + "\n")
