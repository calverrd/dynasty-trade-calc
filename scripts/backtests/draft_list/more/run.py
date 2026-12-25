"""J65, three more ideas (PLAN.md). python3 -I run.py 1 RAW | 2 RAW DP | 3 RAW DRAFTS.json  -> out/<n>.txt
RAW and DRAFTS.json as for ../lab.py (and ../older.py for 2005-2010); DP = a clone of github.com/dynastyprocess/data with its history"""
import io, itertools, json, os, re, subprocess, sys, unicodedata
HERE = os.path.dirname(os.path.abspath(__file__)); UP = os.path.dirname(HERE); sys.path[:0] = [HERE, UP, os.path.dirname(UP)]
import numpy as np, pandas as pd
import lab as Z
from scipy.stats import t as T_
from stamp import stamp
C = list(range(2011, 2024)); L = []
def say(s=""): print(s, flush=True); L.append(s)
def tr(v, mid=0, k=1): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5; return f"{v.mean():+.{k}f} [{v.mean() - h:+.{k}f}, {v.mean() + h:+.{k}f}], above {mid} in {int((v > mid).sum())} of {len(v)}"


def one(raw):
    import older
    from concurrent.futures import ProcessPoolExecutor
    A = Z.Lab(raw, 2025); B = Z.Lab(raw, 2012, 2005, pd.read_csv(older.ODDS)); W = list(itertools.product((1., .75, .5, .25), repeat=4)); flat = W.index((.75,) * 4); S = {}
    for k, (l, fmt, R) in Z.LEAGUES.items():
        O = A.orders(fmt); y5, y3 = A.worth(l, Z.YEARS, C), A.worth(l, 3, C); e = A.expected(y5, C); LO = {c: o for c, o in O.items() if c in C}; J = []
        for c in C: o = O[c]; J.append((c, np.maximum(e[o].values, 1.), Z.F(A.curve(y5, LO, c), np.arange(1, len(o) + 1)), y3[o].values, [Z.POS.index(p) for p in A.D.pos[o]], l["teams"], R))
        b = A.curve(y5, LO); TW = {p: A.tier_worth(y5, p) for p in Z.POS}; z3 = B.worth(l, 3, older.OLD)
        for c in older.OLD:
            d = B.D[B.D.yr == c]; o = list(d.assign(k=d.pick - 18 * (d.pos == "RB") + (0 if fmt == "sf" else 40) * (d.pos == "QB")).sort_values(["k", "pick"]).index); J.append((c, np.maximum([B.P[i] @ TW[B.D.pos[i]] for i in o], 1.), Z.F(b, np.arange(1, len(o) + 1)), z3[o].values, [Z.POS.index(p) for p in B.D.pos[o]], l["teams"], R))
        with ProcessPoolExecutor() as ex: S[k] = dict(zip([j[0] for j in J], ex.map(score, [(j, W) for j in J])))
    for p, ks in Z.PAIRS.items():
        G = {k: {c: 100 * (S[k][c][:, 1] - S[k][c][:, 0]) / np.mean([S[k][q][0, 0] for q in (C if c in C else older.OLD)]) for c in S[k]} for k in ks}; M = np.array([np.mean([G[k][c] for k in ks], axis=0) for c in C]); pick = [int(np.delete(M, i, 0).mean(0).argmax()) for i in range(len(C))]; out = np.array([M[i, j] for i, j in enumerate(pick)]); best = int(M.mean(0).argmax()); d = out - M[:, flat]; lo, hi = Z.boot(d)
        old = np.array([np.mean([G[k][c] for k in ks], axis=0) for c in older.OLD]); ok = lo > 0 and old[:, best].mean() > old[:, flat].mean(); name = lambda j: " / ".join(f"{q} {w:g}" for q, w in zip(Z.POS, W[j]))
        say(f"{p}: 0.75 everywhere {Z.line(M[:, flat])}; best of 256 seen whole ({name(best)}) {M[:, best].mean():+.1f}%; chosen on the other classes {Z.line(out)}; minus 0.75 everywhere {d.mean():+.1f} [{lo:+.1f}, {hi:+.1f}], ahead in {int((d > 0).sum())} of 13"); say(f"   chosen, by class: " + "; ".join(f"{name(j)} x{pick.count(j)}" for j in sorted(set(pick), key=pick.count, reverse=True))); say(f"   2005-2010: 0.75 everywhere {tr(old[:, flat])}; the best of 256 {tr(old[:, best])}"); say(f"   {'PASSES' if ok else 'DOES NOT PASS'}")
        m = M.mean(0); say("   each position's weight alone, the others at 0.75: " + "; ".join(f"{q} " + ", ".join(f"{w:g} {m[W.index(tuple(w if i == n else .75 for i in range(4)))]:+.1f}" for w in (1., .75, .5, .25)) for n, q in enumerate(Z.POS)))
