"""J138: does the first week's projection say something the draft price and the guide's call don't (PLAN.md)? Redraft, picks 1-200, summers 2018-2026, results Weeks 1-15.

    P=~/draft_lab/venv/bin/python
    $P -W ignore lab.py --count        # how many men have a number, what it goes with; no results
    $P -W ignore lab.py --selftest     # made-up and dealt numbers only
    $P -W ignore lab.py > out/run.txt  # the one run
"""
import importlib.util, os, sys
import numpy as np, pandas as pd
HERE = os.path.dirname(os.path.abspath(__file__)); BT = os.path.dirname(HERE); sys.path[:0] = [BT, os.path.join(BT, "draft_guide")]
from stamp import stamp
s = importlib.util.spec_from_file_location("signals_lab", os.path.join(BT, "guide_signals", "lab.py")); G = importlib.util.module_from_spec(s); s.loader.exec_module(G); F, POS = G.F, G.POS
RAW = os.path.expanduser(os.environ.get("RAW_DIR", "~/dec22_raw")); INJ = os.path.expanduser("~/more_raw/injuries_{}.csv")
YEARS = range(2018, 2027)      # Sleeper's weekly projections start in 2018
GRADED = range(2021, 2027)     # part 2: the experts' June lists start in 2020, so 2020 is the first summer to learn from
NEED, NEED2 = 7, 5             # summers on the same side: 7 of 9 in part 1, 5 of 6 in part 2
AL = .025                      # two parts, so each range is 97.5%
PULL = 200.                    # part 2: ridge on the two weights (both signs in standard deviations), N298's ridge for a sign; not fitted


def week_one():
    """{(season, gsis): Sleeper's projected points for Week 1, points per reception, the last number before kickoff}"""
    d = pd.read_pickle(os.path.join(RAW, "sleeper_all.pkl")); d = d[(d.week == 1) & d.season.isin(YEARS)]; ids = pd.read_csv(os.path.join(RAW, "db_playerids.csv"), dtype=str); g = {a: b for a, b in zip(ids.sleeper_id, ids.gsis_id) if isinstance(a, str) and isinstance(b, str) and "NA" not in (a, b)}
    return {(int(y), g[str(i)]): float(v) for y, i, v in zip(d.season, d.sid, d.s_pts_ppr) if str(i) in g and v == v}


def listed():
    """{(season, gsis)} on Week 1's injury report, whatever it said"""
    out = set()
    for y in YEARS:
        p = INJ.format(y)
        if not os.path.exists(p): continue
        d = pd.read_csv(p, low_memory=False); d = d[(d.week == 1) & (d.game_type == "REG")]; out |= {(y, i) for i in d.gsis_id.dropna()}
    return out


def key(r): return r.get("gsis") or r.get("id")
def add(rows, W, hurt):
    """r['first']: his Week 1 number against what his position at his price is given that season, in standard deviations; None without a number"""
    for y in YEARS:
        for p in POS:
            t = [r for r in rows if r["season"] == y and r["pos"] == p]
            for r in t: r["w1"] = W.get((y, key(r))); r["listed"] = (y, key(r)) in hurt; r["first"] = None
            q = [r for r in t if r["w1"] is not None and r["w1"] > 0]
            if len(q) < 8: continue
            x, v = np.log([r["adp"] for r in q]), np.array([r["w1"] for r in q]); e = v - np.polyval(np.polyfit(x, v, 2), x)
            for r, z in zip(q, e / e.std()): r["first"] = float(np.clip(z, -3, 3))
    return rows


def load():
    rows, ok = G.load(); W, hurt = week_one(), listed(); add(ok, W, hurt); return [r for r in ok if r["season"] in YEARS], W, hurt


def count(ok):
    print(stamp(__file__)); print("men with a Week 1 number, by summer and position; no result read")
    for y in YEARS: t = [r for r in ok if r["season"] == y]; print(" ", y, len(t), " ".join(f"{p} {sum(r['first'] is not None for r in t if r['pos'] == p)}/{sum(r['pos'] == p for r in t)}" for p in POS), "on the Week 1 injury report", sum(r["listed"] for r in t))
    q = [r for r in ok if r["first"] is not None]; c = lambda k: np.corrcoef([r["first"] for r in q if r.get(k) is not None], [r[k] for r in q if r.get(k) is not None])[0, 1]
    print("  goes with: the guide's call", round(c("earlier"), 3), "| the experts' summer move", round(c("rise"), 3)); print("  the gap to what his price is given, points:", np.round(np.percentile([abs(r["first"]) for r in q], [50, 90]), 2))


