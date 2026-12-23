"""Start/sit 4: kicker and D/ST projections, all 32 teams, from Sleeper's own box scores (the raw points) and nflverse's lines, by the two written formulas (How it works; NUMBERS P11-P13, N17, N18, N187).
usage: python3 ss4_kdst.py"""
from common import *
import ss1_proj as S1
G = games()
for w_, h_, a_, sp_, tot_, rf_, hs_, as__ in site("data/lines.json")["g"]:                      # the lines as they stood when the site was built (nflverse's, saved then): one game has moved since
    for t_, o_, k_ in ((tm(h_), tm(a_), 1), (tm(a_), tm(h_), -1)):
        g_ = G[(NOW, w_, t_)]; g_["fav"] = None if sp_ is None else k_ * sp_; g_["imp"], g_["oimp"] = (None, None) if sp_ is None or tot_ is None else (tot_ / 2 + k_ * sp_ / 2, tot_ / 2 - k_ * sp_ / 2)
KSTD = {"fgm_0_19": 3, "fgm_20_29": 3, "fgm_30_39": 3, "fgm_40_49": 4, "fgm_50p": 5, "fgmiss": -1, "xpm": 1, "xpmiss": -1}                                   # Sleeper's default kicker scoring
DSTD = {"sack": 1, "int": 2, "fum_rec": 2, "def_td": 6, "safe": 2, "blk_kick": 2, "ff": 1, "def_st_td": 6, "def_st_ff": 1, "def_st_fum_rec": 1, "st_td": 6, "st_ff": 1, "st_fum_rec": 1, "def_2pt": 0, "pts_allow_0": 10, "pts_allow_1_6": 7, "pts_allow_7_13": 4, "pts_allow_14_20": 1, "pts_allow_28_34": -1, "pts_allow_35p": -4}


FILE = False                                                                                   # True: the D/ST counts from data/stats/2026.json (play-by-play) in place of Sleeper's box scores; ten games of 448 differ, a point or two each


def filebox(R):
    d = site(f"data/stats/{NOW}.json")["def"]; o = collections.defaultdict(lambda: collections.defaultdict(float));
    for r in d["rows"]:
        r = dict(zip(d["cols"], r)); p = r["pa"]; t = "0" if p == 0 else "1_6" if p <= 6 else "7_13" if p <= 13 else "14_20" if p <= 20 else "21_27" if p <= 27 else "28_34" if p <= 34 else "35p"
        o[tm(r["tm"])][r["w"]] += R.get("pts_allow_" + t, 0) + sum(R.get(k, 0) * (r[c] or 0) for k, c in (("sack", "sack"), ("int", "int"), ("fum_rec", "fr"), ("ff", "ff"), ("def_td", "dtd"), ("safe", "sfty"), ("blk_kick", "blk"), ("def_2pt", "d2pt"))) + R.get("def_st_td", 0) * r["sttd"] + R.get("def_st_fum_rec", 0) * r["stfr"] + R.get("def_st_ff", 0) * r["stff"]
    return o


def box(R, what):
    """{team: {week: points}} this season from Sleeper's box scores in scoring R; a team's kickers added together"""
    if FILE and what == "DEF": return filebox(R)
    o = collections.defaultdict(lambda: collections.defaultdict(float))
    for w in range(1, WEEK):
        for x in sleeper("stats", NOW, w):
            p = (x.get("player") or {}).get("position"); s = x.get("stats") or {}
            if p != what or not s or not x.get("team") or (NOW, w, tm(x["team"])) not in G: continue
            if what == "K" and not any(s.get(k) for k in ("fga", "xpa")): continue
            o[tm(x["team"])][w] += score(s, R)
    if what == "K":                                                                             # a game without a kick is a game with 0 (one so far this season)
        for (y, w, t), g in G.items():
            if y == NOW and g["done"]: o[t][w] += 0.
    return o


def ratings():
    """each team's last 6 posted lines, coming games included: (its implied total, its opponents') averaged; and the average of all those lines, which is what both formulas call the league's average implied total (the words don't say so: first run, README)"""
    R = {}
    for t in {k[2] for k in G if k[0] == NOW}: L = [q for w in range(18, 0, -1) for q in [G.get((NOW, w, t))] if q and q["imp"] is not None][:6]; R[t] = ([q["imp"] for q in L], [q["oimp"] for q in L])
    al = [v for x, _ in R.values() for v in x]; return {t: (sum(x) / len(x), sum(y) / len(y)) for t, (x, y) in R.items()}, sum(al) / len(al)


