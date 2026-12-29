"""J71. The draft list on the night itself. PLAN.md has the forms and the rules.
  python lab.py RAW DRAFTS.json FPECR.parquet      -> out/run.txt
RAW: as ../draft_list/lab.py (plus db_playerids.csv). DRAFTS.json: ../j33_rookie_order/fetch_drafts.py. FPECR: DynastyProcess db_fpecr.parquet. All outside the repo."""
import json, os, re, sys

import numpy as np
import pandas as pd
import statsmodels.api as sm
from scipy.stats import t as T_

HERE = os.path.dirname(os.path.abspath(__file__)); sys.path[:0] = [os.path.join(HERE, "..", "draft_list"), os.path.dirname(HERE)]
import lab as J65  # noqa: E402
from stamp import stamp  # noqa: E402

POS = J65.POS; LAST_DAY = {2021: "2021-05-01", 2022: "2022-04-30", 2023: "2023-04-29", 2024: "2024-04-27", 2025: "2025-04-26", 2026: "2026-04-25"}
CLS = sorted(LAST_DAY); TOP = 36; out_ = []
def say(s=""): print(s, flush=True); out_.append(s)
nm = lambda s: re.sub(r"[^a-z]", "", re.sub(r"\b(jr|sr|ii|iii|iv|v)\b\.?", "", str(s).lower()))
def tr(v): v = np.asarray(v, float); h = T_.ppf(.95, len(v) - 1) * v.std(ddof=1) / len(v) ** .5; return v.mean(), v.mean() - h, v.mean() + h


# ---- part 1
def usable(q, days=3):
    return bool(q["teams"]) and 8 <= q["teams"] <= 14 and q["day"] is not None and -.5 <= q["day"] <= days and len(q["picks"]) >= 12 and not any(p[3] for p in q["picks"])


def real(lab, drafts, y):
    """the class's men in the order real drafts took them: index -> (place, median slot, share of drafts that took him). Only men taken in more than half of them have a real place"""
    S = {}; n = 0; idx = list(lab.D.index[lab.D.yr == y])
    for q in drafts:
        got = [lab.ids.get((y, p[1])) for p in sorted(q["picks"])]; k = [i for i in got if i is not None]
        if len(k) < .75 * len(q["picks"]): continue
        n += 1; at = {i: s + 1 for s, i in enumerate(k)}
        for i in idx: S.setdefault(i, []).append(at.get(i, len(k) + 1))
        for i in idx: S[i][-1] = (S[i][-1], i in at)
    if not n: return {}, 0
    r = sorted(((np.median([a for a, _ in v]), np.mean([a for a, _ in v]), i, np.mean([b for _, b in v])) for i, v in S.items()), key=lambda x: x[:3])
    return {i: (p + 1, m, sh) for p, (m, _, i, sh) in enumerate(r) if sh > .5}, n


def experts(lab, fp, raw):
    d = pd.read_parquet(fp, columns=["page_type", "player", "pos", "ecr", "scrape_date", "id"], filters=[("page_type", "in", ["dynasty-rk", "dynasty-op"])]); d["day"] = pd.to_datetime(d.scrape_date)
    ids = pd.read_csv(f"{raw}/db_playerids.csv", low_memory=False); g = {str(int(a)): b for a, b in zip(ids.fantasypros_id, ids.gsis_id) if a == a and isinstance(b, str)}; E = {}
    for y in CLS:
        c = lab.D[lab.D.yr == y]; byid = {x: i for i, x in zip(c.index, c.gsis_id) if isinstance(x, str)}; byn = {(nm(a), p): i for i, a, p in zip(c.index, c.name, c.pos)}
        for fmt, page in (("sf", "dynasty-op"), ("1qb", "dynasty-rk")):
            q = d[(d.page_type == page) & (d.day <= LAST_DAY[y]) & (d.day > pd.Timestamp(LAST_DAY[y]) - pd.Timedelta(days=9))]; day = q.day.max(); q = q[q.day == day].sort_values("ecr"); k = []
            for i_, a, p in zip(q.id, q.player, q.pos):
                j = byid.get(g.get(str(i_).split(".")[0])); j = byn.get((nm(a), p)) if j is None else j
                if j is not None and j not in k: k.append(j)
            E[(y, fmt)] = ({i: s + 1 for s, i in enumerate(k)}, str(day.date()))
    return E


