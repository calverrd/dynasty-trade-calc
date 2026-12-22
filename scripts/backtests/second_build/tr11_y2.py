"""Trade 4 (plan item 11): Year 2-3 hit odds, starter odds and projected best season for the 2025 and 2026 rookies, fit again from the raw files. METHODS section 5, NUMBERS N21-N34 and N108, the page's Year 2-3 odds text.
stage 1  after each team game of the rookie year: logistic on three inputs (his pre-draft odds, or draft pick for tight ends; usage or points; share of team games played), one fit a team game (mine), classes 2011-2023 (TE 2013-2023), 2+ games played.
         projected best: median regression on the same three inputs; a rookie with no 8-game season in Years 2-3 counts as 0 (mine).
stage 2  in Year 2, from the team's game 4 (TE 8): the chance this season ends as a hit, and the chance next season does if it doesn't. The words give the clips and the rows (N31-N33), not the inputs: those are my choice, listed at year2().
His pre-draft odds come from data/predraft-*.json as they stand; the prospect model isn't on this list. usage: python3 tr11_y2.py"""
import re, warnings
from sklearn.linear_model import LogisticRegression, QuantileRegressor
from common import *
import panel as P
warnings.filterwarnings("ignore")
C1 = dict(QB=.03, RB=.3, WR=.3, TE=.3); C2 = dict(QB=.3, RB=.3, WR=.3, TE=.1)                    # N22, N31
lg = lambda p: math.log(min(max(p, .005), .995) / (1 - min(max(p, .005), .995)))                 # N108
G = games(); DONE = collections.defaultdict(list)
for (s, w, t), g in G.items():
    if g["done"]: DONE[(s, w)].append(t)


def season(pid, y, start):
    """one season week by week: [(team game number, his stat line or None)] on the team he was with that week (before his first line: `start`, the team that drafted or last had him)"""
    L = {g["w"]: g for g in P.GAMES.get(pid, []) if g["y"] == y}; t = L[min(L)]["tm"] if L and not start else start; k = 0; o = []
    for w in range(1, 19):
        g = L.get(w); t = g["tm"] if g else t
        if g or t in DONE.get((y, w), []): k += 1; o.append((k, g))
    return o


def snaps():
    def fn():
        g2p = {v: k for k, v in ids()[1].items()}; o = {}
        for y in range(2012, NOW + 1):
            for r in rows(f"snaps_{y}.csv"):
                if r["game_type"] == "REG" and r["pfr_player_id"] in g2p: o[(g2p[r["pfr_player_id"]], y, int(r["week"]))] = num(r["offense_pct"])
        return o
    return P.W.cached("snap_share", fn)


SN = snaps()


def usage(pos, g):
    """N24"""
    if pos == "WR": return 2.2 * g["tgt"] + g["rec"] + .12 * g["ry"] + .5 * g["rtd"]
    if pos == "TE": return g["tgt"] + 10 * SN.get((g["id"], g["y"], g["w"]), 0.)
    return 0.


def rookies():
    """{position: [dict]}: everyone in the pre-draft files, 2011-2026, with his inputs after each team game of his rookie year and his best Year 2-3 season"""
    D = P.drafted(); R = collections.defaultdict(list); T = {}
    for r in rows("draft_picks.csv"): T[(int(r["season"]), int(r["pick"]))] = tm(r["team"])
    for pos in ("QB", "RB", "WR", "TE"):
        d = site(f"data/predraft-{pos.lower()}.json"); F = d["fields"]
        for x in (dict(zip(F, r)) for r in d["rows"]):
            y = x["yr"]
            if y > NOW or (y, x["pk"]) not in D or not D[(y, x["pk"])][0]: continue
            pid = D[(y, x["pk"])][0]; odds = x["p14"] if pos == "WR" else x["ph"]; S = season(pid, y, T.get((y, x["pk"]))); st_ = {}; n = pts = u = 0
            for k, g in S:
                if g and (pos != "QB" or g["qb"]): n += 1; pts += g[P.PTS[pos]]; u += usage(pos, dict(g, id=pid))
                st_[k] = (n, pts / n if n else 0., u / k)
            b = P.best(pid, pos, (y + 1, y + 2)); R[pos].append(dict(id=pid, name=x["n"], y=y, pick=x["pk"], odds=odds / 100 if odds is not None else None, st=st_, last=max(st_) if st_ else 0, best=b, b2=P.best(pid, pos, (y + 1,)), b3=P.best(pid, pos, (y + 2,))))
    return R


