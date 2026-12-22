"""The weekly model, written again from the words in METHODS section 2, NUMBERS N1-N6, N128-N130, N176 and scripts/proj/README.md: raw nflverse files in, PPR points out.
  frame()  one row a player a game: what he had done before it, the betting line, the matchup, teammates out
  ours()   half ridge, half boosted trees (tight ends in two parts; backs also get the vacated work times his place on the depth chart)
  mixrows() / mixfit()   the learned correction on top of Sleeper + share x (ours - Sleeper), fit on 2018-2025
Where the words leave a choice open the choice is mine and is marked (mine). Cached in SB_PRIV/work."""
import collections, os, pickle, sys
import numpy as np
from sklearn.ensemble import HistGradientBoostingRegressor as Boost
from common import *
WORK = os.path.join(PRIV, "work"); os.makedirs(WORK, exist_ok=True)
POS = ("QB", "RB", "WR", "TE"); PRIOR = dict(QB=15.5, RB=8.5, WR=8.5, TE=6.5)                   # P1
SHARE = dict(QB=.6, RB=.25, WR=.3, TE=.45)                                                      # N6
FIRST = 2013                                                                                    # N1
SER = ("ppr", "xfp", "snap", "tsh", "csh", "ash", "opp", "rcv")                                 # points, expected points, snap share, target / carry / air-yard share, chances (targets + carries + throws), receiving points


def cached(name, fn):
    p = os.path.join(WORK, name + ".pkl")
    if os.path.exists(p): return pickle.load(open(p, "rb"))
    v = fn(); pickle.dump(v, open(p, "wb")); return v


def points(r):
    """PPR, 4 a passing TD, -2 an interception, -2 a lost fumble; and the 6-point version for passers (N151: -4 an interception, no 2-pointers)"""
    py, ptd, pi, ry, rtd, rec, cy, ctd = (num(r[c]) for c in ("passing_yards", "passing_tds", "passing_interceptions", "rushing_yards", "rushing_tds", "receptions", "receiving_yards", "receiving_tds"))
    fl = num(r["sack_fumbles_lost"]) + num(r["rushing_fumbles_lost"]) + num(r["receiving_fumbles_lost"]); two = num(r["passing_2pt_conversions"]) + num(r["rushing_2pt_conversions"]) + num(r["receiving_2pt_conversions"])
    rcv = rec + .1 * cy + 6 * ctd
    return .04 * py + 4 * ptd - 2 * pi + .1 * ry + 6 * rtd + rcv + 2 * two - 2 * fl + 6 * num(r["special_teams_tds"]), .04 * py + 6 * ptd - 4 * pi + .1 * ry + 6 * rtd - 2 * fl, rcv


def raw_rows():
    """{player: [row]} for QB / RB / WR / TE, regular season 2012 on, in order; plus the games he was on the field for with nothing in the box score"""
    g2s, g2p, nm = ids(); p2g = {v: k for k, v in g2p.items()}; snap = collections.defaultdict(dict); xf = {}; pos = {}
    for y in range(2012, NOW + 1):
        for r in rows(f"snaps_{y}.csv"):
            if r.get("game_type") == "REG" and num(r["offense_snaps"]) > 0 and r["pfr_player_id"] in p2g: snap[(y, int(r["week"]))][p2g[r["pfr_player_id"]]] = (num(r["offense_pct"]), tm(r["team"]), r["position"])
        for r in rows(f"ep_{y}.csv"):
            if r["player_id"] not in ("", "NA"): xf[(r["player_id"], y, int(float(r["week"])))] = num(r["total_fantasy_points_exp"])
    P = collections.defaultdict(list); T = collections.defaultdict(lambda: [0., 0., 0.])
    for y in range(2012, NOW + 1):
        B = [r for r in rows(f"stats_{y}.csv") if r["season_type"] == "REG"]
        for r in B:
            k = T[(y, int(r["week"]), tm(r["team"]))]; k[0] += num(r["targets"]); k[1] += num(r["carries"]); k[2] += num(r["receiving_air_yards"])
        for r in B:
            po = "RB" if r["position"] in ("FB", "HB") else r["position"]
            if po not in POS: continue
            w = int(r["week"]); t = tm(r["team"]); k = T[(y, w, t)]; pid = r["player_id"]; pos[pid] = po; a, b, c = points(r)
            P[pid].append(dict(s=y, w=w, tm=t, op=tm(r["opponent_team"]), pos=po, ppr=a, six=b, rcv=c, oth=a - c, tgt=num(r["targets"]), car=num(r["carries"]), xfp=xf.get((pid, y, w), np.nan),
                               snap=snap[(y, w)].get(pid, (np.nan,))[0] if y >= 2013 else np.nan, tsh=num(r["targets"]) / k[0] if k[0] else 0., csh=num(r["carries"]) / k[1] if k[1] else 0., ash=num(r["receiving_air_yards"]) / k[2] if k[2] else 0., opp=num(r["targets"]) + num(r["carries"]) + num(r["attempts"])))
    empty = [(pid, y, w, v[1], pos[pid]) for (y, w), d in snap.items() for pid, v in d.items() if pid in pos and not any(q["s"] == y and q["w"] == w for q in P[pid])]
    for v in P.values(): v.sort(key=lambda q: (q["s"], q["w"]))
    return dict(P=dict(P), empty=empty, g2s=g2s, nm=nm, pos=pos)