def frame(lab, E, y, fmt):
    c = lab.D[lab.D.yr == y]; e, _ = E[(y, fmt)]; f = pd.DataFrame(dict(pos=c.pos, pick=c.pick.astype(float), ex=[e.get(i, len(e) + 1) for i in c.index]), index=c.index)
    f["lp"], f["le"] = np.log(f.pick), np.log(f.ex); f["p0"] = f.pick - 18 * (f.pos == "RB") + (0 if fmt == "sf" else 40) * (f.pos == "QB"); return f
X = lambda f, ex: np.column_stack([np.ones(len(f)), f.lp] + ([f.le] if ex else []) + [(f.pos == p).astype(float) for p in ("QB", "RB", "TE")])
def ols(rows, ex):
    A = np.vstack([X(f, ex) for f, _ in rows]); b = np.concatenate([np.log(t) for _, t in rows]); return np.linalg.lstsq(A, b, rcond=None)[0]
place = lambda s: s.rank(method="first").astype(int)


def part1(lab, drafts, E, fmt, days, bars):
    R = {y: real(lab, [q for q in drafts if q["season"] == y and bool(q["sf"]) == (fmt == "sf") and usable(q, days)], y) for y in CLS}; FR = {y: frame(lab, E, y, fmt) for y in CLS}; M = {}; order = {}
    tgt = lambda y: (FR[y].loc[list(R[y][0])], np.array([R[y][0][i][0] for i in R[y][0]], float))
    for y in CLS:
        f = FR[y]; o = [z for z in CLS if z != y]; b1, b3 = ols([tgt(z) for z in o], False), ols([tgt(z) for z in o], True)
        P = dict(P0=place(f.p0 + f.pick / 1e4), P1=place(pd.Series(X(f, False) @ b1, f.index)), P2=place(f.ex + f.pick / 1e4), P3=place(pd.Series(X(f, True) @ b3, f.index))); order[y] = P
        top = [i for i, v in R[y][0].items() if v[0] <= TOP]; M[y] = {k: float(np.mean([abs(p[i] - R[y][0][i][0]) for i in top])) for k, p in P.items()}
        M[y]["none"] = sum(i not in E[(y, fmt)][0] for i in top)
    say(f"\n{fmt}: real drafts begun within {days} days: " + ", ".join(f"{y} {R[y][1]}" for y in CLS) + "; experts' file " + ", ".join(E[(y, fmt)][1] for y in CLS)); say("  men of the real top 36 with no expert place: " + ", ".join(f"{y} {M[y]['none']}" for y in CLS))
    for k in ("P0", "P1", "P2", "P3"): say(f"  {k}: misses by {np.mean([M[y][k] for y in CLS]):.2f} places; " + ", ".join(f"{y} {M[y][k]:.2f}" for y in CLS))
    for a, b in (("P0", "P1"), ("P0", "P2"), ("P0", "P3"), ("P1", "P3")): g = [M[y][a] - M[y][b] for y in CLS]; m, lo, hi = tr(g); say(f"  {b} against {a}: {m:+.2f} places closer [{lo:+.2f}, {hi:+.2f}], better in {sum(x > 0 for x in g)} of 6")
    for k in ("P1", "P2", "P3"): assert any((order[y][k][[i for i, v in R[y][0].items() if v[0] <= TOP]] != order[y]["P0"][[i for i, v in R[y][0].items() if v[0] <= TOP]]).any() for y in CLS), f"{k} moves nobody"
    b = ols([tgt(z) for z in CLS], True); say("  P3 on all six: log slot = " + " ".join(f"{v:+.3f} {n}" for v, n in zip(b, ("", "log pick", "log experts", "QB", "RB", "TE"))))
    pick = "P0"
    if bars:
        c1 = {k: ([M[y]["P0"] - M[y][k] for y in CLS]) for k in ("P1", "P3")}; ok = {k: sum(x > 0 for x in v) >= 5 and tr(v)[1] > 0 for k, v in c1.items()}; g = [M[y]["P1"] - M[y]["P3"] for y in CLS]
        pick = "P3" if ok["P3"] and np.mean(g) > 0 and sum(x > 0 for x in g) >= 4 else "P1" if ok["P1"] else "P0"; say(f"  RULE: the night's price is {pick}")
    return R, FR, order, pick