def row(pos, r, k):
    """the three inputs after team game k"""
    n, ppg, u = r["st"][k]; return [math.log(r["pick"]) if pos == "TE" else lg(r["odds"]), u if pos in ("WR", "TE") else ppg, n / k]


class Fit:
    """a fit on standardized inputs"""
    def __init__(s, X, y, C=None, q=None):
        X = np.array(X, float); s.m, s.s = X.mean(0), X.std(0); s.s[s.s == 0] = 1; Z = (X - s.m) / s.s; s.q = q
        s.f = QuantileRegressor(quantile=.5, alpha=.01, solver="highs").fit(Z, y) if q else LogisticRegression(C=C, max_iter=5000).fit(Z, y)

    def __call__(s, X): Z = (np.array(X, float) - s.m) / s.s; return s.f.predict(Z) if s.q else s.f.predict_proba(Z)[:, 1]


def stage1(R, pos, k, final=False):
    """(hit odds, starter odds, projected best) functions after team game k; final: every rookie's own last team game"""
    T = [(r, r["last"] if final else k) for r in R[pos] if P.FIRST[pos] <= r["y"] <= P.LAST and r["last"] >= (4 if final else k)]; T = [(r, j) for r, j in T if r["st"][j][0] >= 2]; X = [row(pos, r, j) for r, j in T]; b = np.array([r["best"] or 0. for r, _ in T])
    h, s, q = Fit(X, b >= P.MARK[pos], C1[pos]), Fit(X, b >= P.START[pos], C1[pos]), Fit(X, b, q=True); return (lambda Z: np.minimum(h(Z), s(Z))), s, q, (len(T), int((b >= P.MARK[pos]).sum()))


def year2(R, pos, was):
    """live odds in Year 2: P(this season is a hit) + P(it isn't) x P(next season is, given it isn't). Rows after team games 4, 8, 12 and the last (N32) of classes 2011-2023. was = end-of-rookie-year odds, each past class by a fit that never saw it.
    this season: logit of `was`; points a game still needed over the games left to end at the mark, clipped -30..40; points above the mark so far, clipped -40..40; share of team games played; rookie PPG (4+ games, else 0 and a flag)
    next season: logit of `was`; this season's PPG; share of games; rookie PPG and its flag"""
    M = P.MARK[pos]
    def inputs(r, k, S, end):
        g = [x for j, x in S if j <= k and x and (pos != "QB" or x["qb"])]; n = len(g); pts = sum(x[P.PTS[pos]] for x in g); ppg = pts / n if n else 0.; left = end - k; n0, p0, _ = r["st"][r["last"]] if r["last"] else (0, 0., 0.); old = [p0 if n0 >= 4 else 0., float(n0 < 4)]
        need = (M * (n + left) - pts) / left if left else (40. if ppg < M or n < 8 else -30.); w = lg(was[r["id"]])
        return [w, min(max(need, -30), 40), min(max(pts - M * n, -40), 40), n / k] + old, [w, ppg, n / k] + old
    A, a, B, b = [], [], [], []
    for r in R[pos]:
        if not (P.FIRST[pos] <= r["y"] <= P.LAST) or r["id"] not in was: continue
        S = season(r["id"], r["y"] + 1, None)
        if not S: continue
        end = S[-1][0]; h2 = r["b2"] is not None and r["b2"] >= M; h3 = r["b3"] is not None and r["b3"] >= M
        for k in sorted({k for k in (4, 8, 12, end) if k <= end}):
            f, n_ = inputs(r, k, S, end); A.append(f); a.append(h2)
            if not h2: B.append(n_); b.append(h3)
    f, g = Fit(A, np.array(a), C2[pos]), Fit(B, np.array(b), C2[pos]); o = {}
    for r in R[pos]:
        if r["y"] != NOW - 1 or r["id"] not in was: continue
        S = season(r["id"], NOW, None) or []; k = S[-1][0] if S else 14
        if not S: S = [(k, None)]
        x, z = inputs(r, k, S, 17); p, q = f([x])[0], g([z])[0]; o[r["id"]] = 100 * (p + (1 - p) * q)
    return o