def injuries():
    """{(season, week): {player: (team, final status)}}"""
    I = collections.defaultdict(dict)
    for y in range(2012, NOW + 1):
        for r in rows(f"inj_{y}.csv"):
            if r["game_type"] == "REG" and r["report_status"] in ("Out", "Doubtful", "Questionable"): I[(y, int(r["week"]))][r["gsis_id"]] = (tm(r["team"]), r["report_status"])
    return I


def allowed(P):
    """points allowed to each position above that week's league average, summed over the games before each week: {(season, team, position): [(week, points above average)]}"""
    A = collections.defaultdict(float)
    for v in P.values():
        for q in v: A[(q["s"], q["w"], q["op"], q["pos"])] += q["ppr"]
    teams = collections.defaultdict(set)
    for (s, w, t, p) in A: teams[(s, w)].add(t)
    D = collections.defaultdict(list)
    for (s, w), ts in sorted(teams.items()):
        for p in POS:
            m = sum(A.get((s, w, t, p), 0.) for t in ts) / len(ts)
            for t in ts: D[(s, t, p)].append((w, A.get((s, w, t, p), 0.) - m))
    return D

NAMES = [f"{k}_{x}" for k in ("l1", "l3", "l4", "sd", "pr", "ew") for x in SER] + ["c6", "base", "g", "gap", "wk", "imp", "oimp", "fav", "total", "home", "dome", "edge", "vt", "vc", "q", "wsd", "tdshare", "tgt4", "car4"]
FLAGS = ["isQB", "isRB", "isWR", "isTE"]; TIERF = ["tier_t", "tier_c", "vt_x_t", "vc_x_c"]


