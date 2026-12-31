"""Prospects 2.0: the order the tab opens on (points in live_on_b2s.csv) against its old sort and against draft order. plans/order.md, filed with this file before its run.

    python3 order.py [check]      # order.txt, order.json (make_beta_json.py puts it in data/prospects-beta.json). check: the file and made-up orders, nothing about ours is scored
"""
import json, os, sys; CHECK = "check" in sys.argv; HERE = os.path.dirname(os.path.abspath(__file__)); sys.argv = sys.argv[:1]; sys.path[:0] = [os.path.join(HERE, "..", "rookies_v2"), HERE]
import numpy as np, pandas as pd
from nextup import against, pairs
from live_on_b2s import FIRST, LAST, SPEC
T = pd.read_csv(os.path.join(HERE, "live_on_b2s.csv")); T = T[T.yr.between(FIRST, LAST)].reset_index(drop=True); assert (T.status == "finished").all(); T["draft"] = -T.pick; L, OUT, ALL = [], {}, {k: [] for k in ("points", "p_head", "draft")}
def say(s=""): print(s); L.append(s)
def read(g, k): return pairs(np.asarray(g[k], float), g.best_two.values, g.yr.values, np.ones(len(g), bool))
line = lambda x: f"{x['now']:.1%} against {x['was']:.1%}: {100 * (x['now'] - x['was']):+.2f} [{100 * x['lo']:+.2f}, {100 * x['hi']:+.2f}], better in {x['better']} of {x['classes']}"
if CHECK:
    for p, g in T.groupby("pos"):
        q = lambda s: against([read(g.assign(z=s), "z")], [read(g, "draft")], .025)["now"]; r = np.random.default_rng(1); coin = np.mean([q(r.normal(size=len(g))) for _ in range(40)]); moved = np.mean([(c.points.rank() != c.p_head.rank()).mean() for _, c in g.groupby("yr")])
        assert q(g.best_two) == 1 and q(-g.best_two) == 0 and abs(coin - .5) < .05 and g.points.notna().all(), (p, coin); print(f"{p}: {len(g)} players, {g.yr.nunique()} classes; his own future 100%, turned round 0%, a coin {coin:.1%}; {moved:.0%} of rows stand elsewhere than by the odds at the mark; rank tie with draft order {np.mean([c.points.rank().corr(c.draft.rank()) for _, c in g.groupby('yr')]):.2f}")
    sys.exit()
say(f"Pairs of one class in the right order, in 100, counted by the points between them. Classes {FIRST}-{LAST}, each scored by a fit that never saw it; 95% ranges by redrawing classes")
for p in SPEC:
    g = T[T.pos == p].reset_index(drop=True); r = {k: read(g, k) for k in ALL}; [ALL[k].append(r[k]) for k in ALL]; old, dr = against([r["points"]], [r["p_head"]], .025), against([r["points"]], [r["draft"]], .025); f = g.best_two.values >= SPEC[p]["head"] - 1e-9; n = int(f.sum()); top = lambda k: int(f[np.argsort(-g[k].values.astype(float), kind="stable")[:n]].sum())
    def tied(k): s = g[k].values.astype(float); cut = np.sort(s)[::-1][n - 1]; sure, tie = s > cut, s == cut; left = n - int(sure.sum()); h, t = int(f[sure].sum()), int(f[tie].sum()); return [h + max(0, left - (int(tie.sum()) - t)), h + min(left, t)]      # the fewest and the most: two classes can have the same pick at the cut
    OUT[p] = dict(n=len(g), hits=n, old=old, draft=dr, top=dict(ours=top("points"), draft=top("draft"), old=top("p_head"), first=tied("draft"), sure=tied("points"))); assert OUT[p]["top"]["sure"][0] == OUT[p]["top"]["sure"][1], (p, "a tie at our own cut"); say(f"\n{p} ({len(g)} drafted, {n} hits at {SPEC[p]['head']}+)\n  against the old sort   {line(old)}\n  against draft order    {line(dr)}\n  the {n} it had highest: {top('points')} hits; by the old sort {top('p_head')}; the first {n} drafted {' or '.join(map(str, sorted(set(tied('draft')))))}")
a = {k: against(ALL["points"], ALL[k], .025) for k in ("p_head", "draft")}; say(f"\nAll four together\n  against the old sort   {line(a['p_head'])}\n  against draft order    {line(a['draft'])}"); OUT["all"] = dict(old=a["p_head"], draft=a["draft"])
bad = [p for p in SPEC if OUT[p]["old"]["hi"] < 0] + ["all four"] * int(a["p_head"]["now"] < a["p_head"]["was"]); say("\nTHE RULE: " + (f"back to the owner: {', '.join(bad)}" if bad else "each position's list opens on points")); OUT["opens"] = "h" if bad else "x"
json.dump(OUT, open(os.path.join(HERE, "order.json"), "w"), indent=1); open(os.path.join(HERE, "order.txt"), "w").write("\n".join(L) + "\n")
