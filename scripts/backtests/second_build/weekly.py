"""The weekly model, written again from the words in METHODS section 2, NUMBERS N1-N6, N128-N130, N176 and scripts/proj/README.md: raw nflverse files in, PPR points out.
  frame()  one row a player a game: what he had done before it, the betting line, the matchup, teammates out
  ours()   half ridge, half boosted trees (tight ends in two parts; backs also get the vacated work times his place on the depth chart)
  mixrows() / mixfit()   the learned correction on top of Sleeper + share x (ours - Sleeper), fit on 2018-2025
Second version. The first (commit 08b1b4c) filled the gaps in the words with guesses; after the first comparison (out/ss1_first_run.txt) I read the builder to see where it had chosen otherwise, and wrote its definitions in here in my own code (README, "What I changed"):
windows of 3 and 4 games stay inside a season; a game without expected points counts its real points; only games with a pass, carry, target or a point are learned from; a missing teammate leaves his season share, not his last four; this week's pool goes by the
team he last played for. ROUNDS: NUMBERS N5 says 300 rounds. The library stops early by itself once a fit has more than 10,000 rows, so the live RB, WR and TE fits don't run 300. "auto" does as the builder does, False runs what the words say.
Cached in SB_PRIV/work."""
import bisect, collections, os, pickle, sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as Boost
from common import *
WORK = os.path.join(PRIV, "work"); os.makedirs(WORK, exist_ok=True)
POS = ("QB", "RB", "WR", "TE"); PRIOR = dict(QB=15.5, RB=8.5, WR=8.5, TE=6.5)                   # P1
SHARE = dict(QB=.6, RB=.25, WR=.3, TE=.45)                                                      # N6
FIRST = 2013; ROUNDS = "auto"                                                                   # N1; see above


def cached(name, fn):
    p = os.path.join(WORK, name + ".pkl")
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    v = fn(); pickle.dump(v, open(p, "wb")); return v


def points(r):
    """PPR, 4 a passing TD, -2 an interception, -2 a lost fumble; and the 6-point version for passers (N151: -4 an interception, no 2-pointers)"""
    py, ptd, pi, ry, rtd, rec, cy, ctd = (num(r[c]) for c in ("passing_yards", "passing_tds", "passing_interceptions", "rushing_yards", "rushing_tds", "receptions", "receiving_yards", "receiving_tds"))
    fl = num(r["sack_fumbles_lost"]) + num(r["rushing_fumbles_lost"]) + num(r["receiving_fumbles_lost"]); two = num(r["passing_2pt_conversions"]) + num(r["rushing_2pt_conversions"]) + num(r["receiving_2pt_conversions"])
    rcv = rec + .1 * cy + 6 * ctd
    return .04 * py + 4 * ptd - 2 * pi + .1 * ry + 6 * rtd + rcv + 2 * two - 2 * fl + 6 * num(r["special_teams_tds"]), .04 * py + 6 * ptd - 4 * pi + .1 * ry + 6 * rtd - 2 * fl, rcv, .1 * ry + 6 * rtd, 6 * (rtd + ctd) + 4 * ptd


