#!/usr/bin/env python3
"""Lab 61, R42 (PLAN.md): the strategy-tag cut points, after Step 0.

Step 0 (Dec 19): ctags_backtest.py on rebuilt inputs reproduces strategy_tags/cuts_out.txt to the digit (0 differing
lines), with: DynastyProcess history (local clone, its values-players commit log), FantasyPros rest-of-season ranks
(DynastyProcess db_fpecr 'rp' rows, plus db_fpecr_latest at each weekly commit Aug 2025 - Jan 2026), DynastyProcess
db_playerids as of Dec 2 2026, nflverse weekly stats and games, and the site as of Dec 2 2026 (f37eb6b / fd28ea7 /
37deadf all match; 2d3f4a0, from that morning, does not).

The grid (PLAN.md, fixed Dec 13): rank gap 4 / 5 / 6 / 8 per group (QB + TE shipped 5; RB + WR shipped 6), the starter
ranges (CAP) x 0.8 / x 1.2, the young ages (YOUNG and YOUNG_IR) -1 / +1 year. One change at a time against the shipped
rules. Each tag scored at its own horizon as cuts.py: C: tags on rest-of-season points per team game, R: tags (and
dsell) on dynasty value 12 months later (6 months printed beside), against the median Hold player at the same position,
value band and week in the same run. Picked on 2020-2022, scored on 2023-2025.
Pass (PLAN): a variant's 2023-2025 edge beats the shipped one's with a 95% interval by player excluding 0, and the tag
keeps at least 60% of its shipped count. Otherwise the shipped cut stays.
usage: python3 r42_grid.py CTAGS_BACKTEST_PY OUT_TXT   (the backtest's paths already set to the rebuilt inputs)
"""
import importlib.util, sys, numpy as np, pandas as pd
CB, OUT = sys.argv[1:3]
spec = importlib.util.spec_from_file_location("cb", CB); B = importlib.util.module_from_spec(spec); spec.loader.exec_module(B)
rng = np.random.default_rng(42); lines = []; say = lambda t="": (print(t, flush=True), lines.append(str(t)))
SH = dict(TH=dict(B.TH), CAP=dict(B.CAP), YOUNG=dict(B.YOUNG), YOUNG_IR=dict(B.YOUNG_IR))
def build(TH=None, CAP=None, YOUNG=None, YOUNG_IR=None):
    B.TH, B.CAP, B.YOUNG, B.YOUNG_IR = TH or SH["TH"], CAP or SH["CAP"], YOUNG or SH["YOUNG"], YOUNG_IR or SH["YOUNG_IR"]
    fr = [B.outcomes(B.tag_snapshot(y, w)) for y in B.SEASONS for w in B.WEEKS]
    return pd.concat(fr, ignore_index=True)
R = {"cbuy_gap": ("c", "BUY", "Gap at threshold", "ros"), "cbuy_top8": ("c", "BUY", "Top-8 redraft, gap 4-5", "ros"),
     "cbuy_top12": ("c", "BUY", "Top-12 redraft, dynasty 16+", "ros"), "csell_ir": ("c", "SELL", "IR / out long-term", "ros"),
     "csell_gap": ("c", "SELL", "Healthy, dynasty ahead of redraft", "ros"), "rbuy_ir": ("r", "BUY", "IR star dip", "v12"),
     "rsell_age": ("r", "SELL", "Age cliff", "v12"), "rsell_gap": ("r", "SELL", "Older win-now gap", "v12"), "rsell_gate": ("r", "SELL", "Failed quality gate", "v12")}
COL = {"ros": ("ros_ptg", "c"), "v12": ("v12", "r"), "v6": ("v6", "r")}
HREF = None   # (Dec 19, after the first grid run) the Hold medians come from the SHIPPED rules' run for every variant.
# The first run let each variant's own Hold group set its baseline, so a variant that tagged exactly the same players
# could "win" only because its Hold group changed (rsell_age at gap RB+WR 4, csell_ir at starter range x0.8: same n).
def edges(d, tag, met):
    a, t, w, _ = R[tag]; col, hc = COL[met]
    ref = HREF if HREF is not None else d
    h = ref[ref[hc] == "HOLD"].groupby(["pos", "band", "week"])[col].median()
    base = np.asarray(d.set_index(["pos", "band", "week"]).index.map(lambda k: h.get(k, np.nan)))
    m = (d[a] == t) & (d["why" + a.upper()] == w)
    x = d[m].assign(e=(d[col] - base)[m]); x = x[x.e.notna()]
    sgn = 1 if t == "BUY" else -1
    return x.assign(s=sgn * x.e)   # s > 0 = the tag was right on average
