"""J170 (PLAN.md): the guide's ADP points line from all earlier seasons or from the last five.   ~/draft_lab/venv/bin/python -W ignore lab.py --selftest | --run
Reads ~/guide_lab/cache/rows_mended.pkl and the redraft repo's own price_curves (GUIDE). Prints totals."""
import os, pickle, sys
import numpy as np
from scipy.stats import t as student
HERE = os.path.dirname(os.path.abspath(__file__)); GUIDE = os.path.expanduser(os.environ.get("GUIDE", "~/code/redraft-guide")); sys.path[:0] = [f"{GUIDE}/scripts/preseason", os.path.join(HERE, "..")]
import fit_model as F; from preseason import POS, price_curves
from stamp import stamp
GRADED, WINDOWS, NEED = range(2017, 2027), (None, 5, 3, 8), 7      # N358


def line(rows, s, n, key):
    t = [dict(r, spot_ppr=r[key]) for r in rows if (r["season"] < s and (n is None or r["season"] >= s - n))]; return price_curves(t)


def misses(rows, key="spot_ppr", graded=GRADED):
    """{window: {season: [(position, result less the line)]}}"""
    out = {n: {} for n in WINDOWS}
    for s in graded:
        now = [r for r in F.usable(rows) if r["season"] == s]
        for n in WINDOWS:
            c = line(rows, s, n, key); g = np.arange(1, 301); out[n][s] = [(r["pos"], r[key] - float(np.interp(r["adp"], g, c[r["pos"]]))) for r in now]
    return out


def rng(x, a=.05): x = np.asarray(x, float); h = student.ppf(1 - a / 2, len(x) - 1) * x.std(ddof=1) / len(x) ** .5; return x.mean() - h, x.mean() + h


def better(m, n): return [float(np.mean([a[1] ** 2 - b[1] ** 2 for a, b in zip(m[None][s], m[n][s])])) for s in m[n]]      # above 0: the shorter line misses by less


def verdict(m): d = better(m, 5); return rng(d)[0] > 0 and sum(x > 0 for x in d) >= NEED


def run(rows, say):
    say(stamp(__file__)); m = misses(rows); n_ = sum(len(v) for v in m[None].values()); say(f"J170. {n_} player seasons, top 200 by ADP, 2017-2026, results Weeks 1-15, full PPR; each season from earlier ones only")
    for n in WINDOWS: e = [x for v in m[n].values() for _, x in v]; say(f"  {'all seasons from 2012' if n is None else f'the last {n}':<24} typical miss {np.mean(np.abs(e)):.3f} points a week, squared {np.mean(np.square(e)):.3f}")
    for n in WINDOWS[1:]: d = better(m, n); say(f"  the last {n} against all: squared miss smaller by {np.mean(d):+.3f} [95% {rng(d)[0]:+.3f}, {rng(d)[1]:+.3f}], better in {sum(x > 0 for x in d)} of {len(d)} | " + " ".join(f"{s} {x:+.2f}" for s, x in zip(m[n], d)))
    for n in (None, 5): say(f"  {'all' if n is None else 'last 5'}: results less the line since 2022, points a week: " + ", ".join(f"{p} {np.mean(v):+.2f} ({len(v)} men)" for p in POS for v in [[x for s in range(2022, 2027) for q, x in m[n][s] if q == p]]))
    h = misses(rows, "spot_half"); d = better(h, 5); say(f"  half PPR, the last 5 against all: {np.mean(d):+.3f} [95% {rng(d)[0]:+.3f}, {rng(d)[1]:+.3f}], better in {sum(x > 0 for x in d)} of {len(d)}")
    say(f"THE RULE: {'the last five seasons replace all of them' if verdict(m) else 'not shown better; the line stays on all seasons from 2012'}"); return m


def made(rows, seed, jump):
    """made-up results around one line for every season; jump: points a week more from 2020 on"""
    g = np.random.default_rng(seed); base = {"QB": (28, -2.6), "RB": (27, -3.9), "WR": (27, -3.7), "TE": (21, -2.8)}; out = []
    for r in rows: a, b = base[r["pos"]]; v = a + b * np.log(r["adp"]) + g.normal() * 4.5 + jump * (r["season"] >= 2020); out.append(dict(r, spot_ppr=v, spot_half=v * .9))
    return out


def main():
    rows = pickle.load(open(os.path.expanduser("~/guide_lab/cache/rows_mended.pkl"), "rb"))[0]
    if "--selftest" in sys.argv:
        q = made(rows, 1, 3.0); m = misses(q); assert verdict(m); print("ok   a jump of 3 points from 2020 on is found", round(float(np.mean(better(m, 5))), 2))
        w = [verdict(misses(made(rows, i, 0.0))) for i in range(10, 30)]; print(f"ok   nothing changed: the shorter line wins in {sum(w)} of 20"); assert sum(w) <= 2
        k = [dict(r, spot_ppr=99.0) if r["season"] >= 2021 else r for r in q]; assert line(q, 2021, None, "spot_ppr") == line(k, 2021, None, "spot_ppr") and line(q, 2021, 5, "spot_ppr") == line(k, 2021, 5, "spot_ppr"); print("ok   2021's lines don't see 2021 or later")
        assert line(q, 2024, 5, "spot_ppr") != line(q, 2024, None, "spot_ppr") != line(q, 2024, 8, "spot_ppr"); print("ok   every window gives another line"); L = []; run(q, L.append); assert "replace" in L[-1]; print("self-test: 5 passed"); return
    if "--run" in sys.argv:
        f = open(os.path.join(HERE, "out", "lab.txt"), "x")
        def say(s): print(s, flush=True); f.write(s + "\n"); f.flush()
        run(rows, say); f.close()


if __name__ == "__main__": main()
