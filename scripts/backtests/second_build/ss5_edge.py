"""Start/sit 5: Schedule Edge for the next 4 weeks (Weeks 16-18: the season ends there), every team and position, from raw weekly stats and lines.
  A. what each defense allows and points over expectation (counts), the one-week view's written formula (N89): the same to the last digit
  B. the Edge itself: the six inputs built from the words in METHODS section 11 and NUMBERS N184-N185, and one ridge a position fit here on 2002-2025
  C. kickers and D/ST on the same screen, every week shown
usage: python3 ss5_edge.py"""
import bisect, re
from common import *
import ss1_proj as S1
import weekly as W
import ss4_kdst as S4                                                                             # its games carry the lines as they stood when the site was built
G = S4.G; POS = ("QB", "RB", "WR", "TE"); LINE1 = dict(QB=(.118, .469), RB=(.225, .273), WR=(.162, .617), TE=(.180, .265))


# three plays the site's season file credits to someone else. Sleeper's own box scores side with nflverse's weekly file on the first two (Bucky Irving and Rachaad White lost those fumbles, not Baker Mayfield and Chig Okonkwo); in the third nflverse files Travis Hunter as a
# defensive back and the site as a receiver: (week, team, position that loses it here, position that has it there, points)
PLAYS = ((8, "TB", "RB", "QB"), (9, "WAS", "RB", "TE"), (9, "JAX", None, "WR"))


def as_the_file(A, R):
    A = dict(A)
    for w, t, p, q in PLAYS:
        if p: A[(NOW, w, t, p)] -= R.get("fum_lost", 0)
        A[(NOW, w, t, q)] = A.get((NOW, w, t, q), 0.) + R.get("fum_lost", 0)
    return A


def stat_points(R):
    """{(season, week, offense, position): points in scoring R}, every regular season since 1999. R None: PPR as nflverse counts it"""
    def fn():
        A = collections.defaultdict(float); L = collections.Counter((int(r["week"]), r["player_id"], r["kind"]) for r in rows(f"long_td_{NOW}.csv")) if R else {}      # touchdowns of 50+ yards, counted from play-by-play (fetch.sh)
        for y in range(1999 if R is None else NOW, NOW + 1):
            for r in rows(f"stats_{y}.csv"):
                po = r["position"]                                                              # fullbacks are their own position at nflverse and in no group on the page (first run: mine had them as backs)
                if r["season_type"] != "REG" or po not in POS: continue
                if R is None: v = W.points(r)[0]
                else:
                    ry, cy, py = num(r["rushing_yards"]), num(r["receiving_yards"]), num(r["passing_yards"]); rc = num(r["receptions"]); fl = num(r["fumbles_lost_total"]); w_ = int(r["week"]); lt = lambda k: L.get((w_, r["player_id"], k), 0)        # every lost fumble, returns too, as Sleeper counts them
                    s = {"pass_yd": py, "pass_td": num(r["passing_tds"]), "pass_int": num(r["passing_interceptions"]), "pass_2pt": num(r["passing_2pt_conversions"]), "rush_yd": ry, "rush_td": num(r["rushing_tds"]), "rush_2pt": num(r["rushing_2pt_conversions"]), "rec": rc, "rec_yd": cy,
                         "rec_td": num(r["receiving_tds"]), "rec_2pt": num(r["receiving_2pt_conversions"]), "fum_lost": fl, "fum": num(r["fumbles_total"]) if "fumbles_total" in r else 0, "st_td": num(r["special_teams_tds"]), "pass_td_50p": lt("pass"), "rush_td_50p": lt("rush"), "rec_td_50p": lt("rec"), f"bonus_rec_{po.lower()}": rc,
                         "bonus_rush_yd_100": 100 <= ry < 200, "bonus_rush_yd_200": ry >= 200, "bonus_rec_yd_100": 100 <= cy < 200, "bonus_rec_yd_200": cy >= 200, "bonus_pass_yd_300": 300 <= py < 400, "bonus_pass_yd_400": py >= 400}
                    v = sum(float(x) * R[k] for k, x in s.items() if k in R)
                A[(y, int(r["week"]), tm(r["team"]), po)] += v
        return dict(A)
    return W.cached("edge_ppr", fn) if R is None else fn()