def everything():
    """{position: {player id: dict(hit, start, proj, live)}} for the classes of 2025 (end of the rookie year, and live) and 2026 (after his team's newest game)"""
    R = rookies(); out = {}
    for pos in ("QB", "RB", "WR", "TE"):
        o = {}; cache = {}
        def models(k, final): return cache.setdefault((k, final), stage1(R, pos, k, final))
        for r in R[pos]:
            if r["y"] in (NOW, NOW - 1) and r["last"] >= 4 and r["st"][r["last"]][0] >= 2: h, s, q, _ = models(r["last"], r["y"] == NOW - 1); X = [row(pos, r, r["last"])]; o[r["id"]] = dict(name=r["name"], y=r["y"], hit=100 * h(X)[0], start=100 * s(X)[0], proj=q(X)[0], k=r["last"], n=r["st"][r["last"]][0], ppg=r["st"][r["last"]][1])
        was = {}
        for y in range(P.FIRST[pos], NOW):                                                      # end-of-rookie-year odds, each class by a fit that never saw it
            Q = {pos: [r for r in R[pos] if r["y"] != y]}; H = stage1(Q, pos, 17, True)[0]
            for r in R[pos]:
                if r["y"] == y and (r["last"] and r["st"][r["last"]][0] >= 2 or pos == "QB"): was[r["id"]] = float(H([row(pos, r, r["last"])])[0]) if r["last"] and r["st"][r["last"]][0] >= 2 else r["odds"]
        for i, v in year2(R, pos, was).items(): o.setdefault(i, dict(name=next(r["name"] for r in R[pos] if r["id"] == i), y=NOW - 1))["live"] = v
        out[pos] = o; print(f"   {pos}: past rookies in the season-end fit {models(17, True)[3][0]}, hits {models(17, True)[3][1]}; rookies of 2025 and 2026 with odds {sum('hit' in v for v in o.values())}, live Year 2 odds {sum('live' in v for v in o.values())}")
    return out


pct = lambda s: float(re.search(r"(<?)(\d+)", s).group(2)) if re.search(r"\d", s) else None

if __name__ == "__main__":
    mine = everything(); page = priv("cap/rookies.json"); mis = []
    for y in (2026, 2025):
        H, S, Q, L = [], [], [], []
        for pos in ("QB", "RB", "WR", "TE"):
            for r in page[f"{pos}|{y}"]["rows"]:
                m = mine[pos].get(r["id"]); c = r["c"]; nm = c[0]; now = re.match(r"(<?\d+)%", c[2]); lv = re.search(r"live (<?\d+)%", c[2])
                if not m: print("   no odds of mine for", pos, y, nm, c[1:4]); continue
                if now and "hit" in m: H.append((f"{pos} {m['name']}", m["hit"], pct(now.group(1)))); S.append((f"{pos} {m['name']}", m["start"], pct(c[1]))); Q.append((f"{pos} {m['name']}", m["proj"], float(c[4]) if re.match(r"[\d.]+$", c[4]) else None))
                if lv: L.append((f"{pos} {m['name']}", m.get("live"), pct(lv.group(1))))
        lab = "2026 rookies, now" if y == 2026 else "2025 rookies, end of their rookie year"
        compare("11 Year 2-3 odds", f"{lab}: hit odds", H, 1., big=5, unit=" points", pct=True, show=6); compare("11 Year 2-3 odds", f"{lab}: starter odds", S, 1., big=5, unit=" points", pct=True, show=4); compare("11 Year 2-3 odds", f"{lab}: projected best season", Q, .3, big=1.5, unit=" PPG", show=6)
        if L: compare("11 Year 2-3 odds", "2025 rookies, live in Year 2: hit odds", L, 1., big=5, unit=" points", pct=True, show=8)
    save("tr11")
