#!/usr/bin/env python3
"""A build of its own for each position (PLAN.md): which form each position takes, picked on 2016-2019 by itself; then that number on 2018-2021 beside J165's, our own model's and Sleeper's; then in the live mix, in place of our own model (swap) and beside it (add).
2022-2025 are only fitted on; 2026 isn't read.
usage: (third_source/lab.py's folders) python3 read3.py FOLDER [--selftest]      FOLDER holds p3_<POS>_<form>.pkl of position.py and J165's steps2.pkl"""
import importlib.util, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); DIR = sys.argv[1]; TEST = "--selftest" in sys.argv; sys.argv = ["lab.py", "--none"]; sys.path[:0] = [os.path.join(HERE, "..")]
import numpy as np, pandas as pd            # noqa: E402,E401
from stamp import stamp                     # noqa: E402
s_ = importlib.util.spec_from_file_location("j153", os.path.join(HERE, "..", "espn_lines", "lab.py")); E = importlib.util.module_from_spec(s_); s_.loader.exec_module(E)
C, J = E.C, E.J; K = ["season", "week", "player_id"]; POOL = {"QB": 18, "RB": 36, "WR": 48, "TE": 18}; FORMS = {"own": "", "own, defenses": "adj", "own, line": "lin", "own, both": "adjlin"}; BAR, AL = 0.03, .0125      # two forms in the mix: 97.5% each


def pairs(d, cols):
    """J164's: two startable men at a position in a week, how often each number has the better one higher"""
    w, n = 0, 0
    for (_, _, p), g in d.groupby(["season", "week", "position"]):
        r = np.column_stack([g[c].rank(ascending=False, method="first") for c in cols]); a = g[(r <= POOL[p]).any(axis=1)][cols + ["ppr"]].to_numpy(float); i, j = np.triu_indices(len(a), 1); D = a[i] - a[j]; ok = (D != 0).all(axis=1); w = w + (np.sign(D[ok][:, :-1]) == np.sign(D[ok][:, -1:])).sum(0); n += ok.sum()
    return {c: round(100 * x / n, 1) for c, x in zip(cols, w)}, int(n)


if not TEST: print(stamp(__file__))
Z = pd.read_pickle(f"{DIR}/steps2.pkl")[K + ["position", "ppr", "steps"]].rename(columns={"steps": "together"}); Z["player_id"] = Z.player_id.astype(object)
for f, x in FORMS.items():
    q = pd.concat([pd.read_pickle(f"{DIR}/p3_{p}_{x}.pkl")[K + ["steps"]] for p in C.POS]).rename(columns={"steps": f}); q["player_id"] = q.player_id.astype(object); n = len(Z); Z = Z.merge(q, on=K, how="left"); assert len(Z) == n and Z[f].notna().all(); assert (Z[f] - Z.together).abs().gt(.05).mean() > .5
Z["half"] = (Z.together + Z["own, line"]) / 2; err = lambda q, c: ((q[c] - q.ppr) ** 2).mean(); miss = lambda q, c: (q[c] - q.ppr).abs().mean(); ALL = ["together", *FORMS, "half"]; pick = {}; Z["new"] = np.nan
if not TEST: print("\n1. Squared error by itself on 2016-2019 (every man who played), by form; the lowest is taken")
for p in C.POS: m = Z.position == p; q = Z[m & (Z.season <= 2019)]; e = {c: err(q, c) for c in ALL}; pick[p] = min(e, key=e.get); Z.loc[m, "new"] = Z.loc[m, pick[p]]; TEST or print(f"  {p} ({len(q)}): " + ", ".join(f"{c} {v:.2f}" for c, v in e.items()) + f"  -> {pick[p]}")
G, F = E.rows(); n = len(G); G = G.merge(Z[K + ["new", *ALL]], on=K, how="left"); assert len(G) == n and G.new.notna().all(), G.new.isna().sum()
if TEST: rng = np.random.default_rng(1); G["truth"], G["noise"] = G.ppr * .3 + G.sl * .7, G.sl + rng.normal(0, 3, len(G))
FE = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW + C.CONS


