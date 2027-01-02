#!/usr/bin/env python3
"""The second step-by-step projection (PLAN.md) against the first, our own model and Sleeper's, each by itself; what it adds to the live mix; and what each of the owner's ideas is worth, by leaving it out. Scores 2018-2021 only; 2022-2025 are only
fitted on; 2026 isn't read.
usage: (third_source/lab.py's folders) python3 read2.py FOLDER [--selftest]      FOLDER holds steps2.pkl and s2_no_pace.pkl, s2_no_injury.pkl, s2_no_weather.pkl, s2_no_starter.pkl; J164's steps.pkl is read from ~/proj_lab/where"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = sys.argv[1]; TEST = "--selftest" in sys.argv; sys.argv = ["lab.py", "--none"]; sys.path[:0] = [os.path.join(HERE, "..")]
import numpy as np, pandas as pd            # noqa: E402,E401
from stamp import stamp                     # noqa: E402
s_ = importlib.util.spec_from_file_location("j153", os.path.join(HERE, "..", "espn_lines", "lab.py")); E = importlib.util.module_from_spec(s_); s_.loader.exec_module(E)
C, J = E.C, E.J; K = ["season", "week", "player_id"]; POOL = {"QB": 18, "RB": 36, "WR": 48, "TE": 18}; NO = ["pace", "injury", "weather", "starter"]; BAR = 0.03


def pairs(d, cols):
    """read.py's: two startable men at a position in a week, how often each number has the better one higher"""
    w, n = 0, 0
    for (_, _, p), g in d.groupby(["season", "week", "position"]):
        r = np.column_stack([g[c].rank(ascending=False, method="first") for c in cols]); a = g[(r <= POOL[p]).any(axis=1)][cols + ["ppr"]].to_numpy(float); i, j = np.triu_indices(len(a), 1); D = a[i] - a[j]; ok = (D != 0).all(axis=1); w = w + (np.sign(D[ok][:, :-1]) == np.sign(D[ok][:, -1:])).sum(0); n += ok.sum()
    return {c: round(100 * x / n, 1) for c, x in zip(cols, w)}, int(n)


def add(G, f, name, more=()):
    P = pd.read_pickle(f); P["player_id"] = P.player_id.astype(object); n = len(G); G = G.merge(P[K + ["steps", *more]].rename(columns={"steps": name}), on=K, how="left"); assert len(G) == n and G[name].notna().all(), (name, G[name].isna().sum()); return G