left = lambda r: r["vs_price_ppr"] - r["earlier"]      # what the price and today's call missed, points a week
def part1(ok, say, years=YEARS, key="first"):
    d = [F.season_corr([dict(r, left=left(r)) for r in ok if r["season"] == y and r[key] is not None], key, "left") for y in years]; lo, hi = G.rng(d, AL); up = sum(x > 0 for x in d)
    e = [F.season_corr([dict(r, left=left(r)) for r in ok if r["season"] == y and r[key] is not None and not r["listed"]], key, "left") for y in years if y != 2026]      # 2026 has no injury report on this Mac's shelf of them
    say("  by summer: " + " ".join(f"{y} {x:+.3f}" for y, x in zip(years, d)))
    return {f"1 says something beyond the price and the call: {np.mean(d):+.3f} [97.5% {lo:+.3f}, {hi:+.3f}]": lo > 0, f"2 that way in {NEED} or more of {len(d)} summers ({up})": up >= NEED, f"3 still there without the men on Week 1's injury report: {np.mean(e):+.3f}": np.mean(e) >= .5 * np.mean(d)}, d


def both(r): return np.array([r["first"] or 0., (r.get("rise") or 0.) / r["rise_sd"]])
def joined(ok):
    """r['joined']: today's call plus the two signs, weighed on the summers before (2020 on)"""
    sd = np.std([r["rise"] for r in ok if r.get("rise") is not None]); [r.__setitem__("rise_sd", sd) for r in ok]; W = {}
    for y in GRADED:
        q = [r for r in ok if 2020 <= r["season"] < y]; X, v = np.array([both(r) for r in q]), np.array([left(r) for r in q]); W[y] = np.linalg.solve(X.T @ X + PULL * np.eye(2), X.T @ (v - v.mean()))
        for r in ok:
            if r["season"] == y: r["joined"] = r["earlier"] + float(both(r) @ W[y])
    return W


def lists(t, c):
    """the tab's own lists (rounds 1-5 and 6-10, the top and bottom fifth) by call c: how many came out right, of how many"""
    good = n = 0
    for _, lo, hi in F.POOLS:
        pool = sorted((r for r in t if lo < r["adp"] <= hi), key=lambda r: -r[c]); k = round(len(pool) * F.LIST_SHARE); a, b = [r for r in pool[:k] if r[c] > 0], [r for r in pool[-k:] if r[c] < 0]
        good += sum(r["vs_price_ppr"] > 0 for r in a) + sum(r["vs_price_ppr"] < 0 for r in b); n += len(a) + len(b)
    return good, n


def part2(ok, say):
    W = joined(ok); S = {y: [r for r in ok if r["season"] == y] for y in GRADED}; now, new = ([F.season_corr(S[y], c, "vs_price_ppr") for y in GRADED] for c in ("earlier", "joined")); d = np.array(new) - np.array(now); lo, hi = G.rng(d, AL); up = int((d > 0).sum())
    a, b = (np.sum([lists(S[y], c) for y in GRADED], 0) for c in ("earlier", "joined"))
    say("  by summer, now to new: " + " ".join(f"{y} {x:+.3f} to {z:+.3f}" for y, x, z in zip(GRADED, now, new))); say("  weights (first week, summer move), points a week for a standard deviation: " + " ".join(f"{y} {w[0]:.2f}/{w[1]:.2f}" for y, w in W.items()))
    return {f"1 the call lines up better with the results: {np.mean(now):+.3f} to {np.mean(new):+.3f}, {d.mean():+.3f} [97.5% {lo:+.3f}, {hi:+.3f}]": lo > 0, f"2 in {NEED2} or more of {len(d)} summers ({up})": up >= NEED2, f"3 Targets and Avoids right at least as often: {a[0]} of {a[1]} ({a[0] / a[1]:.1%}) to {b[0]} of {b[1]} ({b[0] / b[1]:.1%})": b[0] / b[1] >= a[0] / a[1]}, d


def made(ok, e, seed, rise):
    """dealt first-week numbers and summer moves (to men of the same summer, position and price range), e points a week of each put in the results; rise: what the summer move is worth"""
    g = np.random.default_rng(seed); q = [dict(r) for r in ok]; sd = np.std([r["rise"] for r in q if r.get("rise") is not None])
    for grp in F.swap_groups(q):
        for k in ("first", "rise"): v = [r.get(k) for r in grp]; o = g.permutation(len(grp)); [r.__setitem__(k, v[i]) for r, i in zip(grp, o)]
    for r in q: r["vs_price_ppr"] += e * (r["first"] or 0.) + rise * (r["rise"] or 0.) / sd if r.get("rise") is not None else e * (r["first"] or 0.)
    return q