def score(a): (c, e, f, y, pos, T, R), W = a; pl = -np.arange(1, len(e) + 1).astype(float); w = np.array(W)[:, pos]; return np.array([Z.sim(pl, f ** w[i] * e ** (1 - w[i]), y, T, R, n=400) for i in range(len(W))])


def norm(s): s = unicodedata.normalize("NFKD", str(s)).encode("ascii", "ignore").decode().lower(); return re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", s))      # backtest_market.py's
ALIAS = dict(scottymiller="scottmiller", gabedavis="gabrieldavis", joshpalmer="joshuapalmer", chigokonkwo="chigoziemokonkwo", dwayneeskridge="deeeskridge", samlaporta="samlaporta")
def dp(repo, f, day):
    c = [q.split() for q in subprocess.run(["git", "-C", repo, "log", "--format=%H %ad", "--date=short", "--", f], capture_output=True, text=True, check=True).stdout.splitlines()]; h, d = next(q for q in c if q[1] <= day); x = pd.read_csv(io.StringIO(subprocess.run(["git", "-C", repo, "show", f"{h}:{f}"], capture_output=True, check=True).stdout.decode("utf-8-sig"))); x = x.rename(columns=dict(mergename="player", dyno2QBECR="ecr_2qb")); x["v"] = 10500 * np.exp(-.0235 * pd.to_numeric(x.ecr_2qb, errors="coerce")); return x, d
def two(raw, repo):
    A = Z.Lab(raw, 2025); l = Z.LEAGUES["A"][0]; O = A.orders("sf"); y3 = A.worth(l, 3, C); D = A.D; GR = {"1.01-1.02": (1, 2), "1.03-1.06": (3, 6), "1.07-1.12": (7, 12), "2.01-2.06": (13, 18), "2.07-2.12": (19, 24), "round 3": (25, 36)}; R = {n: {g: [] for g in GR} for n in ("value, one year on", "value, two years on", "points, Years 1-3")}; T = []
    for c in range(2019, 2024):
        x, d0 = dp(repo, "files/values-picks.csv", f"{c}-04-24"); q = x[x.player.str.startswith(f"{c} Pick")]; s = q.player.str.extract(r"Pick (?:(\d)\.)?(\d+)").astype(float); n = np.where(s[0].notna(), (s[0] - 1) * 12 + s[1], s[1]).astype(int); cost = pd.Series(q.v.values, n).groupby(level=0).max().reindex(range(1, 37)); assert cost.notna().sum() >= 30, (c, cost.notna().sum()); cost = cost.interpolate()
        o = O[c][:36]; V = []
        for y in (1, 2): z, _ = dp(repo, "files/values-players.csv", f"{c + y}-02-15"); m = z.dropna(subset=["v"]).assign(k=z.player.map(norm)).groupby("k").v.max(); V.append(np.array([next((m[k] for k in (norm(D.name[i]), ALIAS.get(norm(D.name[i]), "")) if k in m.index), 0.) for i in o]))
        gone = [D.name[i] for i, v in zip(o, V[0]) if v == 0]; say(f"{c}: pick prices of {d0}; off the list a year on: {', '.join(gone) or 'nobody'}"); T.append((cost.values, *V, y3[o].values))
        for nm, r in zip(R, (V[0], V[1], y3[o].values)):
            for g, (a, b) in GR.items(): R[nm][g].append((r[a - 1:b].sum() / r.sum()) / (cost.values[a - 1:b].sum() / cost.values.sum()))
    say(); [say(f"{nm}: " + "; ".join(f"{g} {tr(v, 1, 2).replace('+', '')}" for g, v in r.items())) for nm, r in R.items()]
    def side(v): v = np.array(v); h = T_.ppf(.95, 4) * v.std(ddof=1) / 5 ** .5; return 1 if v.mean() - h > 1 else -1 if v.mean() + h < 1 else 0
    for g in GR: a, b = side(R["value, one year on"][g]), side(R["points, Years 1-3"][g]); say(f"{g}: " + ("CHEAP" if a == b == 1 else "DEAR" if a == b == -1 else "nothing shown"))
    m = np.mean([np.column_stack(t) for t in T], axis=0); say("\naverage by group (cost of one pick, value one and two years on, points): " + "; ".join(f"{g} {m[a - 1:b, 0].mean():.0f}, {m[a - 1:b, 1].mean():.0f}, {m[a - 1:b, 2].mean():.0f}, {m[a - 1:b, 3].mean():.0f}" for g, (a, b) in GR.items()))


