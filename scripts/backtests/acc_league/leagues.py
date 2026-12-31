"""J98, tests 1 and 3, step 1: made-up 12-team leagues whose weekly scores are real players' real points. PLAN.md has the rules.
  python leagues.py JAN TRADE_LAB RAW ROS OUT.json          writes the leagues
  python leagues.py JAN TRADE_LAB RAW ROS OUT.json --spread  only how far apart teams finish, by head start, beside real leagues' final tables (picks GAP, no odds read)
JAN: a checkout of january-merge (43db5ab4): J82's leagues (team_rank/rank.py `uneven`) and J74's lineups. TRADE_LAB: J74's prices and page values, real leagues' final tables. RAW: nflverse weekly stats. ROS: J82's rest-of-season numbers."""
import json, os, sys
import numpy as np, pandas as pd

JAN, LAB, RAW, ROS, OUT = sys.argv[1:6]; sys.path[:0] = [f"{JAN}/scripts/backtests/team_rank", f"{JAN}/scripts/backtests/trade_outlook"]
import rank as R  # noqa: E402
J, G, C = R.J, R.G, R.C
KINDS, YEARS, SEEDS, CUTS, END = "ACD", range(2015, 2024), 10, (4, 6, 8, 10, 12), 17
K0 = 4        # games of weight a man's preseason rank gets when a team sets its lineup (judgement)
GAP = .9      # how unequal the teams are (sd of a head start): the one of GAPS whose spread of season points is nearest real 12-team leagues' (--spread)
GAPS = (0., .2, .35, .5, .7, .9)


def real_tables():
    """real leagues' final tables: the spread of season points (sd over mean) and of wins, 12 teams, 13 or 14 games"""
    o = []
    for s in json.load(open(f"{LAB}/trades.json"))["seasons"]:
        t = s["table"]
        if len(t) != 12 or any(x[1] is None or not x[2] for x in t): continue
        w, f = np.array([x[1] for x in t], float), np.array([x[2] for x in t], float)
        if round(w.sum() / 6) in (13, 14): o.append((f.std() / f.mean(), w.std()))
    return np.array(o)


def schedule(n, weeks, g):
    """random round robin, again from the top once everyone has met"""
    p = list(g.permutation(n)); rounds = []
    for _ in range(n - 1): rounds.append([[int(p[i]), int(p[n - 1 - i])] for i in range(n // 2)]); p = [p[0], p[-1], *p[1:-1]]
    rounds = [rounds[i] for i in g.permutation(n - 1)]; return [rounds[w % (n - 1)] for w in range(weeks)]


def preseason(S, l, y, pos, val):
    """points a game a man is expected to score in September: the n-th dearest man at a position (this-season value) gets what last season's n-th best scored. Only last season is read"""
    s = S.seasons(l); s = s[(s.season == y - 1) & (s.g >= 6)]; e = np.zeros(len(pos))
    for q, nm in enumerate(J.POS):
        a = np.sort(s[s.position == nm].ppg.values)[::-1]; i = np.where(pos == q)[0]; o = i[np.argsort(-val[i], kind="stable")]; e[o] = a[np.minimum(np.arange(len(o)), len(a) - 1)]
    return e


def started(pos, rate, pts, pl, sl, rep):
    """one week: the best men by `rate` among those who play, an empty spot at replacement level"""
    o = np.argsort(-rate, kind="stable"); return C.season(len(o), pos[o].astype(np.int32), rate[o].astype(float), pts[o].astype(float), pl[o].astype(np.uint8), 1, sl, rep)


def season(teams, pos, pre, pts, pl, sl, rep):
    """each team's weekly score (lineup set by what was known before that week) and the best it could have had (Max PF)"""
    got, best = np.zeros((len(teams), END)), np.zeros((len(teams), END)); cum, gp = np.zeros(len(pos)), np.zeros(len(pos))
    for w in range(END):
        rate = (K0 * pre + cum) / (K0 + gp)
        for i, t in enumerate(teams): got[i, w] = started(pos[t], rate[t], pts[t, w], pl[t, w], sl, rep); best[i, w] = started(pos[t], pts[t, w], pts[t, w], pl[t, w], sl, rep)
        cum += pts[:, w] * pl[:, w]; gp += pl[:, w]
    return got, best


def build(k, gaps, seeds):
    l = J.LG[k]; S = J.Seasons(RAW); W = G.Weekly(S, l); D = pd.read_csv(f"{LAB}/prices.csv"); D = D[D.yr <= 2023]; rp = S.replacement(l); X = R.rates(pd.read_pickle(f"{ROS}/ros.pkl"), l); out = []
    for y in YEARS:
        m, val = R.summer(LAB, D, k, y); ids = m.id.values; pos = np.array([J.POS.index(p) for p in m.pos]); Z = np.zeros(G.WEEKS); pts, pl = (np.stack([(W.m[(i, y)][q] if (i, y) in W.m else Z) for i in ids]) for q in (0, 1)); pre = preseason(S, l, y, pos, val[:, 1]); last = np.array([rp[(q, y - 1)] for q in J.POS])
        now = {}      # the Win Now stand-in after each cutoff: our rest-of-season number over last season's replacement level, times his chance to play
        for c in CUTS: q = X[(y, c)].reindex(ids); now[c] = np.nan_to_num(np.maximum(0, q.rate.values - last[pos]) * q.av.values)
        for gap in gaps:
            for s in range(seeds):
                seed = 9800 + 1000 * y + 100 * "ABCD".index(k) + s; teams = [np.asarray(t) for t in R.uneven(m, l, f"p{J.FMT[k].replace('x', '')}", seed, gap)]; got, best = season(teams, pos, pre, pts, pl, W.sl, W.rep[y]); reg = 13 if y < 2021 else 14
                out.append(dict(id=f"{k}_{y}_{s}", k=k, y=y, s=s, gap=gap, reg=reg, sched=schedule(12, reg, np.random.default_rng(seed + 7)), pts=np.round(got, 2).tolist(), best=np.round(best, 2).tolist(), wn={c: [round(R.lineup(pos[t], now[c][t], W.sl), 3) for t in teams] for c in CUTS}))
    return out


def wins(L):
    w = np.zeros(12)
    for i, wk in enumerate(L["sched"]):
        for a, b in wk: w[a if L["pts"][a][i] > L["pts"][b][i] else b] += 1
    return w


if __name__ == "__main__":
    if "--spread" in sys.argv:
        q = real_tables(); print(f"real 12-team leagues, 2020-2023, 13 or 14 games: {len(q)} league-seasons; season points spread (sd / mean) {np.median(q[:, 0]):.3f}, wins sd {np.median(q[:, 1]):.2f} (medians)"); Q = build("A", GAPS, 4)
        for g in GAPS: z = [(np.std(p := np.array(L["pts"])[:, :L["reg"]].sum(1)) / p.mean(), wins(L).std()) for L in Q if L["gap"] == g]; print(f"  head start {g}: {np.median([a for a, _ in z]):.3f}, {np.median([b for _, b in z]):.2f} ({len(z)} made-up leagues)")
        sys.exit()
    o = [x for k in KINDS for x in build(k, (GAP,), SEEDS)]; json.dump(o, open(OUT, "w")); print(f"{len(o)} leagues, {len(set(x['y'] for x in o))} seasons, head start {GAP}")
