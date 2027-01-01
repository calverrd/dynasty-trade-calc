"""The one lead of run.txt, on classes it never saw: his place by our season-end odds averaged with his place by his Year 2 August price. PLAN.md, "Two fresh classes", filed with this file before 2023 is read.

    python3 fresh.py --check                 # 2023 and 2024: who is on the price lists, the join; no outcome
    python3 fresh.py --lock LOCKED24_CSV     # the class of 2024's three orders and a hash (order24.csv), from rookies_v2/locked24.csv (branch two-oh-compare). Prints no names
    python3 fresh.py --read23                # fresh23.txt, once
    python3 fresh.py --grade24               # January, run by ../open_2024.py only, once. fresh24.txt
"""
import hashlib, os, sys; ARG = sys.argv[1:]; sys.argv = sys.argv[:1]; HERE = os.path.dirname(os.path.abspath(__file__))
src = open(os.path.join(HERE, "lab.py")).read(); head = src[:src.index("T, P, v = rookies()")]; assert head.count("FIRST, LAST = 2011, 2022") == 1; exec(compile(head.replace("FIRST, LAST = 2011, 2022", "FIRST, LAST = 2011, 2024"), "lab.py", "exec"))      # lab.py's own reading, cleaning and pricing; only the newest class differs
ORDER, SUM = (os.path.join(HERE, f"order24.{x}") for x in ("csv", "sha256")); sha = lambda p: hashlib.sha256(open(p, "rb").read()).hexdigest(); SETS = ("ours", "price", "half")


def orders(T, six):
    """each man's place in his class and position, 0 to 1, best highest: ours (six-mark points at the end of the rookie year), the price, and the two averaged, as lab.look's `half`"""
    OURS.update({IDOF[(a, b)]: p for a, b, p in zip(T.yr.astype(float), T.pick.astype(float), T.pos) if (a, b) in IDOF}); lr, seen, used = listed(T); c = T.pos + T.yr.astype(str); place = lambda s: pd.Series(np.asarray(s, float)).groupby(c.values).rank(pct=True).values
    return T.assign(ours=place(six), price=place(-lr), half=(place(six) + place(-lr)) / 2, listed=seen), used


def class23():
    o, x = [], []
    for p, S in F.SPEC.items(): C = pd.read_csv(os.path.join(R2, "mean_run", f"{p.lower()}_ahead.csv")); C = C[C.yr == 2023]; o.append(C[["yr", "pick"]].assign(pos=p)); x.append(C[[f"e_{r}" for r in S["rungs"]]].values / 100 @ np.r_[S["rungs"][0], np.diff(S["rungs"])])
    return orders(pd.concat(o, ignore_index=True), np.concatenate(x))


def years23(T):
    """best two of Years 2 and 3, averaged; QB the better one (the class has no Year 4 yet)"""
    o = {}
    for p, S in F.SPEC.items(): R = pd.read_csv(os.path.join(R2, f"{p.lower()}_rookies.csv")); R = R[R.yr.isin(T.yr.unique())]; assert R[["y2", "y3"]].notna().all().all(), f"{p}: Years 2 and 3 aren't in"; o.update({(p, int(a), int(b)): v for a, b, v in zip(R.yr, R.pick, R[["y2", "y3"]].max(axis=1) if S["kind"] == "one" else R[["y2", "y3"]].mean(axis=1))})
    return np.array([o[(p, int(a), int(b))] for p, a, b in zip(T.pos, T.yr, T.pick)])


def score(T, v, name):
    q = {s: [pairs(T[s].values[m], v[m], T.yr.values[m], np.ones(m.sum(), bool)) for p in POS for m in [(T.pos == p).values]] for s in SETS}; f = lambda z: sum(a for d in z for a, _ in d.values()) / sum(b for d in z for _, b in d.values()); r = {s: f(q[s]) for s in SETS}
    say(f"{name}: {len(T)} rookies, {T.listed.mean():.0%} on the price list. Pairs of one position in the right order, counted by the points between them, Years 2 and 3: " + ", ".join(f"{s} {100 * r[s]:.1f}%" for s in SETS)); [say(f"  {p} ({(T.pos == p).sum()}): " + ", ".join(f"{s} {100 * f([q[s][i]]):.1f}%" for s in SETS)) for i, p in enumerate(POS)]; return r["half"] - r["ours"]


if "--check" in ARG:
    T, u = class23(); print(u, T.groupby("pos").listed.mean().round(2).to_dict(), len(T)); r = np.random.default_rng(2); z = [score(T, r.permutation(20 * T.half.values) if k else 20 * T.half.values, "made up") for k in (0, 1)]; assert z[0] > 0 and T.half.nunique() > 20; assert score(T, 20 * T.ours.values, "made up") < 0; print("the averaged order wins when results follow it and loses when they follow ours")
if "--lock" in ARG:
    assert not os.path.exists(ORDER), "the lock is written once"; Z = pd.read_csv(ARG[ARG.index("--lock") + 1], dtype={"k": str}); Z = Z[(Z.form == "mean") & (Z.k == "e")].reset_index(drop=True); M = [f"m{a}" for a in range(1, 7)]; six = np.array([(Z.loc[i, M].values.astype(float) / 100 * np.r_[MARKS[p][0], np.diff(MARKS[p])]).sum() for i, p in enumerate(Z.pos)])
    T, u = orders(Z[["yr", "pick", "pos"]].copy(), six); assert set(T.yr) == {2024}; T.round(6).to_csv(ORDER, index=False); open(SUM, "w").write(f"{sha(ORDER)}  order24.csv\n"); print("locked", len(T), "rookies of 2024;", u, T.groupby("pos").listed.mean().round(2).to_dict(), sha(ORDER)[:12])
if "--read23" in ARG:
    f = os.path.join(HERE, "fresh23.txt"); assert not os.path.exists(f), "read once"; T, _ = class23(); d = score(T, years23(T), "The class of 2023, odds by fits that never saw it, August 2024 price"); say(f"THE RULE: the averaged order {'does better: the lead lives, to the class of 2024' if d > 0 else 'does no better: the lead is closed'} ({100 * d:+.2f} pairs in 100)"); open(f, "w").write("\n".join(L) + "\n")
if "--grade24" in ARG:
    sys.path.insert(0, os.path.join(HERE, "..")); from season_final import opened, read_once; opened(); read_once(os.path.join(HERE, "fresh24.txt"))
    assert sha(ORDER) == open(SUM).read().split()[0], "the lock has changed"; T = pd.read_csv(ORDER); d = score(T, years23(T), "The class of 2024, odds and prices locked Dec 29 2026"); say(f"THE RULE: the averaged order {'does better: to the owner as an August order' if d > 0 else 'does no better: closed'} ({100 * d:+.2f} pairs in 100)"); open(os.path.join(HERE, "fresh24.txt"), "w").write("\n".join(L) + "\n")