def frame(week=WEEK, statuses=None):
    """every past game from 2013 with a stat line, every game on the field without one (kept apart), and this week's players: features known before kickoff"""
    R = cached("raw", raw_rows); P, G, I, D = R["P"], games(), injuries(), allowed(R["P"])
    team_hist = collections.defaultdict(list)                                                   # (season, team) -> [(week, player, target share, carry share)] to find who is missing
    for pid, v in P.items():
        for q in v: team_hist[(q["s"], q["tm"])].append((q["w"], pid))
    ask = [(pid, q["s"], q["w"], q["tm"], q, 1) for pid, v in P.items() for q in v if q["s"] >= FIRST] + [(pid, y, w, t, None, 0) for pid, y, w, t, po in R["empty"] if y >= FIRST]
    g2s = R["g2s"]; s2g = {v: k for k, v in g2s.items()}; now_team = {}
    for x in page_feed():                                                                       # this week's players: Sleeper's team for him; a game in the last 4 weeks (N3)
        g = s2g.get(str(x["player_id"]))
        if g in P and x.get("team") and x["player"]["position"] in ("QB", "RB", "WR", "TE", "FB"): now_team[g] = tm(x["team"])
    for pid, t in now_team.items():
        if any(q["s"] == NOW and q["w"] >= week - 4 for q in P[pid]) and (NOW, week, t) in G: ask.append((pid, NOW, week, t, None, 2))
    X, M = [], []; l4share = {}
    def tail(h, k, n): v = [q[k] for q in h[-n:] if q[k] == q[k]]; return sum(v) / len(v) if v else np.nan
    order = sorted(ask, key=lambda a: (a[1], a[2])); hist = {pid: v for pid, v in P.items()}; keys = {pid: [(q["s"], q["w"]) for q in v] for pid, v in P.items()}
    import bisect
    for pid, s, w, t, q, kind in order:
        g = G.get((s, w, t))
        if not g: continue
        h = hist[pid][:bisect.bisect_left(keys[pid], (s, w))]; po = R["pos"][pid] if q is None else q["pos"]
        this = [a for a in h if a["s"] == s]; last = [a for a in h if a["s"] == s - 1]; f = []
        f += [tail(h, k, 1) for k in SER] + [tail(h, k, 3) for k in SER] + [tail(h, k, 4) for k in SER] + [tail(this, k, 99) for k in SER] + [tail(last, k, 99) for k in SER]
        e = h[-24:]; W = np.array([.5 ** (i / 4) for i in range(len(e))][::-1])                 # half-life 4 games, across seasons (N2)
        for k in SER:
            v = np.array([a[k] for a in e]); ok = v == v; f.append(float((v[ok] * W[ok]).sum() / W[ok].sum()) if ok.any() else np.nan)
        n = len(this); pr = sum(a["ppr"] for a in last) / len(last) if last else PRIOR[po]; base = (n * (sum(a["ppr"] for a in this) / n if n else 0) + 4 * pr) / (n + 4)      # P1, P2
        dl = [x for x in D.get((s, g["opp"], po), []) if x[0] < w]; edge = sum(x[1] for x in dl) / (len(dl) + 4)                                                              # P3
        out = [(p2, v2) for p2, v2 in I.get((s, w), {}).items() if v2[0] == t and v2[1] in ("Out", "Doubtful") and p2 != pid and p2 in P] if not (s == NOW and w == week) else [(p2, (t, 0)) for p2 in (statuses or {}).get(t, []) if p2 != pid and p2 in P]
        vt = vc = 0.
        for p2, _ in out:                                                                       # teammates out who played in the last 3 weeks (N4): the share of targets and carries they leave
            h2 = [a for a in P[p2][:bisect.bisect_left(keys[p2], (s, w))] if a["s"] == s and a["tm"] == t]
            if h2 and h2[-1]["w"] >= w - 3: vt += tail(h2, "tsh", 4); vc += tail(h2, "csh", 4)
        a4 = [a["ppr"] for a in this]; tdp = sum(a["ppr"] for a in this)
        f += [tail(h, "ppr", 6), base, n, (w - this[-1]["w"]) if this else 9, w, g["imp"], g["oimp"], g["fav"], g["total"], g["home"], g["dome"], edge, vt, vc, 1. if I.get((s, w), {}).get(pid, ("", ""))[1] == "Questionable" else 0.,
              float(np.std(a4)) if n > 1 else np.nan, 0., tail(h, "tgt", 4), tail(h, "car", 4)]
        X.append([np.nan if v is None else v for v in f] + [float(po == p) for p in POS]); M.append((pid, s, w, t, po, kind, *( (q["ppr"], q["six"], q["rcv"], q["oth"]) if q else (0., 0., 0., 0.))))
    X = np.array(X, float); ix = {n: i for i, n in enumerate(NAMES + FLAGS)}; rk = collections.defaultdict(list)
    for i, m in enumerate(M): rk[(m[1], m[2], m[3])].append(i)
    tier = np.zeros((len(M), 4))
    for v in rk.values():                                                                       # N130: his team's top two by target share and top one by carry share, last 4 games
        a = sorted(v, key=lambda i: -np.nan_to_num(X[i, ix["l4_tsh"]])); c = sorted(v, key=lambda i: -np.nan_to_num(X[i, ix["l4_csh"]]))
        for i in a[:2]: tier[i, 0] = 1
        for i in c[:1]: tier[i, 1] = 1
    tier[:, 2] = tier[:, 0] * X[:, ix["vt"]]; tier[:, 3] = tier[:, 1] * X[:, ix["vc"]]
    return dict(X=np.hstack([X, tier]), M=M, names=NAMES + FLAGS + TIERF, g2s=g2s, nm=R["nm"])


class Half:
    """ridge (penalty 50 on standardized inputs) and boosted trees (depth 4, rate 0.04, 300 rounds, 40 rows a leaf, L2 5), averaged (N5)"""
    def __init__(s, X, y, alpha=50., **kw):
        s.med = np.nanmedian(X, 0); s.med = np.where(np.isnan(s.med), 0, s.med); A = np.where(np.isnan(X), s.med, X); s.m, s.sd = A.mean(0), A.std(0) + 1e-9; Z = (A - s.m) / s.sd; s.y0 = y.mean()
        s.b = np.linalg.solve(Z.T @ Z + alpha * np.eye(Z.shape[1]), Z.T @ (y - s.y0)); s.t = Boost(**{**dict(max_depth=4, learning_rate=.04, max_iter=300, min_samples_leaf=40, l2_regularization=5., early_stopping=False, random_state=0), **kw}).fit(X, y)
    def line(s, X): return s.y0 + ((np.where(np.isnan(X), s.med, X) - s.m) / s.sd) @ s.b
    def __call__(s, X): return .5 * s.line(X) + .5 * s.t.predict(X)