def premium(lab, drafts, FR):
    band = lambda q: 0 if q["tep"] == 0 else 1 if .5 <= q["tep"] < 1 else 2 if q["tep"] >= 1 else None; B = {}
    for y in CLS:
        for b in (0, 1, 2):
            r, n = real(lab, [q for q in drafts if q["season"] == y and q["sf"] and usable(q) and band(q) == b], y)
            if n >= 5: B[(y, b)] = (r, n)
    say("\nTight end premium, superflex: drafts a band (none / half / full): " + ", ".join(f"{y} " + "/".join(str(B[(y, b)][1]) if (y, b) in B else "-" for b in (0, 1, 2)) for y in CLS)); g, S = {}, []
    def fit(skip, te):
        A, z = [], []
        for (y, b), (r, _) in B.items():
            if y == skip: continue
            f = FR[y].loc[list(r)]; x = X(f, True); A.append(np.column_stack([x] + ([(f.pos == "TE").values * (b == k) for k in (0, 2)] if te else []))); z.append(np.log([r[i][0] for i in r]))
        return np.linalg.lstsq(np.vstack(A), np.concatenate(z), rcond=None)[0]
    for y in CLS:
        q = [(b, v[0]) for (z, b), v in B.items() if z == y]
        if not q: continue
        c0, c1 = fit(y, False), fit(y, True); f = FR[y]; e = [[], []]
        for b, r in q:
            top = [i for i, v in r.items() if v[0] <= TOP]
            for j, (c, te) in enumerate(((c0, 0), (c1, 1))):
                x = X(f, True); x = np.column_stack([x] + ([(f.pos == "TE").values * (b == k) for k in (0, 2)] if te else [])); p = place(pd.Series(x @ c, f.index)); e[j].append(np.mean([abs(p[i] - r[i][0]) for i in top]))
        g[y] = np.mean(e[0]) - np.mean(e[1]); S.append((np.mean(e[0]), np.mean(e[1])))
    c = fit(None, True); say(f"  TE slot against the half-premium drafts: none x{np.exp(c[6]):.2f}, full x{np.exp(c[7]):.2f} (under 1 = taken earlier)")
    say(f"  P3 misses each band's order by {np.mean([a for a, _ in S]):.2f}, P3t by {np.mean([b for _, b in S]):.2f}; closer by class " + ", ".join(f"{y} {v:+.2f}" for y, v in g.items())); use = np.mean(list(g.values())) > 0 and sum(v > 0 for v in g.values()) >= 4
    say(f"  RULE: the premium shift is {'used' if use else 'not used'}")


# ---- part 2
def part2(lab, drafts, order, pick):
    d = [q for q in drafts if q["season"] <= 2023]; keep = lab.orders; base = {f: lab.orders(f) for f in ("sf", "1qb")}; res = {}
    def on(k):
        O = {c: list(o) for c, o in base["sf"].items()}
        for y in (2021, 2022, 2023): s = order[y][k]; O[y] = list(s.sort_values().index)
        return O
    say(f"\nPart 2. Real superflex drafts of 2021-2023 begun within 3 days, replayed; Years 1-3 worth in League A's scoring")
    for n, k in (("(a) the settled price", None), (f"(b) the night's price, {pick}", pick), ("(c) the stand-in, P0", "P0")):
        lab.orders = (lambda f, k=k: base["sf"] if k is None else on(k)); q = J65.replay(lab, d, [2021, 2022, 2023], 3, True, None, None, "sf"); res[k] = q; say(f"  {n}: {J65.replay_line(q)}")
        say(f"      the list over that price alone, same seats: {100 * (q.list.mean() / q.market.mean() - 1):+.1f}%")
    lab.orders = keep; pc = lambda q: 100 * (q.list.mean() / q.real.mean() - 1); say(f"  (b) less (a): {pc(res[pick]) - pc(res[None]):+.1f} points; (c) less (a): {pc(res['P0']) - pc(res[None]):+.1f}")