if not TEST: print(stamp(__file__))
G, F = E.rows(); G = add(G, os.path.expanduser("~/proj_lab/where/steps.pkl"), "first"); G = add(G, f"{DIR}/steps2.pkl", "two", ("practice", "missed", "since", "snap_drop", "rain", "snow", "breeze", "gale", "cold"))
for n in NO: G = add(G, f"{DIR}/s2_no_{n}.pkl", "no_" + n); assert (G["no_" + n] - G.two).abs().gt(.01).mean() > .2, f"leaving out {n} changes next to nothing: wrong file?"
if TEST: rng = np.random.default_rng(1); G["truth"], G["noise"] = G.ppr * .3 + G.sl * .7, G.sl + rng.normal(0, 3, len(G))
tr, te = G[G.season.isin(E.NEW)].copy(), G[G.season.isin(E.OLD)].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0
for x in (tr, te): x["ep"] = C.curve(tc, x); x["E"] = (x.inc + C.WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl
FE = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW + C.CONS; err = lambda q, c: ((q[c] - q.ppr) ** 2).mean(); miss = lambda q, c: (q[c] - q.ppr).abs().mean()


def mix(name, f, extra=()):
    for x in (tr, te):
        for c in extra: x["gap_" + c] = x[c] - x.sl
    te[name] = (te.E + np.where(h, C.Fit(tr, f + [a for c in extra for a in (c, "gap_" + c)], base="E")(te), 0)).clip(lower=0).values


mix("now", FE); mix("espn", FE + J.NEW)
if TEST:
    mix("t", FE, ["truth"]); mix("z", FE, ["noise"]); a, b = err(te, "t") - err(te, "now"), err(te, "z") - err(te, "now"); print(f"made-up numbers in the mix: one that knows part of the result {a:+.3f} (must pass), Sleeper's plus noise {b:+.3f} (must not)"); assert a < -BAR and b > -BAR; sys.exit()
mix("now+", FE, ["two"]); mix("espn+", FE + J.NEW, ["two"]); own = te[te.has_ours > 0].reset_index(drop=True); POS = C.POS + ["all"]; at = lambda q, p: q if p == "all" else q[q.position == p]
print(f"\n1. By itself, 2018-2021, {len(own)} games our own model has a number for. Average miss in points (our model, first, second, Sleeper), then the better of two startable men higher, in 100")
for p in POS: q = at(own, p); c = ["ours", "first", "two", "sl"]; r, k = pairs(q, c); print(f"  {p:3} ({len(q)}): " + ", ".join(f"{miss(q, x):.2f}" for x in c) + " | " + ", ".join(str(r[x]) for x in c) + f" ({k} pairs)")
d, lo, hi, up, m = J.gap(own, "two", "first"); print(f"  second against first, squared error: {d:+.3f} [95% {lo:+.3f}, {hi:+.3f}], lower in {up} of {m} seasons"); d, lo, hi, up, m = J.gap(own, "two", "sl"); print(f"  second against Sleeper: {d:+.3f} [{lo:+.3f}, {hi:+.3f}], lower in {up} of {m}")
print("\n2. What each idea is worth: the same build without it, squared error (+: worse without it, so it helps). A description, no rule hangs on it")
for n in NO: d, lo, hi, up, m = J.gap(own, "no_" + n, "two"); print(f"  {n:8} {d:+.3f} [{lo:+.3f}, {hi:+.3f}], helps in {m - up} of {m} seasons | " + ", ".join(f"{p} {err(at(own, p), 'no_' + n) - err(at(own, p), 'two'):+.3f}" for p in C.POS))
hurt = (own.practice >= 2) | (own.missed > 0) | (own.snap_drop < -.2); bad = (own[["rain", "snow", "breeze", "gale"]].sum(axis=1) > 0) | (own.cold > 0)
for n, c, w in (("injury", hurt, "limited or no last practice, back from a missed game, or far fewer snaps last time"), ("weather", bad, "rain, snow, wind of 10+ or under 32 degrees")): q = own[c]; print(f"  only the {len(q)} games with {w}: without {n} {err(q, 'no_' + n) - err(q, 'two'):+.3f}; Sleeper's miss {miss(q, 'sl'):.2f}, our model {miss(q, 'ours'):.2f}, second {miss(q, 'two'):.2f}")
print(f"\n3. In the live mix, all {len(te)} games of 2018-2021, squared error (fits on 2022-2025): its number and the gap to Sleeper's as inputs. THE RULE reads the first line")
for c, b in (("now+", "now"), ("espn+", "espn")):
    d, lo, hi, up, m = J.gap(te.reset_index(drop=True), c, b); r = pairs(te, [c, b])[0]; print(f"  {c} against {b} ({err(te, b):.2f}): {d:+.3f} [95% {lo:+.3f}, {hi:+.3f}], lower in {up} of {m} seasons | " + ", ".join(f"{p} {err(at(te, p), c) - err(at(te, p), b):+.3f}" for p in C.POS) + f" | pairs {r[c]} and {r[b]}")
    if c == "now+": ok = d <= -BAR and hi < 0
    else: ok = ok and d < 0
print(f"\n{'PASSES: one look on 2022-2025, with real forecasts, is earned' if ok else 'STOPS HERE: under the line, 2022-2025 stay unread'}")
