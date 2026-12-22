"""Trade 4 (plan item 11): Year 2-3 hit odds, starter odds and projected best season for the 2025 and 2026 rookies, fit again from the raw files.
Second version. The first (commit a689e0b, out/first_run_tr11_y2.txt) was written from METHODS section 5 and NUMBERS N21-N34 alone: one fit a team game, and a Year 2 update of my own design, since the words give its clips and rows but not its inputs. It was 2.0 points
off on the 2026 rookies, 3.8 on the 2025 ones and 1.6 on the live Year 2 odds. Then I read the builder to see where it had chosen otherwise and wrote its definitions here in my own code (README, "What I changed"):
stage 1  one fit for all team games together (4 to 17), each input also times t = game / 17, plus t and t squared; a game = a stat line with a carry, a target or an offensive snap (passers: a pass or a carry); a tight end's snap share counts every week.
         three inputs: pre-draft odds (tight ends: draft pick), usage a team game (backs and passers: PPG), share of team games played. Classes 2011-2023 (TE 2013-2023), 2+ games. Projected best = median regression on the same; no 8-game season in Years 2-3 = 0.
stage 2  live odds in Year 2 = F + (1 - F) x N. F: this season ends as a hit; N: next season does, if this one doesn't. Inputs at year2().
His pre-draft odds come from data/predraft-*.json as they stand; the prospect model isn't on this list. usage: python3 tr11_y2.py"""
import re, warnings
from sklearn.linear_model import LogisticRegression, QuantileRegressor
from common import *
import panel as P
warnings.filterwarnings("ignore")
C1 = dict(QB=.03, RB=.3, WR=.3, TE=.3); C2 = dict(QB=.3, RB=.3, WR=.3, TE=.1)                    # N22, N31
lg = lambda p: math.log(min(max(p, .005), .995) / (1 - min(max(p, .005), .995)))                 # N108
G = games(); DONE = collections.defaultdict(set)
for (s, w, t), g in G.items():
    if g["done"]: DONE[(s, w)].add(t)
TEAMS = {t for v in DONE.values() for t in v}; LENGTH = lambda y: 17 if y >= 2021 else 16


def snaps():
    def fn():
        g2p = {v: k for k, v in ids()[1].items()}; g2p.update({r["pfr_id"]: r["gsis_id"] for r in rows("players.csv") if r["pfr_id"] not in ("", "NA") and r["gsis_id"]}); o = {}
        for y in range(2012, NOW + 1):
            for r in rows(f"snaps_{y}.csv"):
                if r["game_type"] == "REG" and r["pfr_player_id"] in g2p: o[(g2p[r["pfr_player_id"]], y, int(r["week"]))] = num(r["offense_pct"])
        return o
    return P.W.cached("snap_share_2", fn)


SN = snaps()


def season(pid, y, drafted_by=None):
    """[(week, his stat line or None)] for every game of the team he was with most that season"""
    L = {g["w"]: g for g in P.GAMES.get(pid, []) if g["y"] == y}; ts = [g["tm"] for g in L.values()]; t = max(sorted(set(ts)), key=ts.count) if ts else drafted_by
    return [(w, L.get(w)) for w in range(1, 19) if t in DONE.get((y, w), ())]


def rookies():
    """{position: [dict]}: everyone in the pre-draft files, 2011-2026, with his inputs after each team game of his rookie year and his best Year 2-3 season"""
    D = P.drafted(); R = collections.defaultdict(list); T = {(int(r["season"]), int(r["pick"])): tm(r["team"]) for r in rows("draft_picks.csv")}
    for pos in ("QB", "RB", "WR", "TE"):
        d = site(f"data/predraft-{pos.lower()}.json"); F = d["fields"]
        for x in (dict(zip(F, r)) for r in d["rows"]):
            y = x["yr"]
            if y > NOW or (y, x["pk"]) not in D or not D[(y, x["pk"])][0]: continue
            pid = D[(y, x["pk"])][0]; odds = x["p14"] if pos == "WR" else x["ph"]; st_ = {}; n = pts = u = sn = 0
            for k, (w, g) in enumerate(season(pid, y, T.get((y, x["pk"]))), 1):
                sn += SN.get((pid, y, w), 0.)
                if g and (g["qb"] if pos == "QB" else g["touch"] or SN.get((pid, y, w), 0.) > 0):
                    n += 1; pts += g[P.PTS[pos]]; u += 2.2 * g["tgt"] + g["rec"] + .12 * g["ry"] + .5 * g["rtd"] if pos == "WR" else g["tgt"]       # N24
                st_[k] = (n, pts / n if n else 0., (u + (10 * sn if pos == "TE" else 0.)) / k)
            R[pos].append(dict(id=pid, name=x["n"], y=y, pick=x["pk"], odds=odds / 100 if odds is not None else None, st=st_, last=max(st_) if st_ else 0, best=P.best(pid, pos, (y + 1, y + 2))))
    return R


ready = lambda r: r["last"] >= 4 and r["odds"] is not None and r["st"][r["last"]][0] >= 2