class Book:
    """what every rating needs, for one scoring: games by team in order, points by position, lines"""
    def __init__(s, A):
        s.A = A; s.T = collections.defaultdict(list)
        for (y, w, t), g in sorted(G.items()): s.T[(y, t)].append((w, g))
        s.mean = {}; s.lines = collections.defaultdict(list)                                    # a team's lined games in order, for the last-6 ratings (they run back into last season)
        for (y, w, t), g in sorted(G.items()):
            if g["imp"] is not None: s.lines[t].append(((y, w), g))
        s.lg = collections.defaultdict(list)
        for (y, w, t), g in G.items():
            if g["imp"] is not None: s.lg[y].append((w, g["imp"]))
    def avg(s, y, w, p):
        """league average points a team-game at a position before week w"""
        k = (y, w, p)
        if k not in s.mean: v = [s.A.get((y, j, t, p), 0.) for (yy, t), L in s.T.items() if yy == y for j, g in L if j < w and g["done"]]; s.mean[k] = sum(v) / len(v) if v else 0.
        return s.mean[k]
    def allowed(s, y, w, d, p, skip):
        """(sum of points allowed above average, games) by defense d before week w, its games against `skip` left out"""
        a = s.avg(y, w, p); v = [s.A.get((y, j, g["opp"], p), 0.) - a for j, g in s.T[(y, d)] if j < w and g["done"] and g["opp"] != skip]; return sum(v), len(v)
    def market(s, y, w, d, skip):
        """its opponents' average implied total over its last 6 lined games, against the league's"""
        L = s.lines[d]; i = bisect.bisect_left(L, ((y, w),), key=lambda z: (z[0],)); v = [g["oimp"] for _, g in L[max(0, i - 8):i] if g["opp"] != skip][-6:]; lg = [q for j, q in s.lg[y] if j < w] or [22.5]
        return (sum(v) / len(v) if v else sum(lg) / len(lg)) - sum(lg) / len(lg)
    def power(s, y, w, t):
        """points favored by over its last 6 lined games, home edge (0.8 a side) taken out"""
        L = s.lines[t]; i = bisect.bisect_left(L, ((y, w),), key=lambda z: (z[0],)); v = [g["fav"] - 1.6 * (1 if g["home"] else -1) for _, g in L[max(0, i - 6):i]]; return sum(v) / len(v) if v else 0.


def inputs(B, y, w, t, p, k):
    """team t's game in week k, everything rated as of week w: (points allowed, last season's, market, home, dome, spread) and the form with its own line (points allowed, last season's, implied, spread, home, dome)"""
    g = G.get((y, k, t)); played = [(j, q) for j, q in B.T[(y, t)] if j < w and q["done"]]
    if not g or not played: return None
    d = g["opp"]; s1, n = B.allowed(y, w, d, p, t); a = s1 / (n + 4); s2, n2 = B.allowed(y - 1, 99, d, p, t); b = (s2 / n2 if n2 else 0.) * 4 / (n + 4)
    mk = lambda o: B.market(y, w, o, t); r0 = B.power(y, w, t); est = lambda q: r0 - B.power(y, w, q["opp"]) + 1.6 * (1 if q["home"] else -1); av = lambda f: sum(f(q) for _, q in played) / len(played)
    home, dome = g["home"] - av(lambda q: q["home"]), g["dome"] - av(lambda q: q["dome"]); no = (a, b, mk(d) - av(lambda q: mk(q["opp"])), home, dome, est(g) - av(est))
    li = [q for _, q in played if q["imp"] is not None]; ln = None
    if g["imp"] is not None and li: ln = (a, b, g["imp"] - sum(q["imp"] for q in li) / len(li), g["fav"] - sum(q["fav"] for q in li) / len(li), home, dome)
    return no, ln


def fit():
    """one ridge a position and form on 2002-2025: penalty 2000 on standardized inputs, each week centred; target = the group's points minus the offense's own average so far. Rated as of Weeks 2-17; no line: the next 4 games, line: the next game"""
    B = Book(stat_points(None)); O = {}
    for p in POS:
        S = {0: [], 1: []}
        for y in range(2002, NOW):
            last = 18 if y >= 2021 else 17
            for w in range(2, last + 1):
                X = {k: ([], []) for k in range(w, min(last, w + 3) + 1)}
                for t in {k[1] for k in B.T if k[0] == y}:
                    pl = [B.A.get((y, j, t, p), 0.) for j, q in B.T[(y, t)] if j < w and q["done"]]
                    if not pl: continue
                    m = sum(pl) / len(pl)
                    for k in X:
                        z = inputs(B, y, w, t, p, k)
                        if not z or not G[(y, k, t)]["done"]: continue
                        yy = B.A.get((y, k, t, p), 0.) - m; X[k][0].append(z[0] + (yy,))
                        if k == w and z[1]: X[k][1].append(z[1] + (yy,))
                for k, (a, b) in X.items():
                    for f, v in ((0, a), (1, b)):
                        if len(v) > 5: v = np.array(v); S[f].append(v - v.mean(0))
        for f in (0, 1): Z = np.vstack(S[f]); sd = Z[:, :-1].std(0) + 1e-9; Q = Z[:, :-1] / sd; O[(p, f)] = (np.linalg.solve(Q.T @ Q + 2000 * np.eye(6), Q.T @ Z[:, -1]) / sd, len(Z))
    return O


def edges(B, O, p):
    """{week: {team: edge}} for the weeks left, each week centred on the teams playing in it; a week uses the line form once half its teams have a line (N185)"""
    E = {}
    for k in range(WEEK, 19):
        T = [t for (y, t) in B.T if y == NOW and (NOW, k, t) in G]; f = 1 if sum(G[(NOW, k, t)]["imp"] is not None for t in T) >= len(T) / 2 else 0; V = {}
        for t in T:
            z = inputs(B, NOW, WEEK, t, p, k)
            if z and z[f]: V[t] = np.array(z[f])
        m = np.mean(list(V.values()), 0); E[k] = {t: float((v - m) @ O[(p, f)][0]) for t, v in V.items()}
    return E

