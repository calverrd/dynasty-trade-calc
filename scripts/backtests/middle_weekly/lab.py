#!/usr/bin/env python3
"""J134 (PLAN.md): the middle in place of the average, for a contest scored on points off.
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab python3 lab.py {--selftest | --rehearse | --jan ROWS.pkl}"""
import os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.path[:0] = [os.path.join(HERE, "..", "proj_dec28"), os.path.join(HERE, "..")]; sys.argv = ["cons.py", "check"]
from stamp import stamp                     # noqa: E402
import numpy as np, pandas as pd            # noqa: E402,E401


def real(f):
    """January's rows, or a stop: made-up ones carry a mark, and rows without the word aren't trusted"""
    N = pd.read_pickle(f); mark = N.get("made_up")
    if mark is None or mark.any(): sys.exit(f"{f}: " + ("no word on whether these rows are real: make them with jan_rows.py" if mark is None else "rows from a folder of made-up results. This exam is read once, on real ones"))
    return N


JAN = real(ARGS[1]) if ARGS[:1] == ["--jan"] else None      # before anything else is opened
import cons as C                            # noqa: E402
from sklearn.linear_model import QuantileRegressor      # noqa: E402
POS = C.POS


def lines(T, col, y="ppr"): return {p: (lambda q: (q.intercept_, q.coef_[0]))(QuantileRegressor(quantile=.5, alpha=0, solver="highs").fit(T.loc[T.position == p, [col]].values, T.loc[T.position == p, y].values)) for p in POS}
def middle(D, col, L): a = D.position.map({p: v[0] for p, v in L.items()}); b = D.position.map({p: v[1] for p, v in L.items()}); return (a + b * D[col]).clip(lower=0).values
def put(T, D): D = D.copy(); D["mid"], D["sl_mid"] = middle(D, "S4", lines(T, "S4")), middle(D, "sl", lines(T, "sl")); return D


def line(nm, D, a, b, al=.05, draws=None):
    m = (D[a] - D.ppr).abs() - (D[b] - D.ppr).abs(); lo, hi, _ = C.W25.rng_(m, D, al) if al != .025 else C.W25.rng_(m, D); print(f"  {nm:44s} {(D[a] - D.ppr).abs().mean():.3f} v {(D[b] - D.ppr).abs().mean():.3f}: {m.mean():+.3f} [90% {lo:+.3f}, {hi:+.3f}]"); return hi < 0


def show(D):
    for p in ("all four", *POS):
        d = D if p == "all four" else D[D.position == p].reset_index(drop=True); print(f"{p} ({len(d)}): results under our average {100 * (d.ppr < d.S4).mean():.0f} in 100, under our middle {100 * (d.ppr < d.mid).mean():.0f}")
        r = [line(n, d, a, b) for n, a, b in (("our middle v our average", "mid", "S4"), ("our middle v Sleeper's number", "mid", "sl"), ("our middle v Sleeper's middle", "mid", "sl_mid"))]
        if p == "all four": ok = r[0] and r[1]
    return ok


def main():
    R = pd.read_pickle(os.path.expanduser("~/proj_lab/where/R.pkl")); assert set(R.season) == {2022, 2023, 2024, 2025}
    if ARGS[0] == "--selftest":      # made-up points: lopsided (the middle under the average) -> it must win; even -> it mustn't
        for nm, lop in (("lopsided", True), ("even", False)):
            r = np.random.default_rng(5); D = R.copy(); k = 1.5; D["ppr"] = D.S4 * (r.gamma(k, 1 / k, len(D)) if lop else 1 + r.normal(0, .5, len(D))); E = pd.concat([put(D[D.season < y], D[D.season == y]) for y in (2023, 2024, 2025)]).reset_index(drop=True); got = (E.mid - E.ppr).abs().mean() - (E.S4 - E.ppr).abs().mean(); print(f"{nm}: {got:+.4f}"); assert (got < -.05) if lop else abs(got) < .01
        return
    if ARGS[0] == "--jan":
        from season_final import once      # kept, filed, then shown, and once (Jan 1 2027)
        with once(os.path.join(HERE, "out", "jan.txt"), os.path.dirname(os.path.abspath(ARGS[1]))):
            print(stamp(__file__)); N = JAN[(N.season == 2026) & N.week.between(16, 18)].reset_index(drop=True); assert N.week.nunique() == 3, "2026 Weeks 16-18 aren't whole"      # jan_rows.py made them and stops unless every game is over and every team is in
            print("PASSES" if show(put(R, N)) else "doesn't pass")
        return
    print(stamp(__file__))
    E = pd.concat([put(R[R.season < y], R[R.season == y]) for y in (2023, 2024, 2025)]).reset_index(drop=True); print(f"Rehearsal, 2023-2025, {len(E)} player-games, each season by lines from the seasons before (2022 on). Points off"); show(E); L = lines(R, "S4"); print("the lines on 2022-2025: " + ", ".join(f"{p} {a:+.2f} + {b:.3f} x" for p, (a, b) in L.items()))
    E["wk"] = E.season * 100 + E.week; ws = sorted(E.wk.unique()); r = np.random.default_rng(3); n = 0
    for _ in range(200): d = pd.concat([E[E.wk == w].assign(week=i + 16, season=2026) for i, w in enumerate(r.choice(ws, 3, replace=False))]).reset_index(drop=True); n += all(np.quantile((lambda g: g[r.integers(0, 3, (400, 3))].mean(1))(np.array([((q.mid - q.ppr).abs() - (q[c] - q.ppr).abs()).mean() for _, q in d.groupby("week")])), .95) < 0 for c in ("S4", "sl"))
    print(f"any three weeks of these seasons show both (a) and (b), by week clusters alone: {n} of 200")


if __name__ == "__main__": main()
