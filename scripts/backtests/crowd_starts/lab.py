#!/usr/bin/env python3
"""J139 (PLAN.md): the share of public leagues that start a player, as one more source in the live weekly number (S4: our model, Sleeper, the experts' consensus and team context).
usage: SL=~/proj_lab/sl REPO=~/proj_lab/repo RAW_DIR=~/dec22_raw LAB_DIR=~/dec22_lab ESPN_DIR=~/more_raw/espn STARTS=~/proj_lab/crowd/starts.json python3 lab.py {--check | --selftest | --run}
--check: how many leagues, how steady the shares are between two halves of them; no result is read. --selftest: made-up shares only. --run: once. Never reads 2026."""
import importlib.util, json, os, sys
HERE = os.path.dirname(os.path.abspath(__file__)); ARGS = sys.argv[1:]; sys.path[:0] = [os.path.join(HERE, "..", "proj_dec28"), os.path.join(HERE, "..")]; sys.argv = ["x", "x"]
from stamp import stamp                     # noqa: E402
import numpy as np, pandas as pd            # noqa: E402,E401
from sklearn.isotonic import IsotonicRegression   # noqa: E402
s = importlib.util.spec_from_file_location("third", os.path.join(HERE, "..", "third_source", "lab.py")); T = importlib.util.module_from_spec(s); s.loader.exec_module(T); C = T.C
NEW = ["cw", "cwgap", "has_cw"]; YEARS = T.YEARS
LEAST = 50                                  # leagues read in a week for its shares to count
AL = .05 / 3 / 2                            # one tail: the third look tonight at the weekly number on these seasons (J24, J137), so 98.3% ranges


def starts():
    """share of leagues with somebody starting him, by season, week and player (gsis id); a quarterback's is the average of one-QB and superflex leagues"""
    D = json.load(open(os.path.expanduser(os.environ["STARTS"]))); I = pd.read_csv(os.path.join(os.path.expanduser(os.environ["RAW_DIR"]), "db_playerids.csv"), dtype=str); g = {a: b for a, b in zip(I.sleeper_id, I.gsis_id) if isinstance(a, str) and isinstance(b, str) and "NA" not in (a, b)}
    n, c = {}, {}
    for y, w, k, h, m, on in D:
        for key in ((y, w, k, h), (y, w, k, "all")):
            n[key] = n.get(key, 0) + m; d = c.setdefault(key, {})
            for p, v in on.items():
                if p in g: d[g[p]] = d.get(g[p], 0) + v
    return n, c


def put(G, n, c, h="all"):
    """G['sh']: his share that week (0 when no league read started him); missing in a week with too few leagues"""
    G = G.copy(); one = [n.get((y, w, "one", h), 0) for y, w in zip(G.season, G.week)]; sf = [n.get((y, w, "sf", h), 0) for y, w in zip(G.season, G.week)]; least = LEAST if h == "all" else LEAST / 2
    a = np.array([c[y, w, "one", h].get(p, 0) / m if m >= least else np.nan for y, w, p, m in zip(G.season, G.week, G.player_id, one)]); b = np.array([c[y, w, "sf", h].get(p, 0) / m if m >= least / 3 else np.nan for y, w, p, m in zip(G.season, G.week, G.player_id, sf)])
    G["sh"] = np.where((G.position == "QB") & ~np.isnan(b), (a + b) / 2, a); return G


def points(tr, x):
    """what such a share has been worth at his position in the seasons before: a line that can only rise"""
    out = pd.Series(np.nan, index=x.index)
    for p in C.POS: t = tr[(tr.position == p) & tr.sh.notna()]; m = (x.position == p) & x.sh.notna(); out[m] = IsotonicRegression(out_of_bounds="clip").fit(t.sh, t.ppr).predict(x.sh[m])
    return out


def season(G, S, F, espn=False):
    """the live number and the same with the share's three columns beside the others, as J24 did for ESPN; the base both correct is the same. espn: ESPN's three on both sides"""
    FE = ["sl", "oursf", "gap", "has_ours"] + C.LINE + F + C.TC.NEW + C.CONS + (T.NEW if espn else []); tr, te = G[G.season < S].copy(), G[G.season == S].copy(); tc = tr[tr.season >= 2020]; h = te.has_ours > 0; cu = tr.copy()
    for x in (tr, te): x["ep"] = C.curve(tc, x); x["E"] = (x.inc + C.WE * (x.ep - x.inc)).fillna(x.inc); x["epgap"] = x.ep - x.sl; v = points(cu, x); x["has_cw"] = v.notna() * 1.; x["cw"] = v.fillna(x.sl); x["cwgap"] = x.cw - x.sl
    for k, f in (("now", FE), ("new", FE + NEW)): te[k] = (te.E + np.where(h, C.Fit(tr, f, base="E")(te), 0)).clip(lower=0).values
    return te
def graded(G, F, espn=False): return pd.concat([season(G, S, F, espn) for S in YEARS]).reset_index(drop=True)


