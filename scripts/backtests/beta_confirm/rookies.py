"""Rookies 2.0 Beta worked out again from the raw files, sharing no code with what built it (Dec 22 2026: the confirmation pass, done by Claude because Gemini was out of usage; the owner's call).

    python3 rookies.py RAW_DIR [repo root]      # prints one line a check, exits 1 if any is off. RAW_DIR: the folder rookies_v2/refresh.py fills

Who is on the page, every game in its box, points a game, every result, career line, the tier tables and the comparison card are counted again and have to match. The 2025 and 2026 odds are fit again (own solver, random draws where the
lab uses a grid or a formula) and have to land within a couple of points. This season's class is read off the week it has reached: each rookie at his own team's game, and at the end of the rookie year once the weeks his hit counts are over (17, or 18 for a
quarterback; the career rule waits for Week 18 everywhere). Draft-day odds are taken from the Prospects 2.0 Beta file, which prospects.py checks. Past classes' odds: rookies_v2/recheck.py.
"""
import collections, math, os, sys
if __name__ == "__main__" and "--years13" not in sys.argv: sys.exit("This second build is of the Years 1-3 odds the tab showed until Dec 28 2026. The tab shows Years 2-4 now (rookies_v2/PLAN.md, Amendments 6 and 7) and needs its own second build. Nothing was checked.")
import numpy as np
from common import *
RAW, ROOT = sys.argv[1], os.path.abspath(sys.argv[2]) if len(sys.argv) > 2 else os.path.abspath(os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "..", ".."))
R = Raw(RAW, 2011); D, P = table(os.path.join(ROOT, "data", "rookies-beta.json")); _, PRO = table(os.path.join(ROOT, "data", "prospects-beta.json")); LAB = os.path.join(ROOT, "scripts", "backtests", "rookies_v2"); rng = np.random.default_rng(7); PATHS = 20000; EVEN = range(2, 31, 2)
def fifty(p, floor):      # the mark where the odds fall through 50%
    if np.isnan(p[0]): return np.nan
    x, y = np.r_[0, EVEN], np.r_[100, p]; j = int(np.argmax(y < 50)) if (y < 50).any() else len(y) - 1; return max(floor, x[j] if y[j] >= 50 else x[j - 1] + (x[j] - x[j - 1]) * (y[j - 1] - 50) / (y[j - 1] - y[j]))

LAST = min(R.open[NOW], default=19) - 1      # the last week with every game played
AWAY = {"RES", "RSR", "RSN", "PUP", "NWT", "SUS", "EXE", "NFI"}; YEARS = [y for y in range(FIRST, NOW + 1) if y != HELD]
SPEC = {"WR": dict(m=[10, 12, 14, 16, 18, 20], h=14, s=12, t=16, need=7), "RB": dict(m=[10, 12, 14, 16, 18, 20], h=14, s=12, t=16, need=7, C=.3), "TE": dict(m=[8, 10, 12, 14, 16, 18], h=12, s=10, t=14, need=7), "QB": dict(m=[16, 18, 20, 22, 24, 26], h=20, s=16, t=24, need=8, C=.03)}

# ---------------------------------------------------------------- every rookie-year game in one box: P a stat line (QB: a pass or a run), S on the field without one, H out, B not used
ids = {r["gsis_id"] for v in R.draft.values() for r in v if r["gsis_id"].startswith("00-")}; ROS, INJ, SNAP = collections.defaultdict(list), {}, set(); pfr = {r["pfr_id"]: r["gsis_id"] for r in R.rows("players.csv") if r.get("pfr_id") and r.get("gsis_id")}
for y in YEARS:
    for r in R.rows(f"roster_week_{y}.csv"):
        if r["gsis_id"] in ids and r["game_type"] == "REG": ROS[(r["gsis_id"], y, int(float(r["week"])))].append((code(r["team"]), r["status"], r.get("status_description_abbr")))
    for r in R.rows(f"injuries_{y}.csv"):
        if r["gsis_id"] in ids and r["game_type"] == "REG": INJ[(r["gsis_id"], y, int(float(r["week"])))] = r["report_status"] in ("Out", "Doubtful", "Questionable") or r["practice_status"][:3] in ("Did", "Lim")
    if y >= 2013: SNAP |= {(pfr.get(r["pfr_player_id"]), y, int(r["week"])) for r in R.rows(f"snaps_{y}.csv") if r["game_type"] == "REG" and num(r["offense_snaps"]) > 0}