if __name__ == "__main__":
    n1 = lambda s: float(re.search(r"[+−-]?\d+\.\d", s.replace("−", "-"))[0]); tn = lambda r: tm(r[0][0].split()[0]); O = W.cached("edge_fit", fit); print("   fit on", {k: v[1] for k, v in O.items()}, "team-games")
    for tag in ("C", "A"):
        C = priv(f"cap/edge_{tag}.json"); R = S1.rules(tag); A0 = stat_points(R)
        for p, own in [(p, o) for o in (True, False) for p in POS]:
            A = A0 if own else as_the_file(A0, R); B = Book(A); lab = f"League {tag}" + ("" if own else ", three plays credited as the site's file has them,")
            al = {t: [A.get((NOW, j, g["opp"], p), 0.) for j, g in B.T[(NOW, t)] if g["done"]] for (y, t) in B.T if y == NOW}; fp = {t: sum(v) / len(v) for t, v in al.items()}
            off = {t: [(j, A.get((NOW, j, t, p), 0.)) for j, g in B.T[(NOW, t)] if g["done"]] for (y, t) in B.T if y == NOW}
            pa = {}
            for d in fp: v = [A.get((NOW, j, g["opp"], p), 0.) - np.mean([x for i, x in off[g["opp"]] if i != j]) for j, g in B.T[(NOW, d)] if g["done"]]; pa[d] = sum(v) / len(v)
            opp = lambda c: tm(re.sub(r"^[@~ ]*", "", c.split()[0])) if c and c != "—" else None
            sf, sp_ = {}, {}
            for r in C[f"{p}|fpa"]["rows"]:
                for c, t in r[3:-1]:
                    m = re.search(r"([A-Z]{2,3}) allows ([\d.]+)", t); sf.update({tm(m[1]): float(m[2])} if m else {})
            for r in C[f"{p}|pae"]["rows"]:
                for c, t in r[3:-1]:
                    m = re.search(r"([A-Z]{2,3}) allows ([+−-][\d.]+)", t); sp_.update({tm(m[1]): float(m[2].replace("−", "-"))} if m else {})
            compare("5 Schedule Edge", f"{lab} {p}: points allowed a game", [(d, float(fp[d]), v) for d, v in sf.items()], 0, exact=True, show=3); compare("5 Schedule Edge", f"{lab} {p}: points over expectation", [(d, float(pa[d]), v) for d, v in sp_.items()], 0, exact=True, show=3)
            lg = sum(fp.values()) / len(fp); a, b = LINE1[p]; one = []
            for r in C[f"{p}|this"]["rows"]:
                t = tn(r); g = G.get((NOW, WEEK, t))
                if not g: continue
                im = [q["imp"] for j, q in B.T[(NOW, t)] if q["done"] and q["imp"] is not None]; one.append((t, float(a * (fp[g["opp"]] - lg) + b * (g["imp"] - sum(im) / len(im))), n1(r[2][0])))
            compare("5 Schedule Edge", f"{lab} {p}: this week, the written formula", one, 0, exact=True, show=3)
            if not own: continue
            E = edges(B, O, p); nx, ce = [], []
            for r in C[f"{p}|next4"]["rows"]:
                t = tn(r); v = [E[k][t] for k in E if t in E[k]]; nx.append((f"{t} {p}", sum(v) / len(v), n1(r[2][0])))
                for k, (c, _) in zip(range(WEEK, 19), r[3:-1]):
                    if "·" in c and t in E[k]: ce.append((f"{t} {p} Wk {k}", E[k][t], n1(c.split("·")[1])))
            compare("5 Schedule Edge", f"{lab} {p}: next 4 weeks, my own fit", nx, .3, big=1.5, unit=" points", show=3); compare("5 Schedule Edge", f"{lab} {p}: each week's cell, my own fit", ce, .3, big=1.5, unit=" points", show=2)
            x, y = np.array([v[1] for v in nx]), np.array([v[2] for v in nx]); print(f"        same order: rank correlation {np.corrcoef(np.argsort(np.argsort(x)), np.argsort(np.argsort(y)))[0, 1]:.3f}; page = {np.polyfit(x, y, 1)[0]:.2f} x mine")
    import ss4_kdst as S4
    C = priv("cap/edge_C.json"); R = S1.rules("C")
    for k_, f in (("K", S4.kicker), ("DST", S4.defense)):
        pr = []
        for w, i in ((16, 0), (17, 1), (18, 2)):
            v = f(R, w)
            for r in C[f"{k_}|next4"]["rows"]:
                m = re.search(r"projected (-?[\d.]+) pts", r[4 + i][1].replace("−", "-"))
                if m: pr.append((f"{tn(r)} {k_} Wk {w}", float(v[tn(r)]), float(m[1])))
        compare("4 kickers and D/ST", f"League C {k_}, Weeks 16-18 on Schedule Edge", pr, 0, exact=True, unit=" points", show=4)
    save("ss5")
