"""J98, test 2: who buys the older players? Real trades of 2020-2023. PLAN.md has the rules, and why this can only be asked in hindsight.
  python trades.py TRADES.json PLAYERIDS.csv --shuffle SEED | --plant SEED | --real
TRADES.json: J73's file (~/trade_lab/trades.json): trades with their week and time, and each team's final wins and points. No weekly standings and no rosters are in it."""
import collections, csv, datetime as dt, json, os, subprocess, sys
import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__)); K = 8; OLD, YOUNG = 27., 25.; WK = (4, 13); B = 10000; out_ = []      # OLD: 27 or older on the day; YOUNG: not yet 25 (both judgement); WK: Sleeper weeks 4 to 13, once there are standings and before most deadlines
def say(s=""): print(s); out_.append(s)


def table(s, g, mode):
    """team -> (third by final standing: wins, then points; unlucky: top five in points and out of the top half; out of the top half)"""
    t = [(x[0], x[1], x[2]) for x in s["table"]]; n = len(t); ids = [x[0] for x in t]; o = sorted(t, key=lambda x: (-x[1], -x[2])); place = {x[0]: i + 1 for i, x in enumerate(o)}; pts = {x[0]: i + 1 for i, x in enumerate(sorted(t, key=lambda x: -x[2]))}
    if mode == "shuffle": q = dict(zip(ids, g.permutation(ids))); place, pts = {q[a]: v for a, v in place.items()}, {q[a]: v for a, v in pts.items()}
    return {a: (min(2, int(3 * (place[a] - .5) / n)), place[a] > n / 2 and pts[a] <= 5, place[a] > n / 2) for a in ids}


def side(x, t, born):
    """how many older men, and how many young men and picks, a side got; None if someone's age isn't known"""
    a = [(t - born[p]) / 31556952 if p in born else None for p in x["players"]]; return None if any(v is None for v in a) else (sum(v >= OLD for v in a), sum(v < YOUNG for v in a) + len(x["picks"]))


def read(D, born, mode, seed):
    g = np.random.default_rng(seed); R, n = [], collections.Counter()
    for s in D["seasons"]:
        if not 8 <= len(s["table"]) <= 16 or any(x[1] is None or not x[2] for x in s["table"]) or s["missing_weeks"]: n["leagues left out"] += 1; continue
        T = table(s, g, mode); buy, sell = collections.Counter(), collections.Counter()
        for t in s["trades"]:
            if not WK[0] <= t["wk"] <= WK[1]: continue
            a, b = t["sides"]; n["trades"] += 1; x, y = side(a, t["t"], born), side(b, t["t"], born)
            if x is None or y is None or a["team"] not in T or b["team"] not in T: n["age or team unknown"] += 1; continue
            if x[0] > y[0] and x[1] < y[1]: u, v = a["team"], b["team"]
            elif y[0] > x[0] and y[1] < x[1]: u, v = b["team"], a["team"]
            else: continue
            if mode == "plant" and g.random() < .4: u = g.choice([k for k in T if T[k][0] == 1]); lucky = [k for k in T if T[k][1]]; v = g.choice(lucky) if lucky else v
            n["older men for youth or picks"] += 1; buy[u] += 1; sell[v] += 1
        R.append((s["lg"], s["season"], [(T[k], buy[k], sell[k]) for k in T]))
    return R, n


def cells(R):
    """per league: teams, buys and sells of the three thirds, the unlucky, and the others out of the top half"""
    return np.array([[[len(q), sum(x[1] for x in q), sum(x[2] for x in q)] for q in ([x for x in t if x[0][0] == 0], [x for x in t if x[0][0] == 1], [x for x in t if x[0][0] == 2], [x for x in t if x[0][1]], [x for x in t if x[0][2] and not x[0][1]], t)] for _, _, t in R], float)
def rates(M): S = M.sum(0); r = S[:, 1:] / S[:, :1]; return r / r[5]      # deals a team, over the average team's


