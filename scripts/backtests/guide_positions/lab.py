"""J91: each position by itself, for the draft guide (PLAN.md). What each part of the draft has bought, what waiting costs, why early picks flop, and how the tab's calls have done, for QB, RB, WR and TE.

    P=~/draft_lab/venv/bin/python
    $P -W ignore lab.py --selftest     # made-up calls and results, broken input, the tab's own record rebuilt
    $P -W ignore lab.py --power        # made-up results: how often a dead position is seen
    $P -W ignore lab.py --run          # once: out/lab.txt

J87's rows (redraft, picks 1-200, 2012-2026, Weeks 1-15, PPR). Prints totals only, never a player's result.
"""
import json, os, sys
import numpy as np
from scipy.stats import t as student
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, os.path.join(HERE, "..", "draft_guide"))
import bench; from bench import F, POS, STATS
import preseason as P
SEASONS, GRADED = range(2012, 2027), range(2016, 2027)      # prices from 2012; the calls graded from 2016, as the tab's record
BANDS = (("rounds 1-2", 0, 24), ("rounds 3-4", 24, 48), ("rounds 5-7", 48, 84), ("rounds 8-10", 84, 120), ("round 11 on", 120, 200))      # NUMBERS.md N299
TOP = dict(QB=5, RB=12, WR=12, TE=5)      # N299: a top finish at his position
HURT = 5      # N299: weeks of 15 without a game that make a season a hurt one. His team's bye is one of the 15, so this is 4 or more games missed
WAITS, LATER = (12, 24, 48, 72, 96, 120), 24      # N299: from these picks, two rounds later
THIN = 10      # N299: fewer men than this and the line isn't printed
vs = lambda r: r["vs_price_ppr"]; played = lambda r: sum(w <= P.WEEKS for w in r["wk"])


def rng(x, a=.1):
    x = np.asarray(x, float); x = x[~np.isnan(x)]
    if len(x) < 3: return float("nan"), float("nan")
    h = student.ppf(1 - a / 2, len(x) - 1) * x.std(ddof=1) / len(x) ** .5; return float(x.mean() - h), float(x.mean() + h)


def load():
    rows, ok, coef = bench.load(); T = {y: P.season_totals(json.load(open(os.path.join(STATS, f"{y}.json")))) for y in range(2009, 2026)}
    lev = {y: P.waiver_levels(T, y) for y in SEASONS}
    for y in SEASONS:
        for p in POS:
            for i, r in enumerate(sorted((r for r in rows if r["season"] == y and r["pos"] == p), key=lambda r: -r["spot_ppr"])): r["top"] = i < TOP[p]
    for r in rows: r["over"] = r["spot_ppr"] - lev[r["season"]][r["pos"]]
    return rows, ok, coef


def bought(ok, say):
    say(f"\nA. WHAT EACH PART OF THE DRAFT HAS BOUGHT, {min(SEASONS)}-{max(SEASONS)}. Points a week over a waiver player (a missed week counts as one), the 90% range over seasons; how often he was a weekly starter, a top finish (QB and TE 5, RB and WR 12), 2+ points a week under his price, and missed {HURT - 1}+ games (of 14; the bye is left out)"); n = 0
    for p in POS:
        for name, lo, hi in BANDS:
            q = [r for r in ok if r["pos"] == p and lo < r["adp"] <= hi]; n += len(q)
            if len(q) < THIN: say(f"  {p} {name:<12} n {len(q)}: too few"); continue
            a, b = rng([np.mean(v) for y in SEASONS if (v := [r["over"] for r in q if r["season"] == y])]); m = lambda f: f"{100 * np.mean([f(r) for r in q]):3.0f}%"
            say(f"  {p} {name:<12} n {len(q):>3} | {np.mean([r['over'] for r in q]):+5.2f} [{a:+.1f}, {b:+.1f}] | starter {m(lambda r: r['starter'])} | top {m(lambda r: r['top'])} | flop {m(lambda r: vs(r) <= -F.FLOP)} | missed {HURT - 1}+ {m(lambda r: played(r) <= P.WEEKS - HURT)}")
    return n


def waiting(ok, say):
    """The straight price line in log ADP, each season's own; what two rounds later costs."""
    say(f"\nB. WHAT WAITING TWO ROUNDS ({LATER} picks) COSTS at the position, points a week, by where he'd be taken now (each season's own line, average and 90% range over {len(SEASONS)} seasons)"); out = {}
    for p in POS:
        b = np.array([np.polyfit(np.log([r["adp"] for r in ok if r["season"] == y and r["pos"] == p]), [r["spot_ppr"] for r in ok if r["season"] == y and r["pos"] == p], 1)[0] for y in SEASONS]); line = []
        for k in WAITS: c = b * np.log(k / (k + LATER)); lo, hi = rng(c); out[p, k] = float(c.mean()); line.append(f"pick {k}: {c.mean():.1f} [{lo:.1f}, {hi:.1f}]")
        say(f"  {p} " + " | ".join(line))
    return out