def row(pos, r, k):
    n, ppg, u = r["st"][k]; f = [math.log(min(r["pick"], 262)) if pos == "TE" else lg(r["odds"]), u if pos in ("WR", "TE") else ppg, n / k]; t = k / 17; return f + [v * t for v in f] + [t, t * t]


class Fit:
    """a fit on standardized inputs: logistic, or the median"""
    def __init__(s, X, y, C=None, w=None, median=False):
        X = np.array(X, float); s.m, s.s = X.mean(0), X.std(0) + 1e-9; Z = (X - s.m) / s.s; s.q = median
        s.f = QuantileRegressor(quantile=.5, alpha=.01, solver="highs").fit(Z, y) if median else LogisticRegression(C=C, max_iter=5000).fit(Z, y, sample_weight=w)

    def __call__(s, X): Z = (np.array(X, float) - s.m) / s.s; return np.maximum(s.f.predict(Z), 0) if s.q else s.f.predict_proba(Z)[:, 1]


def stage1(L, pos, only=None):
    """fits on the finished classes in L: hit odds (never above the starter odds), starter odds, projected best"""
    T = [(r, k) for r in L if P.FIRST[pos] <= r["y"] <= P.LAST and r["odds"] is not None for k in range(4, r["last"] + 1) if r["st"][k][0] >= 2]; X = [row(pos, r, k) for r, k in T]; b = np.array([r["best"] or 0. for r, _ in T])
    s = Fit(X, b >= P.START[pos], C1[pos]); h = Fit(X, b >= P.MARK[pos], C1[pos]); hit = lambda Z: np.minimum(h(Z), s(Z))
    return (hit, None, None, 0) if only else (hit, s, Fit(X, b, median=True), (len({r["id"] for r, _ in T}), len({r["id"] for r, _ in T if (r["best"] or 0) >= P.MARK[pos]}), len(T)))


def year2(R, pos, was, shown):
    """live odds of the 2025 class. Past seasons: Year 2 of every class and Year 3 of those who missed in Year 2, after team games 4, 8, 12 and the last; each player-season counts once.
    sp = PPG so far with three games of last season's PPG mixed in (4+ games, else the season before); need = PPG over the games left that ends the season at the mark
    F: logit of the end-of-rookie-year odds; sp - mark; sp - need, clipped to -40..40; share of games played; each of those times t; t; Year 3; mark reached with 8+ games, and by how much (up to 6). Passers also: sat as a rookie
    N: logit of the odds, sp, share of games, each times t; t. Only those who missed in Year 2. F is 0 when 8 games can't be reached any more"""
    M = P.MARK[pos]; Fr, Fy, Fw, Nr, Ny, Nw, out = [], [], [], [], [], [], {}
    def state(r, S, k, total, prev, sat, y3):
        x = [g for w, g in S[:k] if g]; n = len(x); pts = sum(g[P.PTS[pos]] for g in x); left = total - k; t = k / total; sp = (pts + 3 * prev) / (n + 3); ppg = pts / n if n else 0.
        cush = min(max(sp - min(max((M * (n + left) - pts) / left, -30), 40), -40), 40) if left else 0.; a = n / k; l0 = lg(was[r["id"]]); done = n >= 8 and ppg >= M
        f = [l0, l0 * t, sp - M, cush, a, t, (sp - M) * t, cush * t, a * t, float(y3), float(done), done * min(max(ppg - M, 0), 6)]; z = [l0, l0 * t, sp, a, t, sp * t, a * t]
        return (f + [sat], z + [sat]) if pos == "QB" else (f, z), n + left >= 8
    for r in R[pos]:
        if r["id"] not in was: continue
        sat = float(not ready(r)); prev = 12. if sat else round(r["st"][r["last"]][1], 1); hit2 = False
        for si in (1, 2):
            y = r["y"] + si; S = season(r["id"], y, next((g["tm"] for g in reversed(P.GAMES.get(r["id"], [])) if g["y"] < y), None)); s = P.seasons(r["id"], pos).get(y, (0, 0.)); now = y == NOW
            if y > NOW: break
            if not S: n_ = int(st.median(sum(t in DONE.get((y, w), ()) for w in range(1, 19)) for t in TEAMS)); S = [(w, None) for w in range(1, n_ + 1)]                                                                                             # never on a team's stat sheet: as many games as the median team
            total = LENGTH(y) if now else len(S); hit = s[0] >= 8 and s[1] >= M
            if now:
                if si == 1: out[r["id"]] = (state(r, S, len(S), total, prev, sat, 0), len(S))
                break
            hit3 = None if y + 1 >= NOW else (lambda q: q[0] >= 8 and q[1] >= M)(P.seasons(r["id"], pos).get(y + 1, (0, 0.)))
            K = sorted(k for k in {4, 8, 12, total} if k <= len(S)); a_ = [(k, state(r, S, k, total, prev, sat, si == 2)) for k in K]
            f_ = [v[0][0] for k, v in a_ if k < total and v[1]]
            if si == 1 or not hit2: Fr += f_; Fy += [hit] * len(f_); Fw += [1 / len(f_)] * len(f_)
            if si == 1 and not hit and hit3 is not None: Nr += [v[0][1] for _, v in a_]; Ny += [hit3] * len(a_); Nw += [1 / len(a_)] * len(a_)
            prev = s[1] if s[0] >= 4 else prev; hit2 = hit
    f, g = Fit(Fr, np.array(Fy), C2[pos], np.array(Fw)), Fit(Nr, np.array(Ny), C2[pos], np.array(Nw)); shown.update({pos: (len(Fr), sum(Fy), len(Nr), sum(Ny))})
    return {i: 100 * (lambda p, q: p + (1 - p) * q)(f([x])[0] if can else 0., g([z])[0]) for i, (((x, z), can), k) in out.items() if k >= (8 if pos == "TE" else 4)}