# ---- part 3
def part3(lab):
    from sklearn.linear_model import LogisticRegression  # noqa: F401  (J65's own slot odds use it)
    C = list(range(2011, 2024)); D = lab.D; pts = pd.read_csv(os.path.join(HERE, "..", "prospects_v3", "live_on_b2s.csv"), usecols=["pos", "yr", "pick", "points"]).dropna(subset=["pick"]).drop_duplicates(["pos", "yr", "pick"]); PT = D.merge(pts, on=["pos", "yr", "pick"], how="left").points.clip(lower=.05).values; assert len(PT) == len(D) and not np.isnan(PT[(D.yr <= 2023).values]).any()
    def pois(x, y): return sm.GLM(y, sm.add_constant(x), family=sm.families.Poisson()).fit().params
    def run(l, fmt, R, forms):
        O = lab.orders(fmt); LO = {c: o for c, o in O.items() if c <= 2023}; y5 = lab.worth(l, J65.YEARS, range(2011, 2024)); y3 = lab.worth(l, 3, C); e = lab.expected(y5, C); r = {k: {} for k in forms}; te = {k: [] for k in forms}; mv = {k: 0 for k in forms}
        for c in C:
            o = O[c]; pl = np.arange(1, len(o) + 1); b = lab.curve(y5, LO, c); F = J65.F(b, pl); ps = D.pos[o].values; E0 = np.maximum(e[o].values, 1); tr_ = ((D.yr != c) & (D.yr <= 2023) & y5.notna()).values
            num, den = {p: 0. for p in POS}, {p: 0. for p in POS}
            for z, q in LO.items():
                if z == c: continue
                for s, i in enumerate(q[:J65.CURVE_SLOTS]):
                    if not np.isnan(y5[i]): num[D.pos[i]] += y5[i]; den[D.pos[i]] += J65.F(b, [s + 1])[0]
            m = np.array([num[p] / den[p] for p in ps]); E2, ES = np.ones(len(o)), np.ones(len(o))
            for p in POS:
                w = tr_ & (D.pos == p).values; h = ps == p; a = pois(np.log(PT[w]), y5.values[w]); E2[h] = np.exp(a[0] + a[1] * np.log(PT[o][h])); a = pois(np.log(D.pick.values[w]), y5.values[w]); ES[h] = np.exp(a[0] + a[1] * np.log(D.pick.values[o][h]))
            V = dict(now=F ** .75 * E0 ** .25, V1=(F * m) ** .75 * E0 ** .25, V1h=(F * m ** .5) ** .75 * E0 ** .25, V2=F ** .75 * np.maximum(E2, 1) ** .25, V3=F ** .75 * E0 ** .125 * np.maximum(ES, 1) ** .125, slot=F ** .75 * np.maximum(ES, 1) ** .25); o0 = np.argsort(-V["now"], kind="stable")
            for k in forms:
                r[k][c] = J65.sim(-pl.astype(float), V[k], y3[o].values, l["teams"], R); s = np.argsort(-V[k], kind="stable"); te[k].append((ps[s[:24]] == "TE").sum()); mv[k] += int((s[:TOP] != o0[:TOP]).sum())
        base = np.mean([r["now"][c][0] for c in C]); return {k: {c: 100 * (r[k][c][1] - r[k][c][0]) / base for c in C} for k in forms}, {k: np.mean(v) for k, v in te.items()}, mv
    forms = ["now", "V1", "V1h", "V2", "V3", "slot"]; G = {k: run(*v, forms) for k, v in J65.LEAGUES.items()}; got = {k: round(float(np.mean(list(G[k][0]["now"].values()))), 1) for k in G}; assert got == dict(A=8.2, B=8.3, C=11.1, D=16.3), got
    for f in ("V1", "V1h", "V2", "V3"): assert sum(G[k][2][f] for k in G) > 0, f"{f} moves nobody"
    say("\nPart 3. Over today's list, points of % of the market's haul, classes 2011-2023, Years 1-3 (today's list rebuilt: " + ", ".join(f"{k} {v:+.1f}" for k, v in got.items()) + ")")
    for kind, ls in J65.PAIRS.items():
        win = []
        for f in ("V1", "V1h", "V2", "V3"):
            d = np.array([np.mean([G[k][0][f][c] - G[k][0]["now"][c] for k in ls]) for c in C]); i = np.random.default_rng(1).integers(0, 13, (20000, 13)); lo = np.percentile(d[i].mean(1), 1.25); l3 = d[-3:].mean(); ok = (d > 0).sum() >= 9 and lo > 0 and l3 >= 0; win += [(d.mean(), f)] if ok else []
            say(f"  {kind} {f:3s}: {d.mean():+.1f}, low end {lo:+.1f}, up in {(d > 0).sum()} of 13, 2021-2023 {l3:+.1f}; by league " + ", ".join(f"{k} {np.mean([G[k][0][f][c] - G[k][0]['now'][c] for c in C]):+.1f}" for k in ls) + f"; {'PASSES' if ok else 'fails'}")
        d = np.mean([[G[k][0]["slot"][c] - G[k][0]["now"][c] for c in C] for k in ls]); say(f"  {kind} (his NFL slot in place of our odds altogether, reported: {d:+.1f})"); say(f"  RULE, {kind}: {max(win)[1] if win else 'today' + chr(39) + 's list stays'}")
    say("  League A by premium (reported): over the market, and TEs in the first 24")
    for te in (0., .5, 1.): g, n, _ = run(dict(J65.LEAGUES["A"][0], tep=te), "sf", 4, forms); say(f"    TE +{te:g}: " + ", ".join(f"{f} {np.mean(list(g[f].values())):+.1f}% ({n[f]:.1f} TE)" for f in ("now", "V1", "V1h", "V2", "V3")))