def why(ok, say):
    say(f"\nC. WHY PICKS IN ROUNDS 1-5 FLOP (2+ points a week under the price), {min(SEASONS)}-{max(SEASONS)}")
    for p in POS:
        q = [r for r in ok if r["pos"] == p and r["adp"] <= 60 and vs(r) <= -F.FLOP]; a = [r for r in ok if r["pos"] == p and r["adp"] <= 60]
        if len(q) >= THIN: h = np.mean([played(r) <= P.WEEKS - HURT for r in q]); say(f"  {p} {len(q)} of {len(a)} flopped ({len(q) / len(a):.0%}): {h:.0%} of them missed {HURT - 1}+ games, {1 - h:.0%} played most of the season and scored too little")
        else: say(f"  {p} {len(q)} flops of {len(a)}: too few")


def corr(ok, p, y, key="earlier"):
    t = [r for r in ok if r["pos"] == p and r["season"] == y]; return float(np.corrcoef([r[key] for r in t], [vs(r) for r in t])[0, 1])


def spread(M):
    """a two-way table (position by season) of correlations: how far the positions are apart against the noise left over"""
    M = np.asarray(M, float); k, n = M.shape; g = M.mean(); a = n * ((M.mean(1) - g) ** 2).sum() / (k - 1); e = ((M - M.mean(1, keepdims=True) - M.mean(0, keepdims=True) + g) ** 2).sum() / ((k - 1) * (n - 1)); return float(a / e)


TABLE = lambda q, key="earlier": [[corr(q, p, y, key) for y in GRADED] for p in POS]
WORLDS = 400      # N299
def luck(ok): return np.array([spread(TABLE(made(ok, (), 10_000 + i))) for i in range(WORLDS)])      # calls that are equally right at every position: one point for each point called
def differ(M, base): return float(np.mean(base >= spread(M)))      # do the positions differ more than that luck: the share of such worlds as far apart


label = lambda c: (lambda lo, hi: "has held up" if lo > 0 else "has pointed the wrong way" if hi < 0 else "can't tell")(*rng(c))


def calls(ok, coef, say, key="earlier"):
    say(f"\nD. THE TAB'S CALLS BY POSITION, {min(GRADED)}-{max(GRADED)}, each season called from the seasons before it. Correlation of the call with the result against the price, average of {len(GRADED)} seasons [90%]"); M = TABLE(ok, key); L = {}; N = {}
    lists = [bench.ours([dict(r, earlier=r[key]) for r in ok if r["season"] == y], coef[y]) for y in GRADED]; late = [bench.by_adp([r for r in ok if r["season"] == y], v["dart"]) for y, v in zip(GRADED, lists)]
    for p, m in zip(POS, M):
        lo, hi = rng(m); L[p] = label(m); t, a, d, e = ([r for v in x for r in v if r["pos"] == p] for x in ([v["target"] for v in lists], [v["avoid"] for v in lists], [v["dart"] for v in lists], late)); N[p] = (len(t), sum(vs(r) > 0 for r in t), len(a), sum(vs(r) < 0 for r in a), len(d), sum(r["starter"] for r in d), sum(r["starter"] for r in e))
        w = [r for r in ok if r["pos"] == p and r["season"] in GRADED and r["adp"] <= 120]; pc = lambda x, n: f"{x} of {n} ({100 * x / n:.0f}%)" if n else "none"
        say(f"  {p} {np.mean(m):+.3f} [{lo:+.3f}, {hi:+.3f}], up in {sum(x > 0 for x in m)} of {len(m)}: {L[p]}\n     targets beat their price {pc(N[p][1], N[p][0])}, {np.mean([vs(r) for r in t]) if t else float('nan'):+.2f} a week | avoids fell short {pc(N[p][3], N[p][2])}, {np.mean([vs(r) for r in a]) if a else float('nan'):+.2f} | everyone in rounds 1-10 beat it {pc(sum(vs(r) > 0 for r in w), len(w))} | darts became starters {pc(N[p][5], N[p][4])}, by draft order {N[p][6]}")
    p = differ(M, luck(ok)); say(f"  Do the positions differ more than they would if the calls were equally right at all four? As far apart in {p:.0%} of {WORLDS} made-up worlds: {'yes, they differ' if p < .10 else 'no'}"); return L, p, N


quiet = lambda *a, **k: None
def made(ok, dead, seed, size=1.0):
    """made-up results: the call (none at the dead positions) plus noise as wide as each position's real spread"""
    g = np.random.default_rng(seed); sd = {p: float(np.std([vs(r) for r in ok if r["pos"] == p])) for p in POS}; return [dict(r, vs_price_ppr=(0 if r["pos"] in dead else size * r["earlier"]) + float(g.normal()) * sd[r["pos"]]) for r in ok if r["season"] in GRADED]