def boot(R, f, seed=98):
    """resampled by league (a league's seasons stay together)"""
    M = cells(R); lg = np.array([x[0] for x in R]); u = np.unique(lg); G = np.stack([M[lg == a].sum(0) for a in u]); g = np.random.default_rng(seed); S = np.stack([G[g.integers(0, len(u), len(u))].sum(0) for _ in range(B)]); r = S[:, :, 1:] / S[:, :, :1]; return np.array([f(x / x[5]) for x in r])


def judge(R, nm, f):
    d = boot(R, f); p = f(rates(cells(R))); yrs = sorted({x[1] for x in R}); by = [f(rates(cells([x for x in R if x[1] == y]))) for y in yrs]; lo, hi = np.percentile(d, [100 * .05 / K, 100 - 100 * .05 / K]); a, b = np.percentile(d, [5, 95]); say(f"  {nm}: {p:+.2f} of an average team's deals [90% {a:+.2f}, {b:+.2f}; strict {lo:+.2f} to {hi:+.2f}]; by season {', '.join(f'{y} {x:+.2f}' for y, x in zip(yrs, by))}"); return "more" if lo > 0 and min(by) > 0 else "less" if hi < 0 and max(by) < 0 else "can't tell"


def main():
    a = sys.argv[1:]; mode = a[2][2:]; seed = int(a[3]) if len(a) > 3 else 0; assert mode in ("shuffle", "plant", "real"); f = os.path.join(HERE, "out", "trades.txt"); git = lambda *q: subprocess.run(["git", "-C", HERE, *q], capture_output=True, text=True).stdout.strip()
    if mode == "real" and (os.path.exists(f) or git("status", "--porcelain", "--", ".")): sys.exit("the real run is made once, from committed code")
    born = {}
    for r in csv.DictReader(open(a[1], encoding="utf-8")):
        s, b = r["sleeper_id"].split(".")[0], r["birthdate"]
        if s and s != "NA" and len(b) == 10: born[s] = dt.datetime.fromisoformat(b).timestamp()
    R, n = read(json.load(open(a[0])), born, mode, seed); say(f"J98 test 2, commit {git('log', '-1', '--format=%h')}; {dict(shuffle='STANDINGS DEALT AMONG THE TEAMS', plant='PLANTED: 40% of buyers are middle teams, of sellers unlucky ones', real='real')[mode]}; {len(R)} league-seasons of {len({x[0] for x in R})} real dynasty leagues, 2020-2023; Weeks {WK[0]}-{WK[1]}; " + ", ".join(f"{k} {v:,}" for k, v in n.items()))
    r = rates(cells(R)); M = cells(R).sum(0); say("  deals a team, the average team = 1.00 (bought older men / sold them): " + "; ".join(f"{q} ({int(M[i, 0]):,} teams, {int(M[i, 1])} and {int(M[i, 2])} deals) {r[i, 0]:.2f} / {r[i, 1]:.2f}" for i, q in enumerate(("top third at the end", "middle third", "bottom third", "unlucky (top five in points, out of the top half)", "the rest out of the top half"))))
    b1 = judge(R, "LOOK Bubble: middle third's buying less the top third's", lambda x: x[1, 0] - x[0, 0]); b2 = judge(R, "   (and less the bottom third's)", lambda x: x[1, 0] - x[2, 0]); u = judge(R, "LOOK Unlucky: their selling less that of the rest out of the top half", lambda x: x[3, 1] - x[4, 1])
    say(f"AS FILED: 'Bubble teams are the likeliest buyers': {'HOLDS IN HINDSIGHT' if b1 == b2 == 'more' else 'COUNTED AGAINST: the top third buys more' if b1 == 'less' else 'NOT SHOWN'}; 'Unlucky: may sell vets': {'HOLDS IN HINDSIGHT' if u == 'more' else 'COUNTED AGAINST' if u == 'less' else 'NOT SHOWN'}")
    if mode == "real": open(f, "w").write("\n".join(out_) + "\n")


if __name__ == "__main__": main()