def boxes(pos, y, pick):
    d = R.by[(pos, y, pick)]; g = d["gsis_id"]; L = R.W[g].get(y, {}); home = collections.Counter(l[6] for l in L.values()).most_common(1)[0][0] if L else code(d["team"]); out = []
    best = (lambda x: {"ACT": 0, "INA": 1, "RES": 2, "PUP": 2}.get(x[1], 3)) if y >= 2016 else (lambda x: {"A01": 0, "I01": 1}.get(x[2], 2))
    for w in range(1, (18 if pos == "QB" else 17) + 1):
        q = ROS.get((g, y, w)); x = min(q, key=best) if q else None; tm = L[w][6] if w in L else x[0] if x else home; got = [b for b, _ in out]
        if w not in R.games.get((y, tm), []): continue
        if w in L and (pos != "QB" or L[w][4] + L[w][5] > 0): b = "P"
        elif w in L or (g, y, w) in SNAP: b = "S"
        elif not g.startswith("00-"): b = "B"
        elif x is None: b = "H" if int(d["round"]) <= 3 or "P" in got[-3:] or (got and got[-1] == "H") else "B"
        else: b = "H" if INJ.get((g, y, w)) or (y >= 2016 and x[1] in AWAY) else "B"
        out.append((b, R.pts(pos, L[w]) if w in L else 0.0))
    return out