def mix(c, how, espn=False):
    """the live form, fitted on 2022-2025 and asked of 2018-2021. swap: c stands where our own model stood, in the blend and in the inputs (r2_last2's way); add: c and its gap to Sleeper's are two more inputs"""
    H = G.copy(); f = FE + (J.NEW if espn else [])
    if how == "swap": H["oursf"] = np.where(H.inpool, H[c], H.sl); H["gap"] = H.oursf - H.sl; H["inc"] = H.sl + H.w * H.gap
    if how == "add": H["x_"], H["xg_"] = H[c], H[c] - H.sl; f = f + ["x_", "xg_"]
    tr, te = H[H.season.isin(E.NEW)].copy(), H[H.season.isin(E.OLD)].copy(); tc = tr[tr.season >= 2020]
    for x in (tr, te): x["ep"] = C.curve(tc, x); x["E"] = (x.inc + C.WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl
    return (te.E + np.where(te.has_ours > 0, C.Fit(tr, f, base="E")(te), 0)).clip(lower=0).values


T = G[G.season.isin(E.OLD)].copy().reset_index(drop=True); T["now"] = mix(None, None)
if TEST:
    for how in ("swap", "add"):
        for c in ("truth", "noise"): T["z"] = mix(c, how); g = err(T, "z") - err(T, "now"); print(f"{how}, {c}: {g:+.3f}"); assert (g < -BAR) == (c == "truth")
    sys.exit()
own = T[T.has_ours > 0].reset_index(drop=True); at = lambda q, p: q if p == "all" else q[q.position == p]; c = ["ours", "together", "new", "sl"]
print(f"\n2. By itself, 2018-2021, {len(own)} games our own model has a number for. Average miss (our model, J165's, by position, Sleeper), then the better of two startable men higher, in 100")
for p in C.POS + ["all"]: q = at(own, p); r, k = pairs(q, c); print(f"  {p:3} ({len(q)}): " + ", ".join(f"{miss(q, x):.2f}" for x in c) + " | " + ", ".join(str(r[x]) for x in c) + f" ({k} pairs) | squared error " + ", ".join(f"{err(q, x):.2f}" for x in c))
for b in ("together", "ours", "sl"): d, lo, hi, up, m = J.gap(own, "new", b); print(f"  by position against {b}: {d:+.3f} [95% {lo:+.3f}, {hi:+.3f}], lower in {up} of {m} seasons")
print("  by season, squared error: " + "; ".join(f"{s} " + ", ".join(f"{err(q, x):.2f}" for x in c) for s, q in own.groupby("season")))
T["espn"] = mix(None, None, True); won = []
print(f"\n3. In the live mix, all {len(T)} games of 2018-2021 (fits on 2022-2025; now {err(T, 'now'):.2f}, with ESPN in {err(T, 'espn'):.2f}). THE RULE reads swap and add")
for how in ("swap", "add"):
    T["a"], T["b"] = mix("new", how), mix("new", how, True); d, lo, hi, up, m = J.gap(T, "a", "now", AL); e, l2, h2, u2, _ = J.gap(T, "b", "espn", AL); r = pairs(T, ["a", "now", "b", "espn"])[0]; ok = d <= -BAR and hi < 0 and e < 0; won.append(ok)
    print(f"  {how}: {d:+.3f} [97.5% {lo:+.3f}, {hi:+.3f}], lower in {up} of {m} | " + ", ".join(f"{p} {err(at(T, p), 'a') - err(at(T, p), 'now'):+.3f}" for p in C.POS) + f" | with ESPN in {e:+.3f} [{l2:+.3f}, {h2:+.3f}], {u2} of {m} | pairs {r['a']} for {r['now']}, with ESPN {r['b']} for {r['espn']} -> {'clears the line' if ok else 'under the line'}")
T["old"] = mix("together", "swap"); print(f"  J165's number swapped in, for comparison: {err(T, 'old') - err(T, 'now'):+.3f}; our own model taken out with nothing in its place: {err(T.assign(z=mix('sl', 'swap')), 'z') - err(T, 'now'):+.3f}")
print(f"\n{'PASSES: one look on 2022-2025 is earned' if any(won) else 'STOPS HERE: 2022-2025 stay unread'}")