def raw_rows():
    """{player: [row]} for QB / RB / WR / TE, regular season 2012 on, in order; plus the games he was on the field for with nothing in the box score"""
    g2s, g2p, nm = ids(); p2g = {v: k for k, v in g2p.items()}; snap = collections.defaultdict(dict); xf = {}; pos = {}
    for y in range(2012, NOW + 1):
        for r in rows(f"snaps_{y}.csv"):
            if r.get("game_type") == "REG" and num(r["offense_snaps"]) > 0 and r["pfr_player_id"] in p2g: g = p2g[r["pfr_player_id"]]; snap[(y, int(r["week"]))][g] = (max(num(r["offense_pct"]), snap[(y, int(r["week"]))].get(g, (0,))[0]), tm(r["team"]))
        for r in rows(f"ep_{y}.csv"):
            if r["player_id"] not in ("", "NA") and r["total_fantasy_points_exp"] not in ("", "NA"): xf.setdefault((r["player_id"], y, int(float(r["week"]))), num(r["total_fantasy_points_exp"]))
    P = collections.defaultdict(list); T = collections.defaultdict(lambda: [0., 0.])
    for y in range(2012, NOW + 1):
        B = [r for r in rows(f"stats_{y}.csv") if r["season_type"] == "REG" and r["position"] in POS]
        for r in B: k = T[(y, int(r["week"]), tm(r["team"]))]; k[0] += num(r["carries"]); k[1] += max(num(r["receiving_air_yards"]), 0)
        for r in B:
            po = r["position"]; w = int(r["week"]); t = tm(r["team"]); k = T[(y, w, t)]; pid = r["player_id"]; pos[pid] = po; a, b, c, d, td = points(r); tg, ca, at = num(r["targets"]), num(r["carries"]), num(r["attempts"])
            P[pid].append(dict(s=y, w=w, tm=t, op=tm(r["opponent_team"]), pos=po, ppr=a, six=b, rcv=c, rush=d, rest=a - c - d, td=td, tgt=tg, car=ca, att=at, air=num(r["receiving_air_yards"]), xfp=xf.get((pid, y, w), a), snap=snap[(y, w)].get(pid, (0.,))[0],
                               tsh=num(r["target_share"]), csh=ca / k[0] if k[0] else 0., ash=max(num(r["receiving_air_yards"]), 0) / k[1] if k[1] else 0., wopr=num(r["wopr"]), used=at + ca + tg > 0 or a != 0))
    empty = [(pid, y, w, v[1]) for (y, w), d in snap.items() for pid, v in d.items() if pid in pos and not any(q["s"] == y and q["w"] == w for q in P[pid])]
    for v in P.values(): v.sort(key=lambda q: (q["s"], q["w"]))
    return dict(P=dict(P), empty=empty, g2s=g2s, nm=nm, pos=pos)


def injuries():
    """{(season, week): {player: (team, final status)}}"""
    I = collections.defaultdict(dict)
    for y in range(2012, NOW + 1):
        for r in rows(f"inj_{y}.csv"):
            if r["report_status"] in ("Out", "Doubtful", "Questionable") and (r["gsis_id"] not in I[(y, int(r["week"]))] or r["report_status"] != "Questionable"): I[(y, int(r["week"]))][r["gsis_id"]] = (tm(r["team"]), r["report_status"])
    return I


MOVED = {"LA": 2015, "LAC": 2016, "LV": 2019}                                                   # last season under the old code (STL, SD, OAK)
gone = lambda s, t: s <= MOVED.get(t, 0)


def allowed(P, lose=False):
    """points allowed to each position above that week's league average: {(season, team, position): [(week, points above average)]}. lose: as the live builder has it, without the games of offenses that have since moved (see frame)"""
    A = collections.defaultdict(float)
    for v in P.values():
        for q in v:
            if not (lose and gone(q["s"], q["tm"])): A[(q["s"], q["w"], q["op"], q["pos"])] += q["ppr"]
    wk = collections.defaultdict(list); D = collections.defaultdict(list)
    for (s, w, t, p), v in A.items(): wk[(s, w, p)].append((t, v))
    for (s, w, p), L in sorted(wk.items()):
        m = sum(v for _, v in L) / len(L)
        for t, v in L: D[(s, t, p)].append((w, v - m))
    return D

CORE = ["base", "ppr_l4", "ppr_sd", "ppr_c6", "xfp_l4", "xfp_sd", "xfp_c6", "pr_ppr", "pr_xfp", "pr_g", "g", "tgt_l4", "tgt_sd", "tsh_l4", "tsh_sd", "car_l4", "car_sd", "csh_l4", "att_l4", "air_l4", "wopr_l4", "imp", "fav", "total", "home", "dome", "edge", "vt", "vc",
        "snap_l3", "snap_l4", "snap_sd", "ash_l4", "ash_sd", "ppr_l3", "xfp_l3", "ppr_ew", "xfp_ew", "snap_ew", "tsh_ew", "csh_ew", "ash_ew", "ppr_l1", "oimp", "q"]
PARTS = [f"{c}_{h}" for c in ("rcv", "rush", "rest") for h in ("l4", "sd")]; EXTRA = ["wsd", "tddep", "gap"]; FLAGS = ["isQB", "isRB", "isWR"]; TIERF = ["tier_t", "tier_c", "vt_x_t", "vc_x_c"]