def ours(F, train, ask):
    """train, ask: row masks. Returns {row: (PPR, 6-point for passers)}"""
    X, M, nm = F["X"], F["M"], F["names"]; po = np.array([m[4] for m in M]); y, six, rcv, oth = (np.array([m[k] for m in M]) for k in (6, 7, 8, 9)); o = {}
    core = [i for i, n in enumerate(nm) if n in NAMES and n not in ("wsd", "tdshare")]; fl = [nm.index(n) for n in FLAGS]; ti = [nm.index(n) for n in TIERF]; rl = [i for i in core if nm[i].endswith("_rcv")]; base = [i for i in core if i not in rl]
    for p in POS:
        q = np.where(ask & (po == p))[0]
        if not len(q): continue
        if p == "TE":                                                                           # N128: receiving points and the rest apart, each on every position's rows, then added
            c = base + rl + fl; v = Half(X[train][:, c], rcv[train])(X[q][:, c]) + Half(X[train][:, c], oth[train])(X[q][:, c])
        else:
            c = base + (ti if p == "RB" else []); k = train & (po == p); v = Half(X[k][:, c], y[k])(X[q][:, c])
        v = np.maximum(v, 0); v6 = [None] * len(q)
        if p == "QB": k = train & (po == p); v6 = np.maximum(Half(X[k][:, base], six[k])(X[q][:, base]), 0)
        for i, a, b in zip(q, v, v6): o[int(i)] = (float(a), None if b is None else float(b))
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


def walk(F, first=2018):
    """ours for each season from fits on the seasons before it, and for this week from everything before it"""
    M = F["M"]; s = np.array([m[1] for m in M]); w = np.array([m[2] for m in M]); kind = np.array([m[5] for m in M]); o = {}
    for y in range(first, NOW): o.update(ours(F, (kind == 1) & (s < y), (s == y) & (kind < 2))); print("  ours, season", y, "fit on", FIRST, "to", y - 1, flush=True)
    o.update(ours(F, (kind == 1) & ((s < NOW) | (w < WEEK)), kind == 2)); return o


def mixrows(F, O, A):
    """the rows the correction learns from: Sleeper above 0, on the field, a number of ours (N3: a stat line in the last 4 weeks, or any last season in Weeks 1-2)"""
    M, X, nm = F["M"], F["X"], F["names"]; g2s = F["g2s"]; gi = nm.index("gap"); ng = nm.index("g"); R, Q, Y, W = [], [], [], []
    for i, m in enumerate(M):
        pid, s, w, t, po, kind = m[:6]
        if s < 2018 or kind == 2 or i not in O: continue
        a = A.get((s, w, g2s.get(pid)))
        if a is None or a[0] <= 0: continue
        if not (X[i, ng] > 0 and X[i, gi] <= 4 or w <= 2): continue
        step = a[0] + SHARE[po] * (O[i][0] - a[0]); R.append(i); Q.append([a[0], O[i][0], step] + a[1]); Y.append(m[6] - step)
    return np.array(R), np.array(Q), np.array(Y)


def mixfit(F, R, Q, Y):
    """half ridge (penalty 3000, one a position), half boosted trees (depth 3, 150 rounds, rate 0.03, 200 rows a leaf, L2 50, all positions) (N176)"""
    X, M, nm = F["X"], F["M"], F["names"]; use = [i for i, n in enumerate(nm) if n not in ("wsd", "tdshare")]; Z = np.hstack([Q, X[R][:, use]]); po = np.array([M[i][4] for i in R]); T = Boost(max_depth=3, learning_rate=.03, max_iter=150, min_samples_leaf=200, l2_regularization=50., early_stopping=False, random_state=0).fit(Z, Y); L = {}
    for p in POS:
        k = po == p; A = Z[k]; med = np.nanmedian(A, 0); med = np.where(np.isnan(med), 0, med); A = np.where(np.isnan(A), med, A); m, sd = A.mean(0), A.std(0) + 1e-9; B = (A - m) / sd; y0 = Y[k].mean(); L[p] = (med, m, sd, np.linalg.solve(B.T @ B + 3000 * np.eye(B.shape[1]), B.T @ (Y[k] - y0)), y0)
    def go(p, q, x):
        z = np.hstack([q, x[use]]); med, m, sd, b, y0 = L[p]; return .5 * (y0 + ((np.where(np.isnan(z), med, z) - m) / sd) @ b) + .5 * float(T.predict(z[None])[0])
    return go


def build():
    F = cached("frame", frame); O = cached("ours", lambda: walk(F)); return F, O

if __name__ == "__main__":
    F, O = build(); M = F["M"]; print("rows", len(M), "of them this week", sum(m[5] == 2 for m in M))
    for y in range(2018, NOW):                                                                  # my own check on my own model: the average miss a season, no page number in it
        e = [abs(O[i][0] - m[6]) for i, m in enumerate(M) if m[1] == y and m[5] == 1 and i in O and m[2] > 0]; print(y, len(e), round(float(np.mean(e)), 3))