def everything(say=True):
    """{position: {player id: dict(name, y, hit, start, proj, live)}} for every class: the finished ones by fits that never saw them, 2024-2026 by the full fit"""
    R = rookies(); out = {}; shown = {}
    for pos in ("QB", "RB", "WR", "TE"):
        o = {}; full = stage1(R[pos], pos); was = {}; held = {}
        for r in R[pos]:
            if r["y"] < P.FIRST[pos] or r["odds"] is None: continue
            if not ready(r):
                if pos == "QB": was[r["id"]] = r["odds"]; o[r["id"]] = dict(name=r["name"], y=r["y"], best=r["best"])
                continue
            m = held.setdefault(r["y"], stage1([q for q in R[pos] if q["y"] != r["y"]], pos)) if r["y"] <= P.LAST else full; X = [row(pos, r, r["last"])]
            o[r["id"]] = dict(name=r["name"], y=r["y"], hit=100 * m[0](X)[0], start=100 * m[1](X)[0], proj=m[2](X)[0], k=r["last"], n=r["st"][r["last"]][0], ppg=r["st"][r["last"]][1], best=r["best"], odds=r["odds"]); was[r["id"]] = round(o[r["id"]]["hit"], 1) / 100
        for i, v in year2(R, pos, was, shown).items(): o[i]["live"] = v
        out[pos] = o
        if say: print(f"   {pos}: past rookies {full[3][0]}, hits {full[3][1]}, rows {full[3][2]}; Year 2 update fit on {shown[pos][0]} and {shown[pos][2]} rows")
    return out


pct = lambda s: float(re.search(r"\d+", s).group(0)) if s and re.search(r"\d", s) else None

if __name__ == "__main__":
    mine = everything(); page = priv("cap/rookies.json")
    for y in (2026, 2025):
        H, S, Q, L, no = [], [], [], [], []
        for pos in ("QB", "RB", "WR", "TE"):
            for r in page[f"{pos}|{y}"]["rows"]:
                m = mine[pos].get(r["id"]); c = r["c"]; now = re.match(r"(<?\d+)%", c[2]); lv = re.search(r"live (<?\d+)%", c[2]); n_ = f"{pos} {m['name'] if m else r['id']}"
                if not now and not lv: continue
                if not m or (now and "hit" not in m) or (lv and "live" not in m): no.append(n_); continue
                if now: H.append((n_, m["hit"], pct(now.group(1)))); S.append((n_, m["start"], pct(c[1]))); Q.append((n_, m["proj"], float(c[4]) if re.match(r"[\d.]+$", c[4]) else None))
                if lv: L.append((n_, m["live"], pct(lv.group(1))))
        lab = "2026 rookies, now" if y == 2026 else "2025 rookies, end of their rookie year"
        if no: print("   on the page with odds, none of mine:", no)
        compare("11 Year 2-3 odds", f"{lab}: hit odds", H, 1., big=5, unit=" points", pct=True, show=4); compare("11 Year 2-3 odds", f"{lab}: starter odds", S, 1., big=5, unit=" points", pct=True, show=4); compare("11 Year 2-3 odds", f"{lab}: projected best season", Q, .3, big=1.5, unit=" PPG", show=4)
        if L: compare("11 Year 2-3 odds", "2025 rookies, live in Year 2: hit odds", L, 1., big=5, unit=" points", pct=True, show=8)
    F = {x["gid"]: (p, x) for p, v in site("data/rookie-y2.json")["pos"].items() for x in v["players"]}; name = lambda i: f"{F[i][0]} {F[i][1]['n']} {F[i][1]['yr']}"; al = {i: m for o in mine.values() for i, m in o.items() if i in F}
    print("   beside the file's own decimals (the page prints whole points), every class since 2011:")
    for mk, fk, lab, big, u in (("hit", "now", "hit odds at the end of the rookie year, or now", 5, " points"), ("start", "now12", "starter odds", 5, " points"), ("proj", "proj", "projected best season", 1.5, " PPG"), ("live", "s2", "live odds, 2025 class", 5, " points")):
        compare("11 Year 2-3 odds, the file", lab, [(name(i), m[mk], F[i][1].get(fk)) for i, m in al.items() if mk in m and F[i][1].get(fk) is not None], 1. if u == " points" else .3, big=big, unit=u, show=3)
    save("tr11")