quiet = lambda *a, **k: None
def selftest(ok, n=200):
    print(stamp(__file__)); bad = 0
    def check(c, w): nonlocal bad; bad += not c; print("  ok   " if c else "  FAIL ", w)
    r = [x for x in ok if x["first"] is not None]; m = [abs(np.mean([x["first"] for x in r if x["season"] == y and x["pos"] == p])) for y in YEARS for p in POS]; check(max(m) < .2, f"the sign is centred at every position every summer (worst {max(m):.2f})")
    q = [dict(x) for x in ok]; [x.__setitem__("vs_price_ppr", 99.) for x in q if x["season"] == 2026]; W, V = joined([dict(x) for x in ok]), joined(q); check(all(np.allclose(W[y], V[y]) for y in GRADED), "2026's results change no weight"); [x.__setitem__("vs_price_ppr", 99.) for x in q if x["season"] == 2024 and x["pos"] == "RB"]; V = joined(q); check(np.allclose(W[2024], V[2024]) and not np.allclose(W[2025], V[2025]), "2024's results move 2025's weights and not 2024's")
    q = add([dict(x) for x in ok], {k: v for k, v in WEEK.items() if k[0] != 2022}, HURT); check(all(x["first"] is None for x in q if x["season"] == 2022), "a summer without numbers gives no sign, not a zero sign")
    for e, u in ((0., 0.), (.2, 0.), (.3, 0.), (.5, 0.)):
        o = [part1(made(ok, e, i, u), quiet)[0] for i in range(n)]; print(f"  part 1, {e} points a week for a standard deviation: every rule {np.mean([all(x.values()) for x in o]):.0%}; rule by rule " + ", ".join(f"{np.mean([list(x.values())[k] for x in o]):.0%}" for k in range(3)), flush=True)
    for e, u in ((0., 0.), (.2, .2), (.3, .3), (.5, .5)):
        o = [part2(made(ok, e, i, u), quiet) for i in range(n)]; print(f"  part 2, {e} points a week for each of the two signs: every rule {np.mean([all(x[0].values()) for x in o]):.0%}; rule by rule " + ", ".join(f"{np.mean([list(x[0].values())[k] for x in o]):.0%}" for k in range(3)) + f"; middle gain {np.median([x[1].mean() for x in o]):+.3f}", flush=True)
    print("all checks hold" if not bad else f"{bad} FAILED"); sys.exit(bad > 0)


def run(ok):
    print(stamp(__file__)); print(f"picks 1-200, {len(ok)} men, summers {YEARS[0]}-{YEARS[-1]}, results Weeks 1-15, PPR, against what his position at his price gave"); V = {}
    print("\nPART 1. What the first week's number says beyond the price and today's call (correlation within position)"); V["1"] = part1(ok, print)[0]
    for n, f in (("well over what his price is given (1 standard deviation or more)", lambda x: x >= 1), ("in between", lambda x: -1 < x < 1), ("well under", lambda x: x <= -1)): q = [r for r in ok if r["first"] is not None and f(r["first"])]; print(f"  {n}: {len(q)} men, {np.mean([r['vs_price_ppr'] for r in q]):+.2f} a week against the price, beat it {np.mean([r['vs_price_ppr'] > 0 for r in q]):.1%}, flopped {np.mean([G.flop(r) for r in q]):.1%}")
    for p in POS: d = [F.season_corr([dict(r, left=left(r)) for r in ok if r["season"] == y and r["pos"] == p and r["first"] is not None], "first", "left") for y in YEARS]; print(f"  {p} alone: {np.mean(d):+.3f}, {sum(x > 0 for x in d)} of {len(d)}")
    q = [r for r in ok if r["first"] is None]; print(f"  no number: {len(q)} men, {np.mean([r['vs_price_ppr'] for r in q]):+.2f} a week against the price (they get no sign)")
    print("\nPART 2. Both signs in the call, weighed on the summers before"); V["2"] = part2(ok, print)[0]
    print("\nTHE RULES")
    for k, R in V.items(): print(f"part {k}: {'PASSES' if all(R.values()) else 'DOES NOT PASS'}"); [print(f"  {a}: {'holds' if b else 'FAILS'}") for a, b in R.items()]


if __name__ == "__main__":
    ok, WEEK, HURT = load()
    if "--count" in sys.argv: count(ok)
    elif "--selftest" in sys.argv: selftest(ok, int(sys.argv[-1]) if sys.argv[-1].isdigit() else 200)
    else: run(ok)
