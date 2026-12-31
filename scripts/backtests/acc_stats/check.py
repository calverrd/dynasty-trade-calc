"""J97 self-test. python -W ignore check.py WORK PRICES [hand | empty N | planted | same]
hand: small made-up cases with known answers. empty N: N deals with nothing to find. planted: known effects of three sizes. same: the page's output with every later week garbled (page.mjs --future) equals the real one. No real result is printed by any of them."""
import sys, os
import numpy as np, pandas as pd
import lab
W, P, what = sys.argv[1:4]
if what == "hand":
    D = pd.DataFrame([dict(y=2020, W=4, pos="WR", gid=f"c{i}", ppg=10 + .1 * i, list=0, o=8 + .05 * i) for i in range(-6, 7)] + [dict(y=2020, W=4, pos="WR", gid="hi", ppg=10., list=1, o=5.), dict(y=2020, W=4, pos="WR", gid="lo", ppg=10.3, list=-1, o=9.15), dict(y=2020, W=4, pos="WR", gid="far", ppg=20., list=1, o=1.), dict(y=2020, W=4, pos="WR", gid="hurt", ppg=10., list=1, o=np.nan)])
    a, b = lab.points(D, 1, "o"), lab.points(D, -1, "o"); assert len(a) == 1 and abs(a.d[0] + 3) < 1e-9 and a.attrs["few"] == 1 and a.attrs["gone"] == 1, a; assert abs(b.d[0] - 1) < 1e-9, b
    V = pd.DataFrame([dict(y=2021, W=4, pos="RB", gid=f"c{i}", rank=50 + i, age=25., list=0, ch=.01 * i, gone=False) for i in range(8)] + [dict(y=2021, W=4, pos="RB", gid="up", rank=53, age=25., list=1, ch=.05, gone=False), dict(y=2021, W=4, pos="RB", gid="dn", rank=53, age=25., list=1, ch=-.5, gone=False), dict(y=2021, W=4, pos="RB", gid="old", rank=53, age=31., list=1, ch=1., gone=False)])
    v = lab.values(V, 1); assert v.d.tolist() == [.5, -.5] and v.attrs["few"] == 1 and abs(v.ex[0] - .015) < 1e-9, v; assert len(lab.values(V, 1, age=False)) == 3
    r = np.random.default_rng(1); y = np.repeat(range(10), 40); g = np.tile(np.repeat(range(20), 2), 10); b = lab.boot(y, g, r.normal(.3, 1, 400)); assert abs(b.mean() - .3) < .15 and .03 < b.std() < .1, (b.mean(), b.std())
    G = pd.DataFrame([dict(y=2020, gid="a", pos="WR", w=w, pts=float(w)) for w in (1, 2, 3, 4, 6, 7, 9, 10, 11, 12, 13)]); f = lab.future(G).set_index("W"); assert f.ppg_[4] == 2.5 and f.n6[4] == np.mean([6, 7, 9, 10, 11, 12]) and f.w4[4] == 6.5 and f.n4[8] == 10.5 and f.l4[8] == 6.5 and f.left[12] == 1 and np.isnan(f.ros[12]), f
    print("hand-made cases: all right")
elif what == "same":
    for n in ("views", "marks", "wb", "rf"):
        a, b = pd.read_csv(f"{W}/{n}.csv", dtype=str), pd.read_csv(f"{W}/{n}_future.csv", dtype=str); a = a[a.y.isin(b.y.unique())].reset_index(drop=True); assert a.equals(b), n; print(f"{n}: {len(b)} rows the same with every later week garbled ({', '.join(b.y.unique())})")
else:
    A = lab.Data(W, P); NULL = [i for i in range(15) if i not in (10, 11)]
    def verdicts(seed, pts=0., val=0.):
        import io, contextlib
        LK = A.deal(seed, pts, val).looks()
        with contextlib.redirect_stdout(io.StringIO()): [l.judge(1500) for l in LK]
        return [l.verdict for l in LK]
    if what == "empty":
        n = int(sys.argv[4]); X = [verdicts(100 + i) for i in range(n)]; h, a, l = [sum(x[i].startswith(k) for x in X for i in NULL) for k in ("HOLDS", "RUNS", "can't tell, leans i")]; print(f"{n} empty deals, the 13 looks with nothing to find ({n * 13}): {h} HOLDS, {a} RUNS AGAINST, {l} lean the claimed way (about 5% expected). Looks 11 and 12 hold in {sum(x[10] == 'HOLDS' for x in X)} and {sum(x[11] == 'HOLDS' for x in X)} of {n}: points a game alone do that")
    else:
        for pts, val in ((.5, .1), (1., .2), (1.5, .3)): X = [verdicts(200 + i, pts, val) for i in range(4)]; print(f"planted {pts} points a game and {np.expm1(val):.0%} of price: HOLDS in 4 deals, looks 1-15: " + " ".join(f"{i + 1}:{sum(x[i] == 'HOLDS' for x in X)}" for i in range(15)))