def implied(w, t):
    """(his team's implied total, the opponent's) from the posted line; none posted: both teams' ratings, 0.8 a side for home (N17)"""
    g = G[(NOW, w, t)]
    if g["imp"] is not None: return g["imp"], g["oimp"]
    r, lg = ratings(); h = .8 if g["home"] else -.8; o = g["opp"]; return r[t][0] + r[o][1] - lg + h, r[o][0] + r[t][1] - lg - h


def league_imp(): return ratings()[1]


def kicker(R, w=WEEK):
    B, S = box(R, "K"), box(KSTD, "K"); al = [v for t in B.values() for v in t.values()]; avg = sum(al) / len(al); sl = [v for t in S.values() for v in t.values()]; f = avg / (sum(sl) / len(sl)); li = league_imp(); o = {}
    for t in {k[2] for k in G if k[0] == NOW}:
        g = G.get((NOW, w, t))
        if not g: continue
        n = len(B[t]); own = (sum(B[t].values()) + 8 * avg) / (n + 8); a, b = implied(w, t); o[t] = avg + .1914 * (own - avg) + f * (.0756 * (a - li) + .069 * (a - b) + .3668 * g["fixed"] - .3464 * (1 if w >= 13 and g["outdoor"] else 0) - .0714)
    return o


def defense(R, w=WEEK):
    B = box(R, "DEF"); al = [v for t in B.values() for v in t.values()]; A = sum(al) / len(al); li = league_imp(); o = {}; eff = collections.defaultdict(list)
    for d, v in B.items():
        for k, pt in v.items(): rest = [z for j, z in v.items() if j != k]; eff[G[(NOW, k, d)]["opp"]].append(pt - sum(rest) / len(rest))             # what this defense scored on that offense above its average in its other games (PAE)
    for t in {k[2] for k in G if k[0] == NOW}:
        g = G.get((NOW, w, t))
        if not g: continue
        own = (sum(B[t].values()) + 16 * A) / (len(B[t]) + 16); e = eff[g["opp"]]; opp = sum(e) / (len(e) + 8); a, b = implied(w, t); o[t] = A + .172 * (own - A) + .15 * opp - A / 6.16 * (.406 * (b - li) + .062)
    return o

if __name__ == "__main__":
    keys = {t: [k for k in S1.rules(t) if k.startswith("def_") and k not in DSTD] for t in "ABCDEF"}; print("   defense scoring keys outside the standard ones, by league:", {t: v for t, v in keys.items() if v})
    for name, R in [("ppr", None)] + [("league_" + t, S1.rules(t)) for t in "ABCDEF"]:
        lab = "standard scoring" if R is None else name.replace("league_", "League "); C = S1.cap(name); slots = [] if R is None else S1.rules and next(d["roster_positions"] for u, d in page_sleeper(f"/v1/league/{S1.LG[name[-1]]}").items() if u.rstrip("/").endswith(S1.LG[name[-1]]))
        KR, DR = (R if "K" in slots else KSTD), (R if "DEF" in slots else DSTD)
        if R is not None and "K" not in slots and "DEF" not in slots: continue                                                             # the page shows standard scoring there: the first line covers it
        k, d = kicker(KR), defense(DR); tk = lambda r: tm(r["txt"].split("·")[1].split()[0])
        out = {r["txt"] for r in C["K"] if " Out" in r["txt"] or " IR" in r["txt"] or " Doubtful" in r["txt"]}
        compare("4 kickers and D/ST", f"kickers, {lab}" + (" (its own)" if R and "K" in slots else ""), [(r["txt"], float(k[tk(r)]) if r["txt"] not in out else 0., S1.pn(r["proj"])) for r in C["K"]], 0, exact=True, unit=" points", show=5)
        compare("4 kickers and D/ST", f"D/ST, {lab}" + (" (its own)" if R and "DEF" in slots else ""), [(r["txt"], float(d[tk(r)]), S1.pn(r["proj"])) for r in C["DST"]], 0, exact=True, unit=" points", show=5)
        if R is None or "DEF" in slots:
            FILE = True; d2 = defense(DR); FILE = False; compare("4 kickers and D/ST", f"D/ST, {lab}, scored games from the stats file (play-by-play), its known keys only", [(r["txt"], float(d2[tk(r)]), S1.pn(r["proj"])) for r in C["DST"]], 0, exact=True, unit=" points", show=5)
    save("ss4")