def frame(week=WEEK, lose=False):
    """every past game from 2013 with a stat line, every game on the field without one (kept apart), and this week's players: features known before kickoff.
    lose=True leaves out what the live builder loses: the schedule file calls the old Rams, Chargers and Raiders STL, SD and OAK, the stats file calls them LA, LAC and LV, so their games find no line, drop out of the training rows and out of what defenses allowed"""
    R = cached("raw2", raw_rows); P, G, I, D = R["P"], games(), injuries(), allowed(R["P"], lose); keys = {pid: [(q["s"], q["w"]) for q in v] for pid, v in P.items()}
    ask = [(pid, q["s"], q["w"], q["tm"], q, 1) for pid, v in P.items() for q in v if q["s"] >= FIRST] + [(pid, y, w, t, None, 0) for pid, y, w, t in R["empty"] if y >= FIRST]
    ask += [(pid, NOW, week, v[-1]["tm"], None, 2) for pid, v in P.items() if v[-1]["s"] == NOW and v[-1]["w"] >= week - 4 and (NOW, week, v[-1]["tm"]) in G]                                           # N3: a game in the last 4 weeks, for the team he last played for
    lost = collections.defaultdict(lambda: [0., 0.])
    for (s, w), d in I.items():                                                                 # teammates out who played in the last 3 weeks (N4): the season share of targets and carries they leave
        for p2, (_, st2) in d.items():
            if st2 not in ("Out", "Doubtful") or p2 not in P: continue
            i = bisect.bisect_right(keys[p2], (s, w)); h = [a for a in P[p2][:i] if a["s"] == s]                                                                                                               # his season shares going into his last game, as the builder has them
            if h and w - h[-1]["w"] <= 3:
                b = h[:-1]
                if b: lost[(s, w, h[-1]["tm"])][0] += sum(a["tsh"] for a in b) / len(b); lost[(s, w, h[-1]["tm"])][1] += sum(a["csh"] for a in b) / len(b)
    X, M = [], []; mean = lambda h, k, n=None: (lambda v: sum(a[k] for a in v) / len(v) if v else np.nan)(h[-n:] if n else h)
    for pid, s, w, t, q, kind in sorted(ask, key=lambda a: (a[0], a[1], a[2])):
        g = G.get((s, w, t))
        if not g or (lose and gone(s, t)): continue
        h = P[pid][:bisect.bisect_left(keys[pid], (s, w))]; po = q["pos"] if q else R["pos"][pid]; this = [a for a in h if a["s"] == s]; last = [a for a in h if a["s"] == s - 1]; f = {}
        W = .5 ** (np.arange(len(h))[::-1] / 4) if h else None                                  # half-life 4 games, every game he has played (N2)
        for k in ("ppr", "xfp", "snap", "tsh", "csh", "ash"): f[k + "_ew"] = float((np.array([a[k] for a in h]) * W).sum() / W.sum()) if h else np.nan
        for k in ("ppr", "xfp", "tgt", "tsh", "car", "csh", "att", "air", "wopr", "snap", "ash", "rcv", "rush", "rest"): f[k + "_l4"], f[k + "_sd"], f[k + "_l3"] = mean(this, k, 4), mean(this, k), mean(this, k, 3)
        n = len(this); f["pr_ppr"], f["pr_xfp"], f["pr_g"] = mean(last, "ppr"), mean(last, "xfp"), float(len(last)) if last else np.nan; f["ppr_c6"], f["xfp_c6"], f["ppr_l1"], f["g"] = mean(h, "ppr", 6), mean(h, "xfp", 6), mean(this, "ppr", 1), n
        an = f["pr_ppr"] if last else PRIOR[po]; f["base"] = n / (n + 4) * (f["ppr_sd"] if n else an) + 4 / (n + 4) * an                                                                                       # P1, P2
        dl = [x[1] for x in D.get((s, g["opp"], po), []) if x[0] < w]; f["edge"] = sum(dl) / (len(dl) + 4)                                                                                                     # P3
        f["vt"], f["vc"] = lost.get((s, w, t), (0., 0.)); f["q"] = 1. if I.get((s, w), {}).get(pid, ("", ""))[1] == "Questionable" else 0.
        f.update(imp=g["imp"], oimp=g["oimp"], fav=g["fav"], total=g["total"], home=g["home"], dome=g["dome"], wsd=float(np.std([a["ppr"] for a in this], ddof=1)) if n > 1 else np.nan, gap=(w - this[-1]["w"]) if this else 99)
        tp = sum(a["ppr"] for a in this); f["tddep"] = sum(a["td"] for a in this) / tp if tp > 0 else np.nan; f.update(isQB=po == "QB", isRB=po == "RB", isWR=po == "WR")
        X.append([np.nan if f[k] is None else float(f[k]) for k in CORE + PARTS + EXTRA + FLAGS]); M.append((pid, s, w, t, po, kind, *((q["ppr"], q["six"], q["rcv"], q["ppr"] - q["rcv"], q["used"]) if q else (0., 0., 0., 0., False))))
    X = np.array(X, float); ix = {n: i for i, n in enumerate(CORE + PARTS + EXTRA + FLAGS)}; rk = collections.defaultdict(list)
    for i, m in enumerate(M):
        if m[5] == 2 or m[10]: rk[(m[1], m[2], m[3])].append(i)
    tier = np.zeros((len(M), 4))
    for v in rk.values():                                                                       # N130: his team's top two by target share and top one by carry share, last 4 games
        for c, k, j in (("tsh_l4", 2, 0), ("csh_l4", 1, 1)):
            for i in sorted((i for i in v if X[i, ix[c]] == X[i, ix[c]]), key=lambda i: (-X[i, ix[c]], i))[:k]: tier[i, j] = 1
    tier[:, 2] = tier[:, 0] * X[:, ix["vt"]]; tier[:, 3] = tier[:, 1] * X[:, ix["vc"]]
    return dict(X=np.hstack([X, tier]), M=M, names=CORE + PARTS + EXTRA + FLAGS + TIERF, g2s=R["g2s"], nm=R["nm"])