def selftest():
    good = dict(season=2023, teams=12, sf=True, tep=.5, day=1.0, picks=[[n, str(n), "WR", False] for n in range(1, 25)]); assert usable(good)
    for k, bad in dict(keeper=dict(good, picks=good["picks"][:-1] + [[24, "24", "WR", True]]), nodate=dict(good, day=None), early=dict(good, day=-2.0), late=dict(good, day=3.2), short=dict(good, picks=good["picks"][:11]), size=dict(good, teams=24), noteams=dict(good, teams=None)).items(): assert not usable(bad), k


if __name__ == "__main__":
    if len(sys.argv) != 4: sys.exit(__doc__)
    selftest(); raw, dj, fp = sys.argv[1:]; say(stamp(__file__)); L = J65.Lab(raw, 2025); J65.load_ids(L, raw); DR = json.load(open(dj))["drafts"]; E = experts(L, fp, raw)
    say(f"rows: classes {CLS[0]}-{CLS[-1]} for the price (where men were taken; no result read), 2011-2023 for the list; results through 2025. No 2024-2026 result is read")
    R, FR, ORD, pick = part1(L, DR, E, "sf", 3, True); part1(L, DR, E, "sf", 1, False); part1(L, DR, E, "1qb", 200, False); premium(L, DR, FR); part2(L, DR, ORD, pick); part3(L)
    open(os.path.join(HERE, "out", "run.txt"), "w").write("\n".join(out_) + "\n")