def tagged():
    q = []
    for y in YEARS: d = pd.read_csv(os.path.expanduser(f"~/more_raw/injuries_{y}.csv"), low_memory=False); d = d[(d.game_type == "REG") & d.report_status.notna()]; q += [(y, w, i) for w, i in zip(d.week, d.gsis_id)]
    return set(q)


def verdict(R, say=print):
    d, lo, hi, up, n = T.gap(R, "new", "now", AL); pa, pb, k = T.pairs(R, "new", "now"); bad = []
    say(f"all four ({len(R)} games): squared error {((R.now - R.ppr) ** 2).mean():.2f} to {((R.new - R.ppr) ** 2).mean():.2f}, {d:+.3f} [98.3% {lo:+.3f}, {hi:+.3f}], lower in {up} of {n} seasons; close calls right {pb:.2f} to {pa:.2f} in 100 ({k})")
    for p in C.POS: q = R[R.position == p].reset_index(drop=True); e, l, u, s, m = T.gap(q, "new", "now"); a, b, _ = T.pairs(q, "new", "now"); bad.append(l > 0); say(f"  {p} ({len(q)}): {e:+.3f} [95% {l:+.3f}, {u:+.3f}], {s} of {m}; close calls {b:.2f} to {a:.2f}; points off {(q.now - q.ppr).abs().mean():.3f} to {(q.new - q.ppr).abs().mean():.3f}")
    t = tagged(); q = R[[x not in t for x in zip(R.season, R.week, R.player_id)]].reset_index(drop=True); e, l, u, s, m = T.gap(q, "new", "now"); say(f"  men with no tag on the injury report ({len(q)}): {e:+.3f} [95% {l:+.3f}, {u:+.3f}], {s} of {m}")
    r = dict(closer=hi < 0, seasons=up >= 3, calls=pa >= pb, position=not any(bad), untagged=u < 0); say("  " + ", ".join(f"{a} {'yes' if b else 'NO'}" for a, b in r.items())); return all(r.values())


if __name__ == "__main__":
    print(stamp(__file__)); G, F = T.rows(); G = T.mended(G)
    if ARGS[0] == "--selftest":
        r = np.random.default_rng(139); G0 = G
        for nm, w in (("no news", 0.), ("a little news", .04), ("half that", .02)):      # made-up shares from Sleeper's number with noise (two points), or from a number that much of the way to what happened; from 2019, as the real ones
            z = G0.sl + w * (G0.ppr - G0.sl) + r.normal(0, 2, len(G0)); m = G0.groupby("position").sl.transform(lambda x: x.quantile(.85)); H = G0.assign(sh=(1 / (1 + np.exp(-(z - m) / 2.5))).round(3).where(G0.season >= 2019)); R = graded(H, F); print(f"-- made-up shares, {nm}"); ok = verdict(R); assert ok == (nm != "no news") or nm == "half that", nm
        R0 = pd.read_pickle(os.path.expanduser("~/proj_lab/where/R.pkl")); k = ["season", "week", "player_id"]; a, b = R.sort_values(k), R0.sort_values(k); assert len(a) == len(b) and np.abs(a.now.values - b.S4.values).max() < 1e-9; print("the number without the shares is the live form's, to the digit"); sys.exit()
    n, c = starts(); G = put(G, n, c)
    if ARGS[0] == "--check":
        print("leagues read a week (one QB, superflex; the middle week), and what the shares look like; no result is read")
        for y in range(2019, 2026): print(f"  {y}: " + ", ".join(f"{k} {int(np.median([n.get((y, w, k, 'all'), 0) for w in range(1, 17)]))}" for k in ("one", "sf")) + f"; rows with a share {G[G.season == y].sh.notna().mean():.0%}; started somewhere {(G[G.season == y].sh > 0).mean():.0%}")
        a, b = put(G, n, c, 0).sh, put(G, n, c, 1).sh; m = a.notna() & b.notna(); print(f"  one half of the leagues against the other: correlation {a[m].corr(b[m]):.3f}, {(a[m] - b[m]).abs().mean():.3f} apart"); q = G[G.sh.notna()]; [print(f"  {p}: share goes with Sleeper's number {q[q.position == p].sh.corr(q[q.position == p].sl, method='spearman'):.3f} (ranks); 10 in 100, half and 90 in 100 of men are under " + ", ".join(f"{v:.2f}" for v in q[q.position == p].sh.quantile([.1, .5, .9]))) for p in C.POS]; sys.exit()
    assert ARGS[0] == "--run"; R = graded(G, F); assert (np.abs(R.new - R.now) > 1e-9).any(); print("PART 1. Against the live number. 2022-2025, each season by fits on the ones before it (2018 on; shares from 2019); games a man played with a Sleeper number\n"); ok = verdict(R); print("\nPART 1: " + ("PASS" if ok else "no pass"))
    R.to_pickle(os.path.expanduser("~/proj_lab/crowd/R.pkl"))
    if ok: E = graded(G, F, True); print("\nPART 2. With ESPN's three columns on both sides (a week ESPN's file has no numbers for is no number)\n"); two = verdict(E); print("\nPART 2: " + ("PASS" if two else "no pass"))