class Half:
    """ridge (penalty 50 on standardized inputs) and boosted trees (depth 4, rate 0.04, up to 300 rounds, 40 rows a leaf, L2 5), averaged (N5)"""
    def __init__(s, X, y, seed=42):
        s.med = np.nanmedian(X, 0); A = np.where(np.isnan(X), s.med, X); s.m, s.sd = A.mean(0), A.std(0); s.sd = np.where(s.sd > 0, s.sd, 1); Z = (A - s.m) / s.sd; s.y0 = y.mean()
        s.b = np.linalg.solve(Z.T @ Z + 50. * np.eye(Z.shape[1]), Z.T @ (y - s.y0)); s.t = Boost(max_depth=4, learning_rate=.04, max_iter=300, min_samples_leaf=40, l2_regularization=5., early_stopping=ROUNDS, random_state=seed).fit(X, y)
    def line(s, X): return s.y0 + ((np.where(np.isnan(X), s.med, X) - s.m) / s.sd) @ s.b
    def __call__(s, X): return .5 * s.line(X) + .5 * s.t.predict(X)

LOG = {}


def ours(F, train, ask, seed=42, drop=()):
    """train, ask: row masks. Returns {row: (PPR, 6-point for passers)}. Learned only from games with a pass, carry, target or a point"""
    X, M, nm = F["X"], F["M"], F["names"]; po = np.array([m[4] for m in M]); y, six, rcv, oth = (np.array([m[k] for m in M]) for k in (6, 7, 8, 9)); train = train & np.array([m[10] for m in M]); o = {}; at = lambda L: [nm.index(n) for n in L if n not in drop]
    for p in POS:
        q = np.where(ask & (po == p))[0]
        if not len(q): continue
        k = train if p == "TE" else train & (po == p); v6 = [None] * len(q)
        if p == "TE": c = at(CORE + PARTS + FLAGS); a, b = Half(X[k][:, c], rcv[k], seed), Half(X[k][:, c], oth[k], seed); v = a(X[q][:, c]) + b(X[q][:, c]); LOG[p] = (int(k.sum()), a.t.n_iter_, b.t.n_iter_)      # N128: receiving points and the rest apart, each on every position's rows, then added
        else: c = at(CORE + (TIERF if p == "RB" else [])); h = Half(X[k][:, c], y[k], seed); v = h(X[q][:, c]); LOG[p] = (int(k.sum()), h.t.n_iter_)
        if p == "QB": v6 = np.maximum(Half(X[k][:, at(CORE)], six[k], seed)(X[q][:, at(CORE)]), 0)
        for i, a, b in zip(q, np.maximum(v, 0), v6): o[int(i)] = (float(a), None if b is None else float(b))
    return o


LINE = ("rec_tgt", "rec", "rec_yd", "rec_td", "rush_att", "rush_yd", "rush_td", "pass_att", "pass_cmp", "pass_yd", "pass_td", "pass_int", "fum_lost")


def sleeper_row(x):
    st_ = x.get("stats") or {}; v = st_.get("pts_ppr")
    if v is None: return None
    return float(v) - (float(st_.get("pass_int") or 0)), [float(st_.get(k) or 0) for k in LINE]                                    # Sleeper pays -1 an interception, ours -2