def power(ok, n=300):
    print(f"Made-up results: what the labels and the test of a difference see ({n} tries each). A live position's results move one point for each point called")
    base = luck(ok)
    for dead in ((), ("QB",), ("RB",), ("WR",), ("TE",), POS):
        S = [(lambda M: ([label(m) for m in M], differ(M, base)))(TABLE(q)) for q in (made(ok, dead, i) for i in range(n))]
        print(f"  nothing in {'+'.join(dead) or 'no position':<12} " + " | ".join(f"{p} held up {np.mean([s[0][i] == 'has held up' for s in S]):.0%}, wrong way {np.mean([s[0][i] == 'has pointed the wrong way' for s in S]):.0%}" for i, p in enumerate(POS)) + f" | a difference seen {np.mean([s[1] < .10 for s in S]):.0%}", flush=True)


def selftest(rows, ok, coef):
    n = 0
    def check(c, w):
        nonlocal n; n += 1; print("ok  " if c else "BAD ", w); assert c, w
    g = [F.grade_lists([r for r in ok if r["season"] == y], "earlier", coef[y]) for y in GRADED]; lists = [bench.ours([r for r in ok if r["season"] == y], coef[y]) for y in GRADED]
    m = json.load(open(os.path.expanduser("~/guide_lab/repo/data/preseason_model.json")))["record"]; check([r["season"] for r in m] == list(GRADED) and sum(r["target_early"][2] + r["target_mid"][2] for r in m) == sum(len(v["target"]) for v in lists) and sum(r["dart"][0] for r in m) == sum(r["starter"] for v in lists for r in v["dart"]), "the lists split here are the tab's own: same targets, same darts that started")
    check(sum(r["target_early"][1] + r["target_mid"][1] for r in m) == sum(vs(r) > 0 for v in lists for r in v["target"]) and sum(r["avoid_early"][1] + r["avoid_mid"][1] for r in m) == sum(vs(r) > 0 for v in lists for r in v["avoid"]), "and the same number beat their price")
    out = []; check(bought(ok, lambda s="": out.append(s)) == len(ok), "every man is in one part of the draft"); check(all(sum(r["top"] for r in rows if r["season"] == y and r["pos"] == p) == TOP[p] for y in SEASONS for p in POS), "each season has its five or twelve top finishes")
    q = [dict(r, spot_ppr=20 - 3 * np.log(r["adp"])) for r in ok]; w = waiting(q, quiet); check(all(abs(w["RB", k] - 3 * np.log((k + LATER) / k)) < 1e-6 for k in WAITS), "a made-up line gives its own cost of waiting")
    M, base = TABLE, luck(ok); a = M(made(ok, ("RB", "WR", "TE"), 1, 4.0)); check(label(a[0]) == "has held up" and differ(a, base) < .10, "calls that work at one position only are seen"); z = [differ(M(made(ok, (), i)), base) for i in range(200)]; check(.05 <= np.mean(np.array(z) < .10) <= .16, f"when the calls are equally right at all four a difference is seen about one time in ten ({np.mean(np.array(z) < .10):.0%})")
    x = [[label(m) for m in M(made(ok, POS, i))] for i in range(100)]; s = np.mean([v == "has held up" for u in x for v in u]); check(.01 <= s <= .10, f"and a position is wrongly said to hold up about one time in twenty ({s:.0%})"); check(label([-r for r in a[0]]) == "has pointed the wrong way", "calls turned round are called wrong")
    bad = [dict(r) for r in ok]; bad[0]["vs_price_ppr"] = float("nan"); y, p = bad[0]["season"], bad[0]["pos"]
    try: v = corr(bad, p, y); check(v != v, "a man without a result spoils his season's number, it isn't passed over")
    except Exception: check(True, "a man without a result stops it")
    print(f"self-test: {n} passed")


def main():
    rows, ok, coef = load(); print(f"{len(ok)} player seasons, {min(SEASONS)}-{max(SEASONS)}, picks 1-200")
    if "--selftest" in sys.argv: return selftest(rows, ok, coef)
    if "--power" in sys.argv: return power(ok)
    if "--run" in sys.argv:
        out = os.path.join(HERE, "out", "lab.txt"); assert not os.path.exists(out), f"{out} is there: this runs once"; L = []
        def say(s=""): print(s, flush=True); L.append(s + "\n")
        for r in ok: assert vs(r) == vs(r) and r["over"] == r["over"], "a man without a result"
        say(f"PLAN.md, J91. python3 lab.py --run. {len(ok)} player seasons ({', '.join(f'{p} {sum(r['pos'] == p for r in ok)}' for p in POS)}), picks 1-200, {min(SEASONS)}-{max(SEASONS)} ({len(SEASONS)} seasons), Weeks 1-15, PPR, 12 teams"); bought(ok, say); waiting(ok, say); why(ok, say); calls(ok, coef, say); open(out, "w").write("".join(L))


if __name__ == "__main__": main()