def three(raw, drafts):
    A = Z.Lab(raw, 2025); Z.load_ids(A, raw); D = A.D; l = Z.LEAGUES["A"][0]; O = A.orders("sf"); y5 = A.worth(l, Z.YEARS, C); d = [q for q in json.load(open(drafts))["drafts"] if q["sf"] and q["teams"] and 8 <= q["teams"] <= 14 and q["day"] is not None and q["day"] >= -.5 and not any(p[3] for p in q["picks"])]; rows = []
    for c in range(2021, 2027):
        P = {}
        for t, f in (("early", lambda x: x <= 3), ("late", lambda x: x >= 45)): q = [{A.ids.get((c, p[1])): p[0] for p in x["picks"]} for x in d if x["season"] == c and f(x["day"]) and len(x["picks"]) >= 24]; P[t] = q
        got = {t: {i: [x[i] for x in q if i in x] for i in {i for x in q for i in x if i is not None}} for t, q in P.items()}; m = [i for i in got["early"] if len(got["early"][i]) >= len(P["early"]) / 2 and len(got["late"].get(i, [])) >= len(P["late"]) / 2]; g = pd.DataFrame(dict(i=m, early=[np.median(got["early"][i]) for i in m], late=[np.median(got["late"][i]) for i in m])).sort_values("early", kind="stable").reset_index(drop=True)
        g["yr"] = c; g["pos"], g["name"], g["pick"] = [D.pos[i] for i in g.i], [D.name[i] for i in g.i], [D.pick[i] for i in g.i]; g["mk"] = np.arange(1, len(g) + 1); learn = {x: o for x, o in O.items() if x <= 2023 and x != c}; b = A.curve(y5, learn); e = np.array([A.P[i] @ A.tier_worth(y5, p, c) for i, p in zip(g.i, g.pos)]); v = Z.value(b, g.mk.values, e); g["ls"] = np.argsort(np.argsort(-v, kind="stable"), kind="stable") + 1; g["nfl"] = g.pick.rank().values; g["rise"] = 100 * np.log(g.early / g.late); g = g[g.early <= 48]; rows.append(g); say(f"{c}: {len(P['early'])} early drafts, {len(P['late'])} late, {len(g)} men; list 2+ places higher {int((g.mk - g.ls >= 2).sum())}, 2+ lower {int((g.mk - g.ls <= -2).sum())}")
    T = pd.concat(rows, ignore_index=True); up, dn = T.mk - T.ls >= 2, T.mk - T.ls <= -2; f = lambda a, b: [T.rise[a & (T.yr == c)].mean() - T.rise[b & (T.yr == c)].mean() for c in sorted(T.yr.unique()) if (a & (T.yr == c)).any() and (b & (T.yr == c)).any()]
    r = f(up, dn); v = np.array(r); lo = v.mean() - T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5; say(f"\nMAIN: rise in % of his pick number, list higher ({int(up.sum())}, {T.rise[up].mean():+.0f}) minus list lower ({int(dn.sum())}, {T.rise[dn].mean():+.0f}): {tr(r)}: {'PASSES' if lo > 0 else 'DOES NOT PASS'}")
    a, b = T.mk - T.nfl >= 6, T.mk - T.nfl <= -6; say(f"reported: the NFL took him 6+ places ahead of his early price ({int(a.sum())}, {T.rise[a].mean():+.0f}) minus 6+ behind ({int(b.sum())}, {T.rise[b].mean():+.0f}): {tr(f(a, b))}"); say("reported, mean rise by position: " + "; ".join(f"{p} {tr([g.rise.mean() for _, g in T[T.pos == p].groupby('yr')])} ({int((T.pos == p).sum())} men)" for p in Z.POS)); say("the biggest risers in the first 24: " + ", ".join(f"{x.name_} {x.yr} {x.early:.0f} to {x.late:.0f}" for x in T[T.early <= 24].rename(columns=dict(name='name_')).nlargest(10, 'rise').itertuples()) + "; fallers: " + ", ".join(f"{x.name_} {x.yr} {x.early:.0f} to {x.late:.0f}" for x in T[T.early <= 24].rename(columns=dict(name='name_')).nsmallest(10, 'rise').itertuples()))


if __name__ == "__main__":
    n = sys.argv[1]; say(stamp(__file__)); dict([("1", one), ("2", two), ("3", three)])[n](*sys.argv[2:]); open(os.path.join(HERE, "out", f"{n}.txt"), "w").write("\n".join(L) + "\n")