def archive():
    """{(season, week, sleeper id): (PPR at -2 an interception, stat line)}, 2018-2025. The older files' stored total counts an interception the other way (NOTES, R30-01), so a passer's points are worked out from his line"""
    A = {}
    for y in range(2018, NOW):
        for w in range(1, 19 if y >= 2021 else 18):
            for x in sleeper("projections", y, w):
                r = sleeper_row(x); p = (x.get("player") or {}).get("position")
                if r is None or p not in ("QB", "RB", "WR", "TE", "FB"): continue
                L = dict(zip(LINE, r[1])); v = r[0]
                if p == "QB": s_ = x["stats"]; v = .04 * L["pass_yd"] + 4 * L["pass_td"] - 2 * L["pass_int"] + .1 * L["rush_yd"] + 6 * L["rush_td"] - 2 * L["fum_lost"] + 2 * (float(s_.get("pass_2pt") or 0) + float(s_.get("rush_2pt") or 0)) + L["rec"] + .1 * L["rec_yd"] + 6 * L["rec_td"]
                A[(y, w, str(x["player_id"]))] = (v, r[1])
    return A


def masks(F): M = F["M"]; return np.array([m[1] for m in M]), np.array([m[2] for m in M]), np.array([m[5] for m in M])


def walk(F, first=2018):
    """ours for each season from fits on the seasons before it, and for this week from everything before it"""
    s, w, kind = masks(F); o = {}
    for y in range(first, NOW): o.update(ours(F, (kind == 1) & (s < y), (s == y) & (kind < 2)))
    o.update(ours(F, kind == 1, kind == 2)); print("   rows and rounds of the boosted half this week:", LOG, flush=True); return o


def mixrows(F, O, A):
    """the rows the correction learns from: Sleeper above 0, on the field, a number of ours (N3: a stat line in the last 4 weeks, or any last season in Weeks 1-2)"""
    M, X, nm = F["M"], F["X"], F["names"]; g2s = F["g2s"]; gi = nm.index("gap"); R, Q, Y = [], [], []
    for i, m in enumerate(M):
        pid, s, w, t, po, kind = m[:6]
        if s < 2018 or kind == 2 or i not in O: continue
        a = A.get((s, w, g2s.get(pid)))
        if a is None or a[0] <= 0 or not (X[i, gi] <= 4 or w <= 2): continue
        step = a[0] + SHARE[po] * (O[i][0] - a[0]); R.append(i); Q.append([a[0], O[i][0], step] + a[1]); Y.append(m[6] - step)
    return np.array(R), np.array(Q), np.array(Y)


def mixfit(F, R, Q, Y):
    """half ridge (penalty 3000, one a position), half boosted trees (depth 3, 150 rounds, rate 0.03, 200 rows a leaf, L2 50, all positions) (N176)"""
    X, M, nm = F["X"], F["M"], F["names"]; use = [nm.index(n) for n in CORE + PARTS + FLAGS + TIERF]; Z = np.hstack([Q, X[R][:, use]]); po = np.array([M[i][4] for i in R]); T = Boost(max_depth=3, learning_rate=.03, max_iter=150, min_samples_leaf=200, l2_regularization=50., early_stopping=False, random_state=0).fit(Z, Y); L = {}
    for p in POS:
        k = po == p; A = Z[k]; med = np.nanmedian(A, 0); med = np.where(np.isnan(med), 0, med); A = np.where(np.isnan(A), med, A); m, sd = A.mean(0), A.std(0); sd = np.where(sd > 0, sd, 1); B = (A - m) / sd; y0 = Y[k].mean(); L[p] = (med, m, sd, np.linalg.solve(B.T @ B + 3000 * np.eye(B.shape[1]), B.T @ (Y[k] - y0)), y0)
    def go(p, q, x):
        z = np.hstack([q, x[use]]); med, m, sd, b, y0 = L[p]; return .5 * (y0 + ((np.where(np.isnan(z), med, z) - m) / sd) @ b) + .5 * float(T.predict(z[None])[0])
    return go


def build(): F = cached("frame2", frame); O = cached("ours2", lambda: walk(F)); return F, O

if __name__ == "__main__":
    F, O = build(); M = F["M"]; print("rows", len(M), "of them this week", sum(m[5] == 2 for m in M))
    for y in range(2018, NOW):                                                                  # my own check on my own model: the average miss a season, no page number in it
        e = [abs(O[i][0] - m[6]) for i, m in enumerate(M) if m[1] == y and m[10] and i in O]; print(y, len(e), round(float(np.mean(e)), 3))