for pos, S in SPEC.items():
    V, rows = P[pos]; page = {(r["yr"], r["pk"]): r for r in rows}; mine = {(y, int(r["pick"])) for y in YEARS for r in R.draft[(pos, y)]}; print(f"\n{pos}")
    say(mine == set(page), f"the same {len(page)} drafted players as the draft file"); H = S["h"]; fin = LAST >= (18 if pos == "QB" else 17); say(D["through"] == LAST and V["over"] == fin, f"through Week {LAST}, the last one with every game played, and this season's class {'stands at the end of its rookie year' if fin else 'is still in its rookie year'}")
    X = {}; off = collections.defaultdict(list)
    for (y, pk), r in page.items():
        g = R.by[(pos, y, pk)]["gsis_id"]; b = boxes(pos, y, pk); X[(y, pk)] = b; c = collections.Counter(k for k, _ in b); played = [v for k, v in b if k == "P"]; ppg = down(sum(played) / len(played)) if played else None
        if (r["g"], r["os"], r["hu"], r["be"]) != (c["P"], c["S"], c["H"], c["B"]) or (y == NOW and r["k"] != len(b)): off["games in their boxes"].append((r["n"], y, dict(c)))
        if r["pg"] != ppg: off["points a game"].append((r["n"], y, ppg, r["pg"]))
        if y <= DONE:
            v, ys = R.result(pos, g, y); C = [q for q in R.career(pos, g, y)]; m = max(C); year1 = ppg if pos == "QB" and ys[0] > 0 else down(ys[0])
            if [year1, down(ys[1]), down(ys[2])] != r["y"] or down(v) != r["b"]: off["results"].append((r["n"], y, ys, r["y"], r["b"]))
            if (down(m[0]) if m[0] > 0 else None, m[1] if m[0] > 0 else None, sum(q >= H - 1e-9 for q, _ in C)) != (r["bs"], r["bsy"], r["hs"]): off["careers"].append((r["n"], y, m, r["bs"], r["bsy"], r["hs"]))
        if r["dd"] != next(q["h"] for q in PRO[pos][1] if (q["yr"], q["pk"]) == (y, pk)): off["draft-day odds, against the prospects tab"].append((r["n"], y))
    for k in ("games in their boxes", "points a game", "results", "careers", "draft-day odds, against the prospects tab"): say(not off[k], f"{k}: {len(page) - len(off[k])} of {len(page)} match" + (f", not {off[k][:3]}" if off[k] else ""))
    # the tier table and the comparison card
    past = [r for r in rows if r["yr"] <= DONE and r["g"] >= 2 and r["h"] is not None]
    for r in past: g = R.by[(pos, r["yr"], r["pk"])]["gsis_id"]; r["B"], r["Y"] = R.result(pos, g, r["yr"]); r["ANY"] = max(R.career(pos, g, r["yr"]))[0]
    bad = []
    for t in V["matrix"]:
        q = [r for r in past if r["tier"] == t["tier"]]; got = dict(n=len(q), hit=[sum(r["B"] >= k - 1e-9 for r in q) for k in V["marks"]], any=[sum(r["ANY"] >= k - 1e-9 for r in q) for k in V["marks"]], now={str(y): sum(r["yr"] == y and r["tier"] == t["tier"] for r in rows) for y in (2026, 2025)}); bad += [(t["tier"], k) for k in got if got[k] != t[k]]
    say(not bad, f"the tier table, both halves and the newer counts, over {len(past)} rookies" + (f": off at {bad}" if bad else ""))
    odds = {(int(r["yr"]), int(r["pick"])): r for r in __import__("csv").DictReader(open(os.path.join(LAB, f"{pos.lower()}_odds.csv")))}; G = V["grade"]; Q = [r for r in past if r["yr"] >= G["classes"][0]]; y = np.array([r["B"] >= H - 1e-9 for r in Q]); at = lambda c: np.array([float(odds[(r["yr"], r["pk"])][c]) for r in Q]); over = np.array([pos == "QB" and r["Y"][0] >= H - 1e-9 for r in Q])
    A = dict(new=auc(y, at(f"new{H}")), live=auc(y, np.where(over, 100, at(f"live{H}"))), ppg=auc(y, [r["pg"] for r in Q]), draft=auc(y, [r["dd"] for r in Q])); L = lambda p: -np.where(y, np.log(np.clip(p / 100, .001, .999)), np.log(1 - np.clip(p / 100, .001, .999))); d = L(at(f"new{H}")) - L(at(f"live{H}")); yr = np.array([r["yr"] for r in Q]); won = sum(d[yr == c].sum() < 0 for c in set(yr))
    say(len(Q) == G["n"] and y.sum() == G["hits"] and won == G["better"] and all(abs(A[k] - G["auc"][k]) < .002 for k in A), f"the comparison: {len(Q)} rookies, {y.sum()} hits, closer in {won} of {len(set(yr))} classes, AUC " + ", ".join(f"{k} {v:.3f}" for k, v in A.items()))
    # the odds of the 2025 and 2026 rookies
    pl = sorted(page); yr = np.array([y for y, _ in pl]); tr = yr <= DONE; pre = lgt(np.array([page[k]["dd"] for k in pl]) / 100); gid = [R.by[(pos, *k)]["gsis_id"] for k in pl]; res = [R.result(pos, g, y) if y <= DONE else (np.nan, [R.season(pos, g, y, 18 if pos == "QB" else 17, S["need"]) if y < NOW or fin else 0.0, np.nan, np.nan]) for g, y in zip(gid, yr)]
    Y = np.array([q[1] for q in res]); hit = np.array([q[0] for q in res]); nxt = np.nan_to_num(Y[:, 1:]); nxt = nxt.max(1) if pos == "QB" else nxt.mean(1); best = np.array([max(R.career(pos, g, y))[0] if y <= DONE else np.nan for g, y in zip(gid, yr)]); l1 = np.array([R.season(pos, g, y, 18, 8) if y < NOW or LAST >= 18 else 0.0 for g, y in zip(gid, yr)])
    stand = np.array([0 if y < NOW or fin else min(len(X[(y, pk)]), 16 if pos == "QB" else 15) for y, pk in pl])      # the game this season's rookies stand at; 0: the end. A game more than that (no bye, after a move) counts with the one before

    def state(k):
        w = [X[q][:k] if k and s != k else X[q] for q, s in zip(pl, stand)]; c = lambda s: np.array([sum(b in s for b, _ in g) for g in w], float); use = "P" if pos == "QB" else "PSB"; n = c(use); tg = np.array([max(len(g), 1) for g in w], float); tot = np.array([sum(v for _, v in g) for g in w]); G_ = c("P")
        return dict(P=G_, n=n, pts=tot, ppg=tot / np.maximum(G_, 1), A=G_ / tg, t=(tg if k is None else np.full(len(pl), k)) / 17, on=np.array([bool(g) and g[-1][0] in "PS" for g in w], float), var=np.array([np.var([v for b, v in g if b in use], ddof=1) if m >= 4 else np.nan for g, m in zip(w, n)]))
    KS = list(range(4, 16)) + [None]; St = {k: state(k) for k in KS + sorted({int(s) for s in stand if s} - set(KS))}

    def shown(s):      # points a game, pulled toward what his draft-day odds say
        n, A = s["n"], one(pre[:, None]); fit = lambda q: np.linalg.lstsq(A[q] * np.sqrt(n[q])[:, None], s["pts"][q] / np.maximum(n[q], 1) * np.sqrt(n[q]), rcond=None)[0]; q = tr & (n >= 4); e = s["pts"][q] / n[q] - A[q] @ fit(q); ok = ~np.isnan(s["var"][q]); v = np.average(s["var"][q][ok], weights=n[q][ok])
        pull = v / max(np.average(e ** 2, weights=n[q]) - v * q.sum() / n[q].sum(), .5); return (s["pts"] + pull * np.maximum(A @ fit(tr), 0)) / (n + pull)

    def live(label, k, marks=None):      # the live rookie model aimed at this tab's hit: one logistic over every team game
        F = lambda j: (lambda x, t: np.hstack([x, x * t, t, t * t]))(np.column_stack([pre, St[j]["ppg"], St[j]["A"]]), St[j]["t"][:, None]); T = np.vstack([F(j)[tr & (St[j]["P"] >= 2)] for j in KS]); lab = np.concatenate([label[tr & (St[j]["P"] >= 2)] for j in KS])
        o = np.minimum.accumulate(np.column_stack([logit(T, lab >= m - 1e-9, S["C"])(F(k)) if (lab >= m - 1e-9).any() else np.zeros(len(pl)) for m in (marks or S["m"])]), 1) * 100; o[St[k]["P"] < 2] = np.nan; return o

    def width(m, e, lo): c = np.linalg.lstsq(one(m[:, None]), np.abs(e) * np.sqrt(np.pi / 2), rcond=None)[0]; return lambda q: np.maximum(c[0] + c[1] * q, lo)

    def new(k, who):      # Years 1-3 played out from past rookies' misses
        s = St[k]; a = shown(s); B = np.column_stack([pre, a]); y1, y2, y3 = Y[tr].T; p1, p2, p3 = y1 > 0, y2 > 0, y3 > 0; add = lambda A, v: np.column_stack([A, v, v > 0]); X2 = add(B[tr], y1); X3 = add(X2, y2); g2, g3 = logit(X2, p2, 1), logit(X3, p3, 1); m2, m3 = line(X2[p2], y2[p2]), line(X3[p3], y3[p3])
        e2, e3 = y2[p2] - m2(X2[p2]), y3[p3] - m3(X3[p3]); s2, s3 = width(m2(X2[p2]), e2, 1.5), width(m3(X3[p3]), e3, 1.5); u2, u3 = e2 / s2(m2(X2[p2])), e3 / s3(m3(X3[p3])); out = {}
        if k:
            F = np.column_stack([pre, a, s["ppg"]]); m1 = line(F[tr][p1], y1[p1]); e1 = y1[p1] - m1(F[tr][p1]); s1 = width(m1(F[tr][p1]), e1, .3); u1 = e1 / s1(m1(F[tr][p1])); wait = (s["P"] < S["need"]) & (s["P"] + 16 - k >= S["need"]); G_ = np.column_stack([a, s["P"], s["on"]]); gets = np.where(s["P"] >= S["need"], 1.0, 0.0)
            if 0 < p1[wait[tr]].sum() < wait[tr].sum(): gets[wait & ~tr] = logit(G_[tr][wait[tr]], p1[wait[tr]], 1)(G_[wait & ~tr])
        for i in who:
            if k: q = m1(F[i:i + 1])[0]; d1 = np.where(rng.random(PATHS) < gets[i], np.maximum(q + s1(q) * rng.choice(u1, PATHS), .1), 0.0)
            else: d1 = np.full(PATHS, Y[i, 0])
            Z2 = add(np.repeat(B[i:i + 1], PATHS, 0), d1); m = m2(Z2); d2 = np.where(rng.random(PATHS) < g2(Z2), np.maximum(m + s2(m) * rng.choice(u2, PATHS), .1), 0.0); Z3 = add(Z2, d2); m = m3(Z3); d3 = np.where(rng.random(PATHS) < g3(Z3), np.maximum(m + s3(m) * rng.choice(u3, PATHS), .1), 0.0)
            b2 = np.sort(np.column_stack([d1, d2, d3]), 1)[:, 1:].mean(1); out[i] = 100 * np.array([(b2 >= m - 1e-9).mean() for m in S["m"]]), 100 * ((d2 + d3) / 2 >= H - 1e-9).mean(), float(np.median(b2))
        return out
    def this_year(k, who, H=H):      # the career number's first half: does this season end at the mark over 8+ games, Week 18 in? The team games left, played out at random
        w = [X[q][:k] if k and s != k else X[q] for q, s in zip(pl, stand)]; P = [[v for b, v in g if b == "P"] for g in w]; n = np.array([len(p) for p in P], float); tot = np.array([sum(v for _, v in g) for g in w]); avg = tot / np.maximum(n, 1); var = np.array([np.var(p, ddof=1) if len(p) >= 4 else np.nan for p in P]); q = tr & (n >= 4)
        A = one(pre[:, None]); fit = lambda t: np.linalg.lstsq(A[t] * np.sqrt(n[t])[:, None], avg[t] * np.sqrt(n[t]), rcond=None)[0]; grow = (var[q] * n[q]).sum() / (avg[q] * n[q]).sum(); v = np.average(var[q], weights=n[q]); pull = v / max(np.average((avg[q] - A[q] @ fit(q)) ** 2, weights=n[q]) - v * q.sum() / n[q].sum(), .5); mu = np.maximum((tot + pull * np.maximum(A @ fit(tr & (n > 0)), 0)) / (n + pull), .1)
        steps = [(b[t - 1][0] == "P", sum(x == "P" for x, _ in b[:t]) / t, b[t][0] == "P") for q_, t_ in zip(pl, tr) if t_ for b in [X[q_]] for t in range(4, len(b))]; Z = np.array(steps, float); plays = logit(np.column_stack([Z[:, 0], Z[:, 1], Z[:, 0] * Z[:, 1]]), Z[:, 2], 1); out = {}
        for i in who:
            sh = n[i] / max(len(w[i]), 1); stay, back = plays(np.array([[1, sh, sh]]))[0], plays(np.array([[0, sh, 0]]))[0]; on = np.full(PATHS, bool(w[i]) and w[i][-1][0] == "P"); more = np.zeros(PATHS)
            for _ in range(max(17 - len(w[i]), 0)): on = rng.random(PATHS) < np.where(on, stay, back); more += on
            level = rng.normal(mu[i], np.sqrt(grow * mu[i] / (n[i] + pull)), PATHS); total = tot[i] + more * level + np.sqrt(more * grow * mu[i]) * rng.standard_normal(PATHS); games = n[i] + more; out[i] = float(np.mean((games >= 8) & (total >= (H - 1e-9) * games)))
        return out
    gaps = collections.defaultdict(list); tiers = []; cut = lambda o: next(n for n, c in (("A", 50), ("B", 25), ("C", 10), ("D", 0)) if o >= c); iH, iS, iT = (S["m"].index(S[q]) for q in "hst")
    for season, k in [(NOW, int(s) or None) for s in sorted(set(stand[yr == NOW]))] + [(2025, None)]:
        who = np.where((yr == season) & ((stand == (k or 0)) | (season != NOW)))[0]; a = shown(St[k]); known = k is None and (season < NOW or LAST >= 18); q = tr & (yr <= 2020) & ~(l1 >= H - 1e-9); later = logit(np.column_stack([pre, a])[q], best[q] >= H - 1e-9, .3)(np.column_stack([pre, a])); first = {i: float(l1[i] >= H - 1e-9) for i in who} if known else this_year(k, who); car = {i: 100 * (first[i] + (1 - first[i]) * later[i]) for i in who}
        O = new(k, who) if V["shows"] == "new" else (lambda o, n, f: {i: (o[i], n[i][iH], fifty(f[i], Y[i, 0] / (1 if pos == 'QB' else 2) if k is None else 0)) for i in who})(live(hit, k), live(nxt, k), live(hit, k, EVEN))
        c_ = np.zeros((len(pl), 6))      # his career odds at all six marks, the same way
        for j, m in enumerate(S["m"]):
            e = tr & (yr <= 2020) & ~(l1 >= m - 1e-9); after = logit(np.column_stack([pre, a])[e], best[e] >= m - 1e-9, .3)(np.column_stack([pre, a])); now_ = {i: float(l1[i] >= m - 1e-9) for i in who} if known else this_year(k, who, m)
            for i in who: c_[i, j] = 100 * (now_[i] + (1 - now_[i]) * after[i])
        c_[:, iH:] = np.minimum.accumulate(c_[:, iH:], 1); c_[:, iH::-1] = np.maximum.accumulate(c_[:, iH::-1], 1)      # six fits can cross; the hit's stays put
        for i in who:
            r = page[pl[i]]; o, n, mid = O[i]; o = np.where(Y[i, 0] >= np.array(S["m"]) - 1e-9, 100.0, o) if pos == "QB" and k is None and Y[i, 0] > 0 else o
            if r["h"] is None: say(np.isnan(o[iH]), f"{r['n']} {season}: no odds, as he has under two games") if not np.isnan(o[iH]) else None; continue
            for key, v in (("h", o[iH]), ("s", o[iS]), ("t", o[iT]), ("nx", min(n, o[iH])), ("c", max(car[i], o[iH]))): gaps[key] += [(abs(v - r[key]), r["n"], season, round(float(v), 1), r[key])] if r[key] is not None else []
            gaps["p"].append((abs(max(mid, 1) - max(r["p"], 1)), r["n"], season, round(float(mid), 2), r["p"])); gaps["m"] += [(abs(v - w), r["n"], season, round(float(v), 1), w) for v, w in zip(o, r["m"])]
            if r["a"] is not None: gaps["a"] += [(abs(max(c_[i, j], o[j]) - w), r["n"], season, round(float(max(c_[i, j], o[j])), 1), w) for j, w in enumerate(r["a"])]
            if cut(down(o[iH])) != r["tier"]: tiers.append((r["n"], season, round(float(o[iH]), 1), r["h"]))
    # (Dec 22, the opened row) his projection: the middle of these seasons played out at random, or for the live model where its own odds at the even marks fall to 50%. Under 1 the page prints "Under 1"
    g = sorted(gaps["p"], reverse=True); say(np.median([x[0] for x in g]) < .15 and sum(x[0] >= .5 for x in g) <= len(g) // 20, f"2025-26 projections: {len(g)} rebuilt, typical gap {np.median([x[0] for x in g]):.2f} points a game, {sum(x[0] >= .5 for x in g)} off by half a point or more, largest {g[0][0]:.1f} ({g[0][1]}: {g[0][3]} here, {g[0][4]} on the page)")
    for key, lab in (("m", "at all six marks, Years 1-3"), ("a", "at all six marks, career"), ("h", "at the mark"), ("s", "at the starter mark"), ("t", "at the top mark"), ("nx", "next two years alone"), ("c", "career")): g = sorted(gaps[key], reverse=True); say(g[0][0] < 2 and np.median([x[0] for x in g]) < .4, f"2025-26 odds {lab}: {len(g)} rebuilt, typical gap {np.median([x[0] for x in g]):.2f} points, largest {g[0][0]:.1f} ({g[0][1]}: {g[0][3]} here, {g[0][4]} on the page)")
    say(not tiers, "every 2025-26 rookie lands in the same tier" + (f", but {tiers}" if tiers else ""))
hi = [(r["h"], r["B"] >= SPEC[p]["h"] - 1e-9) for p in SPEC for r in P[p][1] if r["yr"] <= DONE and r["h"] is not None and r["g"] >= 2 and r["h"] >= D["high"]["min"] and not (p == "QB" and r["Y"][0] >= 20 - 1e-9)]; print()
say((len(hi), sum(b for _, b in hi), round(np.mean([a for a, _ in hi]))) == (D["high"]["n"], D["high"]["hit"], D["high"]["said"]), f"{D['high']['min']}%+ with the answer still open: {sum(b for _, b in hi)} of {len(hi)}, said {np.mean([a for a, _ in hi]):.0f}%")
print(f"\nRookies 2.0 Beta, through Week {D['through']} of {D['season']}: {sum(results)} of {len(results)} checks agree"); sys.exit(0 if all(results) else 1)