def mean_edge(x): return x.s.mean() if len(x) else np.nan
def diff_ci(xv, xs):
    ids = np.array(sorted(set(xv.fid) | set(xs.fid))); gv, gs = xv.groupby("fid").s.agg(["sum", "count"]), xs.groupby("fid").s.agg(["sum", "count"])
    V = gv.reindex(ids).fillna(0).values; S = gs.reindex(ids).fillna(0).values; out = []
    for _ in range(2000):
        i = rng.integers(0, len(ids), len(ids)); v, s = V[i].sum(0), S[i].sum(0)
        if v[1] and s[1]: out.append(v[0] / v[1] - s[0] / s[1])
    return np.percentile(out, [2.5, 97.5])
VARS = {"shipped": {}}
for g, ps in (("QB+TE", ("QB", "TE")), ("RB+WR", ("RB", "WR"))):
    for v in (4, 5, 6, 8):
        if v == SH["TH"][ps[0]]: continue
        VARS[f"gap {g} {v}"] = {"TH": {**SH["TH"], **{p: v for p in ps}}}
for f in (0.8, 1.2): VARS[f"starter range x{f}"] = {"CAP": {p: round(c * f) for p, c in SH["CAP"].items()}}
for dlt in (-1, 1): VARS[f"young age {dlt:+d}"] = {"YOUNG": {p: a + dlt for p, a in SH["YOUNG"].items()}, "YOUNG_IR": {p: a + dlt for p, a in SH["YOUNG_IR"].items()}}
D = {k: build(**v) for k, v in VARS.items()}
HREF = D["shipped"]
say(f"# Lab 61 R42 grid (r42_grid.py), 2020-2025 Weeks 5 / 9 / 12, superflex; picked on 2020-2022, scored on 2023-2025. Variants: {len(VARS) - 1}")
say(f"shipped rules: gap {SH['TH']}, starter ranges {SH['CAP']}, young {SH['YOUNG']}, young IR {SH['YOUNG_IR']}")
order = sorted(R, key=lambda t: -len(edges(D["shipped"], t, R[t][3])))
for tag in order:
    met = R[tag][3]; xs = edges(D["shipped"], tag, met); xs_p, xs_t = xs[xs.season <= 2022], xs[xs.season >= 2023]
    say(f"\n## {tag} ({met}; shipped n {len(xs)}, 2020-22 edge {100 * mean_edge(xs_p) if met != 'ros' else mean_edge(xs_p):+.2f}, 2023-25 {100 * mean_edge(xs_t) if met != 'ros' else mean_edge(xs_t):+.2f})")
    sc = 100 if met != "ros" else 1
    for k in VARS:
        if k == "shipped": continue
        xv = edges(D[k], tag, met)
        if len(xv) == len(xs) and np.allclose(sorted(xv.s), sorted(xs.s)): continue   # the variant doesn't touch this tag
        xv_p, xv_t = xv[xv.season <= 2022], xv[xv.season >= 2023]
        pick = mean_edge(xv_p) > mean_edge(xs_p)
        lo, hi = diff_ci(xv_t, xs_t) if len(xv_t) and len(xs_t) else (np.nan, np.nan)
        keep = len(xv) / max(len(xs), 1); ok = pick and lo > 0 and keep >= 0.60
        say(f"  {k:20} n {len(xv):5d} ({keep:4.0%} of shipped)  2020-22 {sc * mean_edge(xv_p):+6.2f} {'(picked)' if pick else '        '}  2023-25 {sc * mean_edge(xv_t):+6.2f}  "
            f"vs shipped {sc * (mean_edge(xv_t) - mean_edge(xs_t)):+6.2f} [{sc * lo:+.2f}, {sc * hi:+.2f}] -> {'CHANGE' if ok else 'keep'}")
open(OUT, "w").write("\n".join(lines) + "\n")
